"""Fase VI: etapas de análise. Cada função lê as bases de processed/fase6 e grava tabelas lá."""
from __future__ import annotations
import re
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import pandas as pd
from scipy.stats import binomtest
from rddensity import rddensity
from . import fpm, fase6_dados as D, fase6_rdd as R

FISCAIS = ["l_rec", "l_propria", "l_transf_outras", "l_desp", "l_admleg", "l_adm", "l_leg", "l_saude", "l_educ", "l_urbano", "l_pessoal", "l_invest", "pct_admleg", "pct_saude", "pct_educ", "pct_urbano", "pct_invest", "pct_pessoal"]
ANUAIS = ["l_adm", "l_pib", "mort_inf", "prenatal"]
COV = {"lrenda10": "Renda mediana de 2010 (log)", "alfabetizacao_2010": "Alfabetização em 2010", "urbanizacao_2010": "Urbanização em 2010", "pobreza_dom_2010": "Pobreza em 2010", "agua_rede_2010": "Água da rede em 2010",
       "esgoto_2010": "Esgoto em 2010", "ldens": "Densidade em 2010 (log)", "larea": "Área (log)", "lon": "Longitude", "lat": "Latitude"}
REAIS = ["rec_pc", "propria_pc", "transf_outras_pc", "rec_capital_pc", "desp_pc", "admleg_pc", "saude_pc", "educ_pc", "urbano_pc", "assist_pc", "prev_pc", "outras_pc", "pessoal_pc", "invest_pc", "custeio_pc"]
ANOS_LIMPOS = [2009, 2010, *range(2014, 2022)]           # exercícios com população sem acúmulo e PIB municipal publicado
N_LIM = 8                                               # principal: oito primeiros limites (até 50.940), onde o FPM pesa mais


def amostra(d, n=N_LIM): return d[(d.i_limite < n) & ~d.nota_judicial.astype(bool)]


def _rd(a): d, y, kw, extra = a; return dict(variavel=y, **extra, **R.rd(d, y, **kw))


def lote(tarefas, n=4):
    with ProcessPoolExecutor(n) as e: return pd.DataFrame(list(e.map(_rd, tarefas, chunksize=2)))


