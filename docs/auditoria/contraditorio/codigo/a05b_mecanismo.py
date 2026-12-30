"""O que cada especificação recupera quando o efeito verdadeiro é conhecido (sem ruído), usando as trajetórias reais do coeficiente.
E onde nasce a diferença entre o modelo conjunto e os períodos."""
from comum import *; import importlib; A = importlib.import_module("a05_fiscal"); f, fe, u = A.f, A.fe, A.u
k = pq("fase6/coeficientes_2008_2025"); k["t"] = np.log(k.coef_implicito); V = k.pivot_table(index="cod_ibge", columns="ano", values="t")
lag = lambda j: np.array([V.at[c, a-j] if (a-j) in V.columns else np.nan for c, a in zip(f.cod_ibge, f.ano)])
Z = {j: lag(j) for j in range(0, 6)}; b = .20; D = {"efeito todo no ano": [1], "metade no ano, metade no seguinte": [.5, .5], "acumula em 4 anos (1/4 por ano)": [.25]*4, "acumula em 6 anos": [1/6]*6}
esp = [("conjunto", {}, None), ("tendencia", dict(trend=True), None), ("municipio x periodo", dict(unid="cp"), None), ("2014-18", {}, (2014, 2018)), ("2019-22", {}, (2019, 2022))]; L = []
for n, w in D.items():
    f["ys"] = b*sum(p*Z[j] for j, p in enumerate(w)); L.append(dict(mundo=n, verdade_longo_prazo=100*b*u, **{e: fe(f if a is None else f[f.ano.between(*a)], "ys", **kw)["ef"] for e, kw, a in esp}))
L.append(dict(mundo="OBSERVADO despesa", verdade_longo_prazo=np.nan, **{e: fe(f if a is None else f[f.ano.between(*a)], "l_desp", **kw)["ef"] for e, kw, a in esp})); L.append(dict(mundo="OBSERVADO receita", verdade_longo_prazo=np.nan, **{e: fe(f if a is None else f[f.ano.between(*a)], "l_rec", **kw)["ef"] for e, kw, a in esp}))
salvar(pd.DataFrame(L), "a05b_mundos_simulados")
# diferença conjunto - tendência: erro-padrão por reamostragem de municípios
rng = np.random.default_rng(1); q = f[np.isfinite(f.l_desp)]; q = q[q.groupby("cod_ibge").ano.transform("size") > 2]; cod = q.cod_ibge.unique(); ix = q.groupby("cod_ibge").indices; o = []
for r in range(100):
    s = rng.choice(cod, len(cod)); i = np.concatenate([ix[c] for c in s]); n = np.repeat(np.arange(len(s)), [len(ix[c]) for c in s]); x = q.iloc[i].assign(bid=n)
    a, c, d = (fe(x, "l_desp", unid="bid", cl="bid", **kw)["ef"] for kw in ({}, dict(trend=True), {})) if False else (fe(x, "l_desp", unid="bid", cl="bid")["ef"], fe(x.assign(cod_ibge=x.bid), "l_desp", unid="bid", cl="bid", trend=True)["ef"], fe(x.assign(cpb=x.bid.astype(str)+(x.ano >= 2019).astype(str)), "l_desp", unid="cpb", cl="bid")["ef"]); o.append((a-c, a-d))
o = np.array(o); salvar(pd.DataFrame(dict(diferenca=["conjunto - tendencia", "conjunto - municipio x periodo"], media=o.mean(0), ep=o.std(0, ddof=1), ic_inf=np.quantile(o, .025, 0), ic_sup=np.quantile(o, .975, 0))), "a05b_diferencas")
