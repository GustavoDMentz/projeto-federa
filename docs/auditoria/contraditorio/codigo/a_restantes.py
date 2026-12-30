"""Demais números do parecer: resíduo da receita (A05), um ano fora por vez, salto linear local instrumental (A07), Spearman (A06), contagens (A13)."""
from comum import *; import importlib; A = importlib.import_module("a05_fiscal"); f, fe, u = A.f.copy(), A.fe, A.u
f["l_resto"] = np.log((f.rec_pc-f.fpm_pc).where(lambda s: s > 0)); L = [dict(item="receita menos FPM creditado, "+n, **fe(f, "l_resto", trend=t)) for n, t in (("base", 0), ("tendencia", 1))]; L += [dict(item=f"despesa sem {a}", **fe(f[f.ano != a], "l_desp")) for a in range(2014, 2023)]; salvar(pd.DataFrame(L), "a05_resto_e_um_ano_fora")
g = pq("fase6/base_fiscal"); g = g[~g.nota_judicial.astype(bool) & (g.i_limite < 8)]; g["t"] = np.log(g.coef_implicito); L = []
for h in (.02, .03, .05, .08, .12):
    r = dict(janela=h)
    for y in ("l_rec", "l_desp"):
        q = g[(g.dist.abs() < h) & np.isfinite(g[y])]; w = np.sqrt(1-q.dist.abs().values/h); a = q.acima.values.astype(float); X = np.column_stack([q.dist, q.dist*a, dum(q.uf, q.ano, q.limite)]); b, s, F = iv(q[y].values*w, q.t.values*w, a*w, X*w[:, None], q.cod_ibge); r |= {y: 100*b*u, y+"_ep": 100*s*u, y+"_n": len(q)}
    L.append(r)
salvar(pd.DataFrame(L), "a07_salto_instrumental")
e = pq("fase3/eficiencia_municipios"); C = e[["dea_produto", "ordem_m", "sfa_producao", "sfa_custo", "residuo_mqo"]].corr("spearman"); salvar(pd.DataFrame([dict(dea_ordem_m=C.loc["dea_produto", "ordem_m"], dea_sfa_prod=C.loc["dea_produto", "sfa_producao"], dea_sfa_custo=C.loc["dea_produto", "sfa_custo"], sfa_residuo=C.loc["sfa_producao", "residuo_mqo"])]), "a06_spearman")
b = pq("fase7/base_fase7"); k = [0, 5000, 10188, 20000, 50000, 1e5, 5e5, np.inf]; q = b[b.cod_ibge.isin(pq("fase3/base_analise_fase3").query("na_amostra").cod_ibge)]; salvar(pd.DataFrame([dict(mudam_faixa_2022_2025=int((pd.cut(q.pop2025, k, labels=False) != pd.cut(q.pop_censo2022, k, labels=False)).sum()), dca2025=int((b.ano_dca == 2025).sum()), dca2024=int((b.ano_dca == 2024).sum()), sem=int(b.ano_dca.isna().sum()))]), "a13_contagens")
