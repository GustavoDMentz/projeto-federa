"""Fase V: fichas do top 20, cidades parecidas, porte e Estados."""
from __future__ import annotations
import numpy as np
import pandas as pd
from . import fase5_dados as D, fase5_rankings as K
from .fase3_modelos import FXN

PAR = ["lpop", "ldens", "urb22", "lrenda22", "pobreza22", "idosos22", "jovens22", "lpib", "alfabetizacao_2010", "lcap"]
KV = 15


def contribuicoes(S, cods, n=4):
    """Pontos de IPS que cada indicador dá ou tira da cidade em relação ao valor mediano do país."""
    m = np.median(S.U0, axis=0); L = []; ix = {c: i for i, c in enumerate(S.b.cod_ibge)}
    for c in cods:
        q = (S.U0[ix[c]] - m) * S.W / 12; o = np.argsort(-q)
        for sinal, js in (("puxa para cima", o[:n]), ("puxa para baixo", o[::-1][:n])): L += [dict(cod_ibge=c, municipio=S.b.municipio[ix[c]], uf=S.b.uf[ix[c]], efeito=sinal, indicador=S.dic.indicador[j], pontos=q[j], valor=float(S.b[S.col[S.dic.coluna_exportacao[j]]][ix[c]]), mediana_pais=float(S.b[S.col[S.dic.coluna_exportacao[j]]].median())) for j in js]
    return pd.DataFrame(L)


def componentes(S, cods):
    x = S.b.set_index("cod_ibge").loc[cods]; r = pd.DataFrame({k: x[D.TOT + k] for k in S.comps}); p = pd.DataFrame({k + "_pos": S.b[D.TOT + k].rank(ascending=False, method="min").set_axis(S.b.cod_ibge).loc[cods].astype(int) for k in S.comps}); return pd.concat([x[["municipio", "uf"]], r, p], axis=1).reset_index()


def parecidas(d, M, c):
    """As 15 cidades mais parecidas em população, densidade, urbanização, renda, pobreza, idade, PIB, alfabetização de 2010 e capacidade fiscal.
    O IPS não entra na escolha. População entre 1/3 e 3 vezes a da cidade, quando há 15 assim."""
    a = d[d.ips.notna() & d.capacidade.notna()].assign(lpib=np.log(d.pib_pc_m), lcap=np.log(d.capacidade)).dropna(subset=PAR).reset_index(drop=True); X = a[PAR].values; Z = (X - X.mean(0)) @ np.linalg.cholesky(np.linalg.inv(np.cov(X.T))); lp = a.lpop.values; n = len(a); V = np.empty((n, KV), int); dist = np.empty(n)
    for i in range(n):
        q = np.sqrt(((Z - Z[i]) ** 2).sum(1)); q[i] = np.inf; f = np.abs(lp - lp[i]) > np.log(3); r = np.where(f, q + 100 * ((~f).sum() - 1 >= KV), q); V[i] = np.argsort(r)[:KV]; dist[i] = q[V[i]].mean()
    ix = {k: i for i, k in enumerate(c["r1"])}; Y = M["r1"][:400][:, [ix[k] for k in a.cod_ibge]]; y = a.ips.values; rng = np.random.default_rng([D.SEM, 9]); G = np.empty((len(Y), n), "f4")
    for b in range(len(Y)): s = rng.integers(0, KV, KV); G[b] = Y[b] - Y[b][V[:, s]].mean(1)
    lo, hi = np.quantile(G, [.025, .975], axis=0); t = a[["cod_ibge", "municipio", "uf", "faixa", "ips", "capacidade", "gasto"]].copy(); t["ips_parecidas"] = y[V].mean(1); t["diferenca"] = y - t.ips_parecidas; t["ic_inf"], t["ic_sup"] = lo, hi; t["melhor_que"] = (y[:, None] > y[V]).sum(1); t["de"] = KV
    t["sem_sobreposicao_diferenca"] = a.ips_restrito - a.ips_restrito.values[V].mean(1); t["gasto_parecidas"] = np.nanmean(a.gasto.values[V], axis=1); t["capacidade_parecidas"] = a.capacidade.values[V].mean(1); t["distancia_media"] = dist; t["comparacao_fraca"] = dist > np.quantile(dist, .95); t["situacao"] = np.select([t.ic_inf > 0, t.ic_sup < 0], ["acima das parecidas", "abaixo das parecidas"], "sem diferença clara")
    t["parecidas"] = ["; ".join(f"{a.municipio[j]}/{a.uf[j]}" for j in v) for v in V]; return t


