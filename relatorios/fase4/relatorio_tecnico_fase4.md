---
title: "Projeto Federa, Fase IV: dependência regional de serviços"
subtitle: "Relatório técnico"
date: "28 de dezembro de 2026"
lang: pt-BR
---

# Resumo

**Em 2024, 36% das internações pagas pelo SUS aconteceram fora da cidade do paciente, e isso não explica o gasto maior das cidades pequenas.**

- **Quem depende.** Nas cidades de até 5 mil habitantes, 92% das internações dos moradores são em outra cidade. Em 2.847 das 5.570 cidades do país, 80% ou mais.
- **Quem atende.** 412 polos recebem 80% das internações de gente de fora. Metade delas vai para 69 cidades.
- **O custo por porte.** A Fase III achou que as cidades de até 5 mil habitantes gastam 85% a mais por habitante que as de 20 a 50 mil. Com as internações reais, quando cada cidade paga pelo que os seus moradores usam fora, a diferença fica entre 87% e 89%.
- **Quem gere o hospital.** 58% das internações de gente de fora são em contratos geridos pelo Estado, e só 25% de todas as internações são em hospitais das prefeituras.

**O que mudou.** A primeira versão desta fase supunha que parcela dos moradores se interna fora, a partir de uma pesquisa do IBGE de 2018. Agora essa parcela vem das internações registradas no SIH/SUS em 2024. A seção 2 mostra onde a estimativa errou.

Tudo aqui é descrição ou associação. Nenhum número é efeito causal.

# 1. Dados

Cada fonte tem o seu ano. Eles não foram misturados numa mesma matriz.

| O que mede | Fonte | Ano | Limite principal |
|:------------------------|:--------------------|:------|:------------------------------------------|
| De onde para onde se interna pelo SUS | Ministério da Saúde, SIH/SUS (TabNet) | 2024 | Só SUS; par de cidades de Estados diferentes não é publicado |
| Alta complexidade sem internação (APAC) | Ministério da Saúde, SIA/SUS (TabNet) | 2024 | Só o valor por cidade de quem mora e de quem atende, sem o par |
| Leitos do SUS por dono do hospital | Ministério da Saúde, CNES (TabNet) | dez/2024 | Cadastro informado pelos gestores |
| Para onde se vai em saúde e ensino superior | IBGE, REGIC | 2018 | Respostas de três informantes por cidade; público e particular juntos |
| Se a cidade faz parto hospitalar pelo SUS e envia internações | IBGE, MUNIC | 2021 (e 2018) | Resposta da prefeitura |
| De onde para onde se trabalha e estuda | IBGE, Censo, microdados da amostra | 2010 | Antigo; é o último com destino aberto ao público |
| Quantos trabalham e estudam fora | IBGE, Censo (SIDRA 10324 e 10329) | 2022 | Não diz o destino |
| Despesas e repasses das prefeituras | Tesouro, DCA | 2019 a 2025, sem 2023 | Só o que passa pela prefeitura |

**Censo 2022.** Os microdados abertos só informam o Estado. Os que trazem áreas menores exigem conta Gov.br e assinatura de termo de responsabilidade [1].

**Internações.** O TabNet só entrega tabelas somadas, então nenhum registro de paciente foi baixado. Ele não oferece a tabela pronta de cidade de residência por cidade do hospital. Ela foi montada em duas etapas: primeiro se descobriu a cidade de cada hospital, depois se pediu, para cada cidade com hospital, a residência dos pacientes. Foram 14,04 milhões de internações, em 3.134 cidades com internação pelo SUS. O total e o número de cada cidade do hospital são iguais aos publicados.

**Entre Estados.** 1,3% das internações foram em outro Estado. O TabNet informa quantas saíram de cada cidade e quantas chegaram a cada cidade, mas não o par. O par foi **estimado** pela proximidade e pelas citações da REGIC, em separado para média e alta complexidade. **Correção depois da auditoria (C06):** a versão anterior dizia respeitar os dois totais, mas perdia 5.395 internações no destino e errava a complexidade. Agora os totais fecham em todas as cidades (`sih_margens`). A matriz publicada não traz esse par: mostra só o total de saídas.

