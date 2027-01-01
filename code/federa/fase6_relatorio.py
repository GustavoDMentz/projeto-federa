"""Relatório técnico da Fase VI: o texto lê os números das tabelas em processed/fase6/."""
from __future__ import annotations
import shutil, subprocess
import numpy as np
import pandas as pd
from . import config, fase6_dados as D
from .fase2_figuras import br
from .fase2_relatorio import md

DEST = config.ROOT / "relatorios" / "fase6"; ler = D.ler
sg = lambda v, d=1: (("+" if round(v, d) > 0 else "") + br(0. if round(v, d) == 0 else v, d)).replace("-", "−")
ic = lambda r, k=1., d=1: f"{sg(r.ic_inf * k, d)} a {sg(r.ic_sup * k, d)}"
pv = lambda p: "menos de 0,001" if p < .001 else br(p, 3) if p < .1 else br(p, 2)


def _viradas():
    """Resultado ano a ano da C12, lido de processed/fechamento/."""
    t = pd.read_csv(config.PROCESSED / "fechamento" / "c12_pares.csv"); t = t[t.variavel == "l_desp"].set_index("par"); e = lambda p: f"{sg(t.efeito_10pct[p])}% ({ic(t.loc[p])})"; p = lambda k: br(t.p_contra_os_outros[k], 2)
    return f"- **Ano a ano (acrescentado depois).** Comparando só anos vizinhos, o efeito na despesa é de {e('2017-2018')} na virada do plano de contas, {e('2018-2019')} na da Lei Complementar 165 e {e('os outros seis')} nos outros pares. Nenhuma das duas viradas se distingue das demais (p de {p('2017-2018')} e {p('2018-2019')}). As três explicações continuam sem se separar. Ver `docs/auditoria/fechamento/relatorio.md`."


def _escolas():
    """Resultado da C20 (Ideb na mesma cidade), lido de processed/novos_dados/."""
    t = pd.read_csv(config.PROCESSED / "novos_dados" / "ideb_fpm.csv"); q = t[t.papel == "principal"].set_index("etapa"); f = lambda e: f"{sg(q.efeito_10pct[e], 3)} ponto (IC de 95%: {ic(q.loc[e], 1, 3)})"; s = t[t.papel == "secundário"]
    return f"- **Escolas (análise exploratória, acrescentada depois).** Na mesma cidade, de 2015 a 2021, 10% a mais de FPM se associa a {f('iniciais')} no Ideb dos anos iniciais e {f('finais')} nos finais. Nenhum dos dois passa na correção para dois testes (p de {br(q.p_holm['iniciais'], 2)} e {br(q.p_holm['finais'], 2)}). O efeito não foi detectado, o que não prova que seja zero: {(s.p_valor < .05).sum()} de {len(s)} recortes secundários são positivos com p abaixo de 0,05, e dentro de cada período o efeito não se distingue de zero. Ver `docs/auditoria/novos_dados/relatorio.md`."


def linha(t, v, k=1., d=1, col="efeito_10pct"): r = t.loc[v]; return f"{sg(r[col] * k, d)} ({ic(r, k, d)})"


