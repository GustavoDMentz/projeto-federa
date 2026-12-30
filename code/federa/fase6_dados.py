"""Fase VI: fontes, painel de população e coeficientes de 2008 a 2026 e bases de análise. Não altera as fases anteriores."""
from __future__ import annotations
import json, zipfile
import numpy as np
import pandas as pd
from . import config, fpm
from .fase2_dados import moda_log, painel_limpo, carregar
from .fetch import fetch, MANIFEST_FILE

OUT = config.PROCESSED / "fase6"
RAW = fpm.RAW_POP
EST = "https://ftp.ibge.gov.br/Estimativas_de_Populacao/Estimativas_{a}/{f}"
PREV = "https://ftp.ibge.gov.br/Censos/Censo_Demografico_2022/Previa_da_Populacao/{f}"
SIDRA = "https://apisidra.ibge.gov.br/values/t/{t}/n6/in%20n3%20{uf}/v/{v}/p/{p}{c}?formato=json"
# ano de referência da população -> arquivo do IBGE (a população de um ano fixa o FPM do ano seguinte)
ARQ = {2006: ("UF_Municipio.zip", "tcu2006.zip"), 2008: ("UF_Municipio.zip", "dou2008.zip"), 2009: ("UF_Municipio.zip", "tcu2009.zip"),
       2011: ("tab_Municipios_TCU.zip", "tcu2011.zip"), 2012: ("estimativa_2012_TCU_20170614.xls", "tcu2012.xls"),
       2013: ("estimativa_2013_TCU_20170614.xls", "tcu2013.xls"), 2014: ("estimativa_TCU_2014_20170614.xls", "tcu2014.xls"),
       2015: ("estimativa_TCU_2015_20170614.xls", "tcu2015.xls"), 2016: ("estimativa_TCU_2016_20170614.xls", "tcu2016.xls"),
       2017: ("POP2017_20220905.xls", "tcu2017.xls")}
ANTIGOS = {2018: "POP2018_20220905.xls", 2019: "POP2019_20220905.xls", 2020: "POP2020_20220905.xls", 2021: "POP2021_20240624.xls",
           2024: "POP2024_20241230.xls", 2025: "POP2025_20260828.xls"}
UFS = [11, 12, 13, 14, 15, 16, 17, 21, 22, 23, 24, 25, 26, 27, 28, 29, 31, 32, 33, 35, 41, 42, 43, 50, 51, 52, 53]
ANOS_FPM = [*range(2007, 2023), 2024, 2025]            # exercícios do FPM com população de referência única
L15 = fpm.LIMIARES[:15]                                # limites até 129.048 + 142.632 ficam na Reserva: usa coeficiente < 3,8


def salvar(df, nome):
    OUT.mkdir(parents=True, exist_ok=True); df.to_parquet(OUT / f"{nome}.parquet", index=False); df.to_csv(OUT / f"{nome}.csv", index=False); return df


def ler(nome): return pd.read_parquet(OUT / f"{nome}.parquet")


def fontes():
    m = {"fase": "VI"}
    for a, (f, d) in ARQ.items(): fetch(EST.format(a=a, f=f), RAW / d, "ibge_populacao_tcu", meta=m)
    fetch(PREV.format(f="POP2022_Municipios_20230622.xls"), RAW / "previa_censo2022.xls", "ibge_previa_censo2022", meta=m)
    fetch(PREV.format(f="Nota_Metodologica_Previa_Populacao_Municipios_CD2022.pdf"), RAW / "previa_censo2022_nota.pdf", "ibge_previa_censo2022", meta=m)
    fetch("https://apisidra.ibge.gov.br/values/t/793/n6/all/v/93/p/2007?formato=json", RAW / "contagem2007_sidra793.json", "sidra_793_contagem2007", meta=m)