# ------------------------------------------------------------ 1. população
def populacao():
    P = D.ler("populacoes_referencia"); L = []
    fases = {2006: "FPM de 2007", 2022.: "prévia, não usada no ano todo", 2022.5: "FPM de 2024"}
    for a, g in P.groupby("ano_pop"):
        lim, dist, i = D.limite_proximo(g["pop"]); g = g.assign(dist=dist, i=i); r = dict(ano_pop=a, fonte=g.fonte.iloc[0], exercicio=fases.get(a, f"FPM de {int(a) + 1}"), municipios=len(g))
        for w in (1, 2, 3): n0, n1 = int(((g.dist <= 0) & (g.dist >= -w / 100)).sum()), int(((g.dist > 0) & (g.dist <= w / 100)).sum()); r.update({f"abaixo_{w}pct": n0, f"acima_{w}pct": n1, f"p_binomial_{w}pct": binomtest(n1, n0 + n1).pvalue})
        t = rddensity(X=g.dist[g.dist.abs() < .12].values, c=0, massPoints=False); r.update(p_densidade=float(t.test["p_jk"])); L.append(r)
    t = pd.DataFrame(L); t["razao_2pct"] = t.acima_2pct / t.abaixo_2pct; D.salvar(t, "densidade_por_ano")
    T = []
    for f in np.round(np.arange(.90, 1.101, .02), 2):                              # limites falsos nas três contagens e nas estimativas
        for nome, anos in (("contagens (2007, 2010 e 2022)", [2007, 2010, 2022.5]), ("estimativas (2013 a 2021)", list(range(2013, 2022)))):
            g = P[P.ano_pop.isin(anos)]; _, x, _ = D.limite_proximo(g["pop"] / f); n0, n1 = int(((x <= 0) & (x >= -.02)).sum()), int(((x > 0) & (x <= .02)).sum()); T.append(dict(deslocamento_pct=100 * (f - 1), grupo=nome, abaixo=n0, acima=n1, razao=n1 / n0))
    D.salvar(pd.DataFrame(T), "densidade_limites_falsos")
    # prévia de dezembro de 2022 contra o resultado final de junho de 2023
    w = P.pivot_table(index="cod_ibge", columns="ano_pop", values="pop"); z = w[[2022., 2022.5]].dropna().set_axis(["previa", "final"], axis=1); z["limite"], z["dist_previa"], _ = D.limite_proximo(z.previa); _, z["dist_final"], _ = D.limite_proximo(z.final)
    z["variacao_pct"] = 100 * (z.final / z.previa - 1); z["muda"] = np.sign(fpm.coeficiente(z.final) - fpm.coeficiente(z.previa)); D.salvar(z.reset_index(), "previa_final_municipios")
    cortes = [-.10, -.05, -.03, -.02, -.01, 0, .01, .02, .03, .05, .10]; nomes = ["10 a 5% abaixo", "5 a 3% abaixo", "3 a 2% abaixo", "2 a 1% abaixo", "até 1% abaixo", "até 1% acima", "1 a 2% acima", "2 a 3% acima", "3 a 5% acima", "5 a 10% acima"]
    g = z.assign(posicao=pd.cut(z.dist_previa, cortes, labels=nomes)).groupby("posicao", observed=True); q = pd.DataFrame(dict(municipios=g.size(), variacao_mediana_pct=g.variacao_pct.median(), cresceram_pct=100 * g.variacao_pct.apply(lambda s: (s > 0).mean()), subiram_de_faixa=g.muda.apply(lambda s: (s > 0).sum()), cairam_de_faixa=g.muda.apply(lambda s: (s < 0).sum()))).reset_index()
    q["subiram_pct"], q["cairam_pct"] = 100 * q.subiram_de_faixa / q.municipios, 100 * q.cairam_de_faixa / q.municipios; D.salvar(q, "previa_final_resumo")


# ------------------------------------------------------------ 2. transição e primeiro estágio
def transicao():
    k = D.ler("coeficientes_2008_2025"); k = k[(k.coef_regra < 3.8)]; L = []
    for a, g in k.groupby("ano"):
        q = g[g.dist.abs() <= .05]; b, c = q[q.acima == 0], q[q.acima == 1]; m = amostra(g).assign(l_coef=lambda x: np.log(x.coef_implicito)); r = R.rd(m, "l_coef", pre=None, h=.05); s = R.rd(m.assign(l_regra=np.log(m.coef_regra)), "l_regra", pre=None, h=.05)
        L.append(dict(ano=a, municipios=len(g), igual_regra_pct=100 * (g.situacao == "igual").mean(), acima_regra=int((g.situacao == "acima").sum()), perto_abaixo=len(b), protegidos_abaixo_pct=100 * (b.situacao == "acima").mean(), perto_acima=len(c), protegidos_acima_pct=100 * (c.situacao == "acima").mean(), com_nota_judicial=int(g.nota_judicial.sum()),
                      salto_lei_pct=100 * (np.exp(s["efeito"]) - 1), salto_pago_pct=100 * (np.exp(r["efeito_corrigido"]) - 1), ic_inf=100 * (np.exp(r["ic_inf"]) - 1), ic_sup=100 * (np.exp(r["ic_sup"]) - 1)))
    D.salvar(pd.DataFrame(L), "regras_transicao")
    # persistência: quem está logo acima num ano continua recebendo mais depois?
    v = k.assign(l=np.log(k.coef_implicito)).pivot_table(index="cod_ibge", columns="ano", values="l"); m0 = amostra(k[k.ano.between(2014, 2019)]); T = []
    for j in range(0, 7):
        x = m0.assign(y=[v.at[c, a + j] if (a + j) in v.columns and a + j <= 2022 and c in v.index else np.nan for c, a in zip(m0.cod_ibge, m0.ano)]); r = R.rd(x[x.y.notna()], "y", pre=None, h=.05); T.append(dict(anos_depois=j, **r))
    D.salvar(pd.DataFrame(T), "persistencia_do_salto")