**Fechar os totais não prova que os pares estejam certos.** Os arquivos reduzidos do SIH trazem o par real, e foram somados só para esta conferência:

| Matriz | No par certo (%) | Alta complexidade no par certo (%) | Principal destino certo (%) | Entre Estados certo (%) | Erro no saldo bruto (R$ mi) | Saldo com sinal errado (cidades) |
|:---|---:|---:|---:|---:|---:|---:|
| Versão auditada | 61 | 30 | 39 | 85 | 1.710 | 29 |
| Corrigida (principal) | 63 | 50 | 41 | 87 | 1.082 | 20 |
| REGIC pesa 10 vezes mais | 63 | 50 | 42 | 87 | 1.110 | 20 |
| Só distância | 63 | 53 | 40 | 87 | 1.004 | 23 |
| Distância mais curta (30 km) | 63 | 50 | 39 | 89 | 1.081 | 22 |
| Distância mais longa (150 km) | 61 | 48 | 41 | 87 | 1.058 | 23 |

- **A estimativa acerta o tamanho e erra o endereço.** Só 63% das internações entre Estados caem no par certo, e em 59% das cidades com dez ou mais saídas o principal destino estimado é outro. Entre Estados, sem olhar a cidade, o acerto é de 87%.
- **O que não muda:** os 412 polos são os mesmos com os pares reais, e a diferença de gasto das cidades de até 5 mil fica em 88,6% (com a matriz estimada, 88,7%).
- **O que muda:** o saldo financeiro de cada cidade. Entre a versão auditada e a corrigida, 21 cidades trocam de sinal na conta bruta e 21 na líquida; em 118 a mudança passa de 1% do gasto ou inverte um dos sinais. A lista, com o valor pelos pares reais, está em `sih_mudancas_municipios`. Não use o saldo de uma cidade sem olhar essa tabela.
- **Os totais conferem.** Em alta complexidade, todas as cidades batem com o microdado. Em média, o microdado tem 133.536 registros a mais, que são continuações de internações longas (AIH tipo 5) e que o TabNet não conta. Isso foi verificado em três Estados, com igualdade exata.

**Privacidade.** Na matriz de internações, fluxos com menos de 5 casos aparecem somados por cidade de origem. Os microdados de 2010 foram somados por município e não foram guardados. A matriz publicada só mostra fluxos com 5 ou mais registros na amostra; os menores aparecem somados por cidade de origem.

**A REGIC serve como aproximação?** No ensino superior dá para comparar as respostas dela com pessoas contadas no Censo 2010. Em 74% de 5.017 cidades o principal destino é o mesmo, e 68% dos estudantes estão nos destinos que a REGIC indica, na proporção indicada. É boa para achar o polo e só razoável para medir o tamanho do fluxo. Na saúde, a conferência com as internações reais está na seção 2.

# 2. Saúde: quem depende e quem atende

![Para onde vão os pacientes](figuras/mapa_internacoes_2024.png)

![Internações fora por porte](figuras/internacoes_por_porte.png)

| Faixa (habitantes) | Cidades | Com internação pelo SUS | Internados fora (%) | Fora, alta complexidade (%) | Distância ao principal destino (km) | Dependentes | Polos |
|:--------------------------|-----------:|-----------:|-----------:|-----------:|-----------:|-----------:|-----------:|
| até 5 mil | 1.324 | 184 | 92 | 100 | 36 | 1.176 | 1 |
| 5 a 10,2 mil | 1.190 | 419 | 81 | 100 | 41 | 860 | 1 |
| 10,2 a 20 mil | 1.347 | 949 | 63 | 99 | 50 | 554 | 21 |
| 20 a 50 mil | 1.052 | 939 | 48 | 95 | 60 | 214 | 87 |
| 50 a 100 mil | 338 | 329 | 35 | 83 | 67 | 26 | 114 |
| 100 a 500 mil | 278 | 273 | 29 | 50 | 44 | 17 | 158 |
| mais de 500 mil | 41 | 41 | 8 | 12 | 22 | 0 | 30 |
| Brasil | 5.570 | 3.134 | 36 | 57 | 46 | 2.847 | 412 |

