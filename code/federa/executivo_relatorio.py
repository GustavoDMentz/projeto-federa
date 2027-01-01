"""Relatório executivo do Projeto Federa: o texto lê os números das tabelas das Fases II a VII."""
from __future__ import annotations
import shutil, subprocess
from . import config, executivo_dados as D
from .executivo_figuras import num, sinal

DEST = config.ROOT / "relatorios" / "executivo"
NOME = "relatorio_executivo"


def _faixa(c, i, s, d=1):
    return f"{num(c, d)} ({num(i, d)} a {num(s, d)})"


def _quatro(n):
    t = "| Cidade | Posição no IPS | Onde pode estar (95%) | Descontado o dinheiro | Descontadas também as condições sociais |\n|:---|---:|:---|---:|---:|\n"
    for c, nome in D.QUATRO.items():
        x, y = n.q.loc[c], n.r3b.loc[c]
        t += f"| {nome} | {num(x.r1_posicao)}º | {num(x.r1_pos_inf)}º a {num(x.r1_pos_sup)}º | {num(x.r3_posicao)}º | {num(y.posicao_com_condicoes)}º |\n"
    return t


def texto(n) -> str:
    f, p, so, fu, co, ig = n.f, n.p, n.so, n.fu, n.co, n.ig
    a, z, meio = f.loc["até 5 mil"], f.loc["mais de 500 mil"], f.loc["17 a 30,6 mil"]
    c5 = p.loc["até 5 mil"]; media = n.T / f["pop"].sum(); s5 = n.sih.loc["até 5 mil"]; br_ = n.sih.loc["Brasil"]
    cheia = [n.esp(k).efeito_10pct for k in ("Versão auditada: 2014 a 2022", "Região intermediária por ano", "Reta própria de cada cidade", "Efeito fixo por cidade e período (só dentro dos períodos)", "20 graus e reta própria")] + [n.dfs.loc[("l_desp", m)].soma for m in ("nível", "reta própria", "dentro dos períodos")]
    dentro, d1, d2 = n.esp("Efeito fixo por cidade e período (só dentro dos períodos)"), n.esp("Só 2014 a 2018"), n.esp("Só 2019 a 2022"); ci = lambda x: f"IC de 95% de {num(x.ic_inf, 1)} a {num(x.ic_sup, 1)}"; mm = lambda k: n.met.loc[k]; r1c, r2c = mm("Realizável no 10º ano, serviços fixos"), mm("Realizável no 10º ano, serviços pela curva com receita")
    la, lv = n.lim[n.lim.metrica == "Saldo do 10º ano"].limiar_pct.iloc[0], n.lim[n.lim.metrica != "Saldo do 10º ano"].limiar_pct; ig_ = n.eq.loc[("dentes de serra", "ips")]
    e = lambda k: 100 * n.ef.loc[("fiscal", k)][["efeito_10pct", "ic_inf", "ic_sup"]].astype(float)
    rec, desp, adm = e("l_rec"), e("l_desp"), e("l_admleg"); fat = n.ef.loc[("fiscal", "pct_admleg")]; ips = n.ips
    vmin, vmax = so.var_ate5mil_min.min(), so.var_ate5mil_max.max(); ig1 = n.cen("1. "); nec = n.cen("2. "); hoje = n.r.iloc[0]
    mp = 100 * (ig1.fpm_hab_mais_pobre / hoje.fpm_hab_mais_pobre - 1); r1 = n.conf.loc["r1"]; r4 = n.conf.loc["r4"]
    k13 = int((n.tc.r3_posicao <= 20).sum()); k2 = int((n.r3b.loc[n.tc.index].posicao_com_condicoes <= 20).sum()); ktc = len(n.tc)
    g2 = n.tr.loc["ninguém perde, fundo cresce 2% ao ano"]; cen22 = n.dens[n.dens.exercicio.str.contains("2024") & n.dens.fonte.str.contains("Censo 2022")].iloc[0]
    q20 = n.qd[n.qd.simulacao.str.contains("Fundir: Todas até 20 mil")].iloc[0]
    acima = int(((n.ps.polo) & (n.ps.excesso_sobre_parecidas_hab > 0)).sum()); npolos = int(n.ps.polo.sum())
    return f"""---
title: "Projeto Federa: relatório executivo"
subtitle: "Dinheiro, tamanho e progresso social nos municípios brasileiros"
date: "29 de dezembro de 2026"
lang: pt-BR
---

# O principal

**As cidades muito pequenas recebem bem mais FPM por morador que as outras. Pobreza, necessidades e o custo extra delas não bastam para explicar esse valor. O estudo não mostra se o dinheiro delas é bem ou mal gasto.**

O FPM (Fundo de Participação dos Municípios) é a parte de impostos federais que a União reparte entre as prefeituras: R$ {num(n.T / 1e9)} bilhões em 2025. O Projeto Federa cruzou dados públicos dos 5.571 municípios: contas das prefeituras, FPM, Censo, internações do SUS e o IPS Brasil 2026, um índice de progresso social com nota de 0 a 100.

1. **Quem recebe:** as cidades de até 5 mil habitantes têm {num(a.pop_pct, 1)}% da população e {num(a.fpm_pct, 1)}% do FPM.
2. **Quanto gastam:** {num(c5.dif_pct)}% a mais por morador que cidades de 20 a 50 mil com resultados e condições sociais parecidos. É uma associação: não mede desperdício, ineficiência nem custo de ser pequena.
3. **O que o ranking do IPS mostra:** quem está no alto e quem está embaixo. A posição exata de uma cidade quase nunca é confiável.
4. **O que o FPM a mais provoca:** mais receita. O gasto também sobe em quase todos os modelos, mas o tamanho muda conforme o modelo e o período. Não detectamos melhora social, o que não prova que ela não exista. Vale para cidades de 8,5 a 61 mil habitantes. Para as menores, não há como testar.
5. **O que mudaria com outra regra:** só quem recebe. Nenhuma nova divisão do fundo gera economia.
6. **Quanto renderia fundir as cidades de até 5 mil:** não há previsão confiável. A conta no papel (R$ {num(fu.contabil_central, 1)} bilhões por ano) ignora quase tudo o que mudaria. Os outros cenários são muito menores e somem se saúde, educação e demais serviços encarecerem cerca de {num(lv.min(), 1)}% a {num(la, 1)}%.

**Este relatório foi corrigido depois de uma auditoria independente.** O que mudou, com os números antigos e novos, está em `docs/auditoria/`.

# Quanto confiar em cada resposta

Cada conclusão tem uma de sete classes:

- **Fato descritivo:** contado nos dados e conferido na fonte.
- **Associação:** duas coisas andam juntas. Não prova causa.
- **Causal, sob hipóteses:** efeito sustentado pelo desenho, se as hipóteses dele valerem.
- **Causal provisório:** há sinal de efeito, mas ele muda com o modelo ou depende de análise feita depois de ver os dados.
- **Simulação condicional:** conta hipotética. Vale só com as suposições descritas.
- **Hipótese exploratória:** sugestão a testar com dados novos.
- **Não identificado:** estes dados não respondem.

**Firmeza.** Alta: aparece em todos os métodos ou anos testados. Boa: na maioria. Média: em parte, ou só descarta efeitos grandes. Baixa: o valor depende de suposições sem dado público.

| Hipótese testada | O que os dados mostram | Classe | Firmeza |
|:---|:---|:---|:---|
| As minicidades são muito beneficiadas pelo FPM | **Sim:** {num(a.fpm_pct / a.pop_pct)} vezes a fatia delas na população | Fato descritivo | Alta |
| Pobreza, necessidades e custo extra explicam o que elas recebem | **Não**, em nenhum de 8 mil sorteios de pesos | Simulação condicional | Alta |
| Cidade pequena gasta mais por morador, com resultados parecidos | **Sim**, {num(c5.dif_pct)}% a mais até 5 mil habitantes | Associação | Alta |
| Com gasto igual, cidade pequena entrega menos | **Não detectado**, e um dos métodos discorda | Associação | Média |
| O gasto maior das pequenas vem dos hospitais vizinhos | **Não**, na conta com fluxos estimados | Associação | Boa |
| O ranking do IPS mostra a ordem real das cidades | **Não.** Mostra faixas | Associação | Boa |
| FPM a mais aumenta a receita | **Sim.** Boa parte é contábil: o FPM já é receita | Causal, sob hipóteses | Alta na direção |
| FPM a mais aumenta a despesa | **Provável.** O tamanho depende do modelo | Causal provisório | Média |
| FPM a mais vai sobretudo para a administração | **Sem sinal disso.** Ela cresce no ritmo do resto | Causal provisório | Média |
| FPM a mais melhora os indicadores sociais | **Não detectado.** Ganhos pequenos ou lentos são possíveis | Causal provisório | Baixa |
| Dividir igual por habitante ajuda os mais pobres | **Não.** O quinto mais pobre perderia {num(-mp)}% | Simulação condicional | Alta |
| Fundir pequenas economiza o que a conta no papel indica | **Não.** Quanto economizaria, não se sabe | Simulação condicional | Baixa |
| O dinheiro das minicidades é mal gasto | **Sem resposta** | Não identificado | Nenhuma |

# 1. Quem recebe o FPM

*Fatos descritivos. Dados de 2025.*

![FPM por morador e pobreza, por porte](figuras/e1_fpm_e_pobreza.png)

- **O valor cai com o tamanho.** São R$ {num(a.fpm_hab)} por morador nas cidades de até 5 mil habitantes e R$ {num(z.fpm_hab)} nas de mais de 500 mil. A média do país é R$ {num(media)}.
- **A causa está na regra.** Até 10.188 habitantes, a lei dá a todas as cidades do interior o mesmo peso no cálculo [1]. Dentro de um Estado, a cidade de mil moradores recebe em geral o mesmo que a de dez mil.
- **O dinheiro não acompanha a pobreza.** A faixa mais pobre é a de 17 a 30,6 mil habitantes: {num(meio.pobreza_pct)}% dos moradores vivem com até meio salário mínimo por pessoa. Nas de até 5 mil, são {num(a.pobreza_pct)}%.
- **Manter a máquina explica só uma parte.** O custo fixo de administração e Câmara equivale a algo entre {num(n.ex.fixo_p10_pct_do_excesso)}% e {num(n.ex.fixo_mediana_pct_do_excesso)}% do que as menores recebem acima da média por morador.
- **Depender de repasses é a regra no país.** No município mediano, {num(100 * n.dep.transferencias_sobre_receita)}% da receita corrente vem de transferências. A União e o Estado repassam {num(100 * n.dir_)}% diretamente; o resto é quase todo Fundeb.

# 2. Quanto gasta a cidade pequena

*Associação entre cidades de condições sociais parecidas. Não prova causa.*

![Gasto e resultado por porte](figuras/e2_porte.png)

- **O gasto extra é grande e firme:** {num(c5.dif_pct)}% nas cidades de até 5 mil habitantes (de {num(c5.ic_inf)}% a {num(c5.ic_sup)}%). Ele cai rápido com o tamanho: entre 10,2 e 20 mil, já é de {num(p.dif_pct['10,2 a 20 mil'])}%.
- **O motivo não é identificável aqui.** Pode ser custo de escala, gasto que acompanha o FPM maior, necessidades não medidas ou tudo isso. O FPM por morador das pequenas é quase só reflexo do tamanho: população e Estado explicam {num(n.ds.explicado_por_populacao_e_estado_pct['FPM por habitante'])}% dele, e quase nenhuma cidade de referência recebe tanto.
- **Não use modelos com receita ou FPM para dividir os {num(c5.dif_pct)}% em causas.** Incluir a receita, o FPM ou só a população faz a diferença quase sumir, porque as três repetem o gasto ou o tamanho. Isso não quer dizer que a causa seja o dinheiro, nem que o custo de escala seja pequeno.
- **Os hospitais não explicam a diferença.** Em 2024, {num(br_.pct_fora)}% das internações do SUS foram fora da cidade do paciente, e {num(s5.pct_fora)}% no caso das cidades de até 5 mil. Quando cada cidade paga pelo que os seus moradores usam fora, a diferença fica entre {num(n.aj.min())}% e {num(n.aj.max())}%.
- **Gastar mais quase não anda junto com IPS melhor.** A pequena ligação que aparece no índice publicado depende de dois indicadores de emprego que contam também os servidores das prefeituras.

# 3. O que o ranking do IPS permite dizer

*Associação. A faixa junta o acaso dos indicadores e a escolha dos pesos do índice; não é margem de erro de uma ordem verdadeira.*

- **Leia faixas, não posições.** O intervalo de uma cidade típica cobre {num(r1.largura_mediana_pct)}% da lista, cerca de 1.500 posições.
- **O dinheiro muda pouco o topo; as condições sociais mudam muito.** Das 20 primeiras, {ktc} têm contas de prefeitura. Dessas, {k13} seguem entre as 20 quando se desconta a capacidade fiscal, e só {k2} quando se descontam também renda, pobreza e outras condições.
- **O ranking de eficiência técnica não serve para apontar cidades.** Em {num(100 * r4["sem posição definida"] / r4.municipios)}% delas, a posição não fica definida.

{_quatro(n)}
Curitiba é a posição mais resistente das quatro ao desconto do dinheiro. Alto Alegre é a menos firme: tem {num(n.q.pop_censo2022[4300554])} habitantes, e nela um caso a mais de violência já muda a nota.

# 4. O que o FPM a mais provoca

*Receita: causal, sob hipóteses. Despesa e resultados sociais: causal provisório. Vale só para cidades de cerca de 8,5 a 61 mil habitantes.*

![Efeito de 10% a mais de FPM](figuras/e3_efeito_do_fpm.png)

O FPM sobe em degraus conforme a população. Isso permite comparar a mesma cidade, de 2014 a 2022, quando ela cai em partes diferentes do degrau.

- **A receita sobe:** {sinal(rec.iloc[0], 1)}% para cada 10% a mais de FPM ({ci(n.esp("Versão auditada: 2014 a 2022", "l_rec"))}). É mais ou menos o que a soma daria, porque o FPM faz parte da receita. O que o teste acrescenta: não há sinal de que a prefeitura passe a cobrar menos imposto.
- **A despesa sobe, mas quanto não está definido.** O modelo da versão auditada dá {sinal(desp.iloc[0], 1)}%. Comparando só anos do mesmo período, dá {sinal(dentro.efeito_10pct, 1)}% ({ci(dentro)}): {sinal(d1.efeito_10pct, 1)}% em 2014 a 2018 e {sinal(d2.efeito_10pct, 1)}% em 2019 a 2022, este sem se distinguir de zero. Os modelos de 2014 a 2022 vão de {num(min(cheia), 1)}% a {num(max(cheia), 1)}%. Essa faixa mostra quanto a resposta depende do modelo; não é intervalo de confiança nem limite do efeito possível.
- **Administração e Câmara** não mostram sinal de ficar com a maior parte. A fatia delas varia {sinal(fat.efeito_10pct, 2)} ponto ({num(fat.ic_inf, 2)} a {sinal(fat.ic_sup, 2)}).
- **Melhora no IPS não foi detectada:** {sinal(ips.efeito_10pct, 2)} ponto, com intervalo de {num(ips.ic_inf, 2)} a {sinal(ips.ic_sup, 2)}. Os dados são pouco compatíveis com ganhos maiores que isso, mas não descartam os menores. Um estudo sobre os anos 1980, com limites parecidos, achou ganhos em escolaridade e pobreza [2].
- **As menores ficam de fora.** Abaixo de 10.188 habitantes não existe degrau, então não há com quem comparar as cidades de 2 ou 5 mil.

**Três ressalvas.** A comparação prevista no projeto confirma sozinha só a alta da receita; as que sustentam os outros números foram acrescentadas depois. Um teste simples de validade falhou; versões mais completas, feitas em seguida, passaram. E parte da alta vem da emenda entre 2014 a 2018 e 2019 a 2022, quando mudaram o plano de contas e a proteção legal do FPM: os dados não dizem se isso é efeito lento do dinheiro ou outra coisa.

**Um achado à parte.** No Censo 2022 há cerca de {num(cen22.acima_2pct / cen22.abaixo_2pct)} cidades logo acima de um limite do FPM para cada uma logo abaixo. O mesmo ocorreu em censos anteriores [3]. Os dados não dizem a causa e **não autorizam acusar nenhum município**.

# 5. E se a regra do FPM fosse outra?

*Simulação condicional, com o total do fundo parado no valor de 2025.*

![Variação do FPM em três regras](figuras/e4_outras_regras.png)

- **Seguindo população, pobreza e necessidades, as cidades de até 5 mil sempre perdem.** Em 8 mil conjuntos de pesos, a queda vai de {num(-vmax)}% a {num(-vmin)}%. Ajustes menores, como tirar os degraus, quase não mudam o que elas recebem.
- **O que sustenta o valor atual é um piso por cidade.** Para manter o que recebem, seria preciso dar a cada município uma parte igual de R$ {num(ig.valor_por_cidade_para_empatar_mi.min(), 1)} a {num(ig.valor_por_cidade_para_empatar_mi.max(), 1)} milhões, perto de um terço do fundo. O custo fixo medido é de R$ {num(n.fx.min(), 1)} a {num(n.fx.max(), 1)} milhões.
- **Os mais pobres não ganham automaticamente.** O quinto mais pobre da população recebe mais que hoje em {num(so.mais_pobre_ganha_pct_sorteios.iloc[1])}% dos sorteios. Depende do peso dado à pobreza.
- **Uma troca de uma vez seria brusca.** Na regra de população, pobreza e necessidades, {num(nec.perdem_mais_20pct_receita)} cidades perderiam mais de 20% da receita bruta. Com outras medidas de receita, seriam {num(n.den.receita_menos_retencao_do_fpm)} ou {num(n.den.receita_media_2019_2025)}.
- **Uma troca gradual é possível se o fundo crescer.** Com alta de 2% ao ano acima da inflação, toda dirigida a quem está abaixo do alvo, {num(g2.distorcao_eliminada_pct)}% da diferença some em dez anos. Ninguém recebe menos que hoje em valor real, mas quem está acima do alvo deixa de participar do crescimento.
- **Compensar as cidades que atendem pacientes de fora também só transfere dinheiro,** e quem paga são as menores e mais pobres. Só {acima} dos {npolos} polos de saúde gastam mais recurso próprio que cidades parecidas.

# 6. Fundir ou dividir estruturas

*Simulação condicional. Não é previsão: ninguém observou uma fusão destas cidades. Os valores mudam com o que se supõe sobre serviços, servidores e transição.*

![Economia no papel e realizável](figuras/e5_economia.png)

**Fundir as cidades de até 5 mil habitantes: contas diferentes, que não se somam nem se confirmam**

| Conta | O que supõe | R$ bilhões |
|:---|:---|---:|
| Teórica | O grupo gastaria como uma cidade do tamanho somado | {num(fu.contabil_central, 1)} por ano |
| Condicionada à receita | Receita também se soma; todas as áreas seguem a curva | {num(fu.mesma_receita_central, 1)} por ano |
| 10º ano, serviços sem mudança | Só administração e Câmara encolhem | {num(r1c.central, 1)} por ano |
| 10º ano, serviços pela curva | O anterior, com serviços mais caros | {num(r2c.central, 1)} por ano |
| Transição | 5% a 20% da administração das absorvidas | {num(mm("Custo de transição").central, 1)}, uma vez |
| FPM que troca de cidade | Regra atual; não é economia | {num(fu.fpm_perdido_bi, 1)} por ano |

- **A economia pode sumir.** Zera o saldo do 10º ano um aumento de {num(la, 1)}% no gasto com saúde, educação e demais áreas. Zera a soma de 20 anos, trazida a valor presente, um aumento de {num(lv.min(), 1)}% a {num(lv.max(), 1)}%. São duas medidas diferentes. Igualar salários, manter atendimento a mais distância ou ampliar cobertura poderia custar isso, e não há dado para medir.
- **O FPM perdido não é economia.** Pela lei atual, as cidades fundidas deixariam de receber R$ {num(fu.fpm_perdido_bi, 1)} bilhões por ano, que iriam para outras do mesmo Estado. Em {num(fu.unidades_saldo_negativo)} de {num(fu.unidades_avaliadas)} fusões, essa perda supera a economia do cenário com serviços sem mudança. Quem recebesse também gastaria: não há por que esperar queda no gasto municipal do país.
- **Dividir a administração entre vizinhas** renderia, com suposições do mesmo tipo, R$ {_faixa(co.realizavel_ano10_central, co.realizavel_ano10_ic_inf, co.realizavel_ano10_ic_sup)} bilhões por ano, sem extinguir cidades nem reduzir o FPM de ninguém.
- **Nenhuma das duas muda a escala das contas públicas.** Mesmo fundir todas as cidades abaixo de 20 mil habitantes renderia, no cenário com serviços sem mudança, {num(q20.realizavel_pct_da_despesa_municipal, 1)}% da despesa municipal do país.

**O que se sabe do caminho contrário.** Um estudo sobre as cidades criadas nos anos 1990 achou gasto por habitante maior no total ({num(n.ema.efeito_da_emancipacao_pct['Despesa total'], 1)}%), na administração ({num(n.ema.efeito_da_emancipacao_pct['Administração e planejamento'], 1)}%), no Legislativo ({num(n.ema.efeito_da_emancipacao_pct['Legislativo'], 1)}%), em transporte ({num(n.ema.efeito_da_emancipacao_pct['Transporte'], 1)}%), saúde ({num(n.ema.efeito_da_emancipacao_pct['Saúde e saneamento'], 1)}%) e habitação ({num(n.ema.efeito_da_emancipacao_pct['Habitação e urbanismo'], 1)}%). Em educação e assistência não detectou mudança. O FPM por habitante dessas cidades subiu {num(n.ema.efeito_da_emancipacao_pct['FPM por habitante'])}% [4]. Isso não diz quanto uma fusão economizaria: parte do gasto maior pode ser mais serviço ou mais dinheiro, e desfazer uma cidade não é o contrário de criá-la.

A PEC 188/2019, que previa incorporar às vizinhas parte das cidades de até 5 mil habitantes, foi arquivada em dezembro de 2022 [5].

# O que o estudo não responde

- **Se o dinheiro das minicidades é bem ou mal gasto.** Sabemos que elas recebem e gastam mais por morador, não o que aconteceria se recebessem menos.
- **Quanto do gasto extra é inevitável.** Escala e dinheiro disponível não se separam nestes dados.
- **O efeito social de outra regra.** Nenhuma simulação prevê isso. Não achar ganho com dinheiro a mais não garante que cortes sejam inofensivos.
- **O papel da infraestrutura pública.** Hospitais, postos e escolas já estão contados por dono em cada cidade, mas ainda não entraram nas análises.
- **O gasto do Estado e da União em cada cidade.** Hospitais estaduais, polícia e ensino médio influenciam o IPS e não aparecem nas contas das prefeituras.

**E há perguntas que dado nenhum decide.** Cada cidade deve ter um mínimo garantido, ou cada morador deve valer o mesmo? Quanto deve pesar a pobreza? Quem arca com a transição? O estudo mostra o que cada escolha custa e quem ela atinge, não qual é a certa.

# Cuidados ao citar

- **Não diga que o dinheiro das pequenas é desperdiçado.** Isso não foi mostrado.
- **Não use o efeito do item 4 para cidades de até 8,5 mil habitantes** nem para o FPM inteiro de uma cidade. Para a despesa, cite a faixa entre modelos.
- **Não cite um valor único de economia com fusões.** Cite o cenário, o que ele supõe e o ponto em que a economia some.
- **Cite posições do IPS com o intervalo,** nunca sozinhas, e não as trate como nota da gestão.
- **Há dois valores de FPM por morador nos relatórios.** Os R$ {num(a.fpm_hab)} daqui são o total da faixa em 2025, dividido pelos moradores. Os R$ {num(a.fpm_hab_mediana)} da Fase II são do município mediano, na média de 2019 a 2025. Os dois estão certos.

# Onde está o detalhe

| Fase | O que traz | Pasta |
|:---|:---|:---|
| I | Base com 280 variáveis de 5.571 municípios, fontes e lacunas | `docs/` |
| II | Divisão do FPM, dependência, custo fixo, cenários | `relatorios/fase2/` |
| III | Gasto, resultados e eficiência | `relatorios/fase3/` |
| IV | Internações, estudo e trabalho entre cidades | `relatorios/fase4/` |
| V | Os cinco rankings e as 20 primeiras do IPS | `relatorios/fase5/` |
| VI | Efeito do FPM nos limites de população (terceira versão) | `relatorios/fase6/` |
| VII | Outras regras, fusões, estruturas divididas e polos | `relatorios/fase7/` |

# Palavras usadas

- **Capacidade fiscal:** impostos próprios mais transferências, menos o que vai para o Fundeb, por habitante.
- **Condições sociais:** renda, pobreza, idade, densidade, urbanização e situação da cidade em 2010.
- **Intervalo de 95%:** a faixa de valores compatível com os dados. Quanto mais larga, menor a certeza.
- **Município mediano:** o que fica no meio da lista, com metade acima e metade abaixo.
- **Quinto mais pobre:** as cidades com mais moradores de baixa renda, somando 20% da população.
- **Serviços municipais:** saúde básica, ensino fundamental, água, esgoto e lixo, reunidos em uma nota de 0 a 100.

# Referências e conferência

1. Brasil. [Decreto-Lei 1.881/1981](https://www2.camara.leg.br/legin/fed/declei/1980-1987/decreto-lei-1881-27-agosto-1981-367463-publicacaooriginal-1-pe.html), que fixa as faixas do FPM.
2. Litschig, S.; Morrison, K. [The impact of intergovernmental transfers on education outcomes and poverty reduction](https://ideas.repec.org/a/aea/aejapp/v5y2013i4p206-40.html). American Economic Journal: Applied Economics, 5(4), 2013.
3. Araujo, J.; Mattos, E. [Elasticity of population (mis)reporting in Brazilian municipalities: a census tale](https://www.scielo.br/j/rbe/a/Js8zBWXCLTtxcYH5z7CPQkn/?lang=en). Revista Brasileira de Economia, 75(4), 2021.
4. Lima, R. C. A.; Leite, V. M. B. [The effect of emancipating municipalities on local public finances: evidence for Brazil](https://publicacoes.tesouro.gov.br/index.php/cadernos/article/download/127/106). Cadernos de Finanças Públicas, edição especial, 2021.
5. Senado Federal. [Tramitação da PEC 188/2019](https://www25.senado.leg.br/web/atividade/materias/-/materia/139704).

**O que foi conferido.** O que este relatório cita das referências 1, 3, 4 e 5 foi conferido nas páginas originais em 29/12/2026. As referências 2 e 4 foram lidas por inteiro na revisão posterior à auditoria. O conteúdo da PEC foi lido em trechos de uma cópia do texto; a página do Senado confirma o arquivamento. As outras referências dos relatórios técnicos não foram conferidas de novo.

**Dados.** Tesouro Nacional (FPM por município e SICONFI), IBGE (Censos 2010 e 2022, estimativas de população, PIB dos Municípios), Ministério da Saúde (SIH/SUS 2024) e Instituto IPS Brasil (IPS 2026). Valores em reais de 2025. Os números deste relatório são lidos das tabelas em `processed/`. Como reproduzir: `python3 -I code/run_executivo.py`.
"""


