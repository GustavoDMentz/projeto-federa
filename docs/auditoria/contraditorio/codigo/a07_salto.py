"""A07: salto nos limites com rdrobust (o auditor não conseguiu rodar), limites falsos e Holm por família ampla; A08: teste de densidade."""
from comum import *; import sys, warnings; warnings.filterwarnings("ignore")
from rdrobust import rdrobust
PRE = ["lrenda10", "alfabetizacao_2010", "urbanizacao_2010", "pobreza_dom_2010", "ldens"]; f = pq("fase6/base_fiscal"); f = f[~f.nota_judicial.astype(bool) & (f.i_limite < 8)]; f["l_coefp"] = np.log(f.coef_implicito)
def rd(d, y, c=0., h=None, fuzzy=None, mass="off", cov=True):
    q = d[((d.dist-c).abs() <= .17) & np.isfinite(d[y].astype(float)) & d[PRE].notna().all(axis=1)]; I = np.column_stack([q.dist*(q.limite == x) for x in sorted(q.limite.unique())[1:]]) if q.limite.nunique() > 1 else np.zeros((len(q), 0)); C = np.column_stack([dum(q.uf, q.limite, q.ano)[:, 1:], I, q[PRE].values]); m = ((q.dist-c).abs() <= (h or .03)*.9).values; C = C[:, C[m].std(0) > 1e-9]
    r = rdrobust(q[y].astype(float).values, q.dist.values, c=c, h=h, b=None if h is None else h*1.5, covs=C if cov else None, cluster=q.cod_ibge.values, masspoints=mass, fuzzy=None if fuzzy is None else q[fuzzy].values)
    return dict(convencional=r.coef.iloc[0, 0], corrigido=r.coef.iloc[1, 0], ep_robusto=r.se.iloc[2, 0], p=r.pv.iloc[2, 0], h=r.bws.iloc[0, 0], n=int(sum(r.N_h)))
modo = sys.argv[1]
if modo == "efeitos":
    L = [dict(y=y, tipo="salto", **rd(f, y)) for y in ("l_fpm", "l_rec", "l_desp")] + [dict(y=y, tipo="por 10% de FPM (difuso)", **{k: v*np.log(1.1) if k in ("convencional", "corrigido", "ep_robusto") else v for k, v in rd(f, y, fuzzy="l_coefp").items()}) for y in ("l_rec", "l_desp")]; salvar(pd.DataFrame(L), "a07_salto")
if modo == "massa": salvar(pd.DataFrame([dict(y=y, tipo="ajuste de pontos repetidos", **rd(f, y, mass="adjust")) for y in ("l_rec", "l_desp")]+[dict(y=y, tipo="so 2014-18", **rd(f[f.ano <= 2018], y)) for y in ("l_rec", "l_desp")]), "a07_salto_massa")
if modo == "resto":
    d = pq("fase6/limites_falsos_rdd"); e = pq("fase6/rdd_efeitos"); s = pq("fase6/serra_efeitos"); s = s[s.principal]; fe = pq("fase6/serra_efeito_fixo"); L = [dict(familia="limites falsos (28)", n=len(d), p05=int((d.p_valor < .05).sum()), sobrevivem_holm=int((holm(d.p_valor) < .05).sum()))]
    for n, t in (("salto, fiscal", e[(e.bloco == "fiscal") & (e.variavel != "l_fpm")]), ("dentes, fiscal", s[s.bloco == "fiscal"]), ("mesma cidade, fiscal", fe[fe.bloco == "fiscal"]), ("dentes, social", s[s.bloco == "social"])): L.append(dict(familia=n, n=len(t), p05=int((t.p_valor < .05).sum()), sobrevivem_holm=int((holm(t.p_valor) < .05).sum()), quais=", ".join(t.variavel[holm(t.p_valor) < .05])))
    A = pd.concat([x.assign(met=m) for m, x in (("salto", e[(e.bloco == "fiscal") & (e.variavel != "l_fpm")]), ("dentes", s[s.bloco == "fiscal"]), ("mesma", fe[fe.bloco == "fiscal"]))]); h = holm(A.p_valor) < .05; L.append(dict(familia="tres metodos juntos, fiscal", n=len(A), p05=int((A.p_valor < .05).sum()), sobrevivem_holm=int(h.sum()), quais=", ".join(A.met[h]+":"+A.variavel[h]))); salvar(pd.DataFrame(L), "a07_familias")
    # A08 densidade
    from rddensity import rddensity
    P = pq("fase6/populacoes_referencia"); L15 = LIM[:15]; o = []
    for a in (2007, 2010, 2013, 2015, 2018, 2021, 2022, 2022.5, 2024):
        x = P[P.ano_pop == a]["pop"].astype(float).values[:, None]/(L15+.5); i = np.abs(np.log(x)).argmin(1); x = x[np.arange(len(x)), i]-1; x = x[np.abs(x) < .12]; o.append(dict(ano=a, p_sem_ajuste=rddensity(X=x, c=0, massPoints=False).test["p_jk"], p_com_ajuste=rddensity(X=x, c=0, massPoints=True).test["p_jk"]))
    salvar(pd.DataFrame(o), "a08_densidade")
