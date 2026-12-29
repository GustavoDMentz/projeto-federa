"""Regressões, modelo aditivo (P-splines), hierárquico e espacial. Tudo é associação, nada é efeito causal."""
from __future__ import annotations
import numpy as np
import pandas as pd
import scipy.sparse as sp
from scipy.interpolate import BSpline
from scipy.optimize import minimize_scalar
from scipy.sparse.linalg import splu
from scipy.spatial import cKDTree
import statsmodels.api as sm
import statsmodels.formula.api as smf
from .fase3_dados import CONT22, PRE10

SEM = 20261228
FX = [0, 5000, 10188, 20000, 50000, 100000, 500000, np.inf]
FXN = ["até 5 mil", "5 a 10,2 mil", "10,2 a 20 mil", "20 a 50 mil", "50 a 100 mil", "100 a 500 mil", "mais de 500 mil"]
REF = "20 a 50 mil"
RES = {"ips": "IPS publicado", "ips_restrito": "IPS sem sobreposição", "servicos": "Serviços municipais"}


def faixas(a):
    return pd.Categorical(pd.cut(a.pop_censo2022, FX, labels=FXN), categories=FXN, ordered=True)


def desenho(a, cols, uf=True, fx=False):
    X = a[cols].astype(float)
    if fx: X = X.join(pd.get_dummies(pd.Series(faixas(a), index=a.index)).drop(columns=REF).astype(float).add_prefix("faixa: "))
    if uf: X = X.join(pd.get_dummies(a.uf, drop_first=True).astype(float).add_prefix("uf_"))
    return sm.add_constant(X)


def ols(y, X, g):
    """MQO com erros agrupados por região geográfica intermediária do IBGE (133 grupos)."""
    return sm.OLS(y, X).fit(cov_type="cluster", cov_kwds={"groups": g.astype(int)})


ESPEC = {"1. Só o gasto": ([], False), "2. + população": (["lpop"], False), "3. + condições atuais (Censo 2022) e Estado": (["lpop"] + CONT22, True),
         "4. + condições de 2010": (["lpop"] + CONT22 + PRE10, True), "5. Só condições de 2010 e Estado": (["lpop", "ldens"] + PRE10, True)}


def regressoes(a):
    L = []
    def add(tab, y, x, cols, uf, fx=False, nome=""):
        m = ols(a[y], desenho(a, [x] + cols, uf, fx), a.reg_intermediaria); ci = m.conf_int()
        L.append(dict(tabela=tab, resultado=y, especificacao=nome, gasto=x, coef=m.params[x], ic_inf=ci.loc[x, 0], ic_sup=ci.loc[x, 1], p=m.pvalues[x], r2=m.rsquared, n=int(m.nobs),
                      pontos_por_10pct=m.params[x] * np.log(1.1), pop_coef=m.params.get("lpop", np.nan), pop_p=m.pvalues.get("lpop", np.nan)))
        return m
    comp = ESPEC["4. + condições de 2010"][0]; coefs = []
    for y in RES:
        for n, (c, uf) in ESPEC.items(): m = add("principal", y, "lgasto", c, uf, nome=n)
        m = ols(a[y], desenho(a, ["lgasto"] + comp), a.reg_intermediaria); ci = m.conf_int()
        coefs += [dict(resultado=y, variavel=v, coef=m.params[v], ic_inf=ci.loc[v, 0], ic_sup=ci.loc[v, 1], p=m.pvalues[v], efeito_1dp=m.params[v] * a[v].std()) for v in ["lgasto"] + comp]
        add("sensibilidade", y, "lgasto_sp", comp, True, nome="gasto sem previdência e encargos especiais")
    for y, x in (("serv_saude", "lsaude"), ("serv_educacao", "leduc"), ("coleta_lixo", "lgasto"), ("dim_necessidades", "lgasto"), ("dim_fundamentos", "lgasto"), ("dim_oportunidades", "lgasto")):
        add("por área", y, x, comp, True, nome="especificação 4")
    return pd.DataFrame(L), pd.DataFrame(coefs)


