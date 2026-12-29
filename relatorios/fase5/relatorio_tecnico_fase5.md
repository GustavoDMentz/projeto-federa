---
title: "Projeto Federa, Fase V: rankings dos municípios"
subtitle: "Relatório técnico"
date: "28 de dezembro de 2026"
lang: pt-BR
---

# Resumo

**Dá para dizer com segurança quem está no alto e quem está embaixo, mas quase nunca a posição exata de uma cidade.** No IPS original, o intervalo de uma cidade típica cobre 27% da lista, cerca de 1.500 posições. As 20 primeiras estão todas no quinto superior com segurança, mas a ordem entre elas não se sustenta.

**O que acontece com as 20 primeiras do IPS:**

- **Descontando o dinheiro.** Das 18 que têm contas de prefeitura, 13 continuam entre as 20 quando se compara cada uma com cidades de mesma capacidade fiscal.
- **Descontando o uso regional de serviços.** Continuam 13. Este ajuste quase não muda a ordem do país.
- **Descontando também as condições sociais.** Só 2 continuam. A renda mediana por pessoa nessas 20 cidades é de R$ 1.390, contra R$ 900 no município mediano.
- **Trocando os indicadores.** Sem os dez indicadores que se sobrepõem a gasto e renda, só 5 das 20 ficam. A escolha do que entra no índice pesa mais que o dinheiro.

**As quatro cidades pedidas:**

| Cidade | IPS original | Intervalo | Pelo dinheiro (3) | Pelo uso regional (5) | Com condições sociais (3b) |
|:--------------------|----------:|:------------------|----------:|----------:|----------:|
| Curitiba/PR | 6º | 2º a 108º | 3º | 2º | 860º |
| Presidente Lucena/RS | 13º | 3º a 219º | 50º | 47º | 325º |
| Alto Alegre/RS | 16º | 7º a 765º | 91º | 95º | 32º |
| Porto Alegre/RS | 352º | 66º a 1.328º | 301º | 233º | 3.510º |

**Porto Alegre não está entre as 20 primeiras.** É a 352ª do país.

**Quanto confiar em cada ranking:** muito no de capacidade fiscal; nas faixas, e não na ordem, dos rankings 1, 3 e 5; quase nada no de eficiência técnica, em que 96% das cidades não têm posição definida.

Nenhuma posição mede a qualidade de uma gestão, e nada aqui é efeito causal.

# 1. Como ler

**Faixas no lugar de posições exatas.** Cada cidade tem uma posição estimada e um intervalo onde ela ficou em 95% das simulações. Do intervalo sai a faixa:

| Faixa | Quando |
|:--------------------------------|:------------------------------------------------|
| Quinto superior, com segurança | O intervalo inteiro está entre os 20% de cima |
| Acima do meio | O intervalo inteiro está na metade de cima |
| Sem posição definida | O intervalo atravessa o meio da lista |
| Abaixo do meio | O intervalo inteiro está na metade de baixo |
| Quinto inferior, com segurança | O intervalo inteiro está entre os 20% de baixo |

Duas cidades cujos intervalos se cruzam bastante devem ser lidas como empatadas. A segurança de 95% vale para cada cidade isolada, não para todas ao mesmo tempo.

**O que o intervalo do IPS representa.** O IPS é um índice publicado e não tem margem de erro oficial. O intervalo daqui junta duas fontes de dúvida:

1. **Acaso.** Homicídios, mortes no trânsito, suicídios, mortalidade, internações evitáveis, violência contra mulheres, gravidez na adolescência e resultados escolares são contagens. Em cidade pequena, uma morte a mais muda a taxa. Para cada um dos 17 indicadores, o risco de fundo foi estimado com os dados da cidade e de outras do mesmo Estado e porte, e uma nova contagem foi sorteada 1.000 vezes.
2. **Pesos.** O IPS dá o mesmo peso às três dimensões e aos componentes de cada uma. É uma escolha razoável, não a única. Em cada simulação, os pesos variam cerca de 25% para mais ou para menos.

**O que ele deixa de fora:** falha de registro (violência não notificada parece ausência de violência), erro nos cadastros, o preenchimento de valores ausentes feito pelo IPS [1], a nota do Enem e as pesquisas de nutrição em cidades com poucos participantes. Por isso o intervalo real é maior, sobretudo nas pequenas.

**A folga dos pesos é uma escolha deste estudo, e ela pesa.** Com 10% de variação, o intervalo típico cobre 17% da lista; com 25%, 26%; com 50%, 43%. As 20 primeiras continuam no quinto superior nos dois primeiros casos, e 19 delas no terceiro.

# 2. Os cinco rankings

| Ranking | O que ordena |
|:----------------------------------|:------------------------------------------------------|
| 1. IPS original | A nota publicada em 2026 |
| 2. Capacidade fiscal por habitante | Tributos próprios + transferências correntes, menos o que vai para o Fundeb |
| 3. Desempenho ajustado pela capacidade fiscal | IPS menos o IPS típico de cidades com a mesma capacidade |
| 4. Eficiência técnica estimada | Média das posições no DEA e na SFA da Fase III |
| 5. Desempenho ajustado pelo uso regional | Igual ao 3, sem contar no polo o dinheiro gasto com pacientes de fora |

## 2.1 Quanto confiar

![Confiança por ranking](figuras/f3_confianca_por_ranking.png)

| Ranking | Cidades | Intervalo típico (% da lista) | Seguem no quinto superior ao simular (%) | Quinto superior com segurança (%) | Sem posição definida (%) |
|:--------------------------|-----------:|-----------:|-----------:|-----------:|-----------:|
| 1. IPS original | 5.570 | 27 | 85 | 9 | 36 |
| 2. Capacidade fiscal | 5.569 | 13 | 96 | 16 | 20 |
| 3. Ajustado pela capacidade fiscal | 5.568 | 27 | 86 | 9 | 38 |
| 3b. O mesmo, com condições sociais | 5.563 | 45 | 74 | 4 | 61 |
| 4. Eficiência, DEA | 5.563 | 29 | 79 | 10 | 44 |
| 4. Eficiência, SFA | 5.563 | 84 | 38 | 0 | 96 |
| 4. Eficiência, os dois juntos | 5.563 | 80 | 44 | 0 | 96 |
| 5. Ajustado pelo uso regional | 5.568 | 28 | 87 | 9 | 38 |