# ------------------------------------------------------------ 3. covariáveis
def covariaveis():
    f, s, a = amostra(D.ler("base_fiscal")), amostra(D.ler("base_social")), amostra(D.ler("base_anual")); P = D.ler("populacoes_referencia"); c = D.contexto(D.carregar()[0]); c = c.assign(cod_ibge=c.cod_ibge.astype(int)); T = []
    base = {"Contas, FPM de 2014 a 2022": f, "Social, FPM de 2014 a 2019": s}; uf = D.ler("coeficientes_2008_2025")[["cod_ibge", "uf"]].drop_duplicates()
    for nome, ano in (("Censo 2010", 2010), ("Censo 2022", 2022.5)):
        g = P[P.ano_pop == ano][["cod_ibge", "pop"]].merge(uf, on="cod_ibge").merge(c, on="cod_ibge"); g["limite"], g["dist"], g["i_limite"] = D.limite_proximo(g["pop"]); g["ano"] = 0; base[nome + " (com acúmulo)"] = g[g.i_limite < N_LIM]
    for n, d in base.items(): T += [(d, y, dict(pre=None), dict(amostra=n)) for y in COV]
    t = lote(T); t["nome"] = t.variavel.map(COV); t["p_holm"] = t.groupby("amostra").p_valor.transform(R.holm); D.salvar(t, "continuidade_covariaveis")
    # o mesmo para o desenho complementar
    x = R.serra(_serra(D.ler("base_fiscal")), [y for y in COV], pre=None, painel=True).assign(amostra="fiscal, 2014 a 2022"); y = R.serra(corte_social(), [y for y in COV], pre=None).assign(amostra="social, 2014 a 2022")
    z = pd.concat([x, y]); z["nome"] = z.variavel.map(COV); z["p_holm"] = z.groupby("amostra").p_valor.transform(R.holm); D.salvar(z, "serra_covariaveis")


def _serra(d):
    d = d[~d.nota_judicial.astype(bool)].copy(); d["z"], d["t"], d["lp"] = R.dente(d["pop"]), np.log(d.coef_implicito), np.log(d["pop"]); d["cota_real"] = d.cota_unitaria_uf * d.ano.map(D.serie_ipca()); d["zr"] = (fpm.coeficiente(d["pop"]) - fpm.coeficiente_continuo(d["pop"])) * d.cota_real / d["pop"]; return d


def corte_social(fator=1.):
    s = D.ler("base_social").drop_duplicates("cod_ibge"); return R.acumular(D.ler("coeficientes_2008_2025"), range(2014, 2023), fator=fator).merge(s.drop(columns=["uf", "ano", "pop", "limite", "dist", "i_limite", "acima", "nota_judicial", "coef_regra", "coef_implicito"]), on="cod_ibge")


# ------------------------------------------------------------ 4. efeitos
def nomes(v): return D.SOCIAIS.get(v) or {"l_adm_vab": "Produção da administração pública (PIB)", "l_pib": "PIB por habitante", "l_fpm": "FPM", "l_exposicao": "FPM acumulado de 2014 a 2022"}.get(v) or D.NOMES.get(re.sub(r"^(l|pct)_|_pc$", "", v), v)


