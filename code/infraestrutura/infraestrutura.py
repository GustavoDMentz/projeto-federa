"""Infraestrutura pública por dono: unidades de saúde, leitos do SUS e escolas de cada município, separados entre município, Estado e União (2024).

Definição escolhida por quem conduz o projeto em 1º/01/2027: "equipamentos por dono".
Nada é estimado. Zero só entra quando a fonte permite dizer que é zero; o resto fica vazio e vai para a tabela de lacunas.

Uso:  python3 -B code/infraestrutura/infraestrutura.py coletar   baixa as fontes para raw/infraestrutura e registra no manifesto
      python3 -B code/infraestrutura/infraestrutura.py montar    refaz processed/infraestrutura a partir de raw/ (sem internet)"""
from __future__ import annotations
import gzip, hashlib, json, os, sys, urllib.request, zipfile
from pathlib import Path
import pandas as pd

AQUI = Path(__file__).resolve().parents[2]                       # onde se grava
BASE = Path(os.environ.get("FEDERA_ROOT", AQUI))                 # onde está a base do projeto
RAW, SAI, MANIF = AQUI / "raw/infraestrutura", AQUI / "processed/infraestrutura", AQUI / "manifest/manifest.jsonl"
sys.path.insert(0, str(BASE / "code"))

ANO = 2024
FAIXAS = ["até 5 mil", "5 a 10,2 mil", "10,2 a 17 mil", "17 a 30,6 mil", "30,6 a 50,9 mil", "50,9 a 101,9 mil", "101,9 a 156,2 mil", "156,2 a 500 mil", "mais de 500 mil"]
IBGE = "https://servicodados.ibge.gov.br/api/v1/pesquisas/13"
DEF = "cnes/cnv/estabbr.def"
ARQ = "stbr2412.dbf"                                             # dezembro de 2024, o mesmo mês dos leitos
CNES_ZIP = "https://s3.sa-east-1.amazonaws.com/ckan.saude.gov.br/CNES/cnes_estabelecimentos_csv.zip"

# --- donos ---------------------------------------------------------------------------------------------------------------------
ESFERA = {"Administração Pública Municipal": "municipal", "Administração Pública Estadual ou Distrito Federal": "estadual", "Administração Pública Federal": "federal",
          "Empresa Pública ou Sociedade de Economia Mista": "empresa_publica", "Administração Pública - Outros": "consorcio", "Entidades sem Fins Lucrativos": "sem_fins_lucrativos", "Demais Entidades Empresariais": "empresas"}
PUBLICOS = ["municipal", "estadual", "federal", "empresa_publica", "consorcio"]
# --- grupos de unidades com atendimento ao público em lugar fixo ---------------------------------------------------------------
GRUPOS = {
    "ubs": ["POSTO DE SAUDE", "CENTRO DE SAUDE/UNIDADE BASICA"],
    "saude_indigena": ["UNIDADE DE ATENCAO A SAUDE INDIGENA"],
    "hospital": ["HOSPITAL GERAL", "HOSPITAL ESPECIALIZADO"],
    "hospital_pequeno": ["UNIDADE MISTA", "HOSPITAL/DIA - ISOLADO", "CENTRO DE PARTO NORMAL - ISOLADO"],
    "urgencia": ["PRONTO ATENDIMENTO", "PRONTO SOCORRO GERAL", "PRONTO SOCORRO ESPECIALIZADO"],
    "caps": ["CENTRO DE ATENCAO PSICOSSOCIAL"],
    "especialidades": ["POLICLINICA", "CLINICA/CENTRO DE ESPECIALIDADE", "CONSULTORIO ISOLADO"],
    "exames": ["UNIDADE DE APOIO DIAGNOSE E TERAPIA (SADT ISOLADO)", "LABORATORIO DE SAUDE PUBLICA", "LABORATORIO CENTRAL DE SAUDE PUBLICA LACEN", "CENTRO DE ATENCAO HEMOTERAPIA E OU HEMATOLOGICA"],
    "outros_atendimento": ["FARMACIA", "CENTRO DE IMUNIZACAO", "POLO ACADEMIA DA SAUDE", "POLO DE PREVENCAO DE DOENCAS E AGRAVOS E PROMOCAO DA SAUDE", "OFICINA ORTOPEDICA", "UNIDADE DE ATENCAO EM REGIME RESIDENCIAL"],
}
NOMES = {"ubs": "Postos e unidades básicas de saúde", "saude_indigena": "Unidades de saúde indígena", "hospital": "Hospitais gerais e especializados", "hospital_pequeno": "Unidades mistas, hospitais-dia e centros de parto",
         "urgencia": "Prontos atendimentos e prontos-socorros", "caps": "Centros de atenção psicossocial", "especialidades": "Policlínicas, clínicas de especialidade e consultórios", "exames": "Exames, laboratórios e bancos de sangue",
         "outros_atendimento": "Farmácias, vacinação, academias da saúde e outros"}
