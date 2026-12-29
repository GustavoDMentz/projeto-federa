---
title: "Projeto Federa, Fase VI: investigação causal nos limites do FPM"
subtitle: "Relatório técnico"
date: "29 de dezembro de 2026"
lang: pt-BR
---

# Resumo

**O dinheiro extra do FPM aumenta a receita da prefeitura e, provavelmente, a despesa. Não há sinal de que vá principalmente para a máquina administrativa, nem de que melhore os indicadores sociais de forma mensurável.** Isso vale para cidades de cerca de 8,5 a 61 mil habitantes.

Para cada 10% a mais de FPM (perto de R$ 113 por habitante ao ano):

- **Receita corrente:** +3,0% (IC 95% de +1,5 a +4,5). É perto do que se espera quando o FPM creditado é 22% da receita e a prefeitura não reduz o imposto próprio. Comparando cada cidade com ela mesma, dá +2,5%. É o resultado mais firme.
- **Despesa total:** +2,2% (+0,8 a +3,7). Resultado menos firme: comparando cada cidade com ela mesma, cai para +0,7% e não se distingue de zero.
- **Fatia de administração e Legislativo na despesa:** +0,06 ponto percentual (−0,37 a +0,49). Ficou igual.
- **IPS 2026:** +0,12 ponto (−0,09 a +0,33). Não se distingue de zero.

**O teste clássico previsto no projeto é viável só em parte.** A comparação de cidades logo abaixo e logo acima dos limites funciona com as estimativas de população de 2013 a 2021. Não funciona com o Censo 2010, o Censo 2022 e a Contagem de 2007, em que há cerca de três cidades logo acima do limite para cada uma logo abaixo.

**Sobre a hipótese das minicidades: este método não alcança as menores.** Não existe limite do FPM abaixo de 10.188 habitantes. As 2.478 cidades do interior até esse tamanho recebem o mesmo coeficiente, e por isso não há com quem comparar as de 2 ou 5 mil. O que a Fase II mostrou (recebem muito mais por habitante) continua de pé; o efeito desse dinheiro nelas segue sem resposta.

# 1. Dá para fazer um teste causal?

O FPM sobe em degraus. Uma cidade com 10.188 habitantes tem coeficiente 0,6; com 10.189, tem 0,8. Se as cidades dos dois lados forem parecidas em tudo, menos no FPM, a diferença entre elas mostra o efeito do dinheiro. É a regressão descontínua. Ela só vale se ninguém conseguir escolher o lado em que fica.

## 1.1 As cidades se acumulam acima do limite?

![Acúmulo nos limites](figuras/f1_acumulo_nos_limites.png)

| População | Vale para | Até 2% abaixo | Até 2% acima | Teste de densidade (p) | Serve para o teste? |
|:--------------------------|-----------:|-----------:|-----------:|-----------:|-----------:|
| Contagem de 2007 | FPM de 2008 | 140 | 441 | menos de 0,001 | não |
| Estimativa de 2008 | FPM de 2009 | 225 | 191 | 0,30 | sim |
| Estimativa de 2009 | FPM de 2010 | 210 | 207 | 0,41 | sim |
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
| Estimativa de 2024 | FPM de 2025 | 208 | 224 | 0,56 | sim, mas parte do Censo 2022 |
| Estimativa de 2025 | FPM de 2026 | 217 | 225 | 0,81 | sim, mas parte do Censo 2022 |

Quinze primeiros limites. O teste de densidade é o de Cattaneo, Jansson e Ma: p baixo indica acúmulo.

- **Nas três vezes em que o IBGE contou as pessoas, há acúmulo; nas estimativas, em geral não.** A de 2011 ainda carrega o acúmulo do Censo 2010, que some nos anos seguintes. Em limites falsos, deslocados de 2% a 10%, ele não aparece.
- **Já era conhecido.** Monasterio [1] achou o mesmo em 2010 e em contagens anteriores, e Araujo e Mattos [2], nos Censos de 1991, 2000 e 2010, mas não nas estimativas. A novidade aqui é o Censo 2022.
- **A estimativa de 2021 tem um sinal fraco de acúmulo** (290 acima e 221 abaixo, a 2%). O teste de densidade não o confirma (p = 0,15). Os resultados foram refeitos sem o FPM de 2022, e as conclusões não mudam. A de 2012 tem o mesmo sinal e não é usada.
- **As estimativas de 2024 e 2025 parecem limpas, mas partem do Censo 2022.** Por cautela, não entram.

