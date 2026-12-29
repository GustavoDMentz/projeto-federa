"""Fase IV: dependência, centralidade, saldos de serviços e custos atribuíveis aos residentes.

Contabilidade dos custos (evita dupla contagem):
1. Ponto de partida: a despesa que cada prefeitura já declara (DCA). Nada é somado a ela. O repasse do SUS por
   procedimentos é receita que financia parte dessa despesa; somá-lo de novo contaria o mesmo dinheiro duas vezes.
2. Parte da despesa de um polo que atende gente de fora sai do polo e vai para a cidade de residência. A soma nacional não muda.
3. "Bruto": realoca toda a despesa hospitalar municipal. "Líquido": só o que sobra depois dos repasses do SUS da União
   (atenção especializada) e do Estado e do que outros municípios pagaram ao polo.
4. Hospitais estaduais, federais e contratos geridos pelo Estado não passam pela prefeitura e ficam fora das duas contas.
5. Consórcios e pagamentos a outros municípios já estão na despesa de quem paga e não são somados outra vez.
"""
from __future__ import annotations
import numpy as np
import pandas as pd
from .fase3_dados import CONT22, PRE10, amostra as amostra3
from .fase3_modelos import FXN, desenho, faixas, ols
from . import config
from .fase4_dados import ler, salvar

PROD = ["serv_saude", "serv_educacao", "serv_urbano"]   # os mesmos resultados e controles da Fase III
AMB = [c for c in ['ldens'] + CONT22 + PRE10 if c != 'ldens'] + ['ldens']
FORA_NACIONAL = {"mínimo": .233, "central": .293, "máximo": .45}            # Ipea (2021): 23,3% em 2002 e 29,3% em 2015; 45% é teste de estresse


def fx(b): return pd.Series(np.asarray(faixas(b)).astype(str), index=b.index)
def mp(s, w): k = s.notna() & w.notna(); return float(np.average(s[k], weights=w[k])) if k.any() else np.nan


def dependencia(b, L):
    """Indicadores de saúde por município: precisa mandar internações para fora, parto hospitalar, principal destino, distância e atração."""
    d = b[["cod_ibge", "municipio", "uf", "regiao", "pop_censo2022", "pop2025", "faixa", "hierarquia", "hierarquia_nome", "arranjo", "refere_internacoes_2021", "refere_exames_2021", "parto_hospitalar_sus_2021", "uti_neonatal_sus_2021", "leitos_mil_hab_2018"]].copy(); pop = b.set_index("cod_ibge").pop_censo2022
    d["faixa4"] = fx(b)
    for q, n in (("saude_alta_pct", "alta"), ("saude_baixa_media_pct", "baixa_media")):
        s = L[L[q] > 0]; h = s.groupby("origem")[q].apply(lambda x: float(((x / 100) ** 2).sum())); ident = s[s.destino > 0].sort_values([q, "distancia_km"], ascending=[False, True]).drop_duplicates("origem").set_index("origem")
        d[f"destino_{n}"] = d.cod_ibge.map(ident.nome_destino + "/" + ident.uf_destino); d[f"cod_destino_{n}"] = d.cod_ibge.map(ident.destino); d[f"pct_destino_{n}"] = d.cod_ibge.map(ident[q]); d[f"km_destino_{n}"] = d.cod_ibge.map(ident.distancia_km); d[f"concentracao_{n}"] = d.cod_ibge.map(h)
        d[f"outro_estado_{n}"] = d.cod_ibge.map((ident.uf_origem != ident.uf_destino).astype(float))
        x = s[s.destino > 0].assign(p=lambda t: t.origem.map(pop) * t[q] / 100); g = x.groupby("destino"); d[f"atracao_{n}"] = d.cod_ibge.map(g.p.sum()).fillna(0); d[f"origens_{n}"] = d.cod_ibge.map(g.size()).fillna(0)
        d[f"principal_para_{n}"] = d.cod_ibge.map(ident.groupby("destino").size()).fillna(0); d[f"atracao_por_hab_{n}"] = d[f"atracao_{n}"] / d.pop_censo2022
    sem = d.parto_hospitalar_sus_2021.eq(0); d["sem_parto_e_refere"] = np.where(d.parto_hospitalar_sus_2021.isna() | d.refere_internacoes_2021.isna(), np.nan, (sem & d.refere_internacoes_2021.eq(1)).astype(float))
    polo = (d.atracao_alta >= 50_000) & (d.atracao_por_hab_alta >= .25); loc = ~polo & ((d.atracao_alta >= 5_000) | (d.atracao_baixa_media >= 10_000))
    d["papel_saude"] = np.select([polo, loc, sem, d.refere_internacoes_2021.eq(1)], ["polo regional", "centro de apoio", "dependente, sem parto hospitalar pelo SUS", "tem hospital, mas envia pacientes"], "sem sinal claro")
    return d


