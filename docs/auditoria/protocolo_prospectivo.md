# Protocolo para validar os resultados com dados futuros

Registrado em 29/12/2026, antes de existirem contas municipais de 2026 completas. O commit que contém este arquivo serve de data. Mudanças posteriores devem entrar como versão nova, com motivo, sem apagar esta.

## O que já foi visto e o que não foi

| Dado | Situação |
|:---|:---|
| Contas de 2014 a 2022 e de 2024 e 2025 | Já vistas. Não servem para confirmar nada do que segue |
| FPM pago de janeiro a novembro de 2026 e coeficientes de 2026 e 2027 | Baixados ou publicados. Só o lado do dinheiro, nenhum resultado |
| **Contas municipais (DCA) de 2026 em diante** | **Não vistas. São a base da confirmação** |
| IPS de 2027 em diante | Não visto |

## Hipóteses

**Formuladas antes de ver os dados novos** (vieram dos dados antigos, mas são testadas em dados que não existiam):

| Nº | Hipótese | Comparação principal | Confirma se |
|:---|:---|:---|:---|
| H1 | Mais FPM aumenta a receita corrente por habitante | Salto nos limites | Efeito positivo, p < 0,05 depois de Holm em H1 e H2 |
| H2 | Mais FPM aumenta a despesa total por habitante | Salto nos limites | Igual a H1 |
| H3 | A fatia de administração e Legislativo fica igual | Salto nos limites | IC de 90% inteiro dentro da margem |

**Exploratórias** (surgiram depois de ver os resultados e continuam assim mesmo se repetirem): investimento, educação, dentes de serra, mesma cidade, diferença dentro e entre períodos, IPS sem três limites, IPS com peso igual por cidade.

## Regras fixas

1. **Desenho:** `rdrobust` com as opções de `fase6_rdd.rd`, oito primeiros limites, erros agrupados por município. Nenhuma janela escolhida à mão.
2. **População:** só estimativas anuais sem acúmulo. Teste de densidade com p abaixo de 0,05, ou razão acima de 1,25 na faixa de 2%, elimina o ano. As estimativas de 2024 e 2025 herdam o acúmulo do Censo 2022 e **já estão eliminadas**. Se nenhuma estimativa nova passar, o resultado é "não testável", e não se troca o desenho.
3. **Anos:** espera-se por três exercícios válidos. Não se olha o resultado antes disso.
4. **Tratamento:** coeficiente oficial do TCU, não o deduzido.
5. **Pessoal:** sem a parte intraorçamentária.
6. **Cidade sem contas** fica ausente. Declaração fora de um terço a três vezes a mediana própria sai, como hoje.
7. **Tudo é publicado,** inclusive o que não confirmar.

## O que falta decidir, e quem decide

- **Margem de H3.** Proposta: 1 ponto percentual para 10% a mais de FPM. Ela não foi deduzida dos dados e precisa ser aceita ou trocada **antes** da primeira conta. Sem isso, H3 não é testada.
- **Margem para o IPS.** Nenhuma proposta. Depende de qual melhora valeria o custo, que é juízo de valor.

## Poder

Com nove anos de dados, o salto tem erro-padrão de 1,4% na despesa (cruzar o limite rende cerca de 15% de FPM). Com três anos, o erro deve ser perto de 1,7 vez maior, e um efeito de 2,8% dificilmente seria confirmado. **Não confirmar não será prova de ausência.** Esta conta supõe a mesma variância e usa só a raiz do número de anos.

# Versão 2 (30/12/2026)

O texto acima não foi alterado. Mudam só estes pontos, antes de existir qualquer conta de 2026:

- **H3 deixa de ser testada.** Quem mantém o projeto decidiu não adotar margem de equivalência, e sem margem não há teste. A seção "O que falta decidir" fica encerrada. O IPS também não terá margem.
- **População de 2026 eliminada**, como as de 2024 e 2025. Ela passa nos dois números da regra 2, mas herda o acúmulo do Censo 2022: 536 cidades de 2% a 6% acima dos seis primeiros limites, contra 342 a 436 de 2013 a 2021.
- **Esclarecimento da regra 2.** Passar no teste numérico não basta: a estimativa também não pode carregar acúmulo de um Censo ou contagem. A versão 1 já aplicava isso a 2024 e 2025.

H1, H2 e as demais regras continuam iguais. Detalhes em [`fechamento/relatorio.md`](fechamento/relatorio.md).
