# Projeto Federa

**Como o dinheiro público, o tamanho das cidades e o progresso social se relacionam nos 5.571 municípios brasileiros.**

Estudo empírico, independente e reproduzível sobre federalismo fiscal. O foco é o FPM (Fundo de Participação dos Municípios), a parte de impostos federais que a União reparte entre as prefeituras: R$ 198 bilhões em 2025. O estudo usa só dados públicos: contas das prefeituras, Censo, internações do SUS e o IPS Brasil 2026, um índice de progresso social com nota de 0 a 100.

- **Leitura rápida (6 páginas):** [relatório executivo](relatorios/executivo/relatorio_executivo.md), também em [Word](relatorios/executivo/relatorio_executivo.docx)
- **Painel com mapa, rankings e ficha de cada cidade:** baixe [`painel_federa.html`](relatorios/painel/painel_federa.html) e abra no navegador. Funciona sem internet.
- **Detalhe:** um relatório técnico por fase, em [`relatorios/`](relatorios/)

> **Antes de citar.** Nada aqui mostra irregularidade de nenhum município. As tabelas com nomes de cidades descrevem população, contas e indicadores. Elas não medem honestidade nem qualidade da gestão. Os dados mostram acúmulo de cidades logo acima dos limites do FPM em alguns censos, mas não dizem a causa e não autorizam acusar ninguém.

## O que o estudo pergunta

1. Quem recebe o FPM, e o que explica a divisão atual?
2. Cidade pequena custa mais por morador? Entrega menos?
3. O que o ranking do IPS permite dizer sobre cada cidade?
4. FPM a mais melhora a vida das pessoas ou só aumenta a despesa?
5. O que mudaria com outra regra, com fusões de cidades ou com serviços divididos entre vizinhas?

O estudo não partiu da ideia de que cidade pequena é ineficiente nem de que cidade grande é eficiente. As duas hipóteses foram testadas.

## O que encontrou

| Pergunta | Resultado | Classe | Limite |
|:---|:---|:---|:---|
| As cidades muito pequenas recebem mais FPM? | Sim. As de até 5 mil habitantes têm 2,0% da população e 10,1% do fundo. | Fato descritivo | Não diz se o valor é justo |
| Pobreza, necessidades e custo extra explicam isso? | Não, em nenhum de 8 mil conjuntos de pesos | Simulação condicional | Vale para os seis critérios testados |
| Elas gastam mais por morador? | Sim: 85% a mais que as de 20 a 50 mil, com resultados parecidos | Associação | Não mede ineficiência, desperdício nem custo de escala |
| Com o mesmo gasto, entregam menos? | Não detectado, e um dos métodos discorda | Associação | Poucas cidades comparáveis |
| O ranking do IPS mostra a ordem real das cidades? | Não. Mostra faixas: o intervalo de uma cidade típica cobre 27% da lista. | Associação | A posição sozinha não deve ser citada |
| O FPM a mais aumenta a receita? | Sim: +2,9% para 10% a mais de FPM, em boa parte por ser receita ele mesmo | Causal, sob hipóteses | **Só para cidades de cerca de 8,5 a 61 mil habitantes** |
| E a despesa? | Provavelmente. O valor depende do modelo: +2,1% juntando 2014 a 2022, +1,4% dentro de cada período, sem sinal claro só em 2019 a 2022 | Causal provisório | Mesma faixa de cidades. Não cite um valor único |
| Melhora os indicadores sociais? | Não detectado, o que não prova que não melhore | Causal provisório | Ganhos pequenos ou lentos são possíveis |
| Outra regra do FPM geraria economia? | Não. Só muda quem recebe. | Simulação condicional | Não prevê efeito social |
| Fundir as cidades de até 5 mil economizaria quanto? | Sem previsão confiável. A conta teórica dá R$ 17,8 bilhões por ano; os cenários com receita somada ficam entre R$ 1,4 e 2,3 bilhões e somem se os serviços encarecerem perto de 3% | Simulação condicional | Nenhuma fusão real foi observada |

**O que o estudo não responde:** se o dinheiro das cidades muito pequenas é bem ou mal gasto. Abaixo de 10.188 habitantes não existe degrau na regra do FPM, então não há como estimar o efeito nelas.

**Ressalvas sobre o efeito causal.** A comparação prevista no projeto confirma sozinha só a alta da receita. As que sustentam os outros números foram acrescentadas depois de ver que ela era imprecisa. Um teste simples de validade falhou, e versões mais completas, feitas em seguida, passaram. As hipóteses rejeitadas e as limitações estão em cada relatório e em [`docs/bloqueios_e_limitacoes.md`](docs/bloqueios_e_limitacoes.md).