def fracao_fora(b, dep, alvo):
    """Parcela das internações dos residentes feita fora. Sem SIH, é suposição: três grupos pela MUNIC 2021, calibrados ao total nacional publicado.
    As 67 cidades grandes que a REGIC não entrevistou não têm destino conhecido: entram com zero, e as demais compensam no total."""
    g = np.select([b.parto_hospitalar_sus_2021.eq(0), b.refere_internacoes_2021.eq(1)], [0, 1], 2); w = b.pop_censo2022.to_numpy(); peso = np.array([4., 1., .5])[g]; lo, hi = 0., 5.
    for _ in range(80):                                                       # teto de 95% no grupo sem parto hospitalar
        k = (lo + hi) / 2; f = np.minimum(peso * k, .95) * b.respondeu_regic.to_numpy(); lo, hi = (k, hi) if np.average(f, weights=w) < alvo else (lo, k)
    return pd.Series(f, index=b.cod_ibge), pd.Series(g, index=b.cod_ibge)


def realocar(total, fluxo, fica):
    """Divide a despesa `total` de cada cidade entre quem é de lá (`fica`) e quem vem de fora (`fluxo`: origem, destino, w)."""
    ent = fluxo.groupby("destino").w.sum(); s = (ent / (ent + fica.reindex(ent.index).fillna(0))).reindex(total.index).fillna(0); nr = total * s
    f = fluxo[fluxo.destino.isin(total.index[nr > 0])]; v = f.w / f.destino.map(ent) * f.destino.map(nr); rec = v.groupby(f.origem).sum()
    perdido = rec[~rec.index.isin(total.index)].sum(); return s, nr, rec.reindex(total.index).fillna(0), float(perdido)


def fluxo_saude(b, L, phi, q="saude_alta_pct"):
    p = b.set_index("cod_ibge").pop_censo2022; f = L[(L.destino > 0) & (L[q] > 0)]; f = pd.DataFrame({"origem": f.origem, "destino": f.destino, "x": f[q]}); f["w"] = f.x / f.groupby("origem").x.transform("sum") * f.origem.map(p) * f.origem.map(phi); return f[f.w > 0], p * (1 - phi)


