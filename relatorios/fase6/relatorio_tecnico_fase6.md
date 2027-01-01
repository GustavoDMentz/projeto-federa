---
title: "Projeto Federa, Fase VI: investigação causal nos limites do FPM"
subtitle: "Relatório técnico"
date: "29 de dezembro de 2026"
lang: pt-BR
---

# Resumo

**O dinheiro extra do FPM aumenta a receita. A despesa também sobe em quase todos os modelos, mas o tamanho depende do modelo e do período. Melhora nos indicadores sociais não foi detectada, o que não prova que não exista.** Isso vale para cidades de cerca de 8,5 a 61 mil habitantes.

Esta é a terceira versão. A primeira usava as contas de 2019 a 2022; a segunda somou 2014 a 2018; esta incorpora uma auditoria independente. **O que a auditoria mudou está na seção 6**, com a família completa de modelos. Os números antigos estão em `docs/auditoria/`.

Para cada 10% a mais de FPM (perto de R$ 104 por habitante ao ano), comparando cada cidade com ela mesma:

- **Receita corrente:** +2,9% (IC 95% de +2,4 a +3,5). As outras duas comparações dão +3,0% e +2,9%. É o resultado mais firme.
- **Despesa total:** +2,1% (+1,6 a +2,7) no modelo da segunda versão, e +1,4 (+0,8 a +1,9)% quando só se comparam anos do mesmo período. **Nenhum dos dois é o valor definitivo.** Parte aparece no mesmo ano e parte no seguinte.
- **Administração e Legislativo:** +2,2% (+1,0 a +3,3), perto do ritmo da despesa. Mudança na fatia deles não foi detectada: +0,04 ponto percentual (−0,17 a +0,25).
- **IPS 2026:** +0,12 ponto (−0,09 a +0,33), na única comparação com precisão para isso. Não se distingue de zero.

**O teste clássico previsto no projeto é viável só em parte.** A comparação de cidades logo abaixo e logo acima dos limites funciona com as estimativas de população de 2013 a 2021. Não funciona com o Censo 2010, o Censo 2022 e a Contagem de 2007, em que há cerca de três cidades logo acima do limite para cada uma logo abaixo.

**Sobre a hipótese das minicidades: este método não alcança as menores.** Não existe limite do FPM abaixo de 10.188 habitantes. As 2.478 cidades do interior até esse tamanho recebem o mesmo coeficiente, e por isso não há com quem comparar as de 2 ou 5 mil. O que a Fase II mostrou (recebem muito mais por habitante) continua de pé; o efeito desse dinheiro nelas segue sem resposta.

# 1. O que mudou em relação à primeira versão

![Antes e depois](figuras/f7_antes_e_depois.png)

| Resultado | Comparação | Versão 1: 2019 a 2022 | Só 2014 a 2018 | Agora: 2014 a 2022 |
|:--------------------------|-----------:|-----------:|-----------:|-----------:|
| Receita (%) | Salto | +2,4 (−1,7 a +6,6) † | +6,0 (+1,9 a +10,0) | +4,4 (+1,5 a +7,2) |
| Receita (%) | Dentes de serra | +3,0 (+1,5 a +4,5) | +3,0 (+1,8 a +4,1) | +3,0 (+2,0 a +4,0) |
| Receita (%) | Mesma cidade | +2,5 (+1,7 a +3,3) | +2,2 (+1,6 a +2,9) | +2,9 (+2,4 a +3,5) |
| Despesa (%) | Salto | +1,4 (−2,5 a +5,3) † | +3,5 (−0,3 a +7,4) † | +2,8 (0,0 a +5,6) † |
| Despesa (%) | Dentes de serra | +2,2 (+0,8 a +3,7) | +2,4 (+1,3 a +3,5) | +2,3 (+1,4 a +3,3) |
| Despesa (%) | Mesma cidade | +0,7 (−0,3 a +1,8) † | +1,6 (+1,1 a +2,2) | +2,1 (+1,6 a +2,7) |
| Adm. e Legislativo (%) | Salto | +3,0 (−5,0 a +11,0) † | +7,6 (−0,3 a +15,6) † | +5,7 (−0,2 a +11,7) † |
| Adm. e Legislativo (%) | Dentes de serra | +3,1 (+0,3 a +5,8) | +3,9 (+2,0 a +5,8) | +3,6 (+1,8 a +5,4) |
| Adm. e Legislativo (%) | Mesma cidade | −0,7 (−2,7 a +1,3) † | +2,7 (+1,5 a +3,9) | +2,2 (+1,0 a +3,3) |
| Fatia adm. (p.p.) | Salto | +0,28 (−0,78 a +1,34) † | +0,37 (−0,85 a +1,58) † | +0,49 (−0,43 a +1,41) † |
| Fatia adm. (p.p.) | Dentes de serra | +0,06 (−0,37 a +0,49) † | +0,23 (−0,05 a +0,51) † | +0,16 (−0,11 a +0,43) † |
| Fatia adm. (p.p.) | Mesma cidade | −0,11 (−0,40 a +0,17) † | +0,20 (−0,02 a +0,42) † | +0,04 (−0,17 a +0,25) † |
| Investimento (%) | Salto | +3,3 (−9,6 a +16,2) † | +0,9 (−13,9 a +15,6) † | +3,2 (−7,1 a +13,5) † |
| Investimento (%) | Dentes de serra | +6,5 (+2,2 a +10,8) | +3,0 (−0,2 a +6,2) † | +4,4 (+1,5 a +7,2) |
| Investimento (%) | Mesma cidade | +5,3 (−1,0 a +11,6) † | +0,8 (−2,8 a +4,4) † | +6,1 (+2,8 a +9,5) |

IC de 95% entre parênteses. † não se distingue de zero. O salto é o efeito de passar o limite (FPM +9,9% em 2019 a 2022, +19,3% em 2014 a 2018 e +15,3% no conjunto); as outras duas comparações são para 10% a mais de FPM.

**Ficou mais firme**

- **Receita.** O salto no limite, o teste previsto no projeto, agora também mostra a alta. Trazido para 10% de FPM, dá +2,9%, quase igual às outras duas comparações.
- **Despesa (leitura revista na seção 6).** A comparação de cada cidade com ela mesma dava +0,7%, dentro da margem de erro. Agora dá +2,1%, bem acima dela.

**Mudou de resposta**

- **Gasto com administração e Legislativo.** A primeira versão dizia que ele não subia na comparação de cada cidade com ela mesma. Com nove anos, sobe +2,2%. O sinal vem dos anos novos; de 2019 a 2022, sozinhos, ele continua sem aparecer. Mudança na fatia continua sem ser detectada.

**Continua fraco ou ficou mais fraco**

- **Investimento.** O aumento aparece no conjunto, mas não nos anos novos sozinhos. Na mesma cidade, nenhum dos dois períodos o mostra separadamente.
- **Educação e pessoal.** Suas fatias na despesa caem um pouco. O gasto em educação sobe, menos que o total.
- **O teste do ano anterior,** feito agora pela primeira vez, falhou na forma simples e passou na forma completa (seção 5.5).
- **O salto no limite** ainda não confirma sozinho a alta da despesa (IC de 0,0 a +5,6).