Dependente: 80% ou mais das internações dos moradores em outra cidade. Polo: pelo menos 2 mil internações de gente de fora no ano, que somem 25% ou mais do total da cidade. Distância mediana em linha reta.

**Polos que mais recebem gente de fora.**

| Cidade | Internações de fora (mil) | Parte do total (%) | Cidades de origem | Principal destino de |
|:--------------------------|-----------:|-----------:|-----------:|-----------:|
| Recife/PE | 226 | 67 | 184 | 93 |
| Belo Horizonte/MG | 134 | 46 | 663 | 52 |
| Salvador/BA | 99 | 39 | 413 | 99 |
| Goiânia/GO | 90 | 56 | 245 | 143 |
| Porto Alegre/RS | 76 | 42 | 326 | 36 |
| Fortaleza/CE | 74 | 34 | 181 | 52 |
| Belém/PA | 65 | 45 | 136 | 55 |
| São Luís/MA | 65 | 49 | 214 | 68 |
| Campo Largo/PR | 62 | 86 | 252 | 22 |
| Natal/RN | 62 | 57 | 165 | 95 |
| Curitiba/PR | 61 | 33 | 317 | 20 |
| Vitória/ES | 52 | 79 | 77 | 16 |
| São José do Rio Preto/SP | 46 | 56 | 197 | 36 |
| Ribeirão Preto/SP | 43 | 49 | 186 | 26 |
| João Pessoa/PB | 43 | 46 | 189 | 53 |

**Fora da lista.** São Paulo/SP, Rio de Janeiro/RJ, Brasília/DF também recebem muitos pacientes de fora (126, 70, 55 mil), mas eles são menos de 25% das internações dessas cidades.

**Nem todo polo é cidade grande.** 110 dos 412 têm até 50 mil habitantes. Os que mais recebem são Campina Grande do Sul/PR, Uruaçu/GO, Joaçaba/SC, Pariquera-Açu/SP, Ivaiporã/PR.

**Alta complexidade.** 57% dessas internações são fora da cidade do paciente, contra 36% no total. No atendimento sem internação, metade do valor da quimioterapia e radioterapia está em 25 cidades, e metade da hemodiálise em 76. 53% do valor usado em oncologia é de moradores de cidades que não oferecem o serviço.

**Quem gere e quem é dono.** 58% das internações de gente de fora do município, dentro do mesmo Estado, são em contratos geridos pelo governo estadual e 42% pelo municipal. Quanto ao dono, 41% das internações são em entidades sem fins lucrativos, como santas casas, 27% em hospitais da administração estadual e 25% em hospitais da administração municipal. Isso importa para a conta de custos: grande parte do atendimento regional não é despesa da prefeitura onde o hospital fica.

**Onde a estimativa anterior errou.**

| Medida | Estimativa (REGIC) | Internações reais |
|:------------------------------------------------|---------:|---------:|
| Internados fora: país (%) | 29 (Ipea, 2015 [2]) | 36 |
| Internados fora: cidades sem parto pelo SUS (%) | 95 | 86 |
| Internados fora: com parto, mas enviam pacientes (%) | 43 | 45 |
| Internados fora: com parto e não enviam (%) | 14 | 23 |
| Polos regionais | 213 | 412 (178 em comum) |

O destino que a REGIC cita para baixa e média complexidade é o principal destino real em 67% das cidades. O de alta complexidade, em 49%. A REGIC inclui serviço particular e consultas, então as duas não medem a mesma coisa. Os resultados antigos continuam nas tabelas `dependencia_saude` e `custo_porte_ajustado`, para comparação.

# 3. Estudo e trabalho

![Dependência por porte](figuras/dependencia_por_porte.png)

**Em 2022, 9,3 milhões de pessoas trabalhavam em outra cidade**, 10,5% dos ocupados. No ensino superior, 28% estudavam fora. No básico, 3%; no médio, 7%.