**De onde vem a dúvida no IPS.** Só com o acaso, o intervalo típico cobre 15% da lista. Só com os pesos, 20%. No topo, os pesos contam mais nas cidades grandes, e o acaso nas pequenas.

**A posição publicada pode cair fora do intervalo.** Isso ocorre em 21 cidades, 19 delas com até 5 mil habitantes. Fernando de Noronha é o caso mais visível: 5º no IPS, com intervalo de 10º a 320º. Parte da nota depende de não ter tido nenhum caso em cinco anos, e isso dificilmente se repetiria em tudo.

## 2.2 Capacidade fiscal: a definição importa

**Definição usada.** Impostos, taxas e contribuições de melhoria, mais transferências correntes da União e do Estado, menos a contribuição ao Fundeb. Valor por habitante, em reais de 2025, média de 2019 a 2025 sem 2023 (não há população oficial).

**Por que esta.** É o dinheiro com que a prefeitura de fato conta e não depende de modelo. Ficam fora água e esgoto cobrados por autarquia, aplicações financeiras e contribuições, porque existem em umas cidades e não em outras. A Fase II usou só a receita própria para medir capacidade; aqui ela aparece como alternativa.

| Variante | Correlação | Seguem no quinto superior (%) | Das 20 primeiras, quantas ficam | Troca típica de posições |
|:--------------------------|-----------:|-----------:|-----------:|-----------:|
| receita corrente líquida (inclui água, aplicações e contribuições) | 0,98 | 95 | 19 | 167 |
| receita corrente bruta | 0,98 | 95 | 18 | 142 |
| tributos com esforço médio + transferências | 0,98 | 96 | 18 | 69 |
| só tributos próprios arrecadados | 0,34 | 33 | 3 | 1.285 |
| só tributos próprios com esforço médio | 0,27 | 28 | 6 | 1.402 |
| só transferências | 0,95 | 94 | 16 | 240 |
| só 2024 e 2025 | 0,96 | 90 | 15 | 227 |

- **Com transferências, as definições concordam.** Usar o que a cidade arrecadaria com esforço médio, em vez do que arrecada, quase não muda a ordem.
- **Só com tributos próprios, é outro ranking** (correlação de 0,34). As pequenas somem do alto e as grandes aparecem: Curitiba vai de 2.656º para 74º, e Porto Alegre, de 2.592º para 80º.
- **O potencial de arrecadação** foi estimado com PIB, renda, pobreza, urbanização, densidade e população (R² de 0,76). A diferença entre o arrecadado e o potencial mistura esforço com bases que o modelo não vê, como turismo, e não deve ser lida como esforço.

**Alto não quer dizer rico.** 65% das cidades de até 5 mil habitantes estão no quinto superior de capacidade por habitante, e nenhuma das de mais de 500 mil. É o efeito do FPM descrito na Fase II.

## 2.3 IPS original: sensibilidade

| Variante | Correlação | Seguem no quinto superior (%) | Das 20 primeiras, quantas ficam | Troca típica de posições |
|:--------------------------|-----------:|-----------:|-----------:|-----------:|
| sem os 10 indicadores que se sobrepõem a gasto e renda | 0,95 | 83 | 5 | 274 |
| sem eventos raros (mortes violentas, suicídio, mortalidade infantil, violência) | 0,92 | 80 | 9 | 358 |
| mesmo peso para todos os indicadores do componente | 0,98 | 89 | 11 | 177 |
| mesmo peso para os 57 indicadores | 0,97 | 86 | 15 | 234 |
| média geométrica das dimensões (não compensa dimensão fraca) | 0,99 | 90 | 17 | 147 |
| pelo resultado típico de outro acaso (mediana dos sorteios) | 0,99 | 94 | 16 | 78 |

Tirando um componente de cada vez, de 7 a 17 das 20 primeiras continuam entre as 20.

**A mudança maior é retirar os dez indicadores sobrepostos.** Dois deles, os de emprego com ensino superior, contam servidores públicos e cidades com grandes empregadores. Outros medem se a prefeitura tem políticas de direitos humanos, não o resultado delas. Sem os dez, a primeira passa a ser Presidente Lucena. A tabela `ranking_1_nacional` traz as duas posições.

## 2.4 Desempenho ajustado pela capacidade fiscal

A curva compara cada cidade com o IPS típico de quem tem a mesma capacidade. A correlação com o IPS original é de 0,98, porque capacidade e IPS andam pouco juntos (correlação de 0,17).

| Variante | Correlação | Seguem no quinto superior (%) | Das 20 primeiras, quantas ficam | Troca típica de posições |
|:--------------------------|-----------:|-----------:|-----------:|-----------:|
| comparado ao IPS original | 0,98 | 87 | 13 | 217 |
| + população | 0,97 | 86 | 10 | 120 |
| + população, renda, pobreza, idade, densidade, urbanização e condições de 2010 | 0,52 | 39 | 2 | 1.022 |
| + as mesmas condições e Estado | 0,48 | 39 | 1 | 1.038 |
| capacidade: tributos com esforço médio + transferências | 1,00 | 98 | 18 | 23 |
| capacidade: receita corrente líquida | 1,00 | 94 | 14 | 96 |
| capacidade: só tributos próprios | 0,85 | 64 | 1 | 643 |
| IPS sem os 10 indicadores sobrepostos | 0,95 | 82 | 5 | 277 |
| serviços municipais no lugar do IPS | 0,83 | 73 | 2 | 559 |

- **O dinheiro muda pouco; o contexto muda muito.** Com renda, pobreza, idade, densidade, urbanização e as condições de 2010, a correlação cai para 0,52. Esta versão, chamada de 3b, está na mesma tabela.
- **Qual usar.** A 3 responde "o IPS é alto para o dinheiro que a cidade tem?". A 3b responde "o IPS é alto para o dinheiro e as condições da cidade?". A 3b é mais justa com cidades pobres, mas menos firme, e renda e pobreza de 2022 podem já refletir a ação do poder público.

## 2.5 Eficiência técnica

**Não deve ser usada para apontar cidades.** DEA e SFA discordam, como na Fase III, e a SFA separa quase ninguém. Nesta fase o DEA também passou a incluir o acaso dos indicadores: o intervalo típico cresceu para 29% da lista, contra 9% na Fase III, que só media a dúvida da fronteira.

