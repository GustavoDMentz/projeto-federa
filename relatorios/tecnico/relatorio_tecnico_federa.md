---
title: "Projeto Federa: relatório técnico"
subtitle: "Federalismo fiscal, tamanho, dependência regional e progresso social nos municípios brasileiros"
date: "1º de janeiro de 2027"
lang: pt-BR
---

Este documento reúne as Fases I a VII do projeto num texto só, com os números corrigidos depois da auditoria de 29 e 30 de dezembro de 2026. Nenhuma análise foi refeita: os valores são lidos das tabelas publicadas no repositório. A parte nova é a infraestrutura pública por dono (seção 2.5). O detalhe de cada conta continua nos relatórios de fase.

# Resumo

**As cidades muito pequenas recebem muito mais FPM por morador que as outras. Pobreza, necessidades sociais e o custo extra medido nelas não bastam para explicar esse valor. Os dados não dizem se o dinheiro delas é bem ou mal gasto.**

O FPM é o Fundo de Participação dos Municípios, a parte de impostos federais que a União reparte entre as prefeituras. Em 2025 foram R$ 198 bilhões.

1. **Distribuição.** As 1.285 cidades de até 5 mil habitantes têm 2,0% da população e recebem 10,1% do fundo. A faixa mais pobre do país é outra, a de 17 a 30,6 mil habitantes. (Fato descritivo.)
2. **Gasto.** As de até 5 mil gastam 85% a mais por morador que as de 20 a 50 mil, com resultados e condições sociais parecidos. Escala, dinheiro disponível e necessidade não se separam nestes dados. (Associação.)
3. **Eficiência.** Com o mesmo gasto, resultado menor nas pequenas não foi detectado. Nenhum método permite apontar quais cidades são mais eficientes. (Associação.)
4. **Dependência regional.** 36% das internações do SUS em 2024 foram fora da cidade do paciente, e 92% no caso das cidades de até 5 mil. Isso não explica o gasto maior das pequenas. (Fato descritivo e associação.)
5. **Rankings.** O IPS mostra faixas, não posições. O intervalo de uma cidade típica cobre 27% da lista. (Associação.)
6. **Efeito do FPM a mais.** A receita sobe +2,9% para cada 10% de FPM. A despesa também sobe em quase todos os modelos, mas o tamanho depende do modelo. Melhora social não foi detectada, o que não prova que não exista. Vale para cidades de 8,5 a 61 mil habitantes. (Causal, sob hipóteses, na receita; causal provisório no resto.)
7. **Outras regras.** Mudar a divisão do FPM só muda quem recebe. Fundir cidades pequenas renderia, no melhor dos cenários estudados, uma fração da conta que aparece no papel, e a economia some se os serviços encarecerem de 2,2% a 2,9%. (Simulação condicional.)

Das 46 hipóteses registradas, 25 foram rejeitadas e 7 ficaram sem apoio. A seção 11 traz a lista completa.

**Infraestrutura pública.** Entrou agora, como equipamentos por dono em cada cidade (seção 2.5). Hospital público existe em 2.003 cidades, e em 1.616 delas todos são do município. Postos de saúde são quase sempre municipais, e o ensino médio, quase sempre estadual. (Fato descritivo.)

# Como ler

**Classes de evidência.** Cada conclusão tem uma destas sete:

- **Fato descritivo:** contado nos dados e conferido na fonte.
- **Associação:** duas coisas andam juntas. Não prova causa.
- **Causal, sob hipóteses:** efeito sustentado pelo desenho, se as hipóteses dele valerem.
- **Causal provisório:** há sinal de efeito, mas ele muda com o modelo ou depende de análise feita depois de ver os dados.
- **Simulação condicional:** conta hipotética, válida só com as suposições descritas.
- **Hipótese exploratória:** sugestão a testar com dados novos.
- **Não identificado:** estes dados não respondem.

**"Não detectado" não quer dizer "não existe".** O projeto decidiu, em 30/12/2026, não fixar uma margem abaixo da qual uma diferença seria irrelevante. Por isso nenhum texto daqui declara que um efeito é zero; o intervalo mostra o que ainda é possível.

**Convenções.** IC é intervalo de confiança de 95%, salvo indicação. Valores em reais de 2025, corrigidos pelo IPCA. "p.p." é ponto percentual. "Câmara" e "Legislativo" são a mesma despesa. Números entre colchetes remetem às referências, que trazem uma marca com o que foi lido de cada uma.

**Conteúdo**

1. Perguntas e escopo
2. Dados e métodos
3. Quem recebe o FPM
4. Gasto, resultados e eficiência
5. Dependência regional
6. Rankings
7. O que o FPM a mais provoca
8. Contrafactuais
9. Síntese
10. Análise de sensibilidade
11. Registro de hipóteses
12. Limitações e bloqueios
13. O que está em aberto
14. Como reproduzir

Referências. Anexo A: entregáveis e perguntas do projeto. Anexo B: correções a fazer nos relatórios anteriores.

# 1. Perguntas e escopo

O projeto investiga a relação entre federalismo fiscal, financiamento público, tamanho da população, dependência regional e progresso social nos municípios. Parte de uma regra: não presumir que cidade pequena seja ineficiente, nem que cidade grande seja eficiente, e testar as duas ideias.

São 5.571 municípios, com contas de 2019 a 2025 e, na parte causal, de 2014 a 2022. Ficam fora das contas municipais Brasília e Fernando de Noronha, que não têm declaração de prefeitura, e em parte Boa Esperança do Norte/MT, instalada em 2025.

**O que o estudo não mede:** a qualidade de nenhuma gestão. A distância entre o resultado de uma cidade e o esperado para ela mistura história, localização, ação do Estado e da União, erro de medida e acaso.

# 2. Dados e métodos

## 2.1 Fontes

Todas são públicas. Endereço, data de acesso e hash de cada arquivo estão no manifesto do repositório; a lista comentada, no catálogo de fontes.

| Bloco | Fonte | Anos | Limite principal |
|:-----------------------|:-----------------------------|:----------------|:----------------------------------|
| Contas das prefeituras | Tesouro, Siconfi, Declaração de Contas Anuais (DCA) | 2014 a 2025 | Declaradas pelas prefeituras; até 7,2% das cidades sem contas em 2014 e cerca de 1% ou menos desde 2017 |
| FPM por cidade e mês | Tesouro, Transferências Obrigatórias da União | 1996 a nov/2026 | Valor já sem a retenção do Fundeb |
| População do FPM | IBGE, arquivos enviados ao TCU | 2006 a 2026 | Sem estimativa oficial para 2023 |
| Coeficientes do FPM | TCU, decisões normativas | 2014 a 2025 | Usados para conferir |
| População, renda, pobreza, idade, saneamento | IBGE, Censos 2010 e 2022 | 2010 e 2022 | Pobreza é renda por pessoa de até meio salário mínimo, não a linha do CadÚnico |
| PIB municipal | IBGE | 2019 a 2023 | Setores só até 2021 |
| Progresso social | Instituto IPS Brasil, IPS 2026 [1] | 2010 a 2025 | Mistura anos; edições não comparáveis |
| Internações, alta complexidade, leitos | Ministério da Saúde, SIH, SIA e CNES | 2024 | Só SUS |
| Destinos de saúde, estudo e trabalho | IBGE, Regic 2018, Munic, Censos | 2010 a 2022 | Último destino aberto de trabalho e estudo é de 2010 |
| Ideb, óbitos infantis, pré-natal | Inep; SIM e Sinasc | 2005 a 2025 |  |
| Servidores municipais | Ministério do Trabalho, Rais | 2024 | Boa só para permanentes |
| Unidades de saúde e escolas por dono | Ministério da Saúde, CNES; Inep, Censo Escolar, pelo IBGE | 2024 | Cadastro preenchido pelos gestores; dono não é quem administra |

**O IPS 2026 traz um erro de rótulos.** Na exportação em CSV do site oficial, oito colunas de indicadores estão com o nome trocado. Com os limites publicados pelo instituto [1], o componente de meio ambiente é refeito com R² de 0,891 usando os rótulos do arquivo e de 0,9997 com os corrigidos. A nota geral, as dimensões e os componentes não são afetados.

**Edições do IPS não são comparadas.** O próprio instituto informa que as de 2024, 2025 e 2026 não são estritamente comparáveis [1]. O projeto usa só a de 2026.

## 2.2 Tratamento

- **Preços.** IPCA, média anual, em reais de 2025. Médias de 2019 a 2025 para reduzir oscilação, com o número de anos usados ao lado.
- **População.** A oficial de cada ano. Não há estimativa para 2023, então 2023 fica fora de tudo que é por habitante. Estimativas antigas e Censo 2022 não são diretamente comparáveis.
- **Ausência não vira zero.** Linha de conta ausente fica ausente, salvo em poucos itens indicados no relatório de cada fase.
- **Declarações impossíveis.** Saem as que têm receita ou despesa abaixo de um terço ou acima do triplo da mediana da própria cidade: 91 de 2019 a 2025 e 137 de 2014 a 2018. As listas são publicadas.

## 2.3 Conferência das fontes

Leitores independentes voltaram às fontes depois da auditoria. Na amostra de 82 declarações do Siconfi, 1.086 de 1.086 valores coincidiram. FPM pago e populações coincidiram em todas as cidades comparadas. O coeficiente deduzido do pagamento coincide com o do TCU em 99,2% a 99,9% das cidades, conforme o ano. Isso mostra que o projeto copiou bem, não que as prefeituras declararam certo.

## 2.4 Métodos, por fase

- **II, federalismo fiscal.** Medidas de desigualdade (Gini e Theil), regressões com efeito de Estado, regressão quantílica para a parte fixa do gasto administrativo e cenários que repartem o mesmo total.
- **III, eficiência.** Regressões múltiplas, modelo aditivo, modelo hierárquico por Estado, modelos espaciais (depois de testar se eram necessários), DEA, ordem-m [28] e fronteira estocástica (SFA). Incerteza por reamostragem de regiões.
- **IV, dependência regional.** Matriz de internações de 2024 por cidade de moradia e de hospital. A despesa hospitalar é movida da cidade que atende para a cidade do paciente, com a soma do país preservada.
- **V, rankings.** Cinco ordenações, com 1.000 simulações que variam o acaso dos eventos raros e os pesos do índice.
- **VI, investigação causal.** Três comparações em torno dos degraus do FPM: salto no limite (regressão descontínua [35]), "dentes de serra" (o desvio entre a regra em degraus e uma curva suave) e mesma cidade ao longo do tempo. Só a primeira estava prevista.
- **VII, contrafactuais.** Regras alternativas para o FPM, redução gradual, estruturas compartilhadas, fusões e compensação a polos, com sorteio das suposições.

## 2.5 Infraestrutura pública por dono

*Fatos descritivos. Não entram em nenhum modelo, cenário ou ranking deste relatório.*

**Definição.** Infraestrutura pública, aqui, são os equipamentos que atendem o público, separados pelo dono: município, Estado ou União. A escolha é de quem conduz o projeto, em 1º/01/2027. Entram unidades de saúde, leitos do SUS e escolas. Ruas, água, esgoto e dinheiro investido ficaram fora da definição.

**Fontes, todas de 2024.** Unidades de saúde: Cadastro Nacional de Estabelecimentos de Saúde (CNES), dezembro, com dono pela esfera jurídica [37]. Leitos: a mesma fonte e o mesmo mês, já usados na Fase IV. Escolas: Censo Escolar do Inep, republicado pelo IBGE por município e dono [38].

| Equipamento | Município | Estado ou DF | União | Empresa pública | Consórcio e outros |
|:-------------------------------------|-------------:|-------------:|------------:|-------------:|-------------:|
| Postos e unidades básicas de saúde | 48.631 | 857 | 74 | 6 | 0 |
| Hospitais gerais e especializados | 1.966 | 653 | 79 | 34 | 3 |
| Unidades mistas, hospitais-dia e centros de parto | 528 | 53 | 2 | 2 | 2 |
| Prontos atendimentos e prontos-socorros | 1.586 | 122 | 1 | 1 | 1 |
| Centros de atenção psicossocial (Caps) | 3.417 | 53 | 4 | 0 | 6 |
| Policlínicas, clínicas e consultórios | 8.615 | 614 | 135 | 36 | 178 |
| Exames, laboratórios e bancos de sangue | 1.925 | 392 | 121 | 5 | 19 |
| Saúde indígena | 80 | 0 | 1.097 | 0 | 0 |
| Farmácias, vacinação, academias da saúde e outros | 6.927 | 166 | 8 | 0 | 1 |
| Leitos do SUS | 95.351 | 74.222 | 5.127 | 6.849 | 288 |
| Escolas com creche | 47.898 | 160 | 19 | não há | não há |
| Escolas com pré-escola | 70.343 | 817 | 23 | não há | não há |
| Escolas com anos iniciais do fundamental | 70.306 | 8.600 | 26 | não há | não há |
| Escolas com anos finais do fundamental | 28.940 | 17.966 | 41 | não há | não há |

Uma escola com mais de uma etapa conta em cada uma, então as linhas de escolas não se somam.

- **O atendimento básico é do município.** São dele 98% dos postos e unidades básicas públicos, que existem em 5.566 cidades.
- **Hospital público existe em 2.003 cidades,** onde vivem 72% das pessoas. Em 1.616 delas, todos os hospitais públicos são do município.
- **Parte da rede do SUS não é pública.** Em 1.053 cidades não há hospital público, mas há hospital sem fins lucrativos. No país, os hospitais sem fins lucrativos têm 116.757 leitos do SUS, e os públicos, 181.837.
- **Na escola, o dono muda com a etapa.** O município tem 89% das escolas públicas de anos iniciais e 62% das de anos finais. No ensino médio, o Estado tem 96% das matrículas públicas.
- **Os anos finais variam de cidade para cidade.** A rede pública é só do município em 1.724 cidades, só do Estado em 1.674 e dos dois em 2.172. Isso muda o que cada prefeitura precisa pagar, e a comparação de gasto por morador não separa esse efeito.

