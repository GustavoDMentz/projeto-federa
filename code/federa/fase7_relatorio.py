"""Relatório técnico da Fase VII: o texto lê os números das tabelas em processed/fase7/."""
from __future__ import annotations
import shutil, subprocess
import numpy as np
import pandas as pd
from . import config, fase7_dados as D, fase7_fpm as F, fase7_polos as C
from .fase2_figuras import br
from .fase2_relatorio import md

DEST = config.ROOT / "relatorios" / "fase7"; ler = D.ler
sg = lambda v, d=0: (("+" if round(v, d) > 0 else "") + br(0. if round(v, d) == 0 else v, d)).replace("-", "−")
b0, b1, b2 = (lambda v, d=d: br(0. if round(v, d) == 0 else v, d).replace("-", "−") for d in (0, 1, 2))


def _nd(k):
    """Textos da C19 (Rais e deslocamento), lidos de processed/novos_dados/."""
    N = lambda n: pd.read_csv(config.PROCESSED / "novos_dados" / f"{n}.csv")
    if k == "saida": return br(N("rais_saidas").taxa_pct[0], 1)
    if k == "tempo": v = N("deslocamento_resumo").set_index("medida").valor; return f"Pela rede de transporte público do IBGE de 2016, a mediana é de {b0(v.minutos_mediana)} minutos, sem contar esperas, e {b0(v.pop_mais_de_60min_pct)}% dos moradores ficam a mais de 1 hora; {int(v.absorvidas - v.com_caminho)} das {br(v.absorvidas, 0)} cidades não têm caminho registrado."
    s = N("rais_salarios"); f = lambda r, i: br(s[s.regra == r].custo_mi.iloc[i] / 1e3, 1); m, q = "Ao maior valor do grupo", "Ao valor da sede, sem reduzir ninguém"
    return f"Igualar a remuneração por hora dos permanentes ao valor da sede, sem reduzir ninguém, custaria R$ {f(q, 0)} bilhão por ano; ao maior valor do grupo, R$ {f(m, 0)} bilhões. Contando só ocupações com três ou mais pessoas em cada cidade, R$ {f(q, 1)} e R$ {f(m, 1)} bilhão. São contas condicionais, em reais de 2024, para {b0(s.pop_coberta_pct[0])}% da população envolvida, fora da economia simulada. Mostram que a padronização pode consumir boa parte dela ou superá-la. Detalhes em `docs/auditoria/novos_dados/relatorio.md`."


