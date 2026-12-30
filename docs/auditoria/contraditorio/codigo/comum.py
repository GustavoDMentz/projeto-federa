"""Funções próprias do contraditório. Não importa nada de code/federa."""
import json, os, sys
from pathlib import Path
import numpy as np, pandas as pd
B = Path(__file__).resolve().parents[1]; R = B / "clone_original"; S = B / "resultados"; S.mkdir(exist_ok=True)
P = R / "processed"
def pq(n, **k): return pd.read_parquet(P / f"{n}.parquet", **k)
def salvar(df, n): df.to_csv(S / f"{n}.csv", index=False); print(f"\n== {n}\n" + df.to_string(index=False, float_format=lambda v: f"{v:.4f}"))
# tabela do Decreto-Lei 1.881/1981, digitada a partir do Anexo VII da DN TCU 213/2024
LIM = np.array([10188,13584,16980,23772,30564,37356,44148,50940,61128,71316,81504,91692,101880,115464,129048,142632,156216], float)
CO = np.array([.6,.8,1,1.2,1.4,1.6,1.8,2,2.2,2.4,2.6,2.8,3,3.2,3.4,3.6,3.8,4])
def coef(p): return CO[np.searchsorted(LIM, np.asarray(p, float), side="left")]
def liso(p): return np.interp(np.asarray(p, float), np.r_[LIM[0]-1698, LIM, LIM[-1]+6792], np.r_[CO[0], (CO[:-1]+CO[1:])/2, CO[-1]])
def dente(p, f=1.): p = np.asarray(p, float)/f; return np.log(coef(p)) - np.log(liso(p))
def spl(x, gl=6):
    x = np.asarray(x, float); k = np.quantile(x, np.linspace(0, 1, gl+1)); K = k[-1]
    d = lambda j: (np.clip(x-k[j], 0, None)**3 - np.clip(x-K, 0, None)**3)/(K-k[j])
    M = np.column_stack([x]+[d(j)-d(gl-1) for j in range(gl-1)]); return (M-M.mean(0))/M.std(0)
def demean(M, grupos, trend=None, tol=1e-9, maxit=3000):
    """Projeções alternadas; trend=(g, t) retira também inclinação própria por g."""
    M = np.array(M, float); G = [pd.factorize(g)[0] for g in grupos]; N = [np.bincount(g) for g in G]; sd = M.std(0)+1e-15
    if trend is not None:
        g = pd.factorize(trend[0])[0]; t = np.asarray(trend[1], float); n = np.bincount(g); tc = t-(np.bincount(g, t)/n)[g]; tt = np.bincount(g, tc**2); tt[tt == 0] = np.inf
    for it in range(maxit):
        A = M.copy()
        for q, n_ in zip(G, N):
            for j in range(M.shape[1]): M[:, j] -= (np.bincount(q, M[:, j])/n_)[q]
        if trend is not None:
            for j in range(M.shape[1]):
                m = (np.bincount(g, M[:, j])/n)[g]; b = np.bincount(g, tc*M[:, j])/tt; M[:, j] -= m + b[g]*tc
        if (np.abs(M-A)/sd).max() < tol: break
    return M, it+1
def iv(y, t, z, W, g):
    """VI de um instrumento com controles W já projetados; erro agrupado em g. Devolve b, ep, F."""
    W_ = np.linalg.qr(W)[0] if W is not None and W.shape[1] else None
    r = (lambda v: v - W_@(W_.T@v)) if W_ is not None else (lambda v: v)
    y, t, z = r(y), r(t), r(z); c = pd.factorize(g)[0]; G = c.max()+1; n = len(y); k = 1+(0 if W is None else W.shape[1])
    f = G/(G-1)*(n-1)/(n-k); zt = z@t; b = z@y/zt; e = y-b*t; V = f*(np.bincount(c, z*e)**2).sum()/zt**2
    p = zt/(z@z); u = t-p*z; Vp = f*(np.bincount(c, z*u)**2).sum()/(z@z)**2; Vp = max(Vp, 1e-30); return b, V**.5, p*p/Vp
def ols(y, X, g):
    A = np.linalg.pinv(X.T@X); b = A@(X.T@y); e = y-X@b; c = pd.factorize(g)[0]; G = c.max()+1; Q = np.zeros((G, X.shape[1])); np.add.at(Q, c, X*e[:, None])
    f = G/(G-1)*(len(y)-1)/(len(y)-np.linalg.matrix_rank(X)); return b, f*A@(Q.T@Q)@A, e
def dum(*s): return np.column_stack([pd.get_dummies(pd.Series(np.asarray(x)), drop_first=i > 0, dtype=float).values for i, x in enumerate(s)])
def holm(p):
    p = np.asarray(p, float); o = np.argsort(p); m = len(p); a = np.empty(m); a[o] = np.minimum(1, np.maximum.accumulate((m-np.arange(m))*p[o])); return a
