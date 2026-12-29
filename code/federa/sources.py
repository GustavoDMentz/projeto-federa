"""Coletores por fonte. Cada função grava o bruto em raw/ e devolve um DataFrame
"tidy" com o código IBGE de 7 dígitos (`cod_ibge`) como texto.

Regra geral: valores ausentes ou sigilosos na fonte ("-", "...", "X") viram NaN
com a marca original preservada em `valor_original`; nada é imputado aqui.
"""
from __future__ import annotations
import json, re, time, urllib.parse
from pathlib import Path
import pandas as pd
from . import config
from .fetch import fetch, fetch_json, SourceUnavailable, record_blocker

# Convenções do IBGE/SIDRA: "-" = zero absoluto (não resultante de arredondamento);
# ".." = não se aplica; "..." = dado não disponível; "X" = omitido por sigilo.
SIDRA_ZERO = {"-"}
SIDRA_AUSENTES = {"..", "...", "X", ""}


# ---------------------------------------------------------------- IBGE
def municipios_ibge() -> pd.DataFrame:
    """Lista oficial de municípios (código de 7 dígitos, nome, UF, região)."""
    data = fetch_json(config.IBGE_LOCALIDADES, config.RAW / "ibge" / "localidades_municipios.json", "ibge_localidades")
    rows = []
    for m in data:
        uf = (m.get("microrregiao") or {}).get("mesorregiao", {}).get("UF") or \
             (m.get("regiao-imediata") or {}).get("regiao-intermediaria", {}).get("UF") or {}
        rows.append({"cod_ibge": str(m["id"]).zfill(7), "municipio": m["nome"],
                     "uf": uf.get("sigla"), "cod_uf": str(uf.get("id")) if uf.get("id") else None,
                     "regiao": (uf.get("regiao") or {}).get("sigla")})
    df = pd.DataFrame(rows)
    if df["cod_ibge"].str.len().ne(7).any():
        raise ValueError("Código IBGE fora do padrão de 7 dígitos na lista oficial")
    return df


def sidra(nome: str) -> pd.DataFrame:
    spec = config.SIDRA_TABELAS[nome]
    partes = []
    classifs = spec.get("classif") or [""]
    classifs = [classifs] if isinstance(classifs, str) else classifs
    # A API SIDRA limita o tamanho da resposta: consultas grandes são divididas
    # por período e por blocos de categorias.
    for per in spec["periodos"]:
      for k, cl in enumerate(classifs):
        url = f"{config.SIDRA_API}/t/{spec['tabela']}/n6/all/v/{spec['variaveis']}/p/{per}"
        if cl:
            url += "/" + cl
        data = fetch_json(url, config.RAW / "ibge" / "sidra" / f"{nome}_{per}_{k}.json", f"sidra_{nome}",
                          meta={"tabela_sidra": spec["tabela"], "periodo": per})
        if not isinstance(data, list) or len(data) < 2:
            raise ValueError(f"SIDRA {nome} {per}: resposta inesperada")
        partes.append(pd.DataFrame(data[1:]).rename(columns=data[0]))
    df = pd.concat(partes, ignore_index=True)
    req = {"Município (Código)", "Variável (Código)", "Valor"}
    falta = req - set(df.columns)
    if falta:
        raise ValueError(f"SIDRA {nome}: colunas ausentes {falta}; conferir tabela/variáveis")
    padrao = {"Nível Territorial", "Nível Territorial (Código)", "Unidade de Medida", "Unidade de Medida (Código)",
              "Valor", "Município", "Município (Código)", "Variável", "Variável (Código)", "Ano", "Ano (Código)"}
    cats = [c for c in df.columns if c not in padrao and not c.endswith("(Código)")]
    out = pd.DataFrame({
        "cod_ibge": df["Município (Código)"].astype(str).str.zfill(7),
        "variavel_cod": df["Variável (Código)"].astype(str),
        "variavel": df.get("Variável"),
        "periodo": df.get("Ano"),
        "categoria": df[cats].astype(str).agg(" | ".join, axis=1) if cats else None,
        "unidade": df.get("Unidade de Medida"),
        "valor_original": df["Valor"].astype(str),
    })
    v = out["valor_original"].where(~out["valor_original"].isin(SIDRA_AUSENTES))
    v = v.where(~v.isin(SIDRA_ZERO), "0")
    out["valor"] = pd.to_numeric(v, errors="coerce")
    out["fonte"] = f"SIDRA/IBGE tabela {spec['tabela']}"
    return out


