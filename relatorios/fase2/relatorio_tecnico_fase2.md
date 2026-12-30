---
title: "Projeto Federa, Fase II: federalismo fiscal dos municípios"
subtitle: "Relatório técnico"
date: "28 de dezembro de 2026"
lang: pt-BR
---

# Resumo

**As cidades muito pequenas recebem muito mais FPM por habitante do que as outras, e só uma parte dessa diferença é explicada pelo custo fixo da máquina.** Em 2025, os 1.285 municípios de até 5 mil habitantes tinham 2,0% da população e receberam 10,1% do FPM. O município mediano desse grupo recebeu, em média, R$ 3.719 por habitante ao ano; o mediano acima de 500 mil habitantes, R$ 213.

Três achados pedem cuidado antes de qualquer conclusão:

- **A pobreza não está concentrada nas menores.** Em até 5 mil habitantes, 26% dos moradores do município mediano vivem com até meio salário mínimo por pessoa. Entre 17 e 30,6 mil, são 49%.
- **Dividir o FPM só pela população também não ajuda os mais pobres.** O valor por habitante no quinto mais pobre da população cairia de R$ 1.464 para R$ 928, e 1.596 municípios perderiam mais de 20% da receita corrente.
- **O Censo 2022 tem um acúmulo de municípios logo acima dos limites do FPM.** Há 537 municípios até 2% acima e 182 até 2% abaixo. Isso compromete o desenho de regressão descontínua previsto para a Fase VI quando ele usar essa população.

Tudo neste relatório é descritivo. Nenhum resultado é estimativa causal, e nada aqui mede a qualidade da gestão.

# 1. Dados e regra do FPM

**FPM.** A Fase II usa a série "FPM por município" do Tesouro Nacional (Transferências Obrigatórias da União), com todos os meses de 2018 a novembro de 2026 e 5.570 municípios. Ela resolve a lacuna de nove meses anotada na Fase I. O valor é o creditado, já sem a retenção do FUNDEB e com as parcelas extras de 1%. A mediana da razão entre o FPM líquido declarado na DCA e essa série é 1,000 em todos os anos. Fernando de Noronha não recebe FPM.

**Receitas e despesas.** Vêm da DCA/SICONFI coletada na Fase I. Foram ignoradas 91 declarações de município e ano em que a receita corrente ou a despesa total era menor que um terço ou maior que o triplo da mediana do próprio município. Um caso é Varginha/MG, com R$ 12,6 bilhões declarados em 2022. A lista está em `declaracoes_anomalas_excluidas`.

**Regra legal.** O total se divide em 10% para as capitais, 86,4% para o interior e 3,6% para a Reserva, que reúne municípios do interior com mais de 142.632 habitantes [1, 2, 7]. No interior, cada Estado tem uma participação fixa [3, 6], e a cota de cada município depende do coeficiente da sua faixa de população, de 0,6 a 4,0 [2, 6]. Desde 2024, quem perdeu coeficiente com o Censo 2022 mantém parte do ganho antigo, com redutor de 10 pontos percentuais por ano [4, 5].

**Que população vale em cada ano.** O coeficiente de um ano usa a população que o IBGE enviou ao TCU no ano anterior: estimativas de 2018 a 2021 para o FPM de 2019 a 2022, Censo 2022 para 2024, estimativas de 2024 e 2025 para 2025 e 2026. O ano de 2023 ficou fora desta parte porque teve duas regras: os coeficientes de 2022, por decisão do STF na ADPF 1.043 [8], e os novos a partir de julho [9].

**Conferência.** As tabelas do TCU por município não puderam ser baixadas. Por isso o coeficiente foi deduzido do valor pago e comparado com a regra. Ela reproduz o pagamento, com erro menor que 1%, em 97,1% dos municípios do interior em 2022 e em 88,9% em 2025. Quase todos os demais receberam acima da faixa. No motor usado nos cenários, 25 das 27 capitais têm a mesma razão entre regra e pagamento (1,031); as exceções são Boa Vista e Teresina, as duas que o TCU lista com decisão judicial [6].

# 2. As sete perguntas

## 2.1 Como o FPM por habitante se distribui

![FPM por habitante, receita corrente por habitante e pobreza por faixa de população](figuras/f1_fpm_receita_pobreza.png)