def gerar(n):
    DEST.mkdir(parents=True, exist_ok=True)
    p, x = DEST / f"{NOME}.md", DEST / f"{NOME}.docx"
    p.write_text(texto(n), encoding="utf-8")
    if not shutil.which("pandoc"): return
    subprocess.run(["pandoc", str(p), "-o", str(x), "--resource-path", str(DEST)], check=True)
    _formatar(x)


# Larguras das colunas (cm) pela primeira célula do cabeçalho; a soma é a largura útil da página (17 cm)
LARGURAS = {"Hipótese testada": (7.7, 5.5, 2.1, 1.7), "Cidade": (4.0, 2.6, 3.6, 3.0, 3.8), "Fase": (1.4, 11.6, 4.0), "Conta": (4.6, 8.4, 4.0)}


def _formatar(p):
    """Fonte, cores, espaços, tabelas e rodapé do Word."""
    import docx
    from docx.enum.text import WD_ALIGN_PARAGRAPH as A
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm, Pt, RGBColor
    d = docx.Document(str(p)); AZUL, TINTA, CINZA = RGBColor(0x1B, 0x5E, 0xA8), RGBColor(0x19, 0x19, 0x19), RGBColor(0x59, 0x59, 0x59)

    def el(nome, **k):
        o = OxmlElement(nome)
        for a, v in k.items(): o.set(qn("w:" + a), str(v))
        return o

    for s in d.sections:
        s.page_width, s.page_height = Cm(21), Cm(29.7); s.left_margin = s.right_margin = Cm(2); s.top_margin, s.bottom_margin = Cm(1.9), Cm(1.8); s.header_distance = s.footer_distance = Cm(.9); s.gutter = 0
        q = s.footer.paragraphs[0]; q.alignment = A.RIGHT; r = q.add_run("Projeto Federa, relatório executivo   |   "); r.font.size = Pt(8.5); r.font.color.rgb = CINZA
        r = q.add_run(); r.font.size = Pt(8.5); r.font.color.rgb = CINZA
        for x in (el("w:fldChar", fldCharType="begin"), None, el("w:fldChar", fldCharType="end")):
            if x is None: x = OxmlElement("w:instrText"); x.text = "PAGE"
            r._r.append(x)
    estilos = {s.name: s for s in d.styles}
    for nome, tam, cor, neg, antes, depois in (("Normal", 10.5, None, None, 0, 6), ("Body Text", 10.5, None, None, 0, 6), ("First Paragraph", 10.5, None, None, 0, 6), ("Compact", 10.5, None, None, 0, 3.5),
                                               ("Title", 22, TINTA, True, 0, 2), ("Subtitle", 13, CINZA, False, 0, 2), ("Date", 10, CINZA, False, 0, 8), ("Heading 1", 15, AZUL, True, 14, 5), ("Image Caption", 8.5, CINZA, False, 0, 6), ("Verbatim Char", 9.5, None, None, None, None)):
        if nome not in estilos: continue
        s = estilos[nome]; s.font.name = "Calibri"; s.font.size = Pt(tam); f = s.element.get_or_add_rPr().get_or_add_rFonts()
        for a in list(f.attrib):
            if "heme" in a: del f.attrib[a]
        for a in ("ascii", "hAnsi", "cs", "eastAsia"): f.set(qn("w:" + a), "Calibri")
        if cor is not None: s.font.color.rgb = cor
        if neg is not None: s.font.bold = neg
        if antes is None: continue
        s.paragraph_format.space_before, s.paragraph_format.space_after = Pt(antes), Pt(depois)
        if nome in ("Title", "Subtitle", "Date"): s.paragraph_format.alignment = A.LEFT
        if nome.startswith("Heading"): s.paragraph_format.keep_with_next = True
    for q in list(d.paragraphs):                                       # legenda repetiria o título que já está no gráfico; o texto alternativo fica
        if q.style.name == "Image Caption": q._p.getparent().remove(q._p)
        elif q._p.findall(".//" + qn("wp:inline")): q.paragraph_format.keep_with_next = False
        elif q.runs and all(r.italic for r in q.runs if r.text.strip()): q.paragraph_format.keep_with_next = True
    for i in d.inline_shapes: k = Cm(17) / i.width; i.width, i.height = int(i.width * k), int(i.height * k)
    for t in d.tables:
        L = LARGURAS[t.cell(0, 0).text]; t.autofit = False; pr = t._tbl.tblPr
        for tag in ("w:tblW", "w:tblBorders", "w:tblLayout", "w:tblCellMar"):
            for x in pr.findall(qn(tag)): pr.remove(x)
        W = [round(c * 567) for c in L]; pr.append(el("w:tblW", w=sum(W), type="dxa"))
        b = OxmlElement("w:tblBorders"); [b.append(el("w:" + k, val="single", sz=4, space=0, color="D0D0D0")) for k in ("top", "bottom", "insideH")]; pr.append(b); pr.append(el("w:tblLayout", type="fixed"))
        m = OxmlElement("w:tblCellMar"); [m.append(el("w:" + k, w=w, type="dxa")) for k, w in (("top", 45), ("left", 80), ("bottom", 45), ("right", 80))]; pr.append(m)
        for g, w in zip(t._tbl.tblGrid.findall(qn("w:gridCol")), W): g.set(qn("w:w"), str(w))
        for i, linha in enumerate(t.rows):
            tp = linha._tr.get_or_add_trPr(); tp.append(el("w:cantSplit"))
            if i == 0 and tp.find(qn("w:tblHeader")) is None: tp.append(el("w:tblHeader"))
            for c, w in zip(linha.cells, L):
                c.width = Cm(w)
                if i == 0: c._tc.get_or_add_tcPr().append(el("w:shd", val="clear", color="auto", fill="E8F1FB"))
                for q in c.paragraphs:
                    q.paragraph_format.space_before = q.paragraph_format.space_after = Pt(0)
                    for r in q.runs:
                        r.font.size = Pt(9.5)
                        if i == 0: r.font.bold = True
        prox = t._tbl.getnext()                                        # respiro depois da tabela
        if prox is not None and prox.tag == qn("w:p"): docx.text.paragraph.Paragraph(prox, d).paragraph_format.space_before = Pt(8)
    ORD = ["tblStyle", "tblpPr", "tblOverlap", "bidiVisual", "tblStyleRowBandSize", "tblStyleColBandSize", "tblW", "jc", "tblCellSpacing", "tblInd", "tblBorders", "shd", "tblLayout", "tblCellMar", "tblLook"]
    for t in d.tables:                                                 # o esquema do Word exige esta ordem
        pr = t._tbl.tblPr; f = sorted(pr, key=lambda x: ORD.index(x.tag.split("}")[1]) if x.tag.split("}")[1] in ORD else 99)
        for x in f: pr.remove(x); pr.append(x)
    d.core_properties.title, d.core_properties.author = "Projeto Federa: relatório executivo", "Projeto Federa"
    d.save(str(p))