# ---------------------------------------------------------------- BCB
def ipca_mensal() -> pd.DataFrame:
    url = config.BCB_SGS.format(serie=config.BCB_SERIES["ipca_var_mensal"])
    data = fetch_json(url, config.RAW / "bcb" / "ipca_sgs433.json", "bcb_ipca")
    df = pd.DataFrame(data)
    df["data"] = pd.to_datetime(df["data"], format="%d/%m/%Y")
    df["var_pct"] = pd.to_numeric(df["valor"])
    return df[["data", "var_pct"]].sort_values("data").reset_index(drop=True)


# ---------------------------------------------------------------- SICONFI
def siconfi_entes() -> pd.DataFrame:
    data = fetch_json(f"{config.SICONFI_API}/entes", config.RAW / "siconfi" / "entes.json", "siconfi_entes")
    df = pd.DataFrame(data["items"])
    return df


def siconfi_dca(ano: int, anexo_key: str, cod_ibge: str, pausa: float = 1.0) -> pd.DataFrame:
    """Baixa um anexo da DCA de um ente/ano, com paginação e cache por requisição."""
    anexo = config.DCA_ANEXOS[anexo_key]
    itens, offset, pagina = [], 0, 0
    while True:
        q = urllib.parse.urlencode({"an_exercicio": ano, "no_anexo": anexo, "id_ente": cod_ibge, "offset": offset})
        dest = config.RAW / "siconfi" / "dca" / str(ano) / anexo_key / f"{cod_ibge}_p{pagina}.json"
        ja_tinha = dest.exists()
        data = fetch_json(f"{config.SICONFI_API}/dca?{q}", dest, "siconfi_dca",
                          meta={"exercicio": ano, "anexo": anexo, "cod_ibge": cod_ibge})
        itens.extend(data.get("items", []))
        if not ja_tinha:
            time.sleep(pausa)  # respeitar limite de requisições da API
        if not data.get("hasMore"):
            break
        offset += len(data.get("items", [])) or 1
        pagina += 1
    df = pd.DataFrame(itens)
    if not df.empty:
        df["cod_ibge"] = df["cod_ibge"].astype(str).str.zfill(7)
        df["valor"] = pd.to_numeric(df["valor"], errors="coerce")
    return df


# ---------------------------------------------------------------- Tesouro Transparente (FPM distribuído)
def tesouro_pacote(chave: str, anos: list[int] | None = None) -> list[Path]:
    pkg = config.TESOURO_PACOTES[chave]
    meta = fetch_json(config.TESOURO_CKAN.format(pkg=pkg), config.RAW / "tesouro" / f"{pkg}_package.json",
                      f"tesouro_{chave}_meta", reuse=False)
    paths = []
    for res in meta["result"]["resources"]:
        url = res.get("url")
        if not url:
            continue
        if anos is not None:
            # só arquivos mensais AAAAMM dos anos pedidos, mais os metadados
            m = re.search(r"(\d{4})(\d{2})\.csv", res.get("name") or "")
            if not (m and int(m.group(1)) in anos) and (res.get("format") or "").upper() != "PDF":
                continue
        nome = re.sub(r"[^\w.\-]", "_", Path(urllib.parse.urlparse(url).path).name) or res["id"]
        try:
            paths.append(fetch(url, config.RAW / "tesouro" / pkg / nome, f"tesouro_{chave}",
                               meta={"recurso": res.get("name"), "atualizado": res.get("last_modified")}))
        except SourceUnavailable:
            continue
    return paths


