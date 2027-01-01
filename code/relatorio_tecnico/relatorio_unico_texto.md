---
title: "Projeto Federa: relatório técnico"
subtitle: "Federalismo fiscal, tamanho, dependência regional e progresso social nos municípios brasileiros"
date: "1º de janeiro de 2027"
lang: pt-BR
---

Este documento reúne as Fases I a VII do projeto num texto só, com os números corrigidos depois da auditoria de 29 e 30 de dezembro de 2026. Nenhuma análise foi refeita: os valores são lidos das tabelas publicadas no repositório. A parte nova é a infraestrutura pública por dono (seção 2.5). O detalhe de cada conta continua nos relatórios de fase.

# Resumo

**As cidades muito pequenas recebem muito mais FPM por morador que as outras. Pobreza, necessidades sociais e o custo extra medido nelas não bastam para explicar esse valor. Os dados não dizem se o dinheiro delas é bem ou mal gasto.**

O FPM é o Fundo de Participação dos Municípios, a parte de impostos federais que a União reparte entre as prefeituras. Em 2025 foram R$ {{V('fase2/p1_fpm_por_habitante_ano','total_bi',0,ano=2025)}} bilhões.

1. **Distribuição.** As {{V('fase2/p1_fpm_por_habitante_faixa','municipios',faixa='até 5 mil')}} cidades de até 5 mil habitantes têm {{V('fase2/p5_concentracao','populacao_pct',1,faixa='até 5 mil')}}% da população e recebem {{V('fase2/p5_concentracao','fpm_pct',1,faixa='até 5 mil')}}% do fundo. A faixa mais pobre do país é outra, a de 17 a 30,6 mil habitantes. (Fato descritivo.)
2. **Gasto.** As de até 5 mil gastam {{V('fase3/diferencial_modelos','diferenca_pct',modelo='Principal')}}% a mais por morador que as de 20 a 50 mil, com resultados e condições sociais parecidos. Escala, dinheiro disponível e necessidade não se separam nestes dados. (Associação.)
3. **Eficiência.** Com o mesmo gasto, resultado menor nas pequenas não foi detectado. Nenhum método permite apontar quais cidades são mais eficientes. (Associação.)
4. **Dependência regional.** {{V('fase4/sih_faixas','pct_fora',faixa='Brasil')}}% das internações do SUS em 2024 foram fora da cidade do paciente, e {{V('fase4/sih_faixas','pct_fora',faixa='até 5 mil')}}% no caso das cidades de até 5 mil. Isso não explica o gasto maior das pequenas. (Fato descritivo e associação.)
5. **Rankings.** O IPS mostra faixas, não posições. O intervalo de uma cidade típica cobre {{V('fase5/resumo_confianca','largura_mediana_pct',ranking='r1')}}% da lista. (Associação.)
6. **Efeito do FPM a mais.** A receita sobe {{S('fase6/serra_efeito_fixo','efeito_10pct',1,100,variavel='l_rec')}}% para cada 10% de FPM. A despesa também sobe em quase todos os modelos, mas o tamanho depende do modelo. Melhora social não foi detectada, o que não prova que não exista. Vale para cidades de 8,5 a 61 mil habitantes. (Causal, sob hipóteses, na receita; causal provisório no resto.)
7. **Outras regras.** Mudar a divisão do FPM só muda quem recebe. Fundir cidades pequenas renderia, no melhor dos cenários estudados, uma fração da conta que aparece no papel, e a economia some se os serviços encarecerem de {{num(ler('fase7/fusao_limiares').limiar_pct.min(),1)}}% a {{num(ler('fase7/fusao_limiares').limiar_pct.max(),1)}}%. (Simulação condicional.)

Das {{num(len(T.HIP))}} hipóteses registradas, {{T.contar('Rejeitada')}} foram rejeitadas e {{T.contar('Sem apoio','Não confirmada')}} ficaram sem apoio. A seção 11 traz a lista completa.

**Infraestrutura pública.** Entrou agora, como equipamentos por dono em cada cidade (seção 2.5). Hospital público existe em {{V(GI+'situacao_das_cidades','cidades',situacao='com algum hospital público')}} cidades, e em {{V(GI+'situacao_das_cidades','cidades',situacao='em que o município é*')}} delas todos são do município. Postos de saúde são quase sempre municipais, e o ensino médio, quase sempre estadual. (Fato descritivo.)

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

{{tab(["Bloco","Fonte","Anos","Limite principal"],[["Contas das prefeituras","Tesouro, Siconfi, Declaração de Contas Anuais (DCA)","2014 a 2025","Declaradas pelas prefeituras; até "+num(X('fase6/entrega_das_contas','sem_contas_pct',periodo='2014'),1)+"% das cidades sem contas em 2014 e cerca de 1% ou menos desde 2017"],["FPM por cidade e mês","Tesouro, Transferências Obrigatórias da União","1996 a nov/2026","Valor já sem a retenção do Fundeb"],["População do FPM","IBGE, arquivos enviados ao TCU","2006 a 2026","Sem estimativa oficial para 2023"],["Coeficientes do FPM","TCU, decisões normativas","2014 a 2025","Usados para conferir"],["População, renda, pobreza, idade, saneamento","IBGE, Censos 2010 e 2022","2010 e 2022","Pobreza é renda por pessoa de até meio salário mínimo, não a linha do CadÚnico"],["PIB municipal","IBGE","2019 a 2023","Setores só até 2021"],["Progresso social","Instituto IPS Brasil, IPS 2026 [1]","2010 a 2025","Mistura anos; edições não comparáveis"],["Internações, alta complexidade, leitos","Ministério da Saúde, SIH, SIA e CNES","2024","Só SUS"],["Destinos de saúde, estudo e trabalho","IBGE, Regic 2018, Munic, Censos","2010 a 2022","Último destino aberto de trabalho e estudo é de 2010"],["Ideb, óbitos infantis, pré-natal","Inep; SIM e Sinasc","2005 a 2025",""],["Servidores municipais","Ministério do Trabalho, Rais","2024","Boa só para permanentes"],["Unidades de saúde e escolas por dono","Ministério da Saúde, CNES; Inep, Censo Escolar, pelo IBGE","2024","Cadastro preenchido pelos gestores; dono não é quem administra"]],[3.9,4.9,2.6,5.6],["e"]*4)}}

**O IPS 2026 traz um erro de rótulos.** Na exportação em CSV do site oficial, oito colunas de indicadores estão com o nome trocado. Com os limites publicados pelo instituto [1], o componente de meio ambiente é refeito com R² de {{V('fase3/ips_reproducao_componentes','r2_exportacao',3,componente='Qualidade do Meio*')}} usando os rótulos do arquivo e de {{V('fase3/ips_reproducao_componentes','r2_corrigido',4,componente='Qualidade do Meio*')}} com os corrigidos. A nota geral, as dimensões e os componentes não são afetados.

**Edições do IPS não são comparadas.** O próprio instituto informa que as de 2024, 2025 e 2026 não são estritamente comparáveis [1]. O projeto usa só a de 2026.

## 2.2 Tratamento

- **Preços.** IPCA, média anual, em reais de 2025. Médias de 2019 a 2025 para reduzir oscilação, com o número de anos usados ao lado.
- **População.** A oficial de cada ano. Não há estimativa para 2023, então 2023 fica fora de tudo que é por habitante. Estimativas antigas e Censo 2022 não são diretamente comparáveis.
- **Ausência não vira zero.** Linha de conta ausente fica ausente, salvo em poucos itens indicados no relatório de cada fase.
- **Declarações impossíveis.** Saem as que têm receita ou despesa abaixo de um terço ou acima do triplo da mediana da própria cidade: 91 de 2019 a 2025 e {{num(len(ler('fase6/declaracoes_anomalas_2014_2018')))}} de 2014 a 2018. As listas são publicadas.

## 2.3 Conferência das fontes

Leitores independentes voltaram às fontes depois da auditoria. Na amostra de 82 declarações do Siconfi, 1.086 de 1.086 valores coincidiram. FPM pago e populações coincidiram em todas as cidades comparadas. O coeficiente deduzido do pagamento coincide com o do TCU em {{num(ler('fase6/coeficientes_tcu_resumo').coeficiente_igual_pct.min(),1)}}% a {{num(ler('fase6/coeficientes_tcu_resumo').coeficiente_igual_pct.max(),1)}}% das cidades, conforme o ano. Isso mostra que o projeto copiou bem, não que as prefeituras declararam certo.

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

{{T.equipamentos()}}

