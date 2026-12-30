# Resultados antes e depois das correções

"Antes" é o commit `941fca1`. Gerado por `code/validacao/comparacao_quantitativa.py`, a partir das tabelas.

| Correção | Resultado | Antes | Depois | Unidade | Nota |
|:---|:---|---:|---:|:---|:---|
| — | Receita, mesma cidade, 10% de FPM | 2,92 | 2,92 | % | não muda: controle |
| — | Despesa, mesma cidade, 10% de FPM | 2,12 | 2,12 | % | mesmo valor; deixou de ser o resultado principal |
| C11 | Despesa: Efeito fixo por cidade e período (só dentro dos períodos) |  | 1,36 | % | novo |
| C11 | Despesa: Reta própria de cada cidade |  | 1,32 | % | novo |
| C11 | Despesa: Só 2014 a 2018 |  | 1,62 | % | novo |
| C11 | Despesa: Só 2019 a 2022 |  | 0,81 | % | novo |
| C11 | Despesa, soma de três anos |  | 2,61 | % | novo |
| C09 | Efeito na fatia de pessoal | -0,43 | -0,4 | p.p. |  |
| C09 | Fatia média de pessoal | 54,56 | 52,87 | % | todas as linhas da base |
| C09 | Efeito em pessoal | 1,35 | 1,37 | % |  |
| C08 | p do sorteio local, receita | 0,039 | 0,006 |  |  |
| C08 | p do sorteio local, despesa | 0,245 | 0,121 |  |  |
| C08 | p do sorteio local, administração e Legislativo | 0,277 | 0,047 |  |  |
| C08 | p do sorteio local, IPS | 0,729 | 0,379 |  |  |
| C06 | Despesa hospitalar bruta que muda de cidade | 32,5 | 32,65 | R$ bi |  |
| C06 | Polos regionais | 412 | 412 | cidades |  |
| C06 | Diferença de gasto até 5 mil com internações reais | 88,74 | 88,69 | % |  |
| C06 | Internações fora da cidade | 35,98 | 35,98 | % |  |
| C07 | Compensação aos polos 6a: saldo que muda de mãos | 9,6 | 9,66 | R$ bi |  |
| C07 | Compensação aos polos 6b: saldo que muda de mãos | 22,18 | 22,28 | R$ bi |  |
| C07 | Compensação aos polos 6c: saldo que muda de mãos | 9,05 | 9,13 | R$ bi |  |
| C07 | Compensação aos polos 6d: saldo que muda de mãos | 6,4 | 6,38 | R$ bi |  |
| C07 | Compensação aos polos 6e: saldo que muda de mãos | 3,37 | 3,43 | R$ bi |  |
| C07 | Saldo por habitante até 5 mil, regra 6a | -193,6 | -193,6 | R$ |  |
| C06 | Ranking 5: mudança média de posição | 0 | 0,4 | posições | maior: 24 |
| C16 | Pesos sorteados com escala: menor queda até 5 mil | -41,77 | -41,89 | % |  |
| C16 | Pesos sorteados com escala: maior queda até 5 mil | -79,14 | -79,14 | % |  |
| C16 | Pesos sorteados com escala: sorteios em que o quinto mais pobre ganha | 56,17 | 55,57 | % |  |
| C16 | Fase II, Censo 2022: cidades até 2% acima | 546 | 537 | cidades | 17 limites antes, 15 agora |
| C16 | Fase II, Censo 2022: cidades até 2% abaixo | 189 | 182 | cidades | 17 limites antes, 15 agora |
| C01 | Receita que vem direto da União e do Estado | 88,4 | 73,1 | % | 88,4% é a conta de todas as transferências |
| C04 | Fusão, conta teórica | 17,76 | 17,76 | R$ bi/ano |  |
| C04 | Fusão, 10º ano, serviços sem mudança | 2,3 | 2,3 | R$ bi/ano | mesmo valor; deixou de ser estimativa única |
| C04 | Fusão, 10º ano, serviços pela curva |  | 1,5 | R$ bi/ano | novo no quadro |
| C14 | Alta dos serviços que zera o 10º ano |  | 2,9 | % | novo |
| C14 | Alta que zera o valor presente, mínimo |  | 2,22 | % | novo |
| C14 | Alta que zera o valor presente, máximo |  | 2,66 | % | novo |
| C05 | Inverso aritmético de Lima e Leite | 1,15 | 4,51 | R$ bi/ano | antes, só duas áreas; não mede economia de fusão |

## Tabelas de `processed/`

141 iguais, 41 mudaram e 28 são novas. A lista, com colunas e tamanho da mudança, está em `evidencias/comparacao_tabelas.csv`.

**Como o efeito do ambiente foi separado.** O código auditado foi rodado sem alteração no mesmo computador (Fases II, IV, V e VII, e covariáveis da VI). Tabelas cuja diferença também aparecia nessa execução voltaram ao valor publicado. As variáveis que nenhuma correção toca serviram de controle: receita e despesa na mesma cidade ficaram iguais.
