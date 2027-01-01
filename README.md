# Projeto Federa

**Como o dinheiro público, o tamanho das cidades e o progresso social se relacionam nos 5.571 municípios brasileiros.**

A União reparte uma parte dos impostos federais entre as prefeituras. Esse repasse se chama **FPM** (Fundo de Participação dos Municípios) e somou **R$ 198 bilhões em 2025**. Este projeto usa dados públicos para responder: quem recebe esse dinheiro, por quê, e o que ele muda na vida das pessoas?

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="relatorios/leiame/escuro/r3_mapa_fpm_por_morador.png">
  <img src="relatorios/leiame/r3_mapa_fpm_por_morador.png" alt="Mapa do Brasil com o FPM por morador em seis faixas. Em 100 cidades o valor é de até R$ 500; em 106, passa de R$ 8.000. Valores altos e baixos aparecem lado a lado em quase todas as regiões.">
</picture>

*Quanto cada prefeitura recebeu de FPM por morador em 2025. Cidades vizinhas recebem valores muito diferentes, e a principal razão é o tamanho: [veja como a regra funciona](#1-como-o-fpm-funciona).*

| Quero… | Vá para |
|:---|:---|
| Entender em 5 minutos | [As respostas curtas](#as-respostas-curtas), logo abaixo |
| Ver a minha cidade | [Painel interativo](relatorios/painel/painel_federa.html): baixe o arquivo e abra no navegador. Funciona sem internet |
| Ler a ficha de uma cidade | [Fichas dos municípios](relatorios/fichas/README.md): um PDF de duas páginas para cada um dos 5.571, por Estado |
| Ler o resumo completo | [Relatório executivo](relatorios/executivo/relatorio_executivo.md), também em [Word](relatorios/executivo/relatorio_executivo.docx) |
| Ler o estudo inteiro, com métodos | [Relatório técnico](relatorios/tecnico/relatorio_tecnico_federa.md), também em [PDF](relatorios/tecnico/relatorio_tecnico_federa.pdf) e [Word](relatorios/tecnico/relatorio_tecnico_federa.docx) |
| Conferir os métodos | [Relatórios por fase](#relatórios-por-fase) e [auditoria](#auditoria-e-correções) |
| Usar os dados ou o código | [Como reproduzir](#como-reproduzir) e [guia das tabelas](docs/guia_das_tabelas.md) |

> **Antes de citar.** Nada aqui mostra irregularidade de nenhum município. As tabelas com nomes de cidades descrevem população, contas e indicadores; não medem honestidade nem qualidade da gestão.

**Nesta página:** [Respostas curtas](#as-respostas-curtas) · [Como o FPM funciona](#1-como-o-fpm-funciona) · [Quem recebe](#2-quem-recebe) · [Gasto](#3-quanto-custa-a-cidade-pequena) · [Rankings](#4-o-que-um-ranking-permite-dizer) · [Efeito do dinheiro](#5-o-que-o-dinheiro-a-mais-provoca) · [Outras regras](#6-e-se-a-regra-fosse-outra) · [Fusões](#7-fundir-cidades-economiza) · [Sem resposta](#o-que-o-estudo-não-responde) · [Glossário](#glossário)

## As respostas curtas

| Pergunta | Resposta | Que tipo de resposta é |
|:---|:---|:---|
| As cidades muito pequenas recebem mais FPM? | **Sim.** As de até 5 mil habitantes têm 2,0% da população e 10,1% do fundo | Fato contado nos dados |
| Pobreza, necessidades e custo extra explicam isso? | **Não**, em nenhum de 8 mil conjuntos de pesos testados | Simulação |
| Elas gastam mais por morador? | **Sim:** 85% a mais que cidades parecidas de 20 a 50 mil | Associação: não mede desperdício |
| Com o mesmo gasto, entregam menos? | **Não detectado**, e um dos métodos discorda | Associação |
| O ranking do IPS mostra a ordem real das cidades? | **Não.** Mostra faixas largas | Associação |
| FPM a mais aumenta a receita? | **Sim:** +2,9% para 10% a mais de FPM. Boa parte é a própria soma | Causa e efeito, sob hipóteses |
| E a despesa? | **Provavelmente.** Quanto, depende do modelo | Causa e efeito, provisório |
| Melhora os indicadores sociais? | **Não detectado**, o que não prova que não melhore | Causa e efeito, provisório |
| Outra regra geraria economia? | **Não.** Só muda quem recebe | Simulação |
| Fundir cidades economiza? | **Sem previsão confiável.** O ganho some se os serviços encarecerem perto de 3% | Simulação |

As respostas de causa e efeito valem **só para cidades de cerca de 8,5 a 61 mil habitantes**. Para as menores, não há como testar.

## 1. Como o FPM funciona

O fundo vem do Imposto de Renda e do IPI. A lei divide o total em três partes e, dentro do interior, dá a cada cidade um peso conforme a **faixa de população**.

```mermaid
flowchart LR
    A["Imposto de Renda e IPI"] --> F["FPM<br/>R$ 198 bilhões em 2025"]
    F -->|"86,4%"| I["Cidades do interior"]
    F -->|"10%"| C["Capitais"]
    F -->|"3,6%"| V["Reserva: interior com<br/>mais de 142,6 mil habitantes"]
    I --> E["Cada Estado tem uma fatia fixa"]
    E --> P["Dentro do Estado, vale a<br/>faixa de população"]
```

O peso sobe em degraus, e o primeiro é largo: **até 10.188 habitantes, todas as cidades do interior têm o mesmo peso**. Dentro de um Estado, a prefeitura de mil moradores recebe em geral o mesmo que a de dez mil. Na hora de dividir por morador, a diferença é enorme:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="relatorios/leiame/escuro/r2_como_a_regra_funciona.png">
  <img src="relatorios/leiame/r2_como_a_regra_funciona.png" alt="Seis cidades de São Paulo. Borá, com 932 moradores, Campos Novos Paulista, com 5.003, e Neves Paulista, com 9.953, recebem R$ 16 milhões cada. Por morador, dá R$ 17.146, R$ 3.194 e R$ 1.606. Caçapava, com 100.071, recebe R$ 80 milhões, ou R$ 798 por morador.">
</picture>

São exemplos da regra, não uma crítica a essas cidades. Foram escolhidas por critério fixo: em São Paulo, a mais próxima de cada tamanho entre as que recebem exatamente o valor da regra.

O fundo cresceu bastante nos últimos anos:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="relatorios/leiame/escuro/r4_o_fundo_no_tempo.png">
  <img src="relatorios/leiame/r4_o_fundo_no_tempo.png" alt="Barras do FPM em bilhões de reais de 2025: 121 em 2018, 127 em 2019, 118 em 2020, 145 em 2021, 168 em 2022, 167 em 2023, 186 em 2024 e 198 em 2025.">
</picture>

## 2. Quem recebe

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="relatorios/leiame/escuro/r1_quem_fica_com_o_fundo.png">
  <img src="relatorios/leiame/r1_quem_fica_com_o_fundo.png" alt="Comparação da parte da população com a parte do FPM por faixa. Até 5 mil habitantes: 2,0% da população e 10,1% do FPM. Mais de 500 mil: 30,9% da população e 10,4% do FPM.">
</picture>

- **As pequenas:** são 1.285 cidades de até 5 mil habitantes. Recebem em média R$ 4.636 por morador; as de mais de 500 mil recebem R$ 312. A média do país é R$ 928.
- **O dinheiro não acompanha a pobreza.** A faixa mais pobre é a de 17 a 30,6 mil habitantes, onde 49% vivem com até meio salário mínimo por pessoa. Nas de até 5 mil, são 26%.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="relatorios/leiame/escuro/e1_fpm_e_pobreza.png">
  <img src="relatorios/executivo/figuras/e1_fpm_e_pobreza.png" alt="Duas séries de barras por faixa de população. O FPM por morador cai de R$ 4.636 até 5 mil habitantes para R$ 312 acima de 500 mil. A pobreza sobe de 26% até 49% na faixa de 17 a 30,6 mil e depois cai para 24%.">
</picture>

Todas as cidades de uma vez, uma por ponto:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="relatorios/leiame/escuro/r7_todas_as_cidades.png">
  <img src="relatorios/leiame/r7_todas_as_cidades.png" alt="Gráfico de pontos com todas as cidades. O FPM por morador cai de R$ 19.792 em Serra da Saudade, a menor cidade, para R$ 100 em Guarulhos e R$ 50 em São Paulo. A média do país é R$ 928.">
</picture>

**Depender de repasses é a regra no país.** No município mediano, 88% da receita corrente vem de transferências; a União e o Estado repassam 73% diretamente, e o resto é quase todo Fundeb. As pequenas também dependem dos hospitais vizinhos:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="relatorios/leiame/escuro/r5_dependencia.png">
  <img src="relatorios/leiame/r5_dependencia.png" alt="Duas séries de barras. Repasses são 92% da receita nas cidades de até 5 mil habitantes e 58% nas de mais de 500 mil. Internações em outra cidade são 92% nas de até 5 mil e 8% nas de mais de 500 mil.">
</picture>

## 3. Quanto custa a cidade pequena

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="relatorios/leiame/escuro/e2_porte.png">
  <img src="relatorios/executivo/figuras/e2_porte.png" alt="À esquerda, o gasto por morador para os mesmos resultados: 85% a mais até 5 mil habitantes, 26% a mais de 5 a 10,2 mil, 10% a mais de 10,2 a 20 mil. À direita, a nota dos serviços com o mesmo gasto, com intervalos que incluem o zero nas cidades pequenas.">
</picture>

- **O gasto maior é firme:** 85% nas cidades de até 5 mil habitantes, com intervalo de 80% a 90%.
- **O motivo não se separa com estes dados.** Pode ser custo de ser pequena, gasto que acompanha o FPM maior, necessidades não medidas ou tudo isso.
- **Isso não é prova de desperdício** nem de ineficiência.
- **Os hospitais vizinhos não explicam a diferença,** na conta com fluxos estimados: ela fica entre 87% e 89% quando cada cidade paga pelo que seus moradores usam fora.

## 4. O que um ranking permite dizer

O IPS Brasil dá a cada cidade uma nota de progresso social de 0 a 100. O estudo simulou o acaso dos indicadores e a escolha dos pesos. **O intervalo de uma cidade típica cobre 27% da lista**, cerca de 1.500 posições.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="relatorios/leiame/escuro/f1_top20_intervalos.png">
  <img src="relatorios/fase5/figuras/f1_top20_intervalos.png" alt="As 20 primeiras cidades do IPS e Porto Alegre, com a faixa de posições possíveis. Gavião Peixoto vai de 1º a 12º, Curitiba de 2º a 108º, Alto Alegre de 7º a 765º e Porto Alegre de 66º a 1.328º.">
</picture>

Leia faixas, não posições: o ranking mostra quem está no alto e quem está embaixo, mas quase nunca a ordem exata.

## 5. O que o dinheiro a mais provoca

Os degraus da regra ajudam a responder. A mesma cidade pode cair em partes diferentes do degrau ao longo dos anos, o que permite compará-la com ela mesma.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="relatorios/leiame/escuro/e3_efeito_do_fpm.png">
  <img src="relatorios/executivo/figuras/e3_efeito_do_fpm.png" alt="Efeito de 10% a mais de FPM. Receita: mais 2,9% juntando 2014 a 2022 e mais 2,3% dentro dos períodos. Despesa: de mais 0,8% a mais 2,1%, conforme o modelo. Nota do IPS: mais 0,12 ponto, com intervalo que inclui o zero.">
</picture>

- **Receita:** sobe. O teste acrescenta que não há sinal de a prefeitura passar a cobrar menos imposto.
- **Despesa:** provavelmente sobe, mas **não cite um valor único**. É +2,1% juntando 2014 a 2022, +1,4% dentro de cada período e sem sinal claro só em 2019 a 2022.
- **Nota do IPS:** melhora não detectada. Ganhos pequenos ou lentos continuam possíveis.
- **Escolas:** no Ideb, também não detectado no teste principal.

<details>
<summary><b>Ver o teste das escolas (Ideb), com todos os cuidados</b></summary>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="relatorios/leiame/escuro/r6_ideb.png">
  <img src="relatorios/leiame/r6_ideb.png" alt="Efeito de 10% a mais de FPM no Ideb. No resultado principal, mais 0,026 nos anos iniciais e mais 0,028 nos finais, com intervalos que incluem o zero. Alguns testes extras, como o de 2009 a 2021, ficam acima de zero.">
</picture>

O gráfico mostra seis das especificações rodadas. Cinco dos 16 testes extras dão positivo, sem correção para vários testes: servem para formular hipóteses, não para concluir. Todos estão no [relatório dos novos dados](docs/auditoria/novos_dados/relatorio.md).

</details>

<details>
<summary><b>Por que a resposta é "provisória"</b></summary>

- A comparação prevista no projeto confirma sozinha só a alta da receita. As outras foram acrescentadas depois de ver que ela era imprecisa.
- Um teste simples de validade falhou; versões mais completas, feitas em seguida, passaram.
- Parte da alta da despesa vem da emenda entre 2014-2018 e 2019-2022, quando mudaram o plano de contas e a proteção legal do FPM. Olhando ano a ano, as explicações [continuam sem se separar](docs/auditoria/fechamento/relatorio.md).

</details>

<details>
<summary><b>Um achado à parte: cidades logo acima dos limites</b></summary>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="relatorios/leiame/escuro/f1_acumulo_nos_limites.png">
  <img src="relatorios/fase6/figuras/f1_acumulo_nos_limites.png" alt="Número de cidades conforme a distância ao limite do FPM. Nas contagens e censos, 68 logo abaixo e 266 logo acima. Nas estimativas anuais, 127 e 132.">
</picture>

Quando o IBGE conta a população, sobram cidades logo acima dos limites do FPM. Nas estimativas de 2013 a 2021, quase não. Os dados **não dizem a causa e não autorizam acusar nenhum município**.

</details>

## 6. E se a regra fosse outra?

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="relatorios/leiame/escuro/e4_outras_regras.png">
  <img src="relatorios/executivo/figuras/e4_outras_regras.png" alt="Variação do FPM por faixa em três regras simuladas. As cidades de até 5 mil habitantes perderiam 80%, 77% ou 60%. As de mais de 500 mil ganhariam 197%, 151% ou 146%.">
</picture>

- **Nenhuma nova divisão cria dinheiro:** o que uma cidade ganha, outra perde.
- **Valor igual por habitante não ajuda os mais pobres.** O quinto mais pobre da população perderia 37%.
- **Uma troca brusca doeria.** Na regra de população, pobreza e necessidades, 1.355 cidades perderiam mais de 20% da receita.
- **Uma troca gradual é possível se o fundo crescer.** Com alta de 2% ao ano acima da inflação, 43% da diferença some em dez anos sem ninguém receber menos que hoje em valor real.

## 7. Fundir cidades economiza?

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="relatorios/leiame/escuro/e5_economia.png">
  <img src="relatorios/executivo/figuras/e5_economia.png" alt="À esquerda, a economia anual de fundir as cidades de até 5 mil habitantes: 17,8 bilhões na conta teórica e de 1,4 a 2,3 bilhões nos cenários com receita somada. À direita, o valor de 20 anos passa de mais 26 bilhões a menos 23 bilhões conforme os serviços encarecem.">
</picture>

**Não há previsão confiável.** Nenhuma fusão destas foi observada, e cada número vale só com as suas suposições:

| O que entra na conta | Valor |
|:---|:---|
| Conta no papel, que ignora quase tudo o que mudaria | R$ 17,8 bilhões por ano |
| Cenários em que a receita também se soma | R$ 1,4 a 2,3 bilhões por ano |
| Aumento no custo dos serviços que zera o ganho | 2,2% a 2,9%, conforme a medida |
| Igualar os salários entre as cidades fundidas | R$ 0,2 a 3,6 bilhões por ano, conforme a regra |
| Viagem até a nova sede por transporte público | 50 minutos na cidade mediana, sem contar esperas |
| FPM que iria para outras cidades (não é economia) | R$ 10,8 bilhões por ano |

Os valores não devem ser somados nem subtraídos: anos, cobertura e suposições são diferentes.

## O que o estudo não responde

- **Se o dinheiro das cidades muito pequenas é bem ou mal gasto.** Abaixo de 10.188 habitantes não existe degrau na regra, então não há como estimar o efeito nelas.
- **Quanto do gasto extra é inevitável.**
- **O efeito social de outra regra do FPM.** Nenhuma simulação prevê isso.
- **O que é justo.** Cada cidade deve ter um mínimo garantido, ou cada morador deve valer o mesmo? Dado nenhum decide.

Mais em [limitações que continuam](docs/auditoria/limitacoes_remanescentes.md) e em [bloqueios e limitações](docs/bloqueios_e_limitacoes.md).

## Como o estudo foi feito

```mermaid
flowchart LR
    D["Dados públicos<br/>Tesouro, IBGE, SUS,<br/>TCU, Inep, IPS"] --> B["Base com<br/>5.571 municípios"]
    B --> A["Análises<br/>Fases II a VII"]
    A --> U["Auditoria<br/>independente"]
    U --> K["22 correções"]
    K --> R["Relatórios, painel<br/>e tabelas abertas"]
```

O estudo não partiu da ideia de que cidade pequena é ineficiente nem de que cidade grande é eficiente. As duas hipóteses foram testadas.

### Relatórios por fase

| Fase | Tema | Relatório |
|:---|:---|:---|
| I | Base nacional | [catálogo de fontes](docs/catalogo_fontes.md) |
| II | Divisão do FPM, dependência e cenários | [fase2](relatorios/fase2/relatorio_tecnico_fase2.md) |
| III | Gasto, resultados e eficiência | [fase3](relatorios/fase3/relatorio_tecnico_fase3.md) |
| IV | Serviços usados em outras cidades | [fase4](relatorios/fase4/relatorio_tecnico_fase4.md) |
| V | Cinco rankings, com intervalos | [fase5](relatorios/fase5/relatorio_tecnico_fase5.md) |
| VI | Efeito causal do FPM | [fase6](relatorios/fase6/relatorio_tecnico_fase6.md) |
| VII | Outras regras, fusões e estruturas divididas | [fase7](relatorios/fase7/relatorio_tecnico_fase7.md) |

### Auditoria e correções

O projeto passou por um parecer independente (14 achados), por um contraditório e por 22 correções: **20 validadas, 1 parcial e 1 encerrada por limitação dos dados**. Os erros não foram apagados. [`docs/auditoria/`](docs/auditoria/README.md) guarda o parecer, cada correção, os números antigos e novos, a conferência com as fontes e o que continua em aberto. A versão auditada é o commit `941fca1`.

O roteiro, as hipóteses e as decisões de escopo são de quem mantém o projeto. A coleta, o código, as análises e os textos foram feitos com o apoio do Claude, IA da Anthropic, em dezembro de 2026. O trabalho passou por uma auditoria independente, mas não por revisão de pares.

Parte das referências dos relatórios técnicos foi lida em resumo, não no texto integral. Confira o original antes de citar uma delas. O relatório executivo diz quais foram conferidas na fonte.

## Glossário

| Palavra | O que quer dizer |
|:---|:---|
| **FPM** | Fundo de Participação dos Municípios: impostos federais repartidos entre as prefeituras |
| **IPS** | Índice de Progresso Social: nota de 0 a 100 para saúde, moradia, segurança, educação e outros temas |
| **Ideb** | Nota de 0 a 10 que junta aprendizagem e aprovação nas escolas |
| **Município mediano** | O que fica no meio da lista: metade está acima, metade abaixo |
| **Associação** | Duas coisas andam juntas. Não prova que uma causa a outra |
| **Causa e efeito, sob hipóteses** | Efeito sustentado pelo desenho do estudo, se as hipóteses dele valerem |
| **Provisório** | Há sinal, mas ele muda com o modelo ou depende de análise feita depois de ver os dados |
| **Não detectado** | O teste não achou efeito. Isso não prova que ele seja zero |
| **Intervalo de 95%** | Faixa de valores compatível com os dados. Quanto mais larga, menor a certeza |
| **Simulação** | Conta hipotética. Vale só com as suposições descritas |

## O que há em cada pasta

| Pasta | Conteúdo |
|:---|:---|
| `relatorios/` | Relatório executivo, relatório técnico único, relatórios das Fases II a VII, [fichas dos municípios](relatorios/fichas/README.md), painel e gráficos desta página |
| `processed/` | Tabelas finais, em Parquet e CSV. A principal é `base_municipal_consolidada`, com uma linha por município |
| `code/` | Código em Python, um `run_phaseN.py` por fase, e testes em `code/tests/` |
| `docs/` | Fontes, decisões, limitações, [guia das tabelas](docs/guia_das_tabelas.md) e auditoria |
| `raw/` e `interim/` | Arquivos como vieram da fonte e tabelas intermediárias |
| `manifest/` | Endereço, data de acesso e hash SHA-256 dos arquivos |

## Como reproduzir

<details>
<summary><b>Instalar, conferir e refazer cada fase</b></summary>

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
python3 -I code/run_readme.py           # gráficos desta página
python3 -I code/run_fichas.py           # cerca de um minuto, 5.571 PDFs
```

O registro dos testes e das execuções está em [`docs/auditoria/registro_de_testes.md`](docs/auditoria/registro_de_testes.md). Conferir a integridade dos arquivos: `python3 -I code/gerar_manifesto.py --conferir`.

- **Fase IV:** baixa 1,1 GB de microdados do Censo 2010 e faz cerca de 4,5 mil consultas ao TabNet, o que leva mais de uma hora.
- **Fase I do zero:** recolhe tudo das fontes, incluindo cerca de 4 horas de SICONFI. O passo a passo está no [guia das tabelas](docs/guia_das_tabelas.md).
- **Outra pasta de dados:** defina a variável `FEDERA_ROOT`.

As fontes oficiais podem corrigir dados depois da coleta. Se um número não bater, compare o hash do arquivo com o de `manifest/manifest.jsonl`.

</details>

<details>
<summary><b>O que ficou fora deste repositório, e como obter</b></summary>

Nada foi retirado sem registro: [`manifest/fora_do_repositorio.csv`](manifest/fora_do_repositorio.csv) lista cada arquivo, com tamanho, hash e como obter.

| O que | Por quê | Como obter |
|:---|:---|:---|
| Exportação original do IPS Brasil 2026 e os 57 indicadores por município | O site marca "Todos os direitos reservados". Só os relatórios do IPS têm licença aberta. | `python3 -I code/completar_ips.py` |
| Respostas originais do SICONFI, 2014 a 2025 (425 MB) | Tamanho. As contas de 2019 a 2025 estão completas em `interim/siconfi_dca_<ano>_long.parquet`, e as de 2014 a 2018, já resumidas em `interim/siconfi_dca_<ano>_variaveis`. | `python3 -I code/federa/siconfi_crawl.py --anos 2014-2025` (cerca de 7 horas) |
| Transferências mensais do Tesouro já reunidas (2 arquivos de mais de 100 MB) | O GitHub recusa arquivos desse tamanho | `python3 -I code/run_phase1.py --etapas tesouro`, a partir dos arquivos que estão em `raw/` |
| Cópias em CSV das contas do SICONFI | Repetem os arquivos Parquet | Ler o Parquet |
| Planilhas da MUNIC 2018 e 2021 (IBGE) | Trazem idade, sexo e cor ou raça de prefeitos e secretários, que o estudo não usa | A etapa `fontes` da Fase IV baixa do IBGE |

Ficaram na base a nota geral do IPS, as três dimensões e os 12 componentes, com a fonte citada.

</details>

## Fontes e condições de uso dos dados

| Fonte | O que foi usado | Condição de uso |
|:---|:---|:---|
| Tesouro Nacional | FPM por município, transferências, contas das prefeituras (SICONFI) | ODbL 1.0, segundo o portal Tesouro Transparente |
| IBGE | Censos 2010 e 2022, estimativas de população, PIB dos Municípios, REGIC 2018, MUNIC, malha municipal | Dados do Poder Executivo federal, de uso livre com a fonte citada (Decreto 8.777/2016) |
| Tribunal de Contas da União | Coeficientes do FPM por município, 2014 a 2025 | Publicação oficial, de uso livre com a fonte citada |
| Ministério da Saúde | SIH, SIA, CNES, SIM e Sinasc, em tabelas somadas do TabNet | Idem |
| Inep | Ideb por município, 2005 a 2025; escolas por dono em 2024, lidas pelo IBGE | Idem |
| Ministério do Trabalho | Rais 2024, vínculos públicos sem identificação, só em somas | Idem |
| Banco Central | IPCA (série 433 do SGS) | Idem |
| Instituto IPS Brasil | IPS Brasil 2026 | Relatórios em CC BY 4.0; exportação do site com direitos reservados, por isso fora daqui |

A ODbL pede que bases derivadas dela, quando publicadas, mantenham a mesma licença. Isso vale para as tabelas daqui feitas com dados do Tesouro. Detalhes de cada fonte em [`docs/catalogo_fontes.md`](docs/catalogo_fontes.md).

## O que ainda falta

- Usar a infraestrutura pública nas análises: hospitais, postos e escolas já estão contados por dono em cada cidade ([tabela](processed/infraestrutura/infraestrutura_municipal.csv)), mas não entraram em nenhum modelo
- População de 2023: o IBGE não publicou estimativa para esse ano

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
