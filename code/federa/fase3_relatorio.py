"""Relatório técnico da Fase III: o texto lê os números das tabelas em processed/fase3/."""
from __future__ import annotations
import json, shutil, subprocess
import numpy as np
from . import config
from .fase2_figuras import br
from .fase2_relatorio import md
from .fase3_dados import OUT, ler
from .fase3_figuras import METODOS
from .fase3_modelos import FXN

DEST = config.ROOT / "relatorios" / "fase3"


def gerar():
    K = json.loads((OUT / "resultados_chave.json").read_text()); z = lambda s: s[1:] if s.startswith("-") and not s.strip("-0,") else s; bz = lambda v, d=0: z(br(v, d)); d0, d1, d2 = (lambda v: bz(v)), (lambda v: bz(v, 1)), (lambda v: bz(v, 2)); sg = lambda v, d=2: ("+" if round(v, d) > 0 else "") + bz(v, d); p5, p500 = FXN[0], FXN[-1]
    iv = lambda r, a="ic_inf", b="ic_sup", d=2: f"{bz(r[a], d)} a {bz(r[b], d)}"; R = {"ips": "IPS publicado", "ips_restrito": "IPS sem sobreposição", "servicos": "Serviços municipais"}
    b = ler("base_analise_fase3"); a = b[b.na_amostra]; dic = ler("ips_dicionario_sobreposicao"); rep = ler("ips_reproducao_componentes").set_index("componente"); reg = ler("reg_gasto"); P = lambda y, n: reg[(reg.resultado == y) & reg.especificacao.str.startswith(n) & (reg.tabela == "principal")].iloc[0]
    dc = ler("decomposicao_sobreposicao").set_index("resultado"); por = ler("porte_faixas").set_index(["resultado", "comparacao", "faixa"]); ce = ler("custo_escala"); ca = ce[ce.comparacao.str.contains("ambiente")].set_index("faixa"); cf = ler("custo_por_funcao").set_index("funcao"); jan = ler("sens_janela_2023_2025").set_index("medida")
    gm = ler("gam_retorno_marginal").set_index(["resultado", "percentil_gasto"]); ga = ler("gam_ajuste").set_index("resultado"); rt = ler("retornos_trechos").set_index(["resultado", "grupo", "trecho"]); h = ler("hierarquico").set_index("resultado"); hs = ler("hierarquico_estados")
    mo = ler("espacial_moran").set_index(["resultado", "vizinhos"]); es = ler("espacial_modelos").set_index(["modelo", "resultado", "vizinhos"]); sf = ler("sfa_modelos"); ef = ler("eficiencia_por_faixa").set_index(["metodo", "faixa"]); se = ler("dea_segunda_etapa").set_index("variavel"); sn = ler("dea_sensibilidade"); co = ler("concordancia_metodos").set_index(["metodo_1", "metodo_2"]); st = ler("estabilidade_posicoes").set_index("metodo"); E = ler("eficiencia_municipios"); n = len(a)
    X = lambda m, v=0: sf[(sf.modelo == m) & (sf.distribuicao == "exponencial")].iloc[0]; c1 = np.log(1.1); m10 = lambda r: f"{sg(c1 * r['coef'])} ({iv({'ic_inf': c1 * r['ic_inf'], 'ic_sup': c1 * r['ic_sup']})})"
    mi = lambda r: f"{sg(c1 * r['coef'])} ponto, IC de {iv({'ic_inf': c1 * r['ic_inf'], 'ic_sup': c1 * r['ic_sup']})}"; rb = ler("retornos_blocos").set_index("bloco"); fc = ler("sens_faixa_comum_de_gasto").set_index("resultado")
    tab_reg = "| Especificação | " + " | ".join(R.values()) + " |\n|:" + "-" * 40 + "|" + "|".join(["-" * 20 + ":"] * 3) + "|\n" + "".join(f"| {e} | " + " | ".join(m10(P(y, e[:1])) for y in R) + " |\n" for e in ("1. Só o gasto", "2. + população", "3. + condições atuais e Estado", "4. + condições de 2010", "5. Só condições de 2010 e Estado"))
    q = lambda y, c, f: por.loc[(y, c, f)]; mg = "com controles e mesmo gasto"
    tab_porte = "| Faixa (habitantes) | Municípios | Gasto a mais para os mesmos resultados | Serviços, mesmo gasto | IPS sem sobreposição, mesmo gasto |\n|:" + "-" * 24 + "|" + "|".join(["-" * 16 + ":"] * 4) + "|\n" + "".join(f"| {f} | {d0(q('servicos', mg, f).municipios)} | " + (" | ".join(["referência"] * 3) if f == "20 a 50 mil" else f"{sg(ca.mqo_pct[f], 0)}% ({iv(ca.loc[f], d=0)}) | {sg(q('servicos', mg, f).dif)} ({iv(q('servicos', mg, f))}) | {sg(q('ips_restrito', mg, f).dif)} ({iv(q('ips_restrito', mg, f))})") + " |\n" for f in FXN)
    tab_ef = "| Faixa (habitantes) | " + " | ".join(("DEA: gasto", "DEA: resultado", "Ordem-m", "SFA: resultado", "SFA: custo")) + " |\n|:" + "-" * 24 + "|" + "|".join(["-" * 12 + ":"] * 5) + "|\n" + "".join(f"| {f} | " + " | ".join(br(100 * ef.media[m, f], 0 if m == "dea_insumo" else 1) for m in ("dea_insumo", "dea_produto", "ordem_m", "sfa_producao", "sfa_custo")) + " |\n" for f in FXN)
    st2 = st.loc[["dea_produto", "dea_insumo", "sfa_producao", "sfa_custo", "sfa_ips"]].reset_index(); st2["nome"] = st2.metodo.map(METODOS); st2["permanencia_no_quinto_superior"] *= 100
    sn2 = sn.assign(ate=100 * sn[p5], ref=100 * sn["20 a 50 mil"], gr=100 * sn["100 a 500 mil"]); hu = hs[hs.resultado == "ips_restrito"].inclinacao_gasto; exc = b[~b.na_amostra & (b.motivo_exclusao == "")]
    sob = dic[dic.no_restrito == 0]; e5, eB = es.loc[("erro espacial", "ips_restrito", 6)], es.loc[("erro espacial", "servicos", 6)]; T = lambda y, g, t: rt.loc[(y, g, t)]; ra = lambda v: f"{br(v.pontos_por_mil_reais, 2)} ({iv(v)})"
    dmo, dmu, dsu, drg, dpo = ler("diferencial_modelos"), ler("diferencial_mundos_simulados"), ler("diferencial_suporte").set_index("variavel"), ler("diferencial_receita_e_gasto"), ler("diferencial_base_populacional").set_index("base")
    tab_dif = "| Modelo | Diferença até 5 mil (%) | IC 95% | Leitura |\n|:---|---:|:---|:---|\n" + "".join(f"| {x.modelo} | {br(x.diferenca_pct, 1)} | {br(x.ic_inf, 1)} a {br(x.ic_sup, 1)} | {x.leitura} |\n" for x in dmo.itertuples())
    tab_mun = "| Mundo simulado | Custo extra inevitável de verdade | Sem controle (%) | Com receita (%) | Com FPM (%) |\n|:---|---:|---:|---:|---:|\n" + "".join(f"| {x.mundo} | {x.custo_extra_inevitavel_pct}% | {br(x.sem_controle, 1)} | {br(x.com_receita, 1)} | {br(x.com_fpm, 1)} |\n" for x in dmu.itertuples())
    txt = f"""---
title: "Projeto Federa, Fase III: eficiência do gasto público municipal"
subtitle: "Relatório técnico"
date: "28 de dezembro de 2026"
lang: pt-BR
---

# Resumo

**Gastar mais por habitante quase não se associa a resultados sociais melhores, quando se comparam municípios em condições parecidas.** No IPS publicado há uma associação pequena: 10% mais gasto por habitante correspondem a {sg(c1 * P('ips', '4').coef)} ponto. Ela desaparece quando se retiram do índice dois indicadores de emprego formal com ensino superior, que contam também os servidores das prefeituras.

**Municípios pequenos são menos eficientes? Estes dados não respondem.** O que eles mostram são duas associações:

- **Gasto por habitante maior.** Com os mesmos resultados, as mesmas condições sociais e o mesmo Estado, os municípios de até 5 mil habitantes gastam {d0(ca.mqo_pct[p5])}% a mais por habitante que os de 20 a 50 mil (IC 95% de {iv(ca.loc[p5], d=0)}%). É a associação mais firme do relatório. Não mede desperdício, ineficiência nem custo inevitável de ser pequena.
- **Resultado menor com o mesmo gasto não foi detectado.** As estimativas para as pequenas são: {sg(q('servicos', mg, p5).dif)} ponto em serviços municipais (IC de {iv(q('servicos', mg, p5))}) e {sg(q('ips_restrito', mg, p5).dif)} no IPS sem sobreposição (IC de {iv(q('ips_restrito', mg, p5))}).
- **A causa da diferença não é identificável aqui.** Escala, dinheiro disponível e necessidades não medidas andam juntos. A seção 3.1 mostra por que acrescentar receita, FPM ou população ao modelo não separa essas causas.

**Os retornos diminuem, mas só para os serviços municipais.** Até R$ {d0(T('servicos', 'todos', 'baixo').ate)} por habitante ao ano, cada R$ 1.000 a mais se associa a {br(T('servicos', 'todos', 'baixo').pontos_por_mil_reais, 2)} ponto. Acima disso, a associação é próxima de zero.

**As posições individuais não são confiáveis.** Os métodos ordenam os municípios de formas diferentes, e o intervalo da posição de um município típico na fronteira estocástica cobre {d0(st.largura_mediana['sfa_producao'])} dos 100 percentis. Este relatório não traz ranking.

Tudo aqui é associação. Nenhum número é efeito causal nem mede a qualidade de uma gestão.

# 1. Dados

**Amostra.** {d0(n)} dos 5.571 municípios. Ficaram fora Brasília e Fernando de Noronha (sem declaração municipal de contas), Boa Esperança do Norte/MT (sem IPS) e cinco municípios instalados depois do Censo 2010{'' if exc.empty else f' e {len(exc)} com dado de gasto por função ausente'}.

**Gasto.** Despesa liquidada total, sem as intraorçamentárias, por habitante, em reais de 2025. É a média de 2019 a 2025, sem 2023 (não há população oficial) e sem as 91 declarações anômalas da Fase II. O município mediano gasta R$ {d0(a.gasto.median())} por habitante ao ano.

**Condições anteriores ao gasto.** O projeto pede controle das condições preexistentes. Foram baixados do Censo 2010 (IBGE): alfabetização, renda mediana, domicílios com até meio salário mínimo por pessoa, urbanização, água por rede e esgoto por rede ou fossa séptica.

**Datas do IPS 2026.** Os 57 indicadores têm anos de referência entre 2010 e 2025 [1]. A maioria é de 2023 a 2025. O gasto médio de 2019 a 2025 é, portanto, anterior ou simultâneo ao resultado, e não estritamente anterior.

## 1.1 Um erro de rótulos no arquivo do IPS

**A exportação oficial em CSV do site do IPS Brasil 2026 traz oito colunas com o nome trocado.** São cinco de meio ambiente e três de Justiça. A coluna "Áreas Verdes Urbanas", por exemplo, contém as emissões de CO₂ por habitante.

A prova é aritmética. Com os limites do relatório metodológico [1], cada componente pode ser refeito a partir dos seus indicadores. Com os rótulos do arquivo, o componente de meio ambiente é reproduzido com R² de {br(rep.r2_exportacao['Qualidade do Meio Ambiente'], 3)}; com os rótulos corrigidos, {br(rep.r2_corrigido['Qualidade do Meio Ambiente'], 4)}. Em Direitos Individuais, sobe de {br(rep.r2_exportacao['Direitos Individuais'], 3)} para {br(rep.r2_corrigido['Direitos Individuais'], 4)}. Os mínimos, medianas e máximos publicados também só batem com a correção.

A base da Fase I herdou os rótulos trocados nessas oito colunas. **O IPS, as dimensões e os componentes não são afetados**, e a Fase II não usou esses indicadores. A tabela de correção está em `ips_dicionario_sobreposicao`.

Nove dos doze componentes são reproduzidos com R² acima de 0,995. As exceções são Educação Superior ({br(rep.r2_corrigido['Acesso à Educação Superior'], 3)}), Segurança Pessoal ({br(rep.r2_corrigido['Segurança Pessoal'], 2)}, porque as categorias exatas não são publicadas) e Liberdades Individuais ({br(rep.r2_corrigido['Liberdades Individuais e de Escolha'], 2)}, sem explicação encontrada).

## 1.2 Indicadores que já contêm o gasto ou os controles

Um índice que mede em parte o próprio gasto se associa a ele por construção. Dez dos 57 indicadores têm esse problema:

| Motivo | Indicadores |
|:--------------------------|:------------------------------------------------------------|
""" + "".join(f"| {k[0].upper() + k[1:]} | {'; '.join(g.indicador)} |\n" for k, g in sob.groupby("sobreposicao", sort=False)) + f"""
Por isso há três medidas de resultado, todas de 0 a 100:

1. **IPS publicado.**
2. **IPS sem sobreposição:** o mesmo cálculo, sem os dez indicadores. Correlação de {br(a.ips.corr(a.ips_restrito), 2)} com o publicado.
3. **Serviços municipais:** média de três blocos mais próximos do que a prefeitura faz. São saúde básica (vacinação, internações e mortes evitáveis pela atenção primária, mortalidade infantil), ensino fundamental (Ideb e abandono) e serviços urbanos (água, esgoto e coleta de lixo). Água e esgoto muitas vezes são de companhias estaduais.

# 2. O gasto explica o IPS?

## 2.1 Regressões

Pontos associados a 10% mais gasto por habitante, com intervalo de 95%:

{tab_reg}
- **O que mais pesa são as condições sociais.** Só o gasto explica {d0(100 * P('ips', '1').r2)}% da variação do IPS. Com população, renda, pobreza, idade, densidade, urbanização, Estado e condições de 2010, o modelo explica {d0(100 * P('ips', '4').r2)}%.
- **A associação no IPS publicado vem de dois indicadores.** Sem "Empregados com Ensino Superior" e "Mulheres Empregadas com Ensino Superior", o coeficiente cai de {d2(dc.coef_gasto['IPS publicado'])} para {d2(dc.coef_gasto['sem emprego com ensino superior (Rais)'])} (IC de {iv(dc.loc['sem emprego com ensino superior (Rais)'])}). A Rais inclui servidores públicos, então prefeituras com mais gente formada na folha elevam os dois lados. Os dados não separam essa parcela do emprego privado.
- **Dentro das áreas, o quadro é misto.** Gasto em educação se associa a ensino fundamental um pouco melhor ({mi(reg[reg.resultado == 'serv_educacao'].iloc[0])} para 10% a mais). Em saúde o sinal é negativo ({mi(reg[reg.resultado == 'serv_saude'].iloc[0])}), o que é compatível com gastar mais onde há mais doença, e não prova que o gasto piore a saúde.

![Associação entre gasto e IPS conforme o que entra no índice](figuras/f2_sobreposicao.png)

## 2.2 Modelo aditivo e retornos do gasto

![Curvas do gasto no modelo aditivo](figuras/f3_retorno_do_gasto.png)

O modelo aditivo (curvas suaves para gasto, população, renda, pobreza e densidade) explica {d0(100 * ga.r2['ips'])}% da variação do IPS publicado e {d0(100 * ga.r2['servicos'])}% dos serviços municipais.

| Associação com mais R$ 1.000 por habitante | Terço que gasta menos | Terço do meio | Terço que gasta mais | Baixo = alto? (p) |
|:--------------------------|---------------:|---------------:|---------------:|-----------:|
""" + "".join(f"| {R[y]} | {ra(T(y, 'todos', 'baixo'))} | {ra(T(y, 'todos', 'medio'))} | {ra(T(y, 'todos', 'alto'))} | {br(T(y, 'todos', 'baixo').p_baixo_igual_alto, 3)} |\n" for y in R) + f"""
- **Serviços municipais: retornos decrescentes.** O ganho aparece no terço de menor gasto e some depois. No modelo aditivo, a diferença de inclinação entre quem gasta pouco (10º percentil) e quem gasta muito (90º) é de {br(gm.pontos_por_mil_reais['servicos', 'p10 menos p90'], 2)} (IC de {iv(gm.loc[('servicos', 'p10 menos p90')])}).
- **O padrão vem da saúde básica e do ensino fundamental** ({br(rb.baixo['serv_saude'], 2)} e {br(rb.baixo['serv_educacao'], 2)} ponto por R$ 1.000 no terço de menor gasto, e quase nada ou valor negativo no terço de maior gasto). Em água, esgoto e lixo não há ganho nesse terço.
- **Repetindo dentro de cada porte**, o sinal é o mesmo nos quatro grupos, mas nenhum passa sozinho do nível de 5% (p de {br(min(T('servicos', g, 'baixo').p_baixo_igual_alto for g in ('até 5 mil', '5 a 20 mil', '20 a 50 mil', 'mais de 50 mil')), 2)} a {br(max(T('servicos', g, 'baixo').p_baixo_igual_alto for g in ('até 5 mil', '5 a 20 mil', '20 a 50 mil', 'mais de 50 mil')), 2)}). A evidência é moderada.
- **IPS publicado: sem sinal claro de retorno decrescente.** **IPS sem sobreposição:** no terço de menor gasto a associação é até negativa, então não há retorno positivo que pudesse diminuir.

## 2.3 Diferenças entre Estados

No modelo hierárquico sem controles, {d0(100 * h.icc_nulo['ips'])}% da variação do IPS está entre Estados. Com os controles, resta {d0(100 * h.icc_condicional['ips'])}%. A associação com o gasto também varia: no IPS sem sobreposição, vai de {d2(hu.min())} a {d2(hu.max())} por unidade de log conforme o Estado, com média de {d2(h.coef_gasto['ips_restrito'])} (IC de {iv(h.loc['ips_restrito'])}). Uma média nacional esconde sinais opostos.

## 2.4 Vizinhança

O teste veio antes do modelo, como pede o projeto. Os resíduos das regressões são parecidos entre vizinhos (I de Moran de {br(mo.moran_residuo['ips', 6], 2)} no IPS publicado, {br(mo.moran_residuo['ips_restrito', 6], 2)} no sem sobreposição e {br(mo.moran_residuo['servicos', 6], 2)} em serviços; p < 0,01 nos três). O modelo espacial é, portanto, justificado.

Com erro espacial (seis vizinhos mais próximos), a dependência que resta é nula. O coeficiente do gasto fica em {d2(es.coef_gasto['erro espacial', 'ips', 6])} no IPS publicado, {d2(e5.coef_gasto)} no sem sobreposição (IC de {iv(e5)}) e {d2(eB.coef_gasto)} em serviços (IC de {iv(eB)}). No IPS sem sobreposição a associação passa a ser distinguível de zero, mas é pequena: {sg(c1 * e5.coef_gasto)} ponto para 10% mais gasto. Com dez vizinhos o quadro é o mesmo.

# 3. Porte e eficiência

![Custo e resultado por porte](figuras/f1_porte_custo_e_resultado.png)

{tab_porte}
Diferenças em relação aos municípios de 20 a 50 mil habitantes, com ambiente e Estado iguais. Entre parênteses, IC de 95%.

- **"Mesmo gasto" exige cuidado.** Só {d0(100 * fc.parte_das_menores_ate_o_maximo.iloc[0])}% das cidades de até 5 mil habitantes gastam dentro do que é usual entre 20 e 50 mil. Olhando apenas a faixa em que os dois grupos se encontram (R$ {d0(fc.gasto_min.iloc[0])} a R$ {d0(fc.gasto_max.iloc[0])}; {d0(fc.ate5mil.iloc[0])} pequenas e {d0(fc.referencia.iloc[0])} médias), as pequenas também não ficam atrás: {sg(fc.dif['servicos'])} em serviços (IC de {iv(fc.loc['servicos'])}). São, porém, as pequenas que menos gastam contra as médias que mais gastam.
- **O gasto extra está em todas as áreas** nos municípios de até 5 mil habitantes: {sg(cf.dif_pct['Administração e Legislativo'], 0)}% em administração e Legislativo, {sg(cf.dif_pct['Saúde'], 0)}% em saúde, {sg(cf.dif_pct['Educação'], 0)}% em educação e {sg(cf.dif_pct['Demais funções'], 0)}% nas demais.
- **Na fronteira de custo, dobrar a população se associa a {d0(100 * (1 - 2 ** K['elasticidade_custo_pop']['mediana']))}% a menos de gasto por habitante** (elasticidade de {br(K['elasticidade_custo_pop']['mediana'], 2)}, IC de {br(K['elasticidade_custo_pop']['ic_inf'], 2)} a {br(K['elasticidade_custo_pop']['ic_sup'], 2)}). O ganho se concentra até 20 mil habitantes. Acima de 50 mil, as diferenças são de poucos pontos.
- **Só com o gasto de 2023 a 2025**, o custo extra das menores é de {d0(jan.valor.iloc[-1])}%. O resultado não depende da janela.
- **A vantagem das pequenas no IPS vem, em boa parte, de eventos raros.** Sem homicídios, acidentes, violência notificada, suicídio e mortalidade infantil, ela cai de {sg(dc.ate5mil_mesmo_gasto['IPS publicado'])} para {sg(dc.ate5mil_mesmo_gasto['publicado sem eventos raros'])} no IPS publicado e de {sg(dc.ate5mil_mesmo_gasto['sem todos os sobrepostos'])} para {sg(dc.ate5mil_mesmo_gasto['sem sobrepostos nem eventos raros'])} no sem sobreposição. Em cidade pequena é comum haver zero casos, a notificação pode ser menor, e o índice transforma essas taxas de forma que favorece o zero.
- **Acima de 500 mil habitantes** o resultado depende do índice: {sg(q('ips', mg, p500).dif)} no IPS publicado e {sg(q('ips_restrito', mg, p500).dif)} no sem sobreposição. São só 40 municípios.

## 3.1 Por que os {d0(ca.mqo_pct[p5])}% não podem ser divididos em causas

*Análise acrescentada depois da auditoria (correção C13, achados A06 e N3).*

{tab_dif}
- **A queda nas três últimas linhas não é parcela explicada.** Elas não dizem que "88% da diferença vem do FPM", que "o custo de escala é de 2%" nem que as pequenas são tão eficientes quanto as outras.
- **População e FPM por habitante são quase a mesma variável.** Até 10.188 habitantes a cota é fixa no Estado. Nas cidades de até 5 mil, população e Estado explicam {d0(dsu.explicado_por_populacao_e_estado_pct['FPM por habitante'])}% da variação do FPM por habitante.
- **Falta comparação (suporte comum).** Só {br(dsu.ate5mil_abaixo_do_p95_da_referencia_pct['FPM por habitante'], 1)}% das pequenas recebem tão pouco FPM por habitante quanto 95% das cidades de referência. O número com FPM no modelo é projeção de uma reta para onde não há dados.
- **Receita e gasto são quase uma identidade.** A prefeitura mediana gasta de {d0(100 * drg.mediana.min())}% a {d0(100 * drg.mediana.max())}% da receita corrente em todas as faixas. Controlar a receita é quase controlar o próprio gasto.
- **Uma simulação mostra o limite do método.** Foram criados dois mundos opostos com os dados reais de porte e FPM:

{tab_mun}
Os modelos com receita ou FPM dão valores baixos nos dois mundos. Quem só vê o valor baixo não sabe em qual está.

**Quatro histórias compatíveis com os dados.** Em cada uma a seta indica o que causa o quê.

| História | Caminho | O que o controle por receita faria |
|:---|:---|:---|
| Escala inevitável | tamanho → custo → gasto → receita ajustada ao gasto | Apagaria um efeito real |
| O gasto segue o dinheiro | tamanho → FPM por habitante → receita → gasto | Bloquearia o único caminho |
| As duas | os dois caminhos ao mesmo tempo | Não separaria um do outro |
| Fator oculto | capacidade de gestão ou necessidade → receita e gasto | Criaria um viés novo |

Separar essas histórias exigiria variação do FPM que não viesse do tamanho, e abaixo de 10.188 habitantes ela não existe.

**A diferença em si é estável.** Com o Censo 2022 como população em todos os anos ela é de {d0(dpo.diferenca_pct['Censo 2022 em todos os anos'])}%; só com 2024 e 2025, de {d0(dpo.diferenca_pct['2024 e 2025'])}%.
- Um estudo de 1999, com dados de 1991, já apontava economias de escala e custo médio maior nos municípios pequenos do Nordeste e do Sudeste [2].

# 4. Fronteiras de eficiência

## 4.1 O que cada método supõe

| Método | Insumos | Resultados | Suposições |
|:-----------------|:-----------------|:-----------------|:------------------------------|
| **DEA** | gasto em saúde, em educação e demais, por habitante | saúde básica, ensino fundamental, serviços urbanos | Retornos variáveis (os dados já são por habitante). Nenhum acaso: toda distância conta como ineficiência |
| **Ordem-m** | os mesmos | os mesmos | Compara com o melhor de 100 sorteados que gastam até o mesmo valor. Resiste a extremos |
| **SFA, resultado** | os mesmos, em log | serviços municipais, em log | Separa acaso (normal) de ineficiência (exponencial). Controla ambiente e Estado |
| **SFA, custo** | | gasto por habitante | Controla resultados, população, ambiente e Estado |

- **Orientações do DEA.** "Resultado" pergunta quanto o serviço poderia melhorar com o mesmo gasto. "Gasto" pergunta quanto gasto bastaria para o mesmo serviço.
- **Forma da ineficiência na SFA.** Foram testadas meia-normal, exponencial, normal truncada e variância que muda com o porte. A exponencial ajusta melhor que a meia-normal simples; a truncada converge para ela no custo. Na SFA de resultado, a ineficiência responde por {d0(100 * X('produção: com ambiente').parte_ineficiencia)}% da variação não explicada. O resto é acaso ou erro de medida.
- **Desempenho relativo não é eficiência técnica.** O desvio da regressão mistura acaso, variáveis que faltam e eficiência. A SFA tenta separar, mas depende da forma suposta. O DEA não separa nada.

## 4.2 Resultado por porte

![Eficiência média por porte](figuras/f6_eficiencia_por_porte.png)

{tab_ef}
Média da faixa; 100 = fronteira.

- **DEA de gasto:** o município médio de até 5 mil habitantes gasta muito mais do que bastaria frente aos mais enxutos. Bastariam {d0(100 * ef.media['dea_insumo', p5])}% do gasto, contra {d0(100 * ef.media['dea_insumo', '20 a 50 mil'])}% entre 20 e 50 mil. O método não desconta porte nem ambiente.
- **DEA de resultado:** as diferenças são pequenas ({d1(100 * ef.media['dea_produto', p5])} contra {d1(100 * ef.media['dea_produto', '20 a 50 mil'])}). Descontando o ambiente em uma segunda etapa [4], as menores poderiam melhorar {br(100 * se.coef['faixa: ' + p5], 1)} pontos percentuais a mais que as de 20 a 50 mil (IC de {br(100 * se.ic_inf['faixa: ' + p5], 1)} a {br(100 * se.ic_sup['faixa: ' + p5], 1)}). Aqui o DEA discorda da regressão. Uma razão provável é que ele cobra das pequenas o resultado dos melhores entre os que gastam muito, enquanto a regressão mostra que gasto alto quase não se associa a resultado melhor.
- **SFA de custo:** descontado o que o porte explica, as pequenas não são mais ineficientes; ficam ligeiramente acima da referência ({sg(100 * ef.dif['sfa_custo', p5], 1)} ponto, IC de {br(100 * ef.ic_inf['sfa_custo', p5], 1)} a {br(100 * ef.ic_sup['sfa_custo', p5], 1)}).
- **SFA de resultado:** diferença de {sg(100 * ef.dif['sfa_producao', p5], 1)} ponto. Na prática, nenhuma.

**Extremos e escolhas do DEA.** {d0(E.na_fronteira_dea.sum())} municípios formam a fronteira. Sem eles, a ordem dos demais quase não muda (correlação de {br(sn.spearman_com_principal[1], 2)}).

{md(sn2, dict(variante='Variante', spearman_com_principal='Correlação com a principal', media='Média', ate='Até 5 mil', ref='20 a 50 mil', gr='100 a 500 mil'), dict(spearman_com_principal=d2, media=lambda v: d1(100 * v), ate=d1, ref=d1, gr=d1))}
## 4.3 Onde os métodos discordam

![Correlação entre os métodos](figuras/f4_concordancia.png)

- DEA de resultado e SFA de resultado têm correlação de só {br(co.spearman['dea_produto', 'sfa_producao'], 2)}. Do quinto mais eficiente no DEA, {d0(100 * co.mesmo_quinto_superior['dea_produto', 'sfa_producao'])}% também estão no quinto superior da SFA. Por puro sorteio seriam 20%.
- A SFA de custo quase não se relaciona com a de resultado ({br(co.spearman['sfa_custo', 'sfa_producao'], 2)}): gastar pouco e entregar bem são coisas distintas.
- A principal razão da discordância é o ambiente. O DEA compara município pobre com rico como se partissem do mesmo ponto.
- SFA de resultado e desvio da regressão são quase a mesma ordem ({br(co.spearman['residuo_mqo', 'sfa_producao'], 2)}). A SFA acrescenta a separação do acaso, não outra ordenação.

## 4.4 Estabilidade das posições

{md(st2, dict(nome='Método', largura_mediana='Largura mediana do intervalo (percentis)', permanencia_no_quinto_superior='Permanência no quinto superior', seguros_no_quinto_superior='Municípios com 95% de segurança no quinto superior'), dict(largura_mediana=d0, permanencia_no_quinto_superior=lambda v: br(v) + '%', seguros_no_quinto_superior=d0))}
{K['reamostragens']} reamostragens por método. No DEA, sorteio de 40% dos municípios como referência, sem reposição [5]. Na SFA, sorteio de regiões inteiras e da ineficiência dado o erro observado [6, 7].

![Estabilidade das posições](figuras/f5_estabilidade.png)

- **O DEA parece estável porque ignora o acaso.** O seu intervalo mede só a incerteza da fronteira, não o erro dos indicadores.
- **Com o acaso na conta, a posição quase se perde.** Nas três medidas da SFA, o número de municípios que estão no quinto superior com 95% de segurança é, no máximo, {d0(st.loc[['sfa_producao', 'sfa_custo', 'sfa_ips']].seguros_no_quinto_superior.max())}.
- A Fase V deve publicar faixas e intervalos, não posições exatas. A tabela `eficiencia_municipios` traz os escores com intervalo e não deve ser lida como ranking.

# 5. Hipóteses

| Hipótese | Resultado |
|:------------------------------|:------------------------------------------------|
| Municípios pequenos são menos eficientes | **Não identificada.** Gastam mais por habitante com resultados parecidos (associação); com o mesmo gasto não se detecta resultado menor, e o DEA de segunda etapa aponta o contrário. Escala, dinheiro disponível e necessidade não se separam |
| Municípios grandes são mais eficientes | **Sem apoio como regra.** O gasto por habitante para de cair de forma relevante perto de 50 mil, e o resultado com o mesmo gasto é igual ou menor |
| Mais gasto por habitante traz IPS melhor | **Não sustentada** como associação geral: no IPS publicado, depende de dois indicadores de emprego |
| Os retornos do gasto diminuem | **Sustentada para serviços municipais**, com evidência moderada; **sem sinal** no IPS |
| O IPS publicado serve direto para medir eficiência | **Rejeitada:** dez indicadores se sobrepõem ao gasto ou aos controles |
| DEA e SFA apontam os mesmos municípios | **Rejeitada:** correlação de {br(co.spearman['dea_produto', 'sfa_producao'], 2)} |
| Vizinhos são independentes | **Rejeitada:** há dependência espacial nos resíduos |

# 6. Limitações

- **Uso por não residentes.** Polos regionais gastam com pacientes e alunos de fora. O gasto deles por morador fica inflado, e parte do resultado das cidades vizinhas é produzida ali. A diferença de custo entre pequenas e médias pode ser maior ou menor do que a medida aqui. A Fase IV trata disso.
- **Gasto do Estado e da União não entra.** Ensino médio, hospitais estaduais, polícia e parte do saneamento influenciam o IPS e não estão na despesa municipal.
- **"Mesmos resultados" quer dizer os dez indicadores de serviços.** Estradas rurais, assistência, cultura e agricultura custam e não aparecem. Se forem mais importantes nas pequenas, o custo extra está superestimado.
- **Causalidade reversa e variáveis ausentes.** Municípios podem gastar mais porque têm mais problemas ou mais receita. Renda e pobreza de 2022 podem já refletir gasto passado; a especificação 5, só com condições de 2010, dá a mesma conclusão.
- **Muitos indicadores do IPS cobrem só parte da população.** Água, esgoto, lixo e moradia vêm do Cadastro Único, que reúne famílias de baixa renda. Taxas de eventos raros são instáveis em cidades pequenas, e o IPS preenche ausências com médias de anos anteriores ou do Estado [1].
- **Função contábil.** A classificação por função varia entre prefeituras, como a Fase II registrou para a função 04.
- **Vizinhança por distância.** Foram usados centroides da malha simplificada do IBGE, não fronteiras comuns nem tempo de viagem.
- **Censo 2010 e SIDRA.** A renda mediana de 2010 é a domiciliar por pessoa entre moradores de 10 anos ou mais com rendimento, conceito um pouco diferente do de 2022. A pobreza de 2010 é medida em domicílios, e a de 2022, em moradores.

# 7. O que isto indica para as próximas fases

- **Fase IV:** medir atendimento a não residentes é o passo que mais pode mudar os números de custo por porte.
- **Fase V:** publicar intervalos, usar o IPS sem sobreposição ao lado do original e mostrar mais de um método.
- **Fase VI:** é ali que se pode testar se o dinheiro extra do FPM vira serviço ou máquina. Este relatório não responde.

# Referências

1. Instituto IPS Brasil. [IPS Brasil 2026, relatório metodológico](https://ipsbrasil.org.br/relatorios/download/IPSBrasil2026_RMETODOLOGICO_PT_DIGITAL.pdf).
2. Sousa, M. C. S.; Ramos, F. S. [Eficiência técnica e retornos de escala na produção de serviços públicos municipais](https://periodicos.fgv.br/rbe/article/download/761/8118/20176). Revista Brasileira de Economia, 53(4), 1999.
3. Cazals, C.; Florens, J.-P.; Simar, L. Nonparametric frontier estimation: a robust approach. Journal of Econometrics, 2002 (ordem-m).
4. Simar, L.; Wilson, P. W. Estimation and inference in two-stage, semi-parametric models of production processes. Journal of Econometrics, 2007.
5. Kneip, A.; Simar, L.; Wilson, P. W. Asymptotics and consistent bootstraps for DEA estimators in nonparametric frontier models. Econometric Theory, 2008.
6. Battese, G. E.; Coelli, T. J. Prediction of firm-level technical efficiencies with a generalized frontier production function and panel data. Journal of Econometrics, 1988.
7. Horrace, W. C.; Schmidt, P. Confidence statements for efficiency estimates from stochastic frontier models. Journal of Productivity Analysis, 1996.
8. IBGE. Censos Demográficos 2010 e 2022 (SIDRA), malha municipal e PIB dos Municípios. Tesouro Nacional, SICONFI, Declaração de Contas Anuais.

As referências 3 a 7 são os métodos usados, citados pelos dados bibliográficos; os textos não foram consultados nesta fase. Hashes e datas de acesso: `manifest/manifest.jsonl`. Como reproduzir: `python3 -I code/run_phase3.py`.
"""
    DEST.mkdir(parents=True, exist_ok=True); p = DEST / "relatorio_tecnico_fase3.md"; p.write_text(txt, encoding="utf-8")
    if shutil.which("pandoc"): subprocess.run(["pandoc", str(p), "-o", str(DEST / "relatorio_tecnico_fase3.docx"), "--resource-path", str(DEST)], check=True)