def porte(a, B=400):
    """Diferença média de resultado entre faixas de população, com e sem o gasto no modelo (referência: 20 a 50 mil)."""
    comp = [c for c in ESPEC["4. + condições de 2010"][0] if c != "lpop"]; L = []
    for y in RES:
        for n, c in (("sem controles", []), ("com controles, sem gasto", comp), ("com controles e mesmo gasto", ["lgasto"] + comp)):
            m = ols(a[y], desenho(a, c, uf=bool(c), fx=True), a.reg_intermediaria); ci = m.conf_int()
            for f in FXN:
                v = "faixa: " + f
                L.append(dict(resultado=y, comparacao=n, faixa=f, dif=m.params.get(v, 0.), ic_inf=ci.loc[v, 0] if v in ci.index else 0., ic_sup=ci.loc[v, 1] if v in ci.index else 0., municipios=int((faixas(a) == f).sum())))
    return pd.DataFrame(L)


def hierarquico(a):
    """Intercepto e inclinação do gasto variam por Estado."""
    L, S = [], []; z = a.copy(); cols = ["lgasto", "lpop"] + CONT22 + PRE10
    for c in cols: z[c] = z[c] - z[c].mean()
    for y in RES:
        nul = smf.mixedlm(f"{y} ~ 1", z, groups=z.uf).fit(reml=True)
        f = f"{y} ~ " + " + ".join(cols); m0 = smf.mixedlm(f, z, groups=z.uf).fit(reml=False, method=["powell", "lbfgs"]); m = smf.mixedlm(f, z, groups=z.uf, re_formula="~lgasto").fit(reml=False, method=["powell", "lbfgs"])
        v0, ve = float(nul.cov_re.iloc[0, 0]), nul.scale; ci = m.conf_int().loc["lgasto"]
        L.append(dict(resultado=y, icc_nulo=v0 / (v0 + ve), icc_condicional=float(m0.cov_re.iloc[0, 0]) / (float(m0.cov_re.iloc[0, 0]) + m0.scale), coef_gasto=m.params["lgasto"], ic_inf=ci[0], ic_sup=ci[1], dp_inclinacao=float(np.sqrt(m.cov_re.iloc[1, 1])), lr_inclinacao=2 * (m.llf - m0.llf), convergiu=bool(m.converged and m0.converged)))
        S += [dict(resultado=y, uf=u, intercepto_uf=float(r.iloc[0]), inclinacao_gasto=float(r.iloc[1] + m.params["lgasto"]), municipios=int((a.uf == u).sum())) for u, r in m.random_effects.items()]
    return pd.DataFrame(L), pd.DataFrame(S)


# ------------------------------------------------------------- modelo aditivo generalizado (gaussiano, P-splines, GCV)
def base_spline(x, k=14, lim=None):
    lo, hi = lim or (x.min(), x.max()); t = np.r_[[lo] * 3, np.linspace(lo, hi, k - 2), [hi] * 3]
    return lambda v, nu=0: np.nan_to_num(np.column_stack([BSpline(t, np.eye(k)[i], 3)(np.clip(v, lo, hi), nu=nu) for i in range(k)]))


