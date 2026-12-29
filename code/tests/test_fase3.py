"""Testes da Fase III com dados sintéticos de valor conhecido (nenhum resultado do projeto sai daqui)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
from scipy.optimize import linprog
from federa import fase3_dados as D, fase3_fronteira as F, fase3_modelos as M

r = np.random.default_rng(1)

def test_dicionario():
    d = D.dicionario(); assert len(d) == 57 and d.componente.nunique() == 12 and (d.no_restrito == 0).sum() == 10
    assert sorted(d.coluna_exportacao) == sorted(d.indicador), "a correção de rótulos precisa ser uma permutação"

def test_dea_confere_com_linprog():
    X, Y = r.uniform(1, 5, (80, 2)), r.uniform(1, 5, (80, 2)); p, _ = F.dea(X, Y); t, _ = F.dea(X, Y, orient="insumo")
    for i in range(0, 80, 9):
        n = len(X); a = linprog(np.r_[-1, np.zeros(n)], A_ub=np.vstack([np.c_[np.zeros(2), X.T], np.c_[Y[i], -Y.T]]), b_ub=np.r_[X[i], 0, 0], A_eq=[np.r_[0, np.ones(n)]], b_eq=[1]); b = linprog(np.r_[1, np.zeros(n)], A_ub=np.vstack([np.c_[-X[i], X.T], np.c_[np.zeros(2), -Y.T]]), b_ub=np.r_[0, 0, -Y[i]], A_eq=[np.r_[0, np.ones(n)]], b_eq=[1])
        assert abs(-a.fun - p[i]) < 1e-6 and abs(b.fun - t[i]) < 1e-6
    assert (p > 1 - 1e-7).all() and (t < 1 + 1e-7).all()

def test_ordem_m_limites():
    X, Y = np.ones((50, 1)), r.uniform(1, 2, (50, 1)); o = F.ordem_m(X, Y, 100000); assert np.allclose(o, Y.max() / Y[:, 0], atol=1e-3); assert np.allclose(F.ordem_m(X, Y, 1), Y.mean() / Y[:, 0])

def test_sfa_recupera_parametros():
    n = 6000; x = r.normal(size=n)
    for dist, u in (("meia-normal", np.abs(r.normal(0, .3, n))), ("exponencial", r.exponential(.2, n))):
        for q in (1, -1):
            m = F.SFA(1 + .5 * x + r.normal(0, .1, n) - q * u, np.c_[np.ones(n), x], dist, sinal=q, nomes=["c", "x"]); s = m.resumo(); alvo = .3 if dist == "meia-normal" else .2
            assert abs(m.coef("x") - .5) < .02 and abs(s["sigma_u"] - alvo) < .03 and abs(s["sigma_v"] - .1) < .02, (dist, q, s); assert np.corrcoef(m.eficiencia(), np.exp(-u))[0, 1] > .8

def test_moran_e_vizinhos():
    import pandas as pd
    g = np.array([(i, j) for i in range(20) for j in range(20)]) * .1; a = pd.DataFrame(g, columns=["lat", "lon"]); W, _ = M.vizinhos(a, 4); assert np.allclose(W.sum(1), 1)
    assert M.moran(g[:, 0], W, 99)[0] > .8 and abs(M.moran(r.normal(size=400), W, 99)[0]) < .12

if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_"): f(); print("ok", n)
