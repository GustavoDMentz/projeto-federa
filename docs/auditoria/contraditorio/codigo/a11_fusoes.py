"""A11: curva de custo, cenário com receita, trajetória, valor presente, ponto de reversão e incerteza conjunta (reamostragem de Estados)."""
from comum import *
d = pq("fase7/base_fase7"); m = pq("fase7/fusao_municipios"); d["dono"] = d.cod_ibge.map(dict(zip(m.cod_ibge, m.ate5mil_cod_sede))); F = ["leg", "adm", "saude", "educ", "outras"]; K = 30564
d["lpop"], d["lrec"], d["lrenda"], d["ld"] = np.log(d.pop2025), np.log(d.rec_m), np.log(d.renda_dom_pc_media_2022), np.log(d.densidade_hab_km2)
def elast(x, cov=False):
    o = {}
    for f in F:
        y = np.log(x[f+"_m"].where(x[f+"_m"] > 0))
        for g, s in ((0, x.pop2025 <= K), (1, (x.pop2025 > K) & ~x.capital)):
            for r in (0, 1):
                c = ["lpop"]+["lrec"]*r+["lrenda", "urb22", "ld", "idosos22"]; ok = (s & y.notna() & np.isfinite(x[c].astype(float)).all(axis=1)).values; q = x[ok]; D = dum(q.uf); D = D[:, D.any(0)]; X = np.column_stack([q[c].astype(float), D]); yy = y[ok].values
                if cov: b, V, _ = ols(yy, X, q.uf.values); o[f, g, r] = (b[:1+r], V[:1+r, :1+r])
                else: o[f, g, r] = np.linalg.lstsq(X, yy, rcond=None)[0][:1+r].sum()
    return o
E0 = elast(d, True); pt = {k: v[0].sum() for k, v in E0.items()}
t = d.groupby("dono").cod_ibge.transform("size") > 1; x = d[t].copy(); G, sede = pd.factorize(x.dono); n = len(sede); P = x.pop2025.values.astype(float); PT = np.bincount(G, P); A = {f: x[f+"_m"].values for f in F}; assert all(np.isfinite(a).all() for a in A.values())
niv = lambda p, a, b: a*np.minimum(np.log(p), np.log(K))+b*np.maximum(np.log(p)-np.log(K), 0)
def eco(f, a, b): u = A[f]*np.exp(-niv(P, a, b)); return np.bincount(G, A[f], n)-np.exp(niv(PT, a, b))*np.bincount(G, u*P, n)/PT
L = [dict(funcao=f, gasto_bi=A[f].sum()/1e9, so_populacao_bi=eco(f, pt[f, 0, 0], pt[f, 1, 0]).sum()/1e9, com_receita_bi=eco(f, pt[f, 0, 1], pt[f, 1, 1]).sum()/1e9) for f in F]; T = pd.DataFrame(L); T.loc[len(T)] = ["TOTAL", *T.iloc[:, 1:].sum()]; salvar(T, "a11_curvas")
# incerteza conjunta: reamostra Estados inteiros e reestima tudo junto
rng = np.random.default_rng(11); U = d.uf.unique(); ix = d.groupby("uf").indices; B = []
for r in range(200):
    s = rng.choice(U, len(U)); q = d.iloc[np.concatenate([ix[c] for c in s])].copy(); q["uf"] = np.repeat(np.arange(len(s)).astype(str), [len(ix[c]) for c in s]); e = elast(q); v = [eco(f, e[f, 0, j], e[f, 1, j]).sum()/1e9 for j in (0, 1) for f in F]; B.append(v)