class GAM:
    """y = lineares + soma de curvas suaves. Penalidade na 2ª diferença dos coeficientes; suavidade por validação cruzada generalizada."""
    def __init__(s, a, y, suaves, lineares, k=14):
        s.sv = suaves; s.fun = {}; s.med = {}; Z = [desenho(a, lineares).values]; s.p0 = Z[0].shape[1]; s.pos = {}; j = s.p0
        for v in suaves:
            x = a[v].values; s.fun[v] = base_spline(x, k, tuple(np.quantile(x, [.002, .998]))); M = s.fun[v](x); s.med[v] = M.mean(0); Z.append(M - s.med[v]); s.pos[v] = slice(j, j + k); j += k
        s.Z = np.hstack(Z); s.y = y; s.k = k; Dd = np.diff(np.eye(k), 2, axis=0); s.S = Dd.T @ Dd; s.A = s.Z.T @ s.Z; s.b = s.Z.T @ y; s.lam = {v: 10. for v in suaves}; s._gcv()
    def pen(s):
        P = np.eye(len(s.A)) * 1e-6
        for v in s.sv: P[s.pos[v], s.pos[v]] += s.lam[v] * s.S
        return P
    def _gcv(s):
        n = len(s.y); yy = s.y @ s.y
        def sc():
            Ai = np.linalg.inv(s.A + s.pen()); be = Ai @ s.b; e = yy - 2 * be @ s.b + be @ s.A @ be; return n * e / (n - np.trace(Ai @ s.A)) ** 2
        for _ in range(3):
            for v in s.sv:
                def f(l): s.lam[v] = 10 ** l; return sc()
                s.lam[v] = 10 ** minimize_scalar(f, bounds=(-2, 6), method="bounded", options=dict(xatol=.05)).x
        s.Ai = np.linalg.inv(s.A + s.pen()); s.be = s.Ai @ s.b; F = np.diag(s.Ai @ s.A); s.edf = {v: F[s.pos[v]].sum() for v in s.sv}; r = s.y - s.Z @ s.be; s.res = r; s.r2 = 1 - r.var() / s.y.var(); s.edf_total = F.sum()
        s.aic = n * np.log((r @ r) / n) + 2 * s.edf_total
    def curva(s, v, g, be=None, nu=0):
        M = s.fun[v](g, nu); M = M if nu else M - s.med[v]
        return M @ (s.be if be is None else be)[s.pos[v]]
    def boot(s, grupos, B, rng):
        """Reamostra regiões intermediárias inteiras, com a suavidade fixada."""
        G = pd.factorize(grupos)[0]; ng = G.max() + 1; Ag = np.stack([s.Z[G == i].T @ s.Z[G == i] for i in range(ng)]); bg = np.stack([s.Z[G == i].T @ s.y[G == i] for i in range(ng)]); P = s.pen(); o = []
        for _ in range(B):
            w = np.bincount(rng.integers(0, ng, ng), minlength=ng).astype(float); o.append(np.linalg.solve(np.tensordot(w, Ag, 1) + P, w @ bg))
        return np.array(o)


def aditivo(a, B=500):
    rng = np.random.default_rng(SEM); C, R, M = [], [], []; g = np.quantile(a.gasto, np.linspace(.01, .99, 60)); q = lambda x: np.quantile(x, [.025, .975], axis=0)
    gp = np.exp(np.linspace(*np.log(np.quantile(a.pop_censo2022, [.005, .998])), 60)); niv = {f"p{int(p * 100)}": np.quantile(a.gasto, p) for p in (.1, .25, .5, .75, .9)}
    for y in RES:
        m = GAM(a, a[y].values, ["lgasto", "lpop", "lrenda22", "pobreza22", "lrenda10", "ldens"], [c for c in CONT22 + PRE10 if c not in ("lrenda22", "pobreza22", "lrenda10", "ldens")]); bs = m.boot(a.reg_intermediaria.values, B, rng)
        R.append(dict(resultado=y, r2=m.r2, aic=m.aic, edf_gasto=m.edf["lgasto"], edf_populacao=m.edf["lpop"], edf_total=m.edf_total))
        for v, gr, at in (("lgasto", g, "gasto"), ("lpop", gp, "populacao")):
            ref = np.log(niv["p50"] if at == "gasto" else 30000.); f = m.curva(v, np.log(gr)) - m.curva(v, np.array([ref])); fb = np.array([m.curva(v, np.log(gr), b) - m.curva(v, np.array([ref]), b) for b in bs]); lo, hi = q(fb)
            C += [dict(resultado=y, variavel=at, x=x, efeito=e, ic_inf=l, ic_sup=h) for x, e, l, h in zip(gr, f, lo, hi)]
        x = np.array(list(niv.values())); d = lambda b=None: m.curva("lgasto", np.log(x), b, 1) / x * 1000; db = np.array([d(b) for b in bs]); lo, hi = q(db); e = d()
        M += [dict(resultado=y, percentil_gasto=k, gasto=v, pontos_por_mil_reais=e[i], ic_inf=lo[i], ic_sup=hi[i]) for i, (k, v) in enumerate(niv.items())]
        w = db[:, 0] - db[:, 4]; M.append(dict(resultado=y, percentil_gasto="p10 menos p90", gasto=np.nan, pontos_por_mil_reais=e[0] - e[4], ic_inf=np.quantile(w, .025), ic_sup=np.quantile(w, .975)))
    return pd.DataFrame(C), pd.DataFrame(R), pd.DataFrame(M)