Uma escola com mais de uma etapa conta em cada uma, então as linhas de escolas não se somam.

- **O atendimento básico é do município.** São dele {{num(100*X(GI+'conferencia_totais','soma_dos_municipios',coluna='ubs__municipal')/X(GI+'resumo_brasil','ubs__publico'),0)}}% dos postos e unidades básicas públicos, que existem em {{V(GI+'situacao_das_cidades','cidades',situacao='com posto ou unidade*')}} cidades.
- **Hospital público existe em {{V(GI+'situacao_das_cidades','cidades',situacao='com algum hospital público')}} cidades,** onde vivem {{V(GI+'situacao_das_cidades','populacao_pct',situacao='com algum hospital público')}}% das pessoas. Em {{V(GI+'situacao_das_cidades','cidades',situacao='em que o município é*')}} delas, todos os hospitais públicos são do município.
- **Parte da rede do SUS não é pública.** Em {{V(GI+'situacao_das_cidades','cidades',situacao='sem hospital público, com*')}} cidades não há hospital público, mas há hospital sem fins lucrativos. No país, os hospitais sem fins lucrativos têm {{V(GI+'resumo_brasil','leitos_sus__sem_fins_lucrativos')}} leitos do SUS, e os públicos, {{V(GI+'resumo_brasil','leitos_sus__publico')}}.
- **Na escola, o dono muda com a etapa.** O município tem {{V(GI+'resumo_brasil','escolas_anos_iniciais_parte_municipal_pct')}}% das escolas públicas de anos iniciais e {{V(GI+'resumo_brasil','escolas_anos_finais_parte_municipal_pct')}}% das de anos finais. No ensino médio, o Estado tem {{num(100*X(GI+'resumo_brasil','matriculas_medio__estadual')/X(GI+'resumo_brasil','matriculas_medio__publico'),0)}}% das matrículas públicas.
- **Os anos finais variam de cidade para cidade.** A rede pública é só do município em {{V(GI+'situacao_das_cidades','cidades',situacao='anos finais públicos só do município')}} cidades, só do Estado em {{V(GI+'situacao_das_cidades','cidades',situacao='anos finais públicos só do Estado')}} e dos dois em {{V(GI+'situacao_das_cidades','cidades',situacao='anos finais públicos dos dois')}}. Isso muda o que cada prefeitura precisa pagar, e a comparação de gasto por morador não separa esse efeito.

{{T.equipamentos_faixa()}}

"Hospital" nesta tabela é geral ou especializado. Uma cidade pode ter hospital do município e do Estado ao mesmo tempo. O número de unidades por morador é maior nas cidades pequenas porque quase toda cidade tem ao menos uma; ele não mede tamanho, equipe nem qualidade.

**Cuidados ao usar**

- **Dono não é quem administra.** Vale o dono que consta no cadastro, que não diz quem paga a conta. Alguns hospitais municipais ou estaduais estão registrados em nome da entidade privada que os administra e, por isso, aparecem aqui como sem fins lucrativos.
- **Empresa pública fica em coluna própria,** porque a fonte não diz de qual governo ela é. Quase todas são da União: no cadastro de dezembro de 2026, {{num(len(ler(GI+'hospitais_empresa_publica').query("governo=='União'")))}} de {{num(len(ler(GI+'hospitais_empresa_publica')))}} hospitais ativos desse tipo são da Ebserh, do Grupo Hospitalar Conceição ou do Hospital de Clínicas de Porto Alegre [39]. Quem ler só a coluna da União verá menos hospitais federais do que existem.
- **Nem todo hospital da União atende pelo SUS.** Há hospitais militares entre eles. Em {{num(len(ler(GI+"infraestrutura_municipal").query("hospital__federal > 0 and leitos_sus__federal == 0")))}} das {{V(GI+'situacao_das_cidades','cidades',situacao='com hospital da União')}} cidades com hospital da União, ele não tem leito do SUS registrado. Por isso a tabela traz também os leitos do SUS.
- **O zero é o do cadastro.** São Luiz do Anauá/RR e Israelândia/GO aparecem sem nenhum posto ou unidade básica em dezembro de 2024. Pode ser falha de registro; o valor da fonte foi mantido e a dúvida, anotada.
- **Distrito Federal.** Não tem prefeitura. Tudo o que é do governo local está na coluna do Estado.
- **Sem dados:** Boa Esperança do Norte/MT, instalada em 2025, fica vazia, não zerada.
- **Escolas de ensino médio por dono** não saem na fonte aberta, só o total. Por isso o dono, nessa etapa, é mostrado pelas matrículas.

**O que foi considerado e ficou fora**

{{tab(["Tipo","Por que não entrou"],[["Ambulâncias, unidades móveis e atendimento em casa","Não são lugar fixo. Estão na tabela detalhada, fora da contagem"],["Centrais de gestão, regulação, vigilância e depósitos","São administração, não atendimento. Também estão na tabela detalhada"],["Assistência social (Cras e Creas)","A Munic 2023, do IBGE, traz a quantidade por cidade, mas não o dono"],["Bibliotecas, museus, teatros, ginásios","A Munic 2021 só conta os de responsabilidade da prefeitura; faltam os do Estado e da União"],["Delegacias","A Munic 2023 diz se existem, não quantas são"],["Universidades e institutos federais","A tabela aberta do IBGE não traz instituições por dono. A escola de ensino básico dos institutos entra pelo Censo Escolar"],["Total de escolas, sem repetir etapa","Está no arquivo original do Inep, cujo endereço não abre no ambiente usado"]],[6.2,10.8],["e","e"])}}

A tabela por município tem {{num(len(ler(GI+'infraestrutura_municipal')))}} linhas e vem com dicionário, lacunas e conferência. As somas dos municípios batem com os totais nacionais das fontes em todas as {{num(len(ler(GI+'conferencia_totais')))}} colunas conferidas.

# 3. Quem recebe o FPM

*Fase II. Fatos descritivos e simulações condicionais.*

## 3.1 A regra

O total se divide em 10% para as capitais, 86,4% para o interior e 3,6% para uma reserva de cidades maiores do interior [2, 3]. No interior, cada Estado tem uma participação fixa, e a cota de cada cidade depende do coeficiente da sua faixa de população, de 0,6 a 4,0 [3, 6].

**O piso é o que mais pesa.** Todas as cidades do interior com até 10.188 habitantes têm o mesmo coeficiente, 0,6. Dentro de um Estado, a de mil moradores recebe em geral o mesmo que a de dez mil.

**Duas proteções mudam o valor pago.** A Lei Complementar 165/2019 manteve, a partir daquele ano, o coeficiente de 2018 para quem perdesse faixa até o novo Censo. A Lei Complementar 198/2023 faz a perda do Censo 2022 ser gradual: o redutor sobe 10 pontos por ano e a regra vale inteira no décimo ano [4, 5]. Com isso, {{V('fase2/p3_situacao','acima da regra (proteção ou decisão judicial)',ano=2025)}} cidades receberam acima da sua faixa em 2025, num total de R$ {{V('fase2/p3_acima_da_regra','valor_acima_da_regra_mi',1,0.001,ano=2025)}} bilhões, contando proteções e decisões judiciais.

## 3.2 O que as sete perguntas da fase mostram

{{T.faixas()}}

Valores do município mediano da faixa, em reais de 2025, média de 2019 a 2025 sem 2023. As colunas de população e FPM são de 2025.

![FPM, receita e pobreza por faixa de população](figuras/fase2_f1_fpm_receita_pobreza.png)

