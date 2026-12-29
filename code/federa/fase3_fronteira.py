"""Fronteiras: DEA, ordem-m e fronteira estocástica (SFA), com reamostragem.

DEA: 3 insumos por habitante (saúde, educação, demais gastos) e 3 resultados (saúde básica, ensino fundamental, serviços urbanos).
Retornos variáveis, porque insumos e resultados já são razões. Por isso o DEA daqui não mede economia de escala populacional:
ela é medida na fronteira de custo."""
from __future__ import annotations
import numpy as np
import pandas as pd
import highspy
from scipy.optimize import minimize
from scipy.special import log_ndtr
from scipy.stats import norm, rankdata
from .fase3_dados import CONT22, PRE10
from .fase3_modelos import FXN, REF, SEM, faixas, desenho

INS, PROD = ["g_saude", "g_educ", "g_outros"], ["serv_saude", "serv_educacao", "serv_urbano"]


def xy(a):
    X, Y = a[INS].values, a[PROD].values
    return X / X.mean(0), Y / Y.mean(0)


def nao_dominados(X, Y):
    Z = np.c_[-X, Y]; o = np.argsort(-Z.sum(1)); Z = Z[o]; keep = np.zeros((0, Z.shape[1])); idx = []
    for i, z in enumerate(Z):                                   # dominante tem soma maior: basta olhar os já aceitos
        if not (keep >= z).all(1).any(): keep = np.vstack([keep, z]); idx.append(o[i])
    return np.array(idx)


def lp(Xr, Yr, Xo, Yo, orient="produto"):
    """Escore de Farrell com retornos variáveis. produto: phi >= 1 (quanto o resultado poderia crescer com o mesmo gasto).
    insumo: theta <= 1 (gasto que bastaria para o mesmo resultado)."""
    n, p, q = len(Xr), Xr.shape[1], Yr.shape[1]; h = highspy.Highs(); h.setOptionValue("output_flag", False); h.setOptionValue("threads", 1); inf = highspy.kHighsInf
    m = highspy.HighsLp(); m.num_col_, m.num_row_ = n + 1, p + q + 1; m.col_cost_ = np.r_[-1. if orient == "produto" else 1., np.zeros(n)]; m.col_lower_ = np.zeros(n + 1); m.col_upper_ = np.full(n + 1, inf)
    m.row_lower_ = np.r_[np.full(p, -inf), np.zeros(q), 1.]; m.row_upper_ = np.r_[np.ones(p), np.full(q, inf), 1.]
    A = np.vstack([np.ones(n + 1), np.zeros((0, n + 1))]); A = np.vstack([np.c_[np.full(p, 1e-9), Xr.T], np.c_[np.full(q, 1e-9), Yr.T], np.r_[0., np.ones(n)]])
    m.a_matrix_.format_ = highspy.MatrixFormat.kColwise; r = p + q + 1; m.a_matrix_.start_ = np.arange(0, r * (n + 1) + 1, r); m.a_matrix_.index_ = np.tile(np.arange(r), n + 1); m.a_matrix_.value_ = A.T.ravel(); h.passModel(m)
    out = np.full(len(Xo), np.nan)
    for i, (x, y) in enumerate(zip(Xo, Yo)):
        for j in range(p):
            if orient == "produto": h.changeRowBounds(j, -inf, x[j]); h.changeCoeff(j, 0, 0.)
            else: h.changeRowBounds(j, -inf, 0.); h.changeCoeff(j, 0, -x[j])
        for j in range(q):
            if orient == "produto": h.changeRowBounds(p + j, 0., inf); h.changeCoeff(p + j, 0, -y[j])
            else: h.changeRowBounds(p + j, y[j], inf); h.changeCoeff(p + j, 0, 0.)
        h.run()
        if h.getModelStatus() == highspy.HighsModelStatus.kOptimal: out[i] = h.getInfo().objective_function_value * (-1 if orient == "produto" else 1)
    return out


def eficientes(X, Y):
    r = nao_dominados(X, Y); f = lp(X[r], Y[r], X[r], Y[r]); return r[f < 1 + 1e-7]


def dea(X, Y, ref=None, orient="produto"):
    """Escores de todos contra a fronteira de `ref` (padrão: todos). Fora da amostra de referência o escore pode passar da fronteira."""
    Xr, Yr = (X, Y) if ref is None else (X[ref], Y[ref]); e = eficientes(Xr, Yr); return lp(Xr[e], Yr[e], X, Y, orient), (e if ref is None else ref[e])