| Faixa (habitantes) | Hospital do município (% das cidades) | Hospital do Estado (% das cidades) | Só hospital sem fins lucrativos (% das cidades) | Nem público nem sem fins lucrativos (% das cidades) | Unidades básicas por 10 mil hab. | Leitos públicos do SUS por 10 mil hab. | Escolas públicas de anos finais que são do município (%) |
|:-----------------|------------:|-----------:|-------------:|------------:|-----------:|------------:|-------------:|
| até 5 mil | 9 | 0 | 5 | 87 | 6,6 | 5,6 | 46 |
| 5 a 10,2 mil | 22 | 1 | 12 | 65 | 5,4 | 7,9 | 56 |
| 10,2 a 17 mil | 39 | 2 | 22 | 37 | 5,0 | 9,1 | 66 |
| 17 a 30,6 mil | 46 | 6 | 28 | 20 | 4,4 | 9,0 | 73 |
| 30,6 a 50,9 mil | 50 | 11 | 33 | 8 | 3,5 | 8,1 | 73 |
| 50,9 a 101,9 mil | 40 | 18 | 42 | 4 | 2,7 | 6,1 | 71 |
| 101,9 a 156,2 mil | 45 | 31 | 32 | 4 | 2,0 | 5,9 | 61 |
| 156,2 a 500 mil | 58 | 54 | 16 | 1 | 1,3 | 7,8 | 49 |
| mais de 500 mil | 88 | 85 | 2 | 0 | 0,7 | 10,7 | 44 |

"Hospital" nesta tabela é geral ou especializado. Uma cidade pode ter hospital do município e do Estado ao mesmo tempo. O número de unidades por morador é maior nas cidades pequenas porque quase toda cidade tem ao menos uma; ele não mede tamanho, equipe nem qualidade.

**Cuidados ao usar**

- **Dono não é quem administra.** Vale o dono que consta no cadastro, que não diz quem paga a conta. Alguns hospitais municipais ou estaduais estão registrados em nome da entidade privada que os administra e, por isso, aparecem aqui como sem fins lucrativos.
- **Empresa pública fica em coluna própria,** porque a fonte não diz de qual governo ela é. Quase todas são da União: no cadastro de dezembro de 2026, 41 de 43 hospitais ativos desse tipo são da Ebserh, do Grupo Hospitalar Conceição ou do Hospital de Clínicas de Porto Alegre [39]. Quem ler só a coluna da União verá menos hospitais federais do que existem.
- **Nem todo hospital da União atende pelo SUS.** Há hospitais militares entre eles. Em 23 das 35 cidades com hospital da União, ele não tem leito do SUS registrado. Por isso a tabela traz também os leitos do SUS.
- **O zero é o do cadastro.** São Luiz do Anauá/RR e Israelândia/GO aparecem sem nenhum posto ou unidade básica em dezembro de 2024. Pode ser falha de registro; o valor da fonte foi mantido e a dúvida, anotada.
- **Distrito Federal.** Não tem prefeitura. Tudo o que é do governo local está na coluna do Estado.
- **Sem dados:** Boa Esperança do Norte/MT, instalada em 2025, fica vazia, não zerada.
- **Escolas de ensino médio por dono** não saem na fonte aberta, só o total. Por isso o dono, nessa etapa, é mostrado pelas matrículas.

**O que foi considerado e ficou fora**

| Tipo | Por que não entrou |
|:-------------------------------------|:-----------------------------------------------------------------|
| Ambulâncias, unidades móveis e atendimento em casa | Não são lugar fixo. Estão na tabela detalhada, fora da contagem |
| Centrais de gestão, regulação, vigilância e depósitos | São administração, não atendimento. Também estão na tabela detalhada |
| Assistência social (Cras e Creas) | A Munic 2023, do IBGE, traz a quantidade por cidade, mas não o dono |
| Bibliotecas, museus, teatros, ginásios | A Munic 2021 só conta os de responsabilidade da prefeitura; faltam os do Estado e da União |
| Delegacias | A Munic 2023 diz se existem, não quantas são |
| Universidades e institutos federais | A tabela aberta do IBGE não traz instituições por dono. A escola de ensino básico dos institutos entra pelo Censo Escolar |
| Total de escolas, sem repetir etapa | Está no arquivo original do Inep, cujo endereço não abre no ambiente usado |

A tabela por município tem 5.571 linhas e vem com dicionário, lacunas e conferência. As somas dos municípios batem com os totais nacionais das fontes em todas as 81 colunas conferidas.

# 3. Quem recebe o FPM

*Fase II. Fatos descritivos e simulações condicionais.*

## 3.1 A regra

O total se divide em 10% para as capitais, 86,4% para o interior e 3,6% para uma reserva de cidades maiores do interior [2, 3]. No interior, cada Estado tem uma participação fixa, e a cota de cada cidade depende do coeficiente da sua faixa de população, de 0,6 a 4,0 [3, 6].

**O piso é o que mais pesa.** Todas as cidades do interior com até 10.188 habitantes têm o mesmo coeficiente, 0,6. Dentro de um Estado, a de mil moradores recebe em geral o mesmo que a de dez mil.

**Duas proteções mudam o valor pago.** A Lei Complementar 165/2019 manteve, a partir daquele ano, o coeficiente de 2018 para quem perdesse faixa até o novo Censo. A Lei Complementar 198/2023 faz a perda do Censo 2022 ser gradual: o redutor sobe 10 pontos por ano e a regra vale inteira no décimo ano [4, 5]. Com isso, 596 cidades receberam acima da sua faixa em 2025, num total de R$ 3,1 bilhões, contando proteções e decisões judiciais.

## 3.2 O que as sete perguntas da fase mostram

| Faixa (habitantes) | Cidades | População (%) | FPM (%) | FPM por hab. (R\$) | Receita corrente por hab. (R\$) | Até meio salário mínimo (%) | Transf. na receita (%) | Adm. e Câmara por hab. (R\$) | Não pagam adm. e Câmara (%) |
|:-----------------|--------:|---------:|-------:|---------:|-----------:|----------:|-----------:|-----------:|-----------:|
| até 5 mil | 1.285 | 2,0 | 10,1 | 3.719 | 10.173 | 26 | 92 | 1.675 | 99 |
| 5 a 10,2 mil | 1.207 | 4,1 | 9,9 | 1.832 | 6.494 | 34 | 89 | 976 | 93 |
| 10,2 a 17 mil | 1.003 | 6,1 | 12,4 | 1.516 | 5.626 | 44 | 89 | 744 | 86 |
| 17 a 30,6 mil | 909 | 9,5 | 15,8 | 1.243 | 5.221 | 49 | 88 | 674 | 79 |
| 30,6 a 50,9 mil | 498 | 9,0 | 11,7 | 980 | 4.953 | 39 | 83 | 596 | 61 |
| 50,9 a 101,9 mil | 335 | 11,2 | 11,3 | 759 | 4.948 | 30 | 77 | 564 | 45 |
| 101,9 a 156,2 mil | 131 | 7,6 | 6,4 | 610 | 4.788 | 25 | 70 | 536 | 24 |
| 156,2 a 500 mil | 154 | 19,6 | 12,0 | 474 | 5.045 | 24 | 66 | 532 | 15 |
| mais de 500 mil | 48 | 30,9 | 10,4 | 213 | 5.289 | 24 | 58 | 472 | 4 |

Valores do município mediano da faixa, em reais de 2025, média de 2019 a 2025 sem 2023. As colunas de população e FPM são de 2025.

![FPM, receita e pobreza por faixa de população](figuras/fase2_f1_fpm_receita_pobreza.png)

1. **FPM por habitante.** O Gini ficou entre 0,429 e 0,435 em todos os anos. A faixa de população responde por cerca de 81% da desigualdade medida pelo índice de Theil.
2. **Capacidade fiscal.** A menor arrecadação própria por morador está entre 10 e 30 mil habitantes, não nas menores. Com PIB, renda, urbanização, densidade e Estado iguais, dobrar a população se associa a 7% a mais de receita própria por habitante. Até 10.188 habitantes, essa associação não aparece (elasticidade de −0,02 (−0,06 a +0,03)).
3. **Degraus.** Um habitante a mais no limite de 10.188 eleva o coeficiente de 0,6 para 0,8. Em 2025, o salto pago foi de cerca de 9%, abaixo dos 17% da regra, por causa das proteções.
4. **Dependência.** No município mediano, 88% da receita corrente vem de transferências de todas as origens. União e Estado repassam 73% diretamente; o resto é quase todo Fundeb.
5. **Concentração.** As cidades de mais de 500 mil habitantes têm 30,9% da população, 10,4% do FPM e 52,2% da receita própria.
6. **Custo fixo.** A parte fixa de administração e Câmara é estimada em R$ 3,7 milhões por ano na cidade típica de até 20 mil habitantes e em R$ 2,8 milhões entre as 10% mais enxutas. Somada nas de até 5 mil, equivale a 23% a 30% dos R$ 16,1 bilhões que elas recebem acima do valor por morador do país. Esse custo não está provado como inevitável: com a receita no modelo, o gasto administrativo acompanha o dinheiro disponível (elasticidade de 0,91).
7. **Arrecadação e despesa.** Em 81% das cidades a receita própria não paga administração e Câmara. Na mesma cidade, 10% a mais de transferências se associa a 4,6% a mais de despesa, e 10% a mais de receita própria, a 0,8%.

**O Estado pode pesar mais que o degrau.** Como a participação de cada Estado é fixa, uma cidade de coeficiente 0,6 recebeu em 2025 R$ 6,1 milhões em Roraima e R$ 18,2 milhões em Alagoas.

![FPM de uma cidade com coeficiente 0,6, por Estado](figuras/fase2_f8_cota_por_estado.png)

## 3.3 Cenários de distribuição da Fase II

Todos repartem os mesmos R$ 198,04 bilhões. Os cenários da Fase VII, mais completos, estão na seção 8.

| Cenário (Fase II) | Ganham | Perdem | FPM que muda de mãos (%) | Perdem mais de 20% da receita | FPM por hab. no quinto mais pobre (R\$) |
|:-------------------------------------|----------:|----------:|--------------:|---------------:|---------------:|
| Atual (2025) | 0 | 0 | 0,0 | 0 | 1.464 |
| 1. Regra atual sem proteções nem decisões judiciais | 4.946 | 610 | 1,5 | 0 | 1.456 |
| 2. Regra atual sem degraus (coeficiente contínuo) | 3.721 | 1.849 | 1,9 | 0 | 1.454 |
| 3. Mesma cota em todos os Estados | 2.685 | 2.885 | 4,2 | 0 | 1.437 |
| 4. Valor igual por habitante | 486 | 5.084 | 30,8 | 1.596 | 928 |
| 5. População e pobreza | 1.090 | 4.479 | 29,7 | 1.513 | 1.709 |
| 6. Parte fixa por município + por habitante | 452 | 5.118 | 26,8 | 1.048 | 991 |
| 7. Completar a capacidade fiscal | 1.716 | 3.843 | 39,8 | 1.694 | 2.199 |

- **Tirar os degraus quase não altera a diferença entre portes.** Os degraus criam tratamento desigual entre vizinhas, mas não são a origem da vantagem das menores.
- **Dividir por habitante não favorece os mais pobres.** O valor no quinto mais pobre da população cairia de R$ 1.464 para R$ 928 por morador.

# 4. Gasto, resultados e eficiência

*Fase III. Tudo aqui é associação.*

Foram usadas três medidas de resultado, de 0 a 100: o IPS publicado; o IPS sem dez indicadores que já contêm o gasto ou os controles; e um índice de dez indicadores de serviços municipais (saúde básica, ensino fundamental, água, esgoto e lixo).

## 4.1 Gastar mais se associa a resultado melhor?

| O que entra no modelo | IPS publicado | IPS sem sobreposição | Serviços municipais |
|:--------------------------------|-----------------------:|-----------------------:|-----------------------:|
| Só o gasto | +0,23 (+0,16 a +0,30) | +0,27 (+0,18 a +0,35) | +0,31 (+0,17 a +0,44) |
| + população | +0,44 (+0,35 a +0,54) | +0,37 (+0,26 a +0,49) | +0,71 (+0,53 a +0,88) |
| + condições atuais e Estado | +0,15 (+0,12 a +0,19) | +0,03 (−0,01 a +0,07) | +0,05 (−0,02 a +0,11) |
| + condições de 2010 (principal) | +0,13 (+0,10 a +0,17) | +0,01 (−0,02 a +0,04) | +0,01 (−0,03 a +0,06) |
| Só condições de 2010 e Estado | +0,11 (+0,08 a +0,14) | −0,03 (−0,06 a +0,01) | +0,01 (−0,03 a +0,06) |

Pontos associados a 10% a mais de gasto por habitante, com IC de 95%. 5.563 cidades.

- **O que mais pesa são as condições sociais.** Só o gasto explica 4% da variação do IPS; o modelo principal, 75%.
- **A associação do IPS publicado vem de dois indicadores de emprego com ensino superior.** Eles contam também os servidores das prefeituras, cuja folha é gasto. Sem eles, a associação deixa de se distinguir de zero.
- **Modelo aditivo.** Com curvas no lugar de retas, ele explica 77% da variação do IPS e 80% da dos serviços municipais.
- **Diferenças entre Estados.** Sem controles, 53% da variação do IPS está entre Estados; com controles, 20%.
- **Vizinhança.** Os resíduos são parecidos entre vizinhas (I de Moran de 0,15 no IPS), então o modelo espacial se justifica. Com ele, a associação no IPS sem sobreposição passa a se distinguir de zero, mas é pequena: +0,03 ponto para 10% a mais de gasto.

## 4.2 Os retornos diminuem?

**Só nos serviços municipais, com evidência moderada.** No terço das cidades que menos gasta, cada R$ 1.000 a mais por habitante se associa a +0,53 (+0,21 a +0,85) ponto. No terço que mais gasta, a −0,01 (−0,08 a +0,05). O padrão se repete nos quatro grupos de porte, mas em nenhum deles isoladamente passa do nível de 5%. No IPS publicado não há sinal claro de retorno decrescente.

![Retorno do gasto no modelo aditivo](figuras/fase3_f3_retorno_do_gasto.png)

## 4.3 As pequenas são menos eficientes?

**Os dados não respondem.** Mostram duas coisas: elas gastam mais por morador, e com o mesmo gasto não se detecta resultado menor.

| Faixa (habitantes) | Cidades | Gasto a mais por hab. (%) | Serviços, mesmo gasto (pontos) | IPS sem sobreposição, mesmo gasto (pontos) |
|:-------------------|----------:|----------------------:|-------------------------:|--------------------------:|
| até 5 mil | 1.322 | +85 (+80 a +90) | +0,39 (−0,19 a +0,96) | +1,12 (+0,74 a +1,50) |
| 5 a 10,2 mil | 1.189 | +26 (+23 a +30) | +0,28 (−0,20 a +0,76) | +0,48 (+0,21 a +0,75) |
| 10,2 a 20 mil | 1.345 | +10 (+8 a +13) | +0,15 (−0,20 a +0,49) | +0,03 (−0,19 a +0,24) |
| 20 a 50 mil | 1.051 | referência | referência | referência |
| 50 a 100 mil | 338 | −4 (−7 a 0) | −0,73 (−1,16 a −0,29) | −0,38 (−0,68 a −0,09) |
| 100 a 500 mil | 278 | −6 (−10 a −1) | −1,30 (−1,87 a −0,73) | −0,76 (−1,12 a −0,39) |
| mais de 500 mil | 40 | +2 (−9 a +14) | −2,34 (−3,35 a −1,33) | −1,67 (−2,43 a −0,92) |