# ficam na tabela longa, fora da contagem de equipamentos: não atendem o público em lugar fixo
FORA = {"UNIDADE MOVEL FLUVIAL": "móvel", "UNIDADE MOVEL TERRESTRE": "móvel", "UNIDADE MOVEL DE NIVEL PRE-HOSPITALAR NA AREA DE URGENCIA": "móvel (ambulância)", "SERVICO DE ATENCAO DOMICILIAR ISOLADO(HOME CARE)": "atendimento em casa",
        "UNIDADE DE VIGILANCIA EM SAUDE": "administração", "CENTRAL DE GESTAO EM SAUDE": "administração", "CENTRAL DE REGULACAO MEDICA DAS URGENCIAS": "administração", "CENTRAL DE REGULACAO DO ACESSO": "administração",
        "CENTRAL DE NOTIFICACAO,CAPTACAO E DISTRIB DE ORGAOS ESTADUAL": "administração", "CENTRAL DE ABASTECIMENTO": "depósito", "TELESSAUDE": "a distância", "CENTRO DE APOIO A SAUDE DA FAMILIA": "equipe de apoio, sem porta própria",
        "COOPERATIVA OU EMPRESA DE CESSAO DE TRABALHADORES NA SAUDE": "fornece pessoal"}
# --- escolas (indicadores da pesquisa 13 do IBGE, que republica a Sinopse do Inep) ----------------------------------------------
DONOS_ESC = ["municipal", "estadual", "federal", "privada"]
ESCOLAS = {"creche": [77895, 77896, 77897, 77898], "pre_escola": [5946, 5947, 5948, 5949], "anos_iniciais": [78053, 78054, 78055, 78056], "anos_finais": [78057, 78058, 78059, 78060]}
ESC_TOTAL = {"creche": 77894, "pre_escola": 5945, "fundamental": 5950, "anos_iniciais": 77927, "anos_finais": 77928, "medio": 5955}
MEDIO = {"municipal": [77977, 77981, 77985, 77989, 77993], "estadual": [77978, 77982, 77986, 77990, 77994], "federal": [77979, 77983, 77987, 77991, 77995], "privada": [77980, 77984, 77988, 77992, 77996]}
MEDIO_TOTAL = 5913


def _http(u):
    r = urllib.request.urlopen(urllib.request.Request(u, headers={"Accept-Encoding": "gzip"}), timeout=120); b = r.read()
    return gzip.decompress(b) if b[:2] == b"\x1f\x8b" else b


def _manifesto(p, fonte, url, obs):
    from federa.fetch import _now
    MANIF.parent.mkdir(parents=True, exist_ok=True); a = str(p.relative_to(AQUI)); v = [l for l in MANIF.read_text(encoding="utf-8").splitlines() if json.loads(l)["arquivo"] != a] if MANIF.exists() else []
    v.append(json.dumps({"fonte": fonte, "url": url, "arquivo": a, "bytes": p.stat().st_size, "sha256": hashlib.sha256(p.read_bytes()).hexdigest(), "http_status": 200, "acesso_utc": _now(), "obs": obs, "fase": "infraestrutura"}, ensure_ascii=False))
    MANIF.write_text("\n".join(v) + "\n", encoding="utf-8")


