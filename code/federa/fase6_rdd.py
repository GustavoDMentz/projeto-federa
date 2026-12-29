"""Fase VI: motor da regressão descontínua e dos desenhos complementares.

Principal: regressão linear local com viés corrigido (Calonico, Cattaneo e Titiunik; pacote rdrobust), limites empilhados pela
distância relativa, erros agrupados por município. O ajuste por Estado, ano, limite e condições de 2010 só reduz o ruído."""
from __future__ import annotations
import warnings
import numpy as np
import pandas as pd
from rdrobust import rdrobust
from . import fpm
from .fase6_dados import L15

warnings.filterwarnings("ignore")
PRE = ["lrenda10", "alfabetizacao_2010", "urbanizacao_2010", "pobreza_dom_2010", "ldens"]


def controles(d, pre=PRE, tempo="ano"):
    """Estado, ano, limite, inclinação própria de cada limite e condições de 2010. Todas anteriores ao FPM do ano."""
    P = [pd.get_dummies(d.uf, drop_first=True, dtype=float), pd.get_dummies(d.limite, drop_first=True, dtype=float).add_prefix("L")]
    if d[tempo].nunique() > 1: P.append(pd.get_dummies(d[tempo], drop_first=True, dtype=float).add_prefix("a"))
    lim = sorted(d.limite.unique())[1:]; P.append(pd.DataFrame({f"i{x}": d.dist * (d.limite == x) for x in lim}, index=d.index))
    if pre: P.append(d[pre].astype(float))
    C = pd.concat(P, axis=1); C.columns = C.columns.astype(str); return C


def rd(d, y, cov=True, pre=PRE, h=None, p=1, kernel="tri", rosca=0., c=0., trat=None, janela=.17, tempo="ano"):
    """Uma estimativa. `y` e `trat` são colunas. `trat` faz a versão difusa (efeito por unidade do tratamento). `rosca` exclui quem está colado no limite."""
    q = d[(d.dist - c).abs() <= janela]; q = q[(q.dist - c).abs() >= rosca]; u = [y] + ([trat] if trat else []); q = q[np.isfinite(q[u].astype(float)).all(axis=1)]
    C = None
    if cov:
        C = controles(q, pre, tempo); ok = C.notna().all(axis=1); q, C = q[ok], C[ok]
        hh = (h or .03) * .9; perto = (q.dist - c).abs() <= hh; C = C.loc[:, (C[perto].std() > 1e-9)]
    kw = dict(c=c, p=p, q=p + 1, kernel=kernel, cluster=q.cod_ibge.values, masspoints="off", covs=None if C is None else C.values, fuzzy=q[trat].values if trat else None)
    if h: kw.update(h=h, b=h * 1.5)
    r = rdrobust(q[y].astype(float).values, q.dist.values, **kw); hl = float(r.bws.iloc[0, 0]); e = q[(q.dist <= c) & (q.dist > c - hl)]
    return dict(efeito=float(r.coef.iloc[0, 0]), efeito_corrigido=float(r.coef.iloc[1, 0]), ep=float(r.se.iloc[2, 0]), ic_inf=float(r.ci.iloc[2, 0]), ic_sup=float(r.ci.iloc[2, 1]), p_valor=float(r.pv.iloc[2, 0]),
                janela=hl, n_abaixo=int(r.N_h[0]), n_acima=int(r.N_h[1]), municipios=int(q[(q.dist - c).abs() <= hl].cod_ibge.nunique()), media_abaixo=float(e[y].astype(float).mean()), menor_efeito_detectavel=2.8 * float(r.se.iloc[2, 0]))


def holm(p):
    p = np.asarray(p, float); o = np.argsort(p); m = len(p); a = np.empty(m); a[o] = np.minimum(1, np.maximum.accumulate((m - np.arange(m)) * p[o])); return a


def mqo_grupo(y, X, g, w=None, Z=None):
    """MQO ou variáveis instrumentais (Z no lugar de X nas colunas endógenas) com erros agrupados. Devolve coeficientes e matriz de covariância."""
    w = np.ones(len(y)) if w is None else np.asarray(w, float); Z = X if Z is None else Z; s = np.sqrt(w); y, X, Z = y * s, X * s[:, None], Z * s[:, None]
    A = np.linalg.pinv(Z.T @ X); b = A @ (Z.T @ y); u = y - X @ b; c = pd.factorize(g)[0]; G = c.max() + 1; S = np.zeros((G, Z.shape[1])); np.add.at(S, c, Z * u[:, None])
    k = np.linalg.matrix_rank(X); f = G / (G - 1) * (len(y) - 1) / (len(y) - k); return b, f * A @ (S.T @ S) @ A.T