Diferença em relação às cidades de 20 a 50 mil habitantes, com condições sociais e Estado iguais. "Mesmo gasto" exige cuidado: só 31% das cidades de até 5 mil gastam dentro do usual entre as de 20 a 50 mil.

![Custo e resultado por porte](figuras/fase3_f1_porte_custo_e_resultado.png)

- **O gasto extra está em todas as áreas** nas de até 5 mil: +168% em administração e Legislativo, +71% em saúde e +52% em educação.
- **A vantagem das pequenas no IPS depende em parte de eventos raros.** Cidade pequena tem muitos anos sem homicídio, e a violência pode ser menos notificada. Sem esses indicadores, a vantagem no IPS publicado praticamente some.

**Por que os 85% não podem ser divididos em causas.** Incluir receita, FPM ou população no modelo faz a diferença quase desaparecer. Essa queda não é parcela explicada:

| Modelo | Diferença até 5 mil (%) | Como ler |
|:-------------------------------|-----------------------:|:------------------------------------------------|
| Principal | +84,8 (+79,9 a +89,7) | Associação ajustada por resultados, condições sociais e Estado |
| Sem os resultados sociais | +84,7 (+79,9 a +89,7) | Associação |
| Só Estado | +87,2 (+82,4 a +92,1) | Associação |
| Gasto sem previdência e encargos | +91,6 (+86,2 a +97,1) | Associação |
| + log dos tributos próprios por habitante | +92,2 (+87,7 a +96,7) | Controle por dinheiro que não vem do FPM |
| + log da população | +2,7 (−6,9 a +13,4) | Repete o tamanho: a faixa e a população medem a mesma coisa |
| + log do FPM por habitante | +11,3 (+2,6 a +20,6) | Repete o tamanho: abaixo de 10.188 habitantes o FPM é um valor fixo dividido pela população |
| + log da receita corrente por habitante | +2,1 (+1,0 a +3,3) | Repete o gasto: a prefeitura gasta quase tudo o que arrecada |

- Até 10.188 habitantes, o FPM por morador é um valor fixo dividido pela população. Nas cidades de até 5 mil, população e Estado explicam 98% dele.
- Quase não há com quem comparar: só 0,2% das pequenas recebem tão pouco FPM por morador quanto 95% das cidades de referência.
- **Uma simulação mostra o limite.** Num mundo em que não há custo extra nenhum, o modelo com receita devolve 0,1%. Num mundo em que todo o custo extra é inevitável, devolve 5,0%. Quem só vê o valor baixo não sabe em qual dos dois está.

Um estudo com dados de 1991 já encontrava ineficiência de escala nas cidades pequenas do Nordeste e do Sudeste [16]. Ele também não separa escala de dinheiro disponível.

## 4.4 Fronteiras de eficiência

**Desempenho relativo não é eficiência técnica.** O desvio de uma regressão mistura acaso, variáveis que faltam e eficiência. A SFA tenta separar o acaso, mas depende da forma suposta; o DEA trata toda distância como ineficiência.

| Faixa (habitantes) | DEA: gasto | DEA: resultado | Ordem-m | SFA: resultado | SFA: custo |
|:-------------------------|--------------:|----------------:|--------------:|-----------------:|----------------:|
| até 5 mil | 41,1 | 89,4 | 95,0 | 96,2 | 87,4 |
| 5 a 10,2 mil | 53,3 | 89,5 | 94,5 | 96,4 | 90,4 |
| 10,2 a 20 mil | 58,2 | 89,3 | 94,2 | 96,4 | 88,6 |
| 20 a 50 mil | 64,2 | 90,3 | 94,9 | 96,5 | 86,1 |
| 50 a 100 mil | 67,9 | 92,4 | 96,3 | 96,4 | 82,7 |
| 100 a 500 mil | 71,2 | 94,3 | 97,3 | 96,5 | 82,4 |
| mais de 500 mil | 71,7 | 95,2 | 97,9 | 96,4 | 89,5 |

Eficiência média da faixa; 100 é a fronteira.

- **Pelo DEA de gasto,** às cidades de até 5 mil bastariam 41% do que gastam, contra 64% nas de 20 a 50 mil. O método não desconta porte nem condições sociais.
- **Pela SFA de resultado,** a diferença entre portes é de décimos de ponto. Pela de custo, descontado o porte, as pequenas ficam ligeiramente acima da referência.
- **Os métodos discordam.** A correlação entre DEA e SFA de resultado é de 0,41.
- **As posições individuais não se sustentam.** Na SFA, o intervalo típico cobre 84 dos 100 percentis, e nenhuma cidade está no quinto superior com 95% de segurança. No DEA parecem estáveis porque ele ignora o acaso dos indicadores.

![Concordância entre métodos](figuras/fase3_f4_concordancia.png)

# 5. Dependência regional

*Fase IV. Fatos descritivos; associação na diferença de gasto.*

## 5.1 Internações

| Faixa (habitantes) | Cidades | Internados fora (%) | Fora, alta complexidade (%) | Distância típica (km) | Dependentes | Polos | Prestam serviços à região | Dependem da região |
|:-----------------|---------:|-----------:|------------:|----------:|------------:|--------:|-----------:|-----------:|
| até 5 mil | 1.324 | 92 | 100 | 36 | 1.176 | 1 | 0 | 1.010 |
| 5 a 10,2 mil | 1.190 | 81 | 100 | 41 | 860 | 1 | 0 | 914 |
| 10,2 a 20 mil | 1.347 | 63 | 99 | 50 | 554 | 21 | 5 | 946 |
| 20 a 50 mil | 1.052 | 48 | 95 | 60 | 214 | 87 | 44 | 523 |
| 50 a 100 mil | 338 | 35 | 83 | 67 | 26 | 114 | 68 | 88 |
| 100 a 500 mil | 278 | 29 | 50 | 44 | 17 | 158 | 108 | 80 |
| mais de 500 mil | 41 | 8 | 12 | 22 | 0 | 30 | 29 | 8 |
| Brasil | 5.570 | 36 | 57 | 46 | 2.847 | 412 | 254 | 3.569 |

Dependente: 80% ou mais das internações dos moradores em outra cidade. Polo: pelo menos 2 mil internações de gente de fora no ano, que somem 25% ou mais do total. "Presta" e "depende" juntam internações, ensino superior e trabalho; as demais têm situação mista.

![Internações fora da cidade, por município](figuras/fase4_mapa_internacoes_2024.png)

- **São 14,04 milhões de internações pelo SUS em 2024.** Metade das que envolvem gente de fora está em 69 cidades. Recife, Belo Horizonte, Salvador e Goiânia são os polos que mais recebem. São Paulo também recebe muita gente (126 mil internações), mas isso é menos de 25% do total dela.
- **Nem todo polo é cidade grande:** 110 dos 412 têm até 50 mil habitantes.
- **A alta complexidade é mais concentrada.** 57% dessas internações são fora da cidade, contra 34% das de média complexidade. Metade do valor da quimioterapia e da radioterapia sem internação está em 25 cidades.
- **A prefeitura raramente é a dona do hospital.** 25% das internações são em hospitais municipais, 27% em estaduais e 41% em entidades sem fins lucrativos.

**Comparação com outros estudos.** O Ipea registrou 29,3% de internações fora do município em 2015 [17]. Esse número é só de média complexidade, então o par correto em 2024 é o de média complexidade acima, não o total de 36%. O Ieps mediu saídas da região de saúde, um recorte maior: de 11,3% em 1999 para 15,3% em 2019 [18].

**O par entre Estados é estimado.** O TabNet não publica de onde para onde vão as internações entre Estados, que são 1,3% do total. A estimativa fecha com todos os totais, mas acerta o par de cidades em só 63% dos casos. Os resultados nacionais não dependem disso; o saldo de uma cidade específica depende.

## 5.2 Estudo e trabalho

- **Trabalho.** Em 2022, 10,5% dos ocupados trabalhavam em outra cidade. Quem mais trabalha fora mora em cidades de 100 a 500 mil habitantes, em boa parte periferias metropolitanas.
- **Ensino superior.** 28% dos universitários do país estudavam em outra cidade em 2022, e 82% dos que moravam em cidades de até 5 mil.
- **Ensino básico é a exceção.** As pequenas não dependem das vizinhas para a escola básica: 4% dos alunos das de até 5 mil estudavam fora.

**Depender não é defeito.** Usar o hospital da vizinha pode ser a forma mais barata de atender. Por isso a classificação não entra em nenhuma nota de eficiência.

## 5.3 Quanto custam os moradores de cada cidade

A conta parte da despesa declarada e move do polo para a cidade do paciente a parte que atendeu gente de fora. **O que o SUS paga pela internação não é o custo dela** e serve só de peso. Somar esse repasse à despesa contaria o mesmo dinheiro duas vezes.

- **Quanto se move:** R$ 32,6 bilhões por ano com a despesa hospitalar inteira, ou R$ 14,5 bilhões descontando os repasses. As prefeituras gastam R$ 1.094 bilhões por ano.
- **A diferença de gasto por porte resiste.** As cidades de até 5 mil passam de 85% (80 a 90) para 89% (84 a 94) a mais. Elas usam mais serviço fora do que prestam, e as de 20 a 50 mil também.
- **Os polos não aparecem bancando os vizinhos, na média.** Sem os repasses, gastam −104 (−168 a −39) reais por morador em saúde, em relação a cidades parecidas. Mas gastam menos também em educação, o que indica que diferem das outras em mais coisas.

Hospitais estaduais e federais não passam pela prefeitura e ficam fora de toda a conta.

# 6. Rankings

*Fase V. Associação. O intervalo junta o acaso dos indicadores e a escolha dos pesos; não é margem de erro oficial do IPS.*

## 6.1 Quanto confiar

| Ranking | Cidades | Cobertura (%) | Intervalo típico (% da lista) | Seguem no quinto superior ao simular (%) | Quinto superior com segurança (%) | Sem posição definida (%) |
|:------------------------------|----------:|-----------:|-------------:|--------------:|-------------:|-----------:|
| 1. IPS original | 5.570 | 99,98 | 27 | 85 | 9 | 36 |
| 2. Capacidade fiscal | 5.569 | 99,96 | 13 | 96 | 16 | 20 |
| 3. Ajustado pela capacidade fiscal | 5.568 | 99,95 | 27 | 86 | 9 | 38 |
| 3b. O mesmo, com condições sociais | 5.563 | 99,86 | 45 | 74 | 4 | 61 |
| 4. Eficiência, DEA | 5.563 | 99,86 | 29 | 79 | 10 | 44 |
| 4. Eficiência, SFA | 5.563 | 99,86 | 84 | 38 | 0 | 96 |
| 4. Eficiência, os dois juntos | 5.563 | 99,86 | 80 | 44 | 0 | 96 |
| 5. Ajustado pelo uso regional | 5.568 | 99,95 | 28 | 87 | 9 | 38 |

- **Dá para dizer quem está no alto e quem está embaixo,** quase nunca a posição exata. No IPS, 36% das cidades não têm nem o lado da lista definido.
- **O ranking de eficiência não serve para apontar cidades.** Em 96% delas a posição não fica definida.
- **Alto na capacidade fiscal não quer dizer rico.** 65% das cidades de até 5 mil estão no quinto superior, por causa do FPM. Só com tributos próprios, é outro ranking (correlação de 0,34).

Os rankings completos, nacionais e estaduais, estão nas tabelas `ranking_1` a `ranking_5` do repositório.

![Confiança por ranking](figuras/fase5_f3_confianca_por_ranking.png)

## 6.2 As 20 primeiras do IPS

| Cidade | Habitantes | IPS | Onde pode estar (95%) | Sem os 10 sobrepostos | Capacidade fiscal | Ajustado pela capacidade (3) | Pelo uso regional (5) | Com condições sociais (3b) |
|:--------------------|----------:|------:|--------------:|-----------:|-----------:|-----------:|---------:|----------:|
| Gavião Peixoto/SP | 4.702 | 1º | 1º a 12º | 61º | 90º | 13º | 13º | 5º |
| Jundiaí/SP | 443.221 | 2º | 1º a 65º | 50º | 1.536º | 6º | 4º | 124º |
| Osvaldo Cruz/SP | 31.272 | 3º | 2º a 60º | 5º | 4.894º | 1º | 1º | 35º |
| Pompéia/SP | 20.196 | 3º | 1º a 36º | 35º | 1.583º | 5º | 6º | 9º |
| Fernando de Noronha/PE | 3.167 | 5º | 10º a 320º | 46º | s/d | s/d | s/d | s/d |
| Curitiba/PR | 1.773.718 | 6º | 2º a 108º | 210º | 2.656º | 3º | 2º | 860º |
| Nova Lima/MG | 111.697 | 7º | 2º a 92º | 322º | 264º | 60º | 58º | 77º |
| Cornélio Procópio/PR | 45.206 | 8º | 3º a 57º | 184º | 4.429º | 2º | 3º | 27º |
| Gabriel Monteiro/SP | 2.763 | 8º | 3º a 219º | 2º | 563º | 45º | 43º | 171º |
| Luzerna/SC | 5.794 | 10º | 1º a 91º | 48º | 1.376º | 16º | 14º | 56º |
| Itupeva/SP | 70.616 | 11º | 4º a 54º | 160º | 1.146º | 21º | 21º | 36º |
| Rafard/SP | 8.965 | 11º | 3º a 110º | 12º | 2.181º | 11º | 11º | 64º |
| Presidente Lucena/RS | 3.077 | 13º | 3º a 219º | 1º | 558º | 50º | 46º | 325º |
| Adamantina/SP | 34.687 | 14º | 4º a 45º | 41º | 2.864º | 8º | 5º | 121º |
| Maringá/PR | 409.657 | 15º | 2º a 122º | 52º | 3.072º | 9º | 7º | 312º |
| Alto Alegre/RS | 1.800 | 16º | 7º a 765º | 37º | 154º | 91º | 95º | 32º |
| Ribeirão Preto/SP | 698.642 | 17º | 5º a 109º | 194º | 3.902º | 4º | 8º | 548º |
| Brasília/DF | 2.817.381 | 18º | 3º a 151º | 509º | s/d | s/d | s/d | s/d |
| Barra Bonita/SP | 34.346 | 19º | 5º a 118º | 20º | 3.634º | 7º | 9º | 389º |
| Araraquara/SP | 242.228 | 20º | 4º a 144º | 189º | 3.431º | 10º | 10º | 201º |
| Porto Alegre/RS | 1.332.845 | 352º | 66º a 1.328º | 1.960º | 2.592º | 301º | 232º | 3.510º |

