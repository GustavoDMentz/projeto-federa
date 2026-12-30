# Plano de correção, por prioridade

O impacto só tem número quando foi calculado aqui.

| Ordem | Tipo | O que fazer | Impacto esperado |
|---:|:---|:---|:---|
| 1 | Linguagem | Executivo, linha 53: "88% de transferências correntes; 73% diretamente da União e do Estado" | De 88% para 73% na frase |
| 2 | Linguagem | Trocar "sem melhora social" e "não muda" por "não detectada", com o intervalo | Nenhum número muda |
| 3 | Linguagem | Fase III, linha 14: retirar "são menos eficientes no custo". Manter "gastam 85% a mais, em comparação ajustada" | Nenhum número muda |
| 4 | Linguagem | Resumo das fusões: tirar o valor único; mostrar R$ 1,5 a 2,3 bi como cenários e o ponto em que somem (serviços +2,6%) | Muda a leitura principal |
| 5 | Linguagem | Citar Lima e Leite por inteiro: total +5%, com FPM +12% | A referência deixa de ficar "abaixo do valor central" |
| 6 | Erro comprovado | Fase IV: ajuste por complexidade e sem corte. Código em `codigo/a03_sih.py` | +0,15 bi realocado; 20 cidades trocam de sinal; polos iguais |
| 7 | Erro comprovado | Refazer as simulações de polos da Fase VII, que usam essa matriz | Não calculado; tende a ser pequeno no total nacional |
| 8 | Erro comprovado | Fase VI: refazer o sorteio local e a descrição dele | p da despesa de 0,24 para 0,02 a 0,12 |
| 9 | Erro comprovado | Pessoal e despesa no mesmo perímetro | 55,7% para 54,0%; efeito de -0,43 para -0,40 |
| 10 | Erro comprovado | Refazer o manifesto após a última edição | 3 arquivos |
| 11 | Identificação | Despesa: publicar conjunto, dentro dos períodos, tendência e soma de três anos | De +2,1% para faixa de 1,1% a 2,6% |
| 12 | Identificação | Investigar a emenda de 2018 e 2019: contas comparáveis nos dois planos; retirar cidades protegidas pela LC 165 só como diagnóstico | Não determinável antes |
| 13 | Identificação | Não publicar os controles por FPM ou receita como decomposição | Evita leitura errada |
| 14 | Metodologia | Fusões: valor presente, reestimação conjunta, Câmara só após o mandato | Câmara: até R$ 0,78 bi por ano adiados |
| 15 | Metodologia | Declarar antes a família de testes e a margem de equivalência | Não determinável antes |
| 16 | Metodologia | Uma só normalização de pesos, três denominadores, uma definição de janela | 0,2 ponto; 1.355 a 1.786 cidades |
| 17 | Metodologia | Tabela de fusões com uma linha por unidade | Evita somar 5,9 em vez de 2,3 bi |
| 18 | Novos dados | Anexos do TCU de 2014 a 2022 | Em 2025, 44 de 5.351 cidades diferem |
| 19 | Novos dados | Servidores por área, idade e salário (RAIS); custos de deslocamento | Permite estimar transição e padronização salarial |
| 20 | Novos dados | Ideb por ano e outros resultados anuais | Permite testar ganho social na mesma cidade |
| 21 | Teste adicional | Reservar 2026 em diante para confirmar o que foi achado depois de ver os dados | Não determinável antes |
| 22 | Teste adicional | Conferir origem e destino das somas na matriz real, não só na sintética | Teria acusado A03 |

Os itens 1 a 5 e 10 são edições curtas e resolvem a maior parte do risco de má interpretação.