**O trabalho não segue o porte.** Quem mais trabalha fora mora em cidades de 100 a 500 mil habitantes (16%), que são em boa parte periferias metropolitanas. No Censo 2010, os maiores saldos de trabalhadores diários eram de São Paulo/SP, Rio de Janeiro/RJ, Belo Horizonte/MG, Porto Alegre/RS, Recife/PE. Os maiores déficits, de São Gonçalo/RJ, Belford Roxo/RJ, Aparecida de Goiânia/GO, Carapicuíba/SP, Nova Iguaçu/RJ.

**Ensino superior.** Os maiores saldos de estudantes eram de São Paulo/SP, Belo Horizonte/MG, Rio de Janeiro/RJ, Recife/PE, Curitiba/PR. 4.744 cidades enviavam mais universitários do que recebiam.

**Ensino básico: a exceção.** Entre as cidades de até 5 mil habitantes, 47% recebiam mais alunos do que enviavam e 35% faziam o contrário. As pequenas não dependem das vizinhas para a escola básica.

# 4. Exportadoras e importadoras de serviços

Três serviços entram na classificação: internações pelo SUS (2024), ensino superior e trabalho (Censo 2010). Em internações, recebe a cidade que atende pelo menos 2 mil pacientes de fora e mais do que envia; envia a que tem metade ou mais das internações dos moradores em outra cidade. Presta serviços à região a cidade que recebe em pelo menos dois e não envia em nenhum. Depende da região a que envia em pelo menos dois e não recebe em nenhum.

| Faixa (habitantes) | Prestam serviços | Dependem | Situação mista | Total |
|:--------------------------|-----------:|-----------:|-----------:|-----------:|
| até 5 mil | 0 | 1.010 | 314 | 1.324 |
| 5 a 10,2 mil | 0 | 914 | 276 | 1.190 |
| 10,2 a 20 mil | 5 | 946 | 396 | 1.347 |
| 20 a 50 mil | 44 | 523 | 485 | 1.052 |
| 50 a 100 mil | 68 | 88 | 182 | 338 |
| 100 a 500 mil | 108 | 80 | 90 | 278 |
| mais de 500 mil | 29 | 8 | 4 | 41 |

No país, 254 prestam, 3.569 dependem e 1.747 têm situação mista. Na primeira versão, com a REGIC no lugar das internações, eram 221, 3.270 e 2.079. **Depender não é defeito.** Usar o hospital do vizinho pode ser a forma mais barata de atender. Por isso a classificação não entra em nenhuma nota de eficiência.

# 5. Quanto custam os moradores de cada cidade

## 5.1 A conta, sem contar duas vezes

1. O ponto de partida é a despesa que cada prefeitura declarou. Nada é somado a ela.
2. **Remuneração do SUS não é custo.** O repasse que paga procedimentos é receita do hospital e já financia parte da despesa declarada. Somar os dois contaria o mesmo dinheiro duas vezes.
3. A parte da despesa do polo que atendeu gente de fora sai do polo e vai para a cidade onde a pessoa mora. A soma do país não muda, o que foi conferido em todos os cenários. Só R$ 0,1 bilhão, de pacientes de cidades sem contas declaradas, fica à parte.
4. Há duas versões. A **bruta** move toda a despesa hospitalar municipal. A **líquida** move só o que o polo pagou depois de descontar os repasses do SUS para atenção especializada, os do Estado e os de outros municípios.
5. Hospitais estaduais e federais, e contratos pagos direto pelo Estado, não passam pela prefeitura e ficam fora.
6. Consórcios e pagamentos a outras cidades já estão na despesa de quem paga.

**De onde vêm as proporções.** Da matriz de internações de 2024, com cada internação pesada pelo valor médio que o SUS paga por ela: R$ 1.229 na média complexidade e R$ 6.571 na alta. O valor serve só de peso. Onde a prefeitura gere contratos, contam só os hospitais dela.

## 5.2 Resultado

| Cenário | Despesa inteira (R$ bi por ano) | Só recurso próprio (R$ bi por ano) |
|:------------------------------------------|------------:|------------:|
| Hospitais, conta principal | 32,6 | 14,5 |
| Hospitais, toda internação com o mesmo peso | 29,1 | 12,9 |
| Hospitais, com a proporção de todos os hospitais da cidade | 38,0 | 17,6 |
| Hospitais, sem os fluxos entre Estados | 30,9 | 13,5 |
| Escolas de ensino básico | 8,2 | |
| Serviços urbanos usados por trabalhadores de fora | 2,2 | |