| Faixa (habitantes) | Municípios | FPM/hab. 10% menores | Mediana | 10% maiores | Receita corrente/hab. | Até 1/2 SM |
|:--------------------------|-----------:|-----------:|-----------:|-----------:|-----------:|-----------:|
| até 5 mil | 1.285 | 2.636 | 3.719 | 6.152 | 10.173 | 26% |
| 5 a 10,2 mil | 1.207 | 1.405 | 1.832 | 2.408 | 6.494 | 34% |
| 10,2 a 17 mil | 1.003 | 1.240 | 1.516 | 1.706 | 5.626 | 44% |
| 17 a 30,6 mil | 909 | 1.004 | 1.243 | 1.494 | 5.221 | 49% |
| 30,6 a 50,9 mil | 498 | 813 | 980 | 1.126 | 4.953 | 39% |
| 50,9 a 101,9 mil | 335 | 635 | 759 | 910 | 4.948 | 30% |
| 101,9 a 156,2 mil | 131 | 509 | 610 | 698 | 4.788 | 25% |
| 156,2 a 500 mil | 154 | 291 | 474 | 729 | 5.045 | 24% |
| mais de 500 mil | 48 | 97 | 213 | 674 | 5.289 | 24% |

R$ de 2025, média de 2019 a 2025 sem 2023 (não há população oficial).

- O Gini do FPM por habitante, ponderado pela população, ficou entre 0,429 e 0,435 em todos os anos. A faixa de população responde por cerca de 81% da desigualdade medida pelo índice de Theil.
- O que mais pesa abaixo de 10.188 habitantes é o piso: todos recebem o coeficiente 0,6, tenham mil ou dez mil moradores.
- Entre os municípios do interior, o FPM por habitante quase não acompanha a pobreza (correlação de Spearman de -0,09); acompanha o porte (-0,96).
- A receita corrente total por habitante nas menores é cerca do dobro da observada nas demais faixas. As faixas acima de 30 mil habitantes ficam próximas entre si, e o menor valor muda de faixa conforme o ano, entre 30 e 156 mil.

## 2.2 População e capacidade fiscal

| Faixa | Receita própria/hab. | PIB/hab. | Própria ÷ PIB | Transf. do Estado/hab. | Desvio do previsto |
|:--------------------------|-----------:|-----------:|-----------:|-----------:|-----------:|
| até 5 mil | 475 | 32.261 | 1,1% | 2.236 | -5% |
| 5 a 10,2 mil | 373 | 25.764 | 1,1% | 1.425 | -8% |
| 10,2 a 17 mil | 319 | 22.319 | 1,2% | 1.026 | -5% |
| 17 a 30,6 mil | 315 | 22.925 | 1,2% | 873 | -4% |
| 30,6 a 50,9 mil | 503 | 29.902 | 1,4% | 968 | +2% |
| 50,9 a 101,9 mil | 723 | 37.859 | 1,6% | 1.040 | +10% |
| 101,9 a 156,2 mil | 902 | 39.317 | 1,9% | 1.024 | +15% |
| 156,2 a 500 mil | 1.103 | 51.942 | 2,0% | 1.174 | +17% |
| mais de 500 mil | 1.601 | 54.058 | 2,8% | 1.063 | +36% |

"Desvio do previsto" compara a receita própria com a esperada para o PIB, a renda, a urbanização, a densidade e o Estado do município.

- A relação não é uma reta: a menor arrecadação própria por habitante está entre 10 e 30 mil moradores, não nas menores.
- Com PIB, renda, urbanização, densidade e Estado iguais, dobrar a população se associa a 7% a mais de receita própria por habitante (elasticidade 0,10, IC 95% de 0,09 a 0,12). Esse modelo explica 78% da variação.
- Dentro do grupo de até 10.188 habitantes, a população sozinha não se associa à arrecadação por habitante (elasticidade -0,02, IC de -0,06 a 0,03). A base econômica pesa mais que o tamanho.
- As pequenas ficam de 4% a 8% abaixo do previsto. Isso é compatível com menor esforço de cobrança, mas também com menos imóveis e serviços tributáveis; estes dados não separam as duas coisas.

## 2.3 Saltos nos limites dos coeficientes

![Coeficiente implícito no valor pago, 2025](figuras/f2_degraus_coeficiente.png)

