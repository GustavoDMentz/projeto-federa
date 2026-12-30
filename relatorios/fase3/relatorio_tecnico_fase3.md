---
title: "Projeto Federa, Fase III: eficiência do gasto público municipal"
subtitle: "Relatório técnico"
date: "28 de dezembro de 2026"
lang: pt-BR
---

# Resumo

**Gastar mais por habitante quase não se associa a resultados sociais melhores, quando se comparam municípios em condições parecidas.** No IPS publicado há uma associação pequena: 10% mais gasto por habitante correspondem a +0,13 ponto. Ela desaparece quando se retiram do índice dois indicadores de emprego formal com ensino superior, que contam também os servidores das prefeituras.

**Municípios pequenos são menos eficientes? Estes dados não respondem.** O que eles mostram são duas associações:

- **Gasto por habitante maior.** Com os mesmos resultados, as mesmas condições sociais e o mesmo Estado, os municípios de até 5 mil habitantes gastam 85% a mais por habitante que os de 20 a 50 mil (IC 95% de 80 a 90%). É a associação mais firme do relatório. Não mede desperdício, ineficiência nem custo inevitável de ser pequena.
- **Resultado menor com o mesmo gasto não foi detectado.** As estimativas para as pequenas são: +0,39 ponto em serviços municipais (IC de -0,19 a 0,96) e +1,12 no IPS sem sobreposição (IC de 0,74 a 1,50).
- **A causa da diferença não é identificável aqui.** Escala, dinheiro disponível e necessidades não medidas andam juntos. A seção 3.1 mostra por que acrescentar receita, FPM ou população ao modelo não separa essas causas.

**Os retornos diminuem, mas só para os serviços municipais.** Até R$ 4.887 por habitante ao ano, cada R$ 1.000 a mais se associa a 0,53 ponto. Acima disso, a associação é próxima de zero.

**As posições individuais não são confiáveis.** Os métodos ordenam os municípios de formas diferentes, e o intervalo da posição de um município típico na fronteira estocástica cobre 84 dos 100 percentis. Este relatório não traz ranking.

Tudo aqui é associação. Nenhum número é efeito causal nem mede a qualidade de uma gestão.

# 1. Dados

**Amostra.** 5.563 dos 5.571 municípios. Ficaram fora Brasília e Fernando de Noronha (sem declaração municipal de contas), Boa Esperança do Norte/MT (sem IPS) e cinco municípios instalados depois do Censo 2010.

**Gasto.** Despesa liquidada total, sem as intraorçamentárias, por habitante, em reais de 2025. É a média de 2019 a 2025, sem 2023 (não há população oficial) e sem as 91 declarações anômalas da Fase II. O município mediano gasta R$ 5.551 por habitante ao ano.

**Condições anteriores ao gasto.** O projeto pede controle das condições preexistentes. Foram baixados do Censo 2010 (IBGE): alfabetização, renda mediana, domicílios com até meio salário mínimo por pessoa, urbanização, água por rede e esgoto por rede ou fossa séptica.

**Datas do IPS 2026.** Os 57 indicadores têm anos de referência entre 2010 e 2025 [1]. A maioria é de 2023 a 2025. O gasto médio de 2019 a 2025 é, portanto, anterior ou simultâneo ao resultado, e não estritamente anterior.

## 1.1 Um erro de rótulos no arquivo do IPS

**A exportação oficial em CSV do site do IPS Brasil 2026 traz oito colunas com o nome trocado.** São cinco de meio ambiente e três de Justiça. A coluna "Áreas Verdes Urbanas", por exemplo, contém as emissões de CO₂ por habitante.

A prova é aritmética. Com os limites do relatório metodológico [1], cada componente pode ser refeito a partir dos seus indicadores. Com os rótulos do arquivo, o componente de meio ambiente é reproduzido com R² de 0,891; com os rótulos corrigidos, 0,9997. Em Direitos Individuais, sobe de 0,993 para 1,0000. Os mínimos, medianas e máximos publicados também só batem com a correção.

A base da Fase I herdou os rótulos trocados nessas oito colunas. **O IPS, as dimensões e os componentes não são afetados**, e a Fase II não usou esses indicadores. A tabela de correção está em `ips_dicionario_sobreposicao`.

