"""Simulação 6 da Fase VII: compensar financeiramente as cidades que atendem pacientes das outras.

Usa as internações reais de 2024 e a conta de custo da Fase IV. A compensação só muda o dinheiro de lugar: a soma nacional é zero, então não há economia."""
from __future__ import annotations
import numpy as np
import pandas as pd
import statsmodels.api as sm
from . import fase7_dados as D
from .fase2_analises import gini
from .fase7_fpm import grupos_pobreza

NOMES = {"C1_uso_liquido": "6a. Quem usa paga; só o recurso próprio do polo", "C2_uso_bruto": "6b. Quem usa paga; toda a despesa do hospital municipal", "C3_fundo_fpm": "6c. Fundo tirado do FPM de todos; recurso próprio do polo", "C4_fundo_receita": "6d. Fundo pago na proporção da receita corrente; recurso próprio", "C5_fundo_so_excesso": "6e. Fundo do FPM; só onde o polo gasta mais que cidades parecidas"}


def excesso_proprio(d):
    """Gasto próprio em saúde (despesa menos repasses do SUS e do Estado) acima do previsto para cidades de mesmo porte, condição social e Estado que não são polo."""
    b = D.ler("base_regional", "fase4").set_index("cod_ibge"); p = D.ler("sih_municipios", "fase4").set_index("cod_ibge").papel_internacoes; own = d.cod_ibge.map(b.saude - b.sus_uniao - b.sus_estado); l = np.log(d.pop2025.clip(upper=500000))                         # acima de 500 mil há poucas cidades que não são polo: a curva não é prolongada
    X = sm.add_constant(pd.concat([pd.DataFrame(dict(l=l, l2=np.maximum(l - np.log(20000), 0), pob=d.pobreza22, renda=np.log(d.renda_dom_pc_media_2022), urb=d.urb22, dens=np.log(d.densidade_hab_km2), idosos=d.idosos22, jovens=d.jovens22)), pd.get_dummies(d.uf, drop_first=True, dtype=float)], axis=1)); ok = X.notna().all(axis=1) & own.notna(); polo = d.cod_ibge.map(p).eq("polo"); X = X.loc[:, (X[ok & ~polo] != 0).any()]; m = sm.OLS(own[ok & ~polo], X[ok & ~polo]).fit(); return own, own - m.predict(X).where(ok), polo, m.rsquared