- Os degraus existem e seguem a lei. Um habitante a mais no limite de 10.188 eleva o coeficiente de 0,6 para 0,8, ou 33%. Em 2025, um degrau de 0,2 valia R$ 5,1 milhões no Estado mediano.
- Na média dos 15 primeiros limites, a regra daria um salto de 17% em 2025. O salto efetivamente pago foi de 9% (IC 95% de 8% a 11%), porque muitos logo abaixo do limite conservam coeficiente antigo. Em 2024 foi de 5%, e em 2022, de 11%.
- Receberam acima da faixa 156 municípios em 2022, 773 em 2024 e 596 em 2025, num total de R$ 3,1 bilhões em 2025. São proteções legais e decisões judiciais; os dados de pagamento não separam uma da outra. O Senado contou 744 beneficiados pela LC 198/2023 [9], número próximo do deduzido aqui para 2024.
- **O Estado pode pesar mais que o degrau.** Um município de até 10.188 habitantes recebeu R$ 6,1 milhões em Roraima e R$ 18,2 milhões em Alagoas, porque a participação de cada Estado é fixa.

![FPM de um município com coeficiente 0,6, por Estado](figuras/f8_cota_por_estado.png)

**Acúmulo no Censo 2022.** Somando os 15 primeiros limites, há 537 municípios até 2% acima e 182 até 2% abaixo. Na estimativa de 2021 eram 290 e 221. Em limites falsos, deslocados 5% e 10%, os dois lados do Censo ficam parecidos (razão entre 0,85 e 1,08). O padrão é forte, mas os dados não dizem a causa: pode vir de contestações, de esforço local maior para completar a coleta onde faltava pouco ou de outro mecanismo. Não autoriza acusar nenhum município.

![Municípios por distância ao limite de faixa](figuras/f9_concentracao_nos_limites.png)

## 2.4 Dependência de transferências

| Faixa | FPM ÷ receita | Transferências ÷ receita | Própria ÷ receita | FPM > 50% da receita | Própria < 10% |
|:--------------------------|-----------:|-----------:|-----------:|-----------:|-----------:|
| até 5 mil | 47% | 92% | 4% | 36,5% | 95,7% |
| 5 a 10,2 mil | 34% | 89% | 6% | 2,3% | 83,3% |
| 10,2 a 17 mil | 32% | 89% | 6% | 0,3% | 75,2% |
| 17 a 30,6 mil | 29% | 88% | 6% | 0,0% | 67,3% |
| 30,6 a 50,9 mil | 23% | 83% | 10% | 0,0% | 48,8% |
| 50,9 a 101,9 mil | 19% | 77% | 14% | 0,0% | 36,1% |
| 101,9 a 156,2 mil | 15% | 70% | 18% | 0,0% | 13,7% |
| 156,2 a 500 mil | 11% | 66% | 21% | 0,0% | 3,9% |
| mais de 500 mil | 5% | 58% | 31% | 0,0% | 2,1% |
| Brasil | 32% | 88% | 6% | 9,0% | 71,7% |

As duas últimas colunas são a proporção de municípios. As demais são do município mediano, com receitas brutas de 2019 a 2025.

- No município mediano do país, 88% da receita corrente vem de transferências correntes de todas as origens (73% diretamente da União e do Estado; o resto é quase todo Fundeb), e em 72% dos municípios a receita própria fica abaixo de 10%.
- A dependência do FPM é um traço das pequenas. A dependência de transferências em geral vai muito além delas: acima de 500 mil habitantes ainda é de 58%.

## 2.5 Concentração por faixa

![Participação de cada faixa na população, no FPM e na receita própria](figuras/f4_concentracao.png)

- Até 5 mil habitantes: 2,0% da população, 10,1% do FPM e 0,9% da receita própria. Recebem 5,0 vezes a sua fatia da população.
- Mais de 500 mil: 30,9% da população, 10,4% do FPM e 52,2% da receita própria.
- Na receita corrente total a distância encolhe: 1,8 vezes a fatia da população nas menores e 0,95 nas maiores.

## 2.6 Custos administrativos fixos

![Administração e Legislativo por habitante e como parte da despesa](figuras/f6_custo_administrativo.png)

- Administração e Legislativo custam R$ 1.675 por habitante no município mediano de até 5 mil moradores e R$ 472 acima de 500 mil. A parte da despesa total vai de 19% a 10%.
- Em municípios de até 20 mil habitantes, a parte fixa estimada é de R$ 3,7 milhões por ano (IC 95% de 3,6 a 3,9) no caso típico e de R$ 2,8 milhões (2,7 a 3,0) entre os 10% de menor custo. Para 5 mil moradores, ela equivale a 61% do gasto administrativo típico.
- Há ganho de escala: com renda, urbanização, densidade, idade e Estado iguais, 10% mais população se associa a 6,2% mais gasto administrativo e a 7,9% em saúde e 8,1% em educação.
- **Isto não prova que o custo seja inevitável.** Quando a receita corrente entra no modelo, o gasto administrativo dos municípios de até 30.564 habitantes acompanha a receita (elasticidade 0,91) e deixa de crescer com a população (-0,12). Parte do que parece custo fixo pode ser gasto que segue o dinheiro disponível.
- **Comparação com o FPM.** Os municípios de até 5 mil habitantes receberam em 2025 R$ 16,1 bilhões acima do que teriam com valor igual por habitante. A parte fixa somada deles seria de R$ 3,6 a 4,8 bilhões, ou 23% a 30% desse excedente. O restante aparece em mais gasto por habitante nas outras áreas: em saúde, R$ 2.147 contra R$ 1.186 entre 17 e 30,6 mil; saúde e educação também perdem escala, então mais gasto não significa mais serviço.