| Variante | Correlação | Seguem no quinto superior (%) | Das 20 primeiras, quantas ficam | Troca típica de posições |
|:--------------------------|-----------:|-----------:|-----------:|-----------:|
| só DEA (resultado com o mesmo gasto) | 0,84 | 63 | 4 | 589 |
| só SFA (resultado, com ambiente e Estado) | 0,84 | 60 | 1 | 607 |
| ordem-m | 0,82 | 66 | 9 | 571 |
| DEA: gasto para o mesmo resultado | 0,51 | 55 | 1 | 968 |
| SFA: custo | 0,11 | 25 | 1 | 1.487 |
| SFA com IPS sem sobreposição | 0,42 | 37 | 2 | 1.138 |
| SFA sem ambiente | 0,70 | 52 | 2 | 756 |
| DEA e SFA sem o gasto de saúde com gente de fora | 1,00 | 97 | 18 | 28 |

## 2.6 Uso regional de serviços

**O que foi ajustado.** Da capacidade fiscal do polo sai a despesa hospitalar da prefeitura que atendeu gente de fora, estimada na Fase IV com as internações de 2024. **De quem usa o hospital do vizinho nada se cobra**, porque depender não é defeito. Em cada simulação, essa despesa varia de metade a uma vez e meia, já que a proporção de internações foi aplicada também a ambulatórios.

| Variante | Correlação | Seguem no quinto superior (%) | Das 20 primeiras, quantas ficam | Troca típica de posições |
|:--------------------------|-----------:|-----------:|-----------:|-----------:|
| comparado ao ranking 3 | 1,00 | 97 | 19 | 30 |
| comparado ao IPS original | 0,98 | 87 | 13 | 204 |
| conta completa: também soma o que os moradores usam fora | 1,00 | 99 | 20 | 18 |
| só recurso próprio do polo (desconta repasses do SUS) | 1,00 | 99 | 19 | 16 |
| conta completa com escolas e serviços urbanos | 1,00 | 99 | 20 | 18 |
| comparado só com cidades de uso regional parecido (internações fora e de fora) | 0,97 | 87 | 8 | 112 |
| + condições sociais, como na variante do ranking 3 | 0,52 | 39 | 2 | 1.020 |

**O ajuste é pequeno.** Ele muda a posição de uma cidade típica em 30 lugares; nas 253 que prestam serviços à região, em 49, e 36% delas sobem, que são as que atendem gente de fora em hospital pago pela prefeitura. Cobrar também de quem usa fora, ou incluir escolas e serviços urbanos, dá quase a mesma ordem. As razões: hospitais estaduais não passam pela prefeitura, e o IPS responde pouco ao dinheiro.

# 3. As 20 primeiras do IPS original

![Intervalos do top 20](figuras/f1_top20_intervalos.png)

**11 das 20 são de São Paulo.** Há cidades de 1.800 a 2,8 milhões de habitantes. 80 cidades têm intervalo que chega às 20 primeiras, e 4 poderiam ser a primeira.

| Cidade | IPS original | Intervalo de 95% | Fica entre as 20 (%) | Sem os 10 sobrepostos |
|:--------------------------|-----------:|-----------:|-----------:|-----------:|
| Gavião Peixoto/SP | 1º | 1º a 12º | 99 | 61º |
| Jundiaí/SP | 2º | 1º a 65º | 88 | 50º |
| Osvaldo Cruz/SP | 3º | 2º a 60º | 72 | 5º |
| Pompéia/SP | 3º | 1º a 36º | 92 | 35º |
| Fernando de Noronha/PE | 5º | 10º a 320º | 12 | 46º |
| Curitiba/PR | 6º | 2º a 108º | 78 | 210º |
| Nova Lima/MG | 7º | 2º a 92º | 74 | 322º |
| Cornélio Procópio/PR | 8º | 3º a 57º | 74 | 184º |
| Gabriel Monteiro/SP | 8º | 3º a 219º | 32 | 2º |
| Luzerna/SC | 10º | 1º a 91º | 78 | 48º |
| Itupeva/SP | 11º | 4º a 54º | 79 | 160º |
| Rafard/SP | 11º | 3º a 110º | 47 | 12º |
| Presidente Lucena/RS | 13º | 3º a 219º | 37 | 1º |
| Adamantina/SP | 14º | 4º a 45º | 73 | 41º |
| Maringá/PR | 15º | 2º a 122º | 63 | 52º |
| Alto Alegre/RS | 16º | 7º a 765º | 10 | 37º |
| Ribeirão Preto/SP | 17º | 5º a 109º | 62 | 194º |
| Brasília/DF | 18º | 3º a 151º | 56 | 509º |
| Barra Bonita/SP | 19º | 5º a 118º | 26 | 20º |
| Araraquara/SP | 20º | 4º a 144º | 56 | 189º |
| Porto Alegre/RS | 352º | 66º a 1.328º | menos de 1 | 1.960º |

| Cidade | Ajustado pela capacidade (3) | Intervalo de 95% | Pelo uso regional (5) | Intervalo de 95% |
|:--------------------------|-----------:|-----------:|-----------:|-----------:|
| Gavião Peixoto/SP | 13º | 2º a 145º | 13º | 2º a 148º |
| Jundiaí/SP | 6º | 1º a 77º | 4º | 1º a 59º |
| Osvaldo Cruz/SP | 1º | 1º a 45º | 1º | 1º a 51º |
| Pompéia/SP | 5º | 1º a 56º | 6º | 1º a 50º |
| Fernando de Noronha/PE | s/d | s/d | s/d | s/d |
| Curitiba/PR | 3º | 1º a 66º | 2º | 1º a 49º |
| Nova Lima/MG | 60º | 11º a 407º | 58º | 11º a 390º |
| Cornélio Procópio/PR | 2º | 1º a 24º | 3º | 1º a 26º |
| Gabriel Monteiro/SP | 45º | 13º a 456º | 43º | 14º a 469º |
| Luzerna/SC | 16º | 1º a 139º | 14º | 1º a 127º |
| Itupeva/SP | 21º | 6º a 120º | 21º | 6º a 120º |
| Rafard/SP | 11º | 2º a 111º | 11º | 2º a 103º |
| Presidente Lucena/RS | 50º | 9º a 474º | 47º | 9º a 482º |
| Adamantina/SP | 8º | 2º a 34º | 5º | 1º a 25º |
| Maringá/PR | 9º | 1º a 64º | 7º | 1º a 53º |
| Alto Alegre/RS | 91º | 41º a 1.491º | 95º | 42º a 1.495º |
| Ribeirão Preto/SP | 4º | 1º a 42º | 8º | 2º a 44º |
| Brasília/DF | s/d | s/d | s/d | s/d |
| Barra Bonita/SP | 7º | 2º a 68º | 9º | 2º a 67º |
| Araraquara/SP | 10º | 2º a 68º | 10º | 2º a 65º |
| Porto Alegre/RS | 301º | 60º a 1.165º | 233º | 48º a 1.037º |