def ler_xls(caminho) -> pd.DataFrame:
    """Planilha do IBGE com UF, código e população; tira notas de rodapé do número."""
    if str(caminho).endswith(".zip"):
        z = zipfile.ZipFile(caminho); f = z.open([n for n in z.namelist() if n.lower().endswith(".xls")][0])
    else: f = caminho
    x = pd.ExcelFile(f); partes = []
    for s in x.sheet_names:
        d = x.parse(s, header=None, dtype=str)
        if d.shape[1] < 5: continue
        for j in range(d.shape[1] - 2):                                   # acha as colunas: UF com 2 dígitos seguida de código com até 5
            a, b = d.iloc[:, j].astype(str).str.replace(r"\.0$", "", regex=True), d.iloc[:, j + 1].astype(str).str.replace(r"\.0$", "", regex=True)
            ok = a.str.fullmatch(r"[1-5]\d") & b.str.fullmatch(r"\d{2,5}")
            if ok.sum() > 100: break
        else: continue
        col = next(k for k in range(j + 2, d.shape[1]) if d.loc[ok].iloc[:, k].astype(str).str.match(r"^\s*[\d.,]{3,}").mean() > .95)
        v = d.loc[ok].iloc[:, col].astype(str); nota = v.str.contains(r"\(")
        n = v.str.replace(r"\(.*?\)", "", regex=True).str.strip().str.replace(r"\.0$", "", regex=True).str.replace(r"[.,\s]", "", regex=True)
        partes.append(pd.DataFrame(dict(cod_ibge=(a[ok] + b[ok].str.zfill(5)).astype(int), pop=pd.to_numeric(n), nota_judicial=nota)))
    return pd.concat(partes).drop_duplicates("cod_ibge").reset_index(drop=True)


def populacoes(b) -> pd.DataFrame:
    P = []
    for a, (_, d) in ARQ.items(): P.append(ler_xls(RAW / d).assign(ano_pop=a, fonte="contagem ou estimativa enviada ao TCU"))
    j = pd.DataFrame(json.load(open(RAW / "contagem2007_sidra793.json"))[1:])
    P.append(pd.DataFrame(dict(cod_ibge=j.D1C.astype(int), pop=pd.to_numeric(j.V, errors="coerce"), nota_judicial=False, ano_pop=2007, fonte="Contagem 2007")).dropna(subset=["pop"]))
    f3 = pd.read_parquet(config.PROCESSED / "fase3" / "base_analise_fase3.parquet")[["cod_ibge", "pop_2010"]].dropna()
    P.append(pd.DataFrame(dict(cod_ibge=f3.cod_ibge.astype(int), pop=f3.pop_2010, nota_judicial=False, ano_pop=2010, fonte="Censo 2010")))
    for a, d in ANTIGOS.items(): P.append(fpm.ler_pop_tcu(d).assign(ano_pop=a, fonte="estimativa enviada ao TCU"))
    P.append(ler_xls(RAW / "previa_censo2022.xls").assign(ano_pop=2022.0, fonte="prévia do Censo 2022"))
    c = b[["cod_ibge", "pop_censo2022"]].dropna(); P.append(pd.DataFrame(dict(cod_ibge=c.cod_ibge, pop=c.pop_censo2022, nota_judicial=False, ano_pop=2022.5, fonte="Censo 2022")))
    return pd.concat(P, ignore_index=True)


def fpm_anual() -> pd.DataFrame:
    """Crédito anual do FPM por município, 2003 a 2025 (mesma ligação de nomes da Fase II)."""
    d = pd.read_csv(fpm.RAW_FPM, sep=";", encoding="latin1", dtype=str); d.columns = [c.strip() for c in d.columns]
    lig = pd.read_parquet(config.PROCESSED / "fase2" / "ligacao_nomes_tesouro.parquet")[["COD_MUN", "cod_ibge"]].dropna()
    d = d.dropna(subset=["COD_MUN"]).merge(lig, on="COD_MUN"); anos = [str(a) for a in range(2003, 2026)]
    for c in anos: d[c] = pd.to_numeric(d[c].str.strip().str.replace(".", "", regex=False).str.replace(",", ".", regex=False), errors="coerce")
    g = d.melt("cod_ibge", anos, "ano", "v").groupby(["cod_ibge", "ano"]).v.agg(credito="sum", meses="count").reset_index()
    g["cod_ibge"], g["ano"] = g.cod_ibge.astype(int), g.ano.astype(int)
    return g


