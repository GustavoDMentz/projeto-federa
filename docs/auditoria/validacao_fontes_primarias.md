# Validação das fontes primárias

**Por que foi feita.** O projeto, o parecer e o contraditório usaram as mesmas tabelas processadas. Três contas iguais sobre a mesma tabela não provam que a tabela esteja certa. Aqui, leitores próprios voltaram às fontes. Os critérios das amostras foram escritos antes: [`criterios_de_amostragem.md`](criterios_de_amostragem.md).

| Fonte | O que foi conferido | Cobertura | Resultado |
|:---|:---|:---|:---|
| Tesouro, SICONFI (API) | 14 contas de receita e despesa, 2014 a 2025 | 82 declarações sorteadas, de cerca de 65 mil | 1.086 de 1.086 valores iguais; 45 ausentes nos dois |
| Tesouro, FPM (CSV bruto) | Valor pago por cidade e ano, 2014 a 2022, 2024 e 2025 | 99,4% das cidades do interior; o resto tem nome antigo e ficou fora desta conferência | Todos iguais |
| IBGE, população enviada ao TCU | 2013 a 2021, 2024 e 2025 | Todas as cidades | Todos iguais |
| TCU, população | Exercícios de 2014 a 2022 e 2025 | Interior | 99,2% a 99,98% iguais |
| TCU, coeficientes | Exercícios de 2014 a 2022, 2024 e 2025 | Interior com coeficiente abaixo de 3,8 | 99,6% a 99,9% iguais até 2022; 99,4% em 2024; 99,2% em 2025 |
| DATASUS, SIH (microdados) | Totais de 2024 por residência, internação e complexidade | Todos os 324 arquivos | Alta complexidade igual em todas as cidades. Média: diferença explicada abaixo |
| DATASUS, SIM e Sinasc (TabNet) | Totais nacionais, 2009 a 2024 | 48 totais | Nascidos e pré-natal: menos de 0,01% de diferença. Óbitos infantis: 0,02% a 0,5% |
| IPS Brasil 2026 | Hash do arquivo baixado agora | Arquivo inteiro | Igual ao do estudo |

Tabelas completas em [`evidencias/`](evidencias/); programas em `code/validacao/`.

## O que apareceu no caminho

- **Um erro foi meu, não do projeto.** Na primeira leitura do SICONFI, o FPM declarado diferia em 39 declarações. O leitor de conferência pegava só a cota mensal e ignorava as parcelas de 1%, que ficam em contas próprias. O projeto já as somava. O leitor foi corrigido, com o motivo no código, e a amostra não mudou.
- **Internações longas.** Os microdados têm 133.536 internações de média complexidade a mais que o TabNet, em 133 cidades. São continuações de internações longas (AIH tipo 5), que o TabNet não conta. A igualdade foi exata nos três Estados testados (Alagoas, Paraíba e Maranhão). Nos demais, a explicação é provável, não verificada.
- **Censo e TCU em 2024.** Em 3,1% das cidades, a população do projeto difere da que o TCU usou. O projeto usa o Censo 2022 como está hoje; a explicação provável são revisões do IBGE depois da decisão. Esse ano não entra na análise causal.
- **Nascidos e óbitos sem município.** A diferença nos totais nacionais tem o tamanho esperado de registros com município ignorado, que ficam fora da soma municipal. Isso não foi conferido registro a registro.

## Os pares de internação entre Estados

Os microdados trazem o par real. Eles foram somados e descartados; nenhum par foi publicado.

| | Versão auditada | Corrigida | 
|:---|---:|---:|
| Internações no par certo de cidades | 61% | 63% |
| Alta complexidade no par certo | 30% | 50% |
| Principal destino certo (cidades com dez ou mais saídas) | 39% | 41% |
| Erro somado no saldo bruto das cidades | R$ 1,71 bi | R$ 1,08 bi |
| Cidades com sinal errado no saldo bruto | 29 | 20 |

**A correção melhora, mas não torna os pares confiáveis.** Fechar os totais era necessário e não bastava. As conclusões nacionais não dependem disso: com os pares reais, os 412 polos são os mesmos e a diferença de gasto até 5 mil habitantes fica em 88,6% (88,7% com a estimativa). O saldo de uma cidade específica depende.

## O que esta validação não cobre

- **Se a prefeitura declarou certo.** Conferir com a API mostra que copiamos bem, não que a conta seja verdadeira.
- **Declarações fora da amostra.** Com 82 sorteadas e nenhum erro, uma taxa de erro acima de 3,6% das declarações é improvável (95%). Taxas menores são possíveis. A conta trata a amostra como sorteio simples, e ela tem estratos.
- **Censo 2010, PIB municipal, REGIC, renda e pobreza de 2022:** não relidos na fonte nesta rodada.
- **Os 57 indicadores do IPS:** só o arquivo foi conferido, não os dados que o instituto usou.