def ordem_m(X, Y, m=100):
    """Resultado possível comparado ao melhor de m municípios sorteados entre os que gastam até o mesmo (esperança exata). Resiste a extremos."""
    o = np.empty(len(X))
    for i in range(len(X)):
        k = (X <= X[i]).all(1); r = np.sort((Y[k] / Y[i]).min(1)); N = len(r); c = (np.arange(N + 1) / N) ** m; o[i] = r @ np.diff(c)
    return o


# ------------------------------------------------------------- fronteira estocástica
class SFA:
    """y = Xb + v - s*u, u>=0. dist: 'meia-normal', 'exponencial' ou 'normal truncada'. Zu, Zv: variância de u e v podem depender do porte.
    s=1 produção (u reduz o resultado); s=-1 custo (u aumenta o gasto)."""
    def __init__(s, y, X, dist="meia-normal", Zu=None, Zv=None, sinal=1, ini=None, nomes=None, esc=None):
        n = len(y); s.y, s.sinal, s.dist, s.nomes = y, sinal, dist, nomes; s.m, s.d = esc if esc else (X.mean(0), X.std(0)); s.m, s.d = s.m.copy(), s.d.copy(); s.m[s.d == 0], s.d[s.d == 0] = 0, 1; s.X = (X - s.m) / s.d; s.Zu = np.c_[np.ones(n), Zu] if Zu is not None else np.ones((n, 1)); s.Zv = np.c_[np.ones(n), Zv] if Zv is not None else np.ones((n, 1))
        s.k, s.ku, s.kv = X.shape[1], s.Zu.shape[1], s.Zv.shape[1]; b = np.linalg.lstsq(s.X, y, rcond=None)[0]; e = y - s.X @ b; s.skew = ((e - e.mean()) ** 3).mean() / e.std() ** 3; s.ll_mqo = norm.logpdf(e, 0, e.std()).sum(); best = None
        for w in (.3, .6) if ini is None else (None,):
            t0 = ini if ini is not None else np.r_[b, np.log(e.std() * w), np.zeros(s.ku - 1), np.log(e.std() * np.sqrt(1 - w * w * .36)), np.zeros(s.kv - 1), [0.] * (dist == "normal truncada")]
            if ini is None: t0[0] += sinal * e.std() * w * .8
            r = minimize(lambda t: s.nll(t), t0, jac=lambda t: s.grad(t), method="L-BFGS-B", options=dict(maxiter=1500, maxfun=4000, ftol=1e-11)); best = r if best is None or r.fun < best.fun else best
        s.t, s.ll, s.ok = best.x, -best.fun, best.success
    def partes(s, t):
        b = t[:s.k]; su = np.exp(np.clip(s.Zu @ t[s.k:s.k + s.ku], -12, 5)); sv = np.exp(np.clip(s.Zv @ t[s.k + s.ku:s.k + s.ku + s.kv], -12, 5)); mu = t[-1] if s.dist == "normal truncada" else 0.
        return s.y - s.X @ b, su, sv, mu
    def nll(s, t):
        e, su, sv, mu = s.partes(t); q = s.sinal
        if s.dist == "exponencial": return -(-np.log(su) + sv ** 2 / (2 * su ** 2) + q * e / su + log_ndtr(-q * e / sv - sv / su)).sum()
        S = np.hypot(su, sv); mu_s = (mu * sv ** 2 - q * e * su ** 2) / S ** 2; ss = su * sv / S
        return -(norm.logpdf((e + q * mu) / S) - np.log(S) + log_ndtr(mu_s / ss) - log_ndtr(mu / su)).sum()
    def grad(s, t):
        """Analítica em b; diferenças centrais nos poucos parâmetros de variância."""
        e, su, sv, mu = s.partes(t); q = s.sinal; h = lambda z: np.exp(norm.logpdf(z) - log_ndtr(z))
        if s.dist == "exponencial": z = -q * e / sv - sv / su; de = q / su - h(z) * q / sv
        else: S = np.hypot(su, sv); ss = su * sv / S; z = (mu * sv ** 2 - q * e * su ** 2) / S ** 2 / ss; de = -(e + q * mu) / S ** 2 - h(z) * q * su ** 2 / S ** 2 / ss
        g = np.zeros_like(t); g[:s.k] = s.X.T @ de
        for j in range(s.k, len(t)): a, c = t.copy(), t.copy(); a[j] += 1e-5; c[j] -= 1e-5; g[j] = (s.nll(a) - s.nll(c)) / 2e-5
        return g
    def eficiencia(s, t=None):
        """E[exp(-u)|e] (Battese e Coelli, 1988)."""
        e, su, sv, mu = s.partes(s.t if t is None else t); q = s.sinal
        if s.dist == "exponencial": m, ss = -q * e - sv ** 2 / su, sv
        else: S = np.hypot(su, sv); m, ss = (mu * sv ** 2 - q * e * su ** 2) / S ** 2, su * sv / S
        return np.exp(-m + ss ** 2 / 2 + log_ndtr(m / ss - ss) - log_ndtr(m / ss))
    def coef(s, nome): j = s.nomes.index(nome); return s.t[j] / s.d[j]
    def resumo(s):
        _, su, sv, _ = s.partes(s.t); vu = {"exponencial": su ** 2}.get(s.dist, su ** 2 * (1 - 2 / np.pi)); return dict(distribuicao=s.dist, assimetria_mqo=s.skew, sigma_u=su.mean(), sigma_v=sv.mean(), parte_ineficiencia=(vu / (vu + sv ** 2)).mean(), ll=s.ll, lr_contra_mqo=2 * (s.ll - s.ll_mqo), aic=-2 * s.ll + 2 * len(s.t), convergiu=bool(s.ok))