"s/d": sem contas de prefeitura. Porto Alegre aparece no fim por ter sido pedida; não está entre as 20.

- **Descontar o dinheiro altera pouco o topo; descontar as condições sociais, muito.** Das 18 com contas, 13 continuam entre as 20 com a capacidade fiscal descontada e só 2 quando se descontam também renda, pobreza e outras condições.
- **O que entra no índice pesa mais que o dinheiro.** Sem os dez indicadores sobrepostos, só 5 das 20 ficam.

![Intervalos das 20 primeiras](figuras/fase5_f1_top20_intervalos.png)

## 6.3 As quatro cidades pedidas

- **Curitiba/PR, 6ª.** É a mais resistente das quatro ao dinheiro e ao uso regional (3ª e 2ª). Diante das suas condições sociais, muito melhores que a média, fica em 860ª. Há poucas cidades de fato parecidas com ela.
- **Presidente Lucena/RS, 13ª.** É a primeira do país sem os indicadores sobrepostos. O ponto fraco é o tamanho, 3.077 habitantes: o intervalo vai da 3ª à 219ª posição.
- **Alto Alegre/RS, 16ª.** É a posição menos firme das 20, da 7ª à 765ª. Com 1.800 habitantes, não teve homicídio nem violência notificada contra mulheres ou negros nos dados do índice. Zero notificação também pode ser falta de registro. Há outras duas cidades com o mesmo nome, em São Paulo e em Roraima.
- **Porto Alegre/RS, 352ª.** Tem capacidade fiscal quase igual à de Curitiba e 4,4 pontos a menos no IPS. As maiores distâncias estão em meio ambiente, segurança pessoal e conhecimento básico. O ajuste regional a leva de 301ª a 232ª, porque 42% das internações na cidade são de gente de fora.

A análise das 20, uma a uma, está na seção 3.2 do relatório da Fase V.

## 6.4 Porte e cidades parecidas

| Faixa (habitantes) | IPS | Capacidade fiscal | Ajustado (3) | Com condições sociais (3b) | DEA |
|:------------------------|-------------:|-----------------:|----------------:|-------------------:|-------------:|
| até 5 mil | 23 | 65 | 15 | 23 | 12 |
| 5 a 10,2 mil | 16 | 10 | 17 | 20 | 16 |
| 10,2 a 20 mil | 12 | 4 | 14 | 17 | 16 |
| 20 a 50 mil | 18 | 4 | 21 | 19 | 25 |
| 50 a 100 mil | 30 | 5 | 35 | 23 | 33 |
| 100 a 500 mil | 51 | 6 | 57 | 21 | 53 |
| mais de 500 mil | 76 | 0 | 80 | 22 | 62 |

Parte das cidades de cada porte que está no quinto superior. Se o porte não pesasse, seria perto de 20% em todas.

- **As grandes lideram a nota bruta.** Com condições sociais parecidas, todas as faixas ficam entre 17% e 23%.
- **Comparadas com 15 cidades estruturalmente parecidas,** 854 ficam acima, 1.075 abaixo e 3.634 sem diferença clara.

# 7. O que o FPM a mais provoca

*Fase VI. Causal, sob hipóteses, na receita. Causal provisório na despesa e nos resultados sociais. Vale para cidades de cerca de 8,5 a 61 mil habitantes.*

## 7.1 O teste é viável?

O FPM sobe em degraus. Se as cidades logo abaixo e logo acima de um limite forem parecidas em tudo, menos no FPM, a diferença entre elas mostra o efeito do dinheiro. Isso exige que ninguém consiga escolher o lado em que fica.

| População usada | Até 2% abaixo | Até 2% acima | Razão | Teste de densidade (p) | Serve para o teste causal? |
|:--------------------------|-------------:|-------------:|----------:|--------------------:|:-------------------|
| Contagem de 2007 | 140 | 441 | 3,15 | menos de 0,001 | não |
| Estimativa de 2008 | 225 | 191 | 0,85 | 0,30 | com ressalva |
| Estimativa de 2009 | 210 | 207 | 0,99 | 0,41 | com ressalva |
| Censo 2010 | 148 | 476 | 3,22 | menos de 0,001 | não |
| Estimativa de 2011 | 184 | 373 | 2,03 | menos de 0,001 | não |
| Estimativa de 2012 | 216 | 282 | 1,31 | 0,67 | com ressalva |
| Estimativa de 2013 | 249 | 232 | 0,93 | 0,64 | sim |
| Estimativa de 2014 | 245 | 250 | 1,02 | 0,92 | sim |
| Estimativa de 2015 | 255 | 254 | 1,00 | 1,00 | sim |
| Estimativa de 2016 | 240 | 251 | 1,05 | 0,27 | sim |
| Estimativa de 2017 | 240 | 254 | 1,06 | 0,64 | sim |
| Estimativa de 2018 | 242 | 263 | 1,09 | 0,77 | sim |
| Estimativa de 2019 | 279 | 266 | 0,95 | 0,36 | sim |
| Estimativa de 2020 | 245 | 289 | 1,18 | 0,80 | sim |
| Estimativa de 2021 | 221 | 290 | 1,31 | 0,15 | com ressalva |
| Censo 2022, prévia | 262 | 400 | 1,53 | 0,07 | não |
| Censo 2022, final | 182 | 537 | 2,95 | menos de 0,001 | não |
| Estimativa de 2024 | 208 | 224 | 1,08 | 0,56 | não |
| Estimativa de 2025 | 217 | 225 | 1,04 | 0,81 | não |
| Estimativa de 2026 | 217 | 226 | 1,04 | 0,72 | não |

Quinze primeiros limites. Um p baixo indica acúmulo de cidades acima do limite.

![Acúmulo de cidades nos limites](figuras/fase6_f1_acumulo_nos_limites.png)

- **Com população contada há acúmulo; com população estimada, em geral não.** No Censo 2022 são 537 cidades até 2% acima e 182 até 2% abaixo. Outros estudos já tinham visto isso em censos anteriores [10, 11].
- **As estimativas de 2024 a 2026 parecem limpas e não são.** Partem do Censo 2022, e a sobra se deslocou para 2% a 6% acima dos limites: 590, 554 e 536 cidades, contra 342 a 426 nas de 2014 a 2021.
- **Os dados não dizem a causa do acúmulo.** Pode ser busca legítima de moradores que faltavam, contestação aceita ou registro indevido. Não autorizam acusar nenhum município.
- **Regras de transição.** Até 2018 o salto pago era de cerca de 19%. Com a Lei Complementar 165 caiu para 9% a 11%, e em 2024 para 4%.
- **O salto dura pouco.** Quem fica logo acima recebe 18% a mais no ano, 4% no seguinte e 2% dois anos depois.
- **Características anteriores.** Nas estimativas aceitas, nenhuma diferença entre os lados resiste à correção por vários testes.
- **Outras regras nos mesmos lugares.** Os tetos de salário de vereador mudam em 10 mil e 50 mil habitantes, perto de limites do FPM, e o máximo de cadeiras, em 15 mil e 30 mil [9]. É o problema de tratamentos sobrepostos descrito por Eggers e coautores [15]. Por isso tudo foi refeito sem três limites.

**Veredito.** O desenho é aceitável com as estimativas de 2013 a 2021, para efeitos de curto prazo nas contas. Com os Censos, é inviável. A população de 2021 tem um sinal fraco de acúmulo; sem ela, os resultados ficam próximos.

## 7.2 Para onde vai o dinheiro

| Resultado, por habitante | Salto no limite (FPM +15,3%) | Dentes de serra (FPM +10%) | Mesma cidade (FPM +10%) |
|:--------------------------------|-----------------------:|-----------------------:|-----------------------:|
| Receita corrente (%) | +4,4 (+1,5 a +7,2) | +3,0 (+2,0 a +4,0) | +2,9 (+2,4 a +3,5) |
| Tributos próprios (%) | −1,3 (−7,8 a +5,2) | +0,9 (−1,7 a +3,5) | +1,1 (−0,6 a +2,8) |
| Outras transferências (%) | −0,4 (−4,4 a +3,7) | −0,2 (−1,6 a +1,2) | +0,1 (−0,6 a +0,9) |
| Despesa total (%) | +2,8 (0,0 a +5,6) | +2,3 (+1,4 a +3,3) | +2,1 (+1,6 a +2,7) |
| Administração e Legislativo (%) | +5,7 (−0,2 a +11,7) | +3,6 (+1,8 a +5,4) | +2,2 (+1,0 a +3,3) |
| Saúde (%) | +0,2 (−3,8 a +4,2) | +1,5 (+0,4 a +2,7) | +0,8 (−0,2 a +1,9) |
| Educação (%) | +1,0 (−3,2 a +5,1) | +1,7 (+0,2 a +3,1) | +1,4 (+0,7 a +2,2) |
| Pessoal (%) | +2,4 (−0,9 a +5,6) | +1,9 (+0,9 a +3,0) | +1,4 (+0,6 a +2,1) |
| Investimentos (%) | +3,2 (−7,1 a +13,5) | +4,4 (+1,5 a +7,2) | +6,1 (+2,8 a +9,5) |
| Fatia de administração e Legislativo (p.p.) | +0,49 (−0,43 a +1,41) | +0,16 (−0,11 a +0,43) | +0,04 (−0,17 a +0,25) |

Contas de 2014 a 2022, com IC de 95%. Só o salto no limite estava previsto. Os outros dois métodos foram acrescentados quando ele se mostrou impreciso.

- **A receita sobe nas três comparações, quase na mesma medida.** Boa parte é contábil, porque o FPM já é receita. O que o teste acrescenta é que não há sinal de queda do imposto próprio nem de perda de outros repasses.
- **Administração e Legislativo** crescem perto do ritmo do resto. Não há sinal de que fiquem com a maior parte do dinheiro.
- **O investimento** é instável: só dentro dos períodos, +2,3%, sem se distinguir de zero.

![Salto no limite](figuras/fase6_f4_salto_no_limite.png)

## 7.3 Quanto sobe a despesa

**O sinal aparece em quase todos os modelos. O tamanho não está definido.**

| Modelo | Receita (%) | Despesa (%) | p da despesa, por Estado |
|:------------------------------------|-----------------------:|-----------------------:|--------------------:|
| Conjunto, 2014 a 2022 | +2,9 (+2,4 a +3,5) | +2,1 (+1,6 a +2,7) | menos de 0,001 |
| Só dentro dos períodos | +2,3 (+1,8 a +2,9) | +1,4 (+0,8 a +1,9) | menos de 0,001 |
| Com reta própria de cada cidade | +2,4 (+1,7 a +3,0) | +1,3 (+0,8 a +1,9) | 0,001 |
| Curva mais flexível e reta própria | +2,0 (+1,4 a +2,7) | +1,1 (+0,6 a +1,7) | 0,001 |
| Só 2014 a 2018 | +2,2 (+1,6 a +2,9) | +1,6 (+1,0 a +2,2) | menos de 0,001 |
| Só 2019 a 2022 | +2,6 (+1,8 a +3,4) | +0,8 (−0,2 a +1,8) | 0,14 |
| Coeficiente oficial do TCU | +2,9 (+2,4 a +3,4) | +2,1 (+1,5 a +2,7) | menos de 0,001 |
| Sem 2022 | +2,9 (+2,3 a +3,5) | +2,3 (+1,7 a +2,9) | menos de 0,001 |

Efeito de 10% a mais de FPM na mesma cidade. A lista inteira, com todos os modelos testados, está na seção 6.1 do relatório da Fase VI.

- **O conjunto fica acima dos dois períodos** porque a comparação entre 2014 a 2018 e 2019 a 2022 dá valores maiores (+3,3%).
- **Três explicações não se separam:** resposta lenta ao dinheiro, troca do plano de contas em 2018 e a proteção da Lei Complementar 165 a partir de 2019. Comparando só anos vizinhos, nenhuma das duas viradas se distingue das demais (p de 0,30 e 0,14).
- **Somando três anos,** o do degrau e os dois seguintes, o modelo do conjunto dá +2,6 (+1,9 a +3,4)%, e o que só compara dentro dos períodos, +1,9 (+1,1 a +2,6)%.
- **Um teste simples de validade falhou.** O degrau de hoje aparece associado a uma receita +1,9% maior no ano anterior. Com o degrau do ano anterior no modelo, ou com uma reta própria para cada cidade, a associação deixa de se distinguir de zero.
- **No sorteio local,** numa faixa de 1% em torno do limite, o p da despesa vai de 0,016 a 0,12 conforme a forma de sortear. O da receita fica abaixo de 0,01 em todas.

**Quantos testes foram feitos.** Nos três métodos são 54 resultados fiscais, e 13 resistem à correção conjunta. Nenhum deles vem do salto, o único método previsto.

## 7.4 Melhora os resultados sociais?

| Resultado | Salto no limite | Dentes de serra, FPM +10% | p isolado | p corrigido | Efeito que seria visto |
|:------------------------------|---------------------:|---------------------:|---------:|----------:|-----------:|
| IPS 2026 (nota geral) | +0,03 (−0,44 a +0,50) | +0,12 (−0,09 a +0,33) | 0,25 | 1,00 | 0,30 |
| IPS sem os indicadores sobrepostos | +0,08 (−0,45 a +0,62) | +0,14 (−0,08 a +0,36) | 0,21 | 1,00 | 0,31 |
| Serviços municipais (10 indicadores) | −0,07 (−0,86 a +0,72) | +0,17 (−0,20 a +0,54) | 0,36 | 1,00 | 0,53 |
| Atenção básica em saúde | −0,68 (−1,68 a +0,33) | +0,18 (−0,30 a +0,67) | 0,46 | 1,00 | 0,69 |
| Educação fundamental | −0,08 (−0,85 a +0,69) | +0,16 (−0,18 a +0,50) | 0,35 | 1,00 | 0,49 |
| Água, esgoto e lixo | +0,52 (−1,32 a +2,36) | +0,18 (−0,77 a +1,12) | 0,71 | 1,00 | 1,35 |
| Alfabetização, 2022 (%) | −0,13 (−0,39 a +0,14) | −0,02 (−0,14 a +0,11) | 0,78 | 1,00 | 0,18 |
| Água da rede geral, 2022 (%) | −0,17 (−2,50 a +2,16) | +1,17 (+0,02 a +2,33) | 0,047 | 0,66 | 1,65 |
| Esgoto na rede, 2022 (%) | +0,46 (−2,87 a +3,80) | −1,04 (−2,62 a +0,54) | 0,20 | 1,00 | 2,26 |
| Lixo coletado, 2022 (%) | +0,10 (−1,35 a +1,55) | +0,99 (+0,21 a +1,77) | 0,013 | 0,20 | 1,12 |
| Mortalidade infantil, 2022 a 2024 (por mil) | −0,31 (−1,31 a +0,70) | −0,32 (−0,84 a +0,19) | 0,22 | 1,00 | 0,74 |
| Pré-natal com 7 consultas, 2022 a 2024 (%) | −0,61 (−1,95 a +0,73) | +0,48 (−0,16 a +1,13) | 0,14 | 1,00 | 0,92 |