def limite_proximo(pop):
    """Limite do FPM mais próximo em distância relativa, a distância e a posição do limite."""
    L = np.array(L15, float); p = np.asarray(pop, float)[:, None]; i = np.abs(np.log(p / (L + .5))).argmin(1)
    return L[i].astype(int), np.asarray(pop, float) / (L[i] + .5) - 1, i


def coeficientes(P, F, b) -> pd.DataFrame:
    base = b[["cod_ibge", "municipio", "uf"]]; partes = []
    for ano in ANOS_FPM:
        o = P[P.ano_pop == (2022.5 if ano == 2024 else ano - 1)][["cod_ibge", "pop", "nota_judicial", "fonte"]]
        x = F[(F.ano == ano) & (F.meses == 12)].merge(o, on="cod_ibge").merge(base, on="cod_ibge")
        x = x[~x.cod_ibge.isin(fpm.CAPITAIS)].copy(); x["coef_regra"] = fpm.coeficiente(x["pop"])
        q = x[x.coef_regra < 3.8]; x["cota_unitaria_uf"] = x.uf.map((q.credito / q.coef_regra).groupby(q.uf).apply(moda_log))
        x["coef_implicito"] = x.credito / x.cota_unitaria_uf; partes.append(x)
    k = pd.concat(partes, ignore_index=True); r = k.coef_implicito / k.coef_regra
    k["situacao"] = np.select([k.coef_regra >= 3.8, (r - 1).abs() < .01, r >= 1.01], ["reserva", "igual", "acima"], "abaixo")
    k["limite"], k["dist"], k["i_limite"] = limite_proximo(k["pop"]); k["acima"] = (k.dist > 0).astype(int)
    return k


# ---------------------------------------------------------------- resultados sociais e econômicos com série anual
RAW6 = config.RAW / "ibge" / "fase6"
CENSO22 = {"alfabetizacao_2022": "t/9543/n6/all/v/2513/p/2022/c2/6794/c86/95251/c287/100362", "agua_rede_2022": "t/6804/n6/all/v/1000381/p/2022/c301/31471/c1817/72125",
           "esgoto_2022": "t/6805/n6/all/v/1000381/p/2022/c11558/46290", "lixo_coletado_2022": "t/6892/n6/all/v/1000381/p/2022/c67/2520"}
ANOS_SAUDE = range(2009, 2025)


def fontes_resultados():
    from concurrent.futures import ThreadPoolExecutor
    m = {"fase": "VI"}; J = [(f"https://apisidra.ibge.gov.br/values/{q}?formato=json", RAW6 / f"{n}.json", "sidra_censo2022_" + n) for n, q in CENSO22.items()]
    J += [(f"https://apisidra.ibge.gov.br/values/t/5938/n6/all/v/37,525/p/{a}?formato=json", RAW6 / f"pib_{a}.json", "sidra_5938") for a in range(2009, 2022)]
    with ThreadPoolExecutor(4) as e: list(e.map(lambda j: fetch(*j, meta=m), J))
    saude()


