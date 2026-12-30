"""A05: efeito acumulado com defasagens do FPM (ano, -1, -2), com e sem tendência e dentro de cada período."""
from comum import *; import importlib; A = importlib.import_module("a05_fiscal"); f, u = A.f.copy(), A.u
k = pq("fase6/coeficientes_2008_2025"); k["z"], k["t"], k["lp"] = dente(k["pop"]), np.log(k.coef_implicito), np.log(k["pop"])
for j in (1, 2): f = f.merge(k[["cod_ibge", "ano", "z", "t", "lp"]].assign(ano=k.ano+j).rename(columns={c: c+str(j) for c in ("z", "t", "lp")}), on=["cod_ibge", "ano"], how="left")
f["cp"] = f.cod_ibge.astype(str)+(f.ano >= 2019).astype(str); L = []
for y in ("l_rec", "l_desp"):
    r = f[np.isfinite(f[[y, "z", "z1", "z2", "t", "t1", "t2"]]).all(axis=1)]
    for n, un, tr in (("conjunto", "cod_ibge", False), ("tendencia", "cod_ibge", True), ("municipio x periodo", "cp", False)):
        x = r[r.groupby(un)[y].transform("size") > (2 if tr else 1)]; M, _ = demean(np.column_stack([x[y], x.t, x.t1, x.t2, x.z, x.z1, x.z2, spl(x.lp), spl(x.lp1), spl(x.lp2)]), [x[un], x.g], (x[un], x.ano) if tr else None, tol=1e-7); W = np.linalg.qr(M[:, 7:])[0]; M = M[:, :7]-W@(W.T@M[:, :7]); Z, X = M[:, 4:7], M[:, 1:4]; Ai = np.linalg.inv(Z.T@X); b = Ai@(Z.T@M[:, 0]); e = M[:, 0]-X@b; c = pd.factorize(x.cod_ibge)[0]; S = np.zeros((c.max()+1, 3)); np.add.at(S, c, Z*e[:, None]); V = Ai@(S.T@S)@Ai.T; L.append(dict(y=y, modelo=n, ano0=100*u*b[0], ano1=100*u*b[1], ano2=100*u*b[2], soma=100*u*b.sum(), ep_soma=100*u*V.sum()**.5, n=len(x)))
salvar(pd.DataFrame(L), "a05c_defasagens")