"p corrigido" leva em conta 15 testes. "Efeito que seria visto" é o menor que o desenho detectaria com boa chance.

![Efeito de 10% a mais de FPM](figuras/fase6_f5_efeito_de_10pct.png)

- **Não detectado.** Nenhum resultado melhora de forma que resista à correção. Os dados são pouco compatíveis com ganhos acima de 0,33 ponto no IPS para cada 10% de FPM. Ganhos menores ou lentos continuam possíveis.
- **Escolas.** Na mesma cidade, de 2015 a 2021, 10% a mais de FPM se associa a +0,026 (−0,001 a +0,053) ponto no Ideb dos anos iniciais e a +0,028 (−0,010 a +0,067) nos finais. Nenhum passa na correção. Cinco de 16 recortes secundários são positivos, o que deixa uma hipótese para testar.
- **Proporção.** Dez por cento de FPM são só de 2% a 3% da receita dessas cidades.

## 7.5 O que este desenho não alcança

**As minicidades.** Não existe degrau abaixo de 10.188 habitantes. As cidades do interior até esse tamanho recebem o mesmo coeficiente, então não há com quem comparar as de 2 ou 5 mil. O efeito do FPM nelas segue sem resposta.

## 7.6 Comparação com outros estudos

| Estudo | Período e desenho | O que encontrou | Em relação ao Federa |
|:--------------------|:----------------------|:----------------------------------|:---------------------------|
| Litschig e Morrison [12] | 1982 a 1985, limites do FPM | Cerca de 20% a mais de despesa em quatro anos, 7% a mais de escolaridade, 4 pontos a menos de pobreza | Achou ganho social. O salto era maior e durou mais |
| Brollo e coautores [13] | Anos 2000, limites do FPM | Receita e despesa sobem; mais casos de corrupção em auditorias; queda de tributos locais, com ressalva dos autores sobre o dado | O Federa não detecta queda de tributos próprios. Não estudou corrupção |
| Corbi e coautores [14] | 1999 a 2014, limites do FPM | Receita e despesa sobem, sem salto em tributos locais nem em outros repasses; efeito positivo no emprego local | Coincide nas contas. O Federa não mediu emprego |
| Araujo e Mattos [10] | Censos de 1991, 2000 e 2010 | Acúmulo de cidades acima dos limites nos censos; não nas estimativas, com exceções admitidas em nota | Coincide. O Federa acrescenta o Censo 2022 |

Período, tamanho do salto e fontes diferem entre os estudos, então eles não servem para confirmar nem para desmentir uns aos outros ponto a ponto.

# 8. Contrafactuais

*Fase VII. Simulação condicional, com o total do fundo parado no valor de 2025. Não é previsão.*

## 8.1 Outras regras para o FPM

**Necessidades (cenário 2).** Um terço do peso vai para a população, um terço para os moradores com até meio salário mínimo e um terço, em partes iguais, para crianças, idosos, falta de saneamento e analfabetismo. Esses pesos são escolha do estudo; por isso também foram sorteados. Os cenários 2b e 2c dão às pequenas o benefício da dúvida: tratam o gasto extra medido na seção 4 como se fosse todo, ou metade, custo inevitável.

| Regra | Ganham | Perdem | Muda de mãos (R$ bi) | Perdem mais de 20% da receita | FPM/hab. até 5 mil | FPM/hab. no quinto mais pobre | Não pagam administração e Câmara |
|:-----------------------------|--------:|--------:|---------:|-----------:|-----------:|------------:|-------------:|
| FPM de 2025, como foi pago | 0 | 0 | 0,0 | 0 | 4.636 | 1.464 | 73 |
| 1. Valor igual por habitante | 486 | 5.084 | 61,0 | 1.596 | 928 | 928 | 1.407 |
| 1b. Igual por habitante, com os 10% das capitais | 721 | 4.849 | 55,9 | 1.380 | 1.086 | 1.086 | 1.131 |
| 1c. Igual por habitante dentro de cada Estado | 666 | 4.903 | 53,7 | 1.302 | 1.158 | 1.155 | 1.091 |
| 2. População, pobreza e necessidades | 788 | 4.781 | 51,8 | 1.355 | 1.072 | 1.405 | 1.070 |
| 2b. Necessidades com custo de escala inteiro | 775 | 4.794 | 47,1 | 926 | 1.872 | 1.427 | 496 |
| 2c. Necessidades com metade do custo de escala | 771 | 4.798 | 49,6 | 1.188 | 1.416 | 1.416 | 780 |
| 2d. Necessidades menos receita própria e do Estado | 1.911 | 3.647 | 101,7 | 1.915 | 881 | 3.194 | 1.696 |
| 3a. Regra atual com faixas menores abaixo de 10.188 | 3.623 | 1.947 | 10,7 | 570 | 2.646 | 1.458 | 245 |
| 3b. Teto de 4 vezes a média por habitante | 4.582 | 988 | 4,6 | 187 | 3.589 | 1.469 | 119 |
| 3c. Teto de 2 vezes a média por habitante | 2.560 | 3.010 | 17,5 | 796 | 1.856 | 1.416 | 466 |
| 3d. Metade do caminho até o cenário 2c | 771 | 4.798 | 24,8 | 70 | 3.026 | 1.440 | 141 |

Reais de 2025. Em 73 cidades, hoje, receita própria mais FPM não pagam administração e Câmara.

| Faixa (habitantes) | 1. Igual por hab. | 2. Necessidades | 2b. Com todo o custo de escala | 2d. Menos capacidade | 3a. Faixas novas | 3b. Teto de 4 vezes |
|:---------------------|-------------:|--------------:|----------------:|--------------:|------------:|-------------:|
| até 5 mil | −80% | −77% | −60% | −81% | −43% | −23% |
| 5 a 10,2 mil | −59% | −50% | −38% | −36% | −5% | +1% |
| 10,2 a 17 mil | −51% | −38% | −33% | −2% | +8% | +1% |
| 17 a 30,6 mil | −40% | −23% | −24% | +30% | +7% | +1% |
| 30,6 a 50,9 mil | −23% | −9% | −13% | +43% | +7% | +2% |
| 50,9 a 101,9 mil | −1% | +6% | −1% | +38% | +7% | +2% |
| 101,9 a 156,2 mil | +20% | +12% | +3% | +8% | +7% | +3% |
| 156,2 a 500 mil | +62% | +42% | +32% | −2% | +5% | +4% |
| mais de 500 mil | +197% | +151% | +146% | −23% | +1% | +7% |

- **Nos cenários desta fase, as cidades de até 5 mil sempre perdem.** O menor corte vem do teto de quatro vezes a média por habitante. Nos três primeiros cenários da Fase II, que só mexem em proteções, degraus ou cotas estaduais, elas ganham de 1% a 3%.
- **Trocar de uma vez seria brusco.** No cenário 2, 1.355 cidades perderiam mais de 20% da receita bruta.
- **O Fundeb altera pouco a conta.** A retenção equivale a 21,7% do FPM creditado e é devolvida por matrícula dentro do Estado. Só 76 cidades trocam de lado no cenário 2.

![Quem ganha e quem perde com pesos sorteados](figuras/fase7_f4_mapa_quem_ganha.png)

**Com os pesos sorteados 8 mil vezes,** a queda das de até 5 mil vai de 42% a 80%. O quinto mais pobre da população ganha em 56% dos sorteios: depende do peso dado à pobreza.

**Quanto custo extra justificaria o valor atual?** A tabela mostra por quanto o custo extra medido nas pequenas teria de ser multiplicado para que elas recebessem, por cada critério, o que já recebem. Se o medido bastasse, o número seria 1.

| Critério de divisão | Até 5 mil, sem custo de escala | Até 5 mil, com todo o custo medido | Vezes o custo medido para empatar com hoje | Quinto mais pobre, sem custo de escala |
|:--------------------------------|-----------------:|-----------------:|-------------------:|-----------------:|
| Pesos centrais | −77% | −60% | 2,63 | −4% |
| Só população | −80% | −64% | 2,79 | −37% |
| Só pobreza (até meio salário mínimo por pessoa) | −80% | −65% | 2,90 | +17% |
| Só crianças de 0 a 14 anos | −81% | −66% | 2,90 | −25% |
| Só pessoas de 65 anos ou mais | −74% | −53% | 2,32 | −44% |
| Só falta de água, esgoto e coleta de lixo | −61% | −33% | 1,75 | +41% |
| Só analfabetismo, 15 anos ou mais | −68% | −45% | 2,14 | +58% |

**Em nenhum critério o custo medido basta.** O que sustenta o valor atual é um piso por cidade. Para empatar, uma parte igual para cada município teria de levar de 32% a 38% do fundo, ou de R$ 11,3 a 13,4 milhões por cidade. Território e população rural não alteram a conclusão.

Isso é sobre a distribuição do dinheiro. Não diz que ele seja mal gasto, nem que cortá-lo seja boa política.

## 8.2 Reduzir a diferença aos poucos

| Caminho | Diferença eliminada em 10 anos (%) | Em 20 anos (%) | FPM/hab. até 5 mil no ano 10 (R\$) | Maior perda num ano (% da receita) |
|:------------------------------------|-----------------:|--------------:|-----------------:|-----------------:|
| Linear em 10 anos, fundo parado | 100 | 100 | 1.416 | 5,2 |
| Linear em 20 anos, fundo parado | 50 | 100 | 3.026 | 2,6 |
| Perda de até 1% da receita por ano | 73 | 92 | 3.371 | 1,0 |
| Perda de até 0,5% da receita por ano | 48 | 73 | 4.002 | 0,5 |
| Ninguém perde, fundo cresce 1% ao ano | 24 | 44 | 4.636 | 0,0 |
| Ninguém perde, fundo cresce 2% ao ano | 43 | 70 | 4.636 | 0,0 |
| Ninguém perde, fundo cresce 4% ao ano | 69 | 92 | 4.637 | 0,0 |

Alvo: cenário 2c. "Ninguém perde" é manter o valor corrigido pela inflação; quem está acima do alvo deixa de participar do crescimento do fundo.

- **De 2018 a 2025 o FPM cresceu 7,3% ao ano acima da inflação,** com quedas no meio e parcelas extras criadas no período. Nada garante que se repita.
- **O fim é lento.** Com 2% ao ano, a cidade mediana entre as que estão acima do alvo levaria 31 anos para chegar a ele.

![Redução gradual](figuras/fase7_f3_reducao_gradual.png)

## 8.3 Economia no papel e economia realizável

Três contas costumam aparecer como se fossem uma. A **contábil** supõe que o grupo gastaria, por habitante, como uma cidade do tamanho somado. A conta **com a mesma receita** lembra que, ao se juntarem, as cidades somam população e receita. A **realizável** só conta o que cabe no tempo, com saída gradual de pessoal e custo de transição.

| Área | Dobrando só a população (%) | Dobrando população e receita (%) |
|:------------------------------------|---------------------------------:|---------------------------------:|
| Câmara | 31,2 | 15,1 |
| Administração | 31,9 | 13,5 |
| Saúde | 19,8 | 3,2 |
| Educação | 15,6 | −3,9 |
| Demais áreas | 24,0 | −2,1 |

Quanto cai o gasto por habitante quando uma cidade de até 30,6 mil dobra de tamanho. **Mais da metade do ganho de escala aparente acompanha o dinheiro, não só o tamanho.** Valor negativo é encarecimento.

## 8.4 Compartilhar estruturas administrativas

Cidades vizinhas do mesmo Estado dividem contabilidade, compras, pessoal e sistemas. Prefeitos, secretários e Câmaras continuam.

| Quem entra | Cidades | Grupos | Contábil | Com a mesma receita | 1º ano | 10º ano | Transição, uma vez |
|:----------------------|--------:|--------:|-------------:|-------------:|--------------:|-------------:|-------------:|
| Até 20 mil hab., grupos de 50 mil | 3.525 | 818 | 5,8 (3,7 a 7,8) | 2,7 (1,7 a 3,9) | −0,2 (−0,7 a 0,3) | 1,5 (0,8 a 2,6) | 1,4 (0,6 a 2,7) |
| Até 10,2 mil hab., grupos de 30 mil | 2.158 | 532 | 3,0 (1,9 a 4,1) | 1,4 (0,9 a 2,1) | −0,1 (−0,3 a 0,2) | 0,8 (0,4 a 1,4) | 0,7 (0,3 a 1,3) |
| Até 5 mil hab., grupos de 20 mil | 973 | 271 | 1,2 (0,8 a 1,6) | 0,6 (0,4 a 0,8) | 0,0 (−0,1 a 0,1) | 0,3 (0,2 a 0,5) | 0,3 (0,1 a 0,5) |
| Até 50 mil hab., grupos de 100 mil | 4.737 | 823 | 9,0 (5,7 a 12,5) | 4,3 (2,7 a 6,3) | −0,4 (−1,4 a 0,4) | 2,3 (1,0 a 4,0) | 2,6 (1,1 a 4,9) |
| Até 20 mil hab., só a 30 km da sede | 2.953 | 937 | 4,1 (2,6 a 5,5) | 1,9 (1,2 a 2,7) | −0,2 (−0,6 a 0,2) | 1,0 (0,5 a 1,7) | 1,1 (0,5 a 2,1) |

R$ bilhões por ano, com a faixa de 90% dos sorteios. O 1º e o 10º ano são valores realizáveis.

O ganho é positivo a partir de alguns anos, mas pequeno, e no primeiro ano o mais provável é não economizar. Nenhuma cidade perde FPM. Uma revisão de 18 estudos internacionais encontra vantagem de custo na cooperação quando a população é pequena [19]. Nenhum estudo sobre a administração de consórcios brasileiros foi encontrado.

