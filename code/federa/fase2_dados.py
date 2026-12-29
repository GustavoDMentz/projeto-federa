"""Bases de trabalho da Fase II (não altera nenhum arquivo da Fase I)."""
from __future__ import annotations
import numpy as np
import pandas as pd
from . import config, fpm

OUT = config.PROCESSED / "fase2"
DCA = ["rec_corrente_bruta", "rec_tributaria_propria", "rec_transf_correntes", "rec_transf_uniao", "rec_transf_estados",
       "fpm_bruto", "fpm_liquido", "desp_total_exceto_intra_liq", "desp_f01_legislativa_liq", "desp_f04_administracao_liq",
       "desp_f10_saude_liq", "desp_f12_educacao_liq", "desp_pessoal_liq", "desp_investimentos_liq"]


def salvar(df: pd.DataFrame, nome: str) -> pd.DataFrame:
    OUT.mkdir(parents=True, exist_ok=True)
    df.to_parquet(OUT / f"{nome}.parquet", index=False)
    df.to_csv(OUT / f"{nome}.csv", index=False)
    return df


def carregar():
    b = pd.read_parquet(config.PROCESSED / "base_municipal_consolidada.parquet")
    p = pd.read_parquet(config.PROCESSED / "painel_municipal_anual.parquet")
    b["cod_ibge"], p["cod_ibge"] = b.cod_ibge.astype(int), p.cod_ibge.astype(int)
    return b, p


def painel_limpo(b, p, mensal):
    """Painel com o FPM creditado do Tesouro (12 meses) e a DCA sem declarações anômalas.

    Declaração anômala: receita corrente ou despesa total do ano menor que 1/3 ou maior que 3 vezes
    a mediana real do próprio município. A DCA inteira daquele ano é ignorada e listada em arquivo."""
    f = pd.read_parquet(config.INTERIM / "ipca_fatores_anuais.parquet").set_index("ano").fator_para_base
    p = p[["cod_ibge", "ano", "populacao", "pib"] + DCA].copy()
    an = mensal[mensal.ano <= 2025].groupby(["cod_ibge", "ano"]).agg(fpm=("fpm_creditado", "sum"), meses=("mes", "nunique")).reset_index()
    an.loc[an.meses < 12, "fpm"] = np.nan
    p = p.merge(an[["cod_ibge", "ano", "fpm"]], on=["cod_ibge", "ano"], how="left")
    p["fator"] = p.ano.map(f)
    ruim = pd.Series(False, index=p.index); motivos = []
    for c in ("rec_corrente_bruta", "desp_total_exceto_intra_liq"):
        r = p[c] * p.fator; r = r / r.groupby(p.cod_ibge).transform("median")
        m = (r > 3) | (r < 1 / 3); ruim |= m
        motivos.append(p.loc[m, ["cod_ibge", "ano", c]].rename(columns={c: "valor_declarado"}).assign(variavel=c, razao_mediana=r[m]))
    exc = pd.concat(motivos).merge(b[["cod_ibge", "municipio", "uf"]], on="cod_ibge").sort_values("razao_mediana")
    p["dca_anomala"] = ruim
    p.loc[ruim, DCA] = np.nan
    # receita própria negativa é estorno contábil: sem uso
    p.loc[p.rec_tributaria_propria < 0, "rec_tributaria_propria"] = np.nan
    p["admleg"] = p.desp_f04_administracao_liq + p.desp_f01_legislativa_liq
    p["rec_disponivel"] = p.rec_corrente_bruta
    for c in DCA + ["fpm", "admleg", "pib"]:
        p[c + "_r"] = p[c] * p.fator
        p[c + "_pc"] = p[c + "_r"] / p.populacao
    return p, exc


