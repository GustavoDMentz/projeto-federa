"""Construção das variáveis municipais a partir das tabelas intermediárias."""
from __future__ import annotations
import re
import numpy as np
import pandas as pd
from . import config

I = config.INTERIM


def _wide(nome: str, mapa: dict[tuple, str]) -> pd.DataFrame:
    s = pd.read_parquet(I / f"sidra_{nome}.parquet")
    s["_k"] = list(zip(s["variavel_cod"], s["categoria"].fillna("")))
    s = s[s["_k"].isin(mapa)]
    s["col"] = s["_k"].map(mapa)
    return s.pivot_table(index="cod_ibge", columns="col", values="valor", aggfunc="first").reset_index()


def censo2022() -> pd.DataFrame:
    """Variáveis transversais do Censo 2022 (IBGE)."""
    pad = _wide("censo2022_pop_area_densidade", {("93", ""): "pop_censo2022", ("6318", ""): "area_km2",
                                                  ("614", ""): "densidade_hab_km2"})
    sit = _wide("censo2022_situacao", {("93", "Total"): "_pop_sit", ("93", "Urbana"): "pop_urbana_2022",
                                       ("93", "Rural"): "pop_rural_2022"})
    sit["taxa_urbanizacao_2022"] = sit["pop_urbana_2022"] / sit["_pop_sit"]
    ida = pd.read_parquet(I / "sidra_censo2022_idade.parquet")
    ida["ini"] = ida["categoria"].str.extract(r"\| (\d+) ")[0].astype(int)
    g = ida.groupby("cod_ibge")
    tot = g["valor"].sum(min_count=1)
    faixa = lambda a, b: ida[(ida["ini"] >= a) & (ida["ini"] <= b)].groupby("cod_ibge")["valor"].sum(min_count=1)
    idade = pd.DataFrame({"pop_0_14_share_2022": faixa(0, 10) / tot, "pop_15_64_share_2022": faixa(15, 60) / tot,
                          "pop_65mais_share_2022": faixa(65, 200) / tot, "_pop_idade": tot}).reset_index()
    idade["razao_dependencia_2022"] = (idade["pop_0_14_share_2022"] + idade["pop_65mais_share_2022"]) / idade["pop_15_64_share_2022"]
    renda = _wide("censo2022_renda_pc", {("13431", "Total | Total | Total"): "renda_dom_pc_media_2022",
                                         ("13534", "Total | Total | Total"): "renda_dom_pc_mediana_2022"})
    cl = pd.read_parquet(I / "sidra_censo2022_classes_renda_pc.parquet")
    cl["classe"] = cl["categoria"].str.split(" \\| ").str[-1]
    pv = cl.pivot_table(index="cod_ibge", columns="classe", values="valor", aggfunc="first")
    pobre = pd.DataFrame({
        "share_renda_pc_ate_1_4_sm_2022": (pv["Até 1/4 de salário mínimo"] + pv["Sem rendimento"]) / pv["Total"],
        "share_renda_pc_ate_1_2_sm_2022": (pv["Até 1/4 de salário mínimo"] + pv["Mais de 1/4 a 1/2 salário mínimo"]
                                           + pv["Sem rendimento"]) / pv["Total"],
    }).reset_index()
    out = pad
    for d in (sit, idade, renda, pobre):
        out = out.merge(d, on="cod_ibge", how="outer")
    # coerência interna: totais de população das três tabelas do Censo devem coincidir
    dif = (out[["pop_censo2022", "_pop_sit", "_pop_idade"]].max(axis=1)
           - out[["pop_censo2022", "_pop_sit", "_pop_idade"]].min(axis=1))
    out["checagem_pop_censo_consistente"] = dif.fillna(0).eq(0)
    return out.drop(columns=["_pop_sit", "_pop_idade"])


def populacao_anual() -> pd.DataFrame:
    """População por ano: estimativas do IBGE (2019-2021, 2024-2025) e Censo (2022).
    2023 não tem estimativa oficial e fica ausente (sem interpolação)."""
    e = pd.read_parquet(I / "sidra_pop_estimada.parquet")
    e = e.assign(ano=e["periodo"].astype(int), populacao=e["valor"], fonte_pop="Estimativa IBGE (tab. 6579)")
    c = pd.read_parquet(I / "sidra_censo2022_pop_area_densidade.parquet")
    c = c[c["variavel_cod"] == "93"].assign(ano=2022, populacao=lambda x: x["valor"], fonte_pop="Censo 2022 (tab. 4714)")
    return pd.concat([e, c])[["cod_ibge", "ano", "populacao", "fonte_pop"]]


def pib_anual() -> pd.DataFrame:
    p = pd.read_parquet(I / "sidra_pib_municipal.parquet")
    nomes = {"37": "pib_mil", "498": "vab_total_mil", "513": "vab_agro_mil", "517": "vab_industria_mil",
             "6575": "vab_servicos_mil", "525": "vab_adm_publica_mil", "543": "impostos_liq_mil"}
    p["col"] = p["variavel_cod"].map(nomes)
    w = p.pivot_table(index=["cod_ibge", "periodo"], columns="col", values="valor", aggfunc="first").reset_index()
    w["ano"] = w.pop("periodo").astype(int)
    for c in [c for c in w.columns if c.endswith("_mil")]:
        w[c.replace("_mil", "")] = w.pop(c) * 1000  # mil R$ -> R$
    return w


def fpm_tesouro_anual() -> pd.DataFrame:
    """FPM creditado (item FPM/FPM) e parcelas de 1% (FPM 1%) por ano, do Tesouro Transparente.
    Só anos com os 12 meses presentes no portal recebem total anual."""
    t = pd.read_parquet(I / "tesouro_transferencias_mensais.parquet",
                        columns=["cod_ibge", "ano", "mes", "item", "transferencia", "valor_mes"])
    t = t.dropna(subset=["cod_ibge"])
    cob = pd.read_parquet(I / "tesouro_transferencias_cobertura_meses.parquet")
    meses = cob.groupby("ano")["mes"].nunique()
    completos = set(meses[meses == 12].index)
    # O item "FPM 1%" aparece em poucos meses do portal (as parcelas de 1% vêm, em geral,
    # dentro do item FPM), por isso não vira variável anual; fica no arquivo mensal.
    sel = {("FPM", "FPM"): "fpm_credito_tesouro", ("FPM", "FUNDEB"): "fundeb_origem_fpm_tesouro"}
    t["col"] = list(zip(t["item"], t["transferencia"]))
    t = t[t["col"].isin(sel)]
    t["col"] = t["col"].map(sel)
    a = t.pivot_table(index=["cod_ibge", "ano"], columns="col", values="valor_mes", aggfunc="sum").reset_index()
    nm = t.groupby(["cod_ibge", "ano"])["mes"].nunique().rename("meses_fpm_tesouro").reset_index()
    a = a.merge(nm, on=["cod_ibge", "ano"], how="left")
    inc = ~a["ano"].isin(completos)
    for c in sel.values():
        if c in a:
            a.loc[inc, c] = np.nan
    a["ano_completo_tesouro"] = ~inc
    return a