## 8.5 Fundir municípios

**Não há previsão.** Nenhuma fusão destas cidades foi observada. As contas abaixo respondem a perguntas diferentes, não se somam e não se confirmam. Referem-se à fusão das cidades de até 5 mil habitantes com a vizinha mais próxima do mesmo Estado.

| Conta | O que supõe | R$ bilhões | % do gasto das envolvidas |
|:----------------------------|:-------------------------------------|------------------------:|-------------:|
| Economia contábil teórica | Se o grupo gastasse, por habitante, como uma cidade do tamanho somado; ignora que a receita também se soma | 17,8 (17,3 a 18,2), por ano | 18,8 |
| Economia condicionada à receita | Mesma curva, com população e receita somadas; inclui serviços, que custariam mais | 1,4 (0,8 a 2,0), por ano | 1,5 |
| Realizável no 10º ano, serviços fixos | Só administração e Câmara; supõe que saúde, educação e demais áreas não mudam de custo | 2,3 (1,9 a 2,8), por ano | 2,4 |
| Realizável no 10º ano, serviços pela curva com receita | O anterior, menos o custo extra que a curva indica para os serviços | 1,5 (1,1 a 2,0), por ano | 1,6 |
| Parte da administração | Saídas de pessoal de 2% a 5% ao ano, sem reposição | 1,5 (1,2 a 1,8), por ano | 1,6 |
| Parte da Câmara | Da curva com receita à soma das Câmaras extintas | 0,8 (0,5 a 1,1), por ano | 0,8 |
| Custo de transição | 5% a 20% do gasto administrativo das absorvidas | 0,6 (0,3 a 1,0), uma vez | 0,7 |
| FPM que vai para outras cidades | Regra legal pura; é redistribuição, não economia | 10,8, por ano | 11,4 |

![Contábil e realizável](figuras/fase7_f5_contabil_e_realizavel.png)

**Por regra de fusão:**

| Regra de fusão | Deixam de existir | Restam | Contábil (R$ bi) | 10º ano, serviços sem mudança (R$ bi) | FPM que vai para outras (R$ bi) | Cenário, % da despesa municipal |
|:--------------------------|-----------:|---------:|-----------:|-----------------:|--------------:|-------------:|
| PEC 188: até 5 mil e impostos abaixo de 10% | 1.237 | 4.333 | 23,4 | 3,0 (2,5 a 3,5) | 10,3 | 0,27 |
| Todas até 5 mil hab. | 1.067 | 4.503 | 17,8 | 2,3 (1,9 a 2,8) | 10,8 | 0,21 |
| Todas até 10 mil hab. | 2.029 | 3.541 | 40,6 | 4,9 (4,1 a 5,9) | 12,6 | 0,45 |
| Todas até 20 mil hab. | 3.157 | 2.413 | 73,9 | 8,8 (7,2 a 10,5) | 14,9 | 0,80 |

A PEC 188/2019, que serve aqui só como exemplo de regra, foi arquivada em dezembro de 2022 [24]. A simulação extingue 1.237 cidades por essa regra; a Confederação Nacional de Municípios estimou 1.217 em 2019 [25].

**Quando a economia some:**

| Pergunta | Taxa | Economia da Câmara | Alta do gasto com serviços que zera a conta (%) |
|:------------------------------|------------:|:---------------------------|---------------------------------:|
| Saldo do 10º ano |  | qualquer | 2,90 |
| Valor presente de 20 anos | 3% | desde o 1º ano | 2,66 |
| Valor presente de 20 anos | 5% | desde o 1º ano | 2,62 |
| Valor presente de 20 anos | 8% | desde o 1º ano | 2,56 |
| Valor presente de 20 anos | 3% | depois de 4 anos | 2,41 |
| Valor presente de 20 anos | 5% | depois de 4 anos | 2,33 |
| Valor presente de 20 anos | 8% | depois de 4 anos | 2,22 |

- **Os serviços podem encarecer.** Igualar a remuneração dos permanentes à da sede, sem reduzir ninguém, custaria R$ 1,1 bilhão por ano; ao maior valor do grupo, R$ 3,6 bilhões. São contas condicionais, que não podem ser subtraídas da economia simulada.
- **Distância.** Pela rede de transporte público de 2016, 39% dos moradores absorvidos ficariam a mais de uma hora da nova sede.
- **O FPM perdido não é economia.** Duas cidades de coeficiente 0,6 viram uma de 0,6, e a diferença vai para outras do mesmo Estado. Em 780 de 828 fusões, a perda de FPM supera a economia do cenário com serviços sem mudança.

**O caminho contrário.** Lima e Leite [23] compararam áreas que viraram município nos anos 1990 com áreas que tentaram e não conseguiram:

| Área | Efeito de virar município (%) | Erro-padrão | Distingue-se de zero? |
|:---------------------------------------|---------------------------:|-----------------:|-------------------:|
| Despesa total | +5,0 | 2,3 | sim |
| Administração e planejamento | +7,4 | 3,1 | sim |
| Legislativo | +11,1 | 3,2 | sim |
| Transporte | +18,5 | 1,5 | sim |
| Saúde e saneamento | +7,6 | 3,5 | sim |
| Habitação e urbanismo | +8,5 | 1,0 | sim |
| Educação | +1,1 | 2,6 | não |
| Assistência e previdência | +3,7 | 4,1 | não |
| FPM por habitante | +12,0 | 2,0 | sim |

Isso não diz quanto uma fusão economizaria. Parte do gasto maior segue o FPM, parte pode ser serviço que antes faltava, e desfazer uma cidade não é o contrário de criá-la. **Fora do Brasil,** a reforma da Dinamarca reduziu o custo administrativo [20], mas não o gasto total [21]; na Saxônia, unir distritos grandes não reduziu o gasto [22].

## 8.6 Compensar os polos regionais

| Regra de compensação | Movimenta (R$ bi) | Muda de mãos (R$ bi) | Ganham | Perdem | Saldo por hab., até 5 mil (R\$) | Saldo por hab., quinto mais pobre (R\$) |
|:-----------------------------------|-----------:|-----------:|---------:|---------:|-------------:|--------------:|
| 6a. Quem usa paga; só o recurso próprio do polo | 14,5 | 9,7 | 629 | 4.939 | −194 | −49 |
| 6b. Quem usa paga; toda a despesa do hospital municipal | 32,6 | 22,3 | 564 | 5.004 | −461 | −127 |
| 6c. Fundo tirado do FPM de todos; recurso próprio do polo | 14,5 | 9,1 | 492 | 5.078 | −330 | −87 |
| 6d. Fundo pago na proporção da receita corrente; recurso próprio | 14,5 | 6,4 | 608 | 4.961 | −118 | −45 |
| 6e. Fundo do FPM; só onde o polo gasta mais que cidades parecidas | 4,0 | 3,4 | 382 | 5.188 | −90 | −23 |

- **É troca de mãos, com soma zero,** e as menores e mais pobres pagam em todas as versões.
- **A versão 6b contaria dinheiro duas vezes,** porque parte da despesa já foi paga pelo SUS e pelo Estado.
- **Só 84 dos 412 polos** gastam mais recurso próprio em saúde que cidades parecidas. Falta base para uma compensação geral; os 84 casos merecem exame.

## 8.7 Proporção

A despesa das prefeituras é de R$ 1.092 bilhões por ano. Compartilhar estruturas até 20 mil habitantes renderia 0,14% disso no décimo ano. Fundir todas as cidades abaixo de 20 mil, 0,80%, e só se os serviços não encarecerem. Nenhum cenário simula efeito social, porque a Fase VI não dá base para isso.

# 9. Síntese

**As duas hipóteses de partida.** Que cidade pequena seja ineficiente não foi demonstrado, nem afastado: ela gasta mais por morador, e o motivo não é identificável com estes dados. Que cidade grande seja eficiente também não encontrou apoio: o gasto por morador quase para de cair perto de 50 mil habitantes, e com o mesmo gasto o resultado não é maior.

| Pergunta | Resposta | Classe | Firmeza |
|:-------------------------------------|:--------------------------------|:--------------------|:-------------|
| As minicidades são muito beneficiadas pelo FPM? | Sim: 5 vezes a fatia delas na população | Fato descritivo | Alta |
| Pobreza, necessidades e custo extra explicam isso? | Não, em nenhum sorteio de pesos | Simulação condicional | Alta |
| Cidade pequena gasta mais por morador? | Sim, 85% a mais até 5 mil habitantes | Associação | Alta |
| Com o mesmo gasto, entrega menos? | Não detectado; um dos métodos discorda | Associação | Média |
| Os hospitais das vizinhas explicam o gasto maior? | Não | Associação | Boa |
| O ranking do IPS mostra a ordem real? | Não; mostra faixas | Associação | Boa |
| FPM a mais aumenta a receita? | Sim; boa parte é contábil | Causal, sob hipóteses | Alta na direção |
| Aumenta a despesa? | Provável; o tamanho depende do modelo | Causal provisório | Média |
| Vai sobretudo para a administração? | Sem sinal disso | Causal provisório | Média |
| Melhora os indicadores sociais? | Não detectado; ganhos pequenos ou lentos são possíveis | Causal provisório | Baixa |
| Dividir por habitante ajuda os mais pobres? | Não; o quinto mais pobre perderia 37% | Simulação condicional | Alta |
| Fundir pequenas economiza o que o papel indica? | Não; quanto economizaria, não se sabe | Simulação condicional | Baixa |
| O dinheiro das minicidades é mal gasto? | Sem resposta | Não identificado | Nenhuma |

Firmeza. Alta: aparece em todos os métodos ou anos testados. Boa: na maioria. Média: em parte, ou só descarta efeitos grandes. Baixa: o valor depende de suposições sem dado público.

**Há perguntas que dado nenhum decide.** Se cada cidade deve ter um mínimo garantido ou cada morador deve valer o mesmo; quanto deve pesar a pobreza; quem arca com a transição. O estudo mostra o que cada escolha custa e quem ela atinge.

# 10. Análise de sensibilidade

A tabela reúne as verificações de todas as fases. "Resiste" quer dizer que a conclusão se manteve nas variações testadas, não que esteja livre das limitações da seção 12. A mesma lista está em `analise_de_sensibilidade.csv`.

| Fase | Conclusão testada | O que foi variado | O que aconteceu | Resiste? |
|:------|:-----------------------------|:-------------------------|:-------------------------|:----------------|
| II | FPM por habitante é muito desigual (Gini de 0,434 em 2025) | Cada ano isolado, de 2019 a 2025 | Gini de 0,429 a 0,435 | Resiste |
| II | Valor igual por habitante faz 5.084 cidades perderem | População do Censo; manter os 10% das capitais | Perdem 5.083 e 4.849 | O sentido resiste; o tamanho muda |
| II | Parte fixa por cidade cobre de 23% a 30% do que as de até 5 mil recebem a mais | Cidade típica ou os 10% mais enxutos | 23% e 30% | Resiste |
| III | 10% mais gasto, IPS +0,13 ponto | Tirar os indicadores que já contêm gasto ou renda | +0,01 ponto, sem se distinguir de zero | Não resiste |
| III | Cidades de até 5 mil gastam 85% a mais por habitante | Sem resultados sociais; só Estado; sem previdência; com tributos próprios; Censo em todos os anos; só 2024 e 2025 | de 79% a 92% | Resiste como associação; a causa não é identificada |
| III | O mesmo, com receita, FPM ou população no modelo | Controles que repetem o gasto ou o tamanho | de 2% a 11% | Não é parcela explicada (seção 4.3) |
| III | Retorno decrescente nos serviços municipais | Quatro grupos de porte; outros índices | Mesmo sinal nos quatro portes, nenhum com p abaixo de 0,05; sem sinal no IPS | Evidência moderada |
| III | Ordem das cidades no DEA | Nove variantes de insumo, resultado, extremos e método | Correlação com a principal de 0,91 a 1,00 | Resiste dentro do DEA |
| III | Ordem das cidades entre métodos | DEA de resultado contra SFA de resultado | Correlação de 0,41 | Não resiste |
| IV | Descontar pacientes de fora leva os 85% a 88,7% | Conta bruta e líquida, peso das internações, todos os hospitais, sem fluxos entre Estados, pares reais | de 86,7% a 89,3% | Resiste |
| IV | Há 412 polos de internação | Pares estimados, seis versões, e pares reais | 412 em todas | Resiste |
| IV | Saldo hospitalar de cada cidade | Pares estimados contra pares reais | 20 cidades com sinal trocado na conta bruta | Não usar para uma cidade isolada |
| IV | Polos gastam mais com hospital | Polos das internações ou da pesquisa do IBGE | +62 (não se distingue de zero) ou +162 reais por morador | Não resiste |
| V | Intervalo típico no IPS cobre 27% da lista | Pesos variando 10%, 25% ou 50% | 17%, 26%, 43% | A largura é em parte escolha do estudo |
| V | As 20 primeiras do IPS | 18 mudanças de peso, de indicadores e de componentes | de 5 a 17 continuam entre as 20 | O grupo do alto resiste; a lista, não |
| V | Desempenho ajustado pelo dinheiro | Somar condições sociais ao ajuste | Correlação entre as versões cai para 0,52 | Não resiste: é outra pergunta |
| VI | 10% mais FPM, receita +2,9% | 28 modelos de tempo, curva, amostra e erro-padrão | de +1,9% a +3,1%, todos com p abaixo de 0,05 | Resiste |
| VI | 10% mais FPM, despesa +2,1% | Os mesmos modelos | de +0,8% a +2,3%; só em 2019 a 2022 não se distingue de zero | O sinal resiste; o tamanho, não |
| VI | Investimento sobe +6,1% | Só dentro dos períodos; com atrasos e reta própria | +2,3% e +0,2%, sem se distinguir de zero | Não resiste |
| VI | Ganho no IPS não detectado | Três limites a menos; curva da população; janelas; sorteio local | Um caso com p abaixo de 0,05 (+0,35 ponto, sem três limites), sem correção para vários testes | Resiste, com um indício isolado |
| VI | Ganho no Ideb não detectado | 16 recortes secundários | 5 com p abaixo de 0,05, todos positivos, sem correção | Resiste no teste principal; fica a hipótese |
| VII | Até 5 mil perdem FPM com pesos de população, pobreza e necessidades | 8 mil sorteios de pesos, com e sem custo de escala | queda de 42% a 80% | Resiste |
| VII | O mesmo, com território ou população rural | Até 30% do fundo em cada critério | queda de 50 a 73% | Resiste |
| VII | Quinto mais pobre da população ganha com necessidades | Pesos sorteados, com custo de escala | Ganha em 56% dos sorteios | Depende do peso da pobreza |
| VII | Cidades que perdem mais de 20% da receita, no cenário 2 | Três medidas de receita | 1.355 / 1.502 / 1.786 | A ordem de grandeza resiste |
| VII | Fusão até 5 mil rende 2,3 bilhões no 10º ano, com serviços parados | Serviços 1% a 5% mais caros; Câmara depois de 4 anos; juros de 3% a 8% | Valor presente de 20 anos de −30,6 a 31,4 bilhões, a 3% | Não resiste: o sinal muda |
| VII | Ritmo de saída de servidores (suposição de 2% a 5% ao ano) | Taxa medida na Rais 2024 (3,9%) | Cenário vai de 2,30 para 2,32 bilhões | Resiste |
| VII | Compensação aos polos pesa sobre as menores | Oito outras formas de medir o uso | Mesmo sinal do saldo em 95% ou mais das cidades | Resiste |