É a despesa que muda de cidade, em reais de 2025. As prefeituras gastam R$ 1.094 bilhões por ano. Na primeira versão, a estimativa para hospitais era de 27,8 bilhões. A tabela `sih_custo_nao_residentes` traz o valor por cidade. Ela não serve para cobrar uma cidade de outra: a despesa hospitalar inclui ambulatórios e pronto atendimento, que podem ter outra proporção de gente de fora.

**Os polos bancam os de fora?** 412 polos foram comparados a cidades do mesmo porte, Estado e condição social.

![Polos e gasto](figuras/polos_gasto_internacoes.png)

A diferença no gasto com hospitais é de +62 reais por morador, mas a margem de erro inclui zero (IC de -21 a 145). Já os repasses do SUS e do Estado são R$ 160 maiores (IC de 106 a 214). Sem esses repasses, os polos gastam **menos** em saúde: -104 reais por morador (IC de -168 a -39). **Na média, os dados não mostram que os polos tiram do próprio bolso para atender os vizinhos.** Isso não exclui casos individuais.

**Cuidado com essa comparação.** Os polos também gastam menos em educação: -151 reais por morador (IC de -222 a -80). A educação não tem relação com o hospital, então os polos diferem das outras cidades em mais coisas. O gasto menor em saúde pode vir daí, e não do atendimento regional.

O resultado depende de quem é chamado de polo. Com os 212 polos da pesquisa do IBGE, usados na primeira versão, o gasto hospitalar era R$ 162 maior. Nos 412 de agora, só 14% das internações são em hospitais da administração municipal, contra 40% nas outras cidades.

# 6. A diferença de custo por porte muda?

![Custo por porte](figuras/custo_porte_internacoes.png)

**Muda pouco, e para cima.** Com as internações reais, a diferença fica entre 87% e 89%, conforme o cenário. A da Fase III é de 85% (IC de 80 a 90). A primeira versão, com a suposição, dava de 84% a 91%.

**Por que não cai.** As cidades de até 5 mil habitantes usam mais serviço fora do que prestam. O ajuste soma cerca de R$ 399 por morador ao custo delas, na mediana. Mas as cidades de 20 a 50 mil também internam 48% dos seus moradores fora, e a comparação quase não se altera.

**O tamanho do ajuste também não permitiria outra conclusão.** A cidade mediana de até 5 mil habitantes gasta R$ 8.761 por morador, contra R$ 4.593 na de 20 a 50 mil. Toda a despesa hospitalar municipal do país é de R$ 593 por habitante.

**O que esse resultado não diz.** Ele vale para a despesa das prefeituras. Se o custo dos hospitais estaduais e federais fosse somado por morador, a diferença percentual provavelmente cairia, porque a base ficaria maior para todos. Para cair pela metade, seria preciso somar cerca de R$ 4.593 por morador nos dois grupos, muito acima da despesa hospitalar conhecida.

# 7. Hipóteses

| Hipótese | Situação |
|:---------------------------------------------------|:-------------------------------------------|
| O gasto maior das pequenas vem de atenderem gente de fora | **Sem apoio.** Elas quase não atendem |
| Descontar o uso regional reduz a diferença de custo por porte | **Rejeitada** na despesa municipal: 87% a 89% |
| Os polos gastam mais com hospitais | **Incerta**: sim com os polos da pesquisa do IBGE, sem diferença clara com os das internações reais |
| Os polos pagam pelos vizinhos com dinheiro próprio | **Não confirmada** na média; a comparação tem limites (seção 5) |
| Só capitais e cidades grandes são polos | **Rejeitada**: 110 polos têm até 50 mil habitantes |
| Cidades pequenas dependem das vizinhas em tudo | **Rejeitada** no ensino básico |
| A dependência diminui com o porte | Sustentada em saúde e ensino superior; rejeitada no trabalho |
| A pesquisa do IBGE bastava para estimar quem se interna fora | **Só em parte**: acerta para onde se vai na baixa e média complexidade em 67% das cidades, mas não mede quantos vão |