def coletar():
    RAW.mkdir(parents=True, exist_ok=True)
    # 1. escolas: um pedido com todos os municípios, mais o total do Brasil publicado pela fonte
    ids = [x for l in ESCOLAS.values() for x in l] + list(ESC_TOTAL.values()) + [x for l in MEDIO.values() for x in l] + [MEDIO_TOTAL]; partes = []; u0 = f"{IBGE}/periodos/{ANO}/indicadores/{{}}/resultados/{{}}"
    for loc in ("xxxxxx", "53", "0"):                            # xxxxxx = todos os municípios; 53 = Distrito Federal, que a fonte só publica como Estado; 0 = Brasil
        for i in range(0, len(ids), 12): partes.append({"localidades": loc, "resposta": json.loads(_http(u0.format("%7C".join(map(str, ids[i:i + 12])), loc)))})
    per = [q for x in json.loads(_http(IBGE.rsplit("/", 1)[0])) if x["id"] == 13 for q in x["periodos"] if q["periodo"] == str(ANO)]
    p = RAW / f"ibge_pesquisa13_escolas_{ANO}.json.gz"; p.write_bytes(gzip.compress(json.dumps({"periodo": per, "partes": partes}, ensure_ascii=False).encode("utf-8"), mtime=0))
    _manifesto(p, "ibge_pesquisa13_censo_escolar", u0.format("<indicadores>", "xxxxxx"), "respostas da API reunidas sem alteração; o IBGE republica a Sinopse Estatística da Educação Básica 2024, do Inep")
    # 2. unidades de saúde: município x tipo, uma tabela por esfera jurídica
    from federa import fase4_datasus as F
    F.BASE = os.environ.get("FEDERA_TABNET_BASE", F.BASE); val = {t: v for v, t in F.form(DEF)["SEsfera_Jurídica"]}; L = []
    def uma(e): return e, F.consulta(DEF, "Município", "Tipo_de_Estabelecimento", ["Quantidade"], {"SEsfera_Jurídica": [val[e]]} if e != "TODAS" else None, arq=[ARQ])
    for e, t in F.todos(uma, [*ESFERA, "TODAS"], 4): L.append(t.rename(columns={"Município": "municipio_cnes"}).melt("municipio_cnes", var_name="tipo", value_name="quantidade").assign(esfera=e))
    d = pd.concat(L); d = d[d.quantidade > 0][["esfera", "municipio_cnes", "tipo", "quantidade"]]; d["quantidade"] = d.quantidade.astype(int)
    p = RAW / "cnes_estabelecimentos_dez2024.parquet"; d.to_parquet(p, index=False); _manifesto(p, "datasus_tabnet_cnes", F.BASE + "tabcgi.exe?" + DEF, "TabNet, dez/2024: município x tipo de estabelecimento, uma consulta por esfera jurídica e uma sem filtro; linhas Total mantidas para conferência")
    p = RAW / "cnes_tipo_x_esfera_dez2024.parquet"; F.consulta(DEF, "Tipo_de_Estabelecimento", "Esfera_Jurídica", ["Quantidade"], arq=[ARQ]).to_parquet(p, index=False); _manifesto(p, "datasus_tabnet_cnes", F.BASE + "tabcgi.exe?" + DEF, "TabNet, dez/2024: tipo de estabelecimento x esfera jurídica, Brasil; serve de conferência")
    # 3. hospitais de empresa pública, um a um, para ver de qual governo é a empresa
    z = Path(os.environ["CNES_ZIP"]) if "CNES_ZIP" in os.environ else None; b = z.read_bytes() if z else _http(CNES_ZIP); import io
    with zipfile.ZipFile(io.BytesIO(b)) as zf: c = pd.read_csv(zf.open(zf.namelist()[0]), sep=";", dtype=str, encoding="latin-1", usecols=["CO_CNES", "CO_IBGE", "NO_RAZAO_SOCIAL", "NO_FANTASIA", "TP_UNIDADE", "CO_NATUREZA_JUR", "CO_MOTIVO_DESAB"])
    c = c[c.CO_NATUREZA_JUR.isin(["2011", "2038"]) & pd.to_numeric(c.TP_UNIDADE, errors="coerce").isin([5, 7]) & c.CO_MOTIVO_DESAB.isna()].drop(columns="CO_MOTIVO_DESAB").sort_values("CO_CNES")
    p = RAW / "cnes_hospitais_empresa_publica.csv"; c.to_csv(p, index=False); _manifesto(p, "saude_dados_abertos_cnes", CNES_ZIP, f"recorte do cadastro de dez/2026 (arquivo original: {len(b)} bytes, sha256 {hashlib.sha256(b).hexdigest()}): hospitais ativos com natureza jurídica 201-1 ou 203-8, sem endereço, telefone ou e-mail")


