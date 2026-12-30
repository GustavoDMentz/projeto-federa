"""A01 (88%), A04 (perímetro de pessoal), A08 (contagens), A10 (coeficiente do TCU), direto das declarações brutas quando possível."""
from comum import *; import re, gzip
p = pq("painel_municipal_anual"); p["cod_ibge"] = p.cod_ibge.astype(int); ex = pq("fase2/declaracoes_anomalas_excluidas")[["cod_ibge", "ano"]].drop_duplicates().astype(int); p = p.merge(ex.assign(ruim=1), on=["cod_ibge", "ano"], how="left"); p = p[p.ruim.isna()]
fat = (p.rec_corrente_bruta_real/p.rec_corrente_bruta)
def raz(num, a=None):
    q = p[p.rec_corrente_bruta.notna() & num.notna()] if a is None else p[(p.ano == a) & p.rec_corrente_bruta.notna() & num.notna()]
    n = (num.loc[q.index]*fat.loc[q.index]).groupby(q.cod_ibge).sum(); return n/q.rec_corrente_bruta_real.groupby(q.cod_ibge).sum()
dir_ = p.rec_transf_uniao+p.rec_transf_estados; L = []
for n, x in (("transferencias correntes, todas (1.7)", p.rec_transf_correntes), ("Uniao + Estados (1.7.1 + 1.7.2)", dir_), ("so Uniao", p.rec_transf_uniao), ("so Estados", p.rec_transf_estados)): r = raz(x); L.append(dict(medida=n, mediana=100*r.median(), n=len(r)))
# Fundeb (1.7.5.1) em 2025, lido da DCA longa
d = pd.read_parquet(R/"interim/siconfi_dca_2025_long.parquet", columns=["cod_ibge", "conta", "coluna", "valor"], filters=[("anexo_key", "==", "receitas"), ("coluna", "==", "Receitas Brutas Realizadas")]); c = d.conta.astype(str); d["cod_ibge"] = d.cod_ibge.astype(int); g = lambda pre: d[c.str.startswith(pre)].groupby("cod_ibge").valor.sum()
r1 = g("1.0.0.0.00.0.0"); X = pd.DataFrame({k: 100*g(v)/r1 for k, v in {"1.7 total": "1.7.0.0.00.0.0", "1.7.1 Uniao": "1.7.1.0.00.0.0", "1.7.2 Estados": "1.7.2.0.00.0.0", "1.7.5 outras instituicoes publicas": "1.7.5.0.00.0.0", "1.7.5.1 Fundeb": "1.7.5.1.00.0.0"}.items()}); X["1.7.1+1.7.2"] = X["1.7.1 Uniao"]+X["1.7.2 Estados"]; X["1.7.1+1.7.2+Fundeb"] = X["1.7.1+1.7.2"]+X["1.7.5.1 Fundeb"]
for k in X: L.append(dict(medida="2025 bruto: "+k, mediana=X[k].median(), n=int(X[k].notna().sum())))
salvar(pd.DataFrame(L), "a01_transferencias")
# A08
P = pq("fase6/populacoes_referencia"); L15 = LIM[:15]; L = []
def cont(pop, w, desl=0, meio=.5): x = np.asarray(pop, float)[:, None]/((L15+meio)*(1+desl)); i = np.abs(np.log(x)).argmin(1); e = x[np.arange(len(x)), i]-1; return int(((e <= 0) & (e >= -w)).sum()), int(((e > 0) & (e <= w)).sum())
for a, g_ in P.groupby("ano_pop"): L.append(dict(ano=a, **{f"{k}_{int(1000*w)}": v for w in (.005, .01, .02) for k, v in zip(("ab", "ac"), cont(g_["pop"], w))}))
z = P[P.ano_pop == 2022.5]["pop"]; L += [dict(ano=f"2022 deslocado {s:+.0%}", ab_20=cont(z, .02, s)[0], ac_20=cont(z, .02, s)[1]) for s in (-.05, .05)]; salvar(pd.DataFrame(L), "a08_contagens")
# A10: coeficiente final do TCU, exercício 2025, lido da DN 213/2024
L = []
for l in open(B/"fontes/tcu_dn213.txt", encoding="utf8"):
    m = re.match(r"\s*\d+:?\s+(\d{6})\s+([A-Z]{2})\s+(.+?)\s{2,}(.*)$", l)
    if m:
        v = [float(x.replace(".", "").replace(",", ".")) for x in re.findall(r"\d[\d.]*,?\d*", m[4].replace("%", ""))]
        if len(v) == 11: L.append((int(m[1]), m[2], m[3], v[1], v[2], v[9], v[10]))
t = pd.DataFrame(L, columns=["cod6", "uf", "nome", "pop_tcu", "faixa_tcu", "coef_final", "part"]).drop_duplicates("cod6"); b = pq("fase7/base_fase7"); b["cod6"] = b.cod_ibge//10; m = b[~b.capital & (b.tcu_coef_regra < 3.8)].merge(t, on="cod6"); m["rz"] = m.tcu_coef_implicito/m.coef_final; m["rel"] = m.rz/m.groupby("uf_x").rz.transform("median")-1
salvar(pd.DataFrame([dict(no_anexo=len(t), casados=len(m), sem_par=int((~b[~b.capital & (b.tcu_coef_regra < 3.8)].cod6.isin(t.cod6)).sum()), pop_igual=(m.tcu_pop == m.pop_tcu).mean()*100, faixa_igual=(m.tcu_coef_regra-m.faixa_tcu).abs().lt(1e-6).mean()*100, dif_bruta_med_pct=100*(m.rz-1).abs().median(), dif_bruta_max_pct=100*(m.rz-1).abs().max(), dif_apos_escala_UF_med_pct=100*m.rel.abs().median(), dif_apos_UF_acima1pct=int((m.rel.abs() > .01).sum()))]), "a10_tcu")
z = m[m.rel.abs() > .01]; salvar(z.uf_x.value_counts().reset_index(), "a10_divergentes_por_uf"); salvar(z[["cod_ibge", "municipio", "uf_x", "tcu_pop", "pop_tcu", "tcu_coef_implicito", "coef_final", "rel"]], "a10_divergentes")
