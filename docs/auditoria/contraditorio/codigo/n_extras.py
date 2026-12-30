"""Problemas novos: N1 período; N2 população dentro da faixa; N3 pesos do teste local; N4 volume de FPM fora do coeficiente legal; N5 médias por faixa de população; N6 VP."""
from comum import *; import importlib; A = importlib.import_module("a05_fiscal"); f, fe, u = A.f.copy(), A.fe, A.u
# por que o conjunto supera os dois períodos? contribuição de cada fonte de variação ao 1o estágio e estimativa só entre períodos
g = f.assign(per=(f.ano >= 2019).astype(int)); L = []
for y in ("l_rec", "l_desp", "l_pessoal", "l_admleg", "l_saude", "l_educ", "l_invest"):
    q = g[np.isfinite(g[y])]; m = q.groupby(["cod_ibge", "per"]).agg(y=(y, "mean"), t=("t", "mean"), z=("z", "mean"), lp=("lp", "mean"), uf=("uf", "first")).reset_index(); m = m[m.groupby("cod_ibge").per.transform("size") == 2]; M, _ = demean(np.column_stack([m.y, m.t, m.z, spl(m.lp)]), [m.cod_ibge, m.uf+m.per.astype(str)]); b, s, F = iv(M[:, 0], M[:, 1], M[:, 2], M[:, 3:], m.cod_ibge); w = fe(g.assign(cp=g.cod_ibge.astype(str)+g.per.astype(str)), y, unid="cp"); a = fe(g, y); L.append(dict(y=y, conjunto=a["ef"], dentro_dos_periodos=w["ef"], ep_dentro=w["ep"], entre_periodos=100*b*u, ep_entre=100*s*u, z_dif=(100*b*u-w["ef"])/np.hypot(100*s*u, w["ep"])))
salvar(pd.DataFrame(L), "n1_entre_periodos")
# mesma decomposição com ruptura em anos em que não há troca de plano de contas nem LC 165 (placebo de ruptura)
L = []
for c in (2016, 2017, 2018, 2019, 2020, 2021): L.append(dict(ruptura=c, **{y: fe(f.assign(cp=f.cod_ibge.astype(str)+(f.ano >= c).astype(str)), y, unid="cp")["ef"] for y in ("l_rec", "l_desp")}))
salvar(pd.DataFrame(L), "n1_rupturas")
# N2: dentro de até 5 mil, gasto e FPM por habitante seguem 1/população
d = pq("fase3/base_analise_fase3"); d = d[d.na_amostra.astype(bool)]; L = []
for n, a, b in (("ate 2,5 mil", 0, 2500), ("2,5 a 5 mil", 2500, 5000), ("5 a 10,2 mil", 5000, 10188), ("10,2 a 20 mil", 10188, 20000), ("20 a 50 mil", 20000, 50000)):
    q = d[(d.pop_censo2022 > a) & (d.pop_censo2022 <= b) & d.fpm_pc_m.notna()]; X = np.column_stack([q.lpop, dum(q.uf)]); e1, V1, _ = ols(np.log(q.fpm_pc_m).values, X, q.reg_intermediaria); e2, V2, _ = ols(q.lgasto.values, X, q.reg_intermediaria); r = (q.gasto-q.fpm_pc_m); L.append(dict(faixa=n, n=len(q), fpm_hab=q.fpm_pc_m.median(), gasto_hab=q.gasto.median(), gasto_menos_fpm_hab=r.median(), elast_fpm_hab_pop=e1[0], elast_gasto_hab_pop=e2[0], ep=V2[0, 0]**.5))
salvar(pd.DataFrame(L), "n2_gasto_fpm")
b7 = pq("fase7/base_fase7"); r = b7.tcu_coef_implicito/b7.tcu_coef_regra; x = b7[(b7.tcu_coef_regra < 3.8)]; salvar(pd.DataFrame([dict(acima_da_regra=int((r[x.index] > 1.01).sum()), por_uf=str(x.uf[r[x.index] > 1.01].value_counts().head(5).to_dict()))]), "n4_protecao")
