"""A06: 84,76% -> 11,26% -> 2,14%. Reprodução, suporte comum, redundância dos controles, simulação de mundos opostos e base populacional."""
from comum import *
d = pq("fase3/base_analise_fase3"); PROD = ["serv_saude", "serv_educacao", "serv_urbano"]; C22 = ["lrenda22", "pobreza22", "ldens", "urb22", "idosos22", "jovens22"]; P10 = ["lrenda10", "pobreza_dom_2010", "alfabetizacao_2010", "urbanizacao_2010", "agua_rede_2010", "esgoto_2010"]
a = d[d.na_amostra.astype(bool)].reset_index(drop=True); FX = [0, 5000, 10188, 20000, 50000, 1e5, 5e5, np.inf]; N = ["ate5", "5a10", "10a20", "20a50", "50a100", "100a500", "500+"]
for x in PROD: a["l"+x] = np.log(a[x])
a["lfpm"], a["lrec"] = np.log(a.fpm_pc_m), np.log(a.rec_corrente_bruta_pc_m); a["lprop"] = np.log(a.rec_tributaria_propria_pc_m); a["ltr"] = np.log(a.rec_transf_correntes_pc_m); BASE = ["l"+x for x in PROD]+C22+P10
def fxs(pop): return pd.get_dummies(pd.cut(pop, FX, labels=N)).drop(columns="20a50").astype(float)
def exc(y="lgasto", extra=(), base=BASE, pop=None, geo="uf", w=None, m=None, full=False):
    q = a if m is None else a[m]; q = q[np.isfinite(q[[y, *base, *extra]].astype(float)).all(axis=1)]; F = fxs((q.pop_censo2022 if pop is None else q[pop]).astype(float)); F = F.loc[:, F.sum() > 0]; X = np.column_stack([F.values, q[[*base, *extra]].astype(float).values, dum(q[geo])]); s = 1 if w is None else np.sqrt(q[w].values)[:, None]
    b, V, e = ols(q[y].values*(1 if w is None else s[:, 0]), X*s, q.reg_intermediaria); i = list(F.columns).index("ate5"); se = V[i, i]**.5; r = dict(excesso=100*np.expm1(b[i]), ic_inf=100*np.expm1(b[i]-1.96*se), ic_sup=100*np.expm1(b[i]+1.96*se), n=len(q), r2=1-e.var()/(q[y].values.var()))
    if extra: j = F.shape[1]+len(base); r |= dict(coef_extra=b[j], ep_extra=V[j, j]**.5)
    return r
