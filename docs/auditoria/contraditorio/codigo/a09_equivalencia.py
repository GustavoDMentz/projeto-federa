"""A09: efeito acumulado no IPS e serviços; equivalência (dois testes unilaterais), efeito mínimo detectável; faixas dos rankings."""
from comum import *; from scipy.stats import norm
u = np.log(1.1); PRE = ["lrenda10", "alfabetizacao_2010", "urbanizacao_2010", "pobreza_dom_2010", "ldens"]
k = pq("fase6/coeficientes_2008_2025"); k = k[k.ano.between(2014, 2022) & (k.coef_regra < 3.8) & ~k.nota_judicial.astype(bool)]; k = k.assign(z=dente(k["pop"]), t=np.log(k.coef_implicito), lp=np.log(k["pop"])); m = k.groupby("cod_ibge")[["z", "t", "lp"]].mean(); m["uf"] = k.groupby("cod_ibge").uf.first(); m = m[k.groupby("cod_ibge").size() == 9]; s = pq("fase6/base_social").drop_duplicates("cod_ibge").set_index("cod_ibge"); Y = ["ips", "ips_restrito", "servicos", "serv_saude", "serv_educacao", "mort_inf", "alfabetizacao_2022", "lixo_coletado_2022"]; q = m.join(s[Y+PRE], how="inner"); q = q[q.lp.between(np.log(8490), np.log(61128)) & q[PRE].notna().all(axis=1)]; L = []
for y in Y:
    for gl in ((4, 6, 10) if y == "ips" else (6,)):
        r = q[q[y].notna()]; W = np.column_stack([dum(r.uf), spl(r.lp, gl), ((r[PRE]-r[PRE].mean())/r[PRE].std()).values]); b, e, F = iv(r[y].values.astype(float), r.t.values, r.z.values, W, r.index.values); b, e = b*u, e*u; sd = r[y].std()
        L.append(dict(y=y, gl=gl, ef=b, ep=e, ic_inf=b-1.96*e, ic_sup=b+1.96*e, p=2*(1-norm.cdf(abs(b/e))), dp=sd, menor_margem_equivalencia=abs(b)+1.645*e, margem_em_dp=(abs(b)+1.645*e)/sd, efeito_detectavel_80=2.8*e, detectavel_em_dp=2.8*e/sd, n=len(r), F=F))
salvar(pd.DataFrame(L), "a09_social")
f = pq("fase6/serra_efeito_fixo").set_index("variavel"); x = f.loc["pct_admleg"]; salvar(pd.DataFrame([dict(medida="fatia adm+leg (p.p. por 10% de FPM)", ef=x.efeito_10pct, ep=x.ep, menor_margem_equivalencia=abs(x.efeito_10pct)+1.645*x.ep, media=x.media, margem_em_pct_da_media=100*(abs(x.efeito_10pct)+1.645*x.ep)/x.media)]), "a09_admleg")
o = []
for i in range(1, 6): t = pq(f"fase5/ranking_{i}_nacional"); n = len(t); o.append(dict(ranking=i, n=n, largura_mediana_pct=100*((t.pos_sup-t.pos_inf)/n).median(), posicao_fora_do_proprio_intervalo=int(((t.posicao < t.pos_inf) | (t.posicao > t.pos_sup)).sum())))
salvar(pd.DataFrame(o), "a09_rankings")