## 1.2 O que aconteceu no Censo 2022

![Da prévia ao resultado final](figuras/f2_previa_e_final.png)

Em dezembro de 2022 o IBGE divulgou uma prévia, com a coleta ainda aberta em 1.160 municípios [3]. O resultado final saiu em junho de 2023. Entre um e outro:

- Das 138 cidades até 1% abaixo de um limite na prévia, **90 terminaram acima dele (65%)**. Das 217 até 1% acima, 50 terminaram abaixo (23%).
- A população das que estavam logo abaixo cresceu, no caso típico, 1,0%. Nas que estavam logo acima, não mudou.
- A prévia já tinha acúmulo, menor (1,5 acima para cada uma abaixo; no final, 3,0).

**Isso é compatível com busca concentrada de moradores que faltavam onde faltava pouco, com contestações aceitas ou com registro indevido.** Os dados não separam as três coisas, e a primeira é legítima. Não autorizam acusar nenhuma cidade. Para o teste causal o efeito é o mesmo: quem está de cada lado deixou de ser obra do acaso.

## 1.3 As regras de transição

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
- **O salto dura pouco.** Quem fica logo acima num ano recebe 18% a mais, 4% no ano seguinte e 2% dois anos depois, porque os vizinhos também cruzam o limite. Isso é decisivo para os resultados sociais (seção 3).

## 1.4 As cidades eram parecidas antes?

Valor p de um salto em características anteriores ao dinheiro analisado:

| Característica anterior | FPM 2014 a 2019 | FPM 2019 a 2022 | Censo 2010 | Censo 2022 |
|:--------------------------|-----------:|-----------:|-----------:|-----------:|
| Alfabetização em 2010 | 0,91 | 0,92 | 0,034 | 0,061 |
| Densidade em 2010 (log) | 0,80 | 0,36 | 0,45 | 0,94 |
| Esgoto em 2010 | 0,76 | 0,43 | 0,54 | 0,093 |
| Latitude | 0,46 | 0,59 | 0,21 | 0,55 |
| Longitude | 0,023 | 0,21 | 0,19 | 0,58 |
| Pobreza em 2010 | 0,35 | 0,95 | 0,037 | 0,009 |
| Renda mediana de 2010 (log) | 0,34 | 0,79 | 0,059 | 0,091 |
| Urbanização em 2010 | 0,72 | 0,14 | 0,78 | 0,014 |
| Água da rede em 2010 | 0,42 | 0,81 | 0,86 | 0,097 |
| Área (log) | 0,84 | 0,44 | 0,45 | 0,72 |

- Nas estimativas, de 20 testes, só 1 dá p abaixo de 0,05 (longitude), o que o acaso explica. Nenhum resiste à correção por vários testes.
- **No Censo 2022, as cidades logo acima eram menos urbanas e mais pobres já em 2010.** Isso também não resiste à correção, mas aponta na direção de grupos diferentes e reforça a exclusão.

## 1.5 Outras regras nos mesmos lugares

A Constituição fixa tetos de salário de vereador que mudam em 10 mil, 50 mil e 100 mil habitantes [5], perto dos limites 10.188, 50.940 e 101.880 do FPM. O gasto da Câmara também tem teto ligado à receita, então ele sobe com o FPM por regra. Por isso os resultados foram refeitos sem os limites 10.188, 30.564 e 50.940. Outros programas podem usar a população como corte, e não há lista completa. Eggers e coautores [6] tratam desse problema.

**Veredito.** O desenho é aceitável com as estimativas de 2013 a 2021, para efeitos de curto prazo nas contas. É inviável com os Censos.

# 2. Para onde vai o dinheiro

Foram usadas três comparações. A primeira era a prevista; as outras duas entraram depois que ela se mostrou imprecisa, e isso deve pesar na leitura.