B = np.array(B); pubr = pq("fase7/fusao_resumo").iloc[1]; o = []
for nme, v, a, b in (("contabil", B[:, :5].sum(1), pubr.contabil_ic_inf, pubr.contabil_ic_sup), ("com receita", B[:, 5:].sum(1), pubr.mesma_receita_ic_inf, pubr.mesma_receita_ic_sup), ("so adm+Camara, com receita", B[:, 5:7].sum(1), np.nan, np.nan), ("so servicos, com receita", B[:, 7:].sum(1), np.nan, np.nan)): o.append(dict(medida=nme, mediana=np.median(v), p5=np.quantile(v, .05), p95=np.quantile(v, .95), largura=np.quantile(v, .95)-np.quantile(v, .05), publicado_p5=a, publicado_p95=b, prob_negativo_pct=100*(v < 0).mean()))
salvar(pd.DataFrame(o), "a11_incerteza_conjunta"); C5 = np.corrcoef(B[:, 5:].T); print("correlação entre funções (com receita):\n", np.round(C5, 2))
# realizável: simulação própria com as faixas do projeto
CD = [(15e3, 9), (30e3, 11), (50e3, 13), (80e3, 15), (12e4, 17), (16e4, 19), (3e5, 21), (45e4, 23), (6e5, 25), (75e4, 27), (9e5, 29), (105e4, 31), (12e5, 33)]; cad = lambda p: np.array([c for _, c in CD])[np.searchsorted([a for a, _ in CD], p)]
N = 1500; un = lambda a, b: rng.uniform(a, b, N); sai, cap, cam, tr = un(.02, .05), un(.5, 1), un(0, 1), un(.05, .2); mv = {(f, g): rng.multivariate_normal(*E0[f, g, 1], N).sum(1) for f in ("leg", "adm") for g in (0, 1)}
ab = (x.cod_ibge.values != x.dono.values); AG = np.bincount(G, A["adm"], n); pes = np.average(x.pct_pessoal.fillna(x.pct_pessoal.median()), weights=x.desp_m); som = np.bincount(G, A["leg"]*ab, n); Ps = np.bincount(G, P*~ab, n); As = np.bincount(G, A["leg"]*~ab, n); pot = np.maximum(som-(cad(PT)-cad(Ps))*As/cad(Ps), 0); H = np.arange(1, 31); R = np.zeros((N, 30)); RA = R.copy()
for i in range(N):
    pa, pl = eco("adm", mv["adm", 0][i], mv["adm", 1][i]), eco("leg", mv["leg", 0][i], mv["leg", 1][i]); fa = np.clip(pa/AG, 0, 1); l = (pl+cam[i]*(pot-pl)).sum()
    for j, h in enumerate(H): RA[i, j] = (AG*(pes*np.minimum(fa, 1-(1-sai[i])**h)+(1-pes)*fa*cap[i]*min(1, h/3))).sum(); R[i, j] = RA[i, j]+l
Tr = tr*(A["adm"]*ab).sum(); R, RA, Tr = R/1e9, RA/1e9, Tr/1e9; q = lambda v: dict(p5=np.quantile(v, .05), mediana=np.median(v), p95=np.quantile(v, .95))
salvar(pd.DataFrame([dict(ano=h, **q(R[:, h-1])) for h in (1, 5, 10, 20)]+[dict(ano="transicao", **q(Tr)), dict(ano="ano 10, só administração", **q(RA[:, 9])), dict(ano="ano 10, só Câmara", **q(R[:, 9]-RA[:, 9]))]), "a11_realizavel")
S = sum(A[f].sum() for f in ("saude", "educ", "outras"))/1e9; sv = sum(eco(f, pt[f, 0, 1], pt[f, 1, 1]).sum() for f in ("saude", "educ", "outras"))/1e9; o = []
for nm, c in (("servicos não mudam (projeto)", 0.), ("servicos seguem a curva com receita", -sv), ("servicos +1%", .01*S), ("servicos +2%", .02*S), ("servicos +2,899%", .02899*S), ("servicos +3%", .03*S), ("servicos +5%", .05*S)):
    l = dict(cenario=nm, custo_anual_bi=c, saldo_ano10=np.median(R[:, 9])-c)
    for tx in (.03, .05, .08): v = ((R[:, :20]-c)/(1+tx)**H[:20]).sum(1)-Tr; l[f"VP20_{int(100*tx)}%"] = np.median(v); l[f"prob_neg_{int(100*tx)}%"] = 100*(v < 0).mean()
    o.append(l)
salvar(pd.DataFrame(o), "a11_reversao_vp")
# nivelar serviços por habitante ao maior valor do grupo; FPM perdido contra gasto
sv_pc = sum(A[f] for f in ("saude", "educ"))/P; mx = pd.Series(sv_pc).groupby(G).transform("max").values; sd = pd.Series(np.where(ab, np.nan, sv_pc)).groupby(G).transform("max").values
salvar(pd.DataFrame([dict(servicos_bi=S, limiar_reversao_pct=100*2.298883/S, nivelar_saude_educ_ao_maior_bi=((mx-sv_pc)*P).sum()/1e9, nivelar_todos_ao_valor_da_sede_bi=((sd-sv_pc)*P).sum()/1e9, fpm_perdido_bi=pubr.fpm_perdido_bi, fpm_perdido_pct_gasto=100*pubr.fpm_perdido_bi/(sum(v.sum() for v in A.values())/1e9), realizavel_pct_gasto=100*2.298883/(sum(v.sum() for v in A.values())/1e9))]), "a11_ordens_de_grandeza")