def retornos(a):
    """Retorno marginal: forma funcional, trechos do gasto em R$ mil e repetição dentro de cada porte."""
    comp = ESPEC["4. + condições de 2010"][0]; g = a.gasto / 1000; L, F = [], []
    gr = {"todos": np.ones(len(a), bool), "até 5 mil": (a.pop_censo2022 <= 5000).values, "5 a 20 mil": a.pop_censo2022.between(5001, 20000).values, "20 a 50 mil": a.pop_censo2022.between(20001, 50000).values, "mais de 50 mil": (a.pop_censo2022 > 50000).values}
    for y in RES:
        for n, k in gr.items():
            s = a[k]; x = g[k]; X = desenho(s, comp); X = X.loc[:, (X != 0).any()]; k1, k2 = np.quantile(x, [1 / 3, 2 / 3]); T = pd.DataFrame({"baixo": np.minimum(x, k1), "medio": np.clip(x - k1, 0, k2 - k1), "alto": np.maximum(x - k2, 0)})
            m = ols(s[y], X.join(T), s.reg_intermediaria); ci = m.conf_int(); t = m.t_test("baixo - alto = 0")
            for j, tr in enumerate(T): L.append(dict(resultado=y, grupo=n, municipios=len(s), trecho=tr, de=[x.min(), k1, k2][j] * 1000, ate=[k1, k2, x.max()][j] * 1000, pontos_por_mil_reais=m.params[tr], ic_inf=ci.loc[tr, 0], ic_sup=ci.loc[tr, 1], p_baixo_igual_alto=float(t.pvalue)))
            if n == "todos":
                for nm, V in {"linear": {"g": x}, "logaritmo": {"g": np.log(x)}, "quadrática": {"g": x, "g2": x ** 2}, "logaritmo ao quadrado": {"g": np.log(x), "g2": np.log(x) ** 2}}.items():
                    m = ols(s[y], X.join(pd.DataFrame(V)), s.reg_intermediaria); F.append(dict(resultado=y, forma=nm, aic=m.aic, coef=m.params["g"], p=m.pvalues["g"], coef_quadrado=m.params.get("g2", np.nan), p_quadrado=m.pvalues.get("g2", np.nan)))
    return pd.DataFrame(L), pd.DataFrame(F)


def retornos_blocos(a):
    """Trechos do gasto total para cada bloco de serviços."""
    g = a.gasto / 1000; k1, k2 = np.quantile(g, [1 / 3, 2 / 3]); T = pd.DataFrame({"baixo": np.minimum(g, k1), "medio": np.clip(g - k1, 0, k2 - k1), "alto": np.maximum(g - k2, 0)}); L = []
    for y in ("serv_saude", "serv_educacao", "serv_urbano"):
        m = ols(a[y], desenho(a, ESPEC["4. + condições de 2010"][0]).join(T), a.reg_intermediaria); ci = m.conf_int().loc["baixo"]; L.append(dict(bloco=y, baixo=m.params["baixo"], ic_inf=ci[0], ic_sup=ci[1], medio=m.params["medio"], alto=m.params["alto"], p_baixo_igual_alto=float(m.t_test("baixo - alto = 0").pvalue)))
    return pd.DataFrame(L)


def faixa_comum(a):
    """Porte com o mesmo gasto, só onde os gastos de fato se sobrepõem: do 5º percentil das menores ao 95º da referência."""
    f = faixas(a); lo, hi = a.gasto[f == FXN[0]].quantile(.05), a.gasto[f == REF].quantile(.95); s = a[a.gasto.between(lo, hi)].reset_index(drop=True); c = [k for k in ESPEC["4. + condições de 2010"][0] if k != "lpop"]; L = []
    for y in RES:
        m = ols(s[y], desenho(s, ["lgasto"] + c, fx=True), s.reg_intermediaria); v = "faixa: " + FXN[0]; ci = m.conf_int().loc[v]
        L.append(dict(resultado=y, gasto_min=lo, gasto_max=hi, municipios=len(s), ate5mil=int((faixas(s) == FXN[0]).sum()), referencia=int((faixas(s) == REF).sum()), parte_das_menores_ate_o_maximo=(a.gasto[f == FXN[0]] <= hi).mean(), dif=m.params[v], ic_inf=ci[0], ic_sup=ci[1]))
    return pd.DataFrame(L)