1. **FPM por habitante.** O Gini ficou entre {{num(ler('fase2/p1_fpm_por_habitante_ano').gini_hab.min(),3)}} e {{num(ler('fase2/p1_fpm_por_habitante_ano').gini_hab.max(),3)}} em todos os anos. A faixa de população responde por cerca de {{V('fase2/p1_fpm_por_habitante_ano','theil_entre_faixas_pct',ano=2025)}}% da desigualdade medida pelo índice de Theil.
2. **Capacidade fiscal.** A menor arrecadação própria por morador está entre 10 e 30 mil habitantes, não nas menores. Com PIB, renda, urbanização, densidade e Estado iguais, dobrar a população se associa a {{num(100*(2**X('fase2/p2_modelos','coef',modelo='C: pop*',variavel='lpop')-1))}}% a mais de receita própria por habitante. Até 10.188 habitantes, essa associação não aparece (elasticidade de {{I('fase2/p2_modelos','coef',d=2,modelo='C, até*',variavel='lpop')}}).
3. **Degraus.** Um habitante a mais no limite de 10.188 eleva o coeficiente de 0,6 para 0,8. Em 2025, o salto pago foi de cerca de {{num(100*(2.718281828**X('fase2/p3_salto_conjunto','salto_pago_log',ano=2025,janela_pct=10.0)-1))}}%, abaixo dos {{num(100*(2.718281828**X('fase2/p3_salto_conjunto','salto_regra_log',ano=2025,janela_pct=10.0)-1))}}% da regra, por causa das proteções.
4. **Dependência.** No município mediano, {{V('fase2/p4_dependencia_faixa','transferencias_sobre_receita',0,100,faixa='Brasil')}}% da receita corrente vem de transferências de todas as origens. União e Estado repassam {{V('fase2/p4_uniao_e_estado','mediana',0,100)}}% diretamente; o resto é quase todo Fundeb.
5. **Concentração.** As cidades de mais de 500 mil habitantes têm {{V('fase2/p5_concentracao','populacao_pct',1,faixa='mais de 500 mil')}}% da população, {{V('fase2/p5_concentracao','fpm_pct',1,faixa='mais de 500 mil')}}% do FPM e {{V('fase2/p5_concentracao','receita_propria_pct',1,faixa='mais de 500 mil')}}% da receita própria.
6. **Custo fixo.** A parte fixa de administração e Câmara é estimada em R$ {{V('fase2/p6_parte_fixa','fixo_mi',1,quantil=0.5)}} milhões por ano na cidade típica de até 20 mil habitantes e em R$ {{V('fase2/p6_parte_fixa','fixo_mi',1,quantil=0.1)}} milhões entre as 10% mais enxutas. Somada nas de até 5 mil, equivale a {{V('fase2/p6_excesso_e_parte_fixa','fixo_p10_pct_do_excesso',grupo='até 5 mil')}}% a {{V('fase2/p6_excesso_e_parte_fixa','fixo_mediana_pct_do_excesso',grupo='até 5 mil')}}% dos R$ {{V('fase2/p6_excesso_e_parte_fixa','excesso_bi',1,grupo='até 5 mil')}} bilhões que elas recebem acima do valor por morador do país. Esse custo não está provado como inevitável: com a receita no modelo, o gasto administrativo acompanha o dinheiro disponível (elasticidade de {{V('fase2/p6_elasticidades','coef',2,modelo='Administração + Legislativo, com*',variavel='lrec')}}).
7. **Arrecadação e despesa.** Em 81% das cidades a receita própria não paga administração e Câmara. Na mesma cidade, 10% a mais de transferências se associa a {{num(100*(1.1**X('fase2/p7_modelos_painel','coef',modelo='Despesa total, todos*',variavel='transf')-1),1)}}% a mais de despesa, e 10% a mais de receita própria, a {{num(100*(1.1**X('fase2/p7_modelos_painel','coef',modelo='Despesa total, todos*',variavel='prop')-1),1)}}%.

**O Estado pode pesar mais que o degrau.** Como a participação de cada Estado é fixa, uma cidade de coeficiente 0,6 recebeu em 2025 R$ {{V('fase2/p3_cota_por_estado','valor_coef_0_6',1,1e-6,uf='RR')}} milhões em Roraima e R$ {{V('fase2/p3_cota_por_estado','valor_coef_0_6',1,1e-6,uf='AL')}} milhões em Alagoas.

![FPM de uma cidade com coeficiente 0,6, por Estado](figuras/fase2_f8_cota_por_estado.png)

## 3.3 Cenários de distribuição da Fase II

Todos repartem os mesmos R$ 198,04 bilhões. Os cenários da Fase VII, mais completos, estão na seção 8.

{{T.cenarios2()}}

- **Tirar os degraus quase não altera a diferença entre portes.** Os degraus criam tratamento desigual entre vizinhas, mas não são a origem da vantagem das menores.
- **Dividir por habitante não favorece os mais pobres.** O valor no quinto mais pobre da população cairia de R$ {{V('fase2/cenarios_resumo','fpm_pc_quinto_mais_pobre',cenario='Atual*')}} para R$ {{V('fase2/cenarios_resumo','fpm_pc_quinto_mais_pobre',cenario='4. Valor*')}} por morador.

# 4. Gasto, resultados e eficiência

*Fase III. Tudo aqui é associação.*

Foram usadas três medidas de resultado, de 0 a 100: o IPS publicado; o IPS sem dez indicadores que já contêm o gasto ou os controles; e um índice de dez indicadores de serviços municipais (saúde básica, ensino fundamental, água, esgoto e lixo).

## 4.1 Gastar mais se associa a resultado melhor?

{{T.gasto()}}

Pontos associados a 10% a mais de gasto por habitante, com IC de 95%. 5.563 cidades.

- **O que mais pesa são as condições sociais.** Só o gasto explica {{V('fase3/reg_gasto','r2',0,100,tabela='principal',resultado='ips',especificacao='1. Só*')}}% da variação do IPS; o modelo principal, {{V('fase3/reg_gasto','r2',0,100,tabela='principal',resultado='ips',especificacao='4. + cond*')}}%.
- **A associação do IPS publicado vem de dois indicadores de emprego com ensino superior.** Eles contam também os servidores das prefeituras, cuja folha é gasto. Sem eles, a associação deixa de se distinguir de zero.
- **Modelo aditivo.** Com curvas no lugar de retas, ele explica {{V('fase3/gam_ajuste','r2',0,100,resultado='ips')}}% da variação do IPS e {{V('fase3/gam_ajuste','r2',0,100,resultado='servicos')}}% da dos serviços municipais.
- **Diferenças entre Estados.** Sem controles, {{V('fase3/hierarquico','icc_nulo',0,100,resultado='ips')}}% da variação do IPS está entre Estados; com controles, {{V('fase3/hierarquico','icc_condicional',0,100,resultado='ips')}}%.
- **Vizinhança.** Os resíduos são parecidos entre vizinhas (I de Moran de {{V('fase3/espacial_moran','moran_residuo',2,resultado='ips',vizinhos=6)}} no IPS), então o modelo espacial se justifica. Com ele, a associação no IPS sem sobreposição passa a se distinguir de zero, mas é pequena: +0,03 ponto para 10% a mais de gasto.

## 4.2 Os retornos diminuem?

**Só nos serviços municipais, com evidência moderada.** No terço das cidades que menos gasta, cada R$ 1.000 a mais por habitante se associa a {{I('fase3/retornos_trechos','pontos_por_mil_reais',d=2,resultado='servicos',grupo='todos',trecho='baixo')}} ponto. No terço que mais gasta, a {{I('fase3/retornos_trechos','pontos_por_mil_reais',d=2,resultado='servicos',grupo='todos',trecho='alto')}}. O padrão se repete nos quatro grupos de porte, mas em nenhum deles isoladamente passa do nível de 5%. No IPS publicado não há sinal claro de retorno decrescente.

![Retorno do gasto no modelo aditivo](figuras/fase3_f3_retorno_do_gasto.png)

## 4.3 As pequenas são menos eficientes?

**Os dados não respondem.** Mostram duas coisas: elas gastam mais por morador, e com o mesmo gasto não se detecta resultado menor.

{{T.porte()}}

Diferença em relação às cidades de 20 a 50 mil habitantes, com condições sociais e Estado iguais. "Mesmo gasto" exige cuidado: só 31% das cidades de até 5 mil gastam dentro do usual entre as de 20 a 50 mil.

![Custo e resultado por porte](figuras/fase3_f1_porte_custo_e_resultado.png)

- **O gasto extra está em todas as áreas** nas de até 5 mil: {{S('fase3/custo_por_funcao','dif_pct',funcao='Administração*')}}% em administração e Legislativo, {{S('fase3/custo_por_funcao','dif_pct',funcao='Saúde')}}% em saúde e {{S('fase3/custo_por_funcao','dif_pct',funcao='Educação')}}% em educação.
- **A vantagem das pequenas no IPS depende em parte de eventos raros.** Cidade pequena tem muitos anos sem homicídio, e a violência pode ser menos notificada. Sem esses indicadores, a vantagem no IPS publicado praticamente some.

**Por que os 85% não podem ser divididos em causas.** Incluir receita, FPM ou população no modelo faz a diferença quase desaparecer. Essa queda não é parcela explicada:

{{T.controles()}}