def efeitos():
    f, s, a = amostra(D.ler("base_fiscal")), amostra(D.ler("base_social")), amostra(D.ler("base_anual")); a = a[a.ano.isin(ANOS_LIMPOS)].rename(columns={"l_adm": "l_adm_vab"})
    T = [(f, y, {}, dict(bloco="fiscal")) for y in ["l_fpm"] + FISCAIS] + [(s, y, {}, dict(bloco="social")) for y in ["l_exposicao"] + list(D.SOCIAIS)] + [(a, y, {}, dict(bloco="anual")) for y in ["l_fpm", "l_adm_vab", "l_pib", "mort_inf", "prenatal"]]
    t = lote(T); t["nome"] = t.variavel.map(nomes); m = ~t.variavel.isin(["l_fpm", "l_exposicao"]); t.loc[m, "p_holm"] = t[m].groupby("bloco").p_valor.transform(R.holm); D.salvar(t, "rdd_efeitos")
    D.salvar(pd.concat([R.reais_por_real(f, REAIS, h) for h in (.03, .05, .08, .12)]).assign(nome=lambda x: x.variavel.map(nomes)), "rdd_reais_por_real")


def _serra_t(a): d, ys, kw, extra = a; return R.serra(d, ys, **kw).assign(**extra)


def dentes():
    f, a, m = _serra(D.ler("base_fiscal")), _serra(D.ler("base_anual")).rename(columns={"l_adm": "l_adm_vab"}), corte_social(); a = a[a.ano.isin(ANOS_LIMPOS)]; an = ["l_adm_vab", "l_pib", "mort_inf", "prenatal"]; L = []
    for gl in (4, 6, 10):
        for pre, r1 in ((R.PRE, "com condições de 2010"), (None, "sem condições de 2010")):
            for fx, r2 in (((8490, 61128), "8,5 a 61 mil"), ((8490, 142632), "8,5 a 143 mil"), ((8490, 23772), "8,5 a 24 mil")):
                if gl != 6 and (pre is None or r2 != "8,5 a 61 mil"): continue
                k = dict(gl=gl, pre=pre, faixa=fx); L += [(d, y, dict(k, painel=t), dict(bloco=b, curva=gl, condicoes=r1, faixa=r2)) for b, d, ys, t in (("fiscal", f, FISCAIS, True), ("anual", a, an, True), ("social", m, list(D.SOCIAIS), False)) for y in np.array_split(ys, 3 if t else 1)]
    sem = f[~f.limite.isin([10188, 30564, 50940])]; ms = m[~_perto(m)]
    x = dict(curva=6, condicoes="com condições de 2010", faixa="sem 10.188, 30.564 e 50.940"); L += [(sem, FISCAIS, dict(painel=True), dict(x, bloco="fiscal")), (ms, list(D.SOCIAIS), {}, dict(x, bloco="social"))]
    with ProcessPoolExecutor(4) as e: L = list(e.map(_serra_t, L))
    t = pd.concat(L); t["nome"] = t.variavel.map(nomes); t["principal"] = (t.curva == 6) & (t.condicoes == "com condições de 2010") & (t.faixa == "8,5 a 61 mil"); t["p_holm"] = np.nan; q = t.principal; t.loc[q, "p_holm"] = t[q].groupby("bloco").p_valor.transform(R.holm); t["menor_efeito_detectavel"] = 2.8 * t.ep; D.salvar(t, "serra_efeitos")
    e = pd.concat([R.serra_efeito_fixo(f, FISCAIS).assign(bloco="fiscal"), R.serra_efeito_fixo(a, an).assign(bloco="anual")]); e["nome"] = e.variavel.map(nomes); D.salvar(e, "serra_efeito_fixo")
    D.salvar(pd.concat([R.serra_reais(f, REAIS, gl, faixa=fx).assign(curva=gl, faixa=n) for gl, fx, n in ((4, (8490, 61128), "8,5 a 61 mil"), (6, (8490, 61128), "8,5 a 61 mil"), (10, (8490, 61128), "8,5 a 61 mil"), (6, (8490, 16980), "8,5 a 17 mil"), (6, (16980, 61128), "17 a 61 mil"))]).assign(nome=lambda x: x.variavel.map(nomes)), "serra_reais_por_real")