def corte(b, p):
    """Uma linha por município: médias 2019-2025 (reais de 2025) e razões somadas nos anos válidos."""
    g = p.groupby("cod_ibge")
    cols = [c for c in p.columns if c.endswith("_pc") or c.endswith("_r")]
    m = g[cols].mean().add_suffix("_m")
    m["n_anos_dca"] = g.rec_corrente_bruta.count(); m["n_anos_pc"] = g.rec_corrente_bruta_pc.count()

    def razao(num, den):
        ok = p[num].notna() & p[den].notna()
        s = p[ok].groupby("cod_ibge")[[num + "_r", den + "_r"]].sum()
        return s[num + "_r"] / s[den + "_r"]
    m["dep_fpm"] = razao("fpm_bruto", "rec_corrente_bruta")
    m["dep_transf"] = razao("rec_transf_correntes", "rec_corrente_bruta")
    m["part_propria"] = razao("rec_tributaria_propria", "rec_corrente_bruta")
    m["propria_sobre_despesa"] = razao("rec_tributaria_propria", "desp_total_exceto_intra_liq")
    m["propria_sobre_admleg"] = razao("rec_tributaria_propria", "admleg")
    m["admleg_sobre_despesa"] = razao("admleg", "desp_total_exceto_intra_liq")
    m["esforco_pib"] = razao("rec_tributaria_propria", "pib")
    pop = p[p.ano == 2025].set_index("cod_ibge").populacao.rename("pop2025")
    keep = ["cod_ibge", "municipio", "uf", "regiao", "area_km2", "densidade_hab_km2", "pop_censo2022", "taxa_urbanizacao_2022",
            "renda_dom_pc_media_2022", "share_renda_pc_ate_1_4_sm_2022", "share_renda_pc_ate_1_2_sm_2022", "pop_65mais_share_2022", "pop_0_14_share_2022"]
    c = b[keep].merge(pop, left_on="cod_ibge", right_index=True, how="left").merge(m, left_on="cod_ibge", right_index=True, how="left")
    c["capital"] = c.cod_ibge.isin(fpm.CAPITAIS)
    c["faixa"] = fpm.faixa_nome(c.pop2025)
    return c


def moda_log(s: pd.Series, tol: float = .003) -> float:
    """Valor mais comum: o candidato com mais municípios a até `tol` (em log) dele = cota unitária do Estado.
    Uma janela estreita evita que Estados com muitos coeficientes protegidos (ex.: AM em 2025) puxem a moda."""
    v = np.sort(np.log(s[s > 0].values))
    n = np.searchsorted(v, v + tol, side="right") - np.searchsorted(v, v - tol, side="left")
    i = n.argmax()
    return float(np.exp(np.median(v[np.abs(v - v[i]) <= tol])))


def coeficientes_implicitos(b, mensal):
    """Coeficiente efetivamente pago = crédito do município ÷ valor da cota de coeficiente 1,0 no Estado."""
    partes = []
    base = b[["cod_ibge", "municipio", "uf", "pop_censo2022"]]
    for ano, arq in fpm.POP_TCU.items():
        if arq == "censo2022":
            o = base[["cod_ibge", "pop_censo2022"]].rename(columns={"pop_censo2022": "pop"}).assign(nota_judicial=False)
        else:
            o = fpm.ler_pop_tcu(arq)
        n = 11 if ano == 2026 else 12
        x = mensal[mensal.ano == ano].groupby("cod_ibge").agg(credito=("fpm_creditado", "sum"), meses=("mes", "nunique")).reset_index()
        x = x[x.meses == n].merge(o, on="cod_ibge").merge(base[["cod_ibge", "municipio", "uf"]], on="cod_ibge")
        x = x[~x.cod_ibge.isin(fpm.CAPITAIS) & x["pop"].notna()].assign(ano=ano)
        x["coef_regra"] = fpm.coeficiente(x["pop"])
        q = x[x.coef_regra < 3.8]
        u = (q.credito / q.coef_regra).groupby(q.uf).apply(moda_log)
        x["cota_unitaria_uf"] = x.uf.map(u)
        x["coef_implicito"] = x.credito / x.cota_unitaria_uf     # inclui a Reserva quando coef >= 3,8
        partes.append(x)
    k = pd.concat(partes, ignore_index=True)
    k["razao"] = k.coef_implicito / k.coef_regra
    k["situacao"] = np.select([k.coef_regra >= 3.8, (k.razao - 1).abs() < .01, k.razao >= 1.01],
                              ["reserva (não comparável)", "igual à regra", "acima da regra (proteção ou decisão judicial)"], "abaixo da regra")
    return k