1. **Salto no limite.** Cidades a cerca de 3% de cada lado. É a mais limpa e a menos precisa.
2. **Dentes de serra.** Usa todas as cidades de 8,5 a 61 mil habitantes. O coeficiente sobe em degraus, e uma curva suave representa o que ele seria sem eles. O desvio entre os dois é a parte do FPM que vem só da posição da cidade na faixa. Exige supor que os resultados mudam suavemente com a população.
3. **Mesma cidade ao longo do tempo.** Igual à segunda, comparando cada cidade com ela mesma de 2019 a 2022.

![Salto no limite](figuras/f4_salto_no_limite.png)

| Por habitante, em % | Salto no limite (FPM +9,9%) | Dentes de serra (FPM +10%) | Mesma cidade ao longo do tempo (FPM +10%) | p corrigido (dentes) |
|:--------------------------|-----------:|-----------:|-----------:|-----------:|
| Receita corrente | +2,4 (−1,7 a +6,6) | +3,0 (+1,5 a +4,5) | +2,5 (+1,7 a +3,3) | 0,001 |
| Tributos próprios | +1,1 (−7,7 a +9,9) | +1,5 (−2,0 a +5,1) | +0,9 (−2,3 a +4,1) | 1,00 |
| Outras transferências correntes | −0,6 (−6,1 a +5,0) | −0,1 (−2,1 a +1,8) | +0,2 (−1,0 a +1,3) | 1,00 |
| Despesa total | +1,4 (−2,5 a +5,3) | +2,2 (+0,8 a +3,7) | +0,7 (−0,3 a +1,8) | 0,041 |
| Administração e Legislativo | +3,0 (−5,0 a +11,0) | +3,1 (+0,3 a +5,8) | −0,7 (−2,7 a +1,3) | 0,33 |
| Saúde | +0,3 (−4,4 a +5,0) | +1,3 (−0,2 a +2,9) | +0,1 (−1,2 a +1,4) | 0,69 |
| Educação | −3,1 (−8,6 a +2,5) | +2,0 (−0,2 a +4,3) | +0,4 (−0,9 a +1,7) | 0,69 |
| Urbanismo, habitação, saneamento e transporte | +3,5 (−8,3 a +15,3) | +5,5 (+1,0 a +10,0) | +3,1 (−0,8 a +7,0) | 0,21 |
| Pessoal | +1,8 (−3,2 a +6,8) | +1,8 (+0,1 a +3,5) | +0,8 (−0,3 a +1,8) | 0,41 |
| Investimentos | +3,3 (−9,6 a +16,2) | +6,5 (+2,2 a +10,8) | +5,3 (−1,0 a +11,6) | 0,043 |

Entre parênteses, IC de 95%. Reais de 2025, 2019 a 2022.

- **A receita sobe nas comparações 2 e 3,** e na terceira o valor é bem preciso. Não há sinal de que a prefeitura cobre menos imposto próprio ou perca outros repasses.
- **A despesa sobe na segunda comparação e não na terceira.** Quem acaba de cruzar um limite pode guardar parte do dinheiro. Olhando o ano seguinte, a despesa também não sobe de forma clara (+0,4 (−1,1 a +1,8)). Com quatro anos de dados, não dá para fechar a questão.
- **O maior aumento proporcional é em investimentos** (+6,5%). Urbanismo, moradia, saneamento e transporte vêm em seguida, mas esse item não resiste à correção.
- **Sozinho, o salto no limite não detecta nada além do FPM.** Ele só enxergaria mudanças de 6% ou mais na despesa e de 11% na administração. A ausência de resultado ali não prova ausência de efeito.

## 2.1 Vai principalmente para a administração?

