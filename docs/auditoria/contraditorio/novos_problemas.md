# Problemas que nem o projeto nem o auditor apontaram

Ordenados por importância. "Comum" indica que as duas análises tinham o mesmo ponto cego.

| ID | Problema | Evidência | Gravidade | Comum? |
|:---|:---|:---|:---|:---|
| N1 | O efeito conjunto na despesa e na receita vem em parte da emenda entre 2014 a 2018 e 2019 a 2022 | Dentro: +1,36 na despesa; entre: +3,30 (p da diferença: 0,004). `n1_entre_periodos.csv` | Grave | Sim. O projeto notou que o conjunto podia superar os períodos, mas não mediu |
| N2 | Lima e Leite citado pela metade | Tabela 4 do estudo: despesa total +5,0%, saúde +7,6%, habitação +8,5%, transporte +18,5%. O inverso aritmético do total dá R$ 4,5 bi; o das duas áreas citadas, R$ 1,15 bi. O FPM dessas cidades subiu 12%, então nem isso mede só escala | Grave | Sim. O auditor conferiu os dois números citados, não os omitidos |
| N3 | O controle por FPM/hab repete o tamanho | 98,3% explicado por população e Estado; só a população leva 84,8% a 2,7%. `a06_modelos.csv`, `a06_suporte.csv` | Moderada | O auditor mostrou a queda, não a redundância |
| N4 | Economia de fusão tratada sem o orçamento | A perda de FPM (11,4% do gasto) é 4,7 vezes o ganho (2,4%), e quem recebe também gasta | Moderada | Em parte: os dois separam FPM de economia, sem discutir o gasto nacional |
| N5 | A Câmara extinta conta desde o primeiro ano | R$ 0,78 bi de 2,30 bi; supera a própria curva com receita (0,45 bi). Mandatos ignorados | Moderada | Sim |
| N6 | O limiar de reversão ignora o tempo | Em valor presente, 2,6% e não 2,9%, com juros de 3% a 8% | Leve | Só do auditor |
| N7 | O teste local do sorteio quase nunca rejeita | 0% de falso alarme em 600 simulações, quando o certo seria 5% | Moderada | O auditor viu o erro, não a direção |
| N8 | Esse mesmo teste, no IPS, depende do peso de cada cidade | +0,10 ponto por linha (p = 0,50); +0,35 com peso igual por cidade (p = 0,026, sem correção). Teste exploratório: não é prova de ganho | Leve | Sim |
| N9 | O salto em escala de 10% foi obtido por divisão | Estimado direto: receita +2,5 e despesa +1,1 (p = 0,34) | Leve | Sim |
| N10 | A matriz interestadual também erra na origem | Desvios de 25.658 internações de alta complexidade por residência | Leve | O auditor só mediu o destino |
| N11 | O Fundeb aparece duas vezes na receita bruta | Parte retida e parte recebida. Dependência em 2025: 87,4% bruta, 86,0% líquida | Leve | Sim |

## O que testei e não deu problema

- **Base populacional do gasto:** usar só o Censo 2022 leva os 84,8% a 85,5%.
- **Declarações do Tesouro:** 240 de 240 valores sorteados iguais aos da API.
- **FPM de 2025:** igual ao arquivo bruto em todas as cidades.
- **Populações repetidas nos limites:** não mudam os testes.
- **Mistura de Estados nas fusões:** nenhuma.

## Riscos comuns que continuam abertos

As três análises usam as mesmas tabelas processadas, a mesma lista de declarações descartadas e o mesmo índice IPS. Um erro na classificação das contas de 2014 a 2018 só foi testado em 30 cidades de 2016.