def gerar():
    dn, pr, tr, ps = ler("densidade_por_ano").set_index("ano_pop"), ler("previa_final_resumo").set_index("posicao"), ler("regras_transicao").set_index("ano"), ler("persistencia_do_salto").set_index("anos_depois")
    cv, sc = ler("continuidade_covariaveis"), ler("serra_covariaveis"); rd = ler("rdd_efeitos").set_index(["bloco", "variavel"]); T = ler("serra_efeitos"); s = T[T.principal].set_index(["bloco", "variavel"]); fe = ler("serra_efeito_fixo").set_index("variavel"); rb = ler("robustez_rdd"); al = ler("aleatorizacao_local").set_index("variavel"); lf, ls = ler("limites_falsos_rdd"), ler("limites_falsos_serra"); pt = ler("serra_por_porte_e_ano"); rr = ler("rdd_reais_por_real"); rr = rr[rr.janela == .05].set_index("variavel"); sr = ler("serra_reais_por_real"); f = ler("base_fiscal")
    x = f[f["pop"].between(8490, 61128)]; F, R, G, A = x.fpm_pc.mean(), x.rec_pc.mean(), x.desp_pc.mean(), x.admleg_pc.mean(); fatia = 100 * A / G; extra = .1 * F
    teto = lambda sup, pc: fatia + sup / 100 * (G + pc * F) / (pc * F) * 100                       # parcela máxima do dinheiro extra compatível com o intervalo da fatia
    t1, t2 = teto(s.loc[("fiscal", "pct_admleg")].ic_sup, .1), teto(rd.loc[("fiscal", "pct_admleg")].ic_sup, np.exp(rd.loc[("fiscal", "l_fpm")].efeito_corrigido) - 1)
    P22 = f[f.ano == 2022]["pop"]; n8, n10 = int((P22 <= 8490).sum()), int((P22 <= 10188).sum()); LIM = dn.loc[[2013, 2014, 2015, 2016, 2017, 2018, 2019, 2020, 2021]]
    sem3 = T[(T.faixa.str.startswith("sem"))].set_index(["bloco", "variavel"]); semc = T[(T.condicoes.str.startswith("sem")) & (T.faixa == "8,5 a 61 mil")].set_index(["bloco", "variavel"]); po = pt.set_index(["grupo", "variavel"]); fg = ler("efeito_fixo_por_grupo").set_index(["grupo", "variavel"]); eg = lambda g, v, k=100, d=1: linha(fg.loc[g], v, k, d)
    nome = {2007: "Contagem de 2007", 2010: "Censo 2010", 2022.: "Censo 2022, prévia", 2022.5: "Censo 2022, final"}
    q = dn.loc[[2007, 2008, 2009, 2010, 2011, 2012, 2013, 2014, 2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022., 2022.5, 2024, 2025]].reset_index(); q["nome"] = [nome.get(a, f"Estimativa de {int(a)}") for a in q.ano_pop]; q["v"] = ["sim" if c else "não" for c in (q.p_densidade > .05) & (q.p_binomial_2pct > .05)]; q.loc[q.ano_pop.isin([2008, 2009, 2012, 2021]), "v"] = "com ressalva"; q.loc[q.ano_pop.isin([2024, 2025]), "v"] = "não: acúmulo deslocado"
    pref = D.ler("populacoes_referencia"); d26 = {a: sum(int(((g["pop"] > l * 1.02) & (g["pop"] <= l * 1.06)).sum()) for l in (10188, 13584, 16980, 23772, 30564, 37356)) for a, g in pref.groupby("ano_pop")}; ref = [d26[a] for a in range(2014, 2022)]; slim = D.ler("serra_anual_sem_2009_2010").set_index("variavel")
    tab_dens = md(q, dict(nome="População", exercicio="Vale para", abaixo_2pct="Até 2% abaixo", acima_2pct="Até 2% acima", p_densidade="Teste de densidade (p)", v="Serve para o teste?"), dict(abaixo_2pct=br, acima_2pct=br, p_densidade=pv))
    q = tr.reset_index(); tab_tr = md(q.assign(ic=[f"{br(a)} a {br(b)}" for a, b in zip(q.ic_inf, q.ic_sup)]), dict(ano="FPM de", protegidos_abaixo_pct="Protegidos, até 5% abaixo (%)", salto_lei_pct="Salto da faixa (%)", salto_pago_pct="Salto pago (%)", ic="IC 95%"), dict(protegidos_abaixo_pct=br, salto_lei_pct=br, salto_pago_pct=br))
    V = ["l_rec", "l_propria", "l_transf_outras", "l_desp", "l_admleg", "l_saude", "l_educ", "l_urbano", "l_pessoal", "l_invest"]; W = ["pct_admleg", "pct_saude", "pct_educ", "pct_urbano", "pct_invest", "pct_pessoal"]
    L = [dict(n=D.NOMES[v[2:]], a=linha(rd.loc["fiscal"], v, 100, 1, "efeito_corrigido"), b=linha(s.loc["fiscal"], v, 100), c=linha(fe, v, 100), p=pv(s.loc[("fiscal", v)].p_holm)) for v in V]; tab_f = md(pd.DataFrame(L), dict(n="Por habitante, em %", a="Salto no limite (FPM +9,9%)".replace("9,9", br(100 * (np.exp(rd.loc[("fiscal", "l_fpm")].efeito_corrigido) - 1), 1)), b="Dentes de serra (FPM +10%)", c="Mesma cidade ao longo do tempo (FPM +10%)", p="p corrigido (dentes)"), {})
    L = [dict(n=D.NOMES[v[4:]], m=br(s.loc[("fiscal", v)].media, 1), a=linha(rd.loc["fiscal"], v, 1, 1, "efeito_corrigido"), b=linha(s.loc["fiscal"], v, 1, 2)) for v in W]; tab_p = md(pd.DataFrame(L), dict(n="Fatia da despesa", m="Média (%)", a="Salto no limite (p.p.)", b="Dentes de serra (p.p.)"), {})
    L = [dict(n=n, m=br(s.loc[("social", v)].media, 1), a=linha(rd.loc["social"], v, 1, 2, "efeito_corrigido"), b=linha(s.loc["social"], v, 1, 2), p=pv(s.loc[("social", v)].p_valor), h=pv(s.loc[("social", v)].p_holm)) for v, n in D.SOCIAIS.items()]; tab_s = md(pd.DataFrame(L), dict(n="Resultado", m="Média", a="Salto no limite", b="Dentes de serra, FPM +10%", p="p isolado", h="p corrigido"), {})
    c = cv[~cv.amostra.str.contains("acúmulo")]; k = c.pivot(index="nome", columns="amostra", values="p_valor")[["Social, FPM de 2014 a 2019", "Contas, FPM de 2014 a 2022"]].reset_index(); u = cv[cv.amostra.str.contains("acúmulo")].pivot(index="nome", columns="amostra", values="p_valor").reset_index(); k = k.merge(u, on="nome"); k.columns = ["nome", "a", "b", "c10", "c22"]; tab_c = md(k, dict(nome="Característica anterior", a="FPM 2014 a 2019", b="FPM 2014 a 2022", c10="Censo 2010", c22="Censo 2022"), {z: pv for z in ("a", "b", "c10", "c22")})
    ren = {"fiscal": ["l_rec", "l_desp", "l_admleg", "pct_admleg"], "social": ["ips"]}; g = rb.assign(t=[f"{sg(e * (100 if v.startswith('l_') else 1), 1 if v != 'ips' else 2)}" + ("*" if p < .05 else "") for e, v, p in zip(rb.efeito_corrigido, rb.variavel, rb.p_valor)]); g = g[g.variavel.isin(sum(ren.values(), []) + ["l_fpm"])].pivot_table(index="teste", columns="variavel", values="t", aggfunc="first", sort=False).reset_index(); tab_r = md(g, dict(teste="Teste", l_fpm="FPM (%)", l_rec="Receita (%)", l_desp="Despesa (%)", l_admleg="Adm. e Legislativo (%)", pct_admleg="Fatia (p.p.)", ips="IPS (pontos)"), {})
    GR = ["8,5 a 17 mil", "17 a 61 mil", "8,5 a 143 mil", "sem 10.188, 30.564 e 50.940", "sem 2022"]; tab_e = md(pd.DataFrame([dict(n=g[0].upper() + g[1:] + (" habitantes" if "mil" in g else ""), a=eg(g, "l_rec"), b=eg(g, "l_desp"), c=eg(g, "l_admleg"), d=eg(g, "l_invest"), e=eg(g, "pct_admleg", 1, 2)) for g in GR]), dict(n="Grupo", a="Receita (%)", b="Despesa (%)", c="Adm. e Leg. (%)", d="Investimento (%)", e="Fatia adm. (p.p.)"), {})
    B = [("Principal", s), ("Sem ajuste pelas condições de 2010", semc), ("Sem os limites 10.188, 30.564 e 50.940", sem3)] + [(f"Curva da população com {n} graus", T[(T.curva == n)].set_index(["bloco", "variavel"])) for n in (4, 10)] + [(f"Faixa de {n}", T[(T.faixa == n) & (T.curva == 6) & T.condicoes.str.startswith("com")].set_index(["bloco", "variavel"])) for n in ("8,5 a 24 mil", "8,5 a 143 mil")]
    est = lambda r, k, d: sg(r.efeito_10pct * k, d) + ("*" if r.p_valor < .05 else ""); tab_b = md(pd.DataFrame([dict(n=n, **{v: est(t.loc[("social" if v in D.SOCIAIS else "fiscal", v)], 100 if v.startswith("l_") else 1, 2 if v in ("ips", "pct_admleg", "lixo_coletado_2022") else 1) for v in ("l_rec", "l_desp", "l_admleg", "l_invest", "pct_admleg", "ips", "lixo_coletado_2022")}) for n, t in B]), dict(n="Variação do método", l_rec="Receita (%)", l_desp="Despesa (%)", l_admleg="Adm. e Leg. (%)", l_invest="Investimento (%)", pct_admleg="Fatia adm. (p.p.)", ips="IPS (pontos)", lixo_coletado_2022="Lixo coletado (p.p.)"), {})
    ip = s.loc[("social", "ips")]; ir = rd.loc[("social", "ips")]; fr = lambda v: s.loc[("fiscal", v)]; ex = rd.loc[("social", "l_exposicao")]; bb = lambda v, m: ls[(ls.variavel == v) & (ls.bloco != "fiscal, mesma cidade")].set_index("deslocamento_pct").efeito_10pct; pico = lambda v: bb(v, 0).idxmax(); nf = lf[lf.variavel != "l_fpm"]
    u1 = pr.loc["até 1% abaixo"]; u2 = pr.loc["até 1% acima"]
    cp = ler("comparacao_periodos").set_index(["periodo", "metodo", "variavel"]); ec = ler("entrega_das_contas").set_index("periodo"); dy = ler("dinamica_mesma_cidade"); d3 = dy[dy.modelo == "três anos"].set_index(["variavel", "degrau_do_ano"]); d5 = dy[dy.modelo == "cinco anos"].set_index(["variavel", "degrau_do_ano"]); an = ler("declaracoes_anomalas_2014_2018")
    PER = ["2019 a 2022", "2014 a 2018", "2014 a 2022"]; cel = lambda q, k, d: f"{sg(q.estimativa * k, d)} ({ic(q, k, d)})" + ("" if q.ic_inf * q.ic_sup > 0 else " †")
    tab_v = md(pd.DataFrame([dict(n=n, m=mm, **{f"p{i}": cel(cp.loc[(q, m, v)], k, d) for i, q in enumerate(PER)}) for v, n, k, d in (("l_rec", "Receita (%)", 100, 1), ("l_desp", "Despesa (%)", 100, 1), ("l_admleg", "Adm. e Legislativo (%)", 100, 1), ("pct_admleg", "Fatia adm. (p.p.)", 1, 2), ("l_invest", "Investimento (%)", 100, 1)) for m, mm in (("salto", "Salto"), ("dentes de serra", "Dentes de serra"), ("mesma cidade", "Mesma cidade"))]), dict(n="Resultado", m="Comparação", p0="Versão 1: 2019 a 2022", p1="Só 2014 a 2018", p2="Agora: 2014 a 2022"), {})
    tab_d = md(pd.DataFrame([dict(n=n, **{f"d{j + 1}": f"{sg(100 * d3.loc[(v, j)].efeito_10pct)} ({ic(d3.loc[(v, j)], 100)})" for j in (-1, 0, 1)}) for v, n in (("l_fpm", "FPM (%)"), ("l_rec", "Receita (%)"), ("l_desp", "Despesa (%)"), ("l_admleg", "Adm. e Legislativo (%)"), ("l_pessoal", "Pessoal (%)"), ("l_invest", "Investimento (%)"))]), dict(n="Resultado no ano", d0="Degrau do ano anterior", d1="Degrau do próprio ano", d2="Degrau do ano seguinte"), {})
    q = ec.loc[[str(a) for a in D.ANOS_FISCAIS]].reset_index(); q["an"] = [int((an.ano == int(a)).sum()) if int(a) < 2019 else np.nan for a in q.periodo]; tab_m = md(q, dict(periodo="Exercício", municipios="Municípios", sem_contas="Sem contas", sem_contas_pct="%", p_valor="Falta depende do lado do limite? (p)"), dict(municipios=br, sem_contas=br, sem_contas_pct=lambda v: br(v, 1), p_valor=pv))
    pj = np.exp(rd.loc[("fiscal", "l_fpm")].efeito_corrigido) - 1; esc = lambda v: rd.loc[("fiscal", v)].efeito_corrigido / rd.loc[("fiscal", "l_fpm")].efeito_corrigido * np.log(1.1); t3 = teto(fe.loc["pct_admleg"].ic_sup, .1); rs = rb[rb.variavel == "l_rec"].set_index("teste")
    fam, en, df, at, mu, eq, ft, tc = (ler(k) for k in ("despesa_familia", "despesa_entre_periodos", "despesa_defasagens", "despesa_antecipacao", "despesa_mundos_simulados", "equivalencia", "familias_de_testes", "coeficientes_tcu_resumo")); fm = fam.set_index(["especificacao", "variavel"]); V0, VP = "Versão auditada: 2014 a 2022", "Efeito fixo por cidade e período (só dentro dos períodos)"
    c1 = lambda x: f"{sg(x.efeito_10pct)} ({sg(x.ic_inf)} a {sg(x.ic_sup)})"; ordem = list(dict.fromkeys(fam[fam.variavel == "l_desp"].especificacao)); tab_fam = "| Especificação | Receita (%) | Despesa (%) | p, despesa | p por Estado, despesa |\n|:---|---:|---:|---:|---:|\n" + "".join(f"| {k} | {c1(fm.loc[(k, 'l_rec')])} | {c1(fm.loc[(k, 'l_desp')])} | {pv(fm.loc[(k, 'l_desp')].p_valor)} | {pv(fm.loc[(k, 'l_desp')].p_sinais_por_estado)} |\n" for k in ordem)
    e19 = en[en.corte == 2019].set_index("variavel"); tab_en = "| Resultado (%) | Conjunto | Dentro dos períodos | Entre períodos | p da diferença |\n|:---|---:|---:|---:|---:|\n" + "".join(f"| {x.nome} | {sg(x.conjunto)} | {sg(x.dentro)} (EP {br(x.ep_dentro, 1)}) | {sg(x.entre)} (EP {br(x.ep_entre, 1)}) | {pv(x.p_diferenca)} |\n" for x in e19.itertuples()); ed_ = en[en.variavel == "l_desp"].set_index("corte").dentro
    tab_df = "| Resultado (%) | Modelo | No ano | Um ano antes | Dois anos antes | Soma |\n|:---|:---|---:|---:|---:|---:|\n" + "".join(f"| {x.nome} | {x.modelo} | {sg(x.ano)} | {sg(x.um_ano_antes)} | {sg(x.dois_anos_antes)} | {sg(x.soma)} ({sg(x.ic_inf)} a {sg(x.ic_sup)}) |\n" for x in df.itertuples())
    tab_at = "| Resultado do ano anterior | Reta própria | Com o degrau anterior | Associação (%) | p |\n|:---|:---|:---|---:|---:|\n" + "".join(f"| {x.nome} | {'sim' if x.reta_propria else 'não'} | {'sim' if x.com_degrau_anterior else 'não'} | {c1(x)} | {pv(x.p_valor)} |\n" for x in at.itertuples())
    tab_mu = "| Se o dinheiro virasse gasto... | Verdade | Conjunto | Reta própria | Dentro dos períodos |\n|:---|---:|---:|---:|---:|\n" + "".join(f"| {x.resposta} | {br(x.longo_prazo, 1)} | {br(x.nivel, 1)} | {br(x.reta_propria, 1)} | {br(x.dentro_dos_periodos, 1)} |\n" for x in mu.itertuples())
    qe = eq[eq.variavel.isin(["ips", "servicos", "mort_inf", "alfabetizacao_2022", "lixo_coletado_2022", "pct_admleg"])]; tab_eq = "| Resultado | Efeito de 10% de FPM | Efeito que seria visto | Menor margem para dizer 'igual' | Em desvios-padrão |\n|:---|---:|---:|---:|---:|\n" + "".join(f"| {x.nome} | {sg(x.efeito_10pct, 2)} ({sg(x.ic_inf, 2)} a {sg(x.ic_sup, 2)}) | {br(x.menor_efeito_detectavel, 2)} | {br(x.menor_margem_de_equivalencia, 2)} | {br(x.margem_em_desvios, 2)} |\n" for x in qe.itertuples())
    tab_ft = "| Família | Testes | p abaixo de 0,05 | Resistem a Holm |\n|:---|---:|---:|---:|\n" + "".join(f"| {x.familia} | {x.testes} | {x.p_abaixo_de_005} | {x.resistem_a_holm} |\n" for x in ft.itertuples()); a_ = al.loc
    tab_al = "| Resultado | Diferença | p, trajetórias (principal) | p, dentro de limite e ano | p, erro agrupado | p, versão auditada |\n|:---|---:|---:|---:|---:|---:|\n" + "".join(f"| {a_[v].nome} | {sg(a_[v].diferenca, 3)} | {pv(a_[v].p_permutacao)} | {pv(a_[v].p_dentro_limite_ano)} | {pv(a_[v].p_agrupado)} | {pv(a_[v].p_versao_anterior)} |\n" for v in ("l_rec", "l_desp", "l_admleg", "l_pessoal", "l_invest", "ips", "servicos")); t22 = tc[tc.ano <= 2022]
    txt = f"""---
title: "Projeto Federa, Fase VI: investigação causal nos limites do FPM"
subtitle: "Relatório técnico"
date: "29 de dezembro de 2026"
lang: pt-BR
---

# Resumo

**O dinheiro extra do FPM aumenta a receita. A despesa também sobe em quase todos os modelos, mas o tamanho depende do modelo e do período. Melhora nos indicadores sociais não foi detectada, o que não prova que não exista.** Isso vale para cidades de cerca de 8,5 a 61 mil habitantes.

Esta é a terceira versão. A primeira usava as contas de 2019 a 2022; a segunda somou 2014 a 2018; esta incorpora uma auditoria independente. **O que a auditoria mudou está na seção 6**, com a família completa de modelos. Os números antigos estão em `docs/auditoria/`.

Para cada 10% a mais de FPM (perto de R$ {br(extra)} por habitante ao ano), comparando cada cidade com ela mesma:

- **Receita corrente:** {sg(100 * fe.loc['l_rec'].efeito_10pct)}% (IC 95% de {ic(fe.loc['l_rec'], 100)}). As outras duas comparações dão {sg(100 * fr('l_rec').efeito_10pct)}% e {sg(100 * esc('l_rec'))}%. É o resultado mais firme.
- **Despesa total:** {sg(100 * fe.loc['l_desp'].efeito_10pct)}% ({ic(fe.loc['l_desp'], 100)}) no modelo da segunda versão, e {c1(fm.loc[(VP, 'l_desp')])}% quando só se comparam anos do mesmo período. **Nenhum dos dois é o valor definitivo.** Parte aparece no mesmo ano e parte no seguinte.
- **Administração e Legislativo:** {sg(100 * fe.loc['l_admleg'].efeito_10pct)}% ({ic(fe.loc['l_admleg'], 100)}), perto do ritmo da despesa. Mudança na fatia deles não foi detectada: {sg(fe.loc['pct_admleg'].efeito_10pct, 2)} ponto percentual ({ic(fe.loc['pct_admleg'], 1, 2)}).
- **IPS 2026:** {sg(ip.efeito_10pct, 2)} ponto ({ic(ip, 1, 2)}), na única comparação com precisão para isso. Não se distingue de zero.

**O teste clássico previsto no projeto é viável só em parte.** A comparação de cidades logo abaixo e logo acima dos limites funciona com as estimativas de população de 2013 a 2021. Não funciona com o Censo 2010, o Censo 2022 e a Contagem de 2007, em que há cerca de três cidades logo acima do limite para cada uma logo abaixo.

**Sobre a hipótese das minicidades: este método não alcança as menores.** Não existe limite do FPM abaixo de 10.188 habitantes. As {br(n10)} cidades do interior até esse tamanho recebem o mesmo coeficiente, e por isso não há com quem comparar as de 2 ou 5 mil. O que a Fase II mostrou (recebem muito mais por habitante) continua de pé; o efeito desse dinheiro nelas segue sem resposta.

# 1. O que mudou em relação à primeira versão

![Antes e depois](figuras/f7_antes_e_depois.png)

{tab_v}
IC de 95% entre parênteses. † não se distingue de zero. O salto é o efeito de passar o limite (FPM {sg(100 * (np.exp(cp.loc[('2019 a 2022', 'salto', 'l_fpm')].estimativa) - 1))}% em 2019 a 2022, {sg(100 * (np.exp(cp.loc[('2014 a 2018', 'salto', 'l_fpm')].estimativa) - 1))}% em 2014 a 2018 e {sg(100 * pj)}% no conjunto); as outras duas comparações são para 10% a mais de FPM.

**Ficou mais firme**

- **Receita.** O salto no limite, o teste previsto no projeto, agora também mostra a alta. Trazido para 10% de FPM, dá {sg(100 * esc('l_rec'))}%, quase igual às outras duas comparações.
- **Despesa (leitura revista na seção 6).** A comparação de cada cidade com ela mesma dava {sg(100 * cp.loc[('2019 a 2022', 'mesma cidade', 'l_desp')].estimativa)}%, dentro da margem de erro. Agora dá {sg(100 * fe.loc['l_desp'].efeito_10pct)}%, bem acima dela.

**Mudou de resposta**

- **Gasto com administração e Legislativo.** A primeira versão dizia que ele não subia na comparação de cada cidade com ela mesma. Com nove anos, sobe {sg(100 * fe.loc['l_admleg'].efeito_10pct)}%. O sinal vem dos anos novos; de 2019 a 2022, sozinhos, ele continua sem aparecer. Mudança na fatia continua sem ser detectada.

**Continua fraco ou ficou mais fraco**

- **Investimento.** O aumento aparece no conjunto, mas não nos anos novos sozinhos. Na mesma cidade, nenhum dos dois períodos o mostra separadamente.
- **Educação e pessoal.** Suas fatias na despesa caem um pouco. O gasto em educação sobe, menos que o total.
- **O teste do ano anterior,** feito agora pela primeira vez, falhou na forma simples e passou na forma completa (seção 5.5).
- **O salto no limite** ainda não confirma sozinho a alta da despesa (IC de {ic(rd.loc[('fiscal', 'l_desp')], 100)}).

Na mesma cidade, o conjunto dá mais do que cada período, porque também compara a cidade de 2014 a 2018 com ela mesma de 2019 a 2022. A seção 6 mede quanto do resultado vem daí.

**Não mudou:** os resultados sociais, que já usavam o FPM de 2014 a 2022, e a falta de resposta para as minicidades.

As especificações foram fixadas antes de ver os resultados novos e são as mesmas da primeira versão. Uma análise entrou depois, a da seção 5.5, e está identificada lá.

## 1.1 As contas novas

{tab_m}
Municípios do interior com coeficiente abaixo de 3,8 e estimativa de população. Ninguém teve lacuna preenchida.

- **Em 2014 faltam contas de {br(ec.loc['2014'].sem_contas_pct, 1)}% das cidades,** muito mais que nos outros anos. No conjunto, a falta não depende do lado do limite (p = {pv(ec.loc['2014 a 2022'].p_valor)}). Só 2020 dá p abaixo de 0,05, com {br(ec.loc['2020'].sem_contas)} cidades sem contas.
- **O plano de contas mudou.** De 2014 a 2017 os códigos de receita eram outros, e de 2014 a 2016 os nomes das despesas também. As regras usadas estão em `regras_dca_2014_2018.csv`. Como cada cidade é comparada com outras do mesmo Estado e ano, uma quebra que atinja todas por igual não afeta o resultado.
- **Declarações impossíveis saíram:** {br(len(an))} de 2014 a 2018, com receita ou despesa abaixo de um terço ou acima do triplo do normal da própria cidade.
- **Outras transferências:** algumas cidades lançaram todos os repasses como FPM. Esse item ficou sem valor quando o FPM declarado não bate com o pago.

# 2. Dá para fazer um teste causal?

O FPM sobe em degraus. Uma cidade com 10.188 habitantes tem coeficiente 0,6; com 10.189, tem 0,8. Se as cidades dos dois lados forem parecidas em tudo, menos no FPM, a diferença entre elas mostra o efeito do dinheiro. É a regressão descontínua. Ela só vale se ninguém conseguir escolher o lado em que fica.

## 2.1 As cidades se acumulam acima do limite?

![Acúmulo nos limites](figuras/f1_acumulo_nos_limites.png)

{tab_dens}
Quinze primeiros limites. O teste de densidade é o de Cattaneo, Jansson e Ma: p baixo indica acúmulo.

- **Nas três vezes em que o IBGE contou as pessoas, há acúmulo; nas estimativas, em geral não.** A de 2011 ainda carrega o acúmulo do Censo 2010, que some nos anos seguintes. Em limites falsos, deslocados de 2% a 10%, ele não aparece.
- **Já era conhecido.** Monasterio [1] achou o mesmo em 2010 e em contagens anteriores, e Araujo e Mattos [2], nos Censos de 1991, 2000 e 2010. Para as estimativas, os autores concluem que não há acúmulo, mas a nota 16 do artigo admite que ele aparece em alguns anos, sem dizer quais. A novidade aqui é o Censo 2022.
- **A estimativa de 2021 tem um sinal fraco de acúmulo** ({br(dn.loc[2021].acima_2pct)} acima e {br(dn.loc[2021].abaixo_2pct)} abaixo, a 2%). O teste de densidade não o confirma (p = {pv(dn.loc[2021].p_densidade)}). Os resultados foram refeitos sem o FPM de 2022, e as conclusões não mudam. A de 2012 tem o mesmo sinal e não é usada.
- **Em 2024 e 2025 o acúmulo não sumiu: só se afastou do limite.** O teste de densidade, que olha a borda do limite, não o vê. Mas {br(d26[2024])} cidades em 2024 e {br(d26[2025])} em 2025 estão de 2% a 6% acima dos seis primeiros limites, contra {br(min(ref))} a {br(max(ref))} nas estimativas de 2014 a 2021. Essas estimativas partem do Censo 2022 e carregam o acúmulo dele. Não servem para o teste e não foram usadas.
- **Depois da Contagem de 2007 o sinal é fraco:** {br(d26[2008])} cidades em 2008, pouco acima desse intervalo, e {br(d26[2009])} em 2009, já dentro dele. Por cautela, a checagem ano a ano da seção 4, a única que usa essas duas estimativas, foi refeita sem elas.

## 2.2 O que aconteceu no Censo 2022

![Da prévia ao resultado final](figuras/f2_previa_e_final.png)

Em dezembro de 2022 o IBGE divulgou uma prévia, com a coleta ainda aberta em 1.160 municípios [3]. O resultado final saiu em junho de 2023. Entre um e outro:

- Das {br(u1.municipios)} cidades até 1% abaixo de um limite na prévia, **{br(u1.subiram_de_faixa)} terminaram acima dele ({br(u1.subiram_pct)}%)**. Das {br(u2.municipios)} até 1% acima, {br(u2.cairam_de_faixa)} terminaram abaixo ({br(u2.cairam_pct)}%).
- A população das que estavam logo abaixo cresceu, no caso típico, {br(u1.variacao_mediana_pct, 1)}%. Nas que estavam logo acima, não mudou.
- A prévia já tinha acúmulo, menor ({br(dn.loc[2022.].razao_2pct, 1)} acima para cada uma abaixo; no final, {br(dn.loc[2022.5].razao_2pct, 1)}).

**Isso é compatível com busca concentrada de moradores que faltavam onde faltava pouco, com contestações aceitas ou com registro indevido.** Os dados não separam as três coisas, e a primeira é legítima. Não autorizam acusar nenhuma cidade. Para o teste causal o efeito é o mesmo: quem está de cada lado deixou de ser obra do acaso.

## 2.3 As regras de transição

![Salto pago e duração](figuras/f3_transicao_e_duracao.png)

{tab_tr}
- **De 2008 a 2018 a regra foi cumprida quase sem exceção.** Mais de 99,6% dos municípios receberam o coeficiente da sua faixa.
- **A partir de 2019 a Lei Complementar 165 [4] manteve o coeficiente de 2018 para quem caiu de faixa.** Cerca de um quinto das cidades logo abaixo do limite passou a receber como se estivesse acima, e o salto pago caiu pela metade. O método continua válido, porque compara os dois lados do limite e não quem recebeu a proteção, mas perde força.
- **Em 2024 o salto quase desapareceu,** porque a Lei Complementar 198/2023 protege quem perdeu população no Censo. O ano de 2023 teve duas regras e ficou fora.
- **O salto dura pouco.** Quem fica logo acima num ano recebe {br(100 * (np.exp(ps.loc[0].efeito_corrigido) - 1))}% a mais, {br(100 * (np.exp(ps.loc[1].efeito_corrigido) - 1))}% no ano seguinte e {br(100 * (np.exp(ps.loc[2].efeito_corrigido) - 1))}% dois anos depois, porque os vizinhos também cruzam o limite. Isso é decisivo para os resultados sociais (seção 4).

## 2.4 As cidades eram parecidas antes?

Valor p de um salto em características anteriores ao dinheiro analisado:

{tab_c}
- Nas estimativas, só a longitude dá p abaixo de 0,05, nas duas amostras ({int((c.p_valor < .05).sum())} de {len(c)} testes), o que o acaso explica. Nenhum resiste à correção por vários testes.
- **No Censo 2022, as cidades logo acima eram menos urbanas e mais pobres já em 2010.** Isso também não resiste à correção, mas aponta na direção de grupos diferentes e reforça a exclusão.

## 2.5 Outras regras nos mesmos lugares

A Constituição fixa tetos de salário de vereador que mudam em 10 mil, 50 mil e 100 mil habitantes [5], perto dos limites 10.188, 50.940 e 101.880 do FPM. O gasto da Câmara também tem teto ligado à receita, então ele sobe com o FPM por regra. Por isso os resultados foram refeitos sem os limites 10.188, 30.564 e 50.940. Outros programas podem usar a população como corte, e não há lista completa. Eggers e coautores [6] tratam desse problema.

**Veredito.** O desenho é aceitável com as estimativas de 2013 a 2021, para efeitos de curto prazo nas contas. É inviável com os Censos.

# 3. Para onde vai o dinheiro

Foram usadas três comparações. A primeira era a prevista; as outras duas entraram na primeira versão, depois que ela se mostrou imprecisa com quatro anos de contas.

1. **Salto no limite.** Cidades a cerca de 3% de cada lado. É a mais limpa e a menos precisa.
2. **Dentes de serra.** Usa todas as cidades de 8,5 a 61 mil habitantes. O coeficiente sobe em degraus, e uma curva suave representa o que ele seria sem eles. O desvio entre os dois é a parte do FPM que vem só da posição da cidade na faixa. Exige supor que os resultados mudam suavemente com a população.
3. **Mesma cidade ao longo do tempo.** Igual à segunda, comparando cada cidade com ela mesma de 2014 a 2022.

![Salto no limite](figuras/f4_salto_no_limite.png)

{tab_f}
Entre parênteses, IC de 95%. Reais de 2025, 2014 a 2022.

- **A receita sobe nas três comparações,** e quase na mesma medida. No salto, resiste à correção por vários testes (p = {pv(rd.loc[('fiscal', 'l_rec')].p_holm)}), mas por pouco. É perto do que se espera quando o FPM creditado é {br(100 * F / R)}% da receita. Não há sinal de que a prefeitura cobre menos imposto próprio ou perca outros repasses.
- **A despesa sobe com clareza nas comparações 2 e 3.** No salto, o valor é parecido, mas o intervalo ainda toca o zero.
- **Investimento e a área urbana têm os maiores aumentos proporcionais** ({sg(100 * fe.loc['l_invest'].efeito_10pct)}% e {sg(100 * fe.loc['l_urbano'].efeito_10pct)}% na mesma cidade). O item urbano reúne urbanismo, moradia, saneamento e transporte e não resiste à correção nos dentes de serra.
- **Saúde e educação sobem menos.** Saúde não se distingue de zero na mesma cidade ({sg(100 * fe.loc['l_saude'].efeito_10pct)}%); educação sobe {sg(100 * fe.loc['l_educ'].efeito_10pct)}%.
- **O salto no limite, sozinho, só enxerga mudanças grandes:** de {br(100 * rd.loc[('fiscal', 'l_desp')].menor_efeito_detectavel)}% ou mais na despesa e de {br(100 * rd.loc[('fiscal', 'l_admleg')].menor_efeito_detectavel)}% na administração.

## 3.1 Vai principalmente para a administração?

{tab_p}
**Não. Ela recebe a sua parte, não a maior parte.** Administração e Legislativo são {br(fatia)}% da despesa dessas cidades. Supondo que o dinheiro extra seja todo gasto, a parcela dele que iria para lá seria, no máximo:

- **Mesma cidade ao longo do tempo:** {br(t3)}%.
- **Dentes de serra:** {br(t1)}%.
- **Salto no limite:** {br(t2)}%, porque é o menos preciso.

O gasto administrativo em si sobe: {sg(100 * fe.loc['l_admleg'].efeito_10pct)}% na mesma cidade e {sg(100 * fr('l_admleg').efeito_10pct)}% nos dentes de serra, onde agora resiste à correção (p = {pv(fr('l_admleg').p_holm)}). Quem disser que o FPM extra "não vai para a máquina" erra; quem disser que vai principalmente para ela, também.

**Em reais.** De cada R$ 1 a mais de FPM no limite, a administração fica com R$ {br(rr.loc['admleg_pc'].reais, 2)} (IC de {br(rr.loc['admleg_pc'].ic_inf, 2)} a {br(rr.loc['admleg_pc'].ic_sup, 2)}). A mesma conta dá R$ {br(rr.loc['rec_pc'].reais, 2)} de receita por R$ 1 de FPM, e nos dentes de serra R$ {br(sr[(sr.curva == 6) & (sr.faixa == '8,5 a 61 mil')].set_index('variavel').loc['rec_pc'].reais, 2)}. Mais de R$ 1 não faz sentido contábil sem outros repasses, sinal de que a forma do modelo não serve para valores absolutos. As tabelas estão em `rdd_reais_por_real` e `serra_reais_por_real` e esses valores não devem ser citados.

# 4. Melhora os resultados sociais?

![Efeito de 10% a mais de FPM](figuras/f5_efeito_de_10pct.png)

{tab_s}
Resultados de 2022 a 2025. "p corrigido" leva em conta que foram feitos {len(D.SOCIAIS)} testes.

- **Nenhum resultado melhora de forma que resista à correção.** Lixo coletado e água da rede têm p abaixo de 0,05 isoladamente. Sem o ajuste pelas condições de 2010, os dois somem.
- **O salto no limite não informa quase nada aqui.** Como a vantagem some em um ou dois anos, cruzar o limite rendeu só {br(100 * (np.exp(ex.efeito_corrigido) - 1), 1)}% a mais de FPM no acumulado de 2014 a 2022. É pouco para mover um índice social.
- **Os dentes de serra são mais informativos.** Eles acumulam nove anos. Um efeito de {br(ip.menor_efeito_detectavel, 1)} ponto no IPS para cada 10% de FPM seria visto. O intervalo vai até {sg(ip.ic_sup, 2)} ponto, contra um desvio padrão de {br(ip.dp, 1)} entre cidades.
- **Uma exceção.** Sem os limites 10.188, 30.564 e 50.940, o IPS sobe {sg(sem3.loc[('social', 'ips')].efeito_10pct, 2)} ponto (p = {pv(sem3.loc[('social', 'ips')].p_valor)}, sem correção). É uma variação entre várias, e o método do salto não a confirma. Fica como indício a testar, não como resultado.
- **Ano a ano, com mais dados.** Nos exercícios de 2009, 2010 e 2014 a 2021, também não se detecta mudança em mortalidade infantil, pré-natal e PIB por habitante. A produção da administração pública no PIB sobe {sg(100 * s.loc[('anual', 'l_adm_vab')].efeito_10pct)}% ({ic(s.loc[('anual', 'l_adm_vab')], 100)}), coerente com mais gasto público. Parte dessa medida é rateada pelo IBGE, então vale como apoio. Sem 2009 e 2010, as conclusões são as mesmas ({sg(100 * slim.loc['l_adm_vab'].efeito_10pct)}%, {ic(slim.loc['l_adm_vab'], 100)}, na produção da administração pública).

**"Não mensurável" não é "não existe".** Efeitos lentos, sobre itens que o IPS não mede ou menores que os citados podem existir. Litschig e Morrison [7], com o mesmo tipo de limite nos anos 1980, acharam cerca de 20% a mais de despesa em quatro anos, 7% a mais de escolaridade e 4 pontos a menos de pobreza. O país, o tamanho do salto e a duração eram outros.

# 5. Os resultados resistem?

## 5.1 Limites inventados

![Limites falsos](figuras/f6_limites_falsos.png)

- **Receita, despesa e administração têm o pico nos limites da lei** quando cada cidade é comparada com ela mesma. Deslocar os degraus enfraquece muito a associação, que some a partir de 5%. É o melhor argumento a favor dessa comparação.
- **Nos dentes de serra, o gasto administrativo tem o pico {br(abs(pico('l_admleg')))}% ao lado,** praticamente no limite. Na primeira versão estava mais longe, e por isso não era tratado como resultado.
- **O IPS também tem o pico no zero,** mas a altura cabe na margem de erro e há outro pico quase igual perto de -9%.
- No método do salto, {int((nf.p_valor < .05).sum())} de {len(nf)} testes de resultados em limites falsos deram p abaixo de 0,05. Essa conta deixa de fora o próprio FPM: com ele, são {int((lf.p_valor < .05).sum())} de {len(lf)} (FPM no limite falso de −6%, p = {pv(lf[lf.variavel == 'l_fpm'].p_valor.min())}), que não resiste à correção.

## 5.2 Método do salto

{tab_r}
Asterisco: p abaixo de 0,05, sem correção. "Sem cidades com proteção" retira cidades por algo que depende da própria história do FPM; serve só de referência.

O FPM salta em todas as versões. A receita sobe em todas, e em {int((rs.p_valor < .05).sum())} de {len(rs)} o p fica abaixo de 0,05. **Ela perde força nas janelas mais estreitas e sem as cidades coladas ao limite,** onde sobram poucas. Despesa, administração e fatia quase nunca se distinguem de zero por este método. O IPS, nunca. Tratando a faixa de 1% de cada lado como sorteio, a receita dá p = {pv(al.loc['l_rec'].p_permutacao)}, a despesa {pv(al.loc['l_desp'].p_permutacao)} e o IPS {pv(al.loc['ips'].p_permutacao)} (seção 6.5).

## 5.3 Dentes de serra

{tab_b}
Asterisco: p abaixo de 0,05, sem correção.

- **O ponto fraco dos dentes de serra é a divisão por porte.** Só com cidades de 8,5 a 17 mil habitantes, a receita sobe {sg(100 * po.loc[('8,5 a 17 mil', 'l_rec')].efeito_10pct)}%. De 17 a 61 mil, o efeito some ({sg(100 * po.loc[('17 a 61 mil', 'l_rec')].efeito_10pct)}%, p = {pv(po.loc[('17 a 61 mil', 'l_rec')].p_valor)}). Com poucos degraus em cada faixa, a curva da população se confunde com eles. Só a faixa inteira deve ser lida.
- **Ano a ano,** a receita sobe em todos os nove exercícios, de {sg(100 * min(po.loc[(str(a), 'l_rec')].efeito_10pct for a in D.ANOS_FISCAIS))}% a {sg(100 * max(po.loc[(str(a), 'l_rec')].efeito_10pct for a in D.ANOS_FISCAIS))}%.
- **Sem 10.188, 30.564 e 50.940,** a receita sobe {sg(100 * sem3.loc[('fiscal', 'l_rec')].efeito_10pct)}% (p = {pv(sem3.loc[('fiscal', 'l_rec')].p_valor)}) e a despesa, {sg(100 * sem3.loc[('fiscal', 'l_desp')].efeito_10pct)}% (p = {pv(sem3.loc[('fiscal', 'l_desp')].p_valor)}).
- **Mudança na fatia da administração não foi detectada em nenhuma versão.**
- Nas características anteriores, {'nenhum' if not (sc.p_valor < .05).any() else int((sc.p_valor < .05).sum())} de {len(sc)} testes dá p abaixo de 0,05.

## 5.4 Mesma cidade ao longo do tempo

{tab_e}
Efeito de 10% a mais de FPM, com IC de 95%.

- **A receita sobe de {br(100 * min(fg.loc[(g, 'l_rec')].efeito_10pct for g in GR), 1)}% a {br(100 * max(fg.loc[(g, 'l_rec')].efeito_10pct for g in GR), 1)}% em todas as versões,** inclusive nas duas faixas de porte. Isso resolve a dúvida que os dentes de serra deixam.
- **A despesa sobe de {br(100 * min(fg.loc[(g, 'l_desp')].efeito_10pct for g in GR), 1)}% a {br(100 * max(fg.loc[(g, 'l_desp')].efeito_10pct for g in GR), 1)}%,** também em todas.
- **Administração e Legislativo sobem em todas,** mas de 17 a 61 mil habitantes o intervalo toca o zero.
- **Mudança na fatia da administração não foi detectada em nenhuma.**

## 5.5 O dinheiro vem antes do gasto?

O FPM de um ano não pode mudar as contas do ano anterior. O teste simples dessa ideia **falhou**: o degrau de hoje aparece associado a uma receita {sg(100 * fg.loc[('resultado no ano anterior', 'l_rec')].efeito_10pct)}% maior no ano anterior. Há um motivo possível: quem está acima do limite num ano costuma já estar no ano anterior. Para separar as duas coisas, os degraus de três anos seguidos foram postos no mesmo modelo. Esta análise não estava prevista e foi feita depois de ver a falha.

{tab_d}
Mesma cidade ao longo do tempo, contas de 2014 a 2021. Efeito do degrau, para 10% a mais de coeficiente.

- **O degrau do ano seguinte não se associa a nada nas contas de hoje,** como deve ser.
- **A receita sobe no próprio ano. A despesa sobe parte no ano e parte no seguinte,** e pessoal, mais no seguinte.
- **Com cinco anos no modelo,** um dos {2 * (dy[dy.modelo == 'cinco anos'].variavel.nunique() - 1)} testes de degraus futuros dá p abaixo de 0,05: a despesa, com o degrau do ano seguinte (p = {pv(d5.loc[('l_desp', 1)].p_valor)}). O acaso explica um caso assim, mas fica registrado.

# 6. O que a auditoria mudou

*Tudo nesta seção é exploratório: foi feito depois de ver os resultados. A lista de modelos está completa, com e sem significância.*

## 6.1 A despesa, em todos os modelos

{tab_fam}
Efeito de 10% a mais de FPM na mesma cidade, com IC de 95% e erro agrupado por município, salvo indicação. "p por Estado" troca sinais entre os 26 Estados e serve para quem desconfia de poucos grupos.

- **A receita é estável.** A despesa vai de {br(fam[fam.variavel == 'l_desp'].efeito_10pct.min(), 1)}% a {br(fam[fam.variavel == 'l_desp'].efeito_10pct.max(), 1)}% nesta tabela. **Essa distância é sensibilidade ao modelo.** Não é intervalo de confiança nem limite para o efeito verdadeiro.
- **Usar o coeficiente oficial do TCU no lugar do deduzido não muda nada:** {c1(fm.loc[('Coeficiente oficial do TCU', 'l_desp')])}%. De 2014 a 2022, {br(t22.coeficiente_igual_pct.min(), 1)}% a {br(t22.coeficiente_igual_pct.max(), 1)}% dos coeficientes deduzidos coincidem com os oficiais.

## 6.2 Dentro e entre os períodos

{tab_en}
- **O conjunto fica acima dos dois períodos** porque a comparação entre as médias de 2014 a 2018 e de 2019 a 2022 dá valores bem maiores.
- **Três explicações possíveis, que os dados não separam:** resposta lenta ao dinheiro; troca do plano de contas em 2018; e a Lei Complementar 165, que desde 2019 protege quem cai de faixa e muda quem recebe mais.
- **O que foi investigado.** Somar a despesa por natureza em vez de por função, que não sofreu a mesma troca de nomes, dá {c1(fm.loc[('Despesa por natureza: 2014 a 2022', 'l_desp_natureza')])}% no conjunto e {c1(fm.loc[('Despesa por natureza: só dentro dos períodos', 'l_desp_natureza')])}% dentro dos períodos: a mesma distância. Cortar em anos vizinhos também reduz o efeito ({br(ed_[2017], 1)}% com corte em 2017, {br(ed_[2018], 1)}% em 2018, {br(ed_[2019], 1)}% em 2019, {br(ed_[2020], 1)}% em 2020). As maiores distâncias aparecem em 2018 e 2019, os anos das duas mudanças, mas uma resposta lenta também as produziria. Só com o plano de contas antigo, ou só com o novo, o efeito é {c1(fm.loc[('Só 2014 a 2017 (plano de contas antigo)', 'l_desp')])}% e {c1(fm.loc[('Só 2018 a 2022 (plano de contas novo)', 'l_desp')])}%.
{_viradas()}

## 6.3 Atrasos e retas próprias

{tab_df}
A reta própria de cada cidade pode tirar crescimento que não tem a ver com o FPM, mas também pode tirar efeito verdadeiro que se acumula. Esta conta sem ruído, com as trajetórias reais do FPM, mostra o que cada modelo devolveria:

{tab_mu}
- Se o efeito fosse todo no mesmo ano, os modelos dariam o mesmo número. Eles não dão. **Um efeito único, imediato e igual em todos os anos não explica os resultados.** O efeito também pode ser diferente em cada período.
- Com efeito lento, a reta própria e a separação por período dão menos que a verdade. A queda observada é compatível com isso e também com confusão.

## 6.4 As contas do ano anterior

{tab_at}
A associação com o passado some com o degrau anterior no modelo ou com a reta própria. Persistência do degrau e confusão continuam possíveis.

## 6.5 O sorteio na faixa de 1%

{tab_al}
**A versão auditada tinha um erro.** O texto prometia trocas dentro de cada limite e ano; o código embaralhava médias das cidades no país todo. Em simulações sem efeito, esse procedimento deu falso alarme em 0% das vezes, quando o certo seria 5%: ele escondia efeitos. O novo teste principal troca trajetórias inteiras entre cidades com os mesmos limites e anos, como o texto dizia. Foi escolhido por preservar a ligação entre os anos, não pelo valor p. Só {br(al.loc['l_desp'].municipios_com_par)} de {br(al.loc['l_desp'].municipios)} cidades têm com quem trocar. **Para a despesa, os testes discordam, e ela não deve ser dada como confirmada por aqui.**

## 6.6 Não detectar não é provar que não existe

{tab_eq}
- **Ausência de evidência:** nenhum ganho social resiste à correção por vários testes.
- **Evidência de ausência:** só existiria se alguém tivesse fixado antes que diferença é pequena demais para importar. Ninguém fixou. As margens da tabela foram calculadas depois e são descrição, não teste.
- **Poder:** o desenho enxergaria no IPS um efeito de {br(eq[eq.variavel == 'ips'].menor_efeito_detectavel.iloc[0], 2)} ponto. Lembre que 10% de FPM são só de 2% a 3% da receita.

## 6.7 Quantos testes foram feitos

{tab_ft}
Juntando os três métodos, nenhum resultado do salto, a única comparação prevista, resiste à correção. Os que resistem vêm das comparações acrescentadas.

# 7. Quanto confiar

| Pergunta | Resposta | Classe e firmeza |
|:------------------------------------------|:------------------------------------------------|:------------------------|
| O FPM extra aumenta a receita total? | Sim, sem compensação visível; boa parte é contábil | Causal, sob hipóteses. Alta na direção |
| Aumenta a despesa? | Provavelmente; o tamanho depende do modelo e do período | Causal provisório. Média |
| Aumenta o gasto administrativo? | Provavelmente, no ritmo da despesa | Causal provisório. O sinal vem de 2014 a 2018 |
| Vai principalmente para a administração? | Sem sinal disso | Causal provisório. Média |
| Aumenta o investimento? | Sinal instável: quase todo vem da emenda entre períodos | Hipótese exploratória. Baixa |
| Melhora o IPS e os serviços? | Não detectado | Causal provisório. Pouco compatível com efeitos grandes; os pequenos são possíveis |
| Vale para as cidades de até 8,5 mil habitantes? | Não dá para saber por este método | Não identificado |
| O Censo 2022 permite o teste? | Não | Boa |

# 8. Hipóteses testadas

| Hipótese | Resultado |
|:--|:--|
| Os limites do FPM permitem um teste causal | **Sustentada em parte:** só com as estimativas de 2013 a 2021 |
| O acúmulo de 2022 é um caso isolado | **Rejeitada:** aparece em 2007 e 2010 |
| Cidades dos dois lados do limite eram diferentes antes (nas estimativas) | **Rejeitada** |
| O FPM extra é compensado por menos imposto próprio | **Sem apoio** dentro da precisão dos dados |
| O FPM extra vai principalmente para administração e Legislativo | **Sem apoio** entre 8,5 e 61 mil habitantes |
| O FPM extra melhora os indicadores sociais | **Não detectada.** Isso não prova que o efeito seja zero |
| O gasto maior das minicidades vem do FPM extra, e não da falta de escala | **Não testável** por este desenho |

# 9. Limitações

- **O segundo e o terceiro métodos não estavam no plano original.** Foram acrescentados na primeira versão, e a análise da seção 5.5, nesta. Os testes com limites falsos servem para compensar isso.
- **Dois planos de contas.** As contas de 2014 a 2017 usam outra classificação. A comparação é sempre dentro do mesmo ano, mas uma diferença de lançamento ligada ao porte ainda poderia pesar.
- **Faltam mais contas em 2014,** e o Legislativo não aparece em cerca de 15% das declarações daquele ano.
- **Pessoal sem a parte intraorçamentária.** Até a segunda versão, pessoal incluía a contribuição patronal ao regime próprio e a despesa total, não. Agora os dois a excluem.
- **Efeito local.** Vale para diferenças de FPM criadas pelos degraus. Não diz o que aconteceria se o FPM inteiro das pequenas mudasse.
- **O coeficiente de cada cidade foi deduzido do valor pago** e conferido com as planilhas oficiais do TCU de 2014 a 2025 (`coeficientes_tcu_resumo`). Cidades com nota judicial na planilha de população ficaram fora.
- **População do Censo 2010:** foi usada a do resultado do universo, que difere pouco da enviada ao TCU. Só entra nos testes de acúmulo.
- **Contas declaradas pelas prefeituras.** Linhas ausentes de administração, Legislativo, saúde e educação não viram zero. Em assistência, previdência e urbanismo, ausência em declaração entregue conta como zero.
- **O IPS mistura anos de 2010 a 2025.** O indicador de expectativa de vida, de 2010, não pode responder ao FPM recente; a versão sem indicadores sobrepostos o retira.
{_escolas()}
- **Infraestrutura pública** não entrou nesta fase. Foi definida depois, em 1º/01/2027 (relatório técnico único, seção 2.5).

# 10. Próximo passo

- **Fase VII (contrafactuais):** é o passo natural. As simulações podem supor que FPM a mais ou a menos muda a receita sem compensação visível. O repasse para a despesa é incerto e deve entrar como faixa. Não há base aqui para supor ganho social por real transferido, nem para usar estes efeitos em cidades de até 8,5 mil habitantes.

# Referências

1. Monasterio, L. [O FPM e a estranha distribuição da população dos pequenos municípios brasileiros](https://ideas.repec.org/p/ipe/ipetds/1818.html). Ipea, Texto para Discussão 1818, 2013. (Lido o resumo.)
2. Araujo, J.; Mattos, E. [Elasticity of population (mis)reporting in Brazilian municipalities: a census tale](https://www.scielo.br/j/rbe/a/Js8zBWXCLTtxcYH5z7CPQkn/?lang=en). Revista Brasileira de Economia, 75(4), 2021.
3. IBGE. Prévia da população dos municípios com base no Censo 2022, nota metodológica de 28/12/2022 (`raw/ibge/populacao_tcu/previa_censo2022_nota.pdf`).
4. Brasil. [Lei Complementar 165/2019](https://www2.camara.leg.br/legin/fed/leicom/2019/leicomplementar-165-3-janeiro-2019-787590-publicacaooriginal-157210-pl.html). Lei Complementar 198/2023, citada na Fase II.
5. Brasil. Constituição, arts. 29 e 29-A, na redação da [Emenda Constitucional 25/2000](https://www2.camara.leg.br/legin/fed/emecon/2000/emendaconstitucional-25-14-fevereiro-2000-374042-publicacaooriginal-1-pl.html) (os tetos de gasto da Câmara foram alterados depois).
6. Eggers, A.; Freier, R.; Grembi, V.; Nannicini, T. [Regression discontinuity designs based on population thresholds: pitfalls and solutions](https://econpapers.repec.org/RePEc:wly:amposc:v:62:y:2018:i:1:p:210-229). American Journal of Political Science, 62(1), 2018. (Citado pela referência; texto não consultado.)
7. Litschig, S.; Morrison, K. [The impact of intergovernmental transfers on education outcomes and poverty reduction](https://ideas.repec.org/a/aea/aejapp/v5y2013i4p206-40.html). American Economic Journal: Applied Economics, 5(4), 2013. (Lido o manuscrito de fevereiro de 2013.)
8. Métodos: Calonico, Cattaneo e Titiunik (regressão local com correção de viés, pacote `rdrobust`); Cattaneo, Jansson e Ma (densidade, pacote `rddensity`). Citados pelos pacotes usados.
9. Dados: IBGE (populações enviadas ao TCU de 2006 a 2025, Contagem 2007, Censos 2010 e 2022, PIB dos Municípios), Tesouro Nacional (FPM por município e DCA/SICONFI), Ministério da Saúde (SIM e Sinasc, TabNet), Instituto IPS Brasil (IPS 2026).

Hashes e datas de acesso: `manifest/manifest.jsonl`. Como reproduzir: `python3 -I code/run_phase6.py`. A primeira versão está em `relatorios/fase6/versao1_2019_2022/`.
"""
    DEST.mkdir(parents=True, exist_ok=True); p = DEST / "relatorio_tecnico_fase6.md"; p.write_text(txt, encoding="utf-8")
    if shutil.which("pandoc"): subprocess.run(["pandoc", str(p), "-o", str(DEST / "relatorio_tecnico_fase6.docx"), "--resource-path", str(DEST)], check=True)