| Fatia da despesa | Média (%) | Salto no limite (p.p.) | Dentes de serra (p.p.) |
|:--------------------------|-----------:|-----------:|-----------:|
| Administração e Legislativo | 15,8 | +0,3 (−0,8 a +1,3) | +0,06 (−0,37 a +0,49) |
| Saúde | 25,8 | −0,3 (−1,3 a +0,7) | −0,27 (−0,57 a +0,02) |
| Educação | 32,0 | −1,4 (−2,7 a −0,1) | −0,26 (−0,66 a +0,13) |
| Urbanismo, habitação, saneamento e transporte | 12,2 | +0,6 (−0,4 a +1,5) | +0,44 (+0,09 a +0,80) |
| Investimentos | 7,2 | 0,0 (−0,7 a +0,7) | +0,23 (−0,03 a +0,49) |
| Pessoal | 54,8 | +0,3 (−1,4 a +2,0) | −0,32 (−0,86 a +0,22) |

**Não há sinal disso.** Administração e Legislativo são 16% da despesa dessas cidades. Se todo o dinheiro extra fosse para lá, a fatia subiria cerca de 2 pontos para cada 10% de FPM. O intervalo vai só até +0,49. Supondo que o dinheiro extra seja todo gasto, no máximo uns 36% dele iriam para administração e Legislativo pela segunda comparação. O salto no limite sozinho é bem menos preciso: aceita até uns 72%.

O gasto administrativo em si cresce (+3,1%), perto do ritmo da despesa. Esse número é frágil: não resiste à correção por vários testes, some na terceira comparação e aparece mais forte em limites falsos do que nos verdadeiros.

**Em reais.** A conta de quanto de cada R$ 1 vai para cada área ficou imprecisa. No salto, a administração fica com R$ 0,27 (IC de -0,17 a 0,70). Nos dentes de serra, a versão em reais dá um aumento de receita maior que o próprio FPM extra, sinal de que a forma do modelo não serve para valores absolutos. As tabelas estão em `rdd_reais_por_real` e `serra_reais_por_real` e não devem ser citadas.

# 3. Melhora os resultados sociais?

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
- **Ano a ano, com mais dados.** Nos exercícios de 2009, 2010 e 2014 a 2021, mortalidade infantil, pré-natal e PIB por habitante também não mudam. A produção da administração pública no PIB sobe +0,7% (+0,3 a +1,1), coerente com mais gasto público. Parte dessa medida é rateada pelo IBGE, então vale como apoio.

**"Não mensurável" não é "não existe".** Efeitos lentos, sobre itens que o IPS não mede ou menores que os citados podem existir. Litschig e Morrison [7], com o mesmo tipo de limite nos anos 1980, acharam cerca de 20% a mais de despesa em quatro anos, 7% a mais de escolaridade e 4 pontos a menos de pobreza. O país, o tamanho do salto e a duração eram outros.

# 4. Os resultados resistem?

## 4.1 Limites inventados

![Limites falsos](figuras/f6_limites_falsos.png)

- **Receita e despesa têm o pico nos limites da lei.** Deslocar os degraus enfraquece ou inverte a associação. Na mesma cidade ao longo do tempo, o efeito na receita some assim que o limite é deslocado 3% ou mais. É o melhor argumento a favor dessas comparações.
- **O gasto administrativo tem o pico 1% ao lado dos limites.** Por isso não é tratado como resultado.
- **O IPS também tem o pico no zero,** mas a altura cabe na margem de erro e há outro pico quase igual perto de -9%.
- No método do salto, 0 de 24 testes em limites falsos deram p abaixo de 0,05.

## 4.2 Método do salto

