"""A02: o que o código sorteia, alternativas e calibração (taxa de erro tipo I) com dados simulados que preservam a estrutura do painel."""
from comum import *
PRE = ["lrenda10","alfabetizacao_2010","urbanizacao_2010","pobreza_dom_2010","ldens"]; N = 2000
f = pq("fase6/base_fiscal"); s = pq("fase6/base_social")
am = lambda d: d[(d.i_limite < 8) & ~d.nota_judicial.astype(bool)]
class Teste:
    def __init__(self, d, y):
        q = d[(d.dist.abs() <= .01) & np.isfinite(d[y].astype(float)) & d[PRE].notna().all(axis=1)].reset_index(drop=True); self.q = q; self.n = len(q)
        X = np.column_stack([dum(q.uf, q.ano, q.limite), ((q[PRE]-q[PRE].mean())/q[PRE].std()).values]); U, sv, _ = np.linalg.svd(X, full_matrices=False); self.Q = U[:, sv > 1e-9*sv[0]]
        self.c = pd.factorize(q.cod_ibge)[0]; self.G = self.c.max()+1; self.a = q.acima.values.astype(float); self.y = q[y].astype(float).values
        self.st = pd.factorize(q.limite.astype(str)+"_"+q.ano.astype(str))[0]
        # trajetória: municípios com exatamente o mesmo conjunto de (limite, ano) são permutáveis em bloco
        key = (q.limite.astype(str)+"_"+q.ano.astype(str)).groupby(self.c).apply(lambda v: "|".join(sorted(v))); self.kt = pd.factorize(key)[0]
        o = np.lexsort((q.ano, self.c)); self.o = o; self.ini = np.r_[0, np.cumsum(np.bincount(self.c))]
    def M(self, A): return A-self.Q@(self.Q.T@A)
    def est(self, e, A): MA = self.M(A); return (e@MA)/np.einsum("ij,ij->j", MA, MA)
    def sorteia(self, modo, n, rng):
        if modo == "global":   # código do projeto: médias por município embaralhadas no país todo
            v = np.bincount(self.c, self.a)/np.bincount(self.c); return np.stack([v[rng.permutation(self.G)][self.c] for _ in range(n)], 1)
        if modo == "estrato":  # auditor: 0/1 embaralhado dentro de limite e ano
            A = np.empty((self.n, n))
            for k in np.unique(self.st): i = np.flatnonzero(self.st == k); A[i] = np.stack([self.a[i][rng.permutation(len(i))] for _ in range(n)], 1)
            return A
        if modo == "trajetoria":  # blocos inteiros entre municípios de mesmo padrão
            A = np.empty((self.n, n)); b = [self.o[self.ini[j]:self.ini[j+1]] for j in range(self.G)]
            for k in np.unique(self.kt):
                J = np.flatnonzero(self.kt == k); T = np.stack([self.a[b[j]] for j in J])
                for r in range(n):
                    p = rng.permutation(len(J))
                    for m, j in enumerate(J): A[b[j], r] = T[p[m]]
            return A
    def p(self, y, S, real=None):
        e = self.M(y); r = self.est(e, self.a[:, None])[0]; return (1+(np.abs(self.est(e, S)) >= abs(r)-1e-12).sum())/(S.shape[1]+1), r
    def sinais(self, y, n, rng):  # auditor: sinais aleatórios nos escores por município, sob a nula
        e = self.M(y); w = self.M(self.a); sc = np.bincount(self.c, w*e); T = np.abs(rng.choice([-1, 1], (n, self.G))@sc); return (1+(T >= abs(sc.sum())).sum())/(n+1)
    def cr(self, y):
        w = self.M(self.a); b = w@y/(w@w); e = self.M(y)-b*w; v = (np.bincount(self.c, w*e)**2).sum()/(w@w)**2*self.G/(self.G-1); from scipy.stats import norm; return 2*(1-norm.cdf(abs(b)/v**.5))
if __name__ == "__main__":
    L, C = [], []
    for b, d, ys in (("fiscal", am(f), ["l_rec", "l_desp"]), ("social", am(s), ["ips"])):
        for y in ys:
            t = Teste(d, y); rng = np.random.default_rng(7); q = t.q; tr = q.groupby("cod_ibge").acima.nunique(); x = dict(y=y, n=t.n, mun=t.G, mun_trocam=int((tr > 1).sum()), linhas_de_quem_troca=int(q.cod_ibge.isin(tr[tr > 1].index).sum()))
            tam = np.bincount(t.kt); x["mun_com_par_de_trajetoria"] = int(tam[t.kt][:].__ge__(2).sum())
            S = {m: t.sorteia(m, N, rng) for m in ("global", "estrato", "trajetoria")}
            for m in S: x["p_"+m], x["dif"] = t.p(t.y, S[m])
            x["p_sinais"] = t.sinais(t.y, N, rng); x["p_cluster"] = t.cr(t.y)
            # uma linha por município, sorteada; mediana do p por estrato e parcela < 5%
            ps = []
            for r in range(60):
                k = q.assign(r=rng.random(len(q))).sort_values("r").drop_duplicates("cod_ibge").index; q1 = Teste.__new__(Teste); qq = q.loc[k].reset_index(drop=True); q1.__init__(qq.assign(**{y: qq[y]}), y); ps.append(q1.p(q1.y, q1.sorteia("estrato", 300, rng))[0])
            x["p_uma_linha_mediana"], x["uma_linha_pct<5"] = np.median(ps), 100*np.mean(np.array(ps) < .05); L.append(x)
            # calibração: resíduo com componente municipal + ruído, mesmas proporções dos dados, efeito zero
            e = t.M(t.y); n_c = np.bincount(t.c); mu = np.bincount(t.c, e)/n_c; vw = ((e-mu[t.c])**2).sum()/(t.n-t.G); vt = e.var(); vb = max(vt-vw, 0); R = 600; rej = {m: 0 for m in [*S, "sinais", "cluster"]}
            for r in range(R):
                y0 = rng.normal(0, vb**.5, t.G)[t.c]+rng.normal(0, vw**.5, t.n)
                for m in S: rej[m] += t.p(y0, S[m][:, :400])[0] <= .05
                rej["sinais"] += t.sinais(y0, 400, rng) <= .05; rej["cluster"] += t.cr(y0) <= .05
            C.append(dict(y=y, icc=vb/vt, simulacoes=R, **{"erro5_"+k: 100*v/R for k, v in rej.items()}))
    salvar(pd.DataFrame(L), "a02_valores_p"); salvar(pd.DataFrame(C), "a02_calibracao_erro_tipo1")