Nove dos doze componentes são reproduzidos com R² acima de 0,995. As exceções são Educação Superior (0,994), Segurança Pessoal (0,94, porque as categorias exatas não são publicadas) e Liberdades Individuais (0,73, sem explicação encontrada).

## 1.2 Indicadores que já contêm o gasto ou os controles

Um índice que mede em parte o próprio gasto se associa a ele por construção. Dez dos 57 indicadores têm esse problema:

| Motivo | Indicadores |
|:--------------------------|:------------------------------------------------------------|
| Anterior ao gasto analisado (2010) | Expectativa de Vida |
| Mesmo denominador do gasto (por habitante) | Emissões de CO₂e por Habitante; Focos de Calor; Praças e Parques em Áreas Urbanas |
| Mede a existência de política municipal | Acesso a Programas de Direitos Humanos; Existência de Ações para Direitos de Minorias |
| Mede a existência de estrutura municipal | Acesso à Cultura, Lazer e Esporte |
| Mede renda e pobreza, que são controles | Índice de Vulnerabilidade das Famílias do CadÚnico (IVCAD) |
| Inclui servidores municipais (a folha é gasto) | Empregados com Ensino Superior |
| Inclui servidoras municipais (a folha é gasto) | Mulheres Empregadas com Ensino Superior |

Por isso há três medidas de resultado, todas de 0 a 100:

1. **IPS publicado.**
2. **IPS sem sobreposição:** o mesmo cálculo, sem os dez indicadores. Correlação de 0,95 com o publicado.
3. **Serviços municipais:** média de três blocos mais próximos do que a prefeitura faz. São saúde básica (vacinação, internações e mortes evitáveis pela atenção primária, mortalidade infantil), ensino fundamental (Ideb e abandono) e serviços urbanos (água, esgoto e coleta de lixo). Água e esgoto muitas vezes são de companhias estaduais.

# 2. O gasto explica o IPS?

## 2.1 Regressões

Pontos associados a 10% mais gasto por habitante, com intervalo de 95%:

| Especificação | IPS publicado | IPS sem sobreposição | Serviços municipais |
|:----------------------------------------|--------------------:|--------------------:|--------------------:|
| 1. Só o gasto | +0,23 (0,16 a 0,30) | +0,27 (0,18 a 0,35) | +0,31 (0,17 a 0,44) |
| 2. + população | +0,44 (0,35 a 0,54) | +0,37 (0,26 a 0,49) | +0,71 (0,53 a 0,88) |
| 3. + condições atuais e Estado | +0,15 (0,12 a 0,19) | +0,03 (-0,01 a 0,07) | +0,05 (-0,02 a 0,11) |
| 4. + condições de 2010 | +0,13 (0,10 a 0,17) | +0,01 (-0,02 a 0,04) | +0,01 (-0,03 a 0,06) |
| 5. Só condições de 2010 e Estado | +0,11 (0,08 a 0,14) | -0,03 (-0,06 a 0,01) | +0,01 (-0,03 a 0,06) |

- **O que mais pesa são as condições sociais.** Só o gasto explica 4% da variação do IPS. Com população, renda, pobreza, idade, densidade, urbanização, Estado e condições de 2010, o modelo explica 75%.
- **A associação no IPS publicado vem de dois indicadores.** Sem "Empregados com Ensino Superior" e "Mulheres Empregadas com Ensino Superior", o coeficiente cai de 1,41 para 0,05 (IC de -0,29 a 0,38). A Rais inclui servidores públicos, então prefeituras com mais gente formada na folha elevam os dois lados. Os dados não separam essa parcela do emprego privado.
- **Dentro das áreas, o quadro é misto.** Gasto em educação se associa a ensino fundamental um pouco melhor (+0,07 ponto, IC de 0,02 a 0,13 para 10% a mais). Em saúde o sinal é negativo (-0,08 ponto, IC de -0,15 a -0,01), o que é compatível com gastar mais onde há mais doença, e não prova que o gasto piore a saúde.

![Associação entre gasto e IPS conforme o que entra no índice](figuras/f2_sobreposicao.png)

## 2.2 Modelo aditivo e retornos do gasto