def _num(s):
    """Códigos do IBGE: '-' é zero de verdade; '...', '..' e 'X' são dado não disponível ou oculto e ficam vazios."""
    s = s.astype(str).str.strip(); ruim = ~(s.str.fullmatch(r"\d+") | s.isin(["-", "...", "..", "X", "x", "None", "nan"]))
    if ruim.any(): raise ValueError(f"valor que não conheço: {s[ruim].unique()[:5]}")
    return pd.to_numeric(s.where(s != "-", "0"), errors="coerce").astype("Int64")


def _grava(d, n): SAI.mkdir(parents=True, exist_ok=True); d.to_parquet(SAI / f"{n}.parquet", index=False); d.to_csv(SAI / f"{n}.csv", index=False)


def montar():
    m = pd.read_parquet(BASE / "processed/base_municipal_consolidada.parquet", columns=["cod_ibge", "municipio", "uf", "regiao"]); m["cod_ibge"] = m.cod_ibge.astype(int); m["cod6"] = m.cod_ibge // 10
    a = pd.read_parquet(BASE / "processed/painel_municipal_anual.parquet"); a = a[a.ano == ANO]; m["pop2024"] = m.cod_ibge.map(a.set_index(a.cod_ibge.astype(int)).populacao).astype("Int64"); assert m.cod6.is_unique and len(m) == 5571
    f = pd.read_parquet(BASE / "processed/fase2/indicadores_municipais.parquet", columns=["cod_ibge", "faixa"]); m["faixa"] = m.cod_ibge.map(f.set_index(f.cod_ibge.astype(int)).faixa)      # as faixas dos relatórios, pela população de 2025
    LAC = []
    # ---- saúde
    d = pd.read_parquet(RAW / "cnes_estabelecimentos_dez2024.parquet"); d = d[(d.municipio_cnes != "Total") & (d.tipo != "Total")].copy(); d["cod6"] = d.municipio_cnes.str[:6].astype(int); g = {t: k for k, l in GRUPOS.items() for t in l}
    falta = set(d.tipo) - set(g) - set(FORA); assert not falta, falta
    d["grupo"] = d.tipo.map(g); d["dono"] = d.esfera.map(ESFERA); tem = set(d[d.esfera == "TODAS"].cod6); assert not (set(d.cod6) - set(m.cod6)), set(d.cod6) - set(m.cod6)
    l = d[d.esfera != "TODAS"]; lon = l.merge(m[["cod6", "cod_ibge", "municipio", "uf"]], on="cod6")[["cod_ibge", "municipio", "uf", "dono", "grupo", "tipo", "quantidade"]].sort_values(["cod_ibge", "dono", "tipo"]); lon["grupo"] = lon.grupo.fillna("fora_da_contagem"); _grava(lon, "saude_por_tipo_e_dono")
    w = l.dropna(subset=["grupo"]).pivot_table(index="cod6", columns=["grupo", "dono"], values="quantidade", aggfunc="sum"); T = m.copy(); cad = T.cod6.isin(tem)
    def col(k, o): return T.cod6.map(w[(k, o)] if (k, o) in w else pd.Series(dtype=float)).fillna(0).where(cad).astype("Int64")
    for k in GRUPOS:
        for o in PUBLICOS: T[f"{k}__{o}"] = col(k, o)
    for o in PUBLICOS: T[f"saude__{o}"] = sum(T[f"{k}__{o}"] for k in GRUPOS)
    for o in ("sem_fins_lucrativos", "empresas"): T[f"hospital__{o}"] = col("hospital", o)
    LAC += [dict(cod_ibge=r.cod_ibge, municipio=r.municipio, uf=r.uf, bloco="unidades de saúde", motivo="sem nenhum estabelecimento no CNES de dez/2024 com este código") for r in T[~cad].itertuples()]
    z = cad & (T[[f"ubs__{o}" for o in PUBLICOS]].sum(axis=1) == 0); LAC += [dict(cod_ibge=r.cod_ibge, municipio=r.municipio, uf=r.uf, bloco="unidades de saúde", motivo="o cadastro de dez/2024 não traz nenhum posto ou unidade básica; o zero foi mantido, mas pode ser falha de registro") for r in T[z].itertuples()]
    # ---- leitos do SUS (já estavam no projeto)
    b = pd.read_parquet(BASE / "raw/datasus/cnes_leitos_sus_dez2024.parquet").set_index("cod6"); b.index = b.index.astype(int)
    for e, o in ESFERA.items(): T[f"leitos_sus__{o}"] = T.cod6.map(b[e]).fillna(0).where(cad).astype("Int64")      # a fonte só lista quem tem leito; cidade com cadastro e fora da lista tem zero
    # ---- escolas
    j = json.loads(gzip.decompress((RAW / f"ibge_pesquisa13_escolas_{ANO}.json.gz").read_bytes())); R = pd.DataFrame([(x["id"], r["localidade"], r["res"].get(str(ANO))) for p in j["partes"] for x in p["resposta"] for r in x["res"]], columns=["id", "loc", "v"])
    assert not R.duplicated(["id", "loc"]).any(); R["v"] = _num(R.v); BR = R[R["loc"] == "0"].set_index("id").v; E = R[R["loc"] != "0"].assign(cod6=lambda t: t["loc"].replace("53", "530010").astype(int)).pivot(index="cod6", columns="id", values="v"); assert not (set(E.index) - set(m.cod6))
    # Brasília: o Distrito Federal tem um só município na lista do IBGE, então a linha do DF é a da cidade (a soma dos municípios com ela tem de dar o Brasil)
    for k, I in ESCOLAS.items():
        for o, i in zip(DONOS_ESC, I): T[f"escolas_{k}__{o}"] = T.cod6.map(E[i]).astype("Int64")
    for k, i in ESC_TOTAL.items(): T[f"escolas_{k}__total"] = T.cod6.map(E[i]).astype("Int64")
    for o, I in MEDIO.items(): T[f"matriculas_medio__{o}"] = T.cod6.map(E[I].sum(axis=1, min_count=len(I))).astype("Int64")
    T["matriculas_medio__total"] = T.cod6.map(E[MEDIO_TOTAL]).astype("Int64"); ec = [c for c in T if c.startswith(("escolas_", "matriculas_"))]
    for r in T[T[ec].isna().any(axis=1)].itertuples():
        v = T.loc[r.Index, ec]; LAC.append(dict(cod_ibge=r.cod_ibge, municipio=r.municipio, uf=r.uf, bloco="escolas", motivo="município fora da tabela de 2024 da fonte" if v.isna().all() else "valor não disponível na fonte em: " + ", ".join(v[v.isna()].index)))
    T = T.drop(columns="cod6").copy(); _grava(T, "infraestrutura_municipal"); L = pd.DataFrame(LAC, columns=["cod_ibge", "municipio", "uf", "bloco", "motivo"]); _grava(L, "lacunas")
    # ---- hospitais de empresa pública
    h = pd.read_csv(RAW / "cnes_hospitais_empresa_publica.csv", dtype=str); u = h.NO_RAZAO_SOCIAL.str.contains("EMPRESA BRASILEIRA DE SERVICOS HOSPITALARES|GRUPO HOSPITALAR CONCEICAO|^HOSPITAL DE CLINICAS DE PORTO ALEGRE|^UAA HOSPITAL DE CLINICAS DE PORTO ALEGRE")
    v = (h.NO_RAZAO_SOCIAL + " " + h.NO_FANTASIA).str.contains("MUNICIPAL"); assert not (u & v).any()
    h["governo"] = ["União" if a else "município" if b else "não identificado pelo nome" for a, b in zip(u, v)]; n = m.set_index("cod6"); h["municipio"] = h.CO_IBGE.astype(int).map(n.municipio); h["uf"] = h.CO_IBGE.astype(int).map(n.uf); h["cod_ibge"] = h.CO_IBGE.astype(int).map(n.cod_ibge)
    _grava(h.rename(columns={"CO_CNES": "cnes", "NO_RAZAO_SOCIAL": "razao_social", "NO_FANTASIA": "nome"})[["cnes", "cod_ibge", "municipio", "uf", "nome", "razao_social", "governo"]], "hospitais_empresa_publica")
    # ---- conferência com os totais que as próprias fontes publicam
    X = pd.read_parquet(RAW / "cnes_tipo_x_esfera_dez2024.parquet").set_index("Tipo de Estabelecimento"); C = []
    for k, t in GRUPOS.items():
        for e, o in ESFERA.items():
            if f"{k}__{o}" in T: C.append((f"{k}__{o}", int(T[f"{k}__{o}"].sum()), int(X.loc[t, e].sum()), "TabNet, tabela Brasil"))
    for e, o in ESFERA.items(): C.append((f"leitos_sus__{o}", int(T[f"leitos_sus__{o}"].sum()), int(b[e].sum()), "TabNet, soma da fonte"))
    for k, I in ESCOLAS.items():
        for o, i in zip(DONOS_ESC, I): C.append((f"escolas_{k}__{o}", int(T[f"escolas_{k}__{o}"].sum()), int(BR[i]), "IBGE, linha Brasil"))
    for k, i in ESC_TOTAL.items(): C.append((f"escolas_{k}__total", int(T[f"escolas_{k}__total"].sum()), int(BR[i]), "IBGE, linha Brasil"))
    for o, I in MEDIO.items(): C.append((f"matriculas_medio__{o}", int(T[f"matriculas_medio__{o}"].sum()), int(BR[I].sum()), "IBGE, linha Brasil"))
    C.append(("matriculas_medio__total", int(T.matriculas_medio__total.sum()), int(BR[MEDIO_TOTAL]), "IBGE, linha Brasil")); C = pd.DataFrame(C, columns=["coluna", "soma_dos_municipios", "total_da_fonte", "fonte_do_total"]); C["diferenca"] = C.soma_dos_municipios - C.total_da_fonte; _grava(C, "conferencia_totais")
    # ---- resumos
    def resumo(g, nome):
        r = []
        for k, t in g:
            p = t.pop2024.astype(float).sum(); x = dict(grupo=k, municipios=len(t), populacao=p)
            for c in ("ubs", "hospital", "urgencia", "caps", "leitos_sus"):
                for o in PUBLICOS: x[f"{c}__{o}"] = float(t[f"{c}__{o}"].astype(float).sum()); x[f"cidades_com_{c}__{o}"] = int((t[f"{c}__{o}"].fillna(0) > 0).sum())
                x[f"cidades_com_{c}__publico"] = int((t[[f"{c}__{o}" for o in PUBLICOS]].fillna(0).sum(axis=1) > 0).sum()); x[f"{c}_publico_por_100mil"] = 1e5 * sum(x[f"{c}__{o}"] for o in PUBLICOS) / p
                x[f"{c}__publico"] = sum(x[f"{c}__{o}"] for o in PUBLICOS)
            for o in ("sem_fins_lucrativos", "empresas"): x[f"leitos_sus__{o}"] = float(t[f"leitos_sus__{o}"].sum()); x[f"hospital__{o}"] = float(t[f"hospital__{o}"].sum())
            for c in ESCOLAS:
                for o in DONOS_ESC: x[f"escolas_{c}__{o}"] = float(t[f"escolas_{c}__{o}"].sum()); x[f"cidades_com_escolas_{c}__{o}"] = int((t[f"escolas_{c}__{o}"].fillna(0) > 0).sum())
                q = sum(x[f"escolas_{c}__{o}"] for o in DONOS_ESC[:3]); x[f"escolas_{c}_parte_municipal_pct"] = 100 * x[f"escolas_{c}__municipal"] / q if q else float("nan")
            h = t[[f"hospital__{o}" for o in PUBLICOS]].fillna(0).sum(axis=1); sf = t.hospital__sem_fins_lucrativos.fillna(0) > 0; x["cidades_sem_publico_com_sem_fins"] = int(((h == 0) & sf).sum()); x["cidades_sem_publico_nem_sem_fins"] = int(((h == 0) & ~sf & t.hospital__municipal.notna()).sum())
            for o in DONOS_ESC: x[f"matriculas_medio__{o}"] = float(t[f"matriculas_medio__{o}"].sum())
            x["matriculas_medio__publico"] = sum(x[f"matriculas_medio__{o}"] for o in DONOS_ESC[:3])
            r.append(x)
        _grava(pd.DataFrame(r), nome)
    resumo([("Brasil", T)], "resumo_brasil"); resumo([(k, T[T.faixa == k]) for k in FAIXAS], "resumo_por_faixa"); resumo(list(T.groupby("regiao")), "resumo_por_regiao"); resumo(list(T.groupby("uf")), "resumo_por_estado")
    s = T.hospital__sem_fins_lucrativos > 0; pub = T[[f"hospital__{o}" for o in PUBLICOS]].sum(axis=1).where(T.hospital__municipal.notna()); H = [("com hospital do município", (T.hospital__municipal > 0)), ("com hospital do Estado", (T.hospital__estadual > 0)), ("com hospital da União", (T.hospital__federal > 0)),
        ("com hospital de empresa pública", T.hospital__empresa_publica > 0), ("com algum hospital público", pub > 0), ("em que o município é o único dono de hospital público", (pub > 0) & (pub == T.hospital__municipal)), ("sem hospital público, com hospital sem fins lucrativos", (pub == 0) & s), ("sem hospital público e sem hospital sem fins lucrativos", (pub == 0) & ~s),
        ("sem nenhum hospital geral ou especializado", (pub == 0) & ~s & (T.hospital__empresas == 0)), ("com posto ou unidade básica do município", T.ubs__municipal > 0)]
    fm, fe = T.escolas_anos_finais__municipal > 0, T.escolas_anos_finais__estadual > 0; H += [("anos finais públicos só do município", fm & ~fe), ("anos finais públicos só do Estado", fe & ~fm), ("anos finais públicos dos dois", fm & fe)]
    P = T.pop2024.astype(float); _grava(pd.DataFrame([(n, int(k.fillna(False).sum()), 100 * k.fillna(False).sum() / len(T), 100 * P[k.fillna(False).astype(bool)].sum() / P.sum()) for n, k in H], columns=["situacao", "cidades", "cidades_pct", "populacao_pct"]), "situacao_das_cidades")
    # ---- dicionário
    D = [("cod_ibge", "Código do IBGE com 7 dígitos", "código", "IBGE"), ("municipio", "Nome", "texto", "IBGE"), ("uf", "Estado", "sigla", "IBGE"), ("regiao", "Região", "texto", "IBGE"), ("pop2024", "População estimada em 1º de julho de 2024", "pessoas", "IBGE, SIDRA 6579"), ("faixa", "Faixa de habitantes usada nos relatórios, pela população de 2025", "faixa", "Projeto Federa, Fase II")]
    Q = {"municipal": "do município", "estadual": "do Estado ou do Distrito Federal", "federal": "da União (administração direta, autarquias e fundações)", "empresa_publica": "de empresa pública ou de economia mista (a fonte não diz de qual governo)", "consorcio": "de consórcio público e outros", "sem_fins_lucrativos": "de entidade sem fins lucrativos (não é pública; só contexto)", "empresas": "de empresa privada (não é pública; só contexto)", "privada": "privadas (só contexto)", "total": "de todos os donos, inclusive privados"}
    EN = {"creche": "com creche", "pre_escola": "com pré-escola", "anos_iniciais": "com os anos iniciais do fundamental", "anos_finais": "com os anos finais do fundamental", "fundamental": "com ensino fundamental", "medio": "com ensino médio"}
    for c in T.columns[6:]:
        k, o = c.split("__")
        if k == "saude": x = ("Soma dos nove grupos de unidades de saúde, " + Q[o], "unidades", "CNES, dez/2024")
        elif k == "leitos_sus": x = ("Leitos do SUS em hospitais " + Q[o], "leitos", "CNES, dez/2024")
        elif k in GRUPOS: x = (f"{NOMES[k]}, {Q[o]}. Tipos do CNES: " + "; ".join(GRUPOS[k]).capitalize(), "unidades", "CNES, dez/2024")
        elif k == "matriculas_medio": x = ("Matrículas no ensino médio em escolas " + Q[o], "matrículas", "Inep, Censo Escolar 2024, pelo IBGE")
        else: x = (f"Escolas {EN[k[8:]]}, {Q[o]}. Uma escola com mais de uma etapa aparece em cada uma", "escolas", "Inep, Censo Escolar 2024, pelo IBGE")
        D.append((c, *x))
    D = pd.DataFrame(D, columns=["coluna", "o_que_e", "unidade", "fonte"]); D["municipios_com_dado"] = [int(T[c].notna().sum()) for c in D.coluna]; assert list(D.coluna) == list(T.columns); _grava(D, "dicionario")
    print(T.shape, "| lacunas:", len(L), "| diferenças nos totais:", int((C.diferenca != 0).sum())); print(L.to_string()); print(C[C.diferenca != 0].to_string())


if __name__ == "__main__": {"coletar": coletar, "montar": montar}[sys.argv[1]]()