**O que mais depende de escolha:** o tamanho do efeito do FPM na despesa, a economia de uma fusão, a lista exata das 20 primeiras do IPS e qualquer posição de eficiência.

# 11. Registro de hipóteses

Situação depois da auditoria. A lista completa também está em `registro_de_hipoteses.csv`.

## 11.1 Rejeitadas, sem apoio ou não confirmadas

| Fase | Hipótese | Situação | O que os dados mostram | Classe |
|:-------|:--------------------------------|:--------------|:----------------------------------|:----------------|
| II | O FPM maior das pequenas acompanha a pobreza | Rejeitada | A faixa mais pobre é a de 17 a 30,6 mil habitantes | Fato descritivo |
| II | O custo fixo da máquina explica o FPM extra das pequenas | Rejeitada | Cobre de 23% a 30% do que recebem acima da média por morador | Associação |
| II | Os degraus são a principal causa da diferença entre portes | Rejeitada | Tirá-los move 1,1% do fundo | Simulação condicional |
| II | Valor igual por habitante favorece os mais pobres | Rejeitada | O quinto mais pobre perderia 37% | Simulação condicional |
| II | Pequenas arrecadam pouco só por serem pequenas | Rejeitada | Até 10.188 habitantes, associação com o tamanho não detectada; com a base econômica, sim | Associação |
| III | Municípios grandes são mais eficientes | Sem apoio | O gasto por morador quase para de cair perto de 50 mil; com o mesmo gasto, o resultado não é maior | Associação |
| III | Mais gasto por habitante traz IPS melhor | Sem apoio | No IPS publicado, a associação vem de dois indicadores de emprego | Associação |
| III | O IPS publicado serve direto para medir eficiência | Rejeitada | Dez indicadores se sobrepõem ao gasto ou aos controles | Associação |
| III | DEA e SFA apontam os mesmos municípios | Rejeitada | Correlação de 0,41 | Associação |
| III | Cidades vizinhas são independentes | Rejeitada | Há dependência espacial nos resíduos | Associação |
| IV | O gasto maior das pequenas vem de atenderem gente de fora | Rejeitada | Elas quase não atendem: têm 1 dos 412 polos | Fato descritivo |
| IV | Descontar o uso regional reduz a diferença de gasto por porte | Rejeitada | Fica entre 87% e 89% | Associação |
| IV | Os polos pagam pelos vizinhos com dinheiro próprio | Não confirmada | Na média, gastam menos recurso próprio em saúde; a comparação tem limites | Associação |
| IV | Só capitais e cidades grandes são polos | Rejeitada | 110 dos 412 polos têm até 50 mil habitantes | Fato descritivo |
| IV | Cidades pequenas dependem das vizinhas em tudo | Rejeitada | No ensino básico, mais recebem do que enviam alunos | Fato descritivo |
| V | O ranking do IPS mostra a ordem real das cidades | Rejeitada | Mostra faixas; 36% das cidades não têm nem o lado da lista definido | Associação |
| V | As primeiras do IPS só estão lá porque têm mais dinheiro | Rejeitada | 13 de 18 continuam entre as 20 com a capacidade descontada | Associação |
| V | Descontar o atendimento regional muda a ordem | Rejeitada | Troca típica de 31 posições; 50 nas que prestam serviços | Associação |
| V | Cidades pequenas são mal colocadas | Rejeitada | 23% das de até 5 mil estão no quinto superior, com posição instável | Associação |
| V | A definição de capacidade fiscal não importa | Rejeitada | Sem as transferências, a correlação cai para 0,34 | Fato descritivo |
| V | É possível apontar as cidades mais eficientes | Rejeitada | 96% ficam sem posição definida | Associação |
| VI | O acúmulo de cidades no Censo 2022 é um caso isolado | Rejeitada | Aparece em 2007 e em 2010 | Fato descritivo |
| VI | Cidades dos dois lados do limite já eram diferentes | Rejeitada | Nas estimativas, nenhuma diferença resiste à correção; no Censo 2022 há sinais | Causal, sob hipóteses |
| VI | O FPM extra é compensado por menos imposto próprio | Sem apoio | Queda não detectada, dentro da precisão dos dados | Causal, sob hipóteses |
| VI | O FPM extra vai principalmente para administração e Legislativo | Sem apoio | A fatia varia +0,04 (−0,17 a +0,25) ponto | Causal provisório |
| VII | Pobreza, necessidades e custo de escala explicam o que as minicidades recebem | Rejeitada | Em nenhum dos 8 mil sorteios de pesos, nem com território e população rural | Simulação condicional |
| VII | O custo fixo de administração e Câmara explica o que elas recebem | Rejeitada | Seria preciso uma parte igual por cidade de 3 a 5 vezes o custo fixo medido | Simulação condicional |
| VII | Só dá para corrigir tirando dinheiro de alguém | Rejeitada | Se o fundo crescer acima da inflação; leva anos ou décadas | Simulação condicional |
| VII | Mudar a regra do FPM gera economia | Rejeitada | Só muda quem recebe | Simulação condicional |
| VII | Fundir cidades pequenas economiza o que a curva de custo indica | Sem apoio | Com a receita somada, sobram perto de 8% da conta teórica; o valor real não está identificado | Simulação condicional |
| VII | O FPM que as cidades fundidas perdem é economia | Rejeitada | Vai para outras cidades do mesmo Estado | Simulação condicional |
| VII | Os polos precisam de compensação geral | Sem apoio | Na média não bancam os vizinhos; 84 casos merecem exame | Simulação condicional |

## 11.2 As demais

| Fase | Hipótese | Situação | O que os dados mostram | Classe |
|:-------|:--------------------------------|:--------------|:----------------------------------|:----------------|
| II | Cidades muito pequenas são muito beneficiadas pelo FPM | Sustentada | 5,0 vezes a fatia delas na população | Fato descritivo |
| III | Municípios pequenos são menos eficientes | Não identificada | Gastam mais por morador; com o mesmo gasto não se detecta resultado menor, e o DEA de segunda etapa aponta o contrário | Associação |
| III | Os retornos do gasto diminuem | Sustentada em parte | Só nos serviços municipais, com evidência moderada | Associação |
| IV | Os polos gastam mais com hospitais | Incerta | Depende de quem é chamado de polo | Associação |
| IV | A dependência diminui com o porte | Sustentada em parte | Em saúde e ensino superior; no trabalho, não | Fato descritivo |
| IV | A pesquisa do IBGE basta para estimar quem se interna fora | Sustentada em parte | Acerta o destino comum em 67% das cidades, não a quantidade | Fato descritivo |
| V | As primeiras do IPS vivem condições sociais melhores | Compatível com os dados | Só 2 de 18 continuam entre as 20 quando elas são descontadas | Associação |
| V | Cidades grandes têm desempenho melhor | Sustentada em parte | Só na nota bruta; com condições parecidas a vantagem some | Associação |
| VI | Os limites do FPM permitem um teste causal | Sustentada em parte | Só com as estimativas de população de 2013 a 2021 | Causal, sob hipóteses |
| VI | O FPM extra melhora os indicadores sociais | Não detectada | IPS +0,12 (−0,09 a +0,33) ponto; não prova que o efeito seja zero | Causal provisório |
| VI | O FPM extra melhora o Ideb da rede municipal | Não detectada | Anos iniciais +0,026 (−0,001 a +0,053) ponto | Hipótese exploratória |
| VI | O gasto maior das minicidades vem do FPM extra, e não da falta de escala | Não identificada | Não há degrau abaixo de 10.188 habitantes | Não identificado |
| VII | Distribuir por necessidade ajuda os mais pobres | Depende | Acontece em 56% dos sorteios | Simulação condicional |
| VII | Compartilhar estruturas rende tanto quanto fundir | Incerta | Valores próximos por real de administração, com suposições diferentes | Simulação condicional |

# 12. Limitações e bloqueios

## 12.1 O que os dados não identificam

1. **Quanto a despesa responde ao FPM.** O sinal é positivo em quase todos os modelos; o tamanho não está definido.
2. **O que explica os 85% a mais de gasto.** Até 10.188 habitantes, o FPM por morador é função do tamanho.
3. **O efeito do FPM nas cidades de até 8,5 mil habitantes.** Não há degrau na regra.
4. **Se só o FPM muda nos limites.** Outras regras mudam perto deles. O teste sem três limites ajuda, mas não prova.
5. **Quanto uma fusão real economizaria.** Nenhuma foi observada.
6. **Por que há acúmulo acima dos limites nos Censos.**

## 12.2 Incerteza estatística

7. Só a receita é confirmada pela única comparação prevista antes, e ela não resiste quando os três métodos são julgados juntos.
8. Ganhos sociais pequenos ou lentos não estão descartados.
9. Os intervalos dos rankings dependem em parte da folga de pesos escolhida pelo estudo.
10. Confirmar com dados novos pode demorar. As populações de 2024 a 2026 herdam o acúmulo do Censo 2022, e por isso o FPM de 2025 a 2027 não serve para o teste.

## 12.3 Dados

11. As contas são declaradas pelas prefeituras, sem auditoria, e a classificação por função varia entre elas.
12. O gasto do Estado e da União em cada cidade não entra. Ensino médio, hospitais estaduais e polícia influenciam o IPS. A seção 2.5 conta os equipamentos deles em cada cidade, não o que custam.
13. O IPS mistura anos de 2010 a 2025, preenche ausências com médias e tem dois componentes que não foram refeitos por inteiro com os dados publicados.
14. Os pares de internação entre Estados são estimados. As internações são de um ano só e não incluem planos de saúde.
15. Os destinos de trabalho e estudo são de 2010. Os do Censo 2022 exigem acesso controlado, com termo assinado pelo pesquisador [27].
16. A taxa de saída de servidores vem de um ano da Rais e só de permanentes. O critério de cobertura foi trocado depois de o original falhar.
17. A malha de municípios é a simplificada do IBGE; as distâncias são em linha reta.

Os limites da infraestrutura por dono estão na seção 2.5.

## 12.4 Simulações

18. Os cenários mantêm população, arrecadação, matrículas e outras transferências de 2025. Prefeituras e contribuintes reagiriam.
19. Nas fusões, não foram recalculadas cotas de ICMS nem outras transferências. Padronização salarial e deslocamento ficam fora da economia simulada.
20. Boa Esperança do Norte/MT não tem dados do Censo 2022. Ela fica fora das contas de necessidade, e as tabelas repetem para ela o FPM atual, o que não é resultado.
21. As partes compartilháveis, os custos de coordenação e os de transição são suposições, mostradas em faixas.

## 12.5 Sobre o próprio trabalho

22. Quem corrigiu os resultados também escreveu a resposta à auditoria. A correção não é uma nova auditoria independente.
23. Os registros de regras escritas antes dos resultados são locais. Nenhum terceiro atesta a hora.
24. Parte das referências foi consultada só em resumo ou por leitor de páginas; cada uma traz a marca.
25. O painel não foi testado num navegador real.

## 12.6 Bloqueios encontrados

| Bloqueio | Situação |
|:---------------------------------------------------------|:---------------------------------------------|
| Nove meses ausentes no portal de transferências do Tesouro | Resolvido: outra série oficial traz todos os meses |
| Planilhas do TCU com coeficientes por cidade | Resolvido em 29/12/2026: abriram e confirmaram os coeficientes deduzidos |
| Registros do SIH por FTP | Resolvido em 29/12/2026: usados só para validar a matriz |
| Ideb por município e Rais | Resolvido em 30/12/2026 |
| Destinos do Censo 2022 | Aberto: exige conta Gov.br e termo de responsabilidade |
| Registros completos do SIA (alta complexidade sem internação, de cidade para cidade) | Aberto: só há totais por cidade |
| Contas de 2026 | Aberto: ainda não publicadas |
| 57 indicadores do IPS no repositório público | Ficam fora por direitos do instituto; um programa os recompõe a partir do site oficial |
| Infraestrutura pública | Resolvido em 1º/01/2027: equipamentos por dono (seção 2.5) |
| Arquivo original do Censo Escolar, no site do Inep | Aberto: o endereço não abre no ambiente usado. O IBGE republica a contagem por etapa e dono, usada aqui; falta o total de escolas sem repetir etapa |

# 13. O que está em aberto

**1. Infraestrutura pública: definida e medida.** Em 1º/01/2027 ficou decidido que são os equipamentos por dono (seção 2.5). Falta usá-la: ela não entrou nos modelos. A pergunta mais natural é se o gasto por morador muda quando a cidade mantém hospital ou anos finais próprios. Seria uma análise nova, decidida depois de ver os resultados, e teria de ser marcada como exploratória.

**2. Margem de equivalência: decidida.** A auditoria deixou aberta a pergunta "que diferença é pequena demais para importar?". Em 30/12/2026 ficou decidido não adotar margem. A consequência é que o projeto nunca declara efeito zero.

**3. Confirmação com dados novos.** O protocolo está escrito, mas as contas de 2026 não existem e a população de 2026 ainda carrega o acúmulo do Censo.

**4. Escolhas de valor.** Mínimo por cidade ou valor por morador, peso da pobreza e ritmo da transição são decisões políticas.

# 14. Como reproduzir

O repositório é `GustavoDMentz/projeto-federa`, no GitHub. Cada fase tem um programa (`code/run_phase1.py` a `run_phase7.py`), e as tabelas ficam em `processed/`, em Parquet e CSV.