| Cidade | Capacidade fiscal | Com condições sociais (3b) | Intervalo de 95% |
|:--------------------------|-----------:|-----------:|-----------:|
| Gavião Peixoto/SP | 90º | 5º | 2º a 67º |
| Jundiaí/SP | 1.536º | 124º | 38º a 518º |
| Osvaldo Cruz/SP | 4.894º | 35º | 11º a 341º |
| Pompéia/SP | 1.583º | 9º | 1º a 124º |
| Fernando de Noronha/PE | s/d | s/d | s/d |
| Curitiba/PR | 2.656º | 860º | 349º a 1.946º |
| Nova Lima/MG | 264º | 77º | 12º a 532º |
| Cornélio Procópio/PR | 4.429º | 27º | 5º a 272º |
| Gabriel Monteiro/SP | 563º | 171º | 64º a 1.962º |
| Luzerna/SC | 1.376º | 56º | 4º a 553º |
| Itupeva/SP | 1.146º | 36º | 12º a 155º |
| Rafard/SP | 2.181º | 64º | 36º a 615º |
| Presidente Lucena/RS | 558º | 325º | 60º a 2.856º |
| Adamantina/SP | 2.864º | 121º | 14º a 551º |
| Maringá/PR | 3.072º | 312º | 88º a 826º |
| Alto Alegre/RS | 154º | 32º | 21º a 2.613º |
| Ribeirão Preto/SP | 3.902º | 548º | 230º a 1.161º |
| Brasília/DF | s/d | s/d | s/d |
| Barra Bonita/SP | 3.634º | 389º | 261º a 1.656º |
| Araraquara/SP | 3.431º | 201º | 71º a 684º |
| Porto Alegre/RS | 2.592º | 3.510º | 2.035º a 4.915º |

| Cidade | Eficiência, DEA (95%) | Eficiência, SFA (95%) |
|:--------------------------|-----------:|-----------:|
| Gavião Peixoto/SP | 212º a 782º | 110º a 4.961º |
| Jundiaí/SP | 320º a 548º | 206º a 5.050º |
| Osvaldo Cruz/SP | 27º a 377º | 133º a 4.754º |
| Pompéia/SP | 395º a 663º | 125º a 4.995º |
| Fernando de Noronha/PE | s/d | s/d |
| Curitiba/PR | 54º a 295º | 133º a 4.731º |
| Nova Lima/MG | 2.622º a 3.153º | 1.135º a 5.406º |
| Cornélio Procópio/PR | 90º a 308º | 213º a 5.302º |
| Gabriel Monteiro/SP | 27º a 442º | 101º a 4.528º |
| Luzerna/SC | 37º a 1.083º | 118º a 4.783º |
| Itupeva/SP | 894º a 1.841º | 167º a 4.655º |
| Rafard/SP | 105º a 416º | 69º a 4.725º |
| Presidente Lucena/RS | 119º a 1.892º | 78º a 4.927º |
| Adamantina/SP | 182º a 338º | 298º a 5.119º |
| Maringá/PR | 33º a 142º | 115º a 4.755º |
| Alto Alegre/RS | 199º a 3.790º | 269º a 5.141º |
| Ribeirão Preto/SP | 58º a 371º | 162º a 5.026º |
| Brasília/DF | s/d | s/d |
| Barra Bonita/SP | 81º a 272º | 763º a 5.283º |
| Araraquara/SP | 188º a 392º | 135º a 4.990º |
| Porto Alegre/RS | 51º a 423º | 147º a 5.181º |

![Top 20 por critério](figuras/f2_top20_por_criterio.png)

## 3.1 As quatro cidades pedidas

**Conferência do nome.** Há três municípios chamados Alto Alegre: no RS (código 4300554, 16º), em SP (3501103, 1.219º) e em RR (1400050, 5.568º). O do topo é o gaúcho.

**Curitiba/PR.** É a posição mais resistente das quatro ao dinheiro e ao uso regional: 3º e 2º. Com receita por habitante perto da mediana do país, tem um dos IPS mais altos. Mas as suas condições sociais são muito melhores que a média; diante delas, fica em 860º (de 349º a 1.946º). Sem os indicadores sobrepostos, cai para 210º. Contra as 15 mais parecidas, faz +3,2 pontos (IC de 2,0 a 4,5).

**Porto Alegre/RS.** É a 352ª no IPS e a 23ª entre as 41 de mais de 500 mil habitantes. A capacidade fiscal é quase igual à de Curitiba (R$ 5.357 e R$ 5.294 por habitante), mas 4,4 pontos a menos de IPS. Curitiba ficou acima em praticamente todas as simulações. As maiores distâncias para Curitiba estão em qualidade do meio ambiente (15,2 pontos), segurança pessoal (14,7 pontos), acesso ao conhecimento básico (12,4 pontos), moradia (9,9 pontos). O ajuste regional a ajuda um pouco, de 301º para 233º, porque 42% das internações na cidade são de gente de fora. Diante das suas condições sociais, fica em 3.510º, e contra as mais parecidas a diferença não é clara (-1,1 ponto, IC de -3,0 a 1,1).

**Presidente Lucena/RS.** Tem 3.077 habitantes. É a primeira do país sem os indicadores sobrepostos, então a nota não depende deles. O ponto fraco é o tamanho: só o acaso a levaria de 3º a 127º. Com capacidade fiscal alta (558º), desce para 50º no ajuste.

**Alto Alegre/RS.** É a posição menos firme das 20. Com 1.800 habitantes, não teve nenhum homicídio nem violência notificada contra mulheres ou negros nos dados do IPS, e os cinco indicadores de violência somam 3,7 pontos a mais que no município mediano. Se o acaso fosse outro, ficaria de 19º a 484º; com os pesos também, de 7º a 765º. Só continua entre as 20 em 10% das simulações. Zero violência notificada também pode ser falta de registro. Ainda assim, está 6,9 pontos acima das cidades parecidas (IC de 1,7 a 8,5).

**Em comparação direta no IPS:** Presidente Lucena fica acima de Porto Alegre em 98% das simulações, Alto Alegre em 79%, e Curitiba fica acima de Presidente Lucena em 72%.