Na mesma cidade, o conjunto dá mais do que cada período, porque também compara a cidade de 2014 a 2018 com ela mesma de 2019 a 2022. A seção 6 mede quanto do resultado vem daí.

**Não mudou:** os resultados sociais, que já usavam o FPM de 2014 a 2022, e a falta de resposta para as minicidades.

As especificações foram fixadas antes de ver os resultados novos e são as mesmas da primeira versão. Uma análise entrou depois, a da seção 5.5, e está identificada lá.

## 1.1 As contas novas

| Exercício | Municípios | Sem contas | % | Falta depende do lado do limite? (p) |
|:--------------------------|-----------:|-----------:|-----------:|-----------:|
| 2014 | 5.374 | 385 | 7,2 | 0,72 |
| 2015 | 5.369 | 143 | 2,7 | 0,91 |
| 2016 | 5.364 | 170 | 3,2 | 0,82 |
| 2017 | 5.365 | 45 | 0,8 | 0,59 |
| 2018 | 5.359 | 56 | 1,0 | 0,26 |
| 2019 | 5.349 | 36 | 0,7 | 0,20 |
| 2020 | 5.352 | 23 | 0,4 | 0,044 |
| 2021 | 5.346 | 16 | 0,3 | 0,97 |
| 2022 | 5.332 | 25 | 0,5 | 0,24 |

Municípios do interior com coeficiente abaixo de 3,8 e estimativa de população. Ninguém teve lacuna preenchida.

- **Em 2014 faltam contas de 7,2% das cidades,** muito mais que nos outros anos. No conjunto, a falta não depende do lado do limite (p = 0,30). Só 2020 dá p abaixo de 0,05, com 23 cidades sem contas.
- **O plano de contas mudou.** De 2014 a 2017 os códigos de receita eram outros, e de 2014 a 2016 os nomes das despesas também. As regras usadas estão em `regras_dca_2014_2018.csv`. Como cada cidade é comparada com outras do mesmo Estado e ano, uma quebra que atinja todas por igual não afeta o resultado.
- **Declarações impossíveis saíram:** 137 de 2014 a 2018, com receita ou despesa abaixo de um terço ou acima do triplo do normal da própria cidade.
- **Outras transferências:** algumas cidades lançaram todos os repasses como FPM. Esse item ficou sem valor quando o FPM declarado não bate com o pago.

# 2. Dá para fazer um teste causal?

O FPM sobe em degraus. Uma cidade com 10.188 habitantes tem coeficiente 0,6; com 10.189, tem 0,8. Se as cidades dos dois lados forem parecidas em tudo, menos no FPM, a diferença entre elas mostra o efeito do dinheiro. É a regressão descontínua. Ela só vale se ninguém conseguir escolher o lado em que fica.

## 2.1 As cidades se acumulam acima do limite?

![Acúmulo nos limites](figuras/f1_acumulo_nos_limites.png)

| População | Vale para | Até 2% abaixo | Até 2% acima | Teste de densidade (p) | Serve para o teste? |
|:--------------------------|-----------:|-----------:|-----------:|-----------:|-----------:|
| Contagem de 2007 | FPM de 2008 | 140 | 441 | menos de 0,001 | não |
| Estimativa de 2008 | FPM de 2009 | 225 | 191 | 0,30 | com ressalva |
| Estimativa de 2009 | FPM de 2010 | 210 | 207 | 0,41 | com ressalva |
| Censo 2010 | FPM de 2011 | 148 | 476 | menos de 0,001 | não |
| Estimativa de 2011 | FPM de 2012 | 184 | 373 | menos de 0,001 | não |
| Estimativa de 2012 | FPM de 2013 | 216 | 282 | 0,67 | com ressalva |
| Estimativa de 2013 | FPM de 2014 | 249 | 232 | 0,64 | sim |
| Estimativa de 2014 | FPM de 2015 | 245 | 250 | 0,92 | sim |
| Estimativa de 2015 | FPM de 2016 | 255 | 254 | 1,00 | sim |
| Estimativa de 2016 | FPM de 2017 | 240 | 251 | 0,27 | sim |
| Estimativa de 2017 | FPM de 2018 | 240 | 254 | 0,64 | sim |
| Estimativa de 2018 | FPM de 2019 | 242 | 263 | 0,77 | sim |
| Estimativa de 2019 | FPM de 2020 | 279 | 266 | 0,36 | sim |
| Estimativa de 2020 | FPM de 2021 | 245 | 289 | 0,80 | sim |
| Estimativa de 2021 | FPM de 2022 | 221 | 290 | 0,15 | com ressalva |
| Censo 2022, prévia | prévia, não usada no ano todo | 262 | 400 | 0,068 | não |
| Censo 2022, final | FPM de 2024 | 182 | 537 | menos de 0,001 | não |
| Estimativa de 2024 | FPM de 2025 | 208 | 224 | 0,56 | não: acúmulo deslocado |
| Estimativa de 2025 | FPM de 2026 | 217 | 225 | 0,81 | não: acúmulo deslocado |

Quinze primeiros limites. O teste de densidade é o de Cattaneo, Jansson e Ma: p baixo indica acúmulo.

- **Nas três vezes em que o IBGE contou as pessoas, há acúmulo; nas estimativas, em geral não.** A de 2011 ainda carrega o acúmulo do Censo 2010, que some nos anos seguintes. Em limites falsos, deslocados de 2% a 10%, ele não aparece.
- **Já era conhecido.** Monasterio [1] achou o mesmo em 2010 e em contagens anteriores, e Araujo e Mattos [2], nos Censos de 1991, 2000 e 2010. Para as estimativas, os autores concluem que não há acúmulo, mas a nota 16 do artigo admite que ele aparece em alguns anos, sem dizer quais. A novidade aqui é o Censo 2022.
- **A estimativa de 2021 tem um sinal fraco de acúmulo** (290 acima e 221 abaixo, a 2%). O teste de densidade não o confirma (p = 0,15). Os resultados foram refeitos sem o FPM de 2022, e as conclusões não mudam. A de 2012 tem o mesmo sinal e não é usada.
- **Em 2024 e 2025 o acúmulo não sumiu: só se afastou do limite.** O teste de densidade, que olha a borda do limite, não o vê. Mas 590 cidades em 2024 e 554 em 2025 estão de 2% a 6% acima dos seis primeiros limites, contra 342 a 426 nas estimativas de 2014 a 2021. Essas estimativas partem do Censo 2022 e carregam o acúmulo dele. Não servem para o teste e não foram usadas.
- **Depois da Contagem de 2007 o sinal é fraco:** 438 cidades em 2008, pouco acima desse intervalo, e 391 em 2009, já dentro dele. Por cautela, a checagem ano a ano da seção 4, a única que usa essas duas estimativas, foi refeita sem elas.