def rodar(d):
    c = D.ler("sih_custo_nao_residentes", "fase4").set_index("cod_ibge"); g = lambda v: (d.cod_ibge.map(c[v]).fillna(0.) * 1e6).values; T = d.fpm_atual.sum(); at = d.fpm_atual.values; pop = d.pop2025.values.astype(float); R = d.rec_corrente_bruta_r.values; rec = np.nan_to_num(d.rec_corrente_bruta_r.fillna(d.rec_m).values)
    own, exc, polo, r2 = excesso_proprio(d); ld, lu, bd, bu = g("liquido_de_fora_mi"), g("liquido_usado_fora_mi"), g("bruto_de_fora_mi"), g("bruto_usado_fora_mi"); k = ld.sum() / lu.sum(); kb = bd.sum() / bu.sum()       # a pequena sobra (pacientes de cidades sem contas) é repartida entre quem usa
    lim = np.minimum(ld, np.nan_to_num(np.maximum(exc.values, 0)) * pop); X = {"C1_uso_liquido": (ld, lu * k), "C2_uso_bruto": (bd, bu * kb), "C3_fundo_fpm": (ld, ld.sum() * at / T), "C4_fundo_receita": (ld, ld.sum() * rec / rec.sum()), "C5_fundo_so_excesso": (lim, lim.sum() * at / T)}
    q5 = grupos_pobreza(d); L, LF = [], []; O = d[["cod_ibge", "municipio", "uf", "faixa", "pop2025"]].copy(); O["polo"] = polo.values; O["saude_propria_hab"], O["excesso_sobre_parecidas_hab"] = own, exc
    for n, (e, s) in X.items():
        v = e - s; assert abs(v.sum()) < 1, "a compensação não fecha"; rel = v / R; peq = pop <= 5000; po = polo.values; O[f"{n}_recebe"], O[f"{n}_paga"], O[f"{n}_saldo"], O[f"{n}_saldo_pct_receita"] = e, s, v, 100 * rel; tot = (R + v) / pop; ok = np.isfinite(tot)
        L.append(dict(cenario=NOMES[n], movimentado_bi=e.sum() / 1e9, pct_do_fpm=100 * e.sum() / T, saldo_que_muda_de_maos_bi=v[v > 0].sum() / 1e9, ganham=int((v > 1).sum()), perdem=int((v < -1).sum()), pop_ganha_mi=pop[v > 1].sum() / 1e6, polos_que_ganham=int((v[po] > 1).sum()), polos=int(po.sum()), parte_dos_polos_no_ganho_pct=100 * v[po & (v > 0)].sum() / v[v > 0].sum(), perdem_mais_2pct_receita=int((rel < -.02).sum()), perdem_mais_5pct_receita=int((rel < -.05).sum()), saldo_ate5mil_hab=v[peq].sum() / pop[peq].sum(), saldo_ate5mil_pct_receita=100 * np.nansum(v[peq]) / np.nansum(rec[peq]), saldo_mais_pobre_hab=v[q5 == 5].sum() / pop[q5 == 5].sum(), saldo_menos_pobre_hab=v[q5 == 1].sum() / pop[q5 == 1].sum(), gini_receita_antes=gini((R / pop)[ok], pop[ok]), gini_receita=gini(tot[ok], pop[ok])))
        t = pd.DataFrame(dict(faixa=d.faixa.astype(str), v=v, p=pop, r=rec)).groupby("faixa").agg(saldo_bi=("v", lambda x: x.sum() / 1e9), p=("p", "sum"), r=("r", "sum"), ganham=("v", lambda x: int((x > 1).sum())), perdem=("v", lambda x: int((x < -1).sum()))).reset_index(); t["saldo_hab"] = 1e9 * t.saldo_bi / t.p; t["saldo_pct_receita"] = 1e11 * t.saldo_bi / t.r; LF.append(t.drop(columns=["p", "r"]).assign(cenario=NOMES[n]))
    r = pd.DataFrame(L); r["r2_do_modelo_de_parecidas"] = r2; r["excesso_medio_dos_polos_hab"] = float(exc[polo].mean()); r["polos_acima_das_parecidas"] = int((exc[polo] > 0).sum()); D.salvar(r, "polos_resumo"); D.salvar(pd.concat(LF), "polos_por_faixa"); D.salvar(O, "polos_municipios")
    # sensibilidade: outras formas de medir o custo de quem vem de fora (Fase IV), regra "quem usa paga"
    a = D.ler("sih_custo_ajustado_municipios", "fase4").set_index("cod_ibge"); S = []
    for col in a.columns[1:]:
        v = d.cod_ibge.map(a.gasto - a[col]).fillna(0.).values * pop; v = v - v.sum() * np.where(v < 0, v, 0) / np.where(v < 0, v, 0).sum(); base = X["C1_uso_liquido" if "líquido" in col else "C2_uso_bruto"]; b0 = base[0] - base[1]; S.append(dict(medida=col, saldo_que_muda_de_maos_bi=v[v > 0].sum() / 1e9, ganham=int((v > 1).sum()), perdem=int((v < -1).sum()), mesmo_sinal_da_conta_principal_pct=100 * np.average((np.sign(v) == np.sign(b0))), saldo_ate5mil_hab=v[pop <= 5000].sum() / pop[pop <= 5000].sum()))
    D.salvar(pd.DataFrame(S), "polos_sensibilidade")
