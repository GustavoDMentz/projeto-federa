"""Por que uma linha por cidade dá p menores no IPS? Compara estimativas e pesos."""
from comum import *; import importlib; T = importlib.import_module("a02_permutacao")
rng = np.random.default_rng(3); L = []
for y, d in (("ips", T.am(T.s)), ("l_rec", T.am(T.f)), ("l_desp", T.am(T.f))):
    t = T.Teste(d, y); q = t.q; b0 = t.est(t.M(t.y), t.a[:, None])[0]; b, pc = [], []
    for r in range(300):
        k = rng.permutation(len(q)); k = k[~pd.Series(q.cod_ibge.values[k]).duplicated().values]; x = T.Teste(q.loc[k].reset_index(drop=True), y); b.append(x.est(x.M(x.y), x.a[:, None])[0]); pc.append(x.cr(x.y))
    w = 1/np.bincount(t.c)[t.c]; X = np.column_stack([t.a, dum(q.uf, q.ano, q.limite), q[T.PRE].values]); s = w**.5; bw, V, _ = ols(t.y*s, X*s[:, None], t.c); from scipy.stats import norm
    # só cidades com um lado / que trocam
    tr = q.groupby("cod_ibge").acima.transform("nunique").values > 1; r = {}
    for n, m in (("trocam", tr), ("nao_trocam", ~tr)): x = T.Teste(q[m], y); r["b_"+n], r["p_"+n] = x.est(x.M(x.y), x.a[:, None])[0], x.cr(x.y)
    L.append(dict(y=y, b_todas=b0, b_uma_linha=np.mean(b), p_uma_linha_med=np.median(pc), b_peso_igual_por_cidade=bw[0], p_peso_igual=2*(1-norm.cdf(abs(bw[0]/V[0, 0]**.5))), **r))
salvar(pd.DataFrame(L), "a02b_pesos")