## 2.2 O que aconteceu no Censo 2022

![Da prévia ao resultado final](figuras/f2_previa_e_final.png)

Em dezembro de 2022 o IBGE divulgou uma prévia, com a coleta ainda aberta em 1.160 municípios [3]. O resultado final saiu em junho de 2023. Entre um e outro:

- Das 138 cidades até 1% abaixo de um limite na prévia, **90 terminaram acima dele (65%)**. Das 217 até 1% acima, 50 terminaram abaixo (23%).
- A população das que estavam logo abaixo cresceu, no caso típico, 1,0%. Nas que estavam logo acima, não mudou.
- A prévia já tinha acúmulo, menor (1,5 acima para cada uma abaixo; no final, 3,0).

**Isso é compatível com busca concentrada de moradores que faltavam onde faltava pouco, com contestações aceitas ou com registro indevido.** Os dados não separam as três coisas, e a primeira é legítima. Não autorizam acusar nenhuma cidade. Para o teste causal o efeito é o mesmo: quem está de cada lado deixou de ser obra do acaso.

## 2.3 As regras de transição

![Salto pago e duração](figuras/f3_transicao_e_duracao.png)

| FPM de | Protegidos, até 5% abaixo (%) | Salto da faixa (%) | Salto pago (%) | IC 95% |
|:--------------------------|-----------:|-----------:|-----------:|-----------:|
| 2008 | 2 | 19 | 18 | 17 a 19 |
| 2009 | 1 | 20 | 19 | 18 a 20 |
| 2010 | 1 | 19 | 19 | 17 a 20 |
| 2011 | 2 | 20 | 18 | 16 a 20 |
| 2012 | 2 | 21 | 20 | 19 a 22 |
| 2013 | 1 | 21 | 21 | 20 a 22 |
| 2014 | 0 | 19 | 19 | 18 a 20 |
| 2015 | 1 | 20 | 19 | 18 a 20 |
| 2016 | 1 | 20 | 20 | 18 a 21 |
| 2017 | 1 | 20 | 20 | 19 a 21 |
| 2018 | 2 | 19 | 19 | 18 a 20 |
| 2019 | 20 | 20 | 9 | 7 a 11 |
| 2020 | 18 | 20 | 11 | 9 a 13 |
| 2021 | 19 | 20 | 11 | 9 a 13 |
| 2022 | 18 | 20 | 9 | 7 a 12 |
| 2024 | 64 | 20 | 4 | 2 a 6 |
| 2025 | 43 | 19 | 10 | 8 a 12 |

- **De 2008 a 2018 a regra foi cumprida quase sem exceção.** Mais de 99,6% dos municípios receberam o coeficiente da sua faixa.
- **A partir de 2019 a Lei Complementar 165 [4] manteve o coeficiente de 2018 para quem caiu de faixa.** Cerca de um quinto das cidades logo abaixo do limite passou a receber como se estivesse acima, e o salto pago caiu pela metade. O método continua válido, porque compara os dois lados do limite e não quem recebeu a proteção, mas perde força.
- **Em 2024 o salto quase desapareceu,** porque a Lei Complementar 198/2023 protege quem perdeu população no Censo. O ano de 2023 teve duas regras e ficou fora.
- **O salto dura pouco.** Quem fica logo acima num ano recebe 18% a mais, 4% no ano seguinte e 2% dois anos depois, porque os vizinhos também cruzam o limite. Isso é decisivo para os resultados sociais (seção 4).

## 2.4 As cidades eram parecidas antes?

Valor p de um salto em características anteriores ao dinheiro analisado:

| Característica anterior | FPM 2014 a 2019 | FPM 2014 a 2022 | Censo 2010 | Censo 2022 |
|:--------------------------|-----------:|-----------:|-----------:|-----------:|
| Alfabetização em 2010 | 0,91 | 0,92 | 0,034 | 0,061 |
| Densidade em 2010 (log) | 0,80 | 0,42 | 0,45 | 0,94 |
| Esgoto em 2010 | 0,76 | 0,98 | 0,54 | 0,093 |
| Latitude | 0,46 | 0,50 | 0,21 | 0,55 |
| Longitude | 0,023 | 0,037 | 0,19 | 0,58 |
| Pobreza em 2010 | 0,35 | 0,66 | 0,037 | 0,009 |
| Renda mediana de 2010 (log) | 0,34 | 0,73 | 0,059 | 0,091 |
| Urbanização em 2010 | 0,72 | 0,78 | 0,78 | 0,014 |
| Água da rede em 2010 | 0,42 | 0,57 | 0,86 | 0,097 |
| Área (log) | 0,84 | 0,55 | 0,45 | 0,72 |

- Nas estimativas, só a longitude dá p abaixo de 0,05, nas duas amostras (2 de 20 testes), o que o acaso explica. Nenhum resiste à correção por vários testes.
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

| Por habitante, em % | Salto no limite (FPM +15,3%) | Dentes de serra (FPM +10%) | Mesma cidade ao longo do tempo (FPM +10%) | p corrigido (dentes) |
|:--------------------------|-----------:|-----------:|-----------:|-----------:|
| Receita corrente | +4,4 (+1,5 a +7,2) | +3,0 (+2,0 a +4,0) | +2,9 (+2,4 a +3,5) | menos de 0,001 |
| Tributos próprios | −1,3 (−7,8 a +5,2) | +0,9 (−1,7 a +3,5) | +1,1 (−0,6 a +2,8) | 0,98 |
| Outras transferências correntes | −0,4 (−4,4 a +3,7) | −0,2 (−1,6 a +1,2) | +0,1 (−0,6 a +0,9) | 0,98 |
| Despesa total | +2,8 (0,0 a +5,6) | +2,3 (+1,4 a +3,3) | +2,1 (+1,6 a +2,7) | menos de 0,001 |
| Administração e Legislativo | +5,7 (−0,2 a +11,7) | +3,6 (+1,8 a +5,4) | +2,2 (+1,0 a +3,3) | 0,002 |
| Saúde | +0,2 (−3,8 a +4,2) | +1,5 (+0,4 a +2,7) | +0,8 (−0,2 a +1,9) | 0,083 |
| Educação | +1,0 (−3,2 a +5,1) | +1,7 (+0,2 a +3,1) | +1,4 (+0,7 a +2,2) | 0,19 |
| Urbanismo, habitação, saneamento e transporte | −2,1 (−13,3 a +9,0) | +4,4 (+1,1 a +7,7) | +4,7 (+2,1 a +7,4) | 0,093 |
| Pessoal | +2,4 (−0,9 a +5,6) | +1,9 (+0,9 a +3,0) | +1,4 (+0,6 a +2,1) | 0,007 |
| Investimentos | +3,2 (−7,1 a +13,5) | +4,4 (+1,5 a +7,2) | +6,1 (+2,8 a +9,5) | 0,030 |

Entre parênteses, IC de 95%. Reais de 2025, 2014 a 2022.

