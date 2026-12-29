"""Fase IV: matrizes de origem e destino, estrutura hospitalar (MUNIC) e contas de saúde e educação (DCA)."""
from __future__ import annotations
import io, json, zipfile
import numpy as np
import pandas as pd
from . import config
from .fase4_dados import MIN_REG, RAWR, RAWS, RAWU, UFS, censo2010_fluxos, salvar, ler

ANOS = [2019, 2020, 2021, 2022, 2024, 2025]                                 # os mesmos da Fase III (2023 sem população oficial)
SEM_COD = lambda s: (s <= 0) | (s % 100000 == 99999) | (s >= 8_000_000)     # destino não informado no Censo 2010


def hav(x1, y1, x2, y2):
    x1, y1, x2, y2 = map(np.radians, (x1, y1, x2, y2)); a = np.sin((y2 - y1) / 2) ** 2 + np.cos(y1) * np.cos(y2) * np.sin((x2 - x1) / 2) ** 2
    return 12742 * np.arcsin(np.sqrt(a))


def regic():
    """Matriz município x município da REGIC 2018: % dos deslocamentos para fora, por destino, em saúde e ensino superior."""
    z = zipfile.ZipFile(RAWR / "REGIC2018_Municipios_Ligacoes_e_atracao_xlsx.zip"); abre = lambda n: pd.read_excel(io.BytesIO(z.read(n)), sheet_name=0)
    L = abre("REGIC2018_Quest_Ligacoes_entre_Municipios.xlsx"); A = abre("REGIC2018_Quest_Atracao_Municipios.xlsx")
    L = L.rename(columns={"MUN_OR": "origem", "MUN_DEST": "destino", "NOME_ORIGEM": "nome_origem", "NOME_DESTINO": "nome_destino", "UF_ORIGEM": "uf_origem", "UF_DESTINO": "uf_destino", "POP2018_O": "pop2018_origem",
                          "Q3": "saude_baixa_media_pct", "Q4": "saude_alta_pct", "Q5": "ensino_superior_pct"})
    L["distancia_km"] = np.where(L.destino > 0, hav(L.X_ORIGEM, L.Y_ORIGEM, L.X_DESTINO, L.Y_DESTINO), np.nan)
    c = ["saude_baixa_media_pct", "saude_alta_pct", "ensino_superior_pct"]
    L = L.loc[L[c].sum(axis=1) > 0, ["origem", "nome_origem", "uf_origem", "pop2018_origem", "destino", "nome_destino", "uf_destino", "distancia_km"] + c].copy()
    L.loc[L.destino == 0, ["nome_destino", "uf_destino"]] = ["Outros destinos não identificados", ""]
    A = A.rename(columns={"CODMUN": "cod_ibge", "HIERAR_CID": "hierarquia", "NOME_HIERAR_CID": "hierarquia_nome", "COD_ARR": "arranjo", "IA": "atr_geral", "IA_Q3": "atr_saude_baixa_media", "IA_Q4": "atr_saude_alta", "IA_Q5": "atr_ensino_superior"})
    return L.reset_index(drop=True), A


def hierarquia():
    h = pd.read_excel(RAWR / "REGIC2018_Municipios_Hierarquia_e_regiao.xlsx", sheet_name=0).rename(columns={"codmun": "cod_ibge", "Hierarquia 3": "hierarquia", "Hierarquia 2": "hierarquia_nome", "codcid": "cidade_regic", "codap": "arranjo"})
    c = pd.read_excel(RAWR / "REGIC2018_Cidades_v2.xlsx", sheet_name=0).rename(columns={"COD_CIDADE": "cidade_regic", "VAR93": "classe_saude_regic", "VAR95": "leitos_mil_hab_2018"})
    return h[["cod_ibge", "hierarquia", "hierarquia_nome", "cidade_regic", "arranjo"]].merge(c[["cidade_regic", "classe_saude_regic", "leitos_mil_hab_2018"]], on="cidade_regic", how="left")


def munic():
    """MUNIC 2021 e 2018: precisa mandar internações e exames para outro município; faz parto hospitalar pelo SUS; tem UTI neonatal."""
    v = {"MSAU42": "refere_exames", "MSAU43": "refere_internacoes", "MSAU51": "parto_hospitalar_sus", "MSAU47": "uti_neonatal_sus", "MSAU46": "hemodialise_sus"}; S = []
    for ano, arq in ((2021, RAWU / "Base_MUNIC_2021_20240425.xlsx"), (2018, RAWU / "Base_MUNIC_2018_xlsx_20201103.zip")):
        if arq.suffix == ".zip": z = zipfile.ZipFile(arq); arq = io.BytesIO(z.read([n for n in z.namelist() if n.endswith(".xlsx")][0]))
        d = pd.read_excel(arq, sheet_name="Saúde", dtype=str); d.columns = [c.strip().upper() for c in d.columns]; d = d.set_index(d.iloc[:, 0].astype(int))
        S.append(pd.DataFrame({f"{n}_{ano}": d[c].map({"Sim": 1., "Não": 0.}) for c, n in v.items()}))
    r = pd.concat(S, axis=1); r.index.name = "cod_ibge"; return r.reset_index()