# ---------------------------------------------------------------- IPS Brasil 2026
def ips_arquivos() -> list[Path]:
    """Arquivos de dados do IPS colocados em raw/ips/ (download manual ou automático).

    Registra cada arquivo no manifesto. A leitura estruturada (57 indicadores,
    12 componentes, 3 dimensões) é feita em `ips_ler`, depois de inspecionar o layout.
    """
    from .fetch import sha256, _append, MANIFEST_FILE, _now
    d = config.IPS_RAW_DIR
    arquivos = sorted(p for p in d.glob("*") if p.suffix.lower() in {".xlsx", ".xls", ".csv", ".zip"}) if d.exists() else []
    if not arquivos:
        record_blocker("ips_brasil_2026", config.IPS_SITE,
                       "Nenhum arquivo de dados em raw/ips/; site não acessível deste ambiente")
        raise SourceUnavailable("IPS Brasil 2026: sem arquivo de dados")
    for p in arquivos:
        _append(MANIFEST_FILE, {"fonte": "ips_brasil_2026", "url": config.IPS_SITE, "arquivo": str(p.relative_to(config.ROOT)),
                                "bytes": p.stat().st_size, "sha256": sha256(p), "acesso_utc": _now(),
                                "obs": "arquivo colocado em raw/ips/"})
    return arquivos


def ips_ler(arquivos: list[Path]) -> dict[str, pd.DataFrame]:
    """Lê todas as abas/arquivos sem transformar; a padronização exige inspeção do layout."""
    out = {}
    for p in arquivos:
        if p.suffix.lower() == ".csv":
            out[p.stem] = pd.read_csv(p, dtype=str)
        elif p.suffix.lower() in {".xlsx", ".xls"}:
            for aba, df in pd.read_excel(p, sheet_name=None, dtype=str).items():
                out[f"{p.stem}__{aba}"] = df
    return out


def _norm(txt: str) -> str:
    import unicodedata
    t = unicodedata.normalize("NFKD", str(txt)).encode("ascii", "ignore").decode().lower()
    t = re.sub(r"[^a-z0-9 ]", " ", t.replace("'", "").replace("-", " "))
    return re.sub(r"\s+", " ", t).strip()