def custos(b, L, dep, bas, dia):
    """Realoca despesas entre quem presta e quem usa. Devolve cenários por município e totais nacionais."""
    z = b[b.gasto.notna()].set_index("cod_ibge"); pop = z.pop2025; R = {}; T = []; U = {}
    H = z.hosp * pop; liq = (z.hosp - z.sus_especializada - z.sus_estado - z.de_municipios).clip(lower=0) * pop; E = z.ens_basico * pop; Ub = z.urbanos * pop
    def soma(nome, partes):
        nr = sum(p[1] for p in partes); rec = sum(p[2] for p in partes); R[nome] = (z.gasto * pop - nr + rec) / pop; U[nome] = (nr, rec)
        T.append(dict(cenario=nome, despesa_total_bi=(z.gasto * pop).sum() / 1e9, realocada_bi=nr.sum() / 1e9, sem_origem_bi=sum(p[3] for p in partes) / 1e9, diferenca_soma_bi=((R[nome] * pop).sum() - (z.gasto * pop).sum() + sum(p[3] for p in partes)) / 1e9))
    S = {}
    for c, alvo in FORA_NACIONAL.items():
        phi, _ = fracao_fora(b, dep, alvo); f, fica = fluxo_saude(b, L, phi); S[c] = (realocar(H, f, fica), realocar(liq, f, fica)); soma(f"saúde, bruto, {c}", [S[c][0]]); soma(f"saúde, líquido, {c}", [S[c][1]])
    phi, _ = fracao_fora(b, dep, FORA_NACIONAL["central"]); f3, fica3 = fluxo_saude(b, L, phi, "saude_baixa_media_pct"); soma("saúde, bruto, destinos de baixa e média", [realocar(H, f3, fica3)])
    e = bas.rename(columns={"pessoas": "w"}); ed = realocar(E, e, b.set_index("cod_ibge").basica_publica_fica.fillna(0)); soma("educação básica", [ed])
    t = dia.rename(columns={"pessoas": "w"}); t["w"] /= 3; P10 = b.set_index("cod_ibge"); fic = P10.pop_censo2022 - P10.trabalho_diario_sai.fillna(0) / 3; ur = realocar(Ub, t, fic); soma("serviços urbanos (trabalhadores de fora, 1/3 do dia)", [ur])
    soma("todos, bruto, central", [S["central"][0], ed, ur]); soma("todos, bruto, máximo", [S["máximo"][0], ed, ur]); soma("todos, líquido, central", [S["central"][1], ed, ur])
    M = pd.DataFrame({"gasto": z.gasto, **{"ajustado: " + k: v for k, v in R.items()}}).reset_index()
    x = pd.DataFrame({"parcela_nao_residentes_central": S["central"][0][0], "parcela_nao_residentes_min": S["mínimo"][0][0], "parcela_nao_residentes_max": S["máximo"][0][0], "hosp_bruto_nao_residentes_mi": S["central"][0][1] / 1e6, "hosp_liquido_nao_residentes_mi": S["central"][1][1] / 1e6,
                      "hosp_liquido_nao_residentes_mi_min": S["mínimo"][1][1] / 1e6, "hosp_liquido_nao_residentes_mi_max": S["máximo"][1][1] / 1e6, "hosp_bruto_usado_fora_mi": S["central"][0][2] / 1e6, "hosp_liquido_usado_fora_mi": S["central"][1][2] / 1e6,
                      "educ_nao_residentes_mi": ed[1] / 1e6, "educ_usada_fora_mi": ed[2] / 1e6, "hosp_municipal_mi": H / 1e6, "hosp_liquido_mi": liq / 1e6}).reset_index(names="cod_ibge")
    return M, pd.DataFrame(T), x


def custo_porte(M):
    """Repete a conta da Fase III (custo por habitante com os mesmos resultados, ambiente e Estado) com cada despesa ajustada."""
    a = pd.read_parquet(config.PROCESSED / "fase3" / "base_analise_fase3.parquet"); a = amostra3(a); m = M.set_index("cod_ibge"); L = []
    z = a.assign(**{"l" + p: np.log(a[p]) for p in PROD}); X = desenho(z, ["l" + p for p in PROD] + AMB, True, fx=True); e = lambda v: 100 * (np.exp(v) - 1)
    for c in m.columns:
        y = a.cod_ibge.map(m[c]); k = y > 0; r = ols(np.log(y[k]), X[k], a.reg_intermediaria[k]); ci = r.conf_int()
        for f in FXN: v = "faixa: " + f; ok = v in ci.index; L.append(dict(despesa=c, faixa=f, dif_pct=e(r.params[v]) if ok else 0., ic_inf=e(ci.loc[v, 0]) if ok else 0., ic_sup=e(ci.loc[v, 1]) if ok else 0., mediana=float(y[k & (np.asarray(faixas(a)) == f)].median()), municipios=int((k & (np.asarray(faixas(a)) == f)).sum())))
    return pd.DataFrame(L)