def sidra2022():
    ler_ = lambda n: pd.DataFrame([r for u in UFS for r in json.loads((RAWS / n / f"{u}.json").read_text())[1:]]).assign(v=lambda d: pd.to_numeric(d.V.replace("-", "0"), errors="coerce"), cod_ibge=lambda d: d.D1C.astype(int))
    e = ler_("estudo_2022"); g = {"Creche": "basica", "Pré-escolar": "basica", "Alfabetização de jovens e adultos": "basica", "Fundamental": "basica", "Médio": "media", "Superior de graduação": "superior", "Especialização de nível superior, mestrado ou doutorado": "superior"}
    e["g"] = e.D7N.map(g); e = e[e.g.notna()]; T = {}
    for k in ("basica", "media", "superior"):
        s = e[e.g == k]; T[f"est_{k}_2022"] = s[s.D4N == "Total"].groupby("cod_ibge").v.sum(); T[f"est_{k}_fora_2022"] = s[s.D4N == "Outro município"].groupby("cod_ibge").v.sum()
    t = ler_("trabalho_2022"); c5 = [c for c in t.columns if c.endswith("N") and t[c].astype(str).eq("Outro município").any()][0]; ret = [c for c in t.columns if c.endswith("N") and t[c].astype(str).eq("Sim").any()][0]
    T["ocupados_2022"] = t[(t[c5] == "Total") & (t[ret] == "Total")].set_index("cod_ibge").v; T["trab_fora_2022"] = t[(t[c5] == "Outro município") & (t[ret] == "Total")].set_index("cod_ibge").v
    T["trab_fora_retorno_2022"] = t[(t[c5] == "Outro município") & (t[ret] == "Sim")].set_index("cod_ibge").v
    r = pd.DataFrame(T); r.index.name = "cod_ibge"; return r.reset_index()


def pendulares():
    """Totais por município (antes de omitir fluxos pequenos) e matriz publicável do Censo 2010."""
    f = censo2010_fluxos(); fora = np.where(f.motivo == "estudo", f.local == "2", f.local == "3"); casa = np.where(f.motivo == "estudo", f.local == "1", f.local.isin(["1", "2"]))
    f["grupo"] = np.where(f.motivo == "trabalho", "trabalho", "estudo_" + f.tipo); T = {}
    for g, s in f[f.tipo != "ignorado"].groupby("grupo"):
        k = fora[s.index]; o = s[k]; T[f"{g}_fica"] = s[casa[s.index]].groupby("origem").pessoas.sum(); T[f"{g}_sai"] = o.groupby("origem").pessoas.sum(); T[f"{g}_entra"] = o[~SEM_COD(o.destino)].groupby("destino").pessoas.sum()
    d = f[fora & (f.tipo == "retorno_diario")]; T["trabalho_diario_sai"] = d.groupby("origem").pessoas.sum(); T["trabalho_diario_entra"] = d[~SEM_COD(d.destino)].groupby("destino").pessoas.sum()
    p = f[(f.grupo == "estudo_basica") & (f.rede == "publica")]; pk = p[p.local == "2"]; T["basica_publica_fica"] = p[p.local == "1"].groupby("origem").pessoas.sum(); T["basica_publica_sai"] = pk.groupby("origem").pessoas.sum(); T["basica_publica_entra"] = pk[~SEM_COD(pk.destino)].groupby("destino").pessoas.sum()
    tot = pd.DataFrame(T).fillna(0); tot.index.name = "cod_ibge"; tot = tot[~SEM_COD(tot.index.to_series())]
    o = f[fora].copy(); o["grupo"] = np.where(o.grupo == "trabalho", np.where(o.tipo == "retorno_diario", "trabalho_diario", "trabalho_outros"), o.grupo)
    m = o.groupby(["origem", "destino", "grupo"], as_index=False)[["pessoas", "registros"]].sum()
    m["destino"] = np.where(SEM_COD(m.destino), -1, np.where(m.registros < MIN_REG, 0, m.destino)); m = m.groupby(["origem", "destino", "grupo"], as_index=False)[["pessoas", "registros"]].sum()
    interno = o[o.grupo.isin(["estudo_basica"]) & (o.rede == "publica") & ~SEM_COD(o.destino)].groupby(["origem", "destino"], as_index=False).pessoas.sum()
    diario = o[(o.grupo == "trabalho_diario") & ~SEM_COD(o.destino)].groupby(["origem", "destino"], as_index=False).pessoas.sum()
    return tot.reset_index(), m, interno, diario


