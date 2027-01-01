---
title: "Projeto Federa: relatório executivo"
subtitle: "Dinheiro, tamanho e progresso social nos municípios brasileiros"
date: "29 de dezembro de 2026"
lang: pt-BR
---

# O principal

**As cidades muito pequenas recebem bem mais FPM por morador que as outras. Pobreza, necessidades e o custo extra delas não bastam para explicar esse valor. O estudo não mostra se o dinheiro delas é bem ou mal gasto.**

O FPM (Fundo de Participação dos Municípios) é a parte de impostos federais que a União reparte entre as prefeituras: R$ 198 bilhões em 2025. O Projeto Federa cruzou dados públicos dos 5.571 municípios: contas das prefeituras, FPM, Censo, internações do SUS e o IPS Brasil 2026, um índice de progresso social com nota de 0 a 100.

1. **Quem recebe:** as cidades de até 5 mil habitantes têm 2,0% da população e 10,1% do FPM.
2. **Quanto gastam:** 85% a mais por morador que cidades de 20 a 50 mil com resultados e condições sociais parecidos. É uma associação: não mede desperdício, ineficiência nem custo de ser pequena.
3. **O que o ranking do IPS mostra:** quem está no alto e quem está embaixo. A posição exata de uma cidade quase nunca é confiável.
4. **O que o FPM a mais provoca:** mais receita. O gasto também sobe em quase todos os modelos, mas o tamanho muda conforme o modelo e o período. Não detectamos melhora social, o que não prova que ela não exista. Vale para cidades de 8,5 a 61 mil habitantes. Para as menores, não há como testar.
5. **O que mudaria com outra regra:** só quem recebe. Nenhuma nova divisão do fundo gera economia.
6. **Quanto renderia fundir as cidades de até 5 mil:** não há previsão confiável. A conta no papel (R$ 17,8 bilhões por ano) ignora quase tudo o que mudaria. Os outros cenários são muito menores e somem se saúde, educação e demais serviços encarecerem cerca de 2,2% a 2,9%.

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
| As minicidades são muito beneficiadas pelo FPM | **Sim:** 5 vezes a fatia delas na população | Fato descritivo | Alta |
| Pobreza, necessidades e custo extra explicam o que elas recebem | **Não**, em nenhum de 8 mil sorteios de pesos | Simulação condicional | Alta |
| Cidade pequena gasta mais por morador, com resultados parecidos | **Sim**, 85% a mais até 5 mil habitantes | Associação | Alta |
| Com gasto igual, cidade pequena entrega menos | **Não detectado**, e um dos métodos discorda | Associação | Média |
| O gasto maior das pequenas vem dos hospitais vizinhos | **Não**, na conta com fluxos estimados | Associação | Boa |
| O ranking do IPS mostra a ordem real das cidades | **Não.** Mostra faixas | Associação | Boa |
| FPM a mais aumenta a receita | **Sim.** Boa parte é contábil: o FPM já é receita | Causal, sob hipóteses | Alta na direção |
| FPM a mais aumenta a despesa | **Provável.** O tamanho depende do modelo | Causal provisório | Média |
| FPM a mais vai sobretudo para a administração | **Sem sinal disso.** Ela cresce no ritmo do resto | Causal provisório | Média |
| FPM a mais melhora os indicadores sociais | **Não detectado.** Ganhos pequenos ou lentos são possíveis | Causal provisório | Baixa |
| Dividir igual por habitante ajuda os mais pobres | **Não.** O quinto mais pobre perderia 37% | Simulação condicional | Alta |
| Fundir pequenas economiza o que a conta no papel indica | **Não.** Quanto economizaria, não se sabe | Simulação condicional | Baixa |
| O dinheiro das minicidades é mal gasto | **Sem resposta** | Não identificado | Nenhuma |

# 1. Quem recebe o FPM

*Fatos descritivos. Dados de 2025.*

![FPM por morador e pobreza, por porte](figuras/e1_fpm_e_pobreza.png)

- **O valor cai com o tamanho.** São R$ 4.636 por morador nas cidades de até 5 mil habitantes e R$ 312 nas de mais de 500 mil. A média do país é R$ 928.
- **A causa está na regra.** Até 10.188 habitantes, a lei dá a todas as cidades do interior o mesmo peso no cálculo [1]. Dentro de um Estado, a cidade de mil moradores recebe em geral o mesmo que a de dez mil.
- **O dinheiro não acompanha a pobreza.** A faixa mais pobre é a de 17 a 30,6 mil habitantes: 49% dos moradores vivem com até meio salário mínimo por pessoa. Nas de até 5 mil, são 26%.
- **Manter a máquina explica só uma parte.** O custo fixo de administração e Câmara equivale a algo entre 23% e 30% do que as menores recebem acima da média por morador.
- **Depender de repasses é a regra no país.** No município mediano, 88% da receita corrente vem de transferências. A União e o Estado repassam 73% diretamente; o resto é quase todo Fundeb.

# 2. Quanto gasta a cidade pequena