def gerar():
    r = ler("fpm_resumo"); R = r.set_index("cenario"); X = lambda k: R.loc[F.NOMES[k]]; so = ler("fpm_sorteio_pesos"); s0, s1 = so.iloc[0], so.iloc[1]; em = ler("fpm_escala_de_empate").set_index("criterio"); pas = ler("gradual_passado").set_index("destino"); cr = ler("fpm_crescimento_real").set_index("ano"); tr = ler("gradual_trajetorias"); tm = ler("gradual_tempo_ate_igualar"); fb = ler("fpm_fundeb").set_index("cenario"); al = ler("fpm_alcance_da_fase6").set_index("cenario"); fx = ler("fpm_por_faixa"); uf = ler("fpm_por_estado"); q5 = ler("fpm_por_pobreza"); M = ler("fpm_municipios")
    a = ler("compartilhar_resumo"); A = a.iloc[0]; z = ler("fusao_resumo").set_index("cenario"); Z = z.loc["Todas até 5 mil hab."]; Zp = z.iloc[0]; ff = ler("fusao_por_funcao"); f5 = ff[ff.cenario == "Todas até 5 mil hab."].set_index("funcao"); pi = ler("fusao_pec188_criterio").iloc[0]; rx = ler("fusao_referencia_externa"); x5 = rx[rx.cenario == "Todas até 5 mil hab."].set_index("funcao"); el = ler("escala_elasticidades"); ts = ler("compartilhar_sensibilidade"); po = ler("polos_resumo").set_index("cenario"); P = lambda k: po.loc[C.NOMES[k]]; ps = ler("polos_sensibilidade"); qd = ler("economias_quadro"); G = qd.despesa_municipal_bi.iloc[0]
    tx = 100 * ((cr.fpm_real_bi[2025] / cr.fpm_real_bi[2018]) ** (1 / 7) - 1); ac = 100 * (cr.fpm_real_bi[2025] / cr.fpm_real_bi[2018] - 1); vmin, vmax = min(s0.var_ate5mil_min, s1.var_ate5mil_min), max(s0.var_ate5mil_max, s1.var_ate5mil_max); emn, emx = em.vezes_o_custo_da_fase3_para_empatar.min(), em.vezes_o_custo_da_fase3_para_empatar.max(); pq = M[M.pop2025 <= 5000]; nd = 100 * (pq.situacao_com_escala == "perde em 95% ou mais").mean()
    f5s = f5.loc[["Câmara", "Administração"]]; ext = x5.inverso_do_estudo_bi.sum(); L = r.iloc[1:]
    t_res = md(r, dict(cenario="Cenário", ganham="Ganham", perdem="Perdem", muda_de_maos_bi="Muda de mãos (R$ bi)", perdem_mais_20pct_receita="Perdem mais de 20% da receita", fpm_hab_ate5mil="FPM/hab. até 5 mil", fpm_hab_mais_pobre="FPM/hab. no quinto mais pobre", fpm_hab_menos_pobre="No menos pobre", nao_pagam_adm_e_camara="Não pagam administração e Câmara"), dict(ganham=b0, perdem=b0, muda_de_maos_bi=b1, perdem_mais_20pct_receita=b0, fpm_hab_ate5mil=b0, fpm_hab_mais_pobre=b0, fpm_hab_menos_pobre=b0, nao_pagam_adm_e_camara=b0))
    FX = D.FAIXAS; K = ["P1_por_habitante", "P2_necessidades", "P2b_com_escala", "P2d_menos_capacidade", "P3_faixas_novas", "P3_teto4"]; w = fx.pivot(index="faixa", columns="cenario", values="variacao_pct").loc[FX].reset_index(); t_fx = md(w, {"faixa": "Faixa (habitantes)"} | {F.NOMES[k]: n for k, n in zip(K, ("1. Igual por hab.", "2. Necessidades", "2b. Com todo o custo de escala", "2d. Menos capacidade", "3a. Faixas novas", "3b. Teto de 4 vezes"))}, {F.NOMES[k]: lambda v: sg(v) + "%" for k in K})
    t_em = md(em.reset_index(), dict(criterio="Critério", var_sem_escala_pct="Até 5 mil, sem custo de escala", var_escala_inteira_pct="Até 5 mil, com todo o custo", vezes_o_custo_da_fase3_para_empatar="Vezes o custo medido para empatar", var_mais_pobre_sem_escala_pct="Quinto mais pobre, sem custo de escala"), dict(var_sem_escala_pct=lambda v: sg(v) + "%", var_escala_inteira_pct=lambda v: sg(v) + "%", vezes_o_custo_da_fase3_para_empatar=b1, var_mais_pobre_sem_escala_pct=lambda v: sg(v) + "%"))
    g = tr[(tr.destino == "necessidades com metade da escala") & tr.ano.isin([10, 20])]; h = g[g.ano == 10].merge(g[g.ano == 20], on="caminho", suffixes=("", "_20")); t_gr = md(h, dict(caminho="Caminho", distorcao_eliminada_pct="Diferença eliminada em 10 anos (%)", distorcao_eliminada_pct_20="Em 20 anos (%)", fpm_hab_ate5mil="FPM/hab. até 5 mil no ano 10", maior_perda_no_ano_pct_receita="Maior perda num ano (% da receita)", perdem_mais_10pct_acumulado="Perdem mais de 10% da receita até o ano 10"), dict(distorcao_eliminada_pct=b0, distorcao_eliminada_pct_20=b0, fpm_hab_ate5mil=b0, maior_perda_no_ano_pct_receita=b1, perdem_mais_10pct_acumulado=b0))
    gg = lambda c, y: g[(g.caminho == c) & (g.ano == y)].iloc[0]; c2, c4 = "ninguém perde, fundo cresce 2% ao ano", "ninguém perde, fundo cresce 4% ao ano"; te = tm[tm.destino == "necessidades com metade da escala"].set_index("crescimento_real_pct")
    iv = lambda t, k, d=1: [f"{b1(x) if d == 1 else b2(x)} ({b1(y) if d == 1 else b2(y)} a {b1(q) if d == 1 else b2(q)})" for x, y, q in zip(t[k + "_central"], t[k + "_ic_inf"], t[k + "_ic_sup"])]
    u = a.copy(); u["c"], u["m"], u["r1"], u["r"], u["t"] = iv(a, "contabil"), iv(a, "mesma_receita"), iv(a, "realizavel_ano1"), iv(a, "realizavel_ano10"), iv(a, "transicao_unica"); u["cenario"] = [c[0].upper() + c[1:] for c in u.cenario]; t_co = md(u, dict(cenario="Quem entra", municipios="Cidades", grupos="Grupos", adm_bi="Administração hoje (R$ bi)", c="Contábil", m="Com a mesma receita", r1="Realizável, 1º ano", r="Realizável, 10º ano", t="Transição (uma vez)"), dict(municipios=b0, grupos=b0, adm_bi=b1))
    v = z.reset_index(); v["c"], v["r"] = iv(v, "contabil"), iv(v, "realizavel_ano10"); v["s"] = [f"{br(x)} de {br(y)}" for x, y in zip(v.unidades_saldo_negativo, v.unidades_avaliadas)]; t_fu = md(v, dict(cenario="Regra", extintos="Deixam de existir", municipios_depois="Restam", c="Contábil, todas as áreas", r="Realizável, 10º ano", fpm_perdido_bi="FPM que vai para outras", s="Fundidas com saldo negativo", km_p90="Distância à sede, 10% mais longe (km)"), dict(extintos=b0, municipios_depois=b0, fpm_perdido_bi=b1, km_p90=b0))
    y = f5.reset_index(); y["i"] = [b1(x5.inverso_do_estudo_pct[k]) if k in x5.index else "s/d" for k in y.funcao]; y["rz"] = 100 * y.realizavel_ano10_central / y.gasto_bi; t_ar = md(y, dict(funcao="Área", gasto_bi="Gasto hoje (R$ bi)", contabil_pct="Contábil (%)", mesma_receita_pct="Com a mesma receita (%)", rz="Realizável, 10º ano (%)", i="Inverso das emancipações (%)"), dict(gasto_bi=b1, contabil_pct=b1, mesma_receita_pct=b1, rz=b1))
    e = el[el.porte == "até 30,6 mil"].pivot(index="funcao", columns="com_receita", values="economia_ao_dobrar_pct").loc[["Câmara", "Administração", "Saúde", "Educação", "Demais áreas"]].reset_index(); e.columns = ["f", "s", "c"]; t_el = md(e, dict(f="Área", s="Dobrando só a população (%)", c="Dobrando população e receita (%)"), dict(s=b1, c=b1))
    t_po = md(po.reset_index(), dict(cenario="Regra", movimentado_bi="Compensação (R$ bi)", ganham="Ganham", perdem="Perdem", polos_que_ganham="Polos que ganham (de 412)", saldo_ate5mil_hab="Saldo/hab., até 5 mil", saldo_mais_pobre_hab="Saldo/hab., quinto mais pobre", saldo_menos_pobre_hab="Saldo/hab., menos pobre", perdem_mais_2pct_receita="Perdem mais de 2% da receita"), dict(movimentado_bi=b1, ganham=b0, perdem=b0, polos_que_ganham=b0, saldo_ate5mil_hab=sg, saldo_mais_pobre_hab=sg, saldo_menos_pobre_hab=sg, perdem_mais_2pct_receita=b0))
    k = qd[qd.simulacao.isin(["1. Valor igual por habitante", F.NOMES["P2_necessidades"], F.NOMES["P3_teto4"], "4. Compartilhar: até 20 mil hab., grupos de 50 mil", "5. Fundir: Todas até 5 mil hab.", "5. Fundir: Todas até 20 mil hab.", C.NOMES["C1_uso_liquido"]])].copy(); k["rz"] = [("0" if m == 0 else f"{b1(c)} ({b1(i)} a {b1(m)})") for c, i, m in zip(k.realizavel_ano10_bi, k.realizavel_min_bi, k.realizavel_max_bi)]; t_qd = md(k, dict(simulacao="Simulação", economia_contabil_bi="Economia contábil", rz="Cenário do 10º ano, serviços sem mudança", muda_de_maos_bi="Só troca de mãos", realizavel_pct_da_despesa_municipal="Cenário, % da despesa municipal"), dict(economia_contabil_bi=b1, muda_de_maos_bi=b1, realizavel_pct_da_despesa_municipal=b2))
    t_ts = md(ts, dict(suposicao="Suposição (menor a maior valor)", simulacao="Simulação", central="Central", com_o_menor_valor="Com o menor", com_o_maior_valor="Com o maior"), dict(central=b1, com_o_menor_valor=b1, com_o_maior_valor=b1))
    ue = uf[uf.cenario == F.NOMES["P2_necessidades"]].sort_values("variacao_pct"); li = lambda t: ", ".join(f"{i} ({sg(j)}%)" for i, j in zip(t.uf, t.variacao_pct)); qv = lambda c, q: q5[(q5.cenario == F.NOMES[c]) & q5.quinto_de_pobreza.str.startswith(str(q))].iloc[0]
    kk = ff[(ff.cenario == "Todas até 5 mil hab.")]; serv = Z.servicos_pela_curva_com_receita_bi; al2 = al.loc[F.NOMES["P2_necessidades"]]; t4 = X("P3_teto4"); t3 = X("P3_faixas_novas")
    oc = ler("fpm_outros_criterios"); ig = oc[oc.criterio.str.startswith("Parte")].set_index("custo_de_escala"); fxo = ler("p6_parte_fixa", "fase2"); t_oc = md(oc, dict(criterio="Critério acrescentado", custo_de_escala="Custo de escala", parte_ate5mil_no_criterio_pct="Parte das de até 5 mil no critério (%)", var_com_10pct_do_fundo="FPM delas, com 10% do fundo no critério", var_com_30pct_do_fundo="Com 30% do fundo", fatia_do_fundo_para_empatar_pct="Fatia do fundo para empatar com hoje (%)"), dict(parte_ate5mil_no_criterio_pct=b1, var_com_10pct_do_fundo=lambda v: sg(v) + "%", var_com_30pct_do_fundo=lambda v: sg(v) + "%", fatia_do_fundo_para_empatar_pct=b0)).replace("s/d", "nem com 100%")
    mt = ler("fusao_metricas"); mt["medida"] = mt.medida.str.strip(); mx = mt.set_index("medida"); vp, li_, sx, ij, em_, dn_ = (ler(k) for k in ("fusao_valor_presente", "fusao_limiares", "fusao_servicos_extremos", "fusao_incerteza_conjunta", "fusao_emancipacoes", "fpm_perdas_por_denominador")); la = li_[li_.taxa.isna()].limiar_pct.iloc[0]; lv = li_[li_.taxa.notna()].limiar_pct; e_ = em_.set_index("area"); dn2 = dn_.set_index("cenario").loc["P2_necessidades"]; r1c, r2c = mx.loc["Realizável no 10º ano, serviços fixos"], mx.loc["Realizável no 10º ano, serviços pela curva com receita"]
    fxa = lambda x: b1(x.central) + ("" if pd.isna(x.faixa90_inf) else f" ({b1(x.faixa90_inf)} a {b1(x.faixa90_sup)})"); t_mt = "| Conta | O que supõe | R$ bilhões | % do gasto das envolvidas |\n|:---|:---|---:|---:|\n" + "".join(f"| {x.medida} | {x.suposicao} | {fxa(x)}, {x.periodicidade} | {b1(x.pct_do_gasto_das_envolvidas)} |\n" for x in mt.itertuples())
    t_vp = "| Câmara | Serviços das fundidas | Saldo no 10º ano | Valor presente a 3% | a 5% | a 8% |\n|:---|:---|---:|---:|---:|---:|\n" + "".join(f"| {x.camara.replace('Câmara ', '')} | {x.servicos} | {b1(x.saldo_no_10o_ano_bi)} | {b1(x.valor_presente_3pct_bi)} | {b1(x.valor_presente_5pct_bi)} | {b1(x.valor_presente_8pct_bi)} |\n" for x in vp.itertuples())
    t_li = "| Pergunta | Taxa | Economia da Câmara | Aumento dos serviços que zera a conta (%) |\n|:---|---:|:---|---:|\n" + "".join(f"| {x.metrica} | {'' if pd.isna(x.taxa) else b0(100 * x.taxa) + '%'} | {x.camara} | {b2(x.limiar_pct)} |\n" for x in li_.itertuples())
    t_ld = "| Área | Efeito de virar município (%) | Erro-padrão | Distingue-se de zero? | Inverso aritmético (R$ bi) |\n|:---|---:|---:|:---|---:|\n" + "".join(f"| {x.area} | {sg(x.efeito_da_emancipacao_pct, 1)} | {b1(x.erro_padrao_pct)} | {'sim' if x.significativo_a_5pct else 'não'} | {'' if pd.isna(x.inverso_aritmetico_bi) else b1(x.inverso_aritmetico_bi)} |\n" for x in em_.itertuples())
    t_ij = "| Conta | Mediana | Faixa de 90% |\n|:---|---:|---:|\n" + "".join(f"| {x.medida.strip()} | {b1(x.mediana)} | {b1(x.faixa90_inf)} a {b1(x.faixa90_sup)} |\n" for x in ij.itertuples())
    txt = f"""---
title: "Projeto Federa, Fase VII: contrafactuais"
subtitle: "Relatório técnico"
date: "29 de dezembro de 2026"
lang: pt-BR
---

# Resumo

**Mudar a regra do FPM troca o dinheiro de mãos e não gera economia. Compartilhar estruturas ou fundir cidades talvez gere alguma, muito menor do que aparece no papel, e ela some com pequenas altas no custo dos serviços.** Tudo aqui é simulação condicional, não previsão, com o total nacional do fundo parado em R$ {b1(M.fpm_A_atual.sum() / 1e9)} bilhões, o valor de 2025.

- **Cidades de até 5 mil habitantes.** Perdem FPM em todos os 8 mil sorteios de pesos entre população, pobreza e necessidades: de {b0(-vmax)}% a {b0(-vmin)}%. Perdem mesmo quando se aceita todo o custo extra que a Fase III mediu nelas. Para justificar o que recebem hoje, esse custo teria de ser de {b1(emn)} a {b1(emx)} vezes o medido. Só uma parte igual para cada cidade, perto de um terço do fundo, chegaria ao valor atual.
- **Os mais pobres não ganham automaticamente.** O quinto mais pobre da população recebe mais que hoje em só {b0(s1.mais_pobre_ganha_pct_sorteios)}% dos sorteios. Depende do peso dado à pobreza: com valor igual por habitante, perde {b0(-em.var_mais_pobre_sem_escala_pct['Só população'])}%.
- **Redução gradual.** Se o fundo crescer 2% ao ano acima da inflação e todo o ganho for para quem está abaixo do alvo, nenhuma cidade recebe menos que hoje em valor real, e {b0(gg(c2, 10).distorcao_eliminada_pct)}% da diferença some em dez anos. Quem está acima do alvo deixa de receber a sua parte do crescimento.
- **Fusão das cidades de até 5 mil: sem previsão.** A conta teórica dá R$ {b1(Z.contabil_central)} bilhões por ano; com a receita também somada, R$ {b1(Z.mesma_receita_central)} bilhão. Em cenários para o décimo ano, o saldo vai de R$ {b1(r1c.central)} bilhões, se os serviços não mudarem de custo, a R$ {b1(r2c.central)} bilhão, se seguirem a curva com receita. Ele chega a zero se os serviços encarecerem {b1(la)}%. Pela lei atual, as cidades fundidas ainda perderiam R$ {b1(Z.fpm_perdido_bi)} bilhões de FPM para outras do mesmo Estado.
- **Compensação aos polos.** Tira dinheiro das cidades menores e mais pobres e leva às maiores. A Fase IV não achou, na média, polos bancando os vizinhos com recurso próprio, então falta base para uma compensação geral.

**O que está firme e o que não está.** A direção dos resultados do FPM por porte é firme. As economias dependem de suposições sobre serviços, servidores e transição, sem dado observado de fusões no Brasil. Não há base para prever efeito nos indicadores sociais, e nenhum cenário faz isso.

# 1. O que há de novo em relação à Fase II

A Fase II já tinha testado valor igual por habitante, população vezes pobreza, parte fixa e capacidade fiscal. Os cenários 1 e o de pobreza pura daqui repetem exatamente aqueles números, o que foi conferido. O que é novo:

1. **Necessidades além da pobreza:** crianças, idosos, falta de saneamento e analfabetismo, do Censo 2022.
2. **Pesos sorteados**, para mostrar o que não depende da escolha de quem simula.
3. **Custo de escala da Fase III dentro da fórmula**, para dar às cidades pequenas o benefício da dúvida.
4. **Efeito no Fundeb**, que a Fase II deixava de fora.
5. **Transição ano a ano, estruturas compartilhadas, fusões e compensação aos polos.**

**Dados.** FPM creditado em 2025 e receita de 2025 (48 cidades com a de 2024, em reais de 2025; 11 sem receita válida). Gastos das simulações 4 e 5: média de 2019 a 2025, em reais de 2025. Só Boa Esperança do Norte/MT, criada depois do Censo, fica fora das contas de necessidade e mantém o valor atual. Fernando de Noronha não recebe FPM.

# 2. Outras regras para o FPM

## 2.1 Os cenários

**Necessidades (cenário 2).** Um terço do peso vai para a população, um terço para os moradores com até meio salário mínimo por pessoa e um terço, em partes iguais, para crianças, idosos, falta de água, esgoto e coleta de lixo, e analfabetismo. **Esses pesos são uma escolha do estudo.** A seção 2.3 mostra o que muda com outros.

**Custo de escala (2b e 2c).** A Fase III achou que cidades de até 5 mil habitantes gastam 85% a mais por habitante, com resultados parecidos. É uma associação, não um custo de escala medido. O 2b trata essa diferença inteira como se fosse custo; o 2c, a metade. Parte dela pode existir justamente porque o FPM é maior, então o 2b é uma concessão às pequenas.

**Capacidade (2d).** O fundo completa a receita própria e do Estado até um piso por necessidade.

{t_res}
Reais de 2025. "Não pagam administração e Câmara": receita própria mais FPM não cobrem esses gastos.

![Variação do FPM por porte](figuras/f1_variacao_por_porte.png)

{t_fx}
- **As cidades de até 5 mil perdem em todos os cenários.** O menor corte vem do teto de quatro vezes a média por habitante ({sg(t4.var_ate5mil_pct)}%).
- **Quem mais ganha são as cidades acima de 500 mil**, que hoje recebem pouco por morador. O cenário 2d é a exceção: elas arrecadam mais e perdem.
- **A troca seria brusca.** Com necessidades, {b0(X('P2_necessidades').perdem_mais_20pct_receita)} cidades perderiam mais de 20% da receita bruta (com a receita menos a retenção do Fundeb sobre o FPM, seriam {b0(dn2.receita_menos_retencao_do_fpm)}; com a receita média de 2019 a 2025, {b0(dn2.receita_media_2019_2025)}), e {b0(X('P2_necessidades').nao_pagam_adm_e_camara)} não pagariam administração e Câmara com receita própria e FPM. Hoje são {b0(r.nao_pagam_adm_e_camara.iloc[0])}.
- **Entre Estados, no cenário 2,** as maiores quedas são {li(ue.head(5))}. As maiores altas são {li(ue.tail(4)[::-1])}. O caso de Brasília é à parte: ela soma funções de Estado e de município e hoje recebe só como capital.

## 2.2 O Fundeb muda a conta, mas pouco

O Fundeb retém o equivalente a {b1(fb.retencao_pct_do_fpm.iloc[0])}% do FPM creditado e devolve o dinheiro por matrícula, dentro de cada Estado. Quando o FPM vai de um Estado para outro, o Fundeb vai junto. No cenário 1, R$ {b1(fb.fundeb_muda_entre_estados_bi[F.NOMES['P1_por_habitante']])} bilhões mudariam de Estado por esse caminho; no 2, R$ {b1(fb.fundeb_muda_entre_estados_bi[F.NOMES['P2_necessidades']])} bilhões. Só {b0(X('P2_necessidades').muda_de_sinal)} cidades trocariam de lado no cenário 2. A conta mantém as matrículas de hoje e não prevê reação da complementação da União, que amorteceria parte do efeito.

## 2.3 E se os pesos fossem outros?

Foram sorteados 4.000 conjuntos de pesos entre os seis critérios, sem preferência por nenhum, e outros 4.000 com o custo de escala também sorteado, de zero ao valor inteiro da Fase III.

![Sorteio de pesos](figuras/f2_sorteio_de_pesos.png)

![Mapa](figuras/f4_mapa_quem_ganha.png)

- **Até 5 mil habitantes:** com custo de escala sorteado, {b0(nd)}% das cidades perdem em 95% ou mais dos sorteios. A queda do grupo fica, em geral, entre {b0(-s1.var_ate5mil_p97_5)}% e {b0(-s1.var_ate5mil_p2_5)}%.
- **País:** {b0(s1.sempre_perdem)} cidades quase sempre perdem, {b0(s1.sempre_ganham)} quase sempre ganham e, para {b0(s1.depende)}, a resposta depende dos pesos.
- **Quinto mais pobre:** a variação vai de {sg(s1.var_mais_pobre_p2_5)}% a {sg(s1.var_mais_pobre_p97_5)}%. O FPM atual já dá mais por habitante às áreas pobres, porque muitas são cidades pequenas ou médias do Norte e do Nordeste.

{t_em}
A coluna "vezes o custo" responde a uma pergunta direta: quanto o custo extra das pequenas teria de ser maior que o medido para que elas recebessem, por aquele critério, o que já recebem. Se o custo medido bastasse, o número seria 1. **Em nenhum critério ele basta.**

**E critérios que favorecem cidade pequena?** Três ficaram fora do sorteio e foram testados à parte: território, população rural e uma parte igual para cada cidade.

{t_oc}
- **Território e população rural não mudam a conclusão.** Mesmo com 30% do fundo em cada um, as de até 5 mil perderiam mais da metade.
- **A parte igual por cidade é o que sustenta o valor atual.** Para empatar, ela teria de levar de {b0(ig.fatia_do_fundo_para_empatar_pct["inteiro"])}% a {b0(ig.fatia_do_fundo_para_empatar_pct["nenhum"])}% do fundo, ou de R$ {b1(ig.valor_por_cidade_para_empatar_mi["inteiro"])} a {b1(ig.valor_por_cidade_para_empatar_mi["nenhum"])} milhões por cidade. O custo fixo de administração e Câmara medido na Fase II é de R$ {b1(fxo.fixo_mi.min())} a {b1(fxo.fixo_mi.max())} milhões.

**A hipótese das minicidades.** Que elas são muito beneficiadas pelo FPM fica **sustentada também depois de descontar pobreza, necessidades e custo de escala**. O que explica o valor atual é a escolha de garantir um piso igual a toda cidade, não a necessidade medida. Isso é sobre a distribuição do dinheiro. Não diz que o dinheiro seja mal gasto nem que cortá-lo seja boa política: a Fase VI não conseguiu medir o efeito dele nessas cidades.

# 3. Reduzir a diferença aos poucos

Três caminhos: trocar um pouco a cada ano, limitar a perda anual a uma parte da receita, ou congelar em termos reais quem está acima do alvo e dar o crescimento do fundo aos demais. A Lei Complementar 198/2023 já usa a primeira ideia, com redutor de 10 pontos por ano [1]. O alvo da tabela é o cenário 2c.

{t_gr}
![Redução gradual](figuras/f3_reducao_gradual.png)

- **Sem perda para ninguém:** com o fundo crescendo 4% ao ano, {b0(gg(c4, 10).distorcao_eliminada_pct)}% da diferença some em dez anos. "Não perder" aqui é manter o valor corrigido pela inflação. As cidades acima do alvo deixam de receber a parte delas no crescimento.
- **O fundo já cresceu mais que isso.** De 2018 a 2025, o FPM creditado subiu {b0(ac)}% acima da inflação, ou {b1(tx)}% ao ano, com anos de queda no meio. Parte veio das parcelas extras criadas no período. Não há garantia de que se repita.
- **O que teria acontecido:** se aquele crescimento tivesse ido só para quem estava abaixo do alvo, {b0(pas.distorcao_eliminada_pct['necessidades com metade da escala'])}% da diferença atual não existiria, e nenhuma cidade receberia menos que em 2018. As de até 5 mil teriam ficado em R$ {b0(pas.fpm_hab_ate5mil['necessidades com metade da escala'])} por habitante, e não em R$ {b0(pas.fpm_hab_ate5mil['como foi'])}.
- **O fim é lento.** Com 2% ao ano, a cidade mediana entre as que estão acima do alvo levaria {b0(te.anos_mediana_quem_perderia[2.])} anos para chegar a ele. Uma em cada dez levaria mais de {b0(te.anos_p90[2.])}.

**Duas mudanças pequenas na lei atual.** Criar faixas de coeficiente 0,2 (até 3.396 habitantes) e 0,4 (até 6.792) move R$ {b1(t3.muda_de_maos_bi)} bilhões, dentro de cada Estado, e corta {b0(-t3.var_ate5mil_pct)}% do FPM das cidades de até 5 mil. Um teto de quatro vezes a média nacional por habitante move R$ {b1(t4.muda_de_maos_bi)} bilhões e atinge {b0(t4.perdem)} cidades. As duas deixariam centenas de cidades com perda acima de 20% da receita ({b0(t3.perdem_mais_20pct_receita)} e {b0(t4.perdem_mais_20pct_receita)}) se valessem de uma vez.

# 4. Economia contábil e cenários realizáveis

Antes das simulações 4 e 5, é preciso separar três contas que costumam aparecer como se fossem uma só.

1. **Contábil.** Supõe que o grupo passaria a gastar, por habitante, como uma cidade do tamanho somado. É a conta que aparece no debate público.
2. **Com a mesma receita.** Quando cidades se juntam, somam população **e** receita. A Fase II mostrou que o gasto administrativo acompanha a receita. Descontando isso, o ganho de escala encolhe.
3. **Realizável.** Do anterior, só o que cabe no tempo. O gasto com pessoal cai apenas com saídas sem reposição (de 2% a 5% ao ano). Os outros gastos capturam de 50% a 100% do ganho, em três anos. Há custo de transição. Na Câmara, a faixa vai da curva com receita até a soma das Câmaras que deixam de existir, menos as cadeiras novas, porque ali a estrutura some de uma vez. **Essas faixas são suposições**, mas a Rais 2024 mede {_nd("saida")}% de saídas ao ano entre os administrativos permanentes das cidades envolvidas, dentro da faixa.

Quanto se economiza quando uma cidade de até 30,6 mil habitantes dobra de tamanho:

{t_el}
**Mais da metade do ganho de escala aparente acompanha o dinheiro, e não só o tamanho.** Em saúde, educação e demais áreas, com população e receita dobrando juntas, o ganho fica perto de zero ou some. Por isso o cenário principal só conta administração e Câmara. **Isso supõe que os serviços não mudam de custo**, o que a seção 6.3 põe à prova.

# 5. Compartilhar estruturas administrativas

Cidades vizinhas do mesmo Estado, a até 60 km da sede do grupo, dividem o apoio administrativo: contabilidade, compras, pessoal, sistemas e cadastro. Prefeitos, secretários e Câmaras continuam. Supõe-se que de 30% a 70% do gasto com administração possa ser dividido e que coordenar o grupo custe de 2% a 10% da parte dividida.

{t_co}
R$ bilhões por ano, em reais de 2025; entre parênteses, a faixa de 90% dos sorteios.

- **O ganho é positivo a partir de alguns anos, mas pequeno:** R$ {b1(A.realizavel_ano10_central)} bilhão no décimo ano, ou {b1(100 * A.realizavel_ano10_central / A.adm_bi)}% do que essas cidades gastam com administração.
- **No primeiro ano, o mais provável é não economizar.** Há ainda o custo de transição, pago uma vez.
- **Nenhuma cidade perde FPM**, porque nenhuma deixa de existir.
- **{b0(A.sozinhos)} cidades ficaram sem grupo**, por falta de vizinha que coubesse nos limites de distância e de tamanho do grupo.
- **O que a literatura diz.** Uma revisão estatística de estudos de vários países encontra vantagem de custo na cooperação entre municípios quando a população é pequena [2]. Não achei estudo que meça isso para a administração de consórcios brasileiros.

# 6. Fundir municípios

## 6.1 Quatro regras

A primeira é a da PEC 188/2019: cidades de até 5 mil habitantes cujos impostos próprios (IPTU, ISS e ITBI) ficam abaixo de 10% da receita vão para a vizinha com melhor índice, no máximo três por vizinha [3]. **Essa proposta foi arquivada em dezembro de 2022** [4]; entra só como regra de exemplo. Nas outras três, cidades abaixo do tamanho mínimo se juntam à vizinha mais próxima do mesmo Estado até alcançá-lo.

{t_fu}
R$ bilhões por ano. "Saldo negativo": a perda de FPM é maior que a economia realizável.

**Conferência.** Na regra da PEC, a simulação extingue {b0(Zp.extintos)} cidades, incorporadas por {b0(Zp.unidades_novas)}. A Confederação Nacional de Municípios estimou, em 2019, 1.217 e 702, com perda de FPM de cerca de R$ 7 bilhões da época [5]. Outras {b0(pi.sem_vizinho_ou_vaga)} cumprem o critério e não têm vizinha com vaga.

![Contábil e realizável](figuras/f5_contabil_e_realizavel.png)

## 6.2 Por que a conta encolhe

Fusão das cidades de até 5 mil habitantes, em % do gasto de cada área nas cidades envolvidas:

{t_ar}
- **O cenário principal supõe que só administração e Câmara encolhem.** Se saúde, educação e demais áreas seguissem a curva com receita, o total cairia R$ {b1(-serv)} bilhão, para perto de R$ {b1(Z.realizavel_ano10_central + serv)} bilhão.
- **Fora do Brasil**, a reforma da Dinamarca reduziu o custo administrativo por habitante [7], mas não o gasto total [8]. Na Saxônia, unir distritos grandes também não reduziu o gasto [11].

## 6.3 As contas lado a lado, e quando a economia some

*Seção refeita depois da auditoria (correções C04, C05 e C14; achados A11, N2, N4, N5 e N6).*

{t_mt}
**São perguntas diferentes, não estimativas da mesma coisa.** A primeira ignora a receita. A segunda inclui os serviços. As do décimo ano dependem do que se supõe para eles. Nenhuma foi observada numa fusão real.

**O que acontece em 20 anos** (R$ bilhões de 2025, já com a transição):

{t_vp}
**Quanto os serviços precisam encarecer para a economia sumir?** Há duas respostas, porque há duas perguntas:

{t_li}
A primeira linha olha um ano só, já com tudo implantado. As outras somam 20 anos, com transição e anos iniciais fracos, e por isso o limite é menor.

- **Serviços podem encarecer.** Levar saúde e educação de todos ao maior gasto por morador de cada grupo custaria R$ {b1(sx.mudanca_bi.iloc[0])} bilhões por ano. Levar todos ao da sede mudaria a conta em R$ {b1(sx.mudanca_bi.iloc[1])} bilhões, com corte nas absorvidas. São extremos aritméticos, não previsões. Igualar salários, transporte e distância não têm dado para medir.
- **A Câmara é um terço do ganho** e, no cenário principal, some no primeiro ano. Na prática há mandatos em curso; a tabela mostra o que muda esperando quatro anos.
- **As áreas não variam sozinhas.** Reestimando as cinco juntas, com sorteio de Estados:

{t_ij}
## 6.4 O que se sabe do caminho contrário

Lima e Leite [6] compararam áreas que viraram município nos anos 1990 com áreas que tentaram e não conseguiram. **Todos os resultados de gasto publicados, e o do FPM:**

{t_ld}
- **A versão anterior deste relatório citava só administração e Legislativo.** Com essas duas áreas, o inverso aritmético dá R$ {b1(ext)} bilhão. Com a despesa total, R$ {b1(e_.inverso_aritmetico_bi['Despesa total'])} bilhões. A frase que usava o primeiro número para apoiar a nossa conta foi retirada.
- **Nenhum dos dois mede a economia de uma fusão.** O FPM por habitante das cidades novas subiu {b0(e_.efeito_da_emancipacao_pct['FPM por habitante'])}%, então parte do gasto maior segue o dinheiro. Parte pode ser serviço que antes faltava. E desfazer uma cidade décadas depois não é o contrário de criá-la: servidores, prédios e contratos ficam.

## 6.5 O FPM perdido não é economia

Duas cidades de coeficiente 0,6 viram uma de 0,6. Como a cota de cada Estado é fixa, o que elas deixam de receber vai para as outras do mesmo Estado. Na fusão até 5 mil, são R$ {b1(Z.fpm_perdido_bi)} bilhões, repartidos entre {b0(Z.outras_que_ganham)} cidades. **Em {b0(Z.unidades_saldo_negativo)} de {b0(Z.unidades_avaliadas)} fusões, a perda de FPM supera a economia do cenário com serviços sem mudança.** Quem recebe também gasta: não há por que esperar queda no gasto municipal do país. Para os moradores dessas cidades, a fusão pela lei atual seria um mau negócio, salvo se a lei preservasse a soma das cotas.

**Distância.** {b0(Z.pop_absorvida_a_mais_de_30km_pct)}% dos moradores absorvidos ficariam a mais de 30 km da nova sede, em linha reta. {_nd("tempo")} O custo desse deslocamento não está na conta.

**Salários.** {_nd("salarios")}

# 7. Compensar os polos regionais

A base são as 14 milhões de internações reais de 2024 da Fase IV e a despesa dos hospitais das prefeituras. "Recurso próprio" é o que o polo pagou depois dos repasses do SUS e do Estado. **O valor que o SUS paga não é o custo econômico**; serve só para dar peso às internações.

{t_po}
![Compensação aos polos](figuras/f6_compensacao_aos_polos.png)

- **É troca de mãos, com soma zero.** Nenhuma versão gera economia.
- **As pequenas e as mais pobres pagam em todas as versões.** Na 6a, as cidades de até 5 mil pagariam R$ {b0(-P('C1_uso_liquido').saldo_ate5mil_hab)} por habitante ao ano.
- **Cobrar a despesa inteira (6b) contaria dinheiro duas vezes**, porque parte dela já foi paga pelo SUS e pelo Estado.
- **Só {b0(P('C5_fundo_so_excesso').polos_acima_das_parecidas)} dos 412 polos gastam mais recurso próprio em saúde que cidades parecidas.** Na média, gastam R$ {b0(-P('C5_fundo_so_excesso').excesso_medio_dos_polos_hab)} a menos por habitante. Uma compensação limitada a eles (6e) custaria R$ {b1(P('C5_fundo_so_excesso').movimentado_bi)} bilhões, ou {b1(P('C5_fundo_so_excesso').pct_do_fpm)}% do FPM.
- **Outras formas de medir** (peso das internações, todos os hospitais, sem fluxos entre Estados) mantêm o sinal do saldo em {b0(ps.mesmo_sinal_da_conta_principal_pct.min())}% ou mais das cidades.
- Hospitais estaduais e federais ficam fora: não são despesa da prefeitura.

# 8. Quadro final: papel, realidade e troca de mãos

{t_qd}
R$ bilhões por ano. A despesa das prefeituras é de R$ {b0(G)} bilhões por ano. **Mesmo a fusão mais radical simulada, de todas as cidades abaixo de 20 mil habitantes, renderia menos de 1% disso no cenário com serviços sem mudança.**

**Quais suposições mais pesam na economia realizável do décimo ano (R$ bilhões):**

{t_ts}

# 9. O que dá para dizer sobre os efeitos

A Fase VI mediu, em cidades de 8,5 a 61 mil habitantes, que 10% a mais de FPM elevam a receita em 2,9% e, no modelo da segunda versão, a despesa em 2,1%. O valor da despesa é provisório: muda com o modelo e o período. Ganho no IPS não foi detectado. Usar isso aqui exige ficar perto do que foi medido: mesmo porte e mudança de até 33%.

- **No cenário 2, só {b0(al2.no_porte_e_tamanho)} cidades ({b0(al2.pct_dos_municipios)}%) cumprem as duas condições.** Nelas, R$ {b1(al2.fpm_muda_bi)} bilhões de FPM a mais ou a menos mudariam a despesa em cerca de R$ {b1(al2.despesa_muda_bi)} bilhões ({b1(al2.despesa_muda_ic_inf)} a {b1(al2.despesa_muda_ic_sup)}), praticamente um para um. **Essa conta usa o modelo da segunda versão e herda a incerteza dele.**
- **Nenhuma cidade de até 8,5 mil habitantes entra**, e são elas as mais afetadas.
- **Nenhum ganho ou perda social foi simulado.** Não haver ganho medido com dinheiro a mais não garante que cortes grandes sejam inofensivos.

# 10. Hipóteses

| Hipótese | Resultado |
|:--------------------------------------------|:------------------------------------------------|
| As minicidades recebem mais FPM do que pobreza, necessidades e custo de escala explicam | **Sustentada** em todos os 8 mil sorteios, e também com território e população rural |
| O custo fixo de administração e Câmara explica o que elas recebem | **Rejeitada**: seria preciso um valor igual por cidade de {b0(ig.valor_por_cidade_para_empatar_mi['inteiro'] / fxo.fixo_mi.max())} a {b0(ig.valor_por_cidade_para_empatar_mi['nenhum'] / fxo.fixo_mi.min())} vezes o custo fixo medido |
| Distribuir por necessidade ajuda os mais pobres | **Depende dos pesos**: acontece em {b0(s1.mais_pobre_ganha_pct_sorteios)}% dos sorteios |
| Só dá para corrigir tirando dinheiro de alguém | **Rejeitada, se o fundo crescer**; leva anos ou décadas |
| Mudar a regra do FPM gera economia | **Rejeitada**: só muda quem recebe |
| Fundir cidades pequenas economiza o que a curva de custo indica | **Sem apoio**: com a receita também somada, sobra perto de {b0(100 * Z.mesma_receita_central / Z.contabil_central)}% da conta teórica. Quanto uma fusão real renderia não está identificado |
| O FPM que as fundidas deixam de receber é economia | **Rejeitada**: vai para outras cidades do Estado |
| Compartilhar rende tanto quanto fundir | **Incerta**: valores próximos por real de administração, com suposições diferentes |
| Os polos precisam de compensação geral | **Não sustentada** com estes dados; {b0(P('C5_fundo_so_excesso').polos_acima_das_parecidas)} casos merecem exame |

# 11. Limitações

- **Simulação não é previsão.** Os cenários mantêm população, arrecadação própria, matrículas e demais transferências de 2025. Prefeituras e contribuintes reagiriam, sobretudo no 2d, que premia quem arrecada menos.
- **Pesos das necessidades e parte compartilhável são escolhas**, mostradas em faixas. As faixas de economia são de 90% e só refletem as incertezas listadas.
- **O custo de escala vem de comparação entre cidades**, não de experimento. A Fase III não separou escala de dinheiro disponível, e a curva "com a mesma receita" também é associação, não prova de causa.
- **Regra legal.** A fusão usa a regra pura do FPM, sem proteções nem decisões judiciais. As cotas de ICMS e outras transferências das cidades fundidas não foram recalculadas.
- **Cadeiras de vereador:** usa o máximo permitido pela Constituição para cada população [9]; o número real pode ser menor.
- **Igualar salários entre as cidades fundidas** poderia custar mais. Não há dado para medir. A seção 6.3 mostra quanto bastaria para a economia sumir.
- **Vizinhança** pela malha simplificada do IBGE, e distância em linha reta entre os centros dos territórios, não entre as sedes.
- **Compensação aos polos:** só internações do SUS de 2024. Ambulatório e escolas não entram; pares de cidades entre Estados (1,3%) são estimados.
- **Infraestrutura pública** não entrou nesta fase. Foi definida depois, em 1º/01/2027 (relatório técnico único, seção 2.5).
- **O que melhoraria os resultados:** a regra salarial que valeria depois da fusão e dados melhores de servidores temporários, que a Rais registra pela metade; e contas de cidades que de fato se fundiram, que não existem no Brasil recente.

# 12. O que falta dos entregáveis do projeto

Situação de 29/12/2026. A lista atual está no relatório técnico único, anexo A.

| Entregável | Situação |
|:------------------------------|:--------------------------------------------------------------|
| Base nacional em Parquet e CSV | Pronta (Fase I), sem infraestrutura pública |
| Código reproduzível | Pronto, um programa por fase |
| Manifesto de fontes e hashes | Pronto |
| Relatório técnico com referências | Um por fase, da II à VII; falta juntar em um só |
| Análise de sensibilidade | Feita em cada fase; falta o resumo único |
| Registro de limitações e hipóteses rejeitadas | Em cada relatório e em `docs/bloqueios_e_limitacoes.md` |
| Relatório executivo | Pronto |
| Painel interativo com mapas e rankings | Pronto |
| Fichas individuais dos municípios | **Faltam**; a Fase V fez as dos 20 primeiros do IPS |

# Referências

1. Brasil. [Lei Complementar 198/2023](https://www2.camara.leg.br/legin/fed/leicom/2023/leicomplementar-198-28-junho-2023-794386-publicacaooriginal-168282-pl.html).
2. Bel, G.; Sebő, M. [Does inter-municipal cooperation really reduce delivery costs?](https://diposit.ub.edu/dspace/handle/2445/173331). Urban Affairs Review, 57(1), 2021.
3. [Texto da PEC 188/2019](https://www.epsjv.fiocruz.br/sites/default/files/files/%40correiosabia%20-%20PEC%20188_2019%20-%20Pacto-Federativo.pdf), art. 115 proposto para o ADCT, em cópia publicada pela EPSJV/Fiocruz.
4. Senado Federal. [Tramitação da PEC 188/2019](https://www25.senado.leg.br/web/atividade/materias/-/materia/139704).
5. Estudo da Confederação Nacional de Municípios, [noticiado em 3/12/2019](https://istoedinheiro.com.br/municipios-podem-perder-r-7-bi-com-fusoes-e-extincoes).
6. Lima, R. C. A.; Leite, V. M. B. [The effect of emancipating municipalities on local public finances: evidence for Brazil](https://publicacoes.tesouro.gov.br/index.php/cadernos/article/download/127/106). Cadernos de Finanças Públicas, edição especial, 2021.
7. Blom-Hansen, J.; Houlberg, K.; Serritzlew, S. [Size, democracy, and the economic costs of running the political system](https://ideas.repec.org/a/wly/amposc/v58y2014i4p790-803.html). American Journal of Political Science, 58(4), 2014.
8. Blom-Hansen, J.; Houlberg, K.; Serritzlew, S.; Treisman, D. [Jurisdiction size and local government policy expenditure](https://ideas.repec.org/a/cup/apsrev/v110y2016i04p812-831_00.html). American Political Science Review, 110(4), 2016.
9. Brasil. [Emenda Constitucional 58/2009](https://www2.camara.leg.br/legin/fed/emecon/2009/emendaconstitucional-58-23-setembro-2009-591351-publicacaooriginal-116418-pl.html), art. 29, IV.
10. Dados: Tesouro Nacional (FPM por município, DCA/SICONFI de municípios e Estados), IBGE (Censo 2022, estimativas de 2024 e 2025, malha municipal), Ministério da Saúde (SIH/SUS, TabNet). Fases I a VI deste projeto.

11. Roesel, F. [Do mergers of large local governments reduce expenditures?](https://ideas.repec.org/p/ces/ifowps/_224.html). ifo Working Paper 224, 2016. (Lido o resumo.)

A referência 6 foi lida por inteiro na revisão posterior à auditoria. As demais, de 1 a 9, foram lidas por leitor de páginas, que resume o texto; das 2, 7 e 8, só o resumo. Confira os números citados no original antes de publicar. Hashes e datas de acesso: `manifest/manifest.jsonl`. Como reproduzir: `python3 -I code/run_phase7.py`.
"""
    DEST.mkdir(parents=True, exist_ok=True); p = DEST / "relatorio_tecnico_fase7.md"; p.write_text(txt, encoding="utf-8")
    if shutil.which("pandoc"): subprocess.run(["pandoc", str(p), "-o", str(DEST / "relatorio_tecnico_fase7.docx"), "--resource-path", str(DEST)], check=True); _ajustar(DEST / "relatorio_tecnico_fase7.docx")


def _ajustar(p):
    """Margens menores e letra menor nas tabelas, para os títulos das colunas não quebrarem no meio da palavra."""
    try: import docx
    except ImportError: return
    from docx.shared import Cm, Pt
    d = docx.Document(str(p))
    for x in d.sections: x.left_margin = x.right_margin = Cm(1.6); x.top_margin = x.bottom_margin = Cm(1.8)
    for t in d.tables:
        for c in t._cells:
            for q in c.paragraphs:
                for r in q.runs: r.font.size = Pt(7.5 if len(t.columns) > 6 else 9)
    for i in d.inline_shapes:
        if i.width > Cm(10): k = Cm(17.4) / i.width; i.width, i.height = int(i.width * min(k, 1.45)), int(i.height * min(k, 1.45))
    d.save(str(p))