# ------------------------------------------------------------------------------------------------ contas municipais
CONTAS = {"hosp": ("despesas_funcao", r"^10\.302 "), "saude": ("despesas_funcao", r"^10 - "), "atencao_basica": ("despesas_funcao", r"^10\.301 "), "ens_basico": ("despesas_funcao", r"^12\.36[15678] "),
          "urbanos": ("despesas_funcao", r"^(?:06|15|26) - "),
          "sus_uniao": ("receitas", r"^1\.7\.1\.8\.03\.0\.0 |^1\.7\.1\.3\.50\.0\.0 "), "sus_especializada": ("receitas", r"^1\.7\.1\.8\.03\.2\.0 |^1\.7\.1\.3\.50\.2\.0 "), "sus_estado": ("receitas", r"^1\.7\.2\.8\.03\.0\.0 |^1\.7\.2\.3\.00\.0\.0 "),
          "de_municipios": ("receitas", r"^1\.7\.3\.0\.00\.0\.0 "), "consorcios": ("despesas_natureza", r"^[34]\.\d\.71\.00\.00 "), "a_municipios": ("despesas_natureza", r"^[34]\.\d\.4[01]\.00\.00 ")}


def contas():
    """Média anual por habitante, R$ de 2025, nos mesmos anos e com as mesmas exclusões da Fase III.
    Linha ausente numa declaração entregue conta como zero aqui; `anos_hosp` diz em quantos anos a linha existiu."""
    p = pd.read_parquet(config.PROCESSED / "painel_municipal_anual.parquet"); c = {x.lower(): x for x in p.columns}; p["cod_ibge"] = p.cod_ibge.astype(int)
    p["fator"] = p["desp_total_exceto_intra_liq_real"] / p["desp_total_exceto_intra_liq"]; fator = p.groupby("ano").fator.median()
    an = pd.read_parquet(config.PROCESSED / "fase2" / "declaracoes_anomalas_excluidas.parquet"); S = []
    for a in ANOS:
        d = pd.read_parquet(config.INTERIM / f"siconfi_dca_{a}_long.parquet", columns=["cod_ibge", "anexo_key", "coluna", "conta", "valor"]); d = d[d.coluna.str.contains("Brutas Realizadas|Despesas Liquidadas")]
        r = {n: d[(d.anexo_key == k) & d.conta.str.contains(pat)].groupby("cod_ibge").valor.sum() for n, (k, pat) in CONTAS.items()}
        r = pd.DataFrame(r); r.index = r.index.astype(int); r["tem_hosp"] = r.hosp.notna().astype(int); r = r.fillna(0); r[list(CONTAS)] *= fator[a]; S.append(r.assign(ano=a).rename_axis("cod_ibge").reset_index())
    d = pd.concat(S).merge(p[["cod_ibge", "ano", "populacao", "desp_total_exceto_intra_liq_real_pc"]], on=["cod_ibge", "ano"]); d = d[d.desp_total_exceto_intra_liq_real_pc.notna() & d.populacao.notna()]
    d = d.merge(an[["cod_ibge", "ano"]].astype(int).drop_duplicates().assign(x=1), on=["cod_ibge", "ano"], how="left"); d = d[d.x.isna()]
    for n in CONTAS: d[n] /= d.populacao
    g = d.groupby("cod_ibge"); r = g[list(CONTAS)].mean(); r["anos_contas"] = g.size(); r["anos_hosp"] = g.tem_hosp.sum(); return r.reset_index()


def montar():
    L, A = regic(); salvar(L, "matriz_saude_ensino_regic2018"); tot, m, bas, dia = pendulares(); nome = pd.read_parquet(config.PROCESSED / "base_municipal_consolidada.parquet", columns=["cod_ibge", "municipio", "uf"]); nome["cod_ibge"] = nome.cod_ibge.astype(int)
    rot = nome.set_index("cod_ibge"); m.insert(1, "nome_origem", m.origem.map(rot.municipio + "/" + rot.uf)); m.insert(3, "nome_destino", m.destino.map({**(rot.municipio + "/" + rot.uf).to_dict(), 0: "Outros (fluxos com menos de 5 registros na amostra)", -1: "Não informado"})); salvar(m, "matriz_pendular_censo2010")
    bas.to_parquet("/tmp/federa_basica.parquet"); dia.to_parquet("/tmp/federa_diario.parquet")
    b = pd.read_parquet(config.PROCESSED / "fase3" / "base_analise_fase3.parquet"); b = b[["cod_ibge", "municipio", "uf", "regiao", "pop_censo2022", "pop2025", "gasto", "g_saude", "g_educ", "g_admleg", "faixa", "capital", "lon", "lat", "reg_imediata", "reg_intermediaria"]]
    b = b.merge(contas(), on="cod_ibge", how="left").merge(munic(), on="cod_ibge", how="left").merge(sidra2022(), on="cod_ibge", how="left").merge(tot, on="cod_ibge", how="left").merge(hierarquia(), on="cod_ibge", how="left")
    b = b.merge(A[["cod_ibge", "atr_geral", "atr_saude_baixa_media", "atr_saude_alta", "atr_ensino_superior"]], on="cod_ibge", how="left"); k = [c for c in b if c.startswith("atr_")]; b[k] = b[k].astype(float).fillna(0)
    b["respondeu_regic"] = b.cod_ibge.isin(L.origem); return salvar(b, "base_regional")