def ips_2026(municipios: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """IPS Brasil 2026 (exportação oficial em CSV), ligado ao código IBGE por nome + UF.

    Devolve (tabela, auditoria). A auditoria lista linhas do IPS sem par na lista
    do IBGE e municípios do IBGE sem nota no IPS; nenhuma ligação é adivinhada.
    """
    p = fetch(config.IPS_EXPORT_2026, config.IPS_RAW_DIR / "ips_brasil_2026_export.csv", "ips_brasil_2026",
              meta={"edicao": 2026, "obs": "exportação CSV de /explore/data sem filtro"})
    df = pd.read_csv(p, dtype=str, encoding="utf-8-sig")
    if df.shape[1] != 78:
        raise ValueError(f"IPS: esperadas 78 colunas (57 indicadores + 12 componentes + 3 dimensões + extras), vieram {df.shape[1]}")
    num = df.columns[2:]
    for c in num:
        df[c] = pd.to_numeric(df[c].replace({"-": None, "": None}), errors="coerce")
    df["_k"] = df["Município"].map(_norm) + "|" + df["UF"].str.upper()
    m = municipios.assign(_k=municipios["municipio"].map(_norm) + "|" + municipios["uf"])
    if m["_k"].duplicated().any() or df["_k"].duplicated().any():
        raise ValueError("IPS: chave nome+UF duplicada; ligação ambígua")
    out = df.merge(m[["_k", "cod_ibge"]], on="_k", how="left")
    # Correspondência explícita para grafias/nomes divergentes (arquivo versionado e auditável).
    corr = pd.read_csv(Path(__file__).with_name("ips_correspondencia_nomes.csv"), dtype=str)
    corr["_k"] = corr["municipio_ips"].map(_norm) + "|" + corr["uf"]
    mapa = dict(zip(corr["_k"], corr["cod_ibge"]))
    falt = out["cod_ibge"].isna()
    out.loc[falt, "cod_ibge"] = out.loc[falt, "_k"].map(mapa)
    out["ligacao"] = "nome+UF"
    out.loc[falt & out["cod_ibge"].notna(), "ligacao"] = "correspondência manual (ips_correspondencia_nomes.csv)"
    if out["cod_ibge"].duplicated(keep=False).loc[out["cod_ibge"].notna()].any():
        raise ValueError("IPS: código IBGE atribuído a mais de uma linha")
    sem_par_ips = out[out["cod_ibge"].isna()][["Município", "UF"]].assign(problema="linha do IPS sem par no IBGE")
    sem_ips = m[~m["cod_ibge"].isin(out["cod_ibge"])][["municipio", "uf", "cod_ibge"]].rename(
        columns={"municipio": "Município", "uf": "UF"}).assign(problema="município do IBGE sem nota no IPS 2026")
    audit = pd.concat([sem_par_ips, sem_ips], ignore_index=True)
    out = out.drop(columns="_k")
    return out, audit


def tesouro_transferencias_ler(municipios: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Lê os CSVs mensais de transferências constitucionais (Tesouro Transparente).

    O mês de referência é o do conteúdo (colunas ANO e Mês), não o do nome do arquivo.
    Linhas idênticas repetidas em arquivos diferentes são contadas uma vez.
    Devolve (transferências tidy, cobertura por mês, auditoria da ligação nome+UF).
    """
    d = config.RAW / "tesouro" / config.TESOURO_PACOTES["transferencias_constitucionais"]
    partes = []
    for p in sorted(d.glob("*.csv*")):
        if p.name.endswith(".part"):
            continue
        df = pd.read_csv(p, sep=";", encoding="latin1", dtype=str)
        df = df.loc[:, ~df.columns.str.startswith("Unnamed")]
        df.columns = [c.strip() for c in df.columns]
        df = df.rename(columns={"Ano": "ANO"})  # um arquivo usa "Ano"
        df["arquivo"] = p.name
        partes.append(df)
    t = pd.concat(partes, ignore_index=True)
    t.columns = [c.strip() for c in t.columns]
    sem_ref = t["ANO"].isna() | t["Mês"].isna() | t["Item transferência"].isna()
    if sem_ref.any():
        t.loc[sem_ref].to_csv(config.INTERIM / "tesouro_transferencias_linhas_descartadas.csv", index=False)
    t = t[~sem_ref]
    dec = ["1º Decêndio", "2º Decêndio", "3º Decêndio"]
    for c in dec:
        t[c] = pd.to_numeric(t[c], errors="coerce")
    chave = ["Município", "UF", "ANO", "Mês", "Item transferência", "Transferência"] + dec
    antes = len(t)
    t = t.drop_duplicates(subset=chave)
    t["valor_mes"] = t[dec].sum(axis=1, min_count=1)
    t["ano"] = t["ANO"].astype(int)
    t["mes"] = t["Mês"].astype(int)
    # ligação ao IBGE
    m = municipios.assign(_k=municipios["municipio"].map(_norm) + "|" + municipios["uf"])
    corr = pd.read_csv(Path(__file__).with_name("ips_correspondencia_nomes.csv"), dtype=str)
    mapa = dict(zip(corr["municipio_ips"].map(_norm) + "|" + corr["uf"], corr["cod_ibge"]))
    t["_k"] = t["Município"].map(_norm) + "|" + t["UF"].str.upper()
    t = t.merge(m[["_k", "cod_ibge"]], on="_k", how="left")
    falt = t["cod_ibge"].isna()
    t.loc[falt, "cod_ibge"] = t.loc[falt, "_k"].map(mapa)
    # Grafias variantes: dentro da mesma UF, só entre municípios do IBGE ainda sem par,
    # aceitando similaridade >= 0.85. Cada par aceito fica registrado para conferência.
    import difflib
    usados = set(t["cod_ibge"].dropna())
    livres = m[~m["cod_ibge"].isin(usados)]
    pares = []
    for (nome, uf), _ in t[t["cod_ibge"].isna()].groupby(["Município", "UF"]):
        cand = livres[livres["uf"] == uf]
        sc = sorted(((difflib.SequenceMatcher(None, _norm(nome), _norm(x)).ratio(), x, c)
                     for x, c in zip(cand["municipio"], cand["cod_ibge"])), reverse=True)
        if sc and sc[0][0] >= 0.85 and (len(sc) == 1 or sc[1][0] < sc[0][0]):
            pares.append({"municipio_fonte": nome, "uf": uf, "municipio_ibge": sc[0][1],
                          "cod_ibge": sc[0][2], "similaridade": round(sc[0][0], 3)})
    pares = pd.DataFrame(pares, columns=["municipio_fonte", "uf", "municipio_ibge", "cod_ibge", "similaridade"])
    if pares["cod_ibge"].duplicated().any():
        pares = pares[~pares["cod_ibge"].duplicated(keep=False)]  # ambíguos ficam sem ligação
    pares.to_csv(config.INTERIM / "tesouro_correspondencia_nomes_auto.csv", index=False)
    mapa2 = {f"{_norm(r.municipio_fonte)}|{r.uf}": r.cod_ibge for r in pares.itertuples()}
    falt = t["cod_ibge"].isna()
    t.loc[falt, "cod_ibge"] = t.loc[falt, "_k"].map(mapa2)
    # Nomes antigos (renomeações): liga o nome sem par ao único município do IBGE na mesma UF
    # cujos meses na série são exatamente complementares (sem sobreposição e somando a
    # cobertura completa do portal). Evidência registrada em tesouro_correspondencia_complementar.csv.
    t["_am"] = t["ano"] * 100 + t["mes"]
    todos = set(t["_am"])
    meses_cod = t.dropna(subset=["cod_ibge"]).groupby("cod_ibge")["_am"].agg(set)
    uf_cod = dict(zip(m["cod_ibge"], m["uf"]))
    comp = []
    for (nome, uf), g in t[t["cod_ibge"].isna()].groupby(["Município", "UF"]):
        ms = set(g["_am"])
        cands = [c for c, mc in meses_cod.items() if uf_cod.get(c) == uf and not (mc & ms) and (mc | ms) == todos]
        if len(cands) == 1:
            comp.append({"municipio_fonte": nome, "uf": uf, "cod_ibge": cands[0],
                         "municipio_ibge": m.set_index("cod_ibge").at[cands[0], "municipio"],
                         "meses_nome_antigo": len(ms), "meses_nome_atual": len(meses_cod[cands[0]])})
    comp = pd.DataFrame(comp)
    comp.to_csv(config.INTERIM / "tesouro_correspondencia_complementar.csv", index=False)
    if not comp.empty:
        mapa3 = {f"{_norm(r.municipio_fonte)}|{r.uf}": r.cod_ibge for r in comp.itertuples()}
        falt = t["cod_ibge"].isna()
        t.loc[falt, "cod_ibge"] = t.loc[falt, "_k"].map(mapa3)
    t = t.drop(columns="_am")
    audit = (t[t["cod_ibge"].isna()].groupby(["Município", "UF"])
             .agg(linhas=("ano", "size"), primeiro=("ano", "min"), ultimo=("ano", "max")).reset_index())
    cobertura = (t.groupby(["ano", "mes"]).agg(municipios=("_k", "nunique"), linhas=("_k", "size"),
                 arquivos=("arquivo", lambda x: ",".join(sorted(set(x))))).reset_index())
    cobertura.attrs["duplicadas_removidas"] = antes - len(t)
    out = t[["cod_ibge", "Município", "UF", "ano", "mes", "Item transferência", "Transferência",
             *dec, "valor_mes", "arquivo"]].rename(columns={"Município": "municipio_fonte", "UF": "uf",
             "Item transferência": "item", "Transferência": "transferencia"})
    return out, cobertura, audit
