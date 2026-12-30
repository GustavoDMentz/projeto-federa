"""Relatório técnico da Fase II: o texto lê os números das tabelas em processed/fase2/."""
from __future__ import annotations
import json, shutil, subprocess
import pandas as pd
from . import config
from .fase2_dados import OUT
from .fase2_figuras import br

DEST = config.ROOT / "relatorios" / "fase2"
r = lambda n: pd.read_parquet(OUT / f"{n}.parquet")


def md(df, cols, fmt):
    t = "| " + " | ".join(cols.values()) + " |\n|" + "|".join([":" + "-" * 26] + ["-" * 11 + ":"] * (len(cols) - 1)) + "|\n"
    for _, x in df.iterrows():
        t += "| " + " | ".join(fmt.get(c, str)(x[c]) if pd.notna(x[c]) else "s/d" for c in cols) + " |\n"
    return t


def gerar():
    R = json.loads((OUT / "resultados_chave.json").read_text()); i0 = lambda v: br(v); d1 = lambda v: br(v, 1); d2 = lambda v: br(v, 2); d3 = lambda v: br(v, 3); pc = lambda v: br(100 * v) + "%"; p1 = lambda v: br(v, 1) + "%"
    an, fx = r("p1_fpm_por_habitante_ano"), r("p1_fpm_por_habitante_faixa").set_index("faixa"); conc = r("p5_concentracao").set_index("faixa"); dep = r("p4_dependencia_faixa").set_index("faixa")
    m2, c2 = r("p2_modelos"), r("p2_capacidade_faixa").set_index("faixa"); uf = r("p3_cota_por_estado").set_index("uf"); prot = r("p3_acima_da_regra").set_index("ano"); sit = r("p3_situacao").set_index("ano"); sal = r("p3_salto_conjunto")
    dens = r("p3_concentracao_nos_limites"); fix = r("p6_parte_fixa").set_index("quantil"); adm = r("p6_custo_faixa").set_index("faixa"); ela = r("p6_elasticidades").set_index(["modelo", "variavel"]); ex = r("p6_excesso_e_parte_fixa").set_index("grupo")
    cob = r("p7_cobertura_faixa").set_index("faixa"); m7 = r("p7_modelos_painel").set_index(["modelo", "variavel"]); cen, sens = r("cenarios_resumo"), r("cenarios_sensibilidade"); pf, pu = r("cenarios_por_faixa"), r("cenarios_por_estado"); val = r("conferencia_regra_vs_pago").set_index("grupo")
    a25 = an[an.ano == 2025].iloc[0]; C = cen.set_index(cen.cenario.str[:1]); p5, p500, f3 = "até 5 mil", "mais de 500 mil", "17 a 30,6 mil"
    ig = "igual à regra"; ac = "acima da regra (proteção ou decisão judicial)"; pct = lambda a: 100 * sit.loc[a, ig] / (sit.loc[a, ig] + sit.loc[a, ac] + sit.loc[a, "abaixo da regra"])
    dn = lambda pop, lim, h=2.0: dens[dens.populacao.str.contains(pop) & (dens.limites == lim) & (dens.janela_pct == h)].iloc[0]
    ce, es = dn("Censo", "limites legais"), dn("estimativa 2021", "limites legais"); plc = dens[dens.populacao.str.contains("Censo") & dens.limites.str.startswith("placebo") & (dens.janela_pct == 2)]
    b = lambda nome, v="lpop": m2[(m2.modelo == nome) & (m2.variavel == v)].iloc[0]; mC = "C: população + PIB, renda, urbanização, densidade, Estado"
    s25, s24 = [sal[(sal.ano == a) & (sal.janela_pct == 10)].iloc[0] for a in (2025, 2024)]; s22 = sal[(sal.ano == 2022) & (sal.janela_pct == 10)].iloc[0]
    e = lambda n, v="lpop": ela.loc[(n, v)]; t7 = lambda n, v: m7.loc[(n + " (efeitos fixos de município e ano)", v)]
    X = pf.pivot(index="faixa", columns="cenario", values="variacao_pct").loc[list(fx.index)].reset_index(); X.columns.name = None
    ufv = lambda n: pu[pu.cenario == n].sort_values("variacao_pct")
    lista = lambda t: ", ".join(f"{a} ({'+' if v > 0 else ''}{br(v)}%)" for a, v in zip(t.uf, t.variacao_pct))
    txt = f"""---
title: "Projeto Federa, Fase II: federalismo fiscal dos municípios"
subtitle: "Relatório técnico"
date: "28 de dezembro de 2026"
lang: pt-BR
---

# Resumo

**As cidades muito pequenas recebem muito mais FPM por habitante do que as outras, e só uma parte dessa diferença é explicada pelo custo fixo da máquina.** Em 2025, os {i0(ex.municipios['até 5 mil'])} municípios de até 5 mil habitantes tinham {d1(conc.populacao_pct[p5])}% da população e receberam {d1(conc.fpm_pct[p5])}% do FPM. O município mediano desse grupo recebeu, em média, R$ {i0(fx.fpm_pc_mediana[p5])} por habitante ao ano; o mediano acima de 500 mil habitantes, R$ {i0(fx.fpm_pc_mediana[p500])}.

Três achados pedem cuidado antes de qualquer conclusão:

- **A pobreza não está concentrada nas menores.** Em até 5 mil habitantes, {pc(fx.pobreza_mediana[p5])} dos moradores do município mediano vivem com até meio salário mínimo por pessoa. Entre 17 e 30,6 mil, são {pc(fx.pobreza_mediana[f3])}.
- **Dividir o FPM só pela população também não ajuda os mais pobres.** O valor por habitante no quinto mais pobre da população cairia de R$ {i0(C.fpm_pc_quinto_mais_pobre['A'])} para R$ {i0(C.fpm_pc_quinto_mais_pobre['4'])}, e {i0(C.perdem_mais_20pct_receita['4'])} municípios perderiam mais de 20% da receita corrente.
- **O Censo 2022 tem um acúmulo de municípios logo acima dos limites do FPM.** Há {i0(ce.acima)} municípios até 2% acima e {i0(ce.abaixo)} até 2% abaixo. Isso compromete o desenho de regressão descontínua previsto para a Fase VI quando ele usar essa população.

Tudo neste relatório é descritivo. Nenhum resultado é estimativa causal, e nada aqui mede a qualidade da gestão.

# 1. Dados e regra do FPM

**FPM.** A Fase II usa a série "FPM por município" do Tesouro Nacional (Transferências Obrigatórias da União), com todos os meses de 2018 a novembro de 2026 e 5.570 municípios. Ela resolve a lacuna de nove meses anotada na Fase I. O valor é o creditado, já sem a retenção do FUNDEB e com as parcelas extras de 1%. A mediana da razão entre o FPM líquido declarado na DCA e essa série é 1,000 em todos os anos. Fernando de Noronha não recebe FPM.

**Receitas e despesas.** Vêm da DCA/SICONFI coletada na Fase I. Foram ignoradas {R['n_exc_ma']} declarações de município e ano em que a receita corrente ou a despesa total era menor que um terço ou maior que o triplo da mediana do próprio município. Um caso é Varginha/MG, com R$ 12,6 bilhões declarados em 2022. A lista está em `declaracoes_anomalas_excluidas`.

**Regra legal.** O total se divide em 10% para as capitais, 86,4% para o interior e 3,6% para a Reserva, que reúne municípios do interior com mais de 142.632 habitantes [1, 2, 7]. No interior, cada Estado tem uma participação fixa [3, 6], e a cota de cada município depende do coeficiente da sua faixa de população, de 0,6 a 4,0 [2, 6]. Desde 2024, quem perdeu coeficiente com o Censo 2022 mantém parte do ganho antigo, com redutor de 10 pontos percentuais por ano [4, 5].

**Que população vale em cada ano.** O coeficiente de um ano usa a população que o IBGE enviou ao TCU no ano anterior: estimativas de 2018 a 2021 para o FPM de 2019 a 2022, Censo 2022 para 2024, estimativas de 2024 e 2025 para 2025 e 2026. O ano de 2023 ficou fora desta parte porque teve duas regras: os coeficientes de 2022, por decisão do STF na ADPF 1.043 [8], e os novos a partir de julho [9].

**Conferência.** As tabelas do TCU por município não puderam ser baixadas. Por isso o coeficiente foi deduzido do valor pago e comparado com a regra. Ela reproduz o pagamento, com erro menor que 1%, em {d1(pct(2022))}% dos municípios do interior em 2022 e em {d1(pct(2025))}% em 2025. Quase todos os demais receberam acima da faixa. No motor usado nos cenários, 25 das 27 capitais têm a mesma razão entre regra e pagamento ({d3(val.razao_mediana['capitais'])}); as exceções são Boa Vista e Teresina, as duas que o TCU lista com decisão judicial [6].

# 2. As sete perguntas

## 2.1 Como o FPM por habitante se distribui

![FPM por habitante, receita corrente por habitante e pobreza por faixa de população](figuras/f1_fpm_receita_pobreza.png)

{md(fx.reset_index(), dict(faixa='Faixa (habitantes)', municipios='Municípios', fpm_pc_p10='FPM/hab. 10% menores', fpm_pc_mediana='Mediana', fpm_pc_p90='10% maiores', receita_corrente_pc_mediana='Receita corrente/hab.', pobreza_mediana='Até 1/2 SM'), dict(municipios=i0, fpm_pc_p10=i0, fpm_pc_mediana=i0, fpm_pc_p90=i0, receita_corrente_pc_mediana=i0, pobreza_mediana=pc))}
R$ de 2025, média de 2019 a 2025 sem 2023 (não há população oficial).

- O Gini do FPM por habitante, ponderado pela população, ficou entre {d3(an.gini_hab.min())} e {d3(an.gini_hab.max())} em todos os anos. A faixa de população responde por cerca de {i0(a25.theil_entre_faixas_pct)}% da desigualdade medida pelo índice de Theil.
- O que mais pesa abaixo de 10.188 habitantes é o piso: todos recebem o coeficiente 0,6, tenham mil ou dez mil moradores.
- Entre os municípios do interior, o FPM por habitante quase não acompanha a pobreza (correlação de Spearman de {d2(R['sp_fpm_pobreza'])}); acompanha o porte ({d2(R['sp_fpm_pop'])}).
- A receita corrente total por habitante nas menores é cerca do dobro da observada nas demais faixas. As faixas acima de 30 mil habitantes ficam próximas entre si, e o menor valor muda de faixa conforme o ano, entre 30 e 156 mil.

## 2.2 População e capacidade fiscal

{md(c2.reset_index(), dict(faixa='Faixa', propria_pc_mediana='Receita própria/hab.', pib_pc_mediano='PIB/hab.', propria_sobre_pib='Própria ÷ PIB', transf_estados_pc='Transf. do Estado/hab.', desvio_do_previsto_sem_populacao_pct='Desvio do previsto'), dict(propria_pc_mediana=i0, pib_pc_mediano=i0, propria_sobre_pib=lambda v: br(100 * v, 1) + '%', transf_estados_pc=i0, desvio_do_previsto_sem_populacao_pct=lambda v: ('+' if v > 0 else '') + br(v) + '%'))}
"Desvio do previsto" compara a receita própria com a esperada para o PIB, a renda, a urbanização, a densidade e o Estado do município.

- A relação não é uma reta: a menor arrecadação própria por habitante está entre 10 e 30 mil moradores, não nas menores.
- Com PIB, renda, urbanização, densidade e Estado iguais, dobrar a população se associa a {i0(100 * (2 ** b(mC).coef - 1))}% a mais de receita própria por habitante (elasticidade {d2(b(mC).coef)}, IC 95% de {d2(b(mC).ic_inf)} a {d2(b(mC).ic_sup)}). Esse modelo explica {i0(100 * b(mC).r2)}% da variação.
- Dentro do grupo de até 10.188 habitantes, a população sozinha não se associa à arrecadação por habitante (elasticidade {d2(b('C, até 10.188 hab.').coef)}, IC de {d2(b('C, até 10.188 hab.').ic_inf)} a {d2(b('C, até 10.188 hab.').ic_sup)}). A base econômica pesa mais que o tamanho.
- As pequenas ficam de 4% a 8% abaixo do previsto. Isso é compatível com menor esforço de cobrança, mas também com menos imóveis e serviços tributáveis; estes dados não separam as duas coisas.

## 2.3 Saltos nos limites dos coeficientes

![Coeficiente implícito no valor pago, 2025](figuras/f2_degraus_coeficiente.png)

- Os degraus existem e seguem a lei. Um habitante a mais no limite de 10.188 eleva o coeficiente de 0,6 para 0,8, ou 33%. Em 2025, um degrau de 0,2 valia R$ {d1(uf.valor_do_degrau_0_2.median() / 1e6)} milhões no Estado mediano.
- Na média dos 15 primeiros limites, a regra daria um salto de {i0(100 * (2.718281828 ** s25.salto_regra_log - 1))}% em 2025. O salto efetivamente pago foi de {i0(100 * (2.718281828 ** s25.salto_pago_log - 1))}% (IC 95% de {i0(100 * (2.718281828 ** s25.ic_inf - 1))}% a {i0(100 * (2.718281828 ** s25.ic_sup - 1))}%), porque muitos logo abaixo do limite conservam coeficiente antigo. Em 2024 foi de {i0(100 * (2.718281828 ** s24.salto_pago_log - 1))}%, e em 2022, de {i0(100 * (2.718281828 ** s22.salto_pago_log - 1))}%.
- Receberam acima da faixa {i0(prot.municipios[2022])} municípios em 2022, {i0(prot.municipios[2024])} em 2024 e {i0(prot.municipios[2025])} em 2025, num total de R$ {d1(prot.valor_acima_da_regra_mi[2025] / 1e3)} bilhões em 2025. São proteções legais e decisões judiciais; os dados de pagamento não separam uma da outra. O Senado contou 744 beneficiados pela LC 198/2023 [9], número próximo do deduzido aqui para 2024.
- **O Estado pode pesar mais que o degrau.** Um município de até 10.188 habitantes recebeu R$ {d1(uf.valor_coef_0_6['RR'] / 1e6)} milhões em Roraima e R$ {d1(uf.valor_coef_0_6['AL'] / 1e6)} milhões em Alagoas, porque a participação de cada Estado é fixa.

![FPM de um município com coeficiente 0,6, por Estado](figuras/f8_cota_por_estado.png)

**Acúmulo no Censo 2022.** Somando os 15 primeiros limites, há {i0(ce.acima)} municípios até 2% acima e {i0(ce.abaixo)} até 2% abaixo. Na estimativa de 2021 eram {i0(es.acima)} e {i0(es.abaixo)}. Em limites falsos, deslocados 5% e 10%, os dois lados do Censo ficam parecidos (razão entre {d2(plc.razao.min())} e {d2(plc.razao.max())}). O padrão é forte, mas os dados não dizem a causa: pode vir de contestações, de esforço local maior para completar a coleta onde faltava pouco ou de outro mecanismo. Não autoriza acusar nenhum município.

![Municípios por distância ao limite de faixa](figuras/f9_concentracao_nos_limites.png)

## 2.4 Dependência de transferências

{md(dep.reset_index(), dict(faixa='Faixa', fpm_sobre_receita='FPM ÷ receita', transferencias_sobre_receita='Transferências ÷ receita', propria_sobre_receita='Própria ÷ receita', pct_municipios_fpm_acima_50='FPM > 50% da receita', pct_municipios_propria_abaixo_10='Própria < 10%'), dict(fpm_sobre_receita=pc, transferencias_sobre_receita=pc, propria_sobre_receita=pc, pct_municipios_fpm_acima_50=p1, pct_municipios_propria_abaixo_10=p1))}
As duas últimas colunas são a proporção de municípios. As demais são do município mediano, com receitas brutas de 2019 a 2025.

- No município mediano do país, {i0(100 * dep.transferencias_sobre_receita['Brasil'])}% da receita corrente vem de transferências correntes de todas as origens ({i0(100 * r('p4_uniao_e_estado').mediana.iloc[0])}% diretamente da União e do Estado; o resto é quase todo Fundeb), e em {i0(dep.pct_municipios_propria_abaixo_10['Brasil'])}% dos municípios a receita própria fica abaixo de 10%.
- A dependência do FPM é um traço das pequenas. A dependência de transferências em geral vai muito além delas: acima de 500 mil habitantes ainda é de {i0(100 * dep.transferencias_sobre_receita[p500])}%.

## 2.5 Concentração por faixa

![Participação de cada faixa na população, no FPM e na receita própria](figuras/f4_concentracao.png)

- Até 5 mil habitantes: {d1(conc.populacao_pct[p5])}% da população, {d1(conc.fpm_pct[p5])}% do FPM e {d1(conc.receita_propria_pct[p5])}% da receita própria. Recebem {d1(conc.fpm_sobre_populacao[p5])} vezes a sua fatia da população.
- Mais de 500 mil: {d1(conc.populacao_pct[p500])}% da população, {d1(conc.fpm_pct[p500])}% do FPM e {d1(conc.receita_propria_pct[p500])}% da receita própria.
- Na receita corrente total a distância encolhe: {d1(conc.receita_sobre_populacao[p5])} vezes a fatia da população nas menores e {d2(conc.receita_sobre_populacao[p500])} nas maiores.

## 2.6 Custos administrativos fixos

![Administração e Legislativo por habitante e como parte da despesa](figuras/f6_custo_administrativo.png)

- Administração e Legislativo custam R$ {i0(adm.admleg_pc_mediana[p5])} por habitante no município mediano de até 5 mil moradores e R$ {i0(adm.admleg_pc_mediana[p500])} acima de 500 mil. A parte da despesa total vai de {i0(100 * adm.admleg_sobre_despesa[p5])}% a {i0(100 * adm.admleg_sobre_despesa[p500])}%.
- Em municípios de até 20 mil habitantes, a parte fixa estimada é de R$ {d1(fix.fixo_mi[.5])} milhões por ano (IC 95% de {d1(fix.fixo_ic_inf[.5])} a {d1(fix.fixo_ic_sup[.5])}) no caso típico e de R$ {d1(fix.fixo_mi[.1])} milhões ({d1(fix.fixo_ic_inf[.1])} a {d1(fix.fixo_ic_sup[.1])}) entre os 10% de menor custo. Para 5 mil moradores, ela equivale a {i0(fix.parte_fixa_pct_5mil[.5])}% do gasto administrativo típico.
- Há ganho de escala: com renda, urbanização, densidade, idade e Estado iguais, 10% mais população se associa a {d1(100 * (1.1 ** e('Administração + Legislativo').coef - 1))}% mais gasto administrativo e a {d1(100 * (1.1 ** e('Saúde').coef - 1))}% em saúde e {d1(100 * (1.1 ** e('Educação').coef - 1))}% em educação.
- **Isto não prova que o custo seja inevitável.** Quando a receita corrente entra no modelo, o gasto administrativo dos municípios de até 30.564 habitantes acompanha a receita (elasticidade {d2(e('Administração + Legislativo, com receita corrente, até 30.564 hab.', 'lrec').coef)}) e deixa de crescer com a população ({d2(e('Administração + Legislativo, com receita corrente, até 30.564 hab.').coef)}). Parte do que parece custo fixo pode ser gasto que segue o dinheiro disponível.
- **Comparação com o FPM.** Os municípios de até 5 mil habitantes receberam em 2025 R$ {d1(ex.excesso_bi['até 5 mil'])} bilhões acima do que teriam com valor igual por habitante. A parte fixa somada deles seria de R$ {d1(ex.fixo_p10_bi['até 5 mil'])} a {d1(ex.fixo_mediana_bi['até 5 mil'])} bilhões, ou {i0(ex.fixo_p10_pct_do_excesso['até 5 mil'])}% a {i0(ex.fixo_mediana_pct_do_excesso['até 5 mil'])}% desse excedente. O restante aparece em mais gasto por habitante nas outras áreas: em saúde, R$ {i0(adm.saude_pc[p5])} contra R$ {i0(adm.saude_pc[f3])} entre 17 e 30,6 mil; saúde e educação também perdem escala, então mais gasto não significa mais serviço.

## 2.7 Arrecadação própria e despesa

{md(cob.reset_index(), dict(faixa='Faixa', propria_sobre_despesa='Própria ÷ despesa total', propria_sobre_admleg='Própria ÷ (administração + Legislativo)', pct_nao_cobre_admleg='Municípios que não cobrem'), dict(propria_sobre_despesa=pc, propria_sobre_admleg=pc, pct_nao_cobre_admleg=p1))}
- Em {i0(R['p7_nao_cobrem'])} de {i0(R['p7_n'])} municípios ({i0(R['p7_pct'])}%), a receita própria de 2019 a 2025 não paga a administração e o Legislativo. Neles vivem {i0(R['p7_pop_nao_cobrem_pct'])}% da população.
- Ao longo do tempo, no mesmo município, 10% a mais de transferências se associa a {d1(100 * (1.1 ** t7('Despesa total, todos', 'transf').coef - 1))}% a mais de despesa, e 10% a mais de receita própria, a {d1(100 * (1.1 ** t7('Despesa total, todos', 'prop').coef - 1))}%. As transferências são muito maiores, o que já faz a diferença esperada; não é prova de que um dinheiro seja gasto pior que o outro.
- Com mais transferências, o investimento cresce proporcionalmente mais ({d1(100 * (1.1 ** t7('Investimentos, todos', 'transf').coef - 1))}% para cada 10%) que o gasto administrativo ({d1(100 * (1.1 ** t7('Administração + Legislativo, todos', 'transf').coef - 1))}%). O investimento também oscila mais e depende de convênios, que podem elevar os dois lados ao mesmo tempo.

# 3. Cenários de distribuição do FPM

Todos repartem os mesmos R$ {d2(C.total_bi['A'])} bilhões creditados em 2025. O programa confere que a diferença no total é menor que R$ 1 em cada cenário.

1. **Regra atual sem proteções:** faixas, cotas estaduais, capitais e Reserva como na lei, com a população do IBGE e sem proteções ou decisões judiciais.
2. **Sem degraus:** igual ao 1, com coeficiente que sobe de forma contínua.
3. **Mesma cota em todos os Estados:** igual ao 1, sem participação estadual fixa.
4. **Valor igual por habitante:** todo o fundo dividido pela população de 2025.
5. **População e pobreza:** peso igual à população vezes a proporção de moradores com até meio salário mínimo.
6. **Parte fixa e por habitante:** R$ {d1(R['fixo_S6'] / 1e6)} milhões para cada município (custo fixo dos 10% mais enxutos) e o restante por habitante.
7. **Completar a capacidade fiscal:** o FPM completa receita própria mais transferências do Estado até um piso comum, de R$ {i0(R['G'])} por habitante.

![Variação do FPM por faixa em cada cenário](figuras/f7_cenarios_por_faixa.png)

{md(cen, dict(cenario='Cenário', ganham='Ganham', perdem='Perdem', pop_perde_mi='Pop. que perde (mi)', valor_redistribuido_pct='FPM que muda de mãos', perdem_mais_20pct_receita='Perdem mais de 20% da receita', fpm_pc_quinto_mais_pobre='FPM/hab. no quinto mais pobre', fpm_pc_quinto_menos_pobre='No quinto menos pobre'), dict(ganham=i0, perdem=i0, pop_perde_mi=d1, valor_redistribuido_pct=p1, perdem_mais_20pct_receita=i0, fpm_pc_quinto_mais_pobre=i0, fpm_pc_quinto_menos_pobre=i0))}
"Quinto mais pobre" reúne os municípios com maior proporção de moradores até meio salário mínimo, somando 20% da população.

**Quem ganha e quem perde**

- **Tirar as proteções (1)** redistribui {d1(C.valor_redistribuido_pct['1'])}% do fundo. Ganham {i0(C.ganham['1'])} municípios, pouco cada um, e perdem {i0(C.perdem['1'])}.
- **Tirar também os degraus (2)** muda pouco no agregado: comparado ao cenário 1, só {d1(R['s2_vs_s1_pct'])}% do fundo troca de mãos. Os degraus criam injustiça entre vizinhos, mas não são a origem da diferença entre portes.
- **Igualar os Estados (3)** move {d1(R['s3_vs_s1_pct'])}% em relação ao cenário 1. Frente a hoje, as maiores altas são {lista(ufv('S3_cota_nacional').tail(4).iloc[::-1])} e as maiores quedas, {lista(ufv('S3_cota_nacional').head(4))}. No Norte há também perda de decisões judiciais, que suaviza a alta no Amazonas.
- **Valor igual por habitante (4)** tira {i0(-X.S4_por_habitante[0])}% do FPM das cidades de até 5 mil moradores e quase triplica o das maiores de 500 mil. Ganham só {i0(C.ganham['4'])} municípios, mas neles vivem {i0(C.pop_ganha_mi['4'])} milhões de pessoas.
- **População e pobreza (5)** eleva o valor no quinto mais pobre para R$ {i0(C.fpm_pc_quinto_mais_pobre['5'])}. Maiores quedas: {lista(ufv('S5_pop_pobreza').head(3))}.
- **Parte fixa (6)** reduz o choque nas pequenas, mas elas ainda perderiam {i0(-X.S6_fixo_mais_habitante[0])}%. Mesmo com o dobro da parte fixa, {i0(sens[sens.cenario.str.contains('dobro')].perdem.iloc[0])} municípios perdem.
- **Completar a capacidade fiscal (7)** é o que mais reduz a desigualdade de receita por habitante (Gini de {d2(C.gini_receita_corrente_por_hab['A'])} para {d2(C.gini_receita_corrente_por_hab['7'])}) e o que mais redistribui. Favorece as faixas do meio. Pode desestimular a arrecadação própria, porque quem arrecada mais recebe menos.

Hoje, {i0(C.nao_cobrem_admleg_com_propria_e_fpm['A'])} municípios não cobrem administração e Legislativo com receita própria mais FPM. Seriam {i0(C.nao_cobrem_admleg_com_propria_e_fpm['4'])} no cenário 4 e {i0(C.nao_cobrem_admleg_com_propria_e_fpm['6'])} no 6.

## Sensibilidade

{md(sens, dict(cenario='Variação', ganham='Ganham', perdem='Perdem', valor_redistribuido_pct='FPM que muda de mãos', perdem_mais_20pct_receita='Perdem mais de 20% da receita', fpm_pc_quinto_mais_pobre='FPM/hab. no quinto mais pobre'), dict(ganham=i0, perdem=i0, valor_redistribuido_pct=p1, perdem_mais_20pct_receita=i0, fpm_pc_quinto_mais_pobre=i0))}
O sentido dos resultados não muda com a população do Censo, com a manutenção dos 10% das capitais nem com metade ou o dobro da parte fixa. O tamanho muda.

# 4. Hipóteses testadas

| Hipótese | Resultado |
|:--|:--|
| Cidades muito pequenas são muito beneficiadas pelo FPM | **Sustentada** para o valor por habitante e, em menor grau, para a receita total por habitante |
| O FPM maior das pequenas acompanha a pobreza | **Rejeitada:** a correlação é próxima de zero, e a faixa mais pobre é a de 17 a 30,6 mil |
| O custo fixo da máquina explica o FPM extra das pequenas | **Rejeitada como explicação principal:** cobre de {i0(ex.fixo_p10_pct_do_excesso['até 5 mil'])}% a {i0(ex.fixo_mediana_pct_do_excesso['até 5 mil'])}% do excedente até 5 mil habitantes |
| Os degraus são a principal fonte da diferença entre portes | **Rejeitada:** sem eles, só {d1(R['s2_vs_s1_pct'])}% do fundo muda de mãos |
| Valor igual por habitante favorece os mais pobres | **Rejeitada:** o quinto mais pobre receberia menos por habitante |
| Pequenas arrecadam pouco só por serem pequenas | **Rejeitada:** até 10.188 habitantes, a base econômica se associa à arrecadação, e o tamanho não |
| Municípios pequenos são ineficientes | **Não testada:** é tema da Fase III |

# 5. Limitações

- As tabelas do TCU por município não foram baixadas (o site está fora dos liberados neste ambiente). Coeficientes e proteções foram deduzidos dos pagamentos. As faixas, percentuais e regras foram lidos no texto das normas e conferidos contra o valor pago.
- As proteções da LC 198/2023 e as decisões judiciais aparecem somadas. O IBGE divulga a lista de decisões que lhe foram comunicadas, mas ela pode não conter todas.
- O FPM de 2026 vai até novembro e entra só na análise dos degraus.
- Os cenários são contas de primeira rodada. Não incluem o efeito sobre o FUNDEB, que retém 20% do FPM regular, nem reações de prefeituras e contribuintes.
- A perda "sobre a receita" compara FPM líquido com receita corrente bruta, o que subestima um pouco o peso da perda.
- Função 04 (Administração) não é registrada do mesmo modo em todos os municípios. Parte da diferença entre eles é contábil.
- {i0((~r('cenarios_municipios').ano_dca.notna()).sum())} municípios ficaram sem receita válida em 2024 e 2025 e não entram nas contas de perda sobre a receita. Brasília e Fernando de Noronha não têm DCA municipal. Boa Esperança do Norte/MT não tem dados do Censo e mantém o FPM atual nos cenários que dependem deles.
- As médias por habitante misturam estimativas anteriores ao Censo (2019 a 2021) com população posterior. O padrão por faixa (mais FPM, receita e gasto administrativo por habitante nas menores) aparece em cada ano isolado.
- Pobreza é a proporção de moradores com renda domiciliar por pessoa de até meio salário mínimo no Censo 2022, não a linha do CadÚnico.

# 6. O que isto indica para as próximas fases

- **Fase VI:** a regressão descontínua não deve usar o Censo 2022 nos limites sem tratar o acúmulo. As estimativas de 2018 a 2021 não mostram o mesmo padrão. São o primeiro caminho a testar, com os exames de manipulação previstos no projeto.
- **Fase III:** comparar eficiência exige separar custo de escala, preço do Estado na regra do FPM e escolha de gasto. O gasto administrativo por habitante sozinho não serve como medida de eficiência.

# Referências

1. Brasil. Código Tributário Nacional, art. 91 (Lei 5.172/1966).
2. Brasil. [Decreto-Lei 1.881/1981](https://www2.camara.leg.br/legin/fed/declei/1980-1987/decreto-lei-1881-27-agosto-1981-367463-publicacaooriginal-1-pe.html).
3. Brasil. Lei Complementar 62/1989 e Resolução TCU 242/1990, citadas na referência 6.
4. Brasil. [Lei Complementar 91/1997, texto atualizado](https://www2.camara.leg.br/legin/fed/leicom/1997/leicomplementar-91-22-dezembro-1997-363615-normaatualizada-pl.pdf), com a redação da LC 165/2019 e da LC 198/2023.
5. Brasil. [Lei Complementar 198/2023](https://www2.camara.leg.br/legin/fed/leicom/2023/leicomplementar-198-28-junho-2023-794386-publicacaooriginal-168282-pl.html).
6. TCU. [Decisão Normativa 213/2024](https://portal.tcu.gov.br/data/files/F8/17/39/E6/D79739100FB48339F18818A8/FPM-2025%20DNT2024_213.pdf) (FPM 2025) e [Decisão Normativa 207/2023](https://portal.tcu.gov.br/data/files/B9/80/52/AE/7211C8108DD885A8F18818A8/FPM-2024%20DNT%202023_207.pdf) (FPM 2024).
7. TCU. [Critérios do FPM para 2025](https://portal.tcu.gov.br/imprensa/noticias/tcu-define-criterios-para-distribuicao-do-fundo-de-participacao-dos-municipios-em-2025.htm).
8. TCU. [Suspensão da Decisão Normativa 201/2022](https://portal.tcu.gov.br/imprensa/noticias/tcu-oficializa-suspensao-dos-efeitos-da-decisao-normativa-que-aprovou-calculo-dos-coeficientes-do-fundo-de-participacao-dos-municipios.htm), em cumprimento à ADPF 1.043.
9. Senado Federal. [Boletim Legislativo 106](https://www12.senado.leg.br/publicacoes/estudos-legislativos/tipos-de-estudos/boletins-legislativos/bol106), sobre a LC 198/2023.
10. Tesouro Nacional. [Transferências Obrigatórias da União por Município](https://www.tesourotransparente.gov.br/ckan/dataset/transferencias-obrigatorias-da-uniao-por-municipio) e SICONFI, Declaração de Contas Anuais.
11. IBGE. [Estimativas de População](https://ftp.ibge.gov.br/Estimativas_de_Populacao/), Censo Demográfico 2022 e PIB dos Municípios.

Hashes e datas de acesso: `manifest/manifest.jsonl`. Como reproduzir: `python3 -I code/run_phase2.py`.
"""
    DEST.mkdir(parents=True, exist_ok=True); f = DEST / "relatorio_tecnico_fase2.md"; f.write_text(txt, encoding="utf-8")
    if shutil.which("pandoc"):
        subprocess.run(["pandoc", f.name, "-o", "relatorio_tecnico_fase2.docx"], cwd=DEST, check=True)