## 3.2 Uma a uma

Entre parênteses, quantos pontos de IPS cada indicador soma ou tira em relação ao município mediano do país.

**Gavião Peixoto/SP** (4.702 habitantes; 1º no país, 1º no Estado)

- **A nota:** sobe com mulheres empregadas com ensino superior (+2,0), empregados com ensino superior (+1,7), ações para direitos de minorias (+1,0). Perde com nota mediana no Enem (-0,3), suicídios (-0,2).
- **Dinheiro:** R$ 14.030 por habitante (90º). Descontado isso, fica em 13º; com o uso regional, em 13º.
- **Parecidas:** +9,8 pontos em relação às 15 mais parecidas (IC de 6,5 a 11,9). Gasta R$ 13.607 por habitante; elas, R$ 11.565.

**Jundiaí/SP** (443.221 habitantes; 2º no país, 2º no Estado)

- **A nota:** sobe com ações para direitos de minorias (+1,6), mulheres empregadas com ensino superior (+1,5), empregados com ensino superior (+1,4). Perde com famílias em situação de rua (-1,6), violência notificada contra indígenas (-0,6).
- **Dinheiro:** R$ 6.539 por habitante (1.536º). Descontado isso, fica em 6º; com o uso regional, em 4º.
- **Parecidas:** +4,2 pontos em relação às 15 mais parecidas (IC de 2,8 a 5,8). Gasta R$ 7.140 por habitante; elas, R$ 6.197.

**Osvaldo Cruz/SP** (31.272 habitantes; 3º no país, 3º no Estado)

- **A nota:** sobe com violência notificada contra negros (+0,8), violência notificada contra mulheres (+0,8), assassinatos de jovens (+0,7). Perde com famílias em situação de rua (-0,3), paridade de negros na câmara municipal (-0,2).
- **Dinheiro:** R$ 3.857 por habitante (4.894º). Descontado isso, fica em 1º; com o uso regional, em 1º.
- **Parecidas:** +5,9 pontos em relação às 15 mais parecidas (IC de 3,6 a 7,3). Gasta R$ 4.008 por habitante; elas, R$ 4.449.

**Pompéia/SP** (20.196 habitantes; 3º no país, 3º no Estado)

- **A nota:** sobe com empregados com ensino superior (+1,7), mulheres empregadas com ensino superior (+1,3), violência notificada contra mulheres (+0,9). Perde com obesidade (-0,4), paridade de gênero na câmara municipal (-0,3).
- **Dinheiro:** R$ 6.453 por habitante (1.583º). Descontado isso, fica em 5º; com o uso regional, em 6º.
- **Parecidas:** +8,8 pontos em relação às 15 mais parecidas (IC de 6,7 a 12,1). Gasta R$ 7.302 por habitante; elas, R$ 5.900.

**Fernando de Noronha/PE** (3.167 habitantes; 5º no país, 1º no Estado)

- **A nota:** sobe com mulheres empregadas com ensino superior (+1,9), empregados com ensino superior (+1,3), densidade telefonia móvel (+0,8). Perde com qualidade de internet móvel (-0,7), famílias em situação de rua (-0,5).
- **Contas:** não tem declaração de prefeitura, então fica fora dos rankings 2 a 5 e da comparação com cidades parecidas.
- **Cuidado:** o acaso dos eventos raros sozinho a levaria de 14º a 203º.

**Curitiba/PR** (1.773.718 habitantes; 6º no país, 1º no Estado)

- **A nota:** sobe com ações para direitos de minorias (+2,0), mulheres empregadas com ensino superior (+2,0), empregados com ensino superior (+1,7). Perde com famílias em situação de rua (-2,0), violência notificada contra indígenas (-0,6).
- **Dinheiro:** R$ 5.294 por habitante (2.656º). Descontado isso, fica em 3º; com o uso regional, em 2º.
- **Parecidas:** +3,2 pontos em relação às 15 mais parecidas (IC de 2,0 a 4,5). Gasta R$ 5.781 por habitante; elas, R$ 5.467.
- **Cuidado:** sem os dez indicadores sobrepostos, cai para 210º; diante das suas condições sociais, fica em 860º; há poucas cidades de fato parecidas com ela.

**Nova Lima/MG** (111.697 habitantes; 7º no país, 1º no Estado)

- **A nota:** sobe com mulheres empregadas com ensino superior (+2,0), empregados com ensino superior (+1,7), ações para direitos de minorias (+1,5). Perde com famílias em situação de rua (-0,5), domicílios com iluminação elétrica adequada (-0,4).
- **Dinheiro:** R$ 11.228 por habitante (264º). Descontado isso, fica em 60º; com o uso regional, em 58º.
- **Parecidas:** +5,3 pontos em relação às 15 mais parecidas (IC de 2,4 a 8,4). Gasta R$ 10.512 por habitante; elas, R$ 8.967.
- **Cuidado:** sem os dez indicadores sobrepostos, cai para 322º; há poucas cidades de fato parecidas com ela.

**Cornélio Procópio/PR** (45.206 habitantes; 8º no país, 2º no Estado)

- **A nota:** sobe com ações para direitos de minorias (+1,6), mulheres empregadas com ensino superior (+1,3), empregados com ensino superior (+1,1). Perde com famílias em situação de rua (-0,6), cobertura vacinal (poliomielite) (-0,2).
- **Dinheiro:** R$ 4.160 por habitante (4.429º). Descontado isso, fica em 2º; com o uso regional, em 3º.
- **Parecidas:** +6,5 pontos em relação às 15 mais parecidas (IC de 4,1 a 9,0). Gasta R$ 4.289 por habitante; elas, R$ 4.782.
- **Cuidado:** sem os dez indicadores sobrepostos, cai para 184º.

**Gabriel Monteiro/SP** (2.763 habitantes; 8º no país, 5º no Estado)

- **A nota:** sobe com violência notificada contra mulheres (+1,3), violência notificada contra negros (+0,8), assassinatos de jovens (+0,7). Perde com obesidade (-0,1), emissões de CO₂e por habitante (-0,1).
- **Dinheiro:** R$ 9.361 por habitante (563º). Descontado isso, fica em 45º; com o uso regional, em 43º.
- **Parecidas:** +5,1 pontos em relação às 15 mais parecidas (IC de 2,1 a 6,3). Gasta R$ 9.748 por habitante; elas, R$ 8.676.
- **Cuidado:** o acaso dos eventos raros sozinho a levaria de 5º a 122º.