def polos_gastam_mais(b, dep):
    """Sem supor fluxos: quem atrai mais pacientes gasta mais por habitante? Associação, com os mesmos controles da Fase III."""
    a = amostra3(pd.read_parquet(config.PROCESSED / "fase3" / "base_analise_fase3.parquet")); a = a.merge(b[["cod_ibge", "hosp", "sus_especializada", "sus_estado", "ens_basico"]], on="cod_ibge").merge(dep[["cod_ibge", "atracao_por_hab_alta", "atracao_por_hab_baixa_media", "papel_saude"]], on="cod_ibge"); L = []
    a["sus_esp"] = a.sus_especializada + a.sus_estado; a["proprio"] = a.g_saude - a.sus_esp; a["latr"] = np.log1p(a.atracao_por_hab_alta); a["polo"] = (a.papel_saude == "polo regional").astype(float)
    for n, c in (("Despesa total", "gasto"), ("Saúde", "g_saude"), ("Hospitais e ambulatórios", "hosp"), ("Repasses do SUS para especializada e do Estado", "sus_esp"), ("Saúde sem esses repasses", "proprio"), ("Educação (comparação)", "g_educ")):
        X = desenho(a, ["polo"] + AMB, True, fx=True); m = ols(a[c], X, a.reg_intermediaria); ci = m.conf_int().loc["polo"]; base = a.loc[a.polo == 0, c].median(); L.append(dict(medida=n, dif_reais_hab=m.params["polo"], ic_inf=ci[0], ic_sup=ci[1], mediana_demais=base, polos=int(a.polo.sum()), municipios=len(a)))
    return pd.DataFrame(L)


def saldos(b, dep):
    """Saldo de cada serviço: quem recebe mais gente de fora do que manda (exportador de serviço) e quem manda mais (importador)."""
    s = b[["cod_ibge", "municipio", "uf", "faixa", "pop_censo2022", "hierarquia", "hierarquia_nome"]].copy(); s["faixa4"] = fx(b); p10 = pd.read_parquet(config.PROCESSED / "fase3" / "base_analise_fase3.parquet", columns=["cod_ibge", "pop_2010"]).set_index("cod_ibge").pop_2010
    for g in ("estudo_basica", "estudo_media", "estudo_superior", "trabalho", "trabalho_diario"):
        s[g + "_sai"], s[g + "_entra"] = b[g + "_sai"], b[g + "_entra"]; s[g + "_saldo_mil_hab"] = 1000 * (b[g + "_entra"] - b[g + "_sai"]) / b.cod_ibge.map(p10)
    for g in ("basica", "media", "superior"): s[f"pct_estuda_fora_{g}_2022"] = 100 * b[f"est_{g}_fora_2022"] / b[f"est_{g}_2022"].where(b[f"est_{g}_2022"] > 0); s[f"pct_estuda_fora_{g}_2010"] = 100 * b[f"estudo_{g}_sai"] / (b[f"estudo_{g}_sai"] + b[f"estudo_{g}_fica"]).where(lambda x: x > 0)
    s["pct_trabalha_fora_2022"] = 100 * b.trab_fora_2022 / b.ocupados_2022; s["pct_trabalha_fora_2010"] = 100 * b.trabalho_sai / (b.trabalho_sai + b.trabalho_fica)
    s["atracao_ensino_superior_hab"] = b.atr_ensino_superior / b.pop_censo2022; s["atracao_saude_alta_hab"] = dep.atracao_por_hab_alta.values; s["papel_saude"] = dep.papel_saude.values
    lim = 10; cl = lambda x: np.select([x > lim, x < -lim], ["recebe", "envia"], "equilíbrio")
    s["papel_trabalho"] = np.where(s.trabalho_saldo_mil_hab.isna(), "sem dado", cl(s.trabalho_saldo_mil_hab)); s["papel_ensino_superior"] = np.where(s.estudo_superior_saldo_mil_hab.isna(), "sem dado", np.select([s.estudo_superior_saldo_mil_hab > 2, s.estudo_superior_saldo_mil_hab < -2], ["recebe", "envia"], "equilíbrio")); s["papel_ensino_basico"] = np.where(s.estudo_basica_saldo_mil_hab.isna(), "sem dado", np.select([s.estudo_basica_saldo_mil_hab > 2, s.estudo_basica_saldo_mil_hab < -2], ["recebe", "envia"], "equilíbrio"))
    pol = dep.papel_saude.values == "polo regional"; dp = dep.papel_saude.str.startswith("dependente").values; r = (s.papel_trabalho == "recebe").astype(int) + (s.papel_ensino_superior == "recebe").astype(int) + pol; e = (s.papel_trabalho == "envia").astype(int) + (s.papel_ensino_superior == "envia").astype(int) + dp
    s["papel_geral"] = np.select([(r >= 2) & (e == 0), (e >= 2) & (r == 0)], ["presta serviços à região", "depende da região"], "situação mista"); return s