def anual_limpo():
    """Repete a checagem ano a ano sem os exercícios de 2009 e 2010, cuja população ainda carrega o acúmulo da Contagem de 2007 um pouco acima dos limites."""
    a = _serra(D.ler("base_anual")).rename(columns={"l_adm": "l_adm_vab"}); a = a[a.ano.isin(ANOS_LIMPOS) & (a.ano >= 2014)]
    t = R.serra(a, ["l_adm_vab", "l_pib", "mort_inf", "prenatal"], painel=True); t["nome"] = t.variavel.map(nomes); D.salvar(t, "serra_anual_sem_2009_2010")


def _perto(m):
    L, _, _ = D.limite_proximo(np.exp(m.lp)); return pd.Series(np.isin(L, [10188, 30564, 50940]), index=m.index)


# ------------------------------------------------------------ 5. robustez
PRINC = ["l_fpm", "l_rec", "l_desp", "l_admleg", "l_pessoal", "l_invest", "pct_admleg"]; PSOC = ["ips", "ips_restrito", "servicos", "mort_inf", "lixo_coletado_2022"]


def robustez():
    f, s = D.ler("base_fiscal"), D.ler("base_social"); T = []; ef = D.ler("rdd_efeitos").set_index(["bloco", "variavel"]).janela
    for b, d0, ys in (("fiscal", f, PRINC), ("social", s, ["l_exposicao"] + PSOC)):
        d = amostra(d0)
        for y in ys:
            h = float(ef[(b, y)]); add = lambda r, x=d, **k: T.append((x, y, k, dict(bloco=b, teste=r)))
            for m in (.5, .75, 1.25, 1.5, 2): add(f"janela x {str(m).replace('.', ',')}", h=h * m)
            add("curva quadrática", p=2); add("peso uniforme", kernel="uni"); add("sem ajuste por condições", pre=None); add("sem nenhum ajuste", cov=False)
            for r in (.0025, .005, .01): add(f"sem quem está a {str(100 * r).replace('.', ',').replace(',0', '')}% do limite", rosca=r)
            add("três primeiros limites", amostra(d0, 3)); add("quinze limites", amostra(d0, 15)); add("sem 10.188, 30.564 e 50.940", d[~d.limite.isin([10188, 30564, 50940])]); add("sem cidades com proteção", d[(d.situacao != "acima")] if "situacao" in d else d[(d.coef_implicito / d.coef_regra < 1.01)])
    t = lote(T); t["nome"] = t.variavel.map(nomes); D.salvar(t, "robustez_rdd")


def limites_falsos():
    f, s = amostra(D.ler("base_fiscal"), 15), amostra(D.ler("base_social"), 15); T = []
    for b, d, ys in (("fiscal", f, ["l_fpm", "l_rec", "l_desp", "l_admleg", "l_invest"]), ("social", s, ["ips", "servicos"])):
        for y in ys:                                                             # de cada lado do limite verdadeiro, sem atravessá-lo
            for c in (-.06, -.045, .045, .06): x = d[(d.dist > 0) == (c > 0)]; T.append((x[x.i_limite < N_LIM], y, dict(c=c, h=.03), dict(bloco=b, limite_falso_pct=100 * c)))
    t = lote(T); t["nome"] = t.variavel.map(nomes); D.salvar(t, "limites_falsos_rdd")
    x, L = _serra(D.ler("base_fiscal")), []                                       # dentes de serra com todos os limites deslocados: forma reduzida
    for fa in np.exp(np.linspace(-.12, .12, 25)):
        q = x.assign(z=R.dente(x["pop"], fa)); q["t"] = q.z; m = corte_social(fa); m["t"] = m.z
        L += [y.assign(deslocamento_pct=100 * (fa - 1), bloco=b) for b, y in (("fiscal", R.serra(q, ["l_rec", "l_desp", "l_admleg", "l_pessoal", "l_invest", "l_urbano", "pct_admleg"], painel=True)), ("social", R.serra(m, PSOC)), ("fiscal, mesma cidade", R.serra_efeito_fixo(q, ["l_rec", "l_desp", "l_admleg"])))]
    t = pd.concat(L); t["nome"] = t.variavel.map(nomes); D.salvar(t, "limites_falsos_serra")