| Teste | FPM (%) | Receita (%) | Despesa (%) | Adm. e Legislativo (%) | Fatia (p.p.) | IPS (pontos) |
|:--------------------------|-----------:|-----------:|-----------:|-----------:|-----------:|-----------:|
| janela x 0,5 | +8,8* | +0,8 | +1,0 | +3,5 | +0,4 | +0,21 |
| janela x 0,75 | +9,3* | +1,3 | +0,7 | +3,0 | +0,5 | +0,14 |
| janela x 1,25 | +9,6* | +2,9 | +1,7 | +2,6 | +0,3 | +0,04 |
| janela x 1,5 | +9,7* | +2,5 | +1,2 | +2,4 | +0,4 | +0,13 |
| janela x 2 | +9,8* | +1,9 | +0,9 | +1,5 | +0,3 | +0,21 |
| curva quadrática | +9,4* | +1,7 | +2,0 | +3,0 | +0,6 | +0,01 |
| peso uniforme | +9,7* | +1,0 | +1,6 | +2,0 | +0,5 | +0,04 |
| sem ajuste por condições | +9,4* | +1,7 | +0,9 | +3,7 | +0,4 | +0,13 |
| sem nenhum ajuste | +7,2* | +1,2 | −0,1 | +2,2 | +0,3 | +0,44 |
| sem quem está a 0,25% do limite | +9,4* | +2,5 | +0,3 | +3,4 | +0,5 | +0,15 |
| sem quem está a 0,5% do limite | +10,0* | +5,8 | +1,6 | +2,3 | +0,2 | −0,38 |
| sem quem está a 1% do limite | +11,8* | −3,4 | −3,2 | −2,7 | 0,0 | −0,14 |
| três primeiros limites | +10,7* | +4,3 | +2,6 | +6,9 | +0,6 | +0,38 |
| quinze limites | +8,7* | +2,6 | +1,2 | +1,9 | +0,2 | +0,13 |
| sem 10.188, 30.564 e 50.940 | +8,8* | +2,5 | +1,3 | +4,0 | +0,7 | +0,12 |
| sem cidades com proteção | +17,2* | +4,0 | +2,5 | +1,6 | −0,1 | +0,06 |

Asterisco: p abaixo de 0,05, sem correção. "Sem cidades com proteção" retira cidades por algo que depende da própria história do FPM; serve só de referência.

O FPM salta em todas as versões. Receita, despesa, administração e IPS não se distinguem de zero em nenhuma. Tratando a faixa de 1% de cada lado como sorteio, o resultado é o mesmo (receita p = 0,36; IPS p = 0,73).

## 4.3 Dentes de serra

| Variação do método | Receita (%) | Despesa (%) | Adm. e Leg. (%) | Investimento (%) | Fatia adm. (p.p.) | IPS (pontos) | Lixo coletado (p.p.) |
|:--------------------------|-----------:|-----------:|-----------:|-----------:|-----------:|-----------:|-----------:|
| Principal | +3,0* | +2,2* | +3,1* | +6,5* | +0,06 | +0,12 | +0,99* |
| Sem ajuste pelas condições de 2010 | +2,9* | +2,1* | +3,0* | +6,3* | +0,09 | +0,01 | +0,38 |
| Sem os limites 10.188, 30.564 e 50.940 | +1,8 | +1,2 | +2,0 | +6,7* | +0,07 | +0,35* | +1,48* |
| Curva da população com 4 graus | +3,4* | +2,6* | +3,5* | +6,5* | +0,07 | +0,12 | +1,22* |
| Curva da população com 10 graus | +3,0* | +2,2* | +3,0* | +7,3* | +0,04 | +0,11 | +0,82 |
| Faixa de 8,5 a 24 mil | +4,7* | +3,9* | +4,2* | +9,3* | −0,05 | +0,09 | +0,74 |
| Faixa de 8,5 a 143 mil | +3,5* | +2,7* | +3,2* | +6,6* | +0,01 | +0,14 | +1,08* |

Asterisco: p abaixo de 0,05, sem correção.

- **O ponto fraco dos dentes de serra é a divisão por porte.** Só com cidades de 8,5 a 17 mil habitantes, a receita sobe +5,2%, mais do que o próprio FPM extra explica. De 17 a 61 mil, cai 2,6% (p = 0,13), e a despesa cai 3,4% (p = 0,043). Nenhum dos dois é plausível. Com poucos degraus em cada faixa, a curva da população se confunde com eles. Só a faixa inteira deve ser lida.
- **Sem 10.188, 30.564 e 50.940,** a receita sobe +1,8% (p = 0,081) e a despesa, +1,2% (p = 0,22).
- **A fatia da administração fica parada em todas as versões.**
- Nas características anteriores, só a água da rede em 2010 dá p abaixo de 0,05 entre 20 testes, e não resiste à correção.

## 4.4 Mesma cidade ao longo do tempo