def por_faixa(b, dep, sal, x):
    d = dep.merge(sal.drop(columns=["municipio", "uf", "faixa", "pop_censo2022", "hierarquia", "hierarquia_nome", "faixa4", "papel_saude"]), on="cod_ibge").merge(b[["cod_ibge", "hosp", "sus_especializada", "sus_estado", "consorcios", "gasto"]], on="cod_ibge").merge(x, on="cod_ibge", how="left"); L = []
    for f in FXN + ["Brasil"]:
        g = d if f == "Brasil" else d[d.faixa4 == f]; w = g.pop_censo2022
        L.append(dict(faixa=f, municipios=len(g), populacao_mi=w.sum() / 1e6, pct_sem_parto_sus=100 * g.parto_hospitalar_sus_2021.eq(0).sum() / g.parto_hospitalar_sus_2021.notna().sum(), pct_refere_internacoes=100 * g.refere_internacoes_2021.mean(), pct_refere_exames=100 * g.refere_exames_2021.mean(), km_mediana_alta=g.km_destino_alta.median(), km_mediana_baixa_media=g.km_destino_baixa_media.median(),
                      pct_principal_mediano=g.pct_destino_alta.median(), pct_outro_estado=100 * g.outro_estado_alta.mean(), polos=int((g.papel_saude == "polo regional").sum()), hosp_pc=mp(g.hosp, w), sus_esp_pc=mp(g.sus_especializada + g.sus_estado, w), consorcio_pc=mp(g.consorcios, w), pct_trabalha_fora_2022=mp(g.pct_trabalha_fora_2022, w), pct_superior_fora_2022=mp(g.pct_estuda_fora_superior_2022, w), pct_basica_fora_2022=mp(g.pct_estuda_fora_basica_2022, w), pct_media_fora_2022=mp(g.pct_estuda_fora_media_2022, w),
                      presta=int((g.papel_geral == "presta serviços à região").sum()), depende=int((g.papel_geral == "depende da região").sum()), hosp_bruto_nao_residentes_bi=g.hosp_bruto_nao_residentes_mi.sum() / 1e3, hosp_bruto_usado_fora_bi=g.hosp_bruto_usado_fora_mi.sum() / 1e3, hosp_liquido_nao_residentes_bi=g.hosp_liquido_nao_residentes_mi.sum() / 1e3, hosp_liquido_usado_fora_bi=g.hosp_liquido_usado_fora_mi.sum() / 1e3))
    return pd.DataFrame(L)


def concentracao(dep):
    L = []
    for n in ("alta", "baixa_media"):
        s = dep[f"atracao_{n}"].sort_values(ascending=False); c = s.cumsum() / s.sum(); L.append(dict(servico=n, cidades_citadas=int((s > 0).sum()), destino_principal_de_alguem=int((dep[f"principal_para_{n}"] > 0).sum()), cidades_para_50pct=int((c < .5).sum() + 1), cidades_para_80pct=int((c < .8).sum() + 1), km_mediana=dep[f"km_destino_{n}"].median(), pct_outro_estado=100 * dep[f"outro_estado_{n}"].mean()))
    return pd.DataFrame(L)


def sens_polos(dep):
    L = []
    for a in (25_000, 50_000, 100_000):
        for r in (.1, .25, .5): k = (dep.atracao_alta >= a) & (dep.atracao_por_hab_alta >= r); L.append(dict(atracao_minima=a, por_habitante_minimo=r, polos=int(k.sum()), polos_ate_50mil=int((k & (dep.pop_censo2022 <= 50_000)).sum()), pct_da_atracao=100 * dep.atracao_alta[k].sum() / dep.atracao_alta.sum()))
    return pd.DataFrame(L)