- **A receita sobe nas três comparações,** e quase na mesma medida. No salto, resiste à correção por vários testes (p = 0,045), mas por pouco. É perto do que se espera quando o FPM creditado é 23% da receita. Não há sinal de que a prefeitura cobre menos imposto próprio ou perca outros repasses.
- **A despesa sobe com clareza nas comparações 2 e 3.** No salto, o valor é parecido, mas o intervalo ainda toca o zero.
- **Investimento e a área urbana têm os maiores aumentos proporcionais** (+6,1% e +4,7% na mesma cidade). O item urbano reúne urbanismo, moradia, saneamento e transporte e não resiste à correção nos dentes de serra.
- **Saúde e educação sobem menos.** Saúde não se distingue de zero na mesma cidade (+0,8%); educação sobe +1,4%.
- **O salto no limite, sozinho, só enxerga mudanças grandes:** de 4% ou mais na despesa e de 9% na administração.

## 3.1 Vai principalmente para a administração?

| Fatia da despesa | Média (%) | Salto no limite (p.p.) | Dentes de serra (p.p.) |
|:--------------------------|-----------:|-----------:|-----------:|
| Administração e Legislativo | 16,5 | +0,5 (−0,4 a +1,4) | +0,16 (−0,11 a +0,43) |
| Saúde | 24,9 | −0,5 (−1,2 a +0,3) | −0,18 (−0,38 a +0,02) |
| Educação | 33,6 | −0,4 (−1,4 a +0,5) | −0,35 (−0,62 a −0,08) |
| Urbanismo, habitação, saneamento e transporte | 11,5 | +0,1 (−0,6 a +0,9) | +0,21 (−0,02 a +0,44) |
| Investimentos | 6,6 | −0,1 (−0,7 a +0,4) | +0,11 (−0,05 a +0,26) |
| Pessoal | 54,0 | 0,0 (−1,0 a +1,0) | −0,23 (−0,53 a +0,07) |

**Não. Ela recebe a sua parte, não a maior parte.** Administração e Legislativo são 17% da despesa dessas cidades. Supondo que o dinheiro extra seja todo gasto, a parcela dele que iria para lá seria, no máximo:

- **Mesma cidade ao longo do tempo:** 27%.
- **Dentes de serra:** 34%.
- **Salto no limite:** 55%, porque é o menos preciso.

O gasto administrativo em si sobe: +2,2% na mesma cidade e +3,6% nos dentes de serra, onde agora resiste à correção (p = 0,002). Quem disser que o FPM extra "não vai para a máquina" erra; quem disser que vai principalmente para ela, também.

**Em reais.** De cada R$ 1 a mais de FPM no limite, a administração fica com R$ 0,26 (IC de 0,03 a 0,49). A mesma conta dá R$ 1,39 de receita por R$ 1 de FPM, e nos dentes de serra R$ 1,80. Mais de R$ 1 não faz sentido contábil sem outros repasses, sinal de que a forma do modelo não serve para valores absolutos. As tabelas estão em `rdd_reais_por_real` e `serra_reais_por_real` e esses valores não devem ser citados.

# 4. Melhora os resultados sociais?

![Efeito de 10% a mais de FPM](figuras/f5_efeito_de_10pct.png)

| Resultado | Média | Salto no limite | Dentes de serra, FPM +10% | p isolado | p corrigido |
|:--------------------------|-----------:|-----------:|-----------:|-----------:|-----------:|
| IPS 2026 (nota geral) | 59,5 | +0,03 (−0,44 a +0,50) | +0,12 (−0,09 a +0,33) | 0,25 | 1,00 |
| IPS sem os indicadores sobrepostos | 58,7 | +0,08 (−0,45 a +0,62) | +0,14 (−0,08 a +0,36) | 0,21 | 1,00 |
| Necessidades humanas básicas | 72,0 | +0,04 (−0,91 a +1,00) | +0,39 (−0,02 a +0,80) | 0,063 | 0,82 |
| Fundamentos do bem-estar | 63,3 | +0,08 (−0,38 a +0,53) | −0,02 (−0,21 a +0,18) | 0,87 | 1,00 |
| Oportunidades | 43,2 | +0,07 (−0,70 a +0,83) | −0,01 (−0,35 a +0,33) | 0,97 | 1,00 |
| Serviços municipais (10 indicadores) | 69,7 | −0,07 (−0,86 a +0,72) | +0,17 (−0,20 a +0,54) | 0,36 | 1,00 |
| Atenção básica em saúde | 70,1 | −0,68 (−1,68 a +0,33) | +0,18 (−0,30 a +0,67) | 0,46 | 1,00 |
| Educação fundamental | 71,6 | −0,08 (−0,85 a +0,69) | +0,16 (−0,18 a +0,50) | 0,35 | 1,00 |
| Água, esgoto e lixo | 67,4 | +0,52 (−1,32 a +2,36) | +0,18 (−0,77 a +1,12) | 0,71 | 1,00 |
| Alfabetização, 2022 (%) | 87,1 | −0,13 (−0,39 a +0,14) | −0,02 (−0,14 a +0,11) | 0,78 | 1,00 |
| Água da rede geral, 2022 (%) | 71,1 | −0,17 (−2,50 a +2,16) | +1,17 (+0,02 a +2,33) | 0,047 | 0,66 |
| Esgoto na rede, 2022 (%) | 38,7 | +0,46 (−2,87 a +3,80) | −1,04 (−2,62 a +0,54) | 0,20 | 1,00 |
| Lixo coletado, 2022 (%) | 78,8 | +0,10 (−1,35 a +1,55) | +0,99 (+0,21 a +1,77) | 0,013 | 0,20 |
| Mortalidade infantil, 2022 a 2024 (por mil) | 13,1 | −0,31 (−1,31 a +0,70) | −0,32 (−0,84 a +0,19) | 0,22 | 1,00 |
| Pré-natal com 7 consultas, 2022 a 2024 (%) | 79,3 | −0,61 (−1,95 a +0,73) | +0,48 (−0,16 a +1,13) | 0,14 | 1,00 |

Resultados de 2022 a 2025. "p corrigido" leva em conta que foram feitos 15 testes.

- **Nenhum resultado melhora de forma que resista à correção.** Lixo coletado e água da rede têm p abaixo de 0,05 isoladamente. Sem o ajuste pelas condições de 2010, os dois somem.
- **O salto no limite não informa quase nada aqui.** Como a vantagem some em um ou dois anos, cruzar o limite rendeu só 2,1% a mais de FPM no acumulado de 2014 a 2022. É pouco para mover um índice social.
- **Os dentes de serra são mais informativos.** Eles acumulam nove anos. Um efeito de 0,3 ponto no IPS para cada 10% de FPM seria visto. O intervalo vai até +0,33 ponto, contra um desvio padrão de 4,4 entre cidades.
- **Uma exceção.** Sem os limites 10.188, 30.564 e 50.940, o IPS sobe +0,35 ponto (p = 0,019, sem correção). É uma variação entre várias, e o método do salto não a confirma. Fica como indício a testar, não como resultado.
- **Ano a ano, com mais dados.** Nos exercícios de 2009, 2010 e 2014 a 2021, também não se detecta mudança em mortalidade infantil, pré-natal e PIB por habitante. A produção da administração pública no PIB sobe +0,7% (+0,3 a +1,1), coerente com mais gasto público. Parte dessa medida é rateada pelo IBGE, então vale como apoio. Sem 2009 e 2010, as conclusões são as mesmas (+0,9%, +0,4 a +1,4, na produção da administração pública).

