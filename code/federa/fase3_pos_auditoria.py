"""Fase III, diagnóstico do diferencial de gasto (correções C03 e C13; achados A06 e N3).

Mostra por que os 85% são uma ASSOCIAÇÃO e por que nenhum controle por dinheiro ou população os decompõe em causas. Nada aqui é estimativa de eficiência."""
from __future__ import annotations
import numpy as np
import pandas as pd
from . import config, fase3_dados as D
from .fase3_fronteira import AMB, PROD
from .fase3_modelos import FXN, REF, SEM, desenho, faixas, ols

V5 = "faixa: até 5 mil"


def base():
    a = D.amostra(D.ler("base_analise_fase3")).copy()
    for p in PROD: a["l" + p] = np.log(a[p])
    a["lfpm"], a["lrec"], a["lprop"] = np.log(a.fpm_pc_m), np.log(a.rec_corrente_bruta_pc_m), np.log(a.rec_tributaria_propria_pc_m.where(a.rec_tributaria_propria_pc_m > 0)); return a


def dif(a, y="lgasto", extra=(), cols=None, uf=True):
    c = (["l" + p for p in PROD] + AMB if cols is None else cols) + list(extra); q = a[np.isfinite(a[[y] + c].astype(float)).all(axis=1)]; m = ols(q[y], desenho(q, c, uf, fx=True), q.reg_intermediaria); ci = m.conf_int().loc[V5]; e = lambda v: 100 * np.expm1(v)
    return dict(diferenca_pct=e(m.params[V5]), ic_inf=e(ci[0]), ic_sup=e(ci[1]), municipios=len(q), r2=m.rsquared)


def modelos(a):
    """O que cada controle acrescentado faz com a diferença até 5 mil x 20 a 50 mil. A coluna `leitura` diz por que a queda não é uma parcela explicada."""
    E = [("Principal", {}, "Associação ajustada por resultados, condições sociais e Estado"), ("Sem os resultados sociais", dict(cols=list(AMB)), "Associação"), ("Só Estado", dict(cols=[]), "Associação"), ("Gasto sem previdência e encargos", dict(y="lgasto_sp"), "Associação"), ("+ log dos tributos próprios por habitante", dict(extra=["lprop"]), "Controle por dinheiro que não vem do FPM"),
         ("+ log da população", dict(extra=["lpop"]), "Repete o tamanho: a faixa e a população medem a mesma coisa"), ("+ log do FPM por habitante", dict(extra=["lfpm"]), "Repete o tamanho: abaixo de 10.188 habitantes o FPM é um valor fixo dividido pela população"), ("+ log da receita corrente por habitante", dict(extra=["lrec"]), "Repete o gasto: a prefeitura gasta quase tudo o que arrecada")]
    return pd.DataFrame([dict(modelo=n, **dif(a, **k), leitura=l) for n, k, l in E])


def suporte(a):
    """Existe cidade de referência com tanto FPM (ou receita) por habitante quanto as pequenas?"""
    p, r = faixas(a) == "até 5 mil", faixas(a) == REF; L = []
    for n, v in (("FPM por habitante", "fpm_pc_m"), ("Receita corrente por habitante", "rec_corrente_bruta_pc_m")):
        x = a[v]; q = a[p]; y = np.log(q[v]); X = np.column_stack([q.lpop, pd.get_dummies(q.uf, dtype=float)]); e = y - X @ np.linalg.lstsq(X, y, rcond=None)[0]
        L.append(dict(variavel=n, p5_ate5mil=x[p].quantile(.05), mediana_ate5mil=x[p].median(), mediana_referencia=x[r].median(), p95_referencia=x[r].quantile(.95), ate5mil_abaixo_do_p95_da_referencia_pct=100 * (x[p] <= x[r].quantile(.95)).mean(), explicado_por_populacao_e_estado_pct=100 * (1 - e.var() / y.var())))
    return pd.DataFrame(L)


def receita_e_gasto(a):
    q = (a.gasto / a.rec_corrente_bruta_pc_m).groupby(faixas(a), observed=True).quantile([.25, .5, .75]).unstack(); q.columns = ["p25", "mediana", "p75"]; return q.rename_axis("faixa").reset_index()


def mundos(a, B=20):
    """Dois mundos opostos simulados. No primeiro não há custo extra e a cidade gasta o que recebe; no segundo todo o custo extra é inevitável e a receita se ajusta a ele. O ruído foi calibrado pelo R2 observado."""
    g = np.random.default_rng(SEM); a = a[np.isfinite(a.lrec)].reset_index(drop=True); c = ["l" + p for p in PROD] + AMB; r2 = ols(a.lgasto, desenho(a, c + ["lrec"], fx=True), a.reg_intermediaria).rsquared; s = np.sqrt((1 - r2) * a.lgasto.var()); o = np.argsort(a.lpop.values); nec = np.empty(len(a)); nec[o] = pd.Series(a.lgasto.values[o]).rolling(301, min_periods=60, center=True).mean().values; L = []
    for n, k in (("Nenhum custo extra: a prefeitura gasta tudo o que recebe", 0), ("Todo o custo extra é inevitável: a receita se ajusta para cobri-lo", 100)):
        G = []
        for _ in range(B):
            if k == 0: rec = a.lrec; gas = rec + g.normal(-.1, s, len(a))
            else: gas = nec + g.normal(0, .15, len(a)); rec = gas + g.normal(.1, s, len(a))
            q = a.assign(yy=gas, rr=rec); G.append([dif(q, "yy", e)["diferenca_pct"] for e in ((), ("rr",), ("lfpm",))])
        m = np.mean(G, 0); L.append(dict(mundo=n, custo_extra_inevitavel_pct=k, sem_controle=m[0], com_receita=m[1], com_fpm=m[2]))
    return pd.DataFrame(L)


def populacao(a):
    """A diferença muda se o gasto for dividido por outra população? (as estimativas anteriores a 2022 têm quebra com o Censo)"""
    p = pd.read_parquet(config.PROCESSED / "painel_municipal_anual.parquet", columns=["cod_ibge", "ano", "populacao", "desp_total_exceto_intra_liq_real"]); p["cod_ibge"] = p.cod_ibge.astype(int); x = pd.read_parquet(config.PROCESSED / "fase2" / "declaracoes_anomalas_excluidas.parquet")[["cod_ibge", "ano"]].drop_duplicates().astype(int); p = p.merge(x.assign(r=1), how="left"); p = p[p.r.isna()].merge(a[["cod_ibge", "pop_censo2022"]], on="cod_ibge"); L = []
    for n, i, j, c in (("Como no relatório: população de cada ano", 2019, 2025, "populacao"), ("Censo 2022 em todos os anos", 2019, 2025, "pop_censo2022"), ("2019 a 2021, estimativas", 2019, 2021, "populacao"), ("2019 a 2021, Censo 2022", 2019, 2021, "pop_censo2022"), ("2024 e 2025", 2024, 2025, "populacao")):
        q = p[p.ano.between(i, j) & p.populacao.notna()]; L.append(dict(base=n, **dif(a.assign(yy=np.log(a.cod_ibge.map((q.desp_total_exceto_intra_liq_real / q[c]).groupby(q.cod_ibge).mean()))), "yy")))
    return pd.DataFrame(L)


def rodar():
    a = base()
    for n, f in (("diferencial_modelos", modelos), ("diferencial_suporte", suporte), ("diferencial_receita_e_gasto", receita_e_gasto), ("diferencial_mundos_simulados", mundos), ("diferencial_base_populacional", populacao)): D.salvar(f(a), n)