## Auditoria e correções

O projeto passou por um parecer independente (14 achados), por um contraditório e por uma rodada de correções. **Os erros não foram apagados:** [`docs/auditoria/`](docs/auditoria/README.md) guarda o parecer, o contraditório, cada correção, os números antigos e novos, a conferência com as fontes e o que continua em aberto. A versão auditada é o commit `941fca1`.

## O que há em cada pasta

| Pasta | Conteúdo |
|:---|:---|
| `relatorios/` | Relatório executivo, relatórios técnicos das Fases II a VII e painel |
| `processed/` | Tabelas finais, em Parquet e CSV. A principal é `base_municipal_consolidada`, com uma linha por município. |
| `code/` | Código em Python, um `run_phaseN.py` por fase, e testes em `code/tests/` |
| `docs/auditoria/` | Parecer, contraditório, correções, validação das fontes, limitações e protocolo para dados futuros |
| `docs/` | Catálogo de fontes, decisões metodológicas, bloqueios e limitações, e [guia das tabelas](docs/guia_das_tabelas.md) |
| `raw/` | Arquivos como vieram da fonte |
| `interim/` | Tabelas intermediárias |
| `manifest/` | Endereço, data de acesso e hash SHA-256 de cada arquivo bruto e de cada saída |

| Fase | Tema | Relatório |
|:---|:---|:---|
| I | Base nacional | `docs/` |
| II | Divisão do FPM, dependência e cenários | [fase2](relatorios/fase2/relatorio_tecnico_fase2.md) |
| III | Gasto, resultados e eficiência | [fase3](relatorios/fase3/relatorio_tecnico_fase3.md) |
| IV | Serviços usados em outras cidades | [fase4](relatorios/fase4/relatorio_tecnico_fase4.md) |
| V | Cinco rankings, com intervalos | [fase5](relatorios/fase5/relatorio_tecnico_fase5.md) |
| VI | Efeito causal do FPM | [fase6](relatorios/fase6/relatorio_tecnico_fase6.md) |
| VII | Outras regras, fusões e estruturas divididas | [fase7](relatorios/fase7/relatorio_tecnico_fase7.md) |

## O que ficou fora deste repositório

Nada foi retirado sem registro: [`manifest/fora_do_repositorio.csv`](manifest/fora_do_repositorio.csv) lista cada arquivo, com tamanho, hash e como obter.

| O que | Por quê | Como obter |
|:---|:---|:---|
| Exportação original do IPS Brasil 2026 e os 57 indicadores por município | O site marca "Todos os direitos reservados". Só os relatórios do IPS têm licença aberta. | `python3 -I code/completar_ips.py` |
| Respostas originais do SICONFI, 2014 a 2025 (425 MB) | Tamanho. As contas de 2019 a 2025 estão completas em `interim/siconfi_dca_<ano>_long.parquet`, e as de 2014 a 2018, já resumidas em `interim/siconfi_dca_<ano>_variaveis`. | `python3 -I code/federa/siconfi_crawl.py --anos 2014-2025` (cerca de 7 horas) |
| Transferências mensais do Tesouro já reunidas (2 arquivos de mais de 100 MB) | O GitHub recusa arquivos desse tamanho | `python3 -I code/run_phase1.py --etapas tesouro`, a partir dos arquivos que estão em `raw/` |
| Cópias em CSV das contas do SICONFI | Repetem os arquivos Parquet | Ler o Parquet |
| Planilhas da MUNIC 2018 e 2021 (IBGE) | Trazem idade, sexo e cor ou raça de prefeitos e secretários, que o estudo não usa | A etapa `fontes` da Fase IV baixa do IBGE |

Ficaram na base a nota geral do IPS, as três dimensões e os 12 componentes, com a fonte citada.

## Como reproduzir