![Curvas do gasto no modelo aditivo](figuras/f3_retorno_do_gasto.png)

O modelo aditivo (curvas suaves para gasto, população, renda, pobreza e densidade) explica 77% da variação do IPS publicado e 80% dos serviços municipais.

| Associação com mais R$ 1.000 por habitante | Terço que gasta menos | Terço do meio | Terço que gasta mais | Baixo = alto? (p) |
|:--------------------------|---------------:|---------------:|---------------:|-----------:|
| IPS publicado | 0,16 (-0,07 a 0,38) | 0,31 (0,17 a 0,46) | 0,13 (0,09 a 0,17) | 0,836 |
| IPS sem sobreposição | -0,22 (-0,45 a 0,00) | 0,04 (-0,11 a 0,18) | 0,03 (-0,02 a 0,08) | 0,024 |
| Serviços municipais | 0,53 (0,21 a 0,85) | -0,13 (-0,40 a 0,14) | -0,01 (-0,08 a 0,05) | 0,001 |

- **Serviços municipais: retornos decrescentes.** O ganho aparece no terço de menor gasto e some depois. No modelo aditivo, a diferença de inclinação entre quem gasta pouco (10º percentil) e quem gasta muito (90º) é de 0,33 (IC de 0,03 a 0,57).
- **O padrão vem da saúde básica e do ensino fundamental** (1,47 e 0,55 ponto por R$ 1.000 no terço de menor gasto, e quase nada ou valor negativo no terço de maior gasto). Em água, esgoto e lixo não há ganho nesse terço.
- **Repetindo dentro de cada porte**, o sinal é o mesmo nos quatro grupos, mas nenhum passa sozinho do nível de 5% (p de 0,07 a 0,42). A evidência é moderada.
- **IPS publicado: sem sinal claro de retorno decrescente.** **IPS sem sobreposição:** no terço de menor gasto a associação é até negativa, então não há retorno positivo que pudesse diminuir.

## 2.3 Diferenças entre Estados

No modelo hierárquico sem controles, 53% da variação do IPS está entre Estados. Com os controles, resta 20%. A associação com o gasto também varia: no IPS sem sobreposição, vai de -1,32 a 0,99 por unidade de log conforme o Estado, com média de 0,11 (IC de -0,34 a 0,56). Uma média nacional esconde sinais opostos.

## 2.4 Vizinhança

O teste veio antes do modelo, como pede o projeto. Os resíduos das regressões são parecidos entre vizinhos (I de Moran de 0,15 no IPS publicado, 0,19 no sem sobreposição e 0,14 em serviços; p < 0,01 nos três). O modelo espacial é, portanto, justificado.

Com erro espacial (seis vizinhos mais próximos), a dependência que resta é nula. O coeficiente do gasto fica em 1,61 no IPS publicado, 0,30 no sem sobreposição (IC de 0,04 a 0,55) e 0,27 em serviços (IC de -0,16 a 0,69). No IPS sem sobreposição a associação passa a ser distinguível de zero, mas é pequena: +0,03 ponto para 10% mais gasto. Com dez vizinhos o quadro é o mesmo.

# 3. Porte e eficiência

![Custo e resultado por porte](figuras/f1_porte_custo_e_resultado.png)

| Faixa (habitantes) | Municípios | Gasto a mais para os mesmos resultados | Serviços, mesmo gasto | IPS sem sobreposição, mesmo gasto |
|:------------------------|----------------:|----------------:|----------------:|----------------:|
| até 5 mil | 1.322 | +85% (80 a 90) | +0,39 (-0,19 a 0,96) | +1,12 (0,74 a 1,50) |
| 5 a 10,2 mil | 1.189 | +26% (23 a 30) | +0,28 (-0,20 a 0,76) | +0,48 (0,21 a 0,75) |
| 10,2 a 20 mil | 1.345 | +10% (8 a 13) | +0,15 (-0,20 a 0,49) | +0,03 (-0,19 a 0,24) |
| 20 a 50 mil | 1.051 | referência | referência | referência |
| 50 a 100 mil | 338 | -4% (-7 a 0) | -0,73 (-1,16 a -0,29) | -0,38 (-0,68 a -0,09) |
| 100 a 500 mil | 278 | -6% (-10 a -1) | -1,30 (-1,87 a -0,73) | -0,76 (-1,12 a -0,39) |
| mais de 500 mil | 40 | +2% (-9 a 14) | -2,34 (-3,35 a -1,33) | -1,67 (-2,43 a -0,92) |