- Até 10.188 habitantes, o FPM por morador é um valor fixo dividido pela população. Nas cidades de até 5 mil, população e Estado explicam {{V('fase3/diferencial_suporte','explicado_por_populacao_e_estado_pct',variavel='FPM*')}}% dele.
- Quase não há com quem comparar: só {{V('fase3/diferencial_suporte','ate5mil_abaixo_do_p95_da_referencia_pct',1,variavel='FPM*')}}% das pequenas recebem tão pouco FPM por morador quanto 95% das cidades de referência.
- **Uma simulação mostra o limite.** Num mundo em que não há custo extra nenhum, o modelo com receita devolve {{V('fase3/diferencial_mundos_simulados','com_receita',1,custo_extra_inevitavel_pct=0)}}%. Num mundo em que todo o custo extra é inevitável, devolve {{V('fase3/diferencial_mundos_simulados','com_receita',1,custo_extra_inevitavel_pct=100)}}%. Quem só vê o valor baixo não sabe em qual dos dois está.

Um estudo com dados de 1991 já encontrava ineficiência de escala nas cidades pequenas do Nordeste e do Sudeste [16]. Ele também não separa escala de dinheiro disponível.

## 4.4 Fronteiras de eficiência

**Desempenho relativo não é eficiência técnica.** O desvio de uma regressão mistura acaso, variáveis que faltam e eficiência. A SFA tenta separar o acaso, mas depende da forma suposta; o DEA trata toda distância como ineficiência.

{{T.fronteiras()}}

Eficiência média da faixa; 100 é a fronteira.

- **Pelo DEA de gasto,** às cidades de até 5 mil bastariam {{V('fase3/eficiencia_por_faixa','media',0,100,metodo='dea_insumo',faixa='até 5 mil')}}% do que gastam, contra {{V('fase3/eficiencia_por_faixa','media',0,100,metodo='dea_insumo',faixa='20 a 50 mil')}}% nas de 20 a 50 mil. O método não desconta porte nem condições sociais.
- **Pela SFA de resultado,** a diferença entre portes é de décimos de ponto. Pela de custo, descontado o porte, as pequenas ficam ligeiramente acima da referência.
- **Os métodos discordam.** A correlação entre DEA e SFA de resultado é de {{V('fase3/concordancia_metodos','spearman',2,metodo_1='dea_produto',metodo_2='sfa_producao')}}.
- **As posições individuais não se sustentam.** Na SFA, o intervalo típico cobre {{V('fase3/estabilidade_posicoes','largura_mediana',metodo='sfa_producao')}} dos 100 percentis, e nenhuma cidade está no quinto superior com 95% de segurança. No DEA parecem estáveis porque ele ignora o acaso dos indicadores.

![Concordância entre métodos](figuras/fase3_f4_concordancia.png)

# 5. Dependência regional

*Fase IV. Fatos descritivos; associação na diferença de gasto.*

## 5.1 Internações

{{T.internacoes()}}

Dependente: 80% ou mais das internações dos moradores em outra cidade. Polo: pelo menos 2 mil internações de gente de fora no ano, que somem 25% ou mais do total. "Presta" e "depende" juntam internações, ensino superior e trabalho; as demais têm situação mista.

![Internações fora da cidade, por município](figuras/fase4_mapa_internacoes_2024.png)

- **São 14,04 milhões de internações pelo SUS em 2024.** Metade das que envolvem gente de fora está em {{V('fase4/sih_conferencia','valor',medida='cidades para metade*')}} cidades. Recife, Belo Horizonte, Salvador e Goiânia são os polos que mais recebem. São Paulo também recebe muita gente (126 mil internações), mas isso é menos de 25% do total dela.
- **Nem todo polo é cidade grande:** 110 dos 412 têm até 50 mil habitantes.
- **A alta complexidade é mais concentrada.** {{V('fase4/sih_faixas','pct_fora_alta',faixa='Brasil')}}% dessas internações são fora da cidade, contra {{num(100*(1-(ler('fase4/sih_municipios').na_propria_cidade.sum()-ler('fase4/sih_municipios').alta_na_propria.sum())/(ler('fase4/sih_municipios').internacoes_residentes.sum()-ler('fase4/sih_municipios').alta_residentes.sum())))}}% das de média complexidade. Metade do valor da quimioterapia e da radioterapia sem internação está em {{V('fase4/apac_resumo','cidades_para_50pct',servico='oncologia')}} cidades.
- **A prefeitura raramente é a dona do hospital.** {{V('fase4/sih_gestor','pct_de_todas',grupo='Administração Pública Municipal')}}% das internações são em hospitais municipais, {{V('fase4/sih_gestor','pct_de_todas',grupo='Administração Pública Estadual*')}}% em estaduais e {{V('fase4/sih_gestor','pct_de_todas',grupo='Entidades*')}}% em entidades sem fins lucrativos.

**Comparação com outros estudos.** O Ipea registrou 29,3% de internações fora do município em 2015 [17]. Esse número é só de média complexidade, então o par correto em 2024 é o de média complexidade acima, não o total de {{V('fase4/sih_faixas','pct_fora',faixa='Brasil')}}%. O Ieps mediu saídas da região de saúde, um recorte maior: de 11,3% em 1999 para 15,3% em 2019 [18].

**O par entre Estados é estimado.** O TabNet não publica de onde para onde vão as internações entre Estados, que são {{V('fase4/sih_faixas','pct_outro_estado',1,faixa='Brasil')}}% do total. A estimativa fecha com todos os totais, mas acerta o par de cidades em só {{V('fase4/sih_validacao_matrizes','no_lugar_certo_pct',matriz='corrigida*')}}% dos casos. Os resultados nacionais não dependem disso; o saldo de uma cidade específica depende.

## 5.2 Estudo e trabalho

- **Trabalho.** Em 2022, {{num(100*ler('fase4/base_regional').trab_fora_2022.sum()/ler('fase4/base_regional').ocupados_2022.sum(),1)}}% dos ocupados trabalhavam em outra cidade. Quem mais trabalha fora mora em cidades de 100 a 500 mil habitantes, em boa parte periferias metropolitanas.
- **Ensino superior.** {{fora('superior')}}% dos universitários do país estudavam em outra cidade em 2022, e {{fora('superior','até 5 mil')}}% dos que moravam em cidades de até 5 mil.
- **Ensino básico é a exceção.** As pequenas não dependem das vizinhas para a escola básica: {{fora('basica','até 5 mil')}}% dos alunos das de até 5 mil estudavam fora.

**Depender não é defeito.** Usar o hospital da vizinha pode ser a forma mais barata de atender. Por isso a classificação não entra em nenhuma nota de eficiência.

## 5.3 Quanto custam os moradores de cada cidade

A conta parte da despesa declarada e move do polo para a cidade do paciente a parte que atendeu gente de fora. **O que o SUS paga pela internação não é o custo dela** e serve só de peso. Somar esse repasse à despesa contaria o mesmo dinheiro duas vezes.

- **Quanto se move:** R$ {{V('fase4/sih_conferencia_realocacao','realocada_bi',1,cenario='principal',conta='bruto')}} bilhões por ano com a despesa hospitalar inteira, ou R$ {{V('fase4/sih_conferencia_realocacao','realocada_bi',1,cenario='principal',conta='líquido')}} bilhões descontando os repasses. As prefeituras gastam R$ {{V('fase4/conferencia_realocacao','despesa_total_bi',cenario='educação básica')}} bilhões por ano.
- **A diferença de gasto por porte resiste.** As cidades de até 5 mil passam de {{I('fase4/sih_custo_porte','dif_pct',d=0,sinal=False,pc='%',despesa='gasto',faixa='até 5 mil')}} para {{I('fase4/sih_custo_porte','dif_pct',d=0,sinal=False,pc='%',despesa='internações reais, bruto, principal',faixa='até 5 mil')}} a mais. Elas usam mais serviço fora do que prestam, e as de 20 a 50 mil também.
- **Os polos não aparecem bancando os vizinhos, na média.** Sem os repasses, gastam {{I('fase4/sih_polos_gasto','dif',d=0,medida='Saúde sem*',variavel='polo')}} reais por morador em saúde, em relação a cidades parecidas. Mas gastam menos também em educação, o que indica que diferem das outras em mais coisas.

Hospitais estaduais e federais não passam pela prefeitura e ficam fora de toda a conta.

# 6. Rankings

*Fase V. Associação. O intervalo junta o acaso dos indicadores e a escolha dos pesos; não é margem de erro oficial do IPS.*

## 6.1 Quanto confiar

{{T.confianca()}}