# 8. Limitações e o que ficou de fora

- **Acesso ao DATASUS.** tabnet.datasus.gov.br abriu em 28/12/2026, depois de liberado. dadosabertos.saude.gov.br e apidadosabertos.saude.gov.br derrubaram a conexão em todas as tentativas, e ftp.datasus.gov.br não funcionava naquele momento. Por isso foram usadas tabelas somadas. Na revisão de 29/12/2026 o FTP abriu, e os registros serviram só para validar a matriz entre Estados.
- **Um ano só.** As internações são de 2024 e foram usadas com despesas de 2019 a 2025.
- **Só o SUS.** Internações particulares e por plano de saúde não aparecem.
- **O par de cidades entre Estados é estimado, e o principal destino erra em mais da metade das cidades com dez ou mais saídas** (seção 1). Tirar esses fluxos da conta quase não muda a diferença de custo por porte (88,6% em vez de 88,7%).
- **APAC sem o par.** Dá para saber quanto cada cidade usa e quanto atende em alta complexidade sem internação, não de onde para onde.
- **O mesmo percentual de gente de fora vale para toda a despesa hospitalar da cidade**, inclusive ambulatórios e pronto atendimento. Onde a prefeitura não gere contrato de internação, usou-se o percentual de todos os hospitais da cidade.
- **Residência é a que o hospital informou.** Quem dá o endereço de um parente na cidade do hospital conta como morador de lá.
- **A despesa hospitalar depende de como a prefeitura classifica.** Quem lança hospital em "atenção básica" ou "administração" aparece com menos.
- **Os destinos de estudo e trabalho são de 2010** e foram usados com despesas de 2019 a 2025.
- **Parto hospitalar pelo SUS é um sinal, não uma medida, de estrutura hospitalar.** 92% das cidades deram a mesma resposta em 2018 e 2021.
- **Escala e FPM continuam sem separação**, como na Fase III. Essa pergunta é da Fase VI.

**O que ainda daria mais precisão.**

| Fonte oficial | O que permitiria |
|:-------------------------------------------|:------------------------------------------------|
| Arquivos completos do SIH e do SIA | Pares entre Estados, APAC de cidade para cidade, vários anos e tipo de doença |
| Censo 2022, acesso controlado | Matriz de trabalho e estudo de 2022 |

# Referências

1. IBGE. [Controle estatístico de confidencialidade dos microdados do Censo 2022](https://ftp.ibge.gov.br/Censos/Censo_Demografico_2022/Microdados_e_Areas_de_Ponderacao/Documentacao/). Notas metodológicas 03/2026.
2. Ipea. [Os caminhos da regionalização da saúde no Brasil](https://repositorio.ipea.gov.br/server/api/core/bitstreams/84f9c294-9b00-4723-ba83-5258a89a15ff/content). Planejamento e Políticas Públicas, 60, 2021, tabela 1.
3. IEPS. [A regionalização da saúde no Brasil](https://ieps.org.br/wp-content/uploads/2022/06/IEPS_Estudo_Institucional_07.pdf). Estudo institucional 7, 2022. Traz 15,3% de internações fora da região de saúde em 2019 e 32,4% nos casos de câncer.
4. Ministério da Saúde, DATASUS. [TabNet](https://tabnet.datasus.gov.br/): SIH/SUS e SIA/SUS, janeiro a dezembro de 2024; CNES, dezembro de 2024.
5. IBGE. [Regiões de Influência das Cidades 2018](https://www.ibge.gov.br/geociencias/cartas-e-mapas/redes-geograficas/15798-regioes-de-influencia-das-cidades.html); MUNIC 2018 e 2021; Censos 2010 e 2022. Tesouro Nacional, SICONFI, Declaração de Contas Anuais.

As referências 2 e 3 foram lidas por leitor de páginas, que resume o texto; os números citados devem ser conferidos no original antes de publicação. Hashes e datas de acesso: `manifest/manifest.jsonl`. Como reproduzir: `python3 -I code/run_phase4.py`.