def validar_regic(b, L):
    """A REGIC é resposta de informantes, não contagem. No ensino superior dá para compará-la com pessoas contadas no Censo 2010."""
    m = ler("matriz_pendular_censo2010"); s = m[(m.grupo == "estudo_superior") & (m.destino > 0)][["origem", "destino", "pessoas"]]; s = s[s.groupby("origem").pessoas.transform("sum") > 0]; s["real"] = 100 * s.pessoas / s.groupby("origem").pessoas.transform("sum")
    r = L[(L.destino > 0) & (L.ensino_superior_pct > 0)][["origem", "destino", "ensino_superior_pct"]]; r["regic"] = 100 * r.ensino_superior_pct / r.groupby("origem").ensino_superior_pct.transform("sum"); u = r[r.origem.isin(s.origem)].merge(s[s.origem.isin(r.origem)], on=["origem", "destino"], how="outer").fillna(0)
    top = lambda c: u[u[c] > 0].sort_values(c, ascending=False).drop_duplicates("origem").set_index("origem").destino; a, c = top("real"), top("regic"); a = a.reindex(c.index); sob = u[["real", "regic"]].min(axis=1).groupby(u.origem).sum(); mu = b.set_index("cod_ibge"); d = dependencia(b, L).set_index("cod_ibge")
    par = pd.crosstab(mu.parto_hospitalar_sus_2018, mu.parto_hospitalar_sus_2021)
    at = u.assign(p=u.origem.map(s.groupby("origem").pessoas.sum())); g = at.groupby("destino").apply(lambda t: pd.Series({"r": (t.p * t.regic / 100).sum(), "c": (t.p * t.real / 100).sum()})); g = g[(g.r > 0) | (g.c > 0)]
    return pd.DataFrame([("municípios comparados (ensino superior, REGIC 2018 x Censo 2010)", len(a)), ("% com o mesmo destino principal", 100 * float((a == c).mean())), ("% dos estudantes no mesmo destino, média das cidades", float(sob.mean())), ("correlação da atração por cidade de destino (log)", float(np.corrcoef(np.log1p(g.r), np.log1p(g.c))[0, 1])),
                         ("% das cidades com a mesma resposta sobre parto hospitalar em 2018 e 2021 (MUNIC)", 100 * float(np.trace(par) / par.values.sum())), ("atração mediana de alta complexidade, cidades sem parto hospitalar", float(d.atracao_alta[mu.parto_hospitalar_sus_2021 == 0].median())), ("% dos polos sem parto hospitalar pelo SUS (incoerência entre fontes)", 100 * float((mu.parto_hospitalar_sus_2021[d.papel_saude == "polo regional"] == 0).mean()))], columns=["medida", "valor"])


def rodar():
    b = ler("base_regional"); L = ler("matriz_saude_ensino_regic2018"); bas, dia = pd.read_parquet("/tmp/federa_basica.parquet"), pd.read_parquet("/tmp/federa_diario.parquet")
    dep = salvar(dependencia(b, L), "dependencia_saude"); sal = salvar(saldos(b, dep), "saldos_servicos"); M, T, x = custos(b, L, dep, bas, dia); salvar(M, "custo_ajustado_municipios"); salvar(T, "conferencia_realocacao"); salvar(x.merge(b[["cod_ibge", "municipio", "uf", "pop2025"]], on="cod_ibge"), "custo_nao_residentes")
    salvar(custo_porte(M), "custo_porte_ajustado"); salvar(polos_gastam_mais(b, dep), "polos_gasto"); salvar(por_faixa(b, dep, sal, x), "resumo_faixas"); salvar(concentracao(dep), "concentracao_destinos"); salvar(sens_polos(dep), "sens_definicao_polo"); salvar(validar_regic(b, L), "validacao_fontes")
    phi = {c: fracao_fora(b, dep, a) for c, a in FORA_NACIONAL.items()}; g = phi["central"][1]; w = b.set_index("cod_ibge").pop_censo2022
    salvar(pd.DataFrame([dict(cenario=c, grupo=n, municipios=int((g == i).sum()), populacao_mi=w[g == i].sum() / 1e6, fracao_fora=float(f[(g == i) & (f > 0)].mean())) for c, (f, _) in phi.items() for i, n in enumerate(("sem parto hospitalar pelo SUS", "com parto, mas envia internações", "com parto e não envia"))]), "suposicao_fracao_fora")