LIN = ["lsaude", "leduc", "loutros"]
AMB = [c for c in ["ldens"] + CONT22 + PRE10 if c != "ldens"] + ["ldens"]


def especificacoes(a):
    """Nome -> (y, desenho, sinal, Z do porte)."""
    a = a.assign(loutros=np.log(a.g_outros), ly=np.log(a.servicos), lyr=np.log(a.ips_restrito), **{"l" + p: np.log(a[p]) for p in PROD}); z = ((a.lpop - a.lpop.mean()) / a.lpop.std()).values
    P = {"produção: sem ambiente": ("ly", desenho(a, LIN, uf=False), 1), "produção: com ambiente": ("ly", desenho(a, LIN + AMB), 1), "produção: com ambiente, IPS sem sobreposição": ("lyr", desenho(a, LIN + AMB), 1),
         "custo: sem ambiente": ("lgasto", desenho(a.assign(lpop2=(a.lpop - np.log(20000)) ** 2), ["lpop", "lpop2"] + ["l" + p for p in PROD], uf=False), -1), "custo: com ambiente": ("lgasto", desenho(a.assign(lpop2=(a.lpop - np.log(20000)) ** 2), ["lpop", "lpop2"] + ["l" + p for p in PROD] + AMB), -1)}
    return {n: (a[y].values, X, q, z) for n, (y, X, q) in P.items()}


def truncada(y, X, nom, B=300, rng=None):
    """2ª etapa de Simar e Wilson (2007, algoritmo 1): regressão truncada em 1 dos escores phi, com bootstrap paramétrico."""
    rng = rng or np.random.default_rng(SEM); d = X.std(0); m = X.mean(0); m[d == 0], d[d == 0] = 0, 1; Z = (X - m) / d
    def fit(y, Z, t0):
        def f(t):
            s = np.exp(t[-1]); mu = Z @ t[:-1]; e = (y - mu) / s; w = (mu - 1) / s; hz = np.exp(norm.logpdf(w) - log_ndtr(w)); return -(norm.logpdf(e) - t[-1] - log_ndtr(w)).sum(), np.r_[-(Z.T @ (e / s - hz / s)), -(e * e - 1 + hz * w).sum()]
        return minimize(f, t0, jac=True, method="L-BFGS-B", options=dict(maxiter=600)).x
    k = y > 1 + 1e-6; b0 = np.linalg.lstsq(Z[k], y[k], rcond=None)[0]; t = fit(y[k], Z[k], np.r_[b0, np.log((y[k] - Z[k] @ b0).std())]); s = np.exp(t[-1]); mu = Z @ t[:-1]; R = []
    for _ in range(B): lo = norm.cdf((1 - mu) / s); ys = mu + s * norm.ppf(np.clip(lo + rng.random(len(mu)) * (1 - lo), 1e-12, 1 - 1e-12)); R.append(fit(ys, Z, t)[:-1])
    R = np.array(R) / d; return pd.DataFrame(dict(variavel=nom, coef=t[:-1] / d, ic_inf=2 * t[:-1] / d - np.quantile(R, .975, axis=0), ic_sup=2 * t[:-1] / d - np.quantile(R, .025, axis=0)))