# ------------------------------------------------------------- dependência espacial
def vizinhos(a, k=6):
    """Matriz dos k municípios mais próximos (centroides em projeção equirretangular), linhas somando 1."""
    r = np.radians(a[["lat", "lon"]].values); P = 6371 * np.c_[r[:, 1] * np.cos(r[:, 0].mean()), r[:, 0]]; P[:, 0] = 6371 * r[:, 1] * np.cos(r[:, 0]); d, i = cKDTree(P).query(P, k + 1)
    n = len(a); return sp.csr_matrix((np.full(n * k, 1 / k), (np.repeat(np.arange(n), k), i[:, 1:].ravel())), (n, n)), d[:, 1:]


def moran(e, W, B=499, rng=None):
    rng = rng or np.random.default_rng(SEM); z = e - e.mean(); I = lambda v: (v @ (W @ v)) / (v @ v); o = I(z); s = np.array([I(rng.permutation(z)) for _ in range(B)]); return o, (1 + (s >= o).sum()) / (B + 1)


def espacial(a):
    L, T = [], []; comp = ESPEC["4. + condições de 2010"][0]; X = desenho(a, ["lgasto"] + comp); n = len(a); I = sp.identity(n, format="csc")
    for k in (6, 10):
        W, dist = vizinhos(a, k); gr = np.r_[0, np.linspace(.05, .95, 19)]; ld = [0.] + [np.log(np.abs(splu((I - r * W).tocsc()).U.diagonal())).sum() for r in gr[1:]]; ldet = np.poly1d(np.polyfit(gr, ld, 9))
        for y in RES:
            Y = a[y].values; Xv = X.values; e = Y - Xv @ np.linalg.lstsq(Xv, Y, rcond=None)[0]; m, p = moran(e, W); m0, p0 = moran(Y, W); T.append(dict(resultado=y, vizinhos=k, moran_bruto=m0, moran_residuo=m, p_residuo=p, distancia_mediana_km=np.median(dist[:, -1])))
            WY, WX = W @ Y, W @ Xv
            # modelo de erro espacial (os coeficientes continuam comparáveis com o MQO)
            def sem(l, full=False):
                Ys, Xs = Y - l * WY, Xv - l * WX; Q = np.linalg.inv(Xs.T @ Xs); b = Q @ (Xs.T @ Ys); r = Ys - Xs @ b; s2 = r @ r / n; ll = -n / 2 * (np.log(2 * np.pi * s2) + 1) + ldet(l)
                return (ll, b, np.sqrt(np.diag(Q) * s2), r) if full else -ll
            l = minimize_scalar(sem, bounds=(0, .95), method="bounded").x; ll, b, se, r = sem(l, True); ll0 = -sem(0.); L.append(dict(modelo="erro espacial", resultado=y, vizinhos=k, param_espacial=l, coef_gasto=b[1], ic_inf=b[1] - 1.96 * se[1], ic_sup=b[1] + 1.96 * se[1], coef_pop=b[2], ic_inf_pop=b[2] - 1.96 * se[2], ic_sup_pop=b[2] + 1.96 * se[2], lr_contra_mqo=2 * (ll - ll0), moran_residuo=moran(r, W, 199)[0], aic=-2 * ll + 2 * (len(b) + 2)))
            # Durbin: gasto e porte dos vizinhos, com resultado defasado no espaço
            c = [j for j, v in enumerate(X.columns) if v != "const" and not v.startswith("uf_")]; Xd = np.c_[Xv, WX[:, c]]
            def sdm(l, full=False):
                Q = np.linalg.pinv(Xd.T @ Xd); b = Q @ (Xd.T @ (Y - l * WY)); r = Y - l * WY - Xd @ b; s2 = r @ r / n; ll = -n / 2 * (np.log(2 * np.pi * s2) + 1) + ldet(l); return (ll, b, r) if full else -ll
            l = minimize_scalar(sdm, bounds=(0, .95), method="bounded").x; ll, b, r = sdm(l, True)
            j = Xv.shape[1] + c.index(1); v = np.random.default_rng(SEM).choice([-1., 1.], (n, 60)); P0 = v.copy(); tr = np.zeros(60); trw = np.zeros(60); u = v.copy()
            for q in range(60): tr += l ** q * (v * u).sum(0); u = W @ u; trw += l ** q * (v * u).sum(0)
            di = (b[1] * tr.mean() + b[j] * trw.mean()) / n; tot = (b[1] + b[j]) / (1 - l)
            L.append(dict(modelo="Durbin espacial", resultado=y, vizinhos=k, param_espacial=l, coef_gasto=di, efeito_vizinhos=tot - di, coef_pop=np.nan, lr_contra_mqo=2 * (ll - ll0), moran_residuo=moran(r, W, 199)[0], aic=-2 * ll + 2 * (len(b) + 2)))
    return pd.DataFrame(T), pd.DataFrame(L)