## 2.7 Arrecadação própria e despesa

| Faixa | Própria ÷ despesa total | Própria ÷ (administração + Legislativo) | Municípios que não cobrem |
|:--------------------------|-----------:|-----------:|-----------:|
| até 5 mil | 5% | 26% | 99,1% |
| 5 a 10,2 mil | 7% | 39% | 93,1% |
| 10,2 a 17 mil | 6% | 43% | 86,3% |
| 17 a 30,6 mil | 7% | 52% | 78,6% |
| 30,6 a 50,9 mil | 11% | 76% | 60,8% |
| 50,9 a 101,9 mil | 16% | 112% | 45,4% |
| 101,9 a 156,2 mil | 21% | 158% | 23,8% |
| 156,2 a 500 mil | 23% | 182% | 14,9% |
| mais de 500 mil | 33% | 274% | 4,3% |

- Em 4.484 de 5.563 municípios (81%), a receita própria de 2019 a 2025 não paga a administração e o Legislativo. Neles vivem 34% da população.
- Ao longo do tempo, no mesmo município, 10% a mais de transferências se associa a 4,6% a mais de despesa, e 10% a mais de receita própria, a 0,8%. As transferências são muito maiores, o que já faz a diferença esperada; não é prova de que um dinheiro seja gasto pior que o outro.
- Com mais transferências, o investimento cresce proporcionalmente mais (11,9% para cada 10%) que o gasto administrativo (3,0%). O investimento também oscila mais e depende de convênios, que podem elevar os dois lados ao mesmo tempo.

# 3. Cenários de distribuição do FPM

Todos repartem os mesmos R$ 198,04 bilhões creditados em 2025. O programa confere que a diferença no total é menor que R$ 1 em cada cenário.

1. **Regra atual sem proteções:** faixas, cotas estaduais, capitais e Reserva como na lei, com a população do IBGE e sem proteções ou decisões judiciais.
2. **Sem degraus:** igual ao 1, com coeficiente que sobe de forma contínua.
3. **Mesma cota em todos os Estados:** igual ao 1, sem participação estadual fixa.
4. **Valor igual por habitante:** todo o fundo dividido pela população de 2025.
5. **População e pobreza:** peso igual à população vezes a proporção de moradores com até meio salário mínimo.
6. **Parte fixa e por habitante:** R$ 2,8 milhões para cada município (custo fixo dos 10% mais enxutos) e o restante por habitante.
7. **Completar a capacidade fiscal:** o FPM completa receita própria mais transferências do Estado até um piso comum, de R$ 3.366 por habitante.

![Variação do FPM por faixa em cada cenário](figuras/f7_cenarios_por_faixa.png)

| Cenário | Ganham | Perdem | Pop. que perde (mi) | FPM que muda de mãos | Perdem mais de 20% da receita | FPM/hab. no quinto mais pobre | No quinto menos pobre |
|:--------------------------|-----------:|-----------:|-----------:|-----------:|-----------:|-----------:|-----------:|
| Atual (2025) | 0 | 0 | 0,0 | 0,0% | 0 | 1.464 | 835 |
| 1. Regra atual sem proteções nem decisões judiciais | 4.946 | 610 | 28,0 | 1,5% | 0 | 1.456 | 842 |
| 2. Regra atual sem degraus (coeficiente contínuo) | 3.721 | 1.849 | 56,8 | 1,9% | 0 | 1.454 | 842 |
| 3. Mesma cota em todos os Estados | 2.685 | 2.885 | 75,2 | 4,2% | 0 | 1.437 | 858 |
| 4. Valor igual por habitante | 486 | 5.084 | 85,7 | 30,8% | 1.596 | 928 | 928 |
| 5. População e pobreza | 1.090 | 4.479 | 82,6 | 29,7% | 1.513 | 1.709 | 406 |
| 6. Parte fixa por município + por habitante | 452 | 5.118 | 90,6 | 26,8% | 1.048 | 991 | 920 |
| 7. Completar a capacidade fiscal | 1.716 | 3.843 | 118,8 | 39,8% | 1.694 | 2.199 | 220 |