- **Integridade.** Em 1º/01/2027, a conferência do manifesto numa cópia nova encontrou 1.322 arquivos, nenhum divergente, ausente ou fora da lista (`python3 -I code/gerar_manifesto.py --conferir`).
- **Testes.** O registro do repositório, de 30/12/2026, traz 113 de 114 aprovados. O que falta depende dos indicadores do IPS, que não são redistribuídos. Eles não foram executados de novo para este relatório.
- **Este documento.** O programa `relatorio_unico.py` lê os números de 86 tabelas e para se alguma linha não existir. Rodar de novo depois de uma correção atualiza o texto. Parte das contagens e dos valores citados de relatórios de fase, leis e estudos foi escrita à mão.

**Uso e citação.** Cite "Projeto Federa". O código tem licença MIT; os textos, CC BY 4.0; as tabelas, ODbL 1.0. O projeto foi feito com apoio do Claude, IA da Anthropic.

# Referências

**Marca de leitura:** **T**, texto lido por inteiro ou consultado diretamente nos trechos usados. **L**, consultado por leitor de páginas, que resume o texto. **R**, só o resumo. **N**, não consultada; o método é citado pela referência. Nas marcadas com L ou R, vale conferir o número no original antes de citar em trabalho formal.

1. Instituto IPS Brasil. [IPS Brasil 2026, relatório metodológico](https://ipsbrasil.org.br/relatorios/download/IPSBrasil2026_RMETODOLOGICO_PT_DIGITAL.pdf). **T**
2. Brasil. Código Tributário Nacional, art. 91 (Lei 5.172/1966). **L**
3. Brasil. [Decreto-Lei 1.881/1981](https://www2.camara.leg.br/legin/fed/declei/1980-1987/decreto-lei-1881-27-agosto-1981-367463-publicacaooriginal-1-pe.html). Lei Complementar 62/1989 e Resolução TCU 242/1990, citadas na referência 6. **L**
4. Brasil. [Lei Complementar 91/1997, texto atualizado](https://www2.camara.leg.br/legin/fed/leicom/1997/leicomplementar-91-22-dezembro-1997-363615-normaatualizada-pl.pdf), com a redação das Leis Complementares 165/2019 e 198/2023. **L**
5. Brasil. [Lei Complementar 198/2023](https://www2.camara.leg.br/legin/fed/leicom/2023/leicomplementar-198-28-junho-2023-794386-publicacaooriginal-168282-pl.html). **L**
6. TCU. [Decisão Normativa 213/2024](https://portal.tcu.gov.br/data/files/F8/17/39/E6/D79739100FB48339F18818A8/FPM-2025%20DNT2024_213.pdf), sobre o FPM de 2025, e Decisão Normativa 207/2023, sobre o de 2024. **L**
7. TCU. [Suspensão da Decisão Normativa 201/2022](https://portal.tcu.gov.br/imprensa/noticias/tcu-oficializa-suspensao-dos-efeitos-da-decisao-normativa-que-aprovou-calculo-dos-coeficientes-do-fundo-de-participacao-dos-municipios.htm), em cumprimento à ADPF 1.043, motivo de 2023 ter tido duas regras. **L**
8. Senado Federal. [Boletim Legislativo 106](https://www12.senado.leg.br/publicacoes/estudos-legislativos/tipos-de-estudos/boletins-legislativos/bol106), sobre a Lei Complementar 198/2023. **L**
9. Brasil. Constituição, arts. 29 e 29-A, com as Emendas [25/2000](https://www2.camara.leg.br/legin/fed/emecon/2000/emendaconstitucional-25-14-fevereiro-2000-374042-publicacaooriginal-1-pl.html) e [58/2009](https://www2.camara.leg.br/legin/fed/emecon/2009/emendaconstitucional-58-23-setembro-2009-591351-publicacaooriginal-116418-pl.html). **L**
10. Araujo, J.; Mattos, E. [Elasticity of population (mis)reporting in Brazilian municipalities: a census tale](https://www.scielo.br/j/rbe/a/Js8zBWXCLTtxcYH5z7CPQkn/?lang=en). Revista Brasileira de Economia, 75(4), 2021. **L**
11. Monasterio, L. [O FPM e a estranha distribuição da população dos pequenos municípios brasileiros](https://ideas.repec.org/p/ipe/ipetds/1818.html). Ipea, Texto para Discussão 1818, 2013. **R**
12. Litschig, S.; Morrison, K. [The impact of intergovernmental transfers on education outcomes and poverty reduction](https://ideas.repec.org/a/aea/aejapp/v5y2013i4p206-40.html). American Economic Journal: Applied Economics, 5(4), 2013. Manuscrito de fevereiro de 2013. **L**
13. Brollo, F.; Nannicini, T.; Perotti, R.; Tabellini, G. The political resource curse. American Economic Review, 103(5), 2013. Consultada a versão IZA Discussion Paper 4706. **L**
14. Corbi, R.; Papaioannou, E.; Surico, P. Regional transfer multipliers. Review of Economic Studies, 86(5), 2019. Consultada a versão NBER Working Paper 20751. **L**
15. Eggers, A.; Freier, R.; Grembi, V.; Nannicini, T. [Regression discontinuity designs based on population thresholds: pitfalls and solutions](https://econpapers.repec.org/RePEc:wly:amposc:v:62:y:2018:i:1:p:210-229). American Journal of Political Science, 62(1), 2018. Versão dos autores de outubro de 2016. **L**
16. Sousa, M. C. S.; Ramos, F. S. [Eficiência técnica e retornos de escala na produção de serviços públicos municipais](https://periodicos.fgv.br/rbe/article/download/761/8118/20176). Revista Brasileira de Economia, 53(4), 1999. **L**
17. Servo, L.; Andrade, P.; Amaral, P. [Os caminhos da regionalização da saúde no Brasil](https://repositorio.ipea.gov.br/server/api/core/bitstreams/84f9c294-9b00-4723-ba83-5258a89a15ff/content). Ipea, Planejamento e Políticas Públicas, 60, 2021, tabela 1. **L**
18. Rocha, R.; Rache, B.; Nunes, L. [A regionalização da saúde no Brasil](https://ieps.org.br/wp-content/uploads/2022/06/IEPS_Estudo_Institucional_07.pdf). Ieps, Estudo Institucional 7, 2022. **L**
19. Bel, G.; Sebő, M. [Does inter-municipal cooperation really reduce delivery costs?](https://diposit.ub.edu/dspace/handle/2445/173331) Urban Affairs Review, 57(1), 2021. **L**
20. Blom-Hansen, J.; Houlberg, K.; Serritzlew, S. [Size, democracy, and the economic costs of running the political system](https://ideas.repec.org/a/wly/amposc/v58y2014i4p790-803.html). American Journal of Political Science, 58(4), 2014. **L**
21. Blom-Hansen, J.; Houlberg, K.; Serritzlew, S.; Treisman, D. [Jurisdiction size and local government policy expenditure](https://ideas.repec.org/a/cup/apsrev/v110y2016i04p812-831_00.html). American Political Science Review, 110(4), 2016. **R**
22. Roesel, F. [Do mergers of large local governments reduce expenditures?](https://ideas.repec.org/p/ces/ifowps/_224.html) ifo Working Paper 224, 2016. **L**
23. Lima, R. C. A.; Leite, V. M. B. [The effect of emancipating municipalities on local public finances: evidence for Brazil](https://publicacoes.tesouro.gov.br/index.php/cadernos/article/download/127/106). Cadernos de Finanças Públicas, edição especial, 2021. **T**
24. [Texto da PEC 188/2019](https://www.epsjv.fiocruz.br/sites/default/files/files/%40correiosabia%20-%20PEC%20188_2019%20-%20Pacto-Federativo.pdf), em cópia da EPSJV/Fiocruz, e [tramitação no Senado](https://www25.senado.leg.br/web/atividade/materias/-/materia/139704). **L**
25. Estudo da Confederação Nacional de Municípios, [noticiado em 3/12/2019](https://istoedinheiro.com.br/municipios-podem-perder-r-7-bi-com-fusoes-e-extincoes). Consultada a notícia, não o estudo. **L**
26. IBGE. Prévia da população dos municípios com base no Censo 2022, nota metodológica de 28/12/2022. **T**
27. IBGE. [Controle estatístico de confidencialidade dos microdados do Censo 2022](https://ftp.ibge.gov.br/Censos/Censo_Demografico_2022/Microdados_e_Areas_de_Ponderacao/Documentacao/). Notas metodológicas 03/2026. **L**
28. Cazals, C.; Florens, J.-P.; Simar, L. Nonparametric frontier estimation: a robust approach. Journal of Econometrics, 2002 (ordem-m). **N**
29. Simar, L.; Wilson, P. W. Estimation and inference in two-stage, semi-parametric models of production processes. Journal of Econometrics, 2007 (segunda etapa do DEA). **N**
30. Kneip, A.; Simar, L.; Wilson, P. W. Asymptotics and consistent bootstraps for DEA estimators in nonparametric frontier models. Econometric Theory, 2008. **N**
31. Battese, G. E.; Coelli, T. J. Prediction of firm-level technical efficiencies with a generalized frontier production function and panel data. Journal of Econometrics, 1988. **N**
32. Horrace, W. C.; Schmidt, P. Confidence statements for efficiency estimates from stochastic frontier models. Journal of Productivity Analysis, 1996. **N**
33. Goldstein, H.; Spiegelhalter, D. J. League tables and their limitations. Journal of the Royal Statistical Society, Series A, 1996. **N**
34. OCDE e Centro Comum de Pesquisa da Comissão Europeia. Handbook on constructing composite indicators, 2008. **N**
35. Calonico, S.; Cattaneo, M.; Titiunik, R. (regressão local com correção de viés, pacote `rdrobust`); Cattaneo, M.; Jansson, M.; Ma, X. (teste de densidade, pacote `rddensity`). Citados pelos pacotes usados. **N**
36. Dados: as fontes da seção 2.1, com endereço, data de acesso e hash em `manifest/manifest.jsonl`.
37. Ministério da Saúde, DATASUS. [Cadastro Nacional de Estabelecimentos de Saúde, TabNet](http://tabnet.datasus.gov.br/cgi/deftohtm.exe?cnes/cnv/estabbr.def). Dezembro de 2024; consulta em 1º/01/2027. **T**
38. Inep. Sinopse Estatística da Educação Básica 2024. Brasília, 2025. Lida pela [API de pesquisas do IBGE](https://servicodados.ibge.gov.br/api/v1/pesquisas/13), pesquisa 13, em 1º/01/2027. **T**
39. Ministério da Saúde. [Cadastro de estabelecimentos, dados abertos](https://s3.sa-east-1.amazonaws.com/ckan.saude.gov.br/CNES/cnes_estabelecimentos_csv.zip). Arquivo de 26/12/2026. **T**

# Anexo A. Entregáveis e perguntas do projeto

## A.1 Entregáveis

| Entregável | Situação em 1º/01/2027 | Onde |
|:----------------------------|:-----------------------------------------------|:---------------------------|
| Base nacional em Parquet e CSV | Pronta: 5.571 cidades e 280 colunas, fora os 57 indicadores do IPS, que entram com um programa próprio | `processed/base_municipal_consolidada` |
| Infraestrutura pública por dono | Pronta: 5.571 cidades, com dicionário, lacunas e conferência | `processed/infraestrutura/` |
| Código reproduzível | Pronto | `code/` |
| Manifesto de fontes e hashes | Pronto e conferido | `manifest/` |
| Relatório técnico com referências | Este documento, mais os de cada fase | `relatorio_tecnico_federa` |
| Relatório executivo | Pronto | `relatorios/executivo/` |
| Painel com mapas e rankings | Pronto no repositório, na versão corrigida; sem teste em navegador real | `relatorios/painel/` |
| Fichas dos municípios | Prontas: um PDF por cidade, entregues à parte | `fichas/`, fora do repositório por enquanto |
| Análise de sensibilidade | Reunida neste documento | Seção 10 e CSV |
| Limitações e hipóteses rejeitadas | Reunidas neste documento | Seções 11 e 12 e CSV |

## A.2 Onde cada pergunta é respondida

| Fase | O que o projeto pediu | Seção | Situação |
|:-------|:------------------------------------------------|:--------------|:--------------------------------|
| I | IPS completo, contas, FPM, transferências, população, renda, PIB, pobreza, idade | 2 | Feito |
| I | Infraestrutura pública estadual, federal e municipal | 2.5 | Feito, como equipamentos por dono |
| II | Sete perguntas sobre federalismo fiscal | 3.2 | Feito |
| II | Cenários com o mesmo montante nacional | 3.3 e 8.1 | Feito |
| III | Regressões, modelos aditivos, hierárquicos e espaciais | 4.1 e 4.2 | Feito |
| III | DEA e SFA, com intervalos e estabilidade | 4.4 | Feito |
| IV | Matrizes de origem e destino, alta complexidade, trabalho e estudo | 5.1 e 5.2 | Feito; par entre Estados estimado e alta complexidade sem internação só por totais |
| IV | Custo dos residentes, sem dupla contagem | 5.3 | Feito |
| V | Cinco rankings, nacionais e estaduais, com incerteza | 6.1 | Feito |
| V | As 20 primeiras e as quatro cidades | 6.2 e 6.3 | Feito |
| VI | Viabilidade da regressão descontínua e seus testes | 7.1 | Feito: viável em parte |
| VI | Resultado social ou gasto administrativo | 7.2 a 7.4 | Feito, com conclusão provisória |
| VII | Seis contrafactuais, contábil separado de realizável | 8 | Feito |

# Anexo B. Correções a fazer nos relatórios anteriores

Achadas ao montar este documento. Nenhuma altera uma conclusão. As correções 1 e 5 estão prontas para entrar no repositório junto com este documento; as demais ficam anotadas.

1. **Fase VII, seção 2.3: tabela errada.** No lugar da tabela sobre quanto custo extra justificaria o FPM atual, o arquivo publicado repete a das emancipações (seção 6.4). A causa é uma variável reaproveitada no programa. O texto em volta está certo. A tabela correta é a da seção 8.1 daqui.
2. **Fase IV, seção 2: comparação com o Ipea.** Os 29% do Ipea são só de média complexidade e aparecem ao lado do total de 36%. O par correto de 2024 é 34%.
3. **Fase IV, tabela `resumo_faixas` e gráfico de dependência por porte:** as parcelas de quem estuda e trabalha fora foram ponderadas pela população de cada cidade, não pelo número de estudantes ou de ocupados. No ensino superior, o gráfico e a tabela dão 36% para o país, e o texto, 28%. O texto está certo, e é a conta usada aqui.
4. **Fase VI, referência 6:** consta como não consultada. Foi consultada agora, na versão dos autores.
5. **Fase VII, seção 12:** a lista do que falta ficou desatualizada com este documento.
6. **Painel publicado no claude.ai:** é anterior às correções. Os arquivos corrigidos estão no repositório.