**"Não mensurável" não é "não existe".** Efeitos lentos, sobre itens que o IPS não mede ou menores que os citados podem existir. Litschig e Morrison [7], com o mesmo tipo de limite nos anos 1980, acharam cerca de 20% a mais de despesa em quatro anos, 7% a mais de escolaridade e 4 pontos a menos de pobreza. O país, o tamanho do salto e a duração eram outros.

# 5. Os resultados resistem?

## 5.1 Limites inventados

![Limites falsos](figuras/f6_limites_falsos.png)

- **Receita, despesa e administração têm o pico nos limites da lei** quando cada cidade é comparada com ela mesma. Deslocar os degraus enfraquece muito a associação, que some a partir de 5%. É o melhor argumento a favor dessa comparação.
- **Nos dentes de serra, o gasto administrativo tem o pico 1% ao lado,** praticamente no limite. Na primeira versão estava mais longe, e por isso não era tratado como resultado.
- **O IPS também tem o pico no zero,** mas a altura cabe na margem de erro e há outro pico quase igual perto de -9%.
- No método do salto, 0 de 24 testes de resultados em limites falsos deram p abaixo de 0,05. Essa conta deixa de fora o próprio FPM: com ele, são 1 de 28 (FPM no limite falso de −6%, p = 0,011), que não resiste à correção.

## 5.2 Método do salto

| Teste | FPM (%) | Receita (%) | Despesa (%) | Adm. e Legislativo (%) | Fatia (p.p.) | IPS (pontos) |
|:--------------------------|-----------:|-----------:|-----------:|-----------:|-----------:|-----------:|
| janela x 0,5 | +13,7* | +3,4 | +1,4 | +5,9 | +0,8 | +0,21 |
| janela x 0,75 | +13,9* | +4,0* | +1,9 | +5,6 | +0,7 | +0,14 |
| janela x 1,25 | +14,3* | +4,1* | +2,6 | +4,9 | +0,4 | +0,04 |
| janela x 1,5 | +14,2* | +3,8* | +2,4 | +5,1 | +0,4 | +0,13 |
| janela x 2 | +13,9* | +3,7* | +2,8* | +5,3* | +0,3 | +0,21 |
| curva quadrática | +13,9* | +4,3* | +1,7 | +6,3 | +0,9 | +0,01 |
| peso uniforme | +14,2* | +3,7* | +2,6 | +6,1 | +0,7 | +0,04 |
| sem ajuste por condições | +14,2* | +4,4* | +2,9 | +4,8 | +0,4 | +0,13 |
| sem nenhum ajuste | +14,1* | +6,1* | +4,5* | +5,2 | +0,3 | +0,44 |
| sem quem está a 0,25% do limite | +14,1* | +4,9* | +2,8 | +6,1 | +0,4 | +0,15 |
| sem quem está a 0,5% do limite | +14,5* | +6,4 | +3,4 | +2,3 | −0,2 | −0,38 |
| sem quem está a 1% do limite | +18,1* | +3,5 | +7,5 | +9,4 | +0,3 | −0,14 |
| três primeiros limites | +17,3* | +7,1* | +4,3* | +10,4* | +1,0 | +0,38 |
| quinze limites | +12,5* | +4,2* | +2,5 | +5,1 | +0,6 | +0,13 |
| sem 10.188, 30.564 e 50.940 | +13,7* | +3,4 | +0,8 | +4,4 | +0,4 | +0,12 |
| sem cidades com proteção | +17,8* | +5,2* | +3,6* | +4,9 | +0,2 | +0,06 |

Asterisco: p abaixo de 0,05, sem correção. "Sem cidades com proteção" retira cidades por algo que depende da própria história do FPM; serve só de referência.

O FPM salta em todas as versões. A receita sobe em todas, e em 12 de 16 o p fica abaixo de 0,05. **Ela perde força nas janelas mais estreitas e sem as cidades coladas ao limite,** onde sobram poucas. Despesa, administração e fatia quase nunca se distinguem de zero por este método. O IPS, nunca. Tratando a faixa de 1% de cada lado como sorteio, a receita dá p = 0,006, a despesa 0,12 e o IPS 0,38 (seção 6.5).

## 5.3 Dentes de serra

| Variação do método | Receita (%) | Despesa (%) | Adm. e Leg. (%) | Investimento (%) | Fatia adm. (p.p.) | IPS (pontos) | Lixo coletado (p.p.) |
|:--------------------------|-----------:|-----------:|-----------:|-----------:|-----------:|-----------:|-----------:|
| Principal | +3,0* | +2,3* | +3,6* | +4,4* | +0,16 | +0,12 | +0,99* |
| Sem ajuste pelas condições de 2010 | +2,7* | +2,1* | +3,1* | +4,1* | +0,13 | +0,01 | +0,38 |
| Sem os limites 10.188, 30.564 e 50.940 | +2,5* | +1,9* | +3,4* | +3,7 | +0,19 | +0,35* | +1,48* |
| Curva da população com 4 graus | +3,2* | +2,6* | +3,7* | +4,7* | +0,13 | +0,12 | +1,22* |
| Curva da população com 10 graus | +3,0* | +2,4* | +3,6* | +4,5* | +0,15 | +0,11 | +0,82 |
| Faixa de 8,5 a 24 mil | +3,4* | +2,8* | +4,5* | +5,3* | +0,24 | +0,09 | +0,74 |
| Faixa de 8,5 a 143 mil | +3,3* | +2,6* | +3,8* | +5,0* | +0,14 | +0,14 | +1,08* |

Asterisco: p abaixo de 0,05, sem correção.

- **O ponto fraco dos dentes de serra é a divisão por porte.** Só com cidades de 8,5 a 17 mil habitantes, a receita sobe +3,5%. De 17 a 61 mil, o efeito some (+0,3%, p = 0,80). Com poucos degraus em cada faixa, a curva da população se confunde com eles. Só a faixa inteira deve ser lida.
- **Ano a ano,** a receita sobe em todos os nove exercícios, de +2,2% a +3,7%.
- **Sem 10.188, 30.564 e 50.940,** a receita sobe +2,5% (p = menos de 0,001) e a despesa, +1,9% (p = 0,002).
- **Mudança na fatia da administração não foi detectada em nenhuma versão.**
- Nas características anteriores, nenhum de 20 testes dá p abaixo de 0,05.

## 5.4 Mesma cidade ao longo do tempo