def saude() -> pd.DataFrame:
    """Óbitos de menores de 1 ano (SIM), nascidos vivos e pré-natal com 7 ou mais consultas (Sinasc), por residência, no TabNet."""
    dest = config.RAW / "datasus" / "sim_sinasc_2009_2024.parquet"
    if dest.exists(): return pd.read_parquet(dest)
    from .fase4_datasus import consulta, form
    from .fetch import _append, _now, sha256
    o, n = "sim/cnv/inf10br.def", "sinasc/cnv/nvbr.def"; A = {f"{a % 100:02d}": a for a in ANOS_SAUDE}
    def pega(d, inc, colpref, filtros=None):
        arq = [v for v, _ in form(d)["Arquivos"] if v[-6:-4] in A]; col = next(v for v, _ in form(d)["Coluna"] if v.startswith(colpref)); P = []
        assert len(arq) == len(A), arq
        t = consulta_livre(d, "Município", col, inc, filtros, arq); t = t[t.iloc[:, 0].str.match(r"\d{6} ")]; c6 = t.iloc[:, 0].str[:6].astype(int)
        t = t[[c for c in t.columns[1:] if c.strip().isdigit()]].assign(cod6=c6.values).melt("cod6", var_name="ano", value_name="v"); t["ano"] = t.ano.astype(int); return t.set_index(["cod6", "ano"]).v
    ob = pega(o, "Óbitos_p/Residênc", "Ano_do_Óbito"); nv = pega(n, form(n)["Incremento"][0][0], "Ano_do_nascimento")
    fs = "SConsult_pré-natal"; cat = [v for v, t in form(n)[fs] if t.strip() == "7 ou mais consultas"]; assert len(cat) == 1 and "resid" in form(n)["Incremento"][0][1]
    pn = pega(n, form(n)["Incremento"][0][0], "Ano_do_nascimento", {fs: cat})
    d = pd.concat([ob.rename("obitos_inf"), nv.rename("nascidos"), pn.rename("prenatal7")], axis=1).fillna(0).reset_index(); dest.parent.mkdir(exist_ok=True); d.to_parquet(dest, index=False)
    _append(MANIFEST_FILE, dict(fonte="datasus_tabnet_sim_sinasc", url=f"https://tabnet.datasus.gov.br/cgi/deftohtm.exe?{o} | {n}", arquivo=str(dest.relative_to(config.ROOT)), bytes=dest.stat().st_size, sha256=sha256(dest), acesso_utc=_now(), fase="VI"))
    return d


def consulta_livre(d, linha, coluna, inc, filtros, arq):
    """Como `fase4_datasus.consulta`, sem a trava de 12 arquivos mensais (aqui cada arquivo é um ano)."""
    import urllib.parse
    from . import fase4_datasus as T
    s = T.form(d); f = filtros or {}; p = [("Linha", linha), ("Coluna", coluna), ("Incremento", inc)] + [("Arquivos", a) for a in arq]
    p += [(n, v) for n in s if n not in ("Linha", "Coluna", "Incremento", "Arquivos") and not n.startswith("listahidden") for v in f.get(n, ["TODAS_AS_CATEGORIAS__"])] + [("formato", "prn"), ("mostre", "Mostra")]
    return T.ler_prn(T._abre(f"{T.BASE}tabcgi.exe?{d}", urllib.parse.urlencode(p, encoding="latin1").encode()))