"Quinto mais pobre" reúne os municípios com maior proporção de moradores até meio salário mínimo, somando 20% da população.

**Quem ganha e quem perde**

- **Tirar as proteções (1)** redistribui 1,5% do fundo. Ganham 4.946 municípios, pouco cada um, e perdem 610.
- **Tirar também os degraus (2)** muda pouco no agregado: comparado ao cenário 1, só 1,1% do fundo troca de mãos. Os degraus criam injustiça entre vizinhos, mas não são a origem da diferença entre portes.
- **Igualar os Estados (3)** move 3,7% em relação ao cenário 1. Frente a hoje, as maiores altas são AP (+27%), AC (+24%), MT (+20%), TO (+19%) e as maiores quedas, RR (-12%), AL (-11%), BA (-9%), PR (-8%). No Norte há também perda de decisões judiciais, que suaviza a alta no Amazonas.
- **Valor igual por habitante (4)** tira 80% do FPM das cidades de até 5 mil moradores e quase triplica o das maiores de 500 mil. Ganham só 486 municípios, mas neles vivem 128 milhões de pessoas.
- **População e pobreza (5)** eleva o valor no quinto mais pobre para R$ 1.709. Maiores quedas: SC (-64%), RS (-57%), PR (-54%).
- **Parte fixa (6)** reduz o choque nas pequenas, mas elas ainda perderiam 63%. Mesmo com o dobro da parte fixa, 5.148 municípios perdem.
- **Completar a capacidade fiscal (7)** é o que mais reduz a desigualdade de receita por habitante (Gini de 0,18 para 0,14) e o que mais redistribui. Favorece as faixas do meio. Pode desestimular a arrecadação própria, porque quem arrecada mais recebe menos.

Hoje, 73 municípios não cobrem administração e Legislativo com receita própria mais FPM. Seriam 1.407 no cenário 4 e 700 no 6.

## Sensibilidade

| Variação | Ganham | Perdem | FPM que muda de mãos | Perdem mais de 20% da receita | FPM/hab. no quinto mais pobre |
|:--------------------------|-----------:|-----------:|-----------:|-----------:|-----------:|
| S4 mantendo os 10% das capitais | 721 | 4.849 | 28,2% | 1.380 | 1.086 |
| S4 com população do Censo 2022 | 486 | 5.083 | 30,4% | 1.551 | 934 |
| S5 com metade do peso da pobreza | 687 | 4.882 | 28,5% | 1.478 | 1.298 |
| S5 mantendo os 10% das capitais | 1.384 | 4.185 | 29,0% | 1.399 | 1.908 |
| S6 com metade da parte fixa | 472 | 5.098 | 28,8% | 1.324 | 959 |
| S6 com o dobro da parte fixa | 422 | 5.148 | 22,9% | 471 | 1.053 |
| S6 mantendo os 10% das capitais | 678 | 4.892 | 24,5% | 934 | 1.127 |
| Meio caminho: metade atual, metade S4 | 486 | 5.084 | 15,4% | 156 | 1.196 |
| Meio caminho: metade atual, metade S6 | 452 | 5.118 | 13,4% | 13 | 1.227 |

O sentido dos resultados não muda com a população do Censo, com a manutenção dos 10% das capitais nem com metade ou o dobro da parte fixa. O tamanho muda.

# 4. Hipóteses testadas

| Hipótese | Resultado |
|:--|:--|
| Cidades muito pequenas são muito beneficiadas pelo FPM | **Sustentada** para o valor por habitante e, em menor grau, para a receita total por habitante |
| O FPM maior das pequenas acompanha a pobreza | **Rejeitada:** a correlação é próxima de zero, e a faixa mais pobre é a de 17 a 30,6 mil |
| O custo fixo da máquina explica o FPM extra das pequenas | **Rejeitada como explicação principal:** cobre de 23% a 30% do excedente até 5 mil habitantes |
| Os degraus são a principal fonte da diferença entre portes | **Rejeitada:** sem eles, só 1,1% do fundo muda de mãos |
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
- 11 municípios ficaram sem receita válida em 2024 e 2025 e não entram nas contas de perda sobre a receita. Brasília e Fernando de Noronha não têm DCA municipal. Boa Esperança do Norte/MT não tem dados do Censo e mantém o FPM atual nos cenários que dependem deles.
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