| Grupo | Receita (%) | Despesa (%) | Adm. e Leg. (%) | Investimento (%) | Fatia adm. (p.p.) |
|:--------------------------|-----------:|-----------:|-----------:|-----------:|-----------:|
| 8,5 a 17 mil habitantes | +2,9 (+2,1 a +3,7) | +2,3 (+1,6 a +3,1) | +2,8 (+1,3 a +4,3) | +7,3 (+2,4 a +12,1) | +0,08 (−0,20 a +0,36) |
| 17 a 61 mil habitantes | +2,6 (+1,8 a +3,4) | +2,0 (+1,1 a +3,0) | +1,9 (−0,1 a +3,9) | +7,5 (+1,8 a +13,2) | +0,09 (−0,25 a +0,44) |
| 8,5 a 143 mil habitantes | +2,9 (+2,4 a +3,4) | +2,0 (+1,5 a +2,6) | +2,2 (+1,1 a +3,3) | +6,2 (+3,0 a +9,5) | +0,05 (−0,15 a +0,26) |
| Sem 10.188, 30.564 e 50.940 | +2,8 (+2,1 a +3,4) | +1,9 (+1,1 a +2,6) | +1,6 (0,0 a +3,1) | +6,4 (+1,8 a +11,0) | −0,01 (−0,31 a +0,28) |
| Sem 2022 | +2,9 (+2,3 a +3,4) | +2,3 (+1,7 a +2,9) | +2,2 (+1,1 a +3,3) | +6,2 (+2,7 a +9,8) | +0,01 (−0,21 a +0,23) |

Efeito de 10% a mais de FPM, com IC de 95%.

- **A receita sobe de 2,6% a 2,9% em todas as versões,** inclusive nas duas faixas de porte. Isso resolve a dúvida que os dentes de serra deixam.
- **A despesa sobe de 1,9% a 2,3%,** também em todas.
- **Administração e Legislativo sobem em todas,** mas de 17 a 61 mil habitantes o intervalo toca o zero.
- **Mudança na fatia da administração não foi detectada em nenhuma.**

## 5.5 O dinheiro vem antes do gasto?

O FPM de um ano não pode mudar as contas do ano anterior. O teste simples dessa ideia **falhou**: o degrau de hoje aparece associado a uma receita +1,9% maior no ano anterior. Há um motivo possível: quem está acima do limite num ano costuma já estar no ano anterior. Para separar as duas coisas, os degraus de três anos seguidos foram postos no mesmo modelo. Esta análise não estava prevista e foi feita depois de ver a falha.

| Resultado no ano | Degrau do ano anterior | Degrau do próprio ano | Degrau do ano seguinte |
|:--------------------------|-----------:|-----------:|-----------:|
| FPM (%) | +0,4 (+0,2 a +0,6) | +7,0 (+6,7 a +7,4) | −0,3 (−0,5 a −0,1) |
| Receita (%) | +0,1 (−0,2 a +0,5) | +1,9 (+1,4 a +2,4) | +0,3 (−0,2 a +0,8) |
| Despesa (%) | +0,9 (+0,5 a +1,3) | +1,1 (+0,7 a +1,5) | +0,2 (−0,2 a +0,6) |
| Adm. e Legislativo (%) | +0,8 (0,0 a +1,5) | +1,1 (+0,3 a +1,9) | +0,3 (−0,5 a +1,2) |
| Pessoal (%) | +1,1 (+0,5 a +1,7) | +0,6 (+0,1 a +1,0) | 0,0 (−0,4 a +0,4) |
| Investimento (%) | +0,8 (−1,6 a +3,3) | +3,3 (+0,8 a +5,8) | +1,8 (−0,8 a +4,3) |

Mesma cidade ao longo do tempo, contas de 2014 a 2021. Efeito do degrau, para 10% a mais de coeficiente.

- **O degrau do ano seguinte não se associa a nada nas contas de hoje,** como deve ser.
- **A receita sobe no próprio ano. A despesa sobe parte no ano e parte no seguinte,** e pessoal, mais no seguinte.
- **Com cinco anos no modelo,** um dos 12 testes de degraus futuros dá p abaixo de 0,05: a despesa, com o degrau do ano seguinte (p = 0,035). O acaso explica um caso assim, mas fica registrado.

# 6. O que a auditoria mudou

*Tudo nesta seção é exploratório: foi feito depois de ver os resultados. A lista de modelos está completa, com e sem significância.*

## 6.1 A despesa, em todos os modelos

| Especificação | Receita (%) | Despesa (%) | p, despesa | p por Estado, despesa |
|:---|---:|---:|---:|---:|
| Versão auditada: 2014 a 2022 | +2,9 (+2,4 a +3,5) | +2,1 (+1,6 a +2,7) | menos de 0,001 | menos de 0,001 |
| Região intermediária por ano | +2,9 (+2,4 a +3,5) | +2,0 (+1,5 a +2,6) | menos de 0,001 | menos de 0,001 |
| Reta própria de cada cidade | +2,4 (+1,7 a +3,0) | +1,3 (+0,8 a +1,9) | menos de 0,001 | 0,001 |
| Efeito fixo por cidade e período (só dentro dos períodos) | +2,3 (+1,8 a +2,9) | +1,4 (+0,8 a +1,9) | menos de 0,001 | menos de 0,001 |
| Só 2014 a 2018 | +2,2 (+1,6 a +2,9) | +1,6 (+1,0 a +2,2) | menos de 0,001 | menos de 0,001 |
| Só 2019 a 2022 | +2,6 (+1,8 a +3,4) | +0,8 (−0,2 a +1,8) | 0,12 | 0,14 |
| 2014 a 2018 com reta própria | +2,5 (+1,8 a +3,2) | +1,7 (+1,0 a +2,5) | menos de 0,001 | 0,001 |
| Só 2014 a 2017 (plano de contas antigo) | +2,1 (+1,3 a +2,9) | +1,8 (+1,0 a +2,5) | menos de 0,001 | 0,004 |
| Só 2018 a 2022 (plano de contas novo) | +2,8 (+1,6 a +3,9) | +1,0 (+0,2 a +1,9) | 0,017 | 0,026 |
| Curva da população com 4 graus | +2,9 (+2,4 a +3,5) | +2,1 (+1,6 a +2,7) | menos de 0,001 | menos de 0,001 |
| Curva da população com 10 graus | +3,0 (+2,4 a +3,5) | +2,1 (+1,6 a +2,7) | menos de 0,001 | menos de 0,001 |
| Curva da população com 20 graus | +2,7 (+2,0 a +3,3) | +2,1 (+1,5 a +2,7) | menos de 0,001 | menos de 0,001 |
| 20 graus e reta própria | +2,0 (+1,4 a +2,7) | +1,1 (+0,6 a +1,7) | menos de 0,001 | 0,001 |
| Sem o primeiro limite | +2,9 (+2,3 a +3,5) | +2,1 (+1,4 a +2,8) | menos de 0,001 | menos de 0,001 |
| Só o primeiro limite | +1,9 (+0,5 a +3,3) | +2,1 (+1,1 a +3,2) | menos de 0,001 | 0,002 |
| Sem cidades protegidas pela LC 165 (diagnóstico: seleção depois do fato) | +2,7 (+2,2 a +3,2) | +1,9 (+1,4 a +2,4) | menos de 0,001 | menos de 0,001 |
| Coeficiente oficial do TCU | +2,9 (+2,4 a +3,4) | +2,1 (+1,5 a +2,7) | menos de 0,001 | menos de 0,001 |
| Erro agrupado por região intermediária | +2,9 (+2,4 a +3,5) | +2,1 (+1,5 a +2,7) | menos de 0,001 | menos de 0,001 |
| Erro agrupado por Estado | +2,9 (+2,1 a +3,7) | +2,1 (+1,1 a +3,1) | menos de 0,001 | menos de 0,001 |
| Sem 2014 | +3,1 (+2,5 a +3,6) | +2,0 (+1,4 a +2,6) | menos de 0,001 | menos de 0,001 |
| Sem 2015 | +2,9 (+2,3 a +3,5) | +2,2 (+1,6 a +2,7) | menos de 0,001 | menos de 0,001 |
| Sem 2016 | +2,9 (+2,3 a +3,5) | +2,0 (+1,4 a +2,6) | menos de 0,001 | menos de 0,001 |
| Sem 2017 | +3,0 (+2,4 a +3,6) | +2,1 (+1,5 a +2,7) | menos de 0,001 | menos de 0,001 |
| Sem 2018 | +3,0 (+2,4 a +3,5) | +2,3 (+1,7 a +2,9) | menos de 0,001 | menos de 0,001 |
| Sem 2019 | +3,0 (+2,4 a +3,5) | +2,2 (+1,6 a +2,8) | menos de 0,001 | menos de 0,001 |
| Sem 2020 | +2,9 (+2,4 a +3,5) | +2,0 (+1,5 a +2,6) | menos de 0,001 | menos de 0,001 |
| Sem 2021 | +2,7 (+2,2 a +3,3) | +2,0 (+1,4 a +2,5) | menos de 0,001 | menos de 0,001 |
| Sem 2022 | +2,9 (+2,3 a +3,5) | +2,3 (+1,7 a +2,9) | menos de 0,001 | menos de 0,001 |

