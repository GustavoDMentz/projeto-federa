"""Eficiência por município, por porte, concordância entre métodos e estabilidade das posições."""
from __future__ import annotations
from multiprocessing import get_context
import numpy as np
import pandas as pd
from scipy.stats import rankdata, spearmanr
from . import fase3_fronteira as F
from .fase3_modelos import FXN, REF, SEM, ESPEC, desenho, faixas, ols

PRINC = {"sfa_producao": "produção: com ambiente", "sfa_custo": "custo: com ambiente", "sfa_ips": "produção: com ambiente, IPS sem sobreposição"}   # distribuição exponencial
_g = {}


def _dea(arg):
    s, m = arg; X, Y = _g["xy"]; r = np.random.default_rng([SEM, s]).choice(len(X), m, replace=False); return F.dea(X, Y, r)[0].astype("f4"), F.dea(X, Y, r, "insumo")[0].astype("f4")


def _sfa(arg):
    """Reamostra regiões inteiras, reestima e sorteia u dado o erro composto: junta incerteza dos parâmetros e do ruído."""
    s, n = arg; y, X, q, z, t0, nomes, reg = _g["sfa"][n]; rng = np.random.default_rng([SEM, s, 7]); g = rng.choice(len(reg), len(reg)); i = np.concatenate([reg[j] for j in g])
    b = F.SFA(y[i], X[i], "exponencial", sinal=q, ini=t0, nomes=nomes, esc=(X.mean(0), X.std(0))); full = F.SFA.__new__(F.SFA); full.__dict__.update(b.__dict__); full.y, full.X = y, (X - b.m) / b.d; full.Zu = full.Zv = np.ones((len(y), 1)); e, su, sv, _ = full.partes(b.t); m = -q * e - sv ** 2 / su
    from scipy.stats import norm
    lo = norm.cdf(-m / sv); u = m + sv * norm.ppf(np.clip(lo + rng.random(len(y)) * (1 - lo), 1e-12, 1 - 1e-12)); return full.eficiencia(b.t).astype("f4"), np.exp(-np.maximum(u, 0)).astype("f4"), (b.coef("lpop") if "lpop" in nomes else np.nan), bool(b.ok)


def _ajuste(arg):
    n, dist, h = arg; y, D, q, z = _g["esp"][n]; return F.SFA(y, D.values, dist, z if h else None, z if h else None, q, nomes=list(D.columns))


def rodar(f, args, proc=4, lote=4):
    with get_context("fork").Pool(proc) as p: return p.map(f, args, chunksize=lote)


def escores(a):
    X, Y = F.xy(a); E = a[["cod_ibge", "municipio", "uf"]].assign(faixa=faixas(a), populacao=a.pop_censo2022.astype(int)); phi, ef = F.dea(X, Y); E["dea_produto"] = 1 / phi; E["dea_insumo"], _ = F.dea(X, Y, orient="insumo"); E["na_fronteira_dea"] = np.isin(np.arange(len(a)), ef)
    E["ordem_m"] = 1 / F.ordem_m(X, Y); R, mods = [], {}; _g["esp"] = F.especificacoes(a)
    # a normal truncada tende à exponencial (mu muito negativo): registrada só sem ambiente
    t = [(n, d, h) for n in _g["esp"] for d, h in (("meia-normal", 0), ("exponencial", 0), ("normal truncada", 0), ("meia-normal", 1)) if d != "normal truncada" or "sem ambiente" in n]
    for (n, dist, h), m in zip(t, rodar(_ajuste, t, lote=1)):
        mods[n, dist, h] = m; e = m.eficiencia()
        R.append(dict(modelo=n, variancia_por_porte=bool(h), **m.resumo(), eficiencia_media=e.mean(), elasticidade_pop=m.coef("lpop") if "lpop" in m.nomes else np.nan, mu=m.t[-1] if dist == "normal truncada" else np.nan))
    for k, n in PRINC.items(): E[k] = mods[n, "exponencial", 0].eficiencia(); E[k + "_porte"] = mods[n, "meia-normal", 1].eficiencia()
    E["sfa_sem_ambiente"] = mods["produção: sem ambiente", "exponencial", 0].eficiencia(); c = ESPEC["4. + condições de 2010"][0]; E["residuo_mqo"] = ols(a.servicos, desenho(a, ["lgasto"] + c), a.reg_intermediaria).resid.values
    return E, pd.DataFrame(R), mods, phi


def dif_faixas(v, fx, g, B=400, rng=None):
    """Média da faixa menos a média de 20 a 50 mil; intervalo por reamostragem de regiões inteiras."""
    rng = rng or np.random.default_rng(SEM); G = pd.factorize(g)[0]; ng = G.max() + 1; K = np.array([(fx == f) for f in FXN]); S = np.array([[np.bincount(G[k], v[k], ng), np.bincount(G[k], minlength=ng)] for k in K]); r = FXN.index(REF); o = []
    for _ in range(B): w = np.bincount(rng.integers(0, ng, ng), minlength=ng); m = (S[:, 0] @ w) / np.maximum(S[:, 1] @ w, 1e-9); o.append(m - m[r])
    m = S[:, 0].sum(1) / S[:, 1].sum(1); return m, m - m[r], *np.quantile(o, [.025, .975], axis=0)


