# Fechamento de C12, C15 e C21

30/12/2026. As regras de C12 e C21 foram escritas antes de rodar: [`especificacao.md`](especificacao.md), com hash e hora em `registro.txt`.

| Correção | Situação | Em uma frase |
|:---|:---|:---|
| C12 | Encerrada por limitação metodológica | O excesso não aparece numa virada só; 2018 e 2019 continuam sem se separar |
| C15 | Implementada e validada | Decisão: nenhuma margem. O projeto não afirma que algo "não muda" |
| C21 | Implementada parcialmente | Não há contas de 2026, e a população de 2026 ainda carrega o acúmulo do Censo |

## C12. A diferença entre períodos vem de 2018 ou de 2019?

Mesma cidade, dois anos seguidos por vez. Efeito de 10% a mais de FPM sobre a despesa:

| Par de anos | Efeito (%) | IC de 95% | p contra os outros pares |
|:---|---:|:---:|---:|
| 2017-2018 (plano de contas novo) | +1,7 | +0,8 a +2,5 | 0,30 |
| 2018-2019 (coeficiente protegido) | −0,1 | −1,5 a +1,4 | 0,14 |
| Os outros seis, juntos | +1,1 | +0,5 a +1,7 | |

- **Leitura pela regra fixada:** nenhuma das duas viradas se distingue das demais (seria preciso p < 0,025). **Não se separam.** Na receita, também não (p de 0,26 e 0,61).
- **Por blocos:** +1,4% de 2014-17 para 2018, +1,4% de 2018 para 2019-22 e +3,3% entre as pontas. O efeito é maior quando a distância entre os anos é maior.
- **O que isso sugere, sem provar:** resposta que se acumula com o tempo combina melhor com esse desenho do que um salto num ano só. Mas a virada de 2018-19 é imprecisa, e um efeito moderado ali não está descartado.
- **Por que encerrar:** as duas mudanças valeram para o país inteiro, em anos vizinhos. Falta um grupo que tenha passado por uma e não pela outra.

## C15. Sem margem de equivalência

Quem mantém o projeto decidiu, em 30/12/2026, não adotar margem. Consequências:
- Nenhum texto pode dizer "igual", "não muda" ou "sem efeito". Pode dizer "não detectado", com o intervalo.
- A hipótese H3 do protocolo (fatia da administração igual) deixa de ser testada. H1 e H2 não mudam.

**Que mudanças pequenas existem nos dados?** Para 10% a mais de FPM:

| Resultado | Estimativa | IC de 95% |
|:---|---:|:---:|
| Fatia de administração e Legislativo (pontos percentuais) | +0,04 | −0,17 a +0,25 |
| Fatia da saúde | −0,19 | −0,33 a −0,04 |
| Fatia da educação | −0,20 | −0,39 a −0,02 |
| Fatia do pessoal | −0,40 | −0,71 a −0,09 |
| Fatia de urbanismo, habitação, saneamento e transporte | +0,28 | +0,08 a +0,48 |
| IPS, nota geral (pontos de 0 a 100) | +0,12 | −0,09 a +0,33 |
| Ideb, anos iniciais (pontos de 0 a 10) | +0,026 | −0,001 a +0,053 |
| Mortalidade infantil (por mil nascidos) | −0,32 | −0,84 a +0,19 |

São resultados exploratórios, sem correção conjunta nesta lista. Fatia menor não quer dizer gasto menor: a despesa total também sobe. IPS e mortalidade vêm da comparação entre cidades; as fatias e o Ideb, da mesma cidade.

## C21. O que dá para fazer hoje

- **Contas de 2026:** a API do Tesouro devolve zero registros para as três capitais testadas. Os relatórios bimestrais de 2026 não foram consultados, porque o protocolo manda não olhar antes de três exercícios válidos.
- **População de 2026**, que fixa o FPM de 2027, testada antes de qualquer conta:

| População | Acima / abaixo do limite, a 2% | p da densidade | De 2% a 6% acima dos seis primeiros limites |
|:---|---:|---:|---:|
| 2013 a 2020 | 0,93 a 1,18 | 0,27 a 1,00 | 342 a 436 |
| 2021 | 1,31 | 0,15 | 343 |
| 2024 | 1,08 | 0,56 | 590 |
| 2025 | 1,04 | 0,81 | 554 |
| **2026** | **1,04** | **0,71** | **536** |

- **2026 passa na conta, mas não no princípio.** Os dois números da regra ficam bons, como já ficavam em 2024 e 2025, que o protocolo eliminou por herdar o acúmulo do Censo 2022. Em 2026 a sobra quase não diminuiu. Por coerência, **2026 também fica eliminada**. O teste numérico olha só a borda do limite e não vê esse problema.
- **Consequência:** o FPM de 2027 também não serve para confirmar. Enquanto o IBGE projetar a partir do Censo 2022, H1 e H2 podem continuar "não testáveis".
- **A regra vale também para o passado.** Pela razão de 1,25, a população de 2021 (FPM de 2022), que **está** nos resultados do projeto, seria eliminada. Sem 2022, o efeito na despesa vai de +2,1% para +2,3% (+1,7 a +2,9), e na receita fica em +2,9%. A Fase VI já declarava esse sinal.

Código: `code/fechamento/`. Tabelas: `processed/fechamento/`.