Diferenças em relação aos municípios de 20 a 50 mil habitantes, com ambiente e Estado iguais. Entre parênteses, IC de 95%.

- **"Mesmo gasto" exige cuidado.** Só 31% das cidades de até 5 mil habitantes gastam dentro do que é usual entre 20 e 50 mil. Olhando apenas a faixa em que os dois grupos se encontram (R$ 6.050 a R$ 7.583; 346 pequenas e 78 médias), as pequenas também não ficam atrás: +1,57 em serviços (IC de 0,49 a 2,64). São, porém, as pequenas que menos gastam contra as médias que mais gastam.
- **O gasto extra está em todas as áreas** nos municípios de até 5 mil habitantes: +168% em administração e Legislativo, +71% em saúde, +52% em educação e +99% nas demais.
- **Na fronteira de custo, dobrar a população se associa a 13% a menos de gasto por habitante** (elasticidade de -0,21, IC de -0,22 a -0,20). O ganho se concentra até 20 mil habitantes. Acima de 50 mil, as diferenças são de poucos pontos.
- **Só com o gasto de 2023 a 2025**, o custo extra das menores é de 89%. O resultado não depende da janela.
- **A vantagem das pequenas no IPS vem, em boa parte, de eventos raros.** Sem homicídios, acidentes, violência notificada, suicídio e mortalidade infantil, ela cai de +0,69 para +0,04 no IPS publicado e de +1,12 para +0,48 no sem sobreposição. Em cidade pequena é comum haver zero casos, a notificação pode ser menor, e o índice transforma essas taxas de forma que favorece o zero.
- **Acima de 500 mil habitantes** o resultado depende do índice: +0,44 no IPS publicado e -1,67 no sem sobreposição. São só 40 municípios.

## 3.1 Por que os 85% não podem ser divididos em causas

*Análise acrescentada depois da auditoria (correção C13, achados A06 e N3).*

| Modelo | Diferença até 5 mil (%) | IC 95% | Leitura |
|:---|---:|:---|:---|
| Principal | 84,8 | 79,9 a 89,7 | Associação ajustada por resultados, condições sociais e Estado |
| Sem os resultados sociais | 84,7 | 79,9 a 89,7 | Associação |
| Só Estado | 87,2 | 82,4 a 92,1 | Associação |
| Gasto sem previdência e encargos | 91,6 | 86,2 a 97,1 | Associação |
| + log dos tributos próprios por habitante | 92,2 | 87,7 a 96,7 | Controle por dinheiro que não vem do FPM |
| + log da população | 2,7 | -6,9 a 13,4 | Repete o tamanho: a faixa e a população medem a mesma coisa |
| + log do FPM por habitante | 11,3 | 2,6 a 20,6 | Repete o tamanho: abaixo de 10.188 habitantes o FPM é um valor fixo dividido pela população |
| + log da receita corrente por habitante | 2,1 | 1,0 a 3,3 | Repete o gasto: a prefeitura gasta quase tudo o que arrecada |

- **A queda nas três últimas linhas não é parcela explicada.** Elas não dizem que "88% da diferença vem do FPM", que "o custo de escala é de 2%" nem que as pequenas são tão eficientes quanto as outras.
- **População e FPM por habitante são quase a mesma variável.** Até 10.188 habitantes a cota é fixa no Estado. Nas cidades de até 5 mil, população e Estado explicam 98% da variação do FPM por habitante.
- **Falta comparação (suporte comum).** Só 0,2% das pequenas recebem tão pouco FPM por habitante quanto 95% das cidades de referência. O número com FPM no modelo é projeção de uma reta para onde não há dados.
- **Receita e gasto são quase uma identidade.** A prefeitura mediana gasta de 87% a 92% da receita corrente em todas as faixas. Controlar a receita é quase controlar o próprio gasto.
- **Uma simulação mostra o limite do método.** Foram criados dois mundos opostos com os dados reais de porte e FPM:

| Mundo simulado | Custo extra inevitável de verdade | Sem controle (%) | Com receita (%) | Com FPM (%) |
|:---|---:|---:|---:|---:|
| Nenhum custo extra: a prefeitura gasta tudo o que recebe | 0% | 88,2 | 0,1 | 9,3 |
| Todo o custo extra é inevitável: a receita se ajusta para cobri-lo | 100% | 75,5 | 5,0 | 13,1 |

Os modelos com receita ou FPM dão valores baixos nos dois mundos. Quem só vê o valor baixo não sabe em qual está.

**Quatro histórias compatíveis com os dados.** Em cada uma a seta indica o que causa o quê.

| História | Caminho | O que o controle por receita faria |
|:---|:---|:---|
| Escala inevitável | tamanho → custo → gasto → receita ajustada ao gasto | Apagaria um efeito real |
| O gasto segue o dinheiro | tamanho → FPM por habitante → receita → gasto | Bloquearia o único caminho |
| As duas | os dois caminhos ao mesmo tempo | Não separaria um do outro |
| Fator oculto | capacidade de gestão ou necessidade → receita e gasto | Criaria um viés novo |

Separar essas histórias exigiria variação do FPM que não viesse do tamanho, e abaixo de 10.188 habitantes ela não existe.

**A diferença em si é estável.** Com o Censo 2022 como população em todos os anos ela é de 85%; só com 2024 e 2025, de 89%.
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
- **Forma da ineficiência na SFA.** Foram testadas meia-normal, exponencial, normal truncada e variância que muda com o porte. A exponencial ajusta melhor que a meia-normal simples; a truncada converge para ela no custo. Na SFA de resultado, a ineficiência responde por 45% da variação não explicada. O resto é acaso ou erro de medida.
- **Desempenho relativo não é eficiência técnica.** O desvio da regressão mistura acaso, variáveis que faltam e eficiência. A SFA tenta separar, mas depende da forma suposta. O DEA não separa nada.

## 4.2 Resultado por porte

![Eficiência média por porte](figuras/f6_eficiencia_por_porte.png)

| Faixa (habitantes) | DEA: gasto | DEA: resultado | Ordem-m | SFA: resultado | SFA: custo |
|:------------------------|------------:|------------:|------------:|------------:|------------:|
| até 5 mil | 41 | 89,4 | 95,0 | 96,2 | 87,4 |
| 5 a 10,2 mil | 53 | 89,5 | 94,5 | 96,4 | 90,4 |
| 10,2 a 20 mil | 58 | 89,3 | 94,2 | 96,4 | 88,6 |
| 20 a 50 mil | 64 | 90,3 | 94,9 | 96,5 | 86,1 |
| 50 a 100 mil | 68 | 92,4 | 96,3 | 96,4 | 82,7 |
| 100 a 500 mil | 71 | 94,3 | 97,3 | 96,5 | 82,4 |
| mais de 500 mil | 72 | 95,2 | 97,9 | 96,4 | 89,5 |

Média da faixa; 100 = fronteira.

- **DEA de gasto:** o município médio de até 5 mil habitantes gasta muito mais do que bastaria frente aos mais enxutos. Bastariam 41% do gasto, contra 64% entre 20 e 50 mil. O método não desconta porte nem ambiente.
- **DEA de resultado:** as diferenças são pequenas (89,4 contra 90,3). Descontando o ambiente em uma segunda etapa [4], as menores poderiam melhorar 4,8 pontos percentuais a mais que as de 20 a 50 mil (IC de 4,2 a 5,5). Aqui o DEA discorda da regressão. Uma razão provável é que ele cobra das pequenas o resultado dos melhores entre os que gastam muito, enquanto a regressão mostra que gasto alto quase não se associa a resultado melhor.
- **SFA de custo:** descontado o que o porte explica, as pequenas não são mais ineficientes; ficam ligeiramente acima da referência (+1,3 ponto, IC de 0,2 a 2,4).
- **SFA de resultado:** diferença de -0,3 ponto. Na prática, nenhuma.

**Extremos e escolhas do DEA.** 110 municípios formam a fronteira. Sem eles, a ordem dos demais quase não muda (correlação de 0,99).