**Luzerna/SC** (5.794 habitantes; 10º no país, 1º no Estado)

- **A nota:** sobe com programas de direitos humanos (+1,4), ações para direitos de minorias (+1,1), violência notificada contra negros (+0,8). Perde com suicídios (-0,3), domicílios com coleta de resíduos adequada (-0,3).
- **Dinheiro:** R$ 6.832 por habitante (1.376º). Descontado isso, fica em 16º; com o uso regional, em 14º.
- **Parecidas:** +7,2 pontos em relação às 15 mais parecidas (IC de 4,9 a 10,2). Gasta R$ 7.401 por habitante; elas, R$ 7.948.

**Itupeva/SP** (70.616 habitantes; 11º no país, 6º no Estado)

- **A nota:** sobe com mulheres empregadas com ensino superior (+1,2), empregados com ensino superior (+1,2), ações para direitos de minorias (+1,1). Perde com violência notificada contra indígenas (-0,7), domicílios com iluminação elétrica adequada (-0,5).
- **Dinheiro:** R$ 7.300 por habitante (1.146º). Descontado isso, fica em 21º; com o uso regional, em 21º.
- **Parecidas:** +5,6 pontos em relação às 15 mais parecidas (IC de 3,8 a 8,0). Gasta R$ 7.237 por habitante; elas, R$ 6.413.
- **Cuidado:** sem os dez indicadores sobrepostos, cai para 160º.

**Rafard/SP** (8.965 habitantes; 11º no país, 6º no Estado)

- **A nota:** sobe com violência notificada contra negros (+0,8), ações para direitos de minorias (+0,8), assassinatos de jovens (+0,7). Perde com obesidade (-0,3), consumo de ultraprocessados (-0,2).
- **Dinheiro:** R$ 5.694 por habitante (2.181º). Descontado isso, fica em 11º; com o uso regional, em 11º.
- **Parecidas:** +5,6 pontos em relação às 15 mais parecidas (IC de 3,0 a 6,8). Gasta R$ 6.406 por habitante; elas, R$ 5.992.

**Presidente Lucena/RS** (3.077 habitantes; 13º no país, 1º no Estado)

- **A nota:** sobe com densidade de internet banda larga fixa (+1,2), mortalidade entre 15 e 50 anos (+0,9), violência notificada contra negros (+0,8). Perde com paridade de negros na câmara municipal (-0,5), supressão da vegetação primária e secundária (-0,3).
- **Dinheiro:** R$ 9.383 por habitante (558º). Descontado isso, fica em 50º; com o uso regional, em 47º.
- **Parecidas:** +5,8 pontos em relação às 15 mais parecidas (IC de 2,1 a 8,2). Gasta R$ 8.702 por habitante; elas, R$ 8.781.
- **Cuidado:** o acaso dos eventos raros sozinho a levaria de 3º a 127º; diante das suas condições sociais, fica em 325º.

**Adamantina/SP** (34.687 habitantes; 14º no país, 8º no Estado)

- **A nota:** sobe com mulheres empregadas com ensino superior (+1,8), empregados com ensino superior (+1,2), densidade de internet banda larga fixa (+0,8). Perde com obesidade (-0,3), famílias em situação de rua (-0,3).
- **Dinheiro:** R$ 5.151 por habitante (2.864º). Descontado isso, fica em 8º; com o uso regional, em 5º.
- **Parecidas:** +4,7 pontos em relação às 15 mais parecidas (IC de 2,9 a 7,1). Gasta R$ 7.702 por habitante; elas, R$ 5.121.

**Maringá/PR** (409.657 habitantes; 15º no país, 3º no Estado)

- **A nota:** sobe com mulheres empregadas com ensino superior (+1,7), empregados com ensino superior (+1,4), densidade de internet banda larga fixa (+1,2). Perde com famílias em situação de rua (-1,5), violência notificada contra indígenas (-0,8).
- **Dinheiro:** R$ 4.996 por habitante (3.072º). Descontado isso, fica em 9º; com o uso regional, em 7º.
- **Parecidas:** +2,9 pontos em relação às 15 mais parecidas (IC de 1,7 a 4,1). Gasta R$ 5.385 por habitante; elas, R$ 5.690.
- **Cuidado:** diante das suas condições sociais, fica em 312º.

**Alto Alegre/RS** (1.800 habitantes; 16º no país, 2º no Estado)

- **A nota:** sobe com violência notificada contra mulheres (+1,3), mulheres empregadas com ensino superior (+0,9), violência notificada contra negros (+0,8). Perde com índice de abastecimento de água (-0,9), qualidade de internet móvel (-0,7).
- **Dinheiro:** R$ 12.593 por habitante (154º). Descontado isso, fica em 91º; com o uso regional, em 95º.
- **Parecidas:** +6,9 pontos em relação às 15 mais parecidas (IC de 1,7 a 8,5). Gasta R$ 12.728 por habitante; elas, R$ 11.996.
- **Cuidado:** o acaso dos eventos raros sozinho a levaria de 19º a 484º.

**Ribeirão Preto/SP** (698.642 habitantes; 17º no país, 9º no Estado)

- **A nota:** sobe com programas de direitos humanos (+1,5), ações para direitos de minorias (+1,5), mulheres empregadas com ensino superior (+1,3). Perde com famílias em situação de rua (-1,1), violência notificada contra indígenas (-0,5).
- **Dinheiro:** R$ 4.482 por habitante (3.902º). Descontado isso, fica em 4º; com o uso regional, em 8º.
- **Parecidas:** +2,3 pontos em relação às 15 mais parecidas (IC de 0,9 a 4,0). Gasta R$ 5.471 por habitante; elas, R$ 5.478.
- **Cuidado:** sem os dez indicadores sobrepostos, cai para 194º; diante das suas condições sociais, fica em 548º.

**Brasília/DF** (2.817.381 habitantes; 18º no país, 1º no Estado)

- **A nota:** sobe com mulheres empregadas com ensino superior (+2,0), empregados com ensino superior (+1,7), ações para direitos de minorias (+1,6). Perde com famílias em situação de rua (-2,0), violência notificada contra indígenas (-0,6).
- **Contas:** não tem declaração de prefeitura, então fica fora dos rankings 2 a 5 e da comparação com cidades parecidas.
- **Cuidado:** é Estado e município ao mesmo tempo, e sem os dez indicadores sobrepostos seria a 509ª.