*Associação entre cidades de condições sociais parecidas. Não prova causa.*

![Gasto e resultado por porte](figuras/e2_porte.png)

- **O gasto extra é grande e firme:** 85% nas cidades de até 5 mil habitantes (de 80% a 90%). Ele cai rápido com o tamanho: entre 10,2 e 20 mil, já é de 10%.
- **O motivo não é identificável aqui.** Pode ser custo de escala, gasto que acompanha o FPM maior, necessidades não medidas ou tudo isso. O FPM por morador das pequenas é quase só reflexo do tamanho: população e Estado explicam 98% dele, e quase nenhuma cidade de referência recebe tanto.
- **Não use modelos com receita ou FPM para dividir os 85% em causas.** Incluir a receita, o FPM ou só a população faz a diferença quase sumir, porque as três repetem o gasto ou o tamanho. Isso não quer dizer que a causa seja o dinheiro, nem que o custo de escala seja pequeno.
- **Os hospitais não explicam a diferença.** Em 2024, 36% das internações do SUS foram fora da cidade do paciente, e 92% no caso das cidades de até 5 mil. Quando cada cidade paga pelo que os seus moradores usam fora, a diferença fica entre 87% e 89%.
- **Gastar mais quase não anda junto com IPS melhor.** A pequena ligação que aparece no índice publicado depende de dois indicadores de emprego que contam também os servidores das prefeituras.

# 3. O que o ranking do IPS permite dizer

*Associação. A faixa junta o acaso dos indicadores e a escolha dos pesos do índice; não é margem de erro de uma ordem verdadeira.*

- **Leia faixas, não posições.** O intervalo de uma cidade típica cobre 27% da lista, cerca de 1.500 posições.
- **O dinheiro muda pouco o topo; as condições sociais mudam muito.** Das 20 primeiras, 18 têm contas de prefeitura. Dessas, 13 seguem entre as 20 quando se desconta a capacidade fiscal, e só 2 quando se descontam também renda, pobreza e outras condições.
- **O ranking de eficiência técnica não serve para apontar cidades.** Em 96% delas, a posição não fica definida.

| Cidade | Posição no IPS | Onde pode estar (95%) | Descontado o dinheiro | Descontadas também as condições sociais |
|:---|---:|:---|---:|---:|
| Curitiba/PR | 6º | 2º a 108º | 3º | 860º |
| Presidente Lucena/RS | 13º | 3º a 219º | 50º | 325º |
| Alto Alegre/RS | 16º | 7º a 765º | 91º | 32º |
| Porto Alegre/RS | 352º | 66º a 1.328º | 301º | 3.510º |

Curitiba é a posição mais resistente das quatro ao desconto do dinheiro. Alto Alegre é a menos firme: tem 1.800 habitantes, e nela um caso a mais de violência já muda a nota.

# 4. O que o FPM a mais provoca

*Receita: causal, sob hipóteses. Despesa e resultados sociais: causal provisório. Vale só para cidades de cerca de 8,5 a 61 mil habitantes.*

![Efeito de 10% a mais de FPM](figuras/e3_efeito_do_fpm.png)

O FPM sobe em degraus conforme a população. Isso permite comparar a mesma cidade, de 2014 a 2022, quando ela cai em partes diferentes do degrau.

- **A receita sobe:** +2,9% para cada 10% a mais de FPM (IC de 95% de 2,4 a 3,5). É mais ou menos o que a soma daria, porque o FPM faz parte da receita. O que o teste acrescenta: não há sinal de que a prefeitura passe a cobrar menos imposto.
- **A despesa sobe, mas quanto não está definido.** O modelo da versão auditada dá +2,1%. Comparando só anos do mesmo período, dá +1,4% (IC de 95% de 0,8 a 1,9): +1,6% em 2014 a 2018 e +0,8% em 2019 a 2022, este sem se distinguir de zero. Os modelos de 2014 a 2022 vão de 1,1% a 2,6%. Essa faixa mostra quanto a resposta depende do modelo; não é intervalo de confiança nem limite do efeito possível.
- **Administração e Câmara** não mostram sinal de ficar com a maior parte. A fatia delas varia +0,04 ponto (−0,17 a +0,25).
- **Melhora no IPS não foi detectada:** +0,12 ponto, com intervalo de −0,09 a +0,33. Os dados são pouco compatíveis com ganhos maiores que isso, mas não descartam os menores. Um estudo sobre os anos 1980, com limites parecidos, achou ganhos em escolaridade e pobreza [2].
- **As menores ficam de fora.** Abaixo de 10.188 habitantes não existe degrau, então não há com quem comparar as cidades de 2 ou 5 mil.

**Três ressalvas.** A comparação prevista no projeto confirma sozinha só a alta da receita; as que sustentam os outros números foram acrescentadas depois. Um teste simples de validade falhou; versões mais completas, feitas em seguida, passaram. E parte da alta vem da emenda entre 2014 a 2018 e 2019 a 2022, quando mudaram o plano de contas e a proteção legal do FPM: os dados não dizem se isso é efeito lento do dinheiro ou outra coisa.