def dummies(*s): return np.column_stack([pd.get_dummies(x, drop_first=i > 0, dtype=float).values for i, x in enumerate(s)])


def spline(x, gl):
    """Base cúbica natural com nós nos quantis."""
    x = np.asarray(x, float); k = np.quantile(x, np.linspace(0, 1, gl + 1)); d = lambda j: (np.clip(x - k[j], 0, None) ** 3 - np.clip(x - k[-1], 0, None) ** 3) / (k[-1] - k[j])
    B = np.column_stack([x] + [d(j) - d(len(k) - 2) for j in range(len(k) - 2)]); return (B - B.mean(0)) / B.std(0)


def reais_por_real(d, ys, h=.05, ref="salto_pc", trat="fpm_pc", pre=PRE):
    """Para onde vai cada R$ 1 a mais de FPM. Variáveis instrumentais: o salto previsto pela lei em reais por habitante, com peso triangular."""
    q = d[(d.dist.abs() < h) & d[ys + [trat, ref] + (pre or [])].notna().all(axis=1)]; a = q.acima.values.astype(float); lim = q.limite.values
    I = np.column_stack([q.dist * (lim == x) for x in np.unique(lim)] + [q.dist * a * (lim == x) for x in np.unique(lim)]) / h
    B = np.column_stack([dummies(q.uf + q.ano.astype(str), q.limite.astype(str) + "_" + q.ano.astype(str)), I] + ([((q[pre] - q[pre].mean()) / q[pre].std()).values] if pre else [])); z = (a * q[ref]).values
    w = 1 - q.dist.abs().values / h; X, Z = np.column_stack([q[trat], B]), np.column_stack([z, B]); b1, V1 = mqo_grupo(q[trat].values, Z, q.cod_ibge.values, w); L = []
    for y in ys:
        b, V = mqo_grupo(q[y].values.astype(float), X, q.cod_ibge.values, w, Z); s = V[0, 0] ** .5; L.append(dict(variavel=y, reais=b[0], ep=s, ic_inf=b[0] - 1.96 * s, ic_sup=b[0] + 1.96 * s, media=np.average(q[y], weights=w)))
    return pd.DataFrame(L).assign(n=len(q), municipios=q.cod_ibge.nunique(), janela=h, F_primeiro_estagio=b1[0] ** 2 / V1[0, 0], salto_medio_fpm=np.average(q[ref][q.acima == 1]))


# ---------------------------------------------------------------- desenho complementar: dentes de serra
def dente(pop, fator=1.):
    """Desvio entre o coeficiente da lei e a versão sem degraus, em log. `fator` desloca todos os limites (teste com limites falsos)."""
    p = np.asarray(pop, float) / fator; return np.log(fpm.coeficiente(p)) - np.log(fpm.coeficiente_continuo(p))


def acumular(k, anos, cod=None, fator=1.):
    """Média, em cada município, do dente de serra, do FPM recebido (log do coeficiente) e do log da população de referência nos exercícios `anos`."""
    q = k[k.ano.isin(anos) & (k.coef_regra < 3.8) & ~k.nota_judicial]; q = q.assign(z=dente(q["pop"], fator), t=np.log(q.coef_implicito), lp=np.log(q["pop"])); g = q.groupby("cod_ibge")
    m = g[["z", "t", "lp"]].mean(); m["uf"] = g.uf.first(); return m[g.size() == len(list(anos))].reset_index()