def bootstrap(a, E, phi, mods, Bd=200, Bs=200, mfrac=.4):
    X, Y = F.xy(a); n = len(a); m = int(n * mfrac); _g["xy"] = (X, Y); G = pd.factorize(a.reg_intermediaria)[0]; reg = [np.flatnonzero(G == i) for i in range(G.max() + 1)]; esp = F.especificacoes(a)
    _g["sfa"] = {k: (*[(esp[nm][0], esp[nm][1].values, esp[nm][2], esp[nm][3])][0], mods[nm, "exponencial", 0].t, list(esp[nm][1].columns), reg) for k, nm in PRINC.items()}
    r = rodar(_dea, [(s, m) for s in range(Bd)]); ph = np.stack([x[0] for x in r]); th = np.stack([x[1] for x in r]); c = (m / n) ** (2 / 7)     # taxa de convergência do DEA: 2/(insumos+produtos+1)
    E["dea_produto_corrigido"] = 1 / (phi - c * (np.nanmean(ph, 0) - phi)); pct = lambda M: 100 * (np.apply_along_axis(rankdata, 1, M) - .5) / n; P = {}
    P["dea_produto"] = pct(1 / np.nan_to_num(ph, nan=1.)); P["dea_insumo"] = pct(np.where(np.isnan(th), np.nanmax(th, 1, keepdims=True), th)); sf = rodar(_sfa, [(s, k) for k in PRINC for s in range(Bs)]); par = {}
    for j, k in enumerate(PRINC): b = sf[j * Bs:(j + 1) * Bs]; P[k] = pct(np.stack([x[1] for x in b])); P[k + "_so_parametros"] = pct(np.stack([x[0] for x in b])); par[k] = np.array([x[2] for x in b]); par[k + "_ok"] = np.mean([x[3] for x in b])
    S = []
    for k, M in P.items():
        lo, hi = np.quantile(M, [.025, .975], axis=0); w = hi - lo; base = k.replace("_so_parametros", ""); p0 = 100 * (rankdata(E[base]) - .5) / n
        if "_so_" not in k: E[k + "_pos"], E[k + "_pos_inf"], E[k + "_pos_sup"] = p0, lo, hi
        q5 = p0 >= 80; S.append(dict(metodo=k, reamostragens=len(M), largura_mediana=np.median(w), largura_p90=np.quantile(w, .9), seguros_no_quinto_superior=int((lo >= 80).sum()), seguros_no_quinto_inferior=int((hi <= 20).sum()), estimados_por_quinto=int(q5.sum()), permanencia_no_quinto_superior=(M[:, q5] >= 80).mean(), correlacao_mediana=np.median([spearmanr(x, p0)[0] for x in M])))
    return E, pd.DataFrame(S), par


def segunda_etapa(a, phi):
    c = [v for v in F.AMB]; X = desenho(a, c, fx=True); return F.truncada(phi, X.values, list(X.columns), B=200).query("not variavel.str.startswith('uf_')")


def concordancia(E):
    m = ["dea_produto", "dea_insumo", "ordem_m", "sfa_sem_ambiente", "sfa_producao", "sfa_custo", "sfa_ips", "residuo_mqo"]; C = E[m].corr(method="spearman"); q = E[m].rank(pct=True); L = []
    for x in m:
        for y in m: L.append(dict(metodo_1=x, metodo_2=y, spearman=C.loc[x, y], mesmo_quinto_superior=((q[x] > .8) & (q[y] > .8)).sum() / (q[x] > .8).sum()))
    return pd.DataFrame(L)


def sensibilidade(a, E, phi):
    """O que muda no DEA sem os extremos, com outros resultados, com um só insumo ou comparando só portes iguais."""
    X, Y = F.xy(a); fx = faixas(a); n = len(a); L = []; b0 = 1 / phi
    def add(nome, v, ok=None):
        k = np.isfinite(v) if ok is None else ok & np.isfinite(v); m = {f: v[k & (fx == f)].mean() for f in FXN}; L.append(dict(variante=nome, municipios=int(k.sum()), spearman_com_principal=spearmanr(v[k], b0[k])[0], media=v[k].mean(), **m))
    add("principal", b0); e = np.flatnonzero(E.na_fronteira_dea); fora = np.setdiff1d(np.arange(n), e); add("sem os municípios da fronteira", 1 / F.dea(X, Y, fora)[0], ~E.na_fronteira_dea.values)
    lim = (a[F.INS + F.PROD].rank(pct=True).pipe(lambda r: (r > .01) & (r < .99)).all(axis=1)).values; add("sem 1% em cada ponta", 1 / F.dea(X, Y, np.flatnonzero(lim))[0], lim)
    Y2 = a[["serv_saude", "serv_educacao", "coleta_lixo"]].values; k = Y2.min(1) > 0; add("coleta de lixo no lugar dos serviços urbanos", 1 / F.dea(X[k], Y2[k] / Y2[k].mean(0))[0] if k.all() else np.where(k, 1 / F.dea(X, np.maximum(Y2, .01) / Y2.mean(0))[0], np.nan))
    add("um só insumo: gasto total", 1 / F.dea(a[["gasto"]].values / a.gasto.mean(), Y)[0]); add("um só insumo: gasto sem previdência e encargos", 1 / F.dea(a[["gasto_sem_prev"]].values / a.gasto_sem_prev.mean(), Y)[0])
    add("ordem-m, m=50", 1 / F.ordem_m(X, Y, 50)); add("ordem-m, m=300", 1 / F.ordem_m(X, Y, 300)); v = np.empty(n)
    for g in (["até 5 mil"], ["5 a 10,2 mil"], ["10,2 a 20 mil"], ["20 a 50 mil"], ["50 a 100 mil"], ["100 a 500 mil", "mais de 500 mil"]): i = np.flatnonzero(np.isin(fx, g)); v[i] = 1 / F.dea(X[i], Y[i])[0]
    add("fronteira só do próprio porte", v); return pd.DataFrame(L)