**Um achado à parte.** No Censo 2022 há cerca de 3 cidades logo acima de um limite do FPM para cada uma logo abaixo. O mesmo ocorreu em censos anteriores [3]. Os dados não dizem a causa e **não autorizam acusar nenhum município**.

# 5. E se a regra do FPM fosse outra?

*Simulação condicional, com o total do fundo parado no valor de 2025.*

![Variação do FPM em três regras](figuras/e4_outras_regras.png)

- **Seguindo população, pobreza e necessidades, as cidades de até 5 mil sempre perdem.** Em 8 mil conjuntos de pesos, a queda vai de 42% a 80%. Ajustes menores, como tirar os degraus, quase não mudam o que elas recebem.
- **O que sustenta o valor atual é um piso por cidade.** Para manter o que recebem, seria preciso dar a cada município uma parte igual de R$ 11,3 a 13,4 milhões, perto de um terço do fundo. O custo fixo medido é de R$ 2,8 a 3,7 milhões.
- **Os mais pobres não ganham automaticamente.** O quinto mais pobre da população recebe mais que hoje em 56% dos sorteios. Depende do peso dado à pobreza.
- **Uma troca de uma vez seria brusca.** Na regra de população, pobreza e necessidades, 1.355 cidades perderiam mais de 20% da receita bruta. Com outras medidas de receita, seriam 1.502 ou 1.786.
- **Uma troca gradual é possível se o fundo crescer.** Com alta de 2% ao ano acima da inflação, toda dirigida a quem está abaixo do alvo, 43% da diferença some em dez anos. Ninguém recebe menos que hoje em valor real, mas quem está acima do alvo deixa de participar do crescimento.
- **Compensar as cidades que atendem pacientes de fora também só transfere dinheiro,** e quem paga são as menores e mais pobres. Só 84 dos 412 polos de saúde gastam mais recurso próprio que cidades parecidas.

# 6. Fundir ou dividir estruturas

*Simulação condicional. Não é previsão: ninguém observou uma fusão destas cidades. Os valores mudam com o que se supõe sobre serviços, servidores e transição.*

![Economia no papel e realizável](figuras/e5_economia.png)

**Fundir as cidades de até 5 mil habitantes: contas diferentes, que não se somam nem se confirmam**

| Conta | O que supõe | R$ bilhões |
|:---|:---|---:|
| Teórica | O grupo gastaria como uma cidade do tamanho somado | 17,8 por ano |
| Condicionada à receita | Receita também se soma; todas as áreas seguem a curva | 1,4 por ano |
| 10º ano, serviços sem mudança | Só administração e Câmara encolhem | 2,3 por ano |
| 10º ano, serviços pela curva | O anterior, com serviços mais caros | 1,5 por ano |
| Transição | 5% a 20% da administração das absorvidas | 0,6, uma vez |
| FPM que troca de cidade | Regra atual; não é economia | 10,8 por ano |

- **A economia pode sumir.** Zera o saldo do 10º ano um aumento de 2,9% no gasto com saúde, educação e demais áreas. Zera a soma de 20 anos, trazida a valor presente, um aumento de 2,2% a 2,7%. São duas medidas diferentes. Igualar salários, manter atendimento a mais distância ou ampliar cobertura poderia custar isso, e não há dado para medir.
- **O FPM perdido não é economia.** Pela lei atual, as cidades fundidas deixariam de receber R$ 10,8 bilhões por ano, que iriam para outras do mesmo Estado. Em 780 de 828 fusões, essa perda supera a economia do cenário com serviços sem mudança. Quem recebesse também gastaria: não há por que esperar queda no gasto municipal do país.
- **Dividir a administração entre vizinhas** renderia, com suposições do mesmo tipo, R$ 1,5 (0,8 a 2,6) bilhões por ano, sem extinguir cidades nem reduzir o FPM de ninguém.
- **Nenhuma das duas muda a escala das contas públicas.** Mesmo fundir todas as cidades abaixo de 20 mil habitantes renderia, no cenário com serviços sem mudança, 0,8% da despesa municipal do país.

**O que se sabe do caminho contrário.** Um estudo sobre as cidades criadas nos anos 1990 achou gasto por habitante maior no total (5,0%), na administração (7,4%), no Legislativo (11,1%), em transporte (18,5%), saúde (7,6%) e habitação (8,5%). Em educação e assistência não detectou mudança. O FPM por habitante dessas cidades subiu 12% [4]. Isso não diz quanto uma fusão economizaria: parte do gasto maior pode ser mais serviço ou mais dinheiro, e desfazer uma cidade não é o contrário de criá-la.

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
- **Há dois valores de FPM por morador nos relatórios.** Os R$ 4.636 daqui são o total da faixa em 2025, dividido pelos moradores. Os R$ 3.719 da Fase II são do município mediano, na média de 2019 a 2025. Os dois estão certos.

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