def porte(d, R, c):
    """Presença de cada porte no quinto superior e entre as 100 primeiras, com o intervalo dos sorteios."""
    fx = d.set_index("cod_ibge").faixa; L = []
    for k in ("r1", "r2", "r3", "r3_condicoes", "dea", "sfa", "r5"):
        cod, Q, P = R[k]; f = fx.loc[cod].values; n = len(cod)
        for g in FXN:
            m = f == g; a, h = (Q[:, m] <= .2 * n).mean(1) * 100, (Q[:, m] <= 100).sum(1); L.append(dict(ranking=k, porte=g, municipios=int(m.sum()), pct_no_quinto_superior=100 * (P[m] <= .2 * n).mean(), ic_inf=np.quantile(a, .025), ic_sup=np.quantile(a, .975), no_top100=int((P[m] <= 100).sum()), no_top100_inf=int(np.quantile(h, .025)), no_top100_sup=int(np.quantile(h, .975)), percentil_mediano=100 * (1 - (np.median(P[m]) - .5) / n)))
    return pd.DataFrame(L)


def extremos(S, M):
    """Quanto a nota de cada porte oscila só pelo acaso dos eventos contados."""
    dp = (M["r1_acaso"] - S.ips).std(0); m = np.median(M["r1_acaso"], 0) - S.ips; f = K.faixas(S.b).astype(str); q = pd.DataFrame(dict(porte=f, dp=dp, desvio=m, zero=(S.b[[S.col[k] for k in ("Homicídios", "Assassinatos de Jovens", "Assassinatos de Mulheres")]] == 0).all(axis=1) * 100.)); return q.groupby("porte").agg(municipios=("dp", "size"), oscilacao_pontos=("dp", "median"), sem_homicidio_em_5_anos_pct=("zero", "mean")).reindex(FXN).reset_index()


def estados(d, T, R1):
    x = d.set_index("cod_ibge"); L = []
    for u, g in x.groupby("uf"):
        r = dict(uf=u, municipios=len(g))
        for k in ("r1", "r3", "r5"): t = T[k]; q = t[t.uf == u]; n = len(t); r[f"{k}_no_quinto_superior_pct"] = 100 * (q.posicao <= .2 * n).mean() if len(q) else np.nan
        t = T["r3"]; q = t[(t.uf == u) & t.posicao_com_condicoes.notna()]; r["r3_condicoes_no_quinto_superior_pct"] = 100 * (q.posicao_com_condicoes <= .2 * 5563).mean() if len(q) else np.nan
        t = T["r1"]; q = t[t.uf == u]; r["primeira_no_ips"] = q.sort_values("posicao").municipio.iloc[0]; r["candidatas_a_primeira"] = int((q.pos_uf_inf <= 1).sum()) if len(q) >= 5 else np.nan; r["largura_mediana_no_estado"] = float((q.pos_uf_sup - q.pos_uf_inf).median()) if len(q) >= 5 else np.nan; r["com_posicao_definida_pct"] = 100 * (q.faixa_posicao_uf != "sem posição definida").mean() if len(q) >= 5 else np.nan; L.append(r)
    return pd.DataFrame(L)


def duelos(M, c, cods, nomes):
    L = []
    for k in ("r1", "r2", "r3", "r3_amb", "r5"):
        ix = {q: i for i, q in enumerate(c[k.split("_")[0]])}
        for i, a in enumerate(cods):
            for b in cods[i + 1:]:
                if a in ix and b in ix: v = M[k][:, ix[a]] - M[k][:, ix[b]]; L.append(dict(ranking={"r3_amb": "r3_condicoes"}.get(k, k), cidade_a=nomes[a], cidade_b=nomes[b], prob_a_acima_de_b=float((v > 0).mean())))
    return pd.DataFrame(L)