def escala_custo(a, B=200):
    """Gasto por habitante para os mesmos resultados e o mesmo ambiente, por faixa (referência: 20 a 50 mil). MQO e fronteira."""
    z = a.assign(**{"l" + p: np.log(a[p]) for p in F.PROD}); L = []
    for nome, c, uf in (("mesmos resultados", ["l" + p for p in F.PROD], False), ("mesmos resultados, ambiente e Estado", ["l" + p for p in F.PROD] + F.AMB, True)):
        X = desenho(z, c, uf, fx=True); m = ols(z.lgasto, X, a.reg_intermediaria); ci = m.conf_int(); s = F.SFA(z.lgasto.values, X.values, "exponencial", sinal=-1, nomes=list(X.columns))
        for f in FXN: v = "faixa: " + f; e = (lambda x: 100 * (np.exp(x) - 1)); L.append(dict(comparacao=nome, faixa=f, mqo_pct=e(m.params.get(v, 0.)), ic_inf=e(ci.loc[v, 0]) if v in ci.index else 0., ic_sup=e(ci.loc[v, 1]) if v in ci.index else 0., fronteira_pct=e(s.coef(v)) if v in X else 0.))
    return pd.DataFrame(L)


def custo_por_funcao(a):
    """Diferença de gasto por habitante até 5 mil x 20 a 50 mil, por função, com os mesmos resultados, ambiente e Estado."""
    z = a.assign(**{"l" + p: np.log(a[p]) for p in F.PROD}); z["resto"] = z.gasto - z.g_saude - z.g_educ - z.g_admleg; X = desenho(z, ["l" + p for p in F.PROD] + F.AMB, fx=True); L = []
    for n, c in (("Total", "gasto"), ("Saúde", "g_saude"), ("Educação", "g_educ"), ("Administração e Legislativo", "g_admleg"), ("Demais funções", "resto")):
        k = (z[c] > 0) & z[c].notna(); m = ols(np.log(z[c][k]), X[k], z.reg_intermediaria[k]); ci = m.conf_int(); v = "faixa: até 5 mil"; e = lambda x: 100 * (np.exp(x) - 1)
        L.append(dict(funcao=n, municipios=int(k.sum()), dif_pct=e(m.params[v]), ic_inf=e(ci.loc[v, 0]), ic_sup=e(ci.loc[v, 1]), mediana_ate5mil=z[c][k & (z.pop_censo2022 <= 5000)].median(), mediana_20a50=z[c][k & z.pop_censo2022.between(20001, 50000)].median()))
    return pd.DataFrame(L)


def janela_recente(a, base):
    """Repete os resultados principais com o gasto de 2023-2025 (médias da Fase I), sem os que divergem mais de 2 vezes da média longa."""
    g = a.cod_ibge.map(base.set_index("cod_ibge")["desp_total_exceto_intra_liq_real_pc__media_2023_2025"]); k = ((g / a.gasto) > .5) & ((g / a.gasto) < 2); s = a[k].reset_index(drop=True); s["lgasto"] = np.log(g[k].values); L = []; c = ESPEC["4. + condições de 2010"][0]
    for y in ("ips", "ips_restrito", "servicos"): m = ols(s[y], desenho(s, ["lgasto"] + c), s.reg_intermediaria); ci = m.conf_int().loc["lgasto"]; L.append(dict(medida="associação do gasto com " + y, valor=m.params["lgasto"], ic_inf=ci[0], ic_sup=ci[1], municipios=len(s)))
    e = escala_custo(s).query("faixa=='até 5 mil' and comparacao.str.contains('ambiente')").iloc[0]; L.append(dict(medida="custo extra até 5 mil (%), mesmos resultados e ambiente", valor=e.mqo_pct, ic_inf=e.ic_inf, ic_sup=e.ic_sup, municipios=len(s))); return pd.DataFrame(L)