def resultados_anuais() -> tuple[pd.DataFrame, pd.DataFrame]:
    """(painel anual: PIB, administração pública, saúde infantil; corte: Censo 2022)."""
    P = []
    for a in range(2009, 2022):
        j = pd.DataFrame(json.load(open(RAW6 / f"pib_{a}.json"))[1:]); j["v"] = pd.to_numeric(j.V, errors="coerce") * 1e3
        t = j.pivot_table(index="D1C", columns="D2C", values="v").rename(columns={"37": "pib", "525": "vab_adm"}); P.append(t.assign(ano=a).reset_index().rename(columns={"D1C": "cod_ibge"}))
    p = pd.concat(P); p["cod_ibge"] = p.cod_ibge.astype(int)
    s = saude(); s["cod_ibge"] = s.cod6.map({int(c) // 10: int(c) for c in p.cod_ibge.unique()}); p = p.merge(s.dropna(subset=["cod_ibge"]).drop(columns="cod6"), on=["cod_ibge", "ano"], how="outer"); p["cod_ibge"] = p.cod_ibge.astype(int)
    C = []
    for n in CENSO22:
        j = pd.DataFrame(json.load(open(RAW6 / f"{n}.json"))[1:]); C.append(pd.Series(pd.to_numeric(j.V.replace("-", "0"), errors="coerce").values, index=j.D1C.astype(int), name=n))
    c = pd.concat(C, axis=1).rename_axis("cod_ibge").reset_index()
    return p.sort_values(["cod_ibge", "ano"]), c


# ---------------------------------------------------------------- bases de análise
ANOS_NOVOS = [2014, 2015, 2016, 2017, 2018]              # DCA coletada nesta fase; a base da Fase I vai de 2019 a 2025
ANOS_FISCAIS = [*ANOS_NOVOS, 2019, 2020, 2021, 2022]     # exercícios com população de referência estimada (2013 a 2021)
REF_SOCIAL = [2013, 2014, 2015, 2016, 2017, 2018]       # populações de referência sem acúmulo nos limites, FPM de 2014 a 2019
FUNCOES = {"adm": ["desp_f04_administracao_liq"], "leg": ["desp_f01_legislativa_liq"], "saude": ["desp_f10_saude_liq"], "educ": ["desp_f12_educacao_liq"],
           "urbano": ["desp_f15_urbanismo_liq", "desp_f16_habitacao_liq", "desp_f17_saneamento_liq", "desp_f26_transporte_liq"], "assist": ["desp_f08_assistencia_liq"],
           "prev": ["desp_f09_previdencia_liq", "desp_f28_encargos_especiais_liq"]}
NOMES = {"fpm": "FPM creditado", "rec": "Receita corrente", "propria": "Tributos próprios", "transf_outras": "Outras transferências correntes", "desp": "Despesa total", "admleg": "Administração e Legislativo",
         "adm": "Administração", "leg": "Legislativo", "saude": "Saúde", "educ": "Educação", "urbano": "Urbanismo, habitação, saneamento e transporte", "assist": "Assistência social",
         "prev": "Previdência e encargos especiais", "outras": "Demais funções", "pessoal": "Pessoal", "invest": "Investimentos", "custeio": "Demais despesas (custeio, juros e outras)", "rec_capital": "Receitas de capital"}


def ler_pacote(path) -> tuple[pd.DataFrame, list]:
    """Um ano e anexo da DCA. Marca o bloco intraorçamentário do Anexo I-E, que em 2014 a 2016 vem com parênteses no nome."""
    import gzip
    L, vazios = [], []
    with gzip.open(path, "rt", encoding="utf-8") as f:
        for ln in f:
            d = json.loads(ln); seg = {}
            if not d["items"]: vazios.append(str(d["cod_ibge_consultado"]))
            for it in d["items"]:
                c, col = str(it.get("conta", "")), it.get("coluna")
                if c.startswith(("Despesas Exceto Intra", "Despesas (Exceto Intra")): seg[col] = "exceto"
                elif c.startswith(("Despesas Intra", "Despesas (Intra")): seg[col] = "intra"; continue
                L.append((str(it["cod_ibge"]).zfill(7), it["exercicio"], it.get("cod_conta"), c, col, it["valor"], seg.get(col, "")))
    d = pd.DataFrame(L, columns=["cod_ibge", "exercicio", "cod_conta", "conta", "coluna", "valor", "segmento"]); d["valor"] = pd.to_numeric(d.valor, errors="coerce"); return d, vazios


def contas_ano(ano) -> pd.DataFrame:
    """Classifica as contas de um exercício de 2014 a 2018 com as regras próprias do período. Quem não declarou fica ausente e listado."""
    from pathlib import Path
    from .transform import classificar_contas
    dest = config.INTERIM / f"siconfi_dca_{ano}_variaveis.parquet"
    if dest.exists(): return pd.read_parquet(dest)
    regras = pd.read_csv(Path(__file__).parent / "regras_dca_2014_2018.csv"); V, A = [], []
    for x in config.DCA_ANEXOS:
        d, vazios = ler_pacote(config.RAW / "siconfi" / "dca" / f"{ano}_{x}.jsonl.gz"); pd.DataFrame({"cod_ibge": vazios}).to_csv(config.INTERIM / f"siconfi_dca_{ano}_{x}_sem_dados.csv", index=False)
        v, a = classificar_contas(d.assign(anexo_key=x), regras[regras.anexo_key == x]); V.append(v.set_index(["cod_ibge", "exercicio"])); A.append(a)
    v = pd.concat(V, axis=1).reset_index(); a = pd.concat(A)
    for t, n in ((a, "auditoria_contas"), (v, "variaveis")): t.to_parquet(config.INTERIM / f"siconfi_dca_{ano}_{n}.parquet", index=False); t.to_csv(config.INTERIM / f"siconfi_dca_{ano}_{n}.csv", index=False)
    return v


def contas_2014_2018() -> pd.DataFrame:
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(3) as e: v = pd.concat(list(e.map(contas_ano, ANOS_NOVOS)), ignore_index=True)
    v["cod_ibge"] = v.cod_ibge.astype(int); return v.rename(columns={"exercicio": "ano"})


def contexto(b) -> pd.DataFrame:
    """Condições anteriores ao FPM estudado (Censo 2010) e características fixas."""
    f3 = pd.read_parquet(config.PROCESSED / "fase3" / "base_analise_fase3.parquet"); c = f3[["cod_ibge", "regiao", "lrenda10", "alfabetizacao_2010", "urbanizacao_2010", "pobreza_dom_2010", "agua_rede_2010", "esgoto_2010", "lon", "lat", "reg_intermediaria"]].copy()
    c["ldens"] = np.log(f3.pop_2010 / f3.area_km2); c["larea"] = np.log(f3.area_km2); return c


def base_fiscal(k, b, p0) -> pd.DataFrame:
    """Município e ano, 2019 a 2022: receitas e despesas por habitante (população que fixou o FPM), em reais de 2025."""
    mensal = pd.read_parquet(config.PROCESSED / "fase2" / "fpm_mensal_2018_2026.parquet"); lim, _ = painel_limpo(b, p0, mensal)
    v = ["rec_corrente_bruta", "rec_tributaria_propria", "rec_transf_correntes", "rec_capital_bruta", "fpm_bruto", "desp_total_exceto_intra_liq", "desp_pessoal_liq", "desp_pessoal_intra_liq", "desp_investimentos_liq"] + sum(FUNCOES.values(), [])
    q = p0[["cod_ibge", "ano"] + v].merge(lim[["cod_ibge", "ano", "fator", "dca_anomala"]], on=["cod_ibge", "ano"])
    n = contas_2014_2018().reindex(columns=["cod_ibge", "ano"] + v); n["fator"] = n.ano.map(serie_ipca()); t = pd.concat([q, n], ignore_index=True); ruim = pd.Series(False, index=t.index)
    for c in ("rec_corrente_bruta", "desp_total_exceto_intra_liq"):                # mesma regra da Fase II, com a mediana real de 2014 a 2025; as marcas de 2019 em diante não mudam
        r = t[c] * t.fator; r = r / r.groupby(t.cod_ibge).transform("median"); ruim |= (r > 3) | (r < 1 / 3)
    t["dca_anomala"] = np.where(t.ano.isin(ANOS_NOVOS), ruim, t.dca_anomala == True); q = t                                   # noqa: E712
    salvar(q[q.dca_anomala.astype(bool) & q.ano.isin(ANOS_NOVOS)][["cod_ibge", "ano", "rec_corrente_bruta", "desp_total_exceto_intra_liq"]], "declaracoes_anomalas_2014_2018"); q["dca_anomala"] = q.dca_anomala.astype(bool)
    q.loc[q.dca_anomala, v] = np.nan; q.loc[q.rec_tributaria_propria < 0, "rec_tributaria_propria"] = np.nan
    d = k[k.ano.isin(ANOS_FISCAIS) & (k.coef_regra < 3.8)].merge(q, on=["cod_ibge", "ano"], how="left"); u = d.fator / d["pop"]; tem = d.desp_total_exceto_intra_liq.notna()
    d["fpm_pc"] = d.credito * u; d["rec_pc"] = d.rec_corrente_bruta * u; d["propria_pc"] = d.rec_tributaria_propria * u; d["transf_outras_pc"] = (d.rec_transf_correntes - d.fpm_bruto) * u
    # pessoal sem a parte intraorçamentária, como a despesa total (correção C09, achado A04); linha intra ausente numa declaração entregue vale zero
    d["rec_capital_pc"] = d.rec_capital_bruta.where(~(tem & d.rec_capital_bruta.isna()), 0) * u; d["desp_pc"] = d.desp_total_exceto_intra_liq * u; d["pessoal_pc"] = (d.desp_pessoal_liq - d.desp_pessoal_intra_liq.fillna(0)) * u; d["invest_pc"] = d.desp_investimentos_liq * u; d["custeio_pc"] = d.desp_pc - d.pessoal_pc - d.invest_pc
    for n, cs in FUNCOES.items():                                                  # linha ausente numa declaração entregue vale zero só nas funções menores; nas quatro grandes fica ausente
        x = d[cs]; s = x.fillna(0).sum(axis=1) if n in ("urbano", "assist", "prev") else x.sum(axis=1, min_count=1); d[n + "_pc"] = s.where(tem) * u
    d["admleg_pc"] = d.adm_pc + d.leg_pc; d["outras_pc"] = d.desp_pc - d[[n + "_pc" for n in FUNCOES]].sum(axis=1, min_count=len(FUNCOES))
    i = d.i_limite.values; co = np.array([c for _, c in fpm.FAIXAS]); d["salto_pc"] = (co[i + 1] - co[i]) * d.cota_unitaria_uf * d.fator / d.limite     # o que a lei dá a mais por habitante no limite
    for c in ["fpm", "rec", "propria", "transf_outras", "desp", "admleg", "adm", "leg", "saude", "educ", "urbano", "pessoal", "invest"]: d["l_" + c] = np.log(d[c + "_pc"].where(d[c + "_pc"] > 0))
    for c in ("admleg", "saude", "educ", "invest", "pessoal", "urbano"): d["pct_" + c] = 100 * d[c + "_pc"] / d.desp_pc
    d["dep_fpm"] = 100 * d.fpm_bruto / d.rec_corrente_bruta; d["l_coef"] = np.log(d.coef_implicito); d["l_regra"] = np.log(d.coef_regra)
    razao = d.fpm_bruto / d.credito; ok = razao.between(.9, 1.6)                     # FPM declarado incompatível com o pago: a conta foi preenchida errada
    d.loc[~ok, ["transf_outras_pc", "l_transf_outras", "dep_fpm"]] = np.nan
    fora = v + ["fator", "meses"]; return d.drop(columns=[c for c in fora if c in d]).merge(contexto(b), on="cod_ibge", how="left")


SOCIAIS = {"ips": "IPS 2026 (nota geral)", "ips_restrito": "IPS sem os indicadores sobrepostos", "dim_necessidades": "Necessidades humanas básicas", "dim_fundamentos": "Fundamentos do bem-estar", "dim_oportunidades": "Oportunidades",
           "servicos": "Serviços municipais (10 indicadores)", "serv_saude": "Atenção básica em saúde", "serv_educacao": "Educação fundamental", "serv_urbano": "Água, esgoto e lixo", "alfabetizacao_2022": "Alfabetização, 2022 (%)",
           "agua_rede_2022": "Água da rede geral, 2022 (%)", "esgoto_2022": "Esgoto na rede, 2022 (%)", "lixo_coletado_2022": "Lixo coletado, 2022 (%)", "mort_inf": "Mortalidade infantil, 2022 a 2024 (por mil)", "prenatal": "Pré-natal com 7 consultas, 2022 a 2024 (%)"}
MENOR_MELHOR = {"mort_inf"}


def base_social(k, res, c22, b) -> pd.DataFrame:
    """Município e população de referência (2013 a 2018), com o FPM acumulado de 2014 a 2022 e os resultados sociais de 2022 a 2025."""
    f3 = pd.read_parquet(config.PROCESSED / "fase3" / "base_analise_fase3.parquet"); s = f3[["cod_ibge", "ips", "ips_restrito", "dim_necessidades", "dim_fundamentos", "dim_oportunidades", "servicos", "serv_saude", "serv_educacao", "serv_urbano"]].merge(c22, on="cod_ibge", how="left")
    r = res[res.ano.between(2022, 2024)].groupby("cod_ibge")[["obitos_inf", "nascidos", "prenatal7"]].sum(); s = s.merge((1000 * r.obitos_inf / r.nascidos).rename("mort_inf").reset_index(), on="cod_ibge", how="left").merge((100 * r.prenatal7 / r.nascidos).rename("prenatal").reset_index(), on="cod_ibge", how="left")
    e = k[k.ano.between(2014, 2022)].assign(l=lambda x: np.log(x.coef_implicito)).groupby("cod_ibge").l.agg(["mean", "count"]); e = e[e["count"] == 9]["mean"].rename("l_exposicao").reset_index()
    d = k[(k.ano - 1).isin(REF_SOCIAL) & (k.coef_regra < 3.8)][["cod_ibge", "municipio", "uf", "ano", "pop", "nota_judicial", "coef_regra", "coef_implicito", "limite", "dist", "i_limite", "acima"]]
    return d.merge(e, on="cod_ibge").merge(s, on="cod_ibge", how="left").merge(contexto(b), on="cod_ibge", how="left")


def base_anual(k, res, b) -> pd.DataFrame:
    """Município e exercício do FPM, 2009 a 2022: economia local no mesmo ano e saúde infantil no ano e nos dois seguintes."""
    f = pd.read_parquet(config.INTERIM / "ipca_fatores_anuais.parquet").set_index("ano").fator_para_base; d = k[k.ano.between(2009, 2022) & (k.coef_regra < 3.8)][["cod_ibge", "uf", "ano", "pop", "nota_judicial", "coef_regra", "coef_implicito", "cota_unitaria_uf", "credito", "situacao", "limite", "dist", "i_limite", "acima"]].copy()
    r = res.sort_values(["cod_ibge", "ano"]).copy()
    for c in ("obitos_inf", "nascidos", "prenatal7"): r[c + "3"] = r[c] + r.groupby("cod_ibge")[c].shift(-1) + r.groupby("cod_ibge")[c].shift(-2)
    d = d.merge(r, on=["cod_ibge", "ano"], how="left"); d["mort_inf"] = 1000 * d.obitos_inf3 / d.nascidos3; d["prenatal"] = 100 * d.prenatal73 / d.nascidos3
    fat = d.ano.map(serie_ipca()); d["l_fpm"] = np.log(d.credito * fat / d["pop"]); d["l_pib"] = np.log(d.pib * fat / d["pop"]); d["l_adm"] = np.log(d.vab_adm * fat / d["pop"]); d["l_coef"] = np.log(d.coef_implicito); d["l_regra"] = np.log(d.coef_regra)
    return d.merge(contexto(b), on="cod_ibge", how="left")


def serie_ipca() -> pd.Series:
    """Fator para reais de 2025, média anual do IPCA encadeado, desde 2003 (mesma série e mesmo método da Fase I)."""
    j = pd.DataFrame(json.load(open(config.RAW / "bcb" / "ipca_sgs433.json"))); a = pd.to_datetime(j.data, dayfirst=True); i = (1 + pd.to_numeric(j.valor) / 100).cumprod(); m = i.groupby(a.dt.year).mean(); return m[2025] / m
