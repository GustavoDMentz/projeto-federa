"""Cenários de distribuição do FPM de 2025. Todos repartem exatamente o total nacional creditado no ano.

São simulações contábeis de primeira rodada: não preveem reação de prefeituras, do FUNDEB (que retém 20% do FPM
regular) nem da arrecadação, e não são estimativas causais."""
from __future__ import annotations
import numpy as np
import pandas as pd
from . import fpm
from .fase2_analises import gini, quantil

NOMES = {
    "S1_regra_sem_protecao": "1. Regra atual sem proteções nem decisões judiciais",
    "S2_sem_degraus": "2. Regra atual sem degraus (coeficiente contínuo)",
    "S3_cota_nacional": "3. Mesma cota em todos os Estados",
    "S4_por_habitante": "4. Valor igual por habitante",
    "S5_pop_pobreza": "5. População e pobreza",
    "S6_fixo_mais_habitante": "6. Parte fixa por município + por habitante",
    "S7_equalizacao": "7. Completar a capacidade fiscal",
}


def base_cenarios(p, c, k, mensal):
    a = mensal[mensal.ano == 2025].groupby("cod_ibge").fpm_creditado.sum().rename("fpm_atual")
    d = c[["cod_ibge", "municipio", "uf", "regiao", "faixa", "capital", "pop2025", "pop_censo2022", "share_renda_pc_ate_1_2_sm_2022", "renda_dom_pc_media_2022"]].merge(a, left_on="cod_ibge", right_index=True)
    x = p[p.ano == 2025].set_index("cod_ibge"); y = p[p.ano == 2024].set_index("cod_ibge")
    # receita e custo de 2025; quando a DCA de 2025 falta ou é anômala, 2024 em reais de 2025 (marcado)
    for v in ("rec_corrente_bruta_r", "rec_tributaria_propria_r", "rec_transf_estados_r", "admleg_r"):
        d[v] = d.cod_ibge.map(x[v]).fillna(d.cod_ibge.map(y[v]))
    d["ano_dca"] = np.where(d.cod_ibge.map(x.rec_corrente_bruta_r).notna(), 2025, np.where(d.cod_ibge.map(y.rec_corrente_bruta_r).notna(), 2024, np.nan))
    q = k[k.ano == 2025].set_index("cod_ibge")
    for v in ("pop", "coef_regra", "coef_implicito", "cota_unitaria_uf", "situacao"):
        d["tcu_" + v] = d.cod_ibge.map(q[v])
    d["capacidade"] = d.rec_tributaria_propria_r + d.rec_transf_estados_r
    return d.reset_index(drop=True)


def regra_tcu(d, T, pib_uf, pib_br, coef=None, cota_nacional=False):
    """Aplica a repartição legal (10% capitais, 86,4% interior por Estado, 3,6% Reserva)."""
    out = pd.Series(0.0, index=d.index); fr = pd.Series(fpm.fator_renda(d.uf.map(pib_uf), pib_br), index=d.index)
    cap = d.capital; pop = d.tcu_pop.fillna(d.pop2025)
    w = fpm.fator_populacao(100 * pop[cap] / pop[cap].sum()) * fr[cap]; out[cap] = T * fpm.PARTES["capitais"] * w / w.sum()
    it = ~cap; lam = pd.Series(fpm.coeficiente(pop) if coef is None else coef(pop), index=d.index)
    if cota_nacional:
        out[it] = T * fpm.PARTES["interior"] * lam[it] / lam[it].sum()
    else:
        pu = pd.Series(fpm.PART_UF); pu = pu / pu.sum()
        out[it] = T * fpm.PARTES["interior"] * d.uf[it].map(pu) * lam[it] / lam[it].groupby(d.uf[it]).transform("sum")
    rs = it & (pop >= fpm.POP_RESERVA)
    w = fpm.fator_populacao(100 * pop[rs] / pop[rs].sum()) * fr[rs]; out[rs] += T * fpm.PARTES["reserva"] * w / w.sum()
    return out


def proporcional(d, peso, T, manter_capitais=False, fixo=0.0):
    """Reparte T pelo peso; quem não tem o dado do peso mantém o FPM atual e fica fora do rateio."""
    out = pd.Series(np.nan, index=d.index); sem = peso.isna(); out[sem] = d.fpm_atual[sem]
    grupos = [d.capital & ~sem, ~d.capital & ~sem] if manter_capitais else [~sem]
    for g in grupos:
        R = d.fpm_atual[g].sum(); out[g] = fixo + (R - fixo * g.sum()) * peso[g] / peso[g].sum()
    return out


def equalizar(d, T):
    """Acha o piso G (R$/hab.) tal que soma de max(0, G·pop − capacidade) = montante; capacidade = própria + transferências do Estado."""
    sem = d.capacidade.isna() | (d.capacidade <= 0); out = pd.Series(np.nan, index=d.index); out[sem] = d.fpm_atual[sem]
    R = d.fpm_atual[~sem].sum(); cap, pop = d.capacidade[~sem], d.pop2025[~sem]; lo, hi = 0.0, 1e5
    for _ in range(200):
        G = (lo + hi) / 2; s = np.maximum(0, G * pop - cap).sum(); lo, hi = (G, hi) if s < R else (lo, G)
    v = np.maximum(0, G * pop - cap); out[~sem] = v * R / v.sum(); return out, G