Efeito de 10% a mais de FPM na mesma cidade, com IC de 95% e erro agrupado por município, salvo indicação. "p por Estado" troca sinais entre os 26 Estados e serve para quem desconfia de poucos grupos.

- **A receita é estável.** A despesa vai de 0,8% a 2,3% nesta tabela. **Essa distância é sensibilidade ao modelo.** Não é intervalo de confiança nem limite para o efeito verdadeiro.
- **Usar o coeficiente oficial do TCU no lugar do deduzido não muda nada:** +2,1 (+1,5 a +2,7)%. De 2014 a 2022, 99,6% a 99,9% dos coeficientes deduzidos coincidem com os oficiais.

## 6.2 Dentro e entre os períodos

| Resultado (%) | Conjunto | Dentro dos períodos | Entre períodos | p da diferença |
|:---|---:|---:|---:|---:|
| Receita corrente | +2,9 | +2,3 (EP 0,3) | +3,9 (EP 0,6) | 0,014 |
| Despesa total | +2,1 | +1,4 (EP 0,3) | +3,3 (EP 0,6) | 0,004 |
| Administração e Legislativo | +2,2 | +1,6 (EP 0,5) | +3,3 (EP 1,2) | 0,21 |
| Saúde | +0,8 | +0,9 (EP 0,5) | +0,4 (EP 1,1) | 0,65 |
| Educação | +1,4 | +0,5 (EP 0,3) | +3,0 (EP 0,9) | 0,012 |
| Pessoal | +1,4 | +1,1 (EP 0,3) | +1,7 (EP 0,9) | 0,50 |
| Investimentos | +6,1 | +2,3 (EP 1,6) | +12,5 (EP 3,7) | 0,012 |

- **O conjunto fica acima dos dois períodos** porque a comparação entre as médias de 2014 a 2018 e de 2019 a 2022 dá valores bem maiores.
- **Três explicações possíveis, que os dados não separam:** resposta lenta ao dinheiro; troca do plano de contas em 2018; e a Lei Complementar 165, que desde 2019 protege quem cai de faixa e muda quem recebe mais.
- **O que foi investigado.** Somar a despesa por natureza em vez de por função, que não sofreu a mesma troca de nomes, dá +2,2 (+1,6 a +2,7)% no conjunto e +1,4 (+0,9 a +1,9)% dentro dos períodos: a mesma distância. Cortar em anos vizinhos também reduz o efeito (1,7% com corte em 2017, 1,4% em 2018, 1,4% em 2019, 1,6% em 2020). As maiores distâncias aparecem em 2018 e 2019, os anos das duas mudanças, mas uma resposta lenta também as produziria. Só com o plano de contas antigo, ou só com o novo, o efeito é +1,8 (+1,0 a +2,5)% e +1,0 (+0,2 a +1,9)%.
- **Ano a ano (acrescentado depois).** Comparando só anos vizinhos, o efeito na despesa é de +1,7% (+0,8 a +2,5) na virada do plano de contas, −0,1% (−1,5 a +1,4) na da Lei Complementar 165 e +1,1% (+0,5 a +1,7) nos outros pares. Nenhuma das duas viradas se distingue das demais (p de 0,30 e 0,14). As três explicações continuam sem se separar. Ver `docs/auditoria/fechamento/relatorio.md`.

## 6.3 Atrasos e retas próprias

| Resultado (%) | Modelo | No ano | Um ano antes | Dois anos antes | Soma |
|:---|:---|---:|---:|---:|---:|
| Receita corrente | nível | +2,9 | 0,0 | +0,1 | +3,1 (+2,4 a +3,8) |
| Receita corrente | reta própria | +2,4 | −0,1 | +0,2 | +2,5 (+1,6 a +3,4) |
| Receita corrente | dentro dos períodos | +2,4 | −0,1 | +0,1 | +2,5 (+1,7 a +3,2) |
| Despesa total | nível | +1,6 | +1,0 | 0,0 | +2,6 (+1,9 a +3,4) |
| Despesa total | reta própria | +1,1 | +0,8 | −0,1 | +1,8 (+1,0 a +2,7) |
| Despesa total | dentro dos períodos | +1,1 | +0,9 | −0,1 | +1,9 (+1,1 a +2,6) |
| Administração e Legislativo | nível | +1,8 | +0,8 | −0,2 | +2,4 (+1,0 a +3,9) |
| Administração e Legislativo | reta própria | +0,8 | +0,6 | −0,2 | +1,1 (−0,6 a +2,8) |
| Administração e Legislativo | dentro dos períodos | +1,4 | +0,8 | −0,2 | +2,0 (+0,5 a +3,5) |
| Pessoal | nível | +0,9 | +0,9 | +0,4 | +2,2 (+1,2 a +3,2) |
| Pessoal | reta própria | +1,0 | +0,8 | +0,2 | +1,9 (+1,1 a +2,8) |
| Pessoal | dentro dos períodos | +0,8 | +0,9 | +0,3 | +2,0 (+1,3 a +2,7) |
| Investimentos | nível | +5,4 | +1,8 | −1,7 | +5,6 (+1,3 a +9,8) |
| Investimentos | reta própria | +2,2 | +0,4 | −2,4 | +0,2 (−5,1 a +5,5) |
| Investimentos | dentro dos períodos | +2,0 | +0,6 | −3,0 | −0,4 (−4,9 a +4,1) |