- **Dá para dizer quem está no alto e quem está embaixo,** quase nunca a posição exata. No IPS, {{num(100*X('fase5/resumo_confianca','sem posição definida',ranking='r1')/5570)}}% das cidades não têm nem o lado da lista definido.
- **O ranking de eficiência não serve para apontar cidades.** Em {{num(100*X('fase5/resumo_confianca','sem posição definida',ranking='r4')/5563)}}% delas a posição não fica definida.
- **Alto na capacidade fiscal não quer dizer rico.** {{V('fase5/porte_nos_rankings','pct_no_quinto_superior',ranking='r2',porte='até 5 mil')}}% das cidades de até 5 mil estão no quinto superior, por causa do FPM. Só com tributos próprios, é outro ranking (correlação de {{V('fase5/sensibilidade','spearman',2,ranking='r2',variante='só tributos próprios arrecadados')}}).

Os rankings completos, nacionais e estaduais, estão nas tabelas `ranking_1` a `ranking_5` do repositório.

![Confiança por ranking](figuras/fase5_f3_confianca_por_ranking.png)

## 6.2 As 20 primeiras do IPS

{{T.top20()}}

"s/d": sem contas de prefeitura. Porto Alegre aparece no fim por ter sido pedida; não está entre as 20.

- **Descontar o dinheiro altera pouco o topo; descontar as condições sociais, muito.** Das 18 com contas, 13 continuam entre as 20 com a capacidade fiscal descontada e só 2 quando se descontam também renda, pobreza e outras condições.
- **O que entra no índice pesa mais que o dinheiro.** Sem os dez indicadores sobrepostos, só {{V('fase5/sensibilidade','top20_mantidos',ranking='r1',variante='sem os 10*')}} das 20 ficam.

![Intervalos das 20 primeiras](figuras/fase5_f1_top20_intervalos.png)

## 6.3 As quatro cidades pedidas

- **Curitiba/PR, 6ª.** É a mais resistente das quatro ao dinheiro e ao uso regional (3ª e 2ª). Diante das suas condições sociais, muito melhores que a média, fica em 860ª. Há poucas cidades de fato parecidas com ela.
- **Presidente Lucena/RS, 13ª.** É a primeira do país sem os indicadores sobrepostos. O ponto fraco é o tamanho, {{num(3077)}} habitantes: o intervalo vai da 3ª à 219ª posição.
- **Alto Alegre/RS, 16ª.** É a posição menos firme das 20, da 7ª à 765ª. Com {{num(1800)}} habitantes, não teve homicídio nem violência notificada contra mulheres ou negros nos dados do índice. Zero notificação também pode ser falta de registro. Há outras duas cidades com o mesmo nome, em São Paulo e em Roraima.
- **Porto Alegre/RS, 352ª.** Tem capacidade fiscal quase igual à de Curitiba e 4,4 pontos a menos no IPS. As maiores distâncias estão em meio ambiente, segurança pessoal e conhecimento básico. O ajuste regional a leva de 301ª a 232ª, porque 42% das internações na cidade são de gente de fora.

A análise das 20, uma a uma, está na seção 3.2 do relatório da Fase V.

## 6.4 Porte e cidades parecidas

{{T.porte_rank()}}

Parte das cidades de cada porte que está no quinto superior. Se o porte não pesasse, seria perto de 20% em todas.

- **As grandes lideram a nota bruta.** Com condições sociais parecidas, todas as faixas ficam entre {{num(min(X('fase5/porte_nos_rankings','pct_no_quinto_superior',ranking='r3_condicoes',porte=f) for f in F3))}}% e {{num(max(X('fase5/porte_nos_rankings','pct_no_quinto_superior',ranking='r3_condicoes',porte=f) for f in F3))}}%.
- **Comparadas com 15 cidades estruturalmente parecidas,** {{num((ler('fase5/cidades_parecidas').situacao=='acima das parecidas').sum())}} ficam acima, {{num((ler('fase5/cidades_parecidas').situacao=='abaixo das parecidas').sum())}} abaixo e {{num((ler('fase5/cidades_parecidas').situacao=='sem diferença clara').sum())}} sem diferença clara.

# 7. O que o FPM a mais provoca

*Fase VI. Causal, sob hipóteses, na receita. Causal provisório na despesa e nos resultados sociais. Vale para cidades de cerca de 8,5 a 61 mil habitantes.*

## 7.1 O teste é viável?

O FPM sobe em degraus. Se as cidades logo abaixo e logo acima de um limite forem parecidas em tudo, menos no FPM, a diferença entre elas mostra o efeito do dinheiro. Isso exige que ninguém consiga escolher o lado em que fica.

{{T.densidade()}}

Quinze primeiros limites. Um p baixo indica acúmulo de cidades acima do limite.

![Acúmulo de cidades nos limites](figuras/fase6_f1_acumulo_nos_limites.png)

- **Com população contada há acúmulo; com população estimada, em geral não.** No Censo 2022 são {{V('fase6/densidade_por_ano','acima_2pct',fonte='Censo 2022')}} cidades até 2% acima e {{V('fase6/densidade_por_ano','abaixo_2pct',fonte='Censo 2022')}} até 2% abaixo. Outros estudos já tinham visto isso em censos anteriores [10, 11].
- **As estimativas de 2024 a 2026 parecem limpas e não são.** Partem do Censo 2022, e a sobra se deslocou para 2% a 6% acima dos limites: {{V('fechamento/c21_populacao','de_2_a_6pct_acima_dos_6_primeiros',ano_pop=2024)}}, {{V('fechamento/c21_populacao','de_2_a_6pct_acima_dos_6_primeiros',ano_pop=2025)}} e {{V('fechamento/c21_populacao','de_2_a_6pct_acima_dos_6_primeiros',ano_pop=2026)}} cidades, contra {{num(ler('fechamento/c21_populacao').query('2014<=ano_pop<=2021').de_2_a_6pct_acima_dos_6_primeiros.min())}} a {{num(ler('fechamento/c21_populacao').query('2014<=ano_pop<=2021').de_2_a_6pct_acima_dos_6_primeiros.max())}} nas de 2014 a 2021.
- **Os dados não dizem a causa do acúmulo.** Pode ser busca legítima de moradores que faltavam, contestação aceita ou registro indevido. Não autorizam acusar nenhum município.
- **Regras de transição.** Até 2018 o salto pago era de cerca de {{V('fase6/regras_transicao','salto_pago_pct',ano=2018)}}%. Com a Lei Complementar 165 caiu para {{num(ler('fase6/regras_transicao').query('2019<=ano<=2022').salto_pago_pct.min())}}% a {{num(ler('fase6/regras_transicao').query('2019<=ano<=2022').salto_pago_pct.max())}}%, e em 2024 para {{V('fase6/regras_transicao','salto_pago_pct',ano=2024)}}%.
- **O salto dura pouco.** Quem fica logo acima recebe {{num(100*(2.718281828**X('fase6/persistencia_do_salto','efeito_corrigido',anos_depois=0)-1))}}% a mais no ano, {{num(100*(2.718281828**X('fase6/persistencia_do_salto','efeito_corrigido',anos_depois=1)-1))}}% no seguinte e {{num(100*(2.718281828**X('fase6/persistencia_do_salto','efeito_corrigido',anos_depois=2)-1))}}% dois anos depois.
- **Características anteriores.** Nas estimativas aceitas, nenhuma diferença entre os lados resiste à correção por vários testes.
- **Outras regras nos mesmos lugares.** Os tetos de salário de vereador mudam em 10 mil e 50 mil habitantes, perto de limites do FPM, e o máximo de cadeiras, em 15 mil e 30 mil [9]. É o problema de tratamentos sobrepostos descrito por Eggers e coautores [15]. Por isso tudo foi refeito sem três limites.

**Veredito.** O desenho é aceitável com as estimativas de 2013 a 2021, para efeitos de curto prazo nas contas. Com os Censos, é inviável. A população de 2021 tem um sinal fraco de acúmulo; sem ela, os resultados ficam próximos.

## 7.2 Para onde vai o dinheiro

{{T.fiscal()}}

Contas de 2014 a 2022, com IC de 95%. Só o salto no limite estava previsto. Os outros dois métodos foram acrescentados quando ele se mostrou impreciso.

- **A receita sobe nas três comparações, quase na mesma medida.** Boa parte é contábil, porque o FPM já é receita. O que o teste acrescenta é que não há sinal de queda do imposto próprio nem de perda de outros repasses.
- **Administração e Legislativo** crescem perto do ritmo do resto. Não há sinal de que fiquem com a maior parte do dinheiro.
- **O investimento** é instável: só dentro dos períodos, {{S('fase6/despesa_entre_periodos','dentro',1,corte=2019,variavel='l_invest')}}%, sem se distinguir de zero.