| Grupo | Receita (%) | Despesa (%) | Adm. e Leg. (%) | Investimento (%) | Fatia adm. (p.p.) |
|:--------------------------|-----------:|-----------:|-----------:|-----------:|-----------:|
| 8,5 a 17 mil habitantes | +2,6 (+1,6 a +3,7) | +1,4 (0,0 a +2,7) | +0,2 (−2,3 a +2,7) | +11,7 (+3,2 a +20,2) | −0,12 (−0,52 a +0,29) |
| 17 a 61 mil habitantes | +2,4 (+0,9 a +3,8) | +0,6 (−1,2 a +2,3) | −0,9 (−4,0 a +2,2) | +0,5 (−9,4 a +10,4) | −0,13 (−0,56 a +0,30) |
| 8,5 a 143 mil habitantes | +2,5 (+1,7 a +3,3) | +0,7 (−0,2 a +1,7) | −0,5 (−2,4 a +1,4) | +4,5 (−1,6 a +10,5) | −0,09 (−0,37 a +0,18) |
| Sem 10.188, 30.564 e 50.940 | +2,6 (+1,6 a +3,6) | +1,2 (−0,2 a +2,6) | −0,2 (−2,7 a +2,2) | +10,2 (+2,8 a +17,6) | −0,01 (−0,37 a +0,36) |
| Sem 2022 | +2,5 (+1,5 a +3,6) | +0,4 (−0,9 a +1,6) | −1,4 (−3,5 a +0,8) | +5,6 (−2,8 a +14,0) | −0,19 (−0,53 a +0,15) |

Efeito de 10% a mais de FPM, com IC de 95%.

- **A receita sobe de 2,4% a 2,6% em todas as versões,** inclusive nas duas faixas de porte. Isso resolve a dúvida que os dentes de serra deixam.
- **A despesa sobe menos e quase sempre dentro da margem de erro.** O sinal mais claro está nas cidades de 8,5 a 17 mil, com investimento +11,7%.
- **Administração e Legislativo não têm aumento que se distinga de zero em nenhuma.**

# 5. Quanto confiar

| Pergunta | Resposta | Firmeza |
|:------------------------------------------|:------------------------------------------------|:------------------------|
| O FPM extra aumenta a receita total? | Sim, sem compensação visível | Boa, de 8,5 a 61 mil habitantes |
| Aumenta a despesa? | Provavelmente, menos que a receita | Média: depende do método |
| Vai principalmente para a administração? | Não há sinal disso | Média a boa |
| Aumenta o investimento? | Provavelmente, nas de 8,5 a 17 mil | Média |
| Melhora o IPS e os serviços? | Nada mensurável | Média: descarta efeitos grandes, não os pequenos |
| Vale para as cidades de até 8,5 mil habitantes? | Não dá para saber por este método | Sem identificação |
| O Censo 2022 permite o teste? | Não | Boa |

# 6. Hipóteses testadas

| Hipótese | Resultado |
|:--|:--|
| Os limites do FPM permitem um teste causal | **Sustentada em parte:** só com as estimativas de 2013 a 2021 |
| O acúmulo de 2022 é um caso isolado | **Rejeitada:** aparece em 2007 e 2010 |
| Cidades dos dois lados do limite eram diferentes antes (nas estimativas) | **Rejeitada** |
| O FPM extra é compensado por menos imposto próprio | **Rejeitada** dentro da precisão dos dados |
| O FPM extra vai principalmente para administração e Legislativo | **Rejeitada** entre 8,5 e 61 mil habitantes |
| O FPM extra melhora os indicadores sociais | **Não sustentada:** nenhum efeito mensurável |
| O gasto maior das minicidades vem do FPM extra, e não da falta de escala | **Não testável** por este desenho |

# 7. Limitações