A reta própria de cada cidade pode tirar crescimento que não tem a ver com o FPM, mas também pode tirar efeito verdadeiro que se acumula. Esta conta sem ruído, com as trajetórias reais do FPM, mostra o que cada modelo devolveria:

| Se o dinheiro virasse gasto... | Verdade | Conjunto | Reta própria | Dentro dos períodos |
|:---|---:|---:|---:|---:|
| todo no mesmo ano | 1,9 | 1,9 | 1,9 | 1,9 |
| metade no ano, metade no seguinte | 1,9 | 1,4 | 1,2 | 1,3 |
| um quarto por ano, em quatro anos | 1,9 | 0,8 | 0,4 | 0,6 |

- Se o efeito fosse todo no mesmo ano, os modelos dariam o mesmo número. Eles não dão. **Um efeito único, imediato e igual em todos os anos não explica os resultados.** O efeito também pode ser diferente em cada período.
- Com efeito lento, a reta própria e a separação por período dão menos que a verdade. A queda observada é compatível com isso e também com confusão.

## 6.4 As contas do ano anterior

| Resultado do ano anterior | Reta própria | Com o degrau anterior | Associação (%) | p |
|:---|:---|:---|---:|---:|
| Receita corrente do ano anterior | não | não | +1,9 (+1,3 a +2,5) | menos de 0,001 |
| Receita corrente do ano anterior | não | sim | +0,5 (−0,3 a +1,2) | 0,22 |
| Receita corrente do ano anterior | sim | não | +0,5 (−0,2 a +1,2) | 0,20 |
| Receita corrente do ano anterior | sim | sim | 0,0 (−0,7 a +0,8) | 0,92 |
| Despesa total do ano anterior | não | não | +1,4 (+0,8 a +2,0) | menos de 0,001 |
| Despesa total do ano anterior | não | sim | +0,2 (−0,4 a +0,8) | 0,44 |
| Despesa total do ano anterior | sim | não | +0,1 (−0,4 a +0,6) | 0,69 |
| Despesa total do ano anterior | sim | sim | −0,2 (−0,7 a +0,4) | 0,56 |

A associação com o passado some com o degrau anterior no modelo ou com a reta própria. Persistência do degrau e confusão continuam possíveis.

## 6.5 O sorteio na faixa de 1%

| Resultado | Diferença | p, trajetórias (principal) | p, dentro de limite e ano | p, erro agrupado | p, versão auditada |
|:---|---:|---:|---:|---:|---:|
| Receita corrente | +0,040 | 0,006 | menos de 0,001 | menos de 0,001 | 0,047 |
| Despesa total | +0,023 | 0,12 | 0,029 | 0,016 | 0,24 |
| Administração e Legislativo | +0,040 | 0,047 | 0,027 | 0,036 | 0,33 |
| Pessoal | +0,024 | 0,15 | 0,025 | 0,018 | 0,23 |
| Investimentos | +0,044 | 0,24 | 0,25 | 0,20 | 0,46 |
| IPS 2026 (nota geral) | +0,098 | 0,38 | 0,44 | 0,50 | 0,72 |
| Serviços municipais (10 indicadores) | −0,120 | 0,57 | 0,62 | 0,62 | 0,81 |

**A versão auditada tinha um erro.** O texto prometia trocas dentro de cada limite e ano; o código embaralhava médias das cidades no país todo. Em simulações sem efeito, esse procedimento deu falso alarme em 0% das vezes, quando o certo seria 5%: ele escondia efeitos. O novo teste principal troca trajetórias inteiras entre cidades com os mesmos limites e anos, como o texto dizia. Foi escolhido por preservar a ligação entre os anos, não pelo valor p. Só 664 de 802 cidades têm com quem trocar. **Para a despesa, os testes discordam, e ela não deve ser dada como confirmada por aqui.**

## 6.6 Não detectar não é provar que não existe

| Resultado | Efeito de 10% de FPM | Efeito que seria visto | Menor margem para dizer 'igual' | Em desvios-padrão |
|:---|---:|---:|---:|---:|
| IPS 2026 (nota geral) | +0,12 (−0,09 a +0,33) | 0,30 | 0,30 | 0,07 |
| Serviços municipais (10 indicadores) | +0,17 (−0,20 a +0,54) | 0,53 | 0,48 | 0,06 |
| Alfabetização, 2022 (%) | −0,02 (−0,14 a +0,11) | 0,18 | 0,12 | 0,02 |
| Lixo coletado, 2022 (%) | +0,99 (+0,21 a +1,77) | 1,12 | 1,64 | 0,09 |
| Mortalidade infantil, 2022 a 2024 (por mil) | −0,32 (−0,84 a +0,19) | 0,74 | 0,76 | 0,13 |
| Administração e Legislativo | +0,04 (−0,17 a +0,25) | 0,30 | 0,21 | 0,04 |

- **Ausência de evidência:** nenhum ganho social resiste à correção por vários testes.
- **Evidência de ausência:** só existiria se alguém tivesse fixado antes que diferença é pequena demais para importar. Ninguém fixou. As margens da tabela foram calculadas depois e são descrição, não teste.
- **Poder:** o desenho enxergaria no IPS um efeito de 0,30 ponto. Lembre que 10% de FPM são só de 2% a 3% da receita.

## 6.7 Quantos testes foram feitos

| Família | Testes | p abaixo de 0,05 | Resistem a Holm |
|:---|---:|---:|---:|
| salto (previsto) | 18 | 1 | 1 |
| dentes de serra (acrescentado) | 18 | 11 | 7 |
| mesma cidade (acrescentado) | 18 | 14 | 9 |
| os três juntos | 54 | 26 | 13 |
| resultados sociais, dentes de serra | 15 | 2 | 0 |
| limites falsos, com o próprio FPM | 28 | 1 | 0 |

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
- **Escolas (análise exploratória, acrescentada depois).** Na mesma cidade, de 2015 a 2021, 10% a mais de FPM se associa a +0,026 ponto (IC de 95%: −0,001 a +0,053) no Ideb dos anos iniciais e +0,028 ponto (IC de 95%: −0,010 a +0,067) nos finais. Nenhum dos dois passa na correção para dois testes (p de 0,12 e 0,15). O efeito não foi detectado, o que não prova que seja zero: 5 de 16 recortes secundários são positivos com p abaixo de 0,05, e dentro de cada período o efeito não se distingue de zero. Ver `docs/auditoria/novos_dados/relatorio.md`.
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