**Barra Bonita/SP** (34.346 habitantes; 19º no país, 10º no Estado)

- **A nota:** sobe com densidade de internet banda larga fixa (+1,1), ações para direitos de minorias (+0,8), assassinatos de jovens (+0,7). Perde com cobertura vacinal (poliomielite) (-0,5), paridade de negros na câmara municipal (-0,3).
- **Dinheiro:** R$ 4.639 por habitante (3.634º). Descontado isso, fica em 7º; com o uso regional, em 9º.
- **Parecidas:** +4,3 pontos em relação às 15 mais parecidas (IC de 2,0 a 5,2). Gasta R$ 5.423 por habitante; elas, R$ 4.876.
- **Cuidado:** diante das suas condições sociais, fica em 389º.

**Araraquara/SP** (242.228 habitantes; 20º no país, 11º no Estado)

- **A nota:** sobe com ações para direitos de minorias (+1,8), programas de direitos humanos (+1,4), densidade de internet banda larga fixa (+1,2). Perde com famílias em situação de rua (-1,3), violência notificada contra indígenas (-0,7).
- **Dinheiro:** R$ 4.761 por habitante (3.431º). Descontado isso, fica em 10º; com o uso regional, em 10º.
- **Parecidas:** +3,1 pontos em relação às 15 mais parecidas (IC de 1,7 a 4,7). Gasta R$ 5.916 por habitante; elas, R$ 5.136.
- **Cuidado:** sem os dez indicadores sobrepostos, cai para 189º.

**Um padrão comum.** Em 15 das 20, emprego com ensino superior está entre os quatro indicadores que mais somam pontos. Nas grandes, famílias em situação de rua são a maior perda.

# 4. Porte e cidades parecidas

## 4.1 Por porte

![Porte](figuras/f4_porte.png)

| Habitantes | IPS (%) | Recursos (%) | Ajuste 3 (%) | Ajuste 3b (%) | DEA (%) |
|:--------------------------|-----------:|-----------:|-----------:|-----------:|-----------:|
| até 5 mil | 23 | 65 | 15 | 23 | 12 |
| 5 a 10,2 mil | 16 | 10 | 17 | 20 | 16 |
| 10,2 a 20 mil | 12 | 4 | 14 | 17 | 16 |
| 20 a 50 mil | 18 | 4 | 21 | 19 | 25 |
| 50 a 100 mil | 30 | 5 | 35 | 23 | 33 |
| 100 a 500 mil | 51 | 6 | 57 | 21 | 53 |
| mais de 500 mil | 76 | 0 | 80 | 22 | 62 |

Parte das cidades de cada porte no quinto superior. O esperado, se o porte não importasse, seria 20%. Recursos é o ranking 2.

- **As grandes lideram o IPS:** 76% das de mais de 500 mil estão no quinto superior, contra 23% das de até 5 mil. Quem fica pior são as de 10 a 20 mil.
- **Diante de condições parecidas, o porte quase não separa.** Todas as faixas ficam entre 17% e 23%.
- **Cidade pequena aparece mais nos extremos porque oscila mais.** O acaso move a nota de uma cidade de até 5 mil habitantes em 0,82 ponto; na de mais de 500 mil, em 0,05. 29% das menores têm zero nos três indicadores de homicídio do IPS.

## 4.2 Com cidades estruturalmente semelhantes

Para 5.563 cidades foram escolhidas as 15 mais parecidas em população, densidade, urbanização, renda, pobreza, idade, PIB por habitante, alfabetização de 2010 e capacidade fiscal. O IPS não entra na escolha.

- **854 cidades (15%) estão acima das parecidas**, 1.075 (19%) abaixo, e 3.634 sem diferença clara.
- **As 18 primeiras do IPS com contas estão todas acima das suas parecidas.** A vantagem vai de +2,3 pontos (Ribeirão Preto) a +9,8 (Gavião Peixoto). Parte disso é esperada: quem é escolhido por ter nota alta tende a superar os parecidos.
- **Limite.** Curitiba, Porto Alegre e Nova Lima têm poucas equivalentes; a coluna `comparacao_fraca` marca esses casos.

A tabela `cidades_parecidas` traz a lista de cada cidade.

# 5. Estados

![Mapa](figuras/f5_mapa.png)

- **São Paulo domina o topo do IPS:** 73% das suas cidades estão no quinto superior do país. Com as condições sociais descontadas, 29%.
- **O Rio Grande do Sul cai** de 26% para 8%. **O Ceará sobe** de 3% para 41%.
- **Dentro de cada Estado a dúvida é parecida:** de 40% a 69% das cidades têm posição definida.

| Estado e primeira no IPS | Cidades | Podem ser a primeira | Posição definida (%) | No alto, IPS (%) | No alto, 3b (%) |
|:--------------------------|-----------:|-----------:|-----------:|-----------:|-----------:|
| AC: Rio Branco | 22 | 1 | 41 | 0 | 27 |
| AL: Piranhas | 102 | 8 | 45 | 0 | 18 |
| AM: Manaus | 62 | 3 | 58 | 0 | 47 |
| AP: Macapá | 16 | 4 | 69 | 0 | 50 |
| BA: Abaíra | 417 | 6 | 48 | 0 | 11 |
| CE: Pacujá | 184 | 4 | 40 | 3 | 41 |
| ES: João Neiva | 78 | 3 | 58 | 14 | 18 |
| GO: Rio Quente | 246 | 2 | 43 | 17 | 20 |
| MA: São Luís | 217 | 1 | 49 | 0 | 15 |
| MG: Nova Lima | 853 | 6 | 58 | 21 | 17 |
| MS: Campo Grande | 79 | 2 | 51 | 10 | 26 |
| MT: Cuiabá | 142 | 5 | 62 | 4 | 16 |
| PA: Belém | 144 | 3 | 62 | 0 | 14 |
| PB: Campina Grande | 223 | 4 | 44 | 7 | 35 |
| PE: Fernando de Noronha | 185 | 1 | 45 | 2 | 23 |
| PI: Olho D'Água do Piauí | 224 | 5 | 43 | 2 | 33 |
| PR: Curitiba | 399 | 4 | 52 | 26 | 20 |
| RJ: Resende | 92 | 6 | 55 | 18 | 5 |
| RN: Santana do Seridó | 167 | 6 | 44 | 4 | 15 |
| RO: Rolim de Moura | 52 | 4 | 46 | 0 | 29 |
| RR: Boa Vista | 15 | 1 | 47 | 7 | 7 |
| RS: Presidente Lucena | 497 | 7 | 53 | 26 | 8 |
| SC: Luzerna | 295 | 4 | 53 | 34 | 18 |
| SE: São Francisco | 75 | 4 | 43 | 8 | 31 |
| SP: Gavião Peixoto | 645 | 3 | 45 | 73 | 29 |
| TO: Palmas | 139 | 1 | 47 | 1 | 8 |