- **O segundo e o terceiro métodos não estavam no plano.** Foram acrescentados depois de ver que o salto era impreciso. Os testes com limites falsos servem para compensar isso.
- **Só quatro anos de contas, justamente os do salto pela metade.** A base começa em 2019. De 2014 a 2018 o salto era inteiro, e a regra, cumprida.
- **Efeito local.** Vale para diferenças de FPM criadas pelos degraus. Não diz o que aconteceria se o FPM inteiro das pequenas mudasse.
- **O coeficiente de cada cidade foi deduzido do valor pago,** porque o site do TCU não está liberado. Cidades com nota judicial na planilha de população ficaram fora.
- **População do Censo 2010:** foi usada a do resultado do universo, que difere pouco da enviada ao TCU. Só entra nos testes de acúmulo.
- **Contas declaradas pelas prefeituras.** Linhas ausentes de administração, Legislativo, saúde e educação não viram zero. Em assistência, previdência e urbanismo, ausência em declaração entregue conta como zero.
- **O IPS mistura anos de 2010 a 2025.** O indicador de expectativa de vida, de 2010, não pode responder ao FPM recente; a versão sem indicadores sobrepostos o retira.
- **Escolas:** o Ideb por ano daria um teste melhor em educação, mas `download.inep.gov.br` não está liberado neste ambiente.
- **Infraestrutura pública** segue sem definição e não entrou.

# 8. Próximo passo

- **Para firmar esta fase:** coletar as contas de 2014 a 2018 no SICONFI. São os anos do salto inteiro, e o número de exercícios passaria de quatro para nove. É a mesma consulta pública já feita para 2019 a 2025.
- **Fase VII (contrafactuais):** as simulações podem supor que FPM a mais ou a menos muda a receita na mesma medida, sem compensação. Não há base aqui para supor ganho social por real transferido, nem para usar estes efeitos em cidades de até 8,5 mil habitantes.

# Referências

1. Monasterio, L. [O FPM e a estranha distribuição da população dos pequenos municípios brasileiros](https://ideas.repec.org/p/ipe/ipetds/1818.html). Ipea, Texto para Discussão 1818, 2013. (Lido o resumo.)
2. Araujo, J.; Mattos, E. [Elasticity of population (mis)reporting in Brazilian municipalities: a census tale](https://www.scielo.br/j/rbe/a/Js8zBWXCLTtxcYH5z7CPQkn/?lang=en). Revista Brasileira de Economia, 75(4), 2021.
3. IBGE. Prévia da população dos municípios com base no Censo 2022, nota metodológica de 28/12/2022 (`raw/ibge/populacao_tcu/previa_censo2022_nota.pdf`).
4. Brasil. [Lei Complementar 165/2019](https://www2.camara.leg.br/legin/fed/leicom/2019/leicomplementar-165-3-janeiro-2019-787590-publicacaooriginal-157210-pl.html). Lei Complementar 198/2023, citada na Fase II.
5. Brasil. Constituição, arts. 29 e 29-A, na redação da [Emenda Constitucional 25/2000](https://www2.camara.leg.br/legin/fed/emecon/2000/emendaconstitucional-25-14-fevereiro-2000-374042-publicacaooriginal-1-pl.html) (os tetos de gasto da Câmara foram alterados depois).
6. Eggers, A.; Freier, R.; Grembi, V.; Nannicini, T. [Regression discontinuity designs based on population thresholds: pitfalls and solutions](https://econpapers.repec.org/RePEc:wly:amposc:v:62:y:2018:i:1:p:210-229). American Journal of Political Science, 62(1), 2018. (Citado pela referência; texto não consultado.)
7. Litschig, S.; Morrison, K. [The impact of intergovernmental transfers on education outcomes and poverty reduction](https://ideas.repec.org/a/aea/aejapp/v5y2013i4p206-40.html). American Economic Journal: Applied Economics, 5(4), 2013. (Lido o resumo.)
8. Métodos: Calonico, Cattaneo e Titiunik (regressão local com correção de viés, pacote `rdrobust`); Cattaneo, Jansson e Ma (densidade, pacote `rddensity`). Citados pelos pacotes usados.
9. Dados: IBGE (populações enviadas ao TCU de 2006 a 2025, Contagem 2007, Censos 2010 e 2022, PIB dos Municípios), Tesouro Nacional (FPM por município e DCA/SICONFI), Ministério da Saúde (SIM e Sinasc, TabNet), Instituto IPS Brasil (IPS 2026).

Hashes e datas de acesso: `manifest/manifest.jsonl`. Como reproduzir: `python3 -I code/run_phase6.py`.