E_ = {"principal": {}, "faixas 2025": dict(pop="pop2025"), "regiao": dict(geo="reg_intermediaria"), "peso pop": dict(w="pop_censo2022"), "sem previdencia": dict(y="lgasto_sp"), "+ log FPM/hab": dict(extra=["lfpm"]), "+ log receita/hab": dict(extra=["lrec"]), "+ log populacao": dict(extra=["lpop"]), "+ log tributos proprios/hab": dict(extra=["lprop"]), "sem densidade": dict(base=[c for c in BASE if c != "ldens"]), "sem servicos (so ambiente)": dict(base=C22+P10), "sem controles, com UF": dict(base=[])}
salvar(pd.DataFrame([dict(modelo=k, **exc(**v)) for k, v in E_.items()]), "a06_modelos")
# redundância e suporte
q = a[np.isfinite(a[["lfpm", "lrec", "lgasto"]]).all(axis=1)]; F = fxs(q.pop_censo2022.astype(float)); Z = np.column_stack([F.values, q[BASE].values, dum(q.uf)]); r2 = lambda y, X: 1-(lambda e: e.var()/np.var(y))(ols(y, X, q.reg_intermediaria)[2]); p5, rf = q.pop_censo2022 <= 5000, q.pop_censo2022.between(5001, 1e9) & q.pop_censo2022.between(20001, 50000)
i5 = q.pop_censo2022 <= 5000; Z5 = lambda *c: np.column_stack([q.loc[i5, list(c)].values, dum(q.uf[i5])])
R2 = lambda y, X: 1-(y-X@np.linalg.lstsq(X, y, rcond=None)[0]).var()/y.var()
sup = lambda c: dict(minimo_ate5=np.exp(q.loc[i5, c].min()), p5_ate5=np.exp(q.loc[i5, c].quantile(.05)), p95_ref=np.exp(q.loc[rf, c].quantile(.95)), max_ref=np.exp(q.loc[rf, c].max()), pct_ate5_dentro_do_p95_ref=100*(q.loc[i5, c] <= q.loc[rf, c].quantile(.95)).mean(), pct_ref_acima_p5_ate5=100*(q.loc[rf, c] >= q.loc[i5, c].quantile(.05)).mean())
salvar(pd.DataFrame([dict(controle="FPM/hab", r2_do_controle_nos_demais=r2(q.lfpm.values, Z), r2_dentro_ate5_por_UF_e_lpop=R2(q.lfpm[i5].values, Z5("lpop")), corr_gasto=q.lfpm.corr(q.lgasto), **sup("lfpm")), dict(controle="receita/hab", r2_do_controle_nos_demais=r2(q.lrec.values, Z), r2_dentro_ate5_por_UF_e_lpop=R2(q.lrec[i5].values, Z5("lpop")), corr_gasto=q.lrec.corr(q.lgasto), **sup("lrec"))]), "a06_suporte")
q2 = a.assign(rz=a.gasto/a.rec_corrente_bruta_pc_m); salvar(q2.groupby(pd.cut(q2.pop_censo2022, FX, labels=N), observed=True).rz.describe()[["count", "25%", "50%", "75%"]].reset_index(), "a06_gasto_sobre_receita")
# mundos opostos, ambos com o ruído calibrado para que o R2 com receita seja o observado (0,9755)
rng = np.random.default_rng(5); o = []; sg = np.sqrt((1-.9755)*a.lgasto.var()); k = np.argsort(a.lpop.values); need = pd.Series(a.lgasto.values[k]).rolling(301, min_periods=60, center=True).mean().values; nec = np.empty(len(a)); nec[k] = need
for n, v in (("A: nenhum custo extra; a prefeitura gasta tudo o que recebe", "0%"), ("B: todo o custo extra e inevitavel; a receita se ajusta para cobri-lo", "100%")):
    G = []
    for r in range(20):
        if v == "0%": a["lrs"] = a.lrec; a["lgs"] = a.lrs+rng.normal(-.1, sg, len(a))
        else: a["lgs"] = nec+rng.normal(0, .15, len(a)); a["lrs"] = a.lgs+rng.normal(.1, sg, len(a))
        G.append([exc(y="lgs")["excesso"], exc(y="lgs", extra=["lrs"])["excesso"], exc(y="lgs", extra=["lfpm"])["excesso"]])
    m = np.mean(G, 0); o.append(dict(mundo=n, parcela_inevitavel_verdadeira=v, sem_controle=m[0], com_receita=m[1], com_fpm=m[2]))
salvar(pd.DataFrame(o), "a06_mundos_opostos")
# base populacional: só Censo 2022 como denominador; só 2024-25; anos pré-Censo
p = pq("painel_municipal_anual", columns=["cod_ibge", "ano", "populacao", "desp_total_exceto_intra_liq_real"]); p["cod_ibge"] = p.cod_ibge.astype(int); ex = pq("fase2/declaracoes_anomalas_excluidas")[["cod_ibge", "ano"]].drop_duplicates().astype(int); p = p.merge(ex.assign(r=1), how="left"); p = p[p.r.isna()].merge(a[["cod_ibge", "pop_censo2022"]], on="cod_ibge"); o = []
for n, an, den in (("como o projeto", (2019, 2025), "populacao"), ("todos os anos / Censo 2022", (2019, 2025), "pop_censo2022"), ("2019-21 / estimativas", (2019, 2021), "populacao"), ("2019-21 / Censo 2022", (2019, 2021), "pop_censo2022"), ("2022 (Censo)", (2022, 2022), "populacao"), ("2024-25", (2024, 2025), "populacao")):
    x = p[p.ano.between(*an) & p.populacao.notna()]; a["lt"] = np.log(a.cod_ibge.map((x.desp_total_exceto_intra_liq_real/x[den]).groupby(x.cod_ibge).mean())); o.append(dict(base=n, **exc(y="lt")))
salvar(pd.DataFrame(o), "a06_populacao")