"No alto" é estar no quinto superior do país. Os rankings estaduais usam as mesmas notas e simulações do nacional. Brasília não tem ranking estadual, porque é a única cidade do DF. Em Roraima (15 cidades), Amapá (16) e Acre (22), um quinto são três ou quatro cidades, então a faixa muda com pouco.

# 6. Cobertura

| Ranking | Cidades | Cobertura (%) | População coberta (%) |
|:--------------------------|-----------:|-----------:|-----------:|
| IPS original | 5.570 | 99,98 | 100,0 |
| Capacidade fiscal por habitante | 5.569 | 99,96 | 98,6 |
| Desempenho social ajustado pela capacidade fiscal | 5.568 | 99,95 | 98,6 |
| Eficiência técnica estimada | 5.563 | 99,86 | 98,6 |
| Desempenho ajustado pelo uso regional de serviços | 5.568 | 99,95 | 98,6 |

**Quem ficou fora.** Boa Esperança do Norte/MT não tem nota no IPS. Brasília e Fernando de Noronha não têm contas de prefeitura e ficam fora dos rankings 2 a 5, embora estejam entre as 20 primeiras do IPS. Cinco cidades instaladas depois do Censo 2010 ficam fora do ranking 4 e da versão 3b. A lista com os motivos está em `municipios_sem_ranking`. Nada foi preenchido.

**Declarações fora do padrão.** Além das 91 excluídas na Fase II, 10 anos de 10 cidades foram ignorados, porque a capacidade daquele ano era menor que 1/3 ou maior que 3 vezes a mediana da própria cidade (`anos_fiscais_excluidos`).

# 7. Hipóteses

| Hipótese | Resultado |
|:--------------------------------------------|:------------------------------------------------|
| O ranking do IPS mostra a ordem real das cidades | **Rejeitada.** Mostra faixas; 36% não têm nem o lado da lista definido |
| As primeiras do IPS só estão lá porque têm mais dinheiro | **Rejeitada.** 13 de 18 continuam entre as 20 com a capacidade fiscal descontada |
| As primeiras do IPS estão lá porque vivem condições sociais melhores | **Compatível com os dados, em boa parte.** Só 2 de 18 continuam entre as 20; 18 das 18 seguem no quinto superior pela posição estimada |
| Descontar o atendimento regional muda a ordem | **Rejeitada** na despesa municipal: correlação de 1,00, e nas cidades que prestam serviços à região a troca típica é de 49 posições |
| Cidades grandes têm desempenho melhor | **Só na nota bruta.** Com condições parecidas, a vantagem some |
| Cidades pequenas são mal colocadas | **Rejeitada:** 23% das de até 5 mil estão no quinto superior do IPS, mas com posição instável |
| A definição de capacidade fiscal não importa | **Rejeitada** se as transferências saem; sustentada entre as definições que as incluem |
| É possível apontar as cidades mais eficientes | **Rejeitada** com estes dados e métodos |

# 8. Limitações

- **Resíduo não é gestão.** Os rankings 3 e 5 medem a distância até o típico. Nela entram história, localização, ação do Estado e da União, erro de medida e acaso.
- **O acaso foi tratado indicador por indicador.** Homicídios de jovens e de mulheres fazem parte do total de homicídios, mas foram sorteados separadamente. As contagens foram refeitas a partir das taxas e da população, supondo médias de cinco anos, o que os dados confirmam nos homicídios; nos outros indicadores é a regra geral do IPS [1].
- **O risco de fundo puxa cada cidade para o padrão do seu Estado e porte.** Uma cidade pequena de fato excepcional pode ficar com intervalo mais pessimista do que merece.
- **Violência notificada.** Zero caso pode ser ausência de violência ou de registro. O IPS premia os dois.
- **Dois componentes do IPS não são refeitos por inteiro** (Fase III). As simulações somam a variação à nota publicada, em vez de recalcular tudo.
- **Posições do IPS com empate.** O site publica duas casas decimais e desempata com as demais, que não são públicas. Aqui, notas iguais têm a mesma posição.
- **Um IPS só.** Edições de 2024 e 2025 não são estritamente comparáveis, então não há como observar se a posição se repete de um ano para o outro.
- **Capacidade fiscal não desconta custo.** Prestar o mesmo serviço custa mais em cidade pequena ou espalhada (Fase III). A versão 3b considera isso só em parte.
- **Uso regional incompleto.** Hospitais estaduais e federais e consórcios não entram, e as internações são de um ano.
- **Fernando de Noronha** é um distrito de Pernambuco. O IPS o trata como município.

# 9. Próximo passo

A **Fase VI** pode testar o que os rankings não respondem: se o dinheiro extra do FPM melhora resultados ou aumenta a máquina. Ela começa pelo achado da Fase II, o acúmulo de cidades logo acima dos limites de população no Censo 2022, que pode impedir a análise causal. Os rankings 3 e 5 não devem entrar nela como resultado, porque já descontam a receita.

# Referências

1. Instituto IPS Brasil. [IPS Brasil 2026, relatório metodológico](https://ipsbrasil.org.br/relatorios/download/IPSBrasil2026_RMETODOLOGICO_PT_DIGITAL.pdf).
2. Goldstein, H.; Spiegelhalter, D. J. League tables and their limitations: statistical issues in comparisons of institutional performance. Journal of the Royal Statistical Society, Series A, 1996.
3. OCDE e Centro Comum de Pesquisa da Comissão Europeia. Handbook on constructing composite indicators, 2008.
4. Tesouro Nacional, SICONFI, Declaração de Contas Anuais 2019 a 2025. IBGE, Censos 2010 e 2022 e PIB dos Municípios. Ministério da Saúde, SIH/SUS 2024.

As referências 2 e 3 tratam dos métodos usados e são citadas pelos dados bibliográficos; os textos não foram consultados nesta fase. Nenhuma fonte nova foi baixada: hashes e datas de acesso estão em `manifest/manifest.jsonl`. Como reproduzir: `python3 -I code/run_phase5.py`.