| Variante | Correlação com a principal | Média | Até 5 mil | 20 a 50 mil | 100 a 500 mil |
|:--------------------------|-----------:|-----------:|-----------:|-----------:|-----------:|
| principal | 1,00 | 90,1 | 89,4 | 90,3 | 94,3 |
| sem os municípios da fronteira | 0,99 | 91,5 | 90,8 | 91,8 | 95,2 |
| sem 1% em cada ponta | 0,94 | 92,1 | 92,4 | 92,0 | 95,3 |
| coleta de lixo no lugar dos serviços urbanos | 0,91 | 90,7 | 90,0 | 91,1 | 94,7 |
| um só insumo: gasto total | 0,97 | 89,1 | 89,0 | 88,9 | 93,1 |
| um só insumo: gasto sem previdência e encargos | 0,97 | 89,1 | 88,9 | 88,8 | 93,3 |
| ordem-m, m=50 | 0,95 | 95,8 | 95,9 | 95,7 | 97,9 |
| ordem-m, m=300 | 0,96 | 93,9 | 93,8 | 94,1 | 96,6 |
| fronteira só do próprio porte | 0,93 | 92,1 | 92,0 | 91,6 | 95,0 |

## 4.3 Onde os métodos discordam

![Correlação entre os métodos](figuras/f4_concordancia.png)

- DEA de resultado e SFA de resultado têm correlação de só 0,41. Do quinto mais eficiente no DEA, 29% também estão no quinto superior da SFA. Por puro sorteio seriam 20%.
- A SFA de custo quase não se relaciona com a de resultado (0,07): gastar pouco e entregar bem são coisas distintas.
- A principal razão da discordância é o ambiente. O DEA compara município pobre com rico como se partissem do mesmo ponto.
- SFA de resultado e desvio da regressão são quase a mesma ordem (0,98). A SFA acrescenta a separação do acaso, não outra ordenação.

## 4.4 Estabilidade das posições

| Método | Largura mediana do intervalo (percentis) | Permanência no quinto superior | Municípios com 95% de segurança no quinto superior |
|:--------------------------|-----------:|-----------:|-----------:|
| DEA: resultado | 9 | 91% | 835 |
| DEA: gasto | 12 | 90% | 748 |
| SFA: resultado | 84 | 38% | 0 |
| SFA: custo | 78 | 44% | 0 |
| SFA: IPS sem sobreposição | 88 | 34% | 0 |

200 reamostragens por método. No DEA, sorteio de 40% dos municípios como referência, sem reposição [5]. Na SFA, sorteio de regiões inteiras e da ineficiência dado o erro observado [6, 7].

![Estabilidade das posições](figuras/f5_estabilidade.png)

- **O DEA parece estável porque ignora o acaso.** O seu intervalo mede só a incerteza da fronteira, não o erro dos indicadores.
- **Com o acaso na conta, a posição quase se perde.** Nas três medidas da SFA, o número de municípios que estão no quinto superior com 95% de segurança é, no máximo, 0.
- A Fase V deve publicar faixas e intervalos, não posições exatas. A tabela `eficiencia_municipios` traz os escores com intervalo e não deve ser lida como ranking.

# 5. Hipóteses

| Hipótese | Resultado |
|:------------------------------|:------------------------------------------------|
| Municípios pequenos são menos eficientes | **Não identificada.** Gastam mais por habitante com resultados parecidos (associação); com o mesmo gasto não se detecta resultado menor, e o DEA de segunda etapa aponta o contrário. Escala, dinheiro disponível e necessidade não se separam |
| Municípios grandes são mais eficientes | **Sem apoio como regra.** O gasto por habitante para de cair de forma relevante perto de 50 mil, e o resultado com o mesmo gasto é igual ou menor |
| Mais gasto por habitante traz IPS melhor | **Não sustentada** como associação geral: no IPS publicado, depende de dois indicadores de emprego |
| Os retornos do gasto diminuem | **Sustentada para serviços municipais**, com evidência moderada; **sem sinal** no IPS |
| O IPS publicado serve direto para medir eficiência | **Rejeitada:** dez indicadores se sobrepõem ao gasto ou aos controles |
| DEA e SFA apontam os mesmos municípios | **Rejeitada:** correlação de 0,41 |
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
