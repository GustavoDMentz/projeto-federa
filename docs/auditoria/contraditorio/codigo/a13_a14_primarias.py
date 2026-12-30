"""A13 (pesos), A14 (manifesto), e conferência com fontes primárias: FPM do Tesouro (CSV bruto)."""
from comum import *; import hashlib
d = pq("fase7/base_fase7"); PES = np.array([1/3, 1/3, 1/12, 1/12, 1/12, 1/12])
c = pd.read_csv(R/"raw/tesouro/transferencias-obrigatorias-da-uniao-por-municipio/fpm-por-municipio.csv", sep=";", encoding="latin1", dtype=str); c.columns = [x.strip() for x in c.columns]; c = c.dropna(subset=["COD_MUN"]); v = pd.to_numeric(c["2025"].str.strip().str.replace(".", "", regex=False).str.replace(",", "."), errors="coerce"); lig = pq("fase2/ligacao_nomes_tesouro").dropna(subset=["cod_ibge"]); g = v.groupby(c.COD_MUN).sum(); g.index = g.index.map(dict(zip(lig.COD_MUN, lig.cod_ibge))); g = g[g.index.notna()]; at = d.cod_ibge.map(g); pq5 = d.pop2025 <= 5000
salvar(pd.DataFrame([dict(total_csv_bruto_bi=v.sum()/1e9, total_base_bi=d.fpm_atual.sum()/1e9, dif_max=(at-d.fpm_atual).abs().max(), cidades_ate5mil=int(pq5.sum()), pct_pop=100*d.pop2025[pq5].sum()/d.pop2025.sum(), pct_fpm=100*at[pq5].sum()/at.sum())]), "fonte_fpm")
t = pq("fase3/custo_escala"); t = t[t.comparacao == "mesmos resultados, ambiente e Estado"]; b3 = pq("fase3/base_analise_fase3"); b3 = b3[b3.na_amostra.astype(bool)].pop2025.astype(float); k = [0, 5000, 10188, 20000, 50000, 1e5, 5e5, np.inf]; x = np.array([np.log(b3[(b3 > i) & (b3 <= j)].median()) for i, j in zip(k, k[1:])]); y = np.log1p(t.mqo_pct.values/100); l = np.log(d.pop2025.astype(float)); ls = np.where(l < x[0], y[0]+(l-x[0])*(y[1]-y[0])/(x[1]-x[0]), np.interp(l, x, y))
X = np.column_stack([np.ones(len(d)), d.pobreza22, d.jovens22, d.idosos22, d.sem_saneamento, d.analfabetismo])*d.pop2025.values[:, None]; ok = np.isfinite(X).all(1); X, ls, a0, p5 = X[ok], ls[ok], d.fpm_atual.values[ok], pq5.values[ok]; X = X/X.sum(0); r = np.random.default_rng(20261229); L = []
for m in ("sem", "com, depois (projeto)", "com, por coluna"):
    rr = np.random.default_rng(99); o = []
    for i in range(8):
        W = rr.dirichlet(np.ones(6), 500).T; e = rr.uniform(0, 1, 500)
        if m == "sem": Y = X@W
        elif "projeto" in m: Y = (X@W)*np.exp(ls[:, None]*e)
        else: Y = np.column_stack([(lambda Z: (Z/Z.sum(0))@W[:, q])(X*np.exp(ls*e[q])[:, None]) for q in range(500)])
        Y = Y/Y.sum(0)*a0.sum(); o += list(100*(Y[p5].sum(0)/a0[p5].sum()-1))
    L.append(dict(escala=m, minimo=min(o), mediana=np.median(o), maximo=max(o)))
Z = X*np.exp(ls)[:, None]; L.append(dict(escala="pior caso exato (vertices, escala inteira)", minimo=np.nan, mediana=np.nan, maximo=max(100*(Z[p5, j].sum()/Z[:, j].sum()*a0.sum()/a0[p5].sum()-1) for j in range(6)))); gr = [max(100*((X*np.exp(ls*e)[:, None])[p5, j].sum()/(X*np.exp(ls*e)[:, None])[:, j].sum()*a0.sum()/a0[p5].sum()-1) for j in range(6)) for e in np.linspace(0, 1, 101)]; L.append(dict(escala="maximo em toda a grade de escala 0 a 1", maximo=max(gr))); salvar(pd.DataFrame(L), "a13_pesos")
def cen(w): w = np.asarray(w); s = np.isnan(w); o = d.fpm_atual.values.copy(); o[~s] = w[~s]/w[~s].sum()*d.fpm_atual.values[~s].sum(); return o
XX = np.full(len(d), np.nan); XX[ok] = X@PES; dif = cen(XX)-d.fpm_atual.values; rb = d.rec_corrente_bruta_r; ded = (d.fpm_deducao_fundeb).fillna(0); L = [dict(denominador="receita bruta", perdem20=int((dif/rb < -.2).sum()), sem_base=int(rb.isna().sum())), dict(denominador="receita bruta - 21,7% do FPM", perdem20=int((dif/(rb-.217*d.fpm_atual) < -.2).sum())), dict(denominador="receita media plurianual", perdem20=int((dif/d.rec_m < -.2).sum()))]; salvar(pd.DataFrame(L), "a13_perdas")
L = []
for l_ in open(R/"manifest/repositorio_sha256.txt"):
    h, n = l_.split(maxsplit=1); n = n.strip().lstrip("*"); f = R/n; L.append((n, "ausente" if not f.exists() else "igual" if hashlib.sha256(f.read_bytes()).hexdigest() == h else "diferente"))
m = pd.DataFrame(L, columns=["arquivo", "estado"]); salvar(m.estado.value_counts().reset_index(), "a14_manifesto"); print(m[m.estado != "igual"].to_string())