Precisa de Python 3.12 ou mais novo. O `.docx` dos relatórios exige também o [pandoc](https://pandoc.org).

```bash
git clone https://github.com/GustavoDMentz/projeto-federa.git
cd projeto-federa
python3 -m venv .venv && source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 -I code/completar_ips.py        # baixa os indicadores do IPS do site oficial
```

Conferir os resultados que já estão aqui:

```bash
for t in code/tests/test_*.py; do python3 -I "$t"; done
npm install --prefix /tmp/jsdom jsdom && NODE_PATH=/tmp/jsdom/node_modules node code/tests/test_painel_tela.js
```

Refazer uma fase (cada uma lê as anteriores e não as altera):

```bash
python3 -I code/run_phase2.py           # menos de um minuto
python3 -I code/run_phase3.py           # alguns minutos
python3 -I code/run_phase5.py           # cerca de 3 minutos
python3 -I code/run_phase6.py           # cerca de 15 minutos
python3 -I code/run_phase7.py           # cerca de 2 minutos
python3 -I code/run_executivo.py
python3 -I code/run_painel.py
```

O registro dos testes e das execuções está em [`docs/auditoria/registro_de_testes.md`](docs/auditoria/registro_de_testes.md). Conferir a integridade dos arquivos: `python3 -I code/gerar_manifesto.py --conferir`.

- **Fase IV:** baixa 1,1 GB de microdados do Censo 2010 e faz cerca de 4,5 mil consultas ao TabNet, o que leva mais de uma hora.
- **Fase I do zero:** recolhe tudo das fontes, incluindo cerca de 4 horas de SICONFI. O passo a passo está no [guia das tabelas](docs/guia_das_tabelas.md).
- **Outra pasta de dados:** defina a variável `FEDERA_ROOT`.

As fontes oficiais podem corrigir dados depois da coleta. Se um número não bater, compare o hash do arquivo com o de `manifest/manifest.jsonl`.

## Fontes e condições de uso dos dados

| Fonte | O que foi usado | Condição de uso |
|:---|:---|:---|
| Tesouro Nacional | FPM por município, transferências, contas das prefeituras (SICONFI) | ODbL 1.0, segundo o portal Tesouro Transparente |
| IBGE | Censos 2010 e 2022, estimativas de população, PIB dos Municípios, REGIC 2018, MUNIC, malha municipal | Dados do Poder Executivo federal, de uso livre com a fonte citada (Decreto 8.777/2016) |
| Tribunal de Contas da União | Coeficientes do FPM por município, 2014 a 2025 | Publicação oficial, de uso livre com a fonte citada |
| Ministério da Saúde | SIH, SIA, CNES, SIM e Sinasc, em tabelas somadas do TabNet | Idem |
| Banco Central | IPCA (série 433 do SGS) | Idem |
| Instituto IPS Brasil | IPS Brasil 2026 | Relatórios em CC BY 4.0; exportação do site com direitos reservados, por isso fora daqui |

A ODbL pede que bases derivadas dela, quando publicadas, mantenham a mesma licença. Isso vale para as tabelas daqui feitas com dados do Tesouro. Detalhes de cada fonte em [`docs/catalogo_fontes.md`](docs/catalogo_fontes.md).

## O que ainda falta

- Fichas individuais dos municípios (o painel já traz uma versão resumida)
- Relatório técnico único, reunindo as fases
- Infraestrutura pública: estava no plano, mas ainda não foi definida e não está na base
- Ideb por ano e servidores por área e salário (Rais)
- População de 2023: o IBGE não publicou estimativa para esse ano

## Como o trabalho foi feito

O roteiro, as hipóteses e as decisões de escopo são de quem mantém o projeto. A coleta, o código, as análises e os textos foram feitos com o apoio do Claude, IA da Anthropic, em dezembro de 2026. O trabalho passou por uma auditoria independente, mas não por revisão de pares.

Parte das referências dos relatórios técnicos foi lida em resumo, não no texto integral. Confira o original antes de citar uma delas. O relatório executivo diz quais foram conferidas na fonte.

## Como citar

Se usar algo daqui, cite o **Projeto Federa**.

O GitHub também gera a citação pelo botão *Cite this repository*, a partir de [`CITATION.cff`](CITATION.cff).

Cite também a fonte original dos dados. Use a posição de uma cidade no IPS sempre com o intervalo, e a economia de fusões sempre com o cenário e o que ele supõe, nunca como valor único.

## Licença

Use, copie, mude e publique à vontade, inclusive para fins comerciais, **desde que cite o Projeto Federa**.

| O que | Licença | O que pede |
|:---|:---|:---|
| Código (`code/`) | [MIT](LICENSE) | Manter o aviso de autoria |
| Textos, gráficos e painel (`relatorios/`, `docs/`, este README) | [CC BY 4.0](LICENSE-TEXTOS.txt) | Citar o projeto |
| Tabelas (`processed/`, `interim/`) | [ODbL 1.0](LICENSE-TABELAS.txt) | Citar o projeto e publicar bases derivadas com a mesma licença, como exige a licença dos dados do Tesouro |

Os arquivos em `raw/` são das instituições de origem e seguem as condições de cada uma, na tabela de fontes acima. A fonte Manrope, usada no painel, tem licença OFL.
