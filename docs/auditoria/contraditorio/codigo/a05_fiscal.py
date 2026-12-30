"""A05: efeito de 10% de FPM em receita e despesa; tendências, períodos, agrupamentos, antecipação, limites falsos."""
from comum import *
u = np.log(1.1)
f = pq("fase6/base_fiscal"); f = f[~f.nota_judicial.astype(bool)].copy()
f["z"], f["t"], f["lp"] = dente(f["pop"]), np.log(f.coef_implicito), np.log(f["pop"])
f["mlp"] = f.groupby("cod_ibge").lp.transform("mean"); f["g"] = f.uf + f.ano.astype(str); f["ri"] = f.reg_intermediaria.astype("Int64").astype(str)
f = f[f.mlp.between(np.log(8490), np.log(61128)) & np.isfinite(f.z) & np.isfinite(f.t)]
def fe(d, y, trend=False, gl=6, tempo="g", unid="cod_ibge", cl="cod_ibge", z="z", ctrl=()):
    r = d[np.isfinite(d[y].astype(float)) & np.isfinite(d[z])]; r = r[r.groupby(unid)[y].transform("size") > (2 if trend else 1)]
    M = np.column_stack([r[y].astype(float), r.t, r[z], spl(r.lp, gl)] + [r[c] for c in ctrl])
    M, it = demean(M, [r[unid], r[tempo]], (r[unid], r.ano) if trend else None, tol=1e-7)
    b, s, F = iv(M[:, 0], M[:, 1], M[:, 2], M[:, 3:], r[cl]); return dict(ef=100*b*u, ep=100*s*u, F=F, n=len(r), mun=r.cod_ibge.nunique())
if __name__ != "__main__": salvar = lambda *a: None  # importado: não regrava
L = []
def add(n, d, **k):
    for y in ("l_rec", "l_desp"): L.append(dict(modelo=n, y=y, **fe(d, y, **k)))
add("principal 2014-22", f); add("tendencia municipal", f, trend=True); f["riano"] = f.ri + f.ano.astype(str); add("regiao intermediaria x ano", f, tempo="riano")
add("2014-19", f[f.ano <= 2019]); add("2014-18", f[f.ano <= 2018]); add("2019-22", f[f.ano >= 2019])
add("2014-18 com tendencia", f[f.ano <= 2018], trend=True)
f["cp"] = f.cod_ibge.astype(str) + (f.ano >= 2019).astype(str); add("municipio x periodo (14-18/19-22)", f, unid="cp")
add("sem 1o limite", f[f.i_limite > 0]); add("so 1o limite", f[f.i_limite == 0]); add("spline 20 gl", f, gl=20); add("spline 20 gl + tendencia", f, gl=20, trend=True)
add("erro por regiao", f, cl="ri"); add("erro por UF", f, cl="uf")
T = pd.DataFrame(L).pivot(index="modelo", columns="y"); T.columns = [f"{a}_{b}" for a, b in T.columns]; T = T.loc[list(dict.fromkeys(x["modelo"] for x in L))].reset_index()
salvar(T, "a05_modelos")
# antecipação: resultado do ano anterior sobre o degrau de hoje (sem e com o degrau de ontem; sem e com tendência)
g = f[["cod_ibge", "ano", "l_rec", "l_desp", "z", "lp"]]
d = f.merge(g.assign(ano=g.ano+1).rename(columns=dict(l_rec="rec_1", l_desp="desp_1", z="z_1", lp="lp_1")), on=["cod_ibge", "ano"]).merge(g.assign(ano=g.ano-1)[["cod_ibge", "ano", "z", "lp"]].rename(columns=dict(z="zf", lp="lpf")), on=["cod_ibge", "ano"], how="left")
A = []
for y in ("rec_1", "desp_1"):
    for tr in (False, True):
        for ct in ((), ("z_1", "lp_1")): r = fe(d, y, trend=tr, ctrl=ct); A.append(dict(y=y, tendencia=tr, controla_degrau_anterior=bool(ct), **r, p=float(2*(1-__import__("scipy.stats").stats.norm.cdf(abs(r["ef"]/r["ep"]))))))
salvar(pd.DataFrame(A), "a05_antecipacao")
# limites falsos na forma reduzida, com e sem tendência
Fk = []
for s in (-.12, -.09, -.06, -.03, 0, .03, .06, .09, .12):
    q = f.assign(zz=dente(f["pop"], np.exp(s))); q["t"] = q.zz
    for tr in (False, True): r = fe(q, "l_desp", trend=tr, z="zz"); Fk.append(dict(desloc=s, tendencia=tr, ef=r["ef"], ep=r["ep"]))
salvar(pd.DataFrame(Fk).pivot(index="desloc", columns="tendencia").pipe(lambda x: x.set_axis([f"{a}_{'tend' if b else 'base'}" for a, b in x.columns], axis=1)).reset_index(), "a05_limites_falsos_despesa")
q = f[f.dep_fpm.notna()]; salvar(pd.DataFrame([dict(fpm_bruto_sobre_receita=q.dep_fpm.mean(), fpm_liquido_sobre_receita=100*(f.fpm_pc/f.rec_pc).mean(), fpm_liquido_sobre_despesa=100*(f.fpm_pc/f.desp_pc).mean(), elasticidade_receita=T.ef_l_rec[0]/100/u, elasticidade_despesa=T.ef_l_desp[0]/100/u, elast_desp_tendencia=T.ef_l_desp[1]/100/u)]), "a05_contabilidade")