def rodar(M, c):
    d = D.ler("base_rankings"); S = D.Sorteio(D.base1()); T = {f"r{i}": D.ler(f"ranking_{i}_nacional") for i in range(1, 6)}; E = {k: D.ler(f"ranking_{k[1]}_estadual").set_index("cod_ibge") for k in T}
    for k, t in T.items():
        for q in ("pos_uf", "pos_uf_inf", "pos_uf_sup", "faixa_posicao_uf"): t[q] = t.cod_ibge.map(E[k][q])
    t1 = T["r1"].sort_values(["posicao", "municipio"]); top = t1[t1.posicao <= 20].cod_ibge.tolist(); foco = top + [4314902]; q = D.ler("quadro_municipios").set_index("cod_ibge")
    pos = lambda k, col="posicao": T[k].set_index("cod_ibge")[col]; ok = np.isfinite(M["r3_amb"]).all(0) & T["r3"].set_index("cod_ibge").posicao_com_condicoes.reindex(c["r3"]).notna().values; ran = lambda A: np.stack([K.rankdata(-v, method="min") for v in A]).astype("f4")
    R = {k: (c[k], ran(M[k]), pos(k).loc[c[k]].values) for k in ("r1", "r2", "r3", "r5")}; R["r3_condicoes"] = (c["r3"][ok], ran(M["r3_amb"][:, ok]), pos("r3", "posicao_com_condicoes").loc[c["r3"][ok]].values); R["dea"], R["sfa"] = [(c["r4"], ran(M[s]), pos("r4", "posicao_" + s).loc[c["r4"]].values) for s in ("dea", "sfa")]
    D.salvar(porte(d, R, c), "porte_nos_rankings"); D.salvar(extremos(S, M), "oscilacao_por_porte"); P = D.salvar(parecidas(d, M, c), "cidades_parecidas").set_index("cod_ibge"); D.salvar(estados(d, T, R["r1"]), "resumo_estados"); D.salvar(contribuicoes(S, foco), "top20_indicadores"); D.salvar(componentes(S, foco), "top20_componentes")
    b = d.set_index("cod_ibge"); f = q.loc[foco].copy(); same = b.groupby("faixa").ips.rank(ascending=False, method="min"); f["pos_no_porte"], f["cidades_do_porte"] = same.loc[foco], b.groupby("faixa").ips.transform("count").loc[foco]
    for x in ("ips_restrito", "gasto", "pib_pc_m", "renda_mediana_2022", "pobreza22", "dim_necessidades", "dim_fundamentos", "dim_oportunidades", "pct_de_fora", "tributos_potencial"): f[x] = b[x].loc[foco]
    f["posicao_sem_sobreposicao"] = pos("r1", "posicao_sem_sobreposicao"); f["prob_top20"] = pos("r1", "prob_top20"); f["prob_top100"] = pos("r1", "prob_top100")
    for x in ("pos_inf_acaso", "pos_sup_acaso", "pos_inf_pesos", "pos_sup_pesos"): f[x] = pos("r1", x)
    for x in ("posicao_com_condicoes", "pos_inf_com_condicoes", "pos_sup_com_condicoes"): f["r3_" + x] = pos("r3", x)
    for x in ("posicao_dea", "pos_inf_dea", "pos_sup_dea", "posicao_sfa", "pos_inf_sfa", "pos_sup_sfa"): f["r4_" + x] = pos("r4", x)
    for x in ("ips_parecidas", "diferenca", "ic_inf", "ic_sup", "melhor_que", "de", "situacao", "comparacao_fraca", "sem_sobreposicao_diferenca", "gasto_parecidas", "capacidade_parecidas", "parecidas"): f["par_" + x] = P[x]
    for x in ("pos_uf_inf", "pos_uf_sup"): f["r1_" + x] = pos("r1", x)
    ev = S.dic.indicador.isin(["Homicídios", "Assassinatos de Jovens", "Assassinatos de Mulheres", "Violência Contra Mulheres", "Violência Contra Negros"]).values; ix = {k: i for i, k in enumerate(S.b.cod_ibge)}; f["pontos_violencia"] = [((S.U0[ix[k]] - np.median(S.U0, 0)) * S.W / 12)[ev].sum() for k in foco]
    for x in ("renda_mediana_2022", "pobreza22"): f[x + "_pais"] = b[x].median()
    pr = d.papel_regional.eq("presta serviços à região"); a, z = (d.cod_ibge.map(pos(k)) for k in ("r3", "r5")); D.salvar(pd.DataFrame([dict(grupo=n, cidades=int((q & a.notna()).sum()), troca_mediana=float((a - z)[q].abs().median()), sobe_pct=100 * float(((a - z)[q] > 0).mean()), sobe_mais_de_100=int(((a - z)[q] > 100).sum())) for n, q in (("prestam serviços à região", pr), ("dependem da região", d.papel_regional.eq("depende da região")), ("situação mista", d.papel_regional.eq("situação mista")))]), "efeito_uso_regional")
    D.salvar(f.reset_index(), "fichas_top20"); al = d[d.municipio.isin(["Alto Alegre", "Presidente Lucena", "Curitiba", "Porto Alegre"])].merge(t1[["cod_ibge", "posicao"]], on="cod_ibge"); D.salvar(al[["cod_ibge", "municipio", "uf", "pop_censo2022", "ips", "posicao"]], "conferencia_nomes")
    D.salvar(K.folga_dos_pesos(S), "folga_dos_pesos"); quatro = list(K.FOCO.values()); D.salvar(duelos(M, c, quatro, b.municipio.to_dict()), "comparacao_direta_quatro_cidades")