![Salto no limite](figuras/fase6_f4_salto_no_limite.png)

## 7.3 Quanto sobe a despesa

**O sinal aparece em quase todos os modelos. O tamanho não está definido.**

{{T.familia()}}

Efeito de 10% a mais de FPM na mesma cidade. A lista inteira, com todos os modelos testados, está na seção 6.1 do relatório da Fase VI.

- **O conjunto fica acima dos dois períodos** porque a comparação entre 2014 a 2018 e 2019 a 2022 dá valores maiores ({{S('fase6/despesa_entre_periodos','entre',1,corte=2019,variavel='l_desp')}}%).
- **Três explicações não se separam:** resposta lenta ao dinheiro, troca do plano de contas em 2018 e a proteção da Lei Complementar 165 a partir de 2019. Comparando só anos vizinhos, nenhuma das duas viradas se distingue das demais (p de {{V('fechamento/c12_pares','p_contra_os_outros',2,variavel='l_desp',par='2017-2018')}} e {{V('fechamento/c12_pares','p_contra_os_outros',2,variavel='l_desp',par='2018-2019')}}).
- **Somando três anos,** o do degrau e os dois seguintes, o modelo do conjunto dá {{I('fase6/despesa_defasagens','soma',variavel='l_desp',modelo='nível')}}%, e o que só compara dentro dos períodos, {{I('fase6/despesa_defasagens','soma',variavel='l_desp',modelo='dentro dos períodos')}}%.
- **Um teste simples de validade falhou.** O degrau de hoje aparece associado a uma receita {{S('fase6/despesa_antecipacao','efeito_10pct',1,variavel='l_rec',reta_propria=False,com_degrau_anterior=False)}}% maior no ano anterior. Com o degrau do ano anterior no modelo, ou com uma reta própria para cada cidade, a associação deixa de se distinguir de zero.
- **No sorteio local,** numa faixa de 1% em torno do limite, o p da despesa vai de {{V('fase6/aleatorizacao_local','p_agrupado',3,variavel='l_desp')}} a {{V('fase6/aleatorizacao_local','p_permutacao',2,variavel='l_desp')}} conforme a forma de sortear. O da receita fica abaixo de 0,01 em todas.

**Quantos testes foram feitos.** Nos três métodos são {{V('fase6/familias_de_testes','testes',familia='os três juntos')}} resultados fiscais, e {{V('fase6/familias_de_testes','resistem_a_holm',familia='os três juntos')}} resistem à correção conjunta. Nenhum deles vem do salto, o único método previsto.

## 7.4 Melhora os resultados sociais?

{{T.social()}}

"p corrigido" leva em conta 15 testes. "Efeito que seria visto" é o menor que o desenho detectaria com boa chance.

![Efeito de 10% a mais de FPM](figuras/fase6_f5_efeito_de_10pct.png)

- **Não detectado.** Nenhum resultado melhora de forma que resista à correção. Os dados são pouco compatíveis com ganhos acima de 0,33 ponto no IPS para cada 10% de FPM. Ganhos menores ou lentos continuam possíveis.
- **Escolas.** Na mesma cidade, de 2015 a 2021, 10% a mais de FPM se associa a {{I('novos_dados/ideb_fpm','efeito_10pct',d=3,etapa='iniciais',papel='principal')}} ponto no Ideb dos anos iniciais e a {{I('novos_dados/ideb_fpm','efeito_10pct',d=3,etapa='finais',papel='principal')}} nos finais. Nenhum passa na correção. Cinco de 16 recortes secundários são positivos, o que deixa uma hipótese para testar.
- **Proporção.** Dez por cento de FPM são só de 2% a 3% da receita dessas cidades.

## 7.5 O que este desenho não alcança

**As minicidades.** Não existe degrau abaixo de 10.188 habitantes. As cidades do interior até esse tamanho recebem o mesmo coeficiente, então não há com quem comparar as de 2 ou 5 mil. O efeito do FPM nelas segue sem resposta.

## 7.6 Comparação com outros estudos

{{tab(["Estudo","Período e desenho","O que encontrou","Em relação ao Federa"],[["Litschig e Morrison [12]","1982 a 1985, limites do FPM","Cerca de 20% a mais de despesa em quatro anos, 7% a mais de escolaridade, 4 pontos a menos de pobreza","Achou ganho social. O salto era maior e durou mais"],["Brollo e coautores [13]","Anos 2000, limites do FPM","Receita e despesa sobem; mais casos de corrupção em auditorias; queda de tributos locais, com ressalva dos autores sobre o dado","O Federa não detecta queda de tributos próprios. Não estudou corrupção"],["Corbi e coautores [14]","1999 a 2014, limites do FPM","Receita e despesa sobem, sem salto em tributos locais nem em outros repasses; efeito positivo no emprego local","Coincide nas contas. O Federa não mediu emprego"],["Araujo e Mattos [10]","Censos de 1991, 2000 e 2010","Acúmulo de cidades acima dos limites nos censos; não nas estimativas, com exceções admitidas em nota","Coincide. O Federa acrescenta o Censo 2022"]],[3.3,3.6,5.6,4.5],["e"]*4)}}

Período, tamanho do salto e fontes diferem entre os estudos, então eles não servem para confirmar nem para desmentir uns aos outros ponto a ponto.

# 8. Contrafactuais

*Fase VII. Simulação condicional, com o total do fundo parado no valor de 2025. Não é previsão.*

## 8.1 Outras regras para o FPM

**Necessidades (cenário 2).** Um terço do peso vai para a população, um terço para os moradores com até meio salário mínimo e um terço, em partes iguais, para crianças, idosos, falta de saneamento e analfabetismo. Esses pesos são escolha do estudo; por isso também foram sorteados. Os cenários 2b e 2c dão às pequenas o benefício da dúvida: tratam o gasto extra medido na seção 4 como se fosse todo, ou metade, custo inevitável.

{{T.regras()}}

Reais de 2025. Em {{V('fase7/fpm_resumo','nao_pagam_adm_e_camara',cenario='FPM de 2025*')}} cidades, hoje, receita própria mais FPM não pagam administração e Câmara.

{{T.por_faixa()}}

- **Nos cenários desta fase, as cidades de até 5 mil sempre perdem.** O menor corte vem do teto de quatro vezes a média por habitante. Nos três primeiros cenários da Fase II, que só mexem em proteções, degraus ou cotas estaduais, elas ganham de 1% a 3%.
- **Trocar de uma vez seria brusco.** No cenário 2, {{V('fase7/fpm_resumo','perdem_mais_20pct_receita',cenario='2. *')}} cidades perderiam mais de 20% da receita bruta.
- **O Fundeb altera pouco a conta.** A retenção equivale a {{V('fase7/fpm_fundeb','retencao_pct_do_fpm',1,cenario='2. *')}}% do FPM creditado e é devolvida por matrícula dentro do Estado. Só {{V('fase7/fpm_resumo','muda_de_sinal',cenario='2. *')}} cidades trocam de lado no cenário 2.

![Quem ganha e quem perde com pesos sorteados](figuras/fase7_f4_mapa_quem_ganha.png)

**Com os pesos sorteados 8 mil vezes,** a queda das de até 5 mil vai de {{num(-X('fase7/fpm_sorteio_pesos','var_ate5mil_max',custo_de_escala='de zero*'))}}% a {{num(-X('fase7/fpm_sorteio_pesos','var_ate5mil_min',custo_de_escala='nenhum'))}}%. O quinto mais pobre da população ganha em {{V('fase7/fpm_sorteio_pesos','mais_pobre_ganha_pct_sorteios',custo_de_escala='de zero*')}}% dos sorteios: depende do peso dado à pobreza.

**Quanto custo extra justificaria o valor atual?** A tabela mostra por quanto o custo extra medido nas pequenas teria de ser multiplicado para que elas recebessem, por cada critério, o que já recebem. Se o medido bastasse, o número seria 1.

{{T.empate()}}