def trocar_trajetorias(a, c, estr, n, g):
    """Sorteia `n` vezes a troca das trajetórias inteiras de `a` entre unidades `c` com a mesma sequência de estratos (limite e ano). Linhas ordenadas por unidade e ano."""
    pad = estr.groupby(c).agg("|".join); lin = [np.flatnonzero(c == j) for j in range(c.max() + 1)]; T = np.repeat(a[:, None], n, 1)
    for J in pad.groupby(pad).indices.values():
        if len(J) < 2: continue
        O = np.stack([a[lin[j]] for j in J]); I = np.stack([lin[j] for j in J])
        for r in range(n): T[I, r] = O[g.permutation(len(J))]
    return T, pad


def aleatorizacao(n=2000, janela=.01, semente=20261229):
    """Janela muito estreita, tratada como sorteio (correção C08, achado A02).

    Principal: troca as trajetórias inteiras (lado do limite em cada ano) entre municípios com o mesmo conjunto de limites e anos. Preserva a
    ligação entre os anos de cada cidade e o que foi descrito desde o início: trocas dentro de limite e ano, em bloco por município.
    Quem não tem outro município com o mesmo padrão fica fixo (`municipios_com_par`). As outras colunas são conferências, publicadas todas:
    `p_dentro_limite_ano` troca linhas e ignora a ligação entre anos; `p_agrupado` é o teste usual com erro agrupado por município;
    `p_versao_anterior` é o algoritmo da versão auditada, que embaralhava médias no país todo e quase nunca rejeitava."""
    from scipy.stats import norm
    L = []
    for b, d, ys in (("fiscal", amostra(D.ler("base_fiscal")), PRINC), ("social", amostra(D.ler("base_social")), ["l_exposicao"] + PSOC)):
        for y in ys:
            g = np.random.default_rng(semente); q = d[(d.dist.abs() <= janela) & np.isfinite(d[y].astype(float)) & d[R.PRE].notna().all(axis=1)].sort_values(["cod_ibge", "ano"]).reset_index(drop=True)
            X = np.column_stack([R.dummies(q.uf, q.ano.astype(str), q.limite.astype(str)), ((q[R.PRE] - q[R.PRE].mean()) / q[R.PRE].std()).values]); U, sv, _ = np.linalg.svd(X, full_matrices=False); U = U[:, sv > 1e-9 * sv[0]]; res = lambda A: A - U @ (U.T @ A)
            e = res(q[y].astype(float).values); a = q.acima.values.astype(float); c = pd.factorize(q.cod_ibge)[0]; G = c.max() + 1; estr = q.limite.astype(str) + "_" + q.ano.astype(str); est = lambda A: (e @ (B := res(A))) / np.einsum("ij,ij->j", B, B); real = float(est(a[:, None])[0]); p = lambda A: (1 + (np.abs(est(A)) >= abs(real) - 1e-12).sum()) / (n + 1)
            T, pad = trocar_trajetorias(a, c, estr, n, g)
            S = np.empty((len(q), n))
            for i in estr.groupby(estr).indices.values(): S[i] = np.stack([a[i][g.permutation(len(i))] for _ in range(n)], 1)
            v = np.bincount(c, a) / np.bincount(c); V = np.stack([v[g.permutation(G)][c] for _ in range(n)], 1); w = res(a); ep = (np.bincount(c, w * (e - real * w)) ** 2).sum() ** .5 / (w @ w) * (G / (G - 1)) ** .5
            L.append(dict(bloco=b, variavel=y, nome=nomes(y), janela_pct=100 * janela, diferenca=real, p_permutacao=p(T), p_dentro_limite_ano=p(S), p_agrupado=2 * (1 - norm.cdf(abs(real / ep))), p_versao_anterior=p(V), n=len(q), municipios=G, municipios_com_par=int((pad.map(pad.value_counts()) > 1).sum())))
    D.salvar(pd.DataFrame(L), "aleatorizacao_local")