# ------------------------------------------------------------- de onde vem a associação
RAROS = ["Assassinatos de Jovens", "Assassinatos de Mulheres", "Homicídios", "Mortes por Acidentes de Transporte", "Violência Contra Indígenas", "Violência Contra Mulheres", "Violência Contra Negros", "Mortalidade Infantil até 5 anos", "Suicídios"]


def indice(U, dic, fora=(), publicados=None):
    """IPS refeito sem os indicadores de `fora`. Componentes intactos usam a nota publicada. Um componente que perde
    todos os indicadores sai da média da sua dimensão."""
    C = {}
    for k, g in dic.groupby("componente", sort=False):
        s = g[~g.indicador.isin(fora)]
        C[k] = publicados[k] if len(s) == len(g) else (np.full(len(U), np.nan) if s.empty else 100 * (U[s.indicador] * s.peso_efetivo.values).sum(axis=1).values / s.peso_efetivo.sum())
    return np.nanmean(np.nanmean(np.array(list(C.values())).T.reshape(-1, 3, 4), axis=2), axis=1)


def decomposicao(a, U, dic, pub):
    """Associação com o gasto e com o porte (até 5 mil x 20 a 50 mil) conforme o que entra no índice, e por componente."""
    comp = ESPEC["4. + condições de 2010"][0]; sem = [c for c in comp if c != "lpop"]; L = []
    def linha(grupo, nome, y):
        m = ols(y, desenho(a, ["lgasto"] + comp), a.reg_intermediaria); q = ols(y, desenho(a, ["lgasto"] + sem, fx=True), a.reg_intermediaria); s = ols(y, desenho(a, sem, fx=True), a.reg_intermediaria); f = "faixa: até 5 mil"; g = "faixa: mais de 500 mil"
        c1, c2, c3 = m.conf_int().loc["lgasto"], q.conf_int(), s.conf_int()
        L.append(dict(grupo=grupo, resultado=nome, coef_gasto=m.params["lgasto"], ic_inf=c1[0], ic_sup=c1[1], ate5mil_mesmo_gasto=q.params[f], ate5_ic_inf=c2.loc[f, 0], ate5_ic_sup=c2.loc[f, 1], ate5mil_sem_gasto=s.params[f], ate5s_ic_inf=c3.loc[f, 0], ate5s_ic_sup=c3.loc[f, 1], mais500_mesmo_gasto=q.params[g], m500_ic_inf=c2.loc[g, 0], m500_ic_sup=c2.loc[g, 1]))
    linha("índice", "IPS publicado", a.ips)
    g = {"emprego com ensino superior (Rais)": dic.sobreposicao.str.startswith("inclui"), "política ou estrutura municipal (Munic)": dic.sobreposicao.str.startswith("mede a exist"), "mesmo denominador (por habitante)": dic.sobreposicao.str.startswith("mesmo"),
         "renda e pobreza (IVCAD)": dic.sobreposicao.str.startswith("mede renda"), "expectativa de vida de 2010": dic.sobreposicao.str.startswith("anterior")}
    for n, k in g.items(): linha("índice", "sem " + n, indice(U, dic, set(dic.indicador[k]), pub))
    f = set(dic.indicador[dic.no_restrito == 0]); linha("índice", "sem todos os sobrepostos", indice(U, dic, f, pub))
    linha("índice", "publicado sem eventos raros", indice(U, dic, set(RAROS), pub)); linha("índice", "sem sobrepostos nem eventos raros", indice(U, dic, f | set(RAROS), pub))
    for k in dic.componente.unique(): linha("componente", k, pub[k])
    return pd.DataFrame(L)