def cenarios(d, pib_uf, pib_br, fixo):
    T = d.fpm_atual.sum(); pob = d.share_renda_pc_ate_1_2_sm_2022
    s = pd.DataFrame(index=d.index)
    s["S1_regra_sem_protecao"] = regra_tcu(d, T, pib_uf, pib_br)
    s["S2_sem_degraus"] = regra_tcu(d, T, pib_uf, pib_br, coef=fpm.coeficiente_continuo)
    s["S3_cota_nacional"] = regra_tcu(d, T, pib_uf, pib_br, cota_nacional=True)
    s["S4_por_habitante"] = proporcional(d, d.pop2025.astype(float), T)
    s["S5_pop_pobreza"] = proporcional(d, d.pop2025 * pob, T)
    s["S6_fixo_mais_habitante"] = proporcional(d, d.pop2025.astype(float), T, fixo=fixo)
    s["S7_equalizacao"], G = equalizar(d, T)
    sens = {
        "S4 mantendo os 10% das capitais": proporcional(d, d.pop2025.astype(float), T, manter_capitais=True),
        "S4 com população do Censo 2022": proporcional(d, d.pop_censo2022.astype(float), T),
        "S5 com metade do peso da pobreza": proporcional(d, d.pop2025 * pob ** .5, T),
        "S5 mantendo os 10% das capitais": proporcional(d, d.pop2025 * pob, T, manter_capitais=True),
        "S6 com metade da parte fixa": proporcional(d, d.pop2025.astype(float), T, fixo=fixo / 2),
        "S6 com o dobro da parte fixa": proporcional(d, d.pop2025.astype(float), T, fixo=fixo * 2),
        "S6 mantendo os 10% das capitais": proporcional(d, d.pop2025.astype(float), T, manter_capitais=True, fixo=fixo),
        "Meio caminho: metade atual, metade S4": .5 * d.fpm_atual + .5 * s["S4_por_habitante"],
        "Meio caminho: metade atual, metade S6": .5 * d.fpm_atual + .5 * s["S6_fixo_mais_habitante"],
    }
    return s, pd.DataFrame(sens), T, G


def resumo(d, v, nome, T):
    dif = v - d.fpm_atual; pc = v / d.pop2025; rel = dif / d.rec_corrente_bruta_r
    g, l = dif > 1, dif < -1; pop = d.pop2025; ok = rel.notna()
    pb = d.share_renda_pc_ate_1_2_sm_2022; q = pb.notna()
    r = dict(cenario=nome, total_bi=v.sum() / 1e9, erro_no_total_reais=v.sum() - T, ganham=int(g.sum()), perdem=int(l.sum()),
             pop_ganha_mi=pop[g].sum() / 1e6, pop_perde_mi=pop[l].sum() / 1e6, valor_redistribuido_bi=dif[g].sum() / 1e9,
             valor_redistribuido_pct=100 * dif[g].sum() / T, perdem_mais_10pct_receita=int((rel < -.10).sum()), perdem_mais_20pct_receita=int((rel < -.20).sum()),
             municipios_com_receita=int(ok.sum()), gini_fpm_por_hab=gini(pc, pop), fpm_pc_quinto_mais_pobre=np.nan, fpm_pc_quinto_menos_pobre=np.nan)
    lim = [quantil(pb[q], pop[q], z) for z in (.2, .8)]
    r["fpm_pc_quinto_menos_pobre"] = v[pb <= lim[0]].sum() / pop[pb <= lim[0]].sum(); r["fpm_pc_quinto_mais_pobre"] = v[pb >= lim[1]].sum() / pop[pb >= lim[1]].sum()
    tot = (d.rec_corrente_bruta_r + dif) / pop; r["gini_receita_corrente_por_hab"] = gini(tot[ok], pop[ok])
    z = d.admleg_r.notna() & d.rec_tributaria_propria_r.notna(); r["nao_cobrem_admleg_com_propria_e_fpm"] = int(((v + d.rec_tributaria_propria_r)[z] < d.admleg_r[z]).sum())
    return r


def por_grupo(d, s, grupo):
    out = []
    for n in s.columns:
        t = pd.DataFrame({"g": d[grupo].astype(str), "novo": s[n], "atual": d.fpm_atual, "pop": d.pop2025, "rec": d.rec_corrente_bruta_r})
        t["dif"] = t.novo - t.atual; t["ganha"], t["perde"], t["rel"] = t.dif > 1, t.dif < -1, 100 * t.dif / t.rec
        a = t.groupby("g").agg(municipios=("dif", "size"), ganham=("ganha", "sum"), perdem=("perde", "sum"), dif_bi=("dif", lambda x: x.sum() / 1e9), novo=("novo", "sum"), atual=("atual", "sum"),
                               pop=("pop", "sum"), impacto_mediano_receita_pct=("rel", "median")).reset_index(names=grupo)
        a["variacao_pct"] = 100 * (a.novo / a.atual - 1); a["fpm_pc_novo"], a["fpm_pc_atual"] = a.novo / a["pop"], a.atual / a["pop"]
        out.append(a.drop(columns=["novo", "atual", "pop"]).assign(cenario=n))
    return pd.concat(out, ignore_index=True)