def por_porte():
    """Mesmo desenho complementar por porte e por ano. Só descreve onde há informação."""
    f, m = _serra(D.ler("base_fiscal")), corte_social(); L = []
    for n, fx in (("8,5 a 17 mil", (8490, 16980)), ("17 a 61 mil", (16980, 61128))): L += [R.serra(f, ["l_rec", "l_desp", "l_admleg", "l_invest", "pct_admleg"], gl=4, faixa=fx, painel=True).assign(bloco="fiscal", grupo=n), R.serra(m, PSOC, gl=4, faixa=fx).assign(bloco="social", grupo=n)]
    for a in D.ANOS_FISCAIS: L.append(R.serra(f[f.ano == a], ["l_rec", "l_desp", "l_admleg", "l_invest", "pct_admleg"], painel=True).assign(bloco="fiscal", grupo=str(a)))
    t = pd.concat(L); t["nome"] = t.variavel.map(nomes); D.salvar(t, "serra_por_porte_e_ano")
    v = ["l_rec", "l_propria", "l_desp", "l_admleg", "l_invest", "pct_admleg"]; G = [("8,5 a 17 mil", f, (8490, 16980)), ("17 a 61 mil", f, (16980, 61128)), ("8,5 a 143 mil", f, (8490, 142632)), ("sem 10.188, 30.564 e 50.940", f[~f.limite.isin([10188, 30564, 50940])], (8490, 61128)), ("sem 2022", f[f.ano < 2022], (8490, 61128))]
    L = [R.serra_efeito_fixo(d, v, faixa=fx).assign(grupo=n) for n, d, fx in G]
    for j, g in ((-1, "resultado no ano anterior"), (1, "resultado no ano seguinte"), (2, "resultado dois anos depois")):   # o ano anterior é teste de validade: o dinheiro de hoje não pode mudar a conta de ontem
        seg = f.merge(f[["cod_ibge", "ano"] + v].assign(ano=lambda x, j=j: x.ano - j).rename(columns={c: c + "_seg" for c in v}), on=["cod_ibge", "ano"]); x = R.serra_efeito_fixo(seg, [c + "_seg" for c in v]); L.append(x.assign(variavel=x.variavel.str.replace("_seg", ""), grupo=g))
    t = pd.concat(L); t["nome"] = t.variavel.map(nomes); D.salvar(t, "efeito_fixo_por_grupo")