def serra(d, ys, gl=6, pre=PRE, faixa=(8490, 61128), painel=False):
    """Efeito de 10% a mais de FPM sobre cada resultado: o dente de serra como instrumento, curva suave da população, Estado (e ano) e condições de 2010."""
    q = d[d.lp.between(*np.log(faixa))]; q = q[q[["z", "t"] + (pre or [])].notna().all(axis=1)]; L = []
    for y in ys:
        r = q[np.isfinite(q[y].astype(float))]; B = [dummies(r.uf + r.ano.astype(str) if painel else r.uf), spline(r.lp, gl)] + ([((r[pre] - r[pre].mean()) / r[pre].std()).values] if pre else []); B = np.column_stack(B)
        X, Z = np.column_stack([r.t, B]), np.column_stack([r.z, B]); b1, V1 = mqo_grupo(r.t.values, Z, r.cod_ibge.values); b, V = mqo_grupo(r[y].values.astype(float), X, r.cod_ibge.values, None, Z); u = np.log(1.1); s = V[0, 0] ** .5 * u
        L.append(dict(variavel=y, efeito_10pct=b[0] * u, ep=s, ic_inf=b[0] * u - 1.96 * s, ic_sup=b[0] * u + 1.96 * s, p_valor=2 * (1 - _phi(abs(b[0] * u / s))), F_primeiro_estagio=b1[0] ** 2 / V1[0, 0], n=len(r), municipios=r.cod_ibge.nunique(), media=float(r[y].mean()), dp=float(r[y].std())))
    return pd.DataFrame(L)


def _phi(x):
    from scipy.stats import norm
    return norm.cdf(x)


def serra_reais(d, ys, gl=6, pre=PRE, faixa=(8490, 61128)):
    """Para onde vai cada R$ 1 a mais de FPM: o dente de serra em reais por habitante como instrumento, com a cota do Estado e a curva da população controladas."""
    q = d[d.lp.between(*np.log(faixa)) & d[ys + ["fpm_pc", "zr"] + (pre or [])].notna().all(axis=1)]; g = q.uf + q.ano.astype(str); S = spline(q.lp, gl)
    B = [dummies(g), S, S * (q.cota_real / q.cota_real.mean()).values[:, None]] + ([((q[pre] - q[pre].mean()) / q[pre].std()).values] if pre else []); B = np.column_stack(B); X, Z = np.column_stack([q.fpm_pc, B]), np.column_stack([q.zr, B])
    b1, V1 = mqo_grupo(q.fpm_pc.values, Z, q.cod_ibge.values); L = []
    for y in ys: b, V = mqo_grupo(q[y].values.astype(float), X, q.cod_ibge.values, None, Z); s = V[0, 0] ** .5; L.append(dict(variavel=y, reais=b[0], ep=s, ic_inf=b[0] - 1.96 * s, ic_sup=b[0] + 1.96 * s, media=float(q[y].mean())))
    return pd.DataFrame(L).assign(n=len(q), municipios=q.cod_ibge.nunique(), F_primeiro_estagio=b1[0] ** 2 / V1[0, 0])


def serra_efeito_fixo(d, ys, gl=6, faixa=(8490, 61128)):
    """Dente de serra com efeito fixo de município: usa só quem muda de posição em relação aos limites ao longo dos anos."""
    q = d[d.groupby("cod_ibge").lp.transform("mean").between(*np.log(faixa))]; q = q[q[["z", "t"]].notna().all(axis=1)]; L = []
    for y in ys:
        r = q[np.isfinite(q[y].astype(float))]; r = r[r.groupby("cod_ibge")[y].transform("size") > 1]; g = r.uf + r.ano.astype(str); S = spline(r.lp, gl); M = pd.DataFrame(np.column_stack([r[y].astype(float), r.t, r.z, S]), index=r.index)
        for _ in range(60):                                                     # retira as médias de município e de Estado e ano até convergir
            a = M.copy(); M = M - M.groupby(r.cod_ibge).transform("mean"); M = M - M.groupby(g).transform("mean")
            if (M - a).abs().to_numpy().max() < 1e-9: break
        M = M.values; X, Z = M[:, [1, *range(3, M.shape[1])]], M[:, 2:]; b1, V1 = mqo_grupo(M[:, 1], Z, r.cod_ibge.values); b, V = mqo_grupo(M[:, 0], X, r.cod_ibge.values, None, Z); u = np.log(1.1); s = V[0, 0] ** .5 * u
        L.append(dict(variavel=y, efeito_10pct=b[0] * u, ep=s, ic_inf=b[0] * u - 1.96 * s, ic_sup=b[0] * u + 1.96 * s, p_valor=2 * (1 - _phi(abs(b[0] * u / s))), F_primeiro_estagio=b1[0] ** 2 / V1[0, 0], n=len(r), municipios=r.cod_ibge.nunique(), media=float(r[y].mean()), dp=float(r[y].std())))
    return pd.DataFrame(L)