**Em nenhum critério o custo medido basta.** O que sustenta o valor atual é um piso por cidade. Para empatar, uma parte igual para cada município teria de levar de {{V('fase7/fpm_outros_criterios','fatia_do_fundo_para_empatar_pct',criterio='Parte igual*',custo_de_escala='inteiro')}}% a {{V('fase7/fpm_outros_criterios','fatia_do_fundo_para_empatar_pct',criterio='Parte igual*',custo_de_escala='nenhum')}}% do fundo, ou de R$ {{V('fase7/fpm_outros_criterios','valor_por_cidade_para_empatar_mi',1,criterio='Parte igual*',custo_de_escala='inteiro')}} a {{V('fase7/fpm_outros_criterios','valor_por_cidade_para_empatar_mi',1,criterio='Parte igual*',custo_de_escala='nenhum')}} milhões por cidade. Território e população rural não alteram a conclusão.

Isso é sobre a distribuição do dinheiro. Não diz que ele seja mal gasto, nem que cortá-lo seja boa política.

## 8.2 Reduzir a diferença aos poucos

{{T.gradual()}}

Alvo: cenário 2c. "Ninguém perde" é manter o valor corrigido pela inflação; quem está acima do alvo deixa de participar do crescimento do fundo.

- **De 2018 a 2025 o FPM cresceu {{num(100*((X('fase7/fpm_crescimento_real','fpm_real_bi',ano=2025)/X('fase7/fpm_crescimento_real','fpm_real_bi',ano=2018))**(1/7)-1),1)}}% ao ano acima da inflação,** com quedas no meio e parcelas extras criadas no período. Nada garante que se repita.
- **O fim é lento.** Com 2% ao ano, a cidade mediana entre as que estão acima do alvo levaria {{V('fase7/gradual_tempo_ate_igualar','anos_mediana_quem_perderia',crescimento_real_pct=2.0,destino='necessidades com metade*')}} anos para chegar a ele.

![Redução gradual](figuras/fase7_f3_reducao_gradual.png)

## 8.3 Economia no papel e economia realizável

Três contas costumam aparecer como se fossem uma. A **contábil** supõe que o grupo gastaria, por habitante, como uma cidade do tamanho somado. A conta **com a mesma receita** lembra que, ao se juntarem, as cidades somam população e receita. A **realizável** só conta o que cabe no tempo, com saída gradual de pessoal e custo de transição.

{{T.dobrar()}}

Quanto cai o gasto por habitante quando uma cidade de até 30,6 mil dobra de tamanho. **Mais da metade do ganho de escala aparente acompanha o dinheiro, não só o tamanho.** Valor negativo é encarecimento.

## 8.4 Compartilhar estruturas administrativas

Cidades vizinhas do mesmo Estado dividem contabilidade, compras, pessoal e sistemas. Prefeitos, secretários e Câmaras continuam.

{{T.compartilhar()}}

R$ bilhões por ano, com a faixa de 90% dos sorteios. O 1º e o 10º ano são valores realizáveis.

O ganho é positivo a partir de alguns anos, mas pequeno, e no primeiro ano o mais provável é não economizar. Nenhuma cidade perde FPM. Uma revisão de 18 estudos internacionais encontra vantagem de custo na cooperação quando a população é pequena [19]. Nenhum estudo sobre a administração de consórcios brasileiros foi encontrado.

## 8.5 Fundir municípios

**Não há previsão.** Nenhuma fusão destas cidades foi observada. As contas abaixo respondem a perguntas diferentes, não se somam e não se confirmam. Referem-se à fusão das cidades de até 5 mil habitantes com a vizinha mais próxima do mesmo Estado.

{{T.fusao()}}

![Contábil e realizável](figuras/fase7_f5_contabil_e_realizavel.png)

**Por regra de fusão:**

{{T.fusao_regras()}}

A PEC 188/2019, que serve aqui só como exemplo de regra, foi arquivada em dezembro de 2022 [24]. A simulação extingue 1.237 cidades por essa regra; a Confederação Nacional de Municípios estimou 1.217 em 2019 [25].

**Quando a economia some:**

{{T.limiares()}}

- **Os serviços podem encarecer.** Igualar a remuneração dos permanentes à da sede, sem reduzir ninguém, custaria R$ {{V('novos_dados/rais_salarios','custo_mi',1,0.001,recorte='Todas*',regra='Ao valor da sede, sem*')}} bilhão por ano; ao maior valor do grupo, R$ {{V('novos_dados/rais_salarios','custo_mi',1,0.001,recorte='Todas*',regra='Ao maior*')}} bilhões. São contas condicionais, que não podem ser subtraídas da economia simulada.
- **Distância.** Pela rede de transporte público de 2016, {{V('novos_dados/deslocamento_resumo','valor',medida='pop_mais_de_60min_pct')}}% dos moradores absorvidos ficariam a mais de uma hora da nova sede.
- **O FPM perdido não é economia.** Duas cidades de coeficiente 0,6 viram uma de 0,6, e a diferença vai para outras do mesmo Estado. Em 780 de 828 fusões, a perda de FPM supera a economia do cenário com serviços sem mudança.

**O caminho contrário.** Lima e Leite [23] compararam áreas que viraram município nos anos 1990 com áreas que tentaram e não conseguiram:

{{T.emancipacao()}}

Isso não diz quanto uma fusão economizaria. Parte do gasto maior segue o FPM, parte pode ser serviço que antes faltava, e desfazer uma cidade não é o contrário de criá-la. **Fora do Brasil,** a reforma da Dinamarca reduziu o custo administrativo [20], mas não o gasto total [21]; na Saxônia, unir distritos grandes não reduziu o gasto [22].

## 8.6 Compensar os polos regionais

{{T.polos()}}

- **É troca de mãos, com soma zero,** e as menores e mais pobres pagam em todas as versões.
- **A versão 6b contaria dinheiro duas vezes,** porque parte da despesa já foi paga pelo SUS e pelo Estado.
- **Só 84 dos 412 polos** gastam mais recurso próprio em saúde que cidades parecidas. Falta base para uma compensação geral; os 84 casos merecem exame.

## 8.7 Proporção

A despesa das prefeituras é de R$ {{V('fase7/economias_quadro','despesa_municipal_bi',simulacao='2. *')}} bilhões por ano. Compartilhar estruturas até 20 mil habitantes renderia {{V('fase7/economias_quadro','realizavel_pct_da_despesa_municipal',2,simulacao='4. Compartilhar: até 20 mil hab., grupos*')}}% disso no décimo ano. Fundir todas as cidades abaixo de 20 mil, {{V('fase7/economias_quadro','realizavel_pct_da_despesa_municipal',2,simulacao='5. Fundir: Todas até 20 mil*')}}%, e só se os serviços não encarecerem. Nenhum cenário simula efeito social, porque a Fase VI não dá base para isso.

# 9. Síntese

**As duas hipóteses de partida.** Que cidade pequena seja ineficiente não foi demonstrado, nem afastado: ela gasta mais por morador, e o motivo não é identificável com estes dados. Que cidade grande seja eficiente também não encontrou apoio: o gasto por morador quase para de cair perto de 50 mil habitantes, e com o mesmo gasto o resultado não é maior.

{{tab(["Pergunta","Resposta","Classe","Firmeza"],[["As minicidades são muito beneficiadas pelo FPM?","Sim: 5 vezes a fatia delas na população","Fato descritivo","Alta"],["Pobreza, necessidades e custo extra explicam isso?","Não, em nenhum sorteio de pesos","Simulação condicional","Alta"],["Cidade pequena gasta mais por morador?","Sim, 85% a mais até 5 mil habitantes","Associação","Alta"],["Com o mesmo gasto, entrega menos?","Não detectado; um dos métodos discorda","Associação","Média"],["Os hospitais das vizinhas explicam o gasto maior?","Não","Associação","Boa"],["O ranking do IPS mostra a ordem real?","Não; mostra faixas","Associação","Boa"],["FPM a mais aumenta a receita?","Sim; boa parte é contábil","Causal, sob hipóteses","Alta na direção"],["Aumenta a despesa?","Provável; o tamanho depende do modelo","Causal provisório","Média"],["Vai sobretudo para a administração?","Sem sinal disso","Causal provisório","Média"],["Melhora os indicadores sociais?","Não detectado; ganhos pequenos ou lentos são possíveis","Causal provisório","Baixa"],["Dividir por habitante ajuda os mais pobres?","Não; o quinto mais pobre perderia 37%","Simulação condicional","Alta"],["Fundir pequenas economiza o que o papel indica?","Não; quanto economizaria, não se sabe","Simulação condicional","Baixa"],["O dinheiro das minicidades é mal gasto?","Sem resposta","Não identificado","Nenhuma"]],[6.2,5.4,3.3,2.1],["e"]*4)}}