def dinamica():
    """Mesma cidade, forma reduzida com o degrau do ano anterior, do ano, e do ano seguinte juntos. Entrou depois de o teste simples do ano anterior acusar efeito: o degrau persiste de um ano para o outro, e só o modelo conjunto separa os anos. O degrau do ano seguinte tem de dar zero."""
    f = _serra(D.ler("base_fiscal")); k = D.ler("coeficientes_2008_2025"); k = k.assign(z=R.dente(k["pop"]), lp=np.log(k["pop"])); L = []
    for spec, lags, fim in (("três anos", (-1, 0, 1), 2021), ("cinco anos", (-2, -1, 0, 1, 2), 2020)):
        for y in ["l_fpm", "l_rec", "l_desp", "l_admleg", "l_pessoal", "l_invest", "pct_admleg"]:
            q = f[f.ano.between(2014, fim)][["cod_ibge", "uf", "ano", y]]
            for j in lags: q = q.merge(k[["cod_ibge", "ano", "z", "lp"]].assign(ano=k.ano - j).rename(columns={"z": f"z{j}", "lp": f"lp{j}"}), on=["cod_ibge", "ano"], how="left")
            q = q[np.isfinite(q.drop(columns=["uf"]).astype(float)).all(axis=1)]; q = q[q.groupby("cod_ibge").lp0.transform("mean").between(*np.log((8490, 61128)))]; q = q[q.groupby("cod_ibge")[y].transform("size") > 1]; g = q.uf + q.ano.astype(str)
            M = pd.DataFrame(np.column_stack([q[y].astype(float), q[[f"z{j}" for j in lags]]] + [R.spline(q[f"lp{j}"], 6) for j in lags]), index=q.index)
            for _ in range(80):
                a = M.copy(); M = M - M.groupby(q.cod_ibge).transform("mean"); M = M - M.groupby(g).transform("mean")
                if (M - a).abs().to_numpy().max() < 1e-9: break
            M = M.values; b, V = R.mqo_grupo(M[:, 0], M[:, 1:], q.cod_ibge.values); u = np.log(1.1)
            for i, j in enumerate(lags): e = V[i, i] ** .5 * u; L.append(dict(modelo=spec, variavel=y, degrau_do_ano=j, efeito_10pct=b[i] * u, ep=e, ic_inf=b[i] * u - 1.96 * e, ic_sup=b[i] * u + 1.96 * e, p_valor=2 * (1 - R._phi(abs(b[i] * u / e))), n=len(q), municipios=q.cod_ibge.nunique()))
    t = pd.DataFrame(L); t["nome"] = t.variavel.map(nomes); D.salvar(t, "dinamica_mesma_cidade")


PERIODOS = {"2014 a 2018": (2014, 2018), "2019 a 2022": (2019, 2022), "2014 a 2022": (2014, 2022)}


def _periodo(a):
    d, y, m, extra = a
    if m == "salto": x = R.rd(amostra(d), y); return dict(variavel=y, **extra, metodo=m, estimativa=x["efeito_corrigido"], ep=x["ep"], ic_inf=x["ic_inf"], ic_sup=x["ic_sup"], p_valor=x["p_valor"], municipios=x["municipios"])
    x = (R.serra(d, [y], painel=True) if m == "dentes de serra" else R.serra_efeito_fixo(d, [y])).iloc[0]; return dict(variavel=y, **extra, metodo=m, estimativa=x.efeito_10pct, ep=x.ep, ic_inf=x.ic_inf, ic_sup=x.ic_sup, p_valor=x.p_valor, municipios=x.municipios)


def periodos():
    """Os três métodos nos anos novos, nos anos da primeira versão e em todos."""
    f = _serra(D.ler("base_fiscal")); T = [(f[f.ano.between(*p)], y, m, dict(periodo=n)) for n, p in PERIODOS.items() for m in ("salto", "dentes de serra", "mesma cidade") for y in ["l_fpm"] * (m == "salto") + FISCAIS]
    with ProcessPoolExecutor(4) as e: t = pd.DataFrame(list(e.map(_periodo, T, chunksize=2)))
    t["nome"] = t.variavel.map(nomes); D.salvar(t, "comparacao_periodos")
    # quem não declarou contas: a falta não pode depender do lado do limite
    f = f.assign(sem_contas=100. * f.desp_pc.isna()); g = {**{str(a): (a, a) for a in D.ANOS_FISCAIS}, **PERIODOS}; L = []
    for n, p in g.items(): q = f[f.ano.between(*p)]; x = R.rd(amostra(q), "sem_contas", h=.05); L.append(dict(periodo=n, municipios=len(q), sem_contas=int(q.sem_contas.sum() / 100), sem_contas_pct=q.sem_contas.mean(), salto_no_limite=x["efeito_corrigido"], ic_inf=x["ic_inf"], ic_sup=x["ic_sup"], p_valor=x["p_valor"]))
    D.salvar(pd.DataFrame(L), "entrega_das_contas")
