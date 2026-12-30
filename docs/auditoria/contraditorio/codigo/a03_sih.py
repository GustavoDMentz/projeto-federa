"""A03: matriz interestadual. Refaz o ajuste do projeto, mede a perda e refaz com matrizes separadas por complexidade, sem corte. Leva o efeito até custos, saldos e polos."""
from comum import *
rd = lambda n: pd.read_parquet(R/f"raw/datasus/{n}.parquet"); b = pq("fase4/base_regional"); c7 = dict(zip(b.cod_ibge//10, b.cod_ibge))
M, T, Q = rd("sih_residencia_x_internacao_2024"), rd("sih_total_por_residencia_2024"), rd("sih_total_por_internacao_2024")
for d, k in ((M, ["origem", "destino"]), (T, ["origem"]), (Q, ["destino"])):
    for c in k: d[c] = d[c].map(c7).astype(int)
T, Q = T.set_index("origem"), Q.set_index("destino"); p = b.set_index("cod_ibge"); v = rd("sih_valor_medio_2024").set_index("Complexidade"); cm = (v["Valor total"]/v["Internações"])[["Média complexidade", "Alta complexidade"]].to_numpy()
def hav(a, b_, c, d): a, b_, c, d = map(np.radians, (a, b_, c, d)); h = np.sin((d-b_)/2)**2+np.cos(b_)*np.cos(d)*np.sin((c-a)/2)**2; return 2*6371*np.arcsin(np.sqrt(h))
def margens(cols):
    s = T[cols].sub(M.groupby("origem")[cols].sum(), fill_value=0).clip(lower=0).sum(axis=1); e = Q[cols].sub(M.groupby("destino")[cols].sum(), fill_value=0).clip(lower=0).sum(axis=1); return s[s > 0], e[e > 0]
L = pq("fase4/matriz_saude_ensino_regic2018"); L = L[L.destino > 0].assign(w=lambda t: t.saude_alta_pct+t.saude_baixa_media_pct)
def ipf(s, e, it=200):
    K = L.pivot_table(index="origem", columns="destino", values="w", aggfunc="sum").reindex(index=s.index, columns=e.index).fillna(0).to_numpy(); o, d = p.loc[s.index], p.loc[e.index]
    W = (K+20*np.exp(-hav(o.lon.values[:, None], o.lat.values[:, None], d.lon.values[None], d.lat.values[None])/60)+1e-4)*(o.uf.astype(object).to_numpy()[:, None] != d.uf.astype(object).to_numpy()[None]); f = e.values*s.sum()/e.sum()
    for _ in range(it): W *= (s.values/W.sum(1))[:, None]; W *= f/W.sum(0)
    return W, np.abs(W.sum(1)-s.values).sum()
s, e = margens(["media", "alta"]); W, res = ipf(s, e); i, j = np.nonzero(W > .05); fa = (T.alta.sum()-M.alta.sum())/s.sum()
X0 = pd.DataFrame(dict(origem=s.index[i], destino=e.index[j], n=W[i, j])); X0["alta"], X0["media"] = X0.n*fa, X0.n*(1-fa)
X1 = []
for c in ("media", "alta"):
    sc, ec = margens([c]); Wc, rc = ipf(sc, ec); i, j = np.nonzero(Wc > 0); X1.append(pd.DataFrame(dict(origem=sc.index[i], destino=ec.index[j], **{c: Wc[i, j]})))
X1 = pd.concat(X1).groupby(["origem", "destino"], as_index=False)[["media", "alta"]].sum()
o = []
for n, X in (("projeto", X0), ("corrigida (por complexidade, sem corte)", X1)):
    A = pd.concat([M[["origem", "destino", "media", "alta"]], X[["origem", "destino", "media", "alta"]]]); g = A.groupby("destino")[["media", "alta"]].sum().reindex(Q.index).fillna(0); go = A.groupby("origem")[["media", "alta"]].sum().reindex(T.index).fillna(0)
    o.append(dict(matriz=n, total=A.media.sum()+A.alta.sum(), oficial=Q.internacoes.sum(), falta=Q.internacoes.sum()-A.media.sum()-A.alta.sum(), desvio_abs_destino_alta=(g.alta-Q.alta).abs().sum(), maior_desvio_alta=(g.alta-Q.alta).abs().max(), desvio_abs_destino_total=(g.sum(axis=1)-Q.internacoes).abs().sum(), desvio_abs_origem_alta=(go.alta-T.alta).abs().sum()))
salvar(pd.DataFrame(o).assign(interestadual=s.sum()), "a03_massa")
# efeito nos custos: parcela de não residentes em cada hospital municipal, despesa bruta realocada
z = b[b.gasto.notna()].set_index("cod_ibge"); pop = z.pop2025; H = z.hosp*pop; liq = (z.hosp-z.sus_especializada-z.sus_estado-z.de_municipios).clip(lower=0)*pop; mu = M[M.gestao == "municipal"]; prop = pd.concat([mu, M[~M.destino.isin(set(mu.destino))]]); cu = {}
def realoca(tot, X):
    A = pd.concat([prop[["origem", "destino", "media", "alta"]], X[["origem", "destino", "media", "alta"]]]); A["w"] = A.media*cm[0]+A.alta*cm[1]; fl = A[A.origem != A.destino]; en = fl.groupby("destino").w.sum(); fi = A[A.origem == A.destino].groupby("origem").w.sum(); sh = (en/(en+fi.reindex(en.index).fillna(0))).reindex(tot.index).fillna(0); nr = tot*sh; f = fl[fl.destino.isin(tot.index[nr > 0])]; rec = (f.w/f.destino.map(en)*f.destino.map(nr)).groupby(f.origem).sum().reindex(tot.index).fillna(0); return sh, nr, rec
pub = pq("fase4/sih_custo_nao_residentes").set_index("cod_ibge"); pol = pq("fase4/sih_municipios").set_index("cod_ibge"); o = []
for q, tot in (("bruto", H), ("liquido", liq)):
    a, c = realoca(tot, X0), realoca(tot, X1); s0, s1 = a[1]-a[2], c[1]-c[2]; ip = pol.papel_internacoes.reindex(tot.index).eq("polo"); pe = pop <= 5000
    o.append(dict(conta=q, conf_publicado_max_dif_mi=(a[1]/1e6-pub[f"{q}_de_fora_mi"].reindex(tot.index)).abs().max(), realocado_bi_projeto=a[1].sum()/1e9, realocado_bi_corrigido=c[1].sum()/1e9, soma_abs_mudanca_saldo_mi=(s1-s0).abs().sum()/1e6, maior_mudanca_mi=(s1-s0).abs().max()/1e6, mudam_sinal=int((np.sign(s1) != np.sign(s0)).sum()), mudanca_saldo_ate5mil_rs_hab=((s1-s0)[pe].sum()/pop[pe].sum()), mudanca_gasto_med_abs_pct=100*((s1-s0).abs()/(z.gasto*pop)).median(), p99_pct=100*((s1-s0).abs()/(z.gasto*pop)).quantile(.99)))
salvar(pd.DataFrame(o), "a03_custos")
# polos e percentuais usando margens observadas
loc = M[M.origem == M.destino].groupby("origem")[["internacoes", "media", "alta"]].sum(); q_ = Q.join(loc, rsuffix="_loc").fillna(0); fora = q_.internacoes-q_.internacoes_loc; po = (fora >= 2000) & (fora >= .25*q_.internacoes); pp = pol.papel_internacoes.eq("polo")
salvar(pd.DataFrame([dict(polos_publicados=int(pp.sum()), polos_margem_observada=int(po.sum()), em_comum=int((po & pp.reindex(po.index)).sum()), pct_fora=100*(1-loc.internacoes.sum()/T.internacoes.sum()), pct_fora_alta=100*(1-loc.alta.sum()/T.alta.sum()))]), "a03_polos")