Firmeza. Alta: aparece em todos os métodos ou anos testados. Boa: na maioria. Média: em parte, ou só descarta efeitos grandes. Baixa: o valor depende de suposições sem dado público.

**Há perguntas que dado nenhum decide.** Se cada cidade deve ter um mínimo garantido ou cada morador deve valer o mesmo; quanto deve pesar a pobreza; quem arca com a transição. O estudo mostra o que cada escolha custa e quem ela atinge.

# 10. Análise de sensibilidade

A tabela reúne as verificações de todas as fases. "Resiste" quer dizer que a conclusão se manteve nas variações testadas, não que esteja livre das limitações da seção 12. A mesma lista está em `analise_de_sensibilidade.csv`.

{{T.sensibilidade()}}

**O que mais depende de escolha:** o tamanho do efeito do FPM na despesa, a economia de uma fusão, a lista exata das 20 primeiras do IPS e qualquer posição de eficiência.

# 11. Registro de hipóteses

Situação depois da auditoria. A lista completa também está em `registro_de_hipoteses.csv`.

## 11.1 Rejeitadas, sem apoio ou não confirmadas

{{T.hipoteses(neg=True)}}

## 11.2 As demais

{{T.hipoteses(neg=False)}}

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

{{tab(["Bloqueio","Situação"],[["Nove meses ausentes no portal de transferências do Tesouro","Resolvido: outra série oficial traz todos os meses"],["Planilhas do TCU com coeficientes por cidade","Resolvido em 29/12/2026: abriram e confirmaram os coeficientes deduzidos"],["Registros do SIH por FTP","Resolvido em 29/12/2026: usados só para validar a matriz"],["Ideb por município e Rais","Resolvido em 30/12/2026"],["Destinos do Censo 2022","Aberto: exige conta Gov.br e termo de responsabilidade"],["Registros completos do SIA (alta complexidade sem internação, de cidade para cidade)","Aberto: só há totais por cidade"],["Contas de 2026","Aberto: ainda não publicadas"],["57 indicadores do IPS no repositório público","Ficam fora por direitos do instituto; um programa os recompõe a partir do site oficial"],["Infraestrutura pública","Resolvido em 1º/01/2027: equipamentos por dono (seção 2.5)"],["Arquivo original do Censo Escolar, no site do Inep","Aberto: o endereço não abre no ambiente usado. O IBGE republica a contagem por etapa e dono, usada aqui; falta o total de escolas sem repetir etapa"]],[9.5,7.5],["e","e"])}}

# 13. O que está em aberto

**1. Infraestrutura pública: definida e medida.** Em 1º/01/2027 ficou decidido que são os equipamentos por dono (seção 2.5). Falta usá-la: ela não entrou nos modelos. A pergunta mais natural é se o gasto por morador muda quando a cidade mantém hospital ou anos finais próprios. Seria uma análise nova, decidida depois de ver os resultados, e teria de ser marcada como exploratória.

**2. Margem de equivalência: decidida.** A auditoria deixou aberta a pergunta "que diferença é pequena demais para importar?". Em 30/12/2026 ficou decidido não adotar margem. A consequência é que o projeto nunca declara efeito zero.

**3. Confirmação com dados novos.** O protocolo está escrito, mas as contas de 2026 não existem e a população de 2026 ainda carrega o acúmulo do Censo.

**4. Escolhas de valor.** Mínimo por cidade ou valor por morador, peso da pobreza e ritmo da transição são decisões políticas.

# 14. Como reproduzir

O repositório é `GustavoDMentz/projeto-federa`, no GitHub. Cada fase tem um programa (`code/run_phase1.py` a `run_phase7.py`), e as tabelas ficam em `processed/`, em Parquet e CSV.

- **Integridade.** Em 1º/01/2027, a conferência do manifesto numa cópia nova encontrou 1.322 arquivos, nenhum divergente, ausente ou fora da lista (`python3 -I code/gerar_manifesto.py --conferir`).
- **Testes.** O registro do repositório, de 30/12/2026, traz 113 de 114 aprovados. O que falta depende dos indicadores do IPS, que não são redistribuídos. Eles não foram executados de novo para este relatório.
- **Este documento.** O programa `relatorio_unico.py` lê os números de {{num(len({u[0] for u in USOS}))}} tabelas e para se alguma linha não existir. Rodar de novo depois de uma correção atualiza o texto. Parte das contagens e dos valores citados de relatórios de fase, leis e estudos foi escrita à mão.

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

{{tab(["Entregável","Situação em 1º/01/2027","Onde"],[["Base nacional em Parquet e CSV","Pronta: 5.571 cidades e 280 colunas, fora os 57 indicadores do IPS, que entram com um programa próprio","`processed/base_municipal_consolidada`"],["Infraestrutura pública por dono","Pronta: 5.571 cidades, com dicionário, lacunas e conferência","`processed/infraestrutura/`"],["Código reproduzível","Pronto","`code/`"],["Manifesto de fontes e hashes","Pronto e conferido","`manifest/`"],["Relatório técnico com referências","Este documento, mais os de cada fase","`relatorio_tecnico_federa`"],["Relatório executivo","Pronto","`relatorios/executivo/`"],["Painel com mapas e rankings","Pronto no repositório, na versão corrigida; sem teste em navegador real","`relatorios/painel/`"],["Fichas dos municípios","Prontas: um PDF por cidade, entregues à parte","`fichas/`, fora do repositório por enquanto"],["Análise de sensibilidade","Reunida neste documento","Seção 10 e CSV"],["Limitações e hipóteses rejeitadas","Reunidas neste documento","Seções 11 e 12 e CSV"]],[4.6,7.9,4.5],["e"]*3)}}

## A.2 Onde cada pergunta é respondida

{{tab(["Fase","O que o projeto pediu","Seção","Situação"],[["I","IPS completo, contas, FPM, transferências, população, renda, PIB, pobreza, idade","2","Feito"],["I","Infraestrutura pública estadual, federal e municipal","2.5","Feito, como equipamentos por dono"],["II","Sete perguntas sobre federalismo fiscal","3.2","Feito"],["II","Cenários com o mesmo montante nacional","3.3 e 8.1","Feito"],["III","Regressões, modelos aditivos, hierárquicos e espaciais","4.1 e 4.2","Feito"],["III","DEA e SFA, com intervalos e estabilidade","4.4","Feito"],["IV","Matrizes de origem e destino, alta complexidade, trabalho e estudo","5.1 e 5.2","Feito; par entre Estados estimado e alta complexidade sem internação só por totais"],["IV","Custo dos residentes, sem dupla contagem","5.3","Feito"],["V","Cinco rankings, nacionais e estaduais, com incerteza","6.1","Feito"],["V","As 20 primeiras e as quatro cidades","6.2 e 6.3","Feito"],["VI","Viabilidade da regressão descontínua e seus testes","7.1","Feito: viável em parte"],["VI","Resultado social ou gasto administrativo","7.2 a 7.4","Feito, com conclusão provisória"],["VII","Seis contrafactuais, contábil separado de realizável","8","Feito"]],[1.2,8.0,2.4,5.4],["e"]*4)}}

# Anexo B. Correções a fazer nos relatórios anteriores

Achadas ao montar este documento. Nenhuma altera uma conclusão. As correções 1 e 5 estão prontas para entrar no repositório junto com este documento; as demais ficam anotadas.

1. **Fase VII, seção 2.3: tabela errada.** No lugar da tabela sobre quanto custo extra justificaria o FPM atual, o arquivo publicado repete a das emancipações (seção 6.4). A causa é uma variável reaproveitada no programa. O texto em volta está certo. A tabela correta é a da seção 8.1 daqui.
2. **Fase IV, seção 2: comparação com o Ipea.** Os 29% do Ipea são só de média complexidade e aparecem ao lado do total de 36%. O par correto de 2024 é 34%.
3. **Fase IV, tabela `resumo_faixas` e gráfico de dependência por porte:** as parcelas de quem estuda e trabalha fora foram ponderadas pela população de cada cidade, não pelo número de estudantes ou de ocupados. No ensino superior, o gráfico e a tabela dão 36% para o país, e o texto, 28%. O texto está certo, e é a conta usada aqui.
4. **Fase VI, referência 6:** consta como não consultada. Foi consultada agora, na versão dos autores.
5. **Fase VII, seção 12:** a lista do que falta ficou desatualizada com este documento.
6. **Painel publicado no claude.ai:** é anterior às correções. Os arquivos corrigidos estão no repositório.
