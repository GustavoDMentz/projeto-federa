# Critérios de amostragem para conferir as fontes primárias

Escrito em 29/12/2026, antes das consultas. Os sorteios usam a semente 20261229.

## Contas das prefeituras (API do SICONFI)

Unidade: declaração de um município em um exercício, com os Anexos I-C (receitas), I-D (despesa por natureza) e I-E (despesa por função).

| Estrato | Regra | Declarações |
|:---|:---|---:|
| Todos os Estados | Uma cidade sorteada em cada um dos 26 Estados, exercício sorteado entre 2014 e 2025 | 26 |
| Transição contábil | 8 cidades sorteadas, nos exercícios 2017, 2018 e 2019 | 24 |
| Perto dos limites do FPM | 12 cidades sorteadas a até 1% de um dos oito primeiros limites, no exercício em que a população valeu | 12 |
| Extremos | As 4 menores e as 4 maiores populações de 2025, exercício de 2024 | 8 |
| Valores atípicos | As 6 maiores e as 6 menores despesas por habitante da base fiscal | 12 |

**Compara-se:** receita corrente, transferências, União, Estados, FPM, tributos, despesa total sem intraorçamentárias, administração, Legislativo, saúde, educação, pessoal, pessoal intraorçamentário e investimentos.

**Aprovação:** diferença de até R$ 0,01. Toda diferença maior é listada. Consulta sem resposta conta como não verificada, nunca como igual.

**Independência:** o leitor não usa `code/federa`. Classifica cada linha pelo código da conta e pelo nome da coluna que a API devolve.

## FPM pago (Tesouro)

Todos os municípios e anos de 2014 a 2025, do CSV bruto, com ligação por nome refeita. Não é amostra.

## Coeficientes do TCU

Todos os municípios do interior com coeficiente abaixo de 3,8, exercícios de 2014 a 2022, 2024 e 2025. Não é amostra.

## População (IBGE)

Todas as cidades, estimativas de 2013 a 2021, 2024 e 2025: planilhas do IBGE relidas por outro leitor e comparadas também com a população impressa nas planilhas do TCU.

## Internações (DATASUS)

Todos os arquivos reduzidos (RD) de 2024, dos 27 Estados. Somam-se as internações por residência, local e complexidade. O registro individual é descartado depois da soma.

## Indicadores sociais

Mortalidade infantil e pré-natal: conferência dos totais nacionais. IPS: conferência do arquivo baixado agora contra o hash do estudo. Os 57 indicadores não são redistribuídos.
