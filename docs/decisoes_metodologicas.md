# Decisões metodológicas — Fase I

1. **Chave:** código IBGE de 7 dígitos da API de localidades (5.571 municípios).
2. **Fontes sem código IBGE** (IPS e Tesouro Transparente) são ligadas por nome + UF normalizados
   (sem acentos, caixa, pontuação). Divergências:
   - IPS: 6 grafias/nomes ligados por tabela explícita `code/federa/ips_correspondencia_nomes.csv`
     (cada um era o único sem par na sua UF). Sem nota: Boa Esperança do Norte/MT (também ausente no relatório do IPS).
   - Tesouro: 27 grafias ligadas por similaridade ≥ 0,85 dentro da UF, só entre municípios ainda sem par
     (`interim/tesouro_correspondencia_nomes_auto.csv`); 6 nomes antigos ligados por cobertura mensal
     exatamente complementar (`interim/tesouro_correspondencia_complementar.csv`). 21 nomes antigos
     (2019-2021) e 2 nomes persistentes ficaram sem ligação (`interim/tesouro_transferencias_auditoria_ligacao`).
3. **Deflação:** IPCA (SGS 433), índice encadeado, média anual; **R$ médios de 2025**. Ano sem 12 meses fica sem fator.
4. **Médias plurianuais:** 2019-2025 e 2023-2025, só anos observados, com nº de anos ao lado. Nenhuma imputação.
5. **População por ano:** estimativas do IBGE (2019-2021, 2024-2025) e Censo 2022 em 2022; **2023 fica ausente**
   (o IBGE não publicou estimativa). Há quebra de nível entre as estimativas pré-Censo e o Censo
   (ex.: Porto Alegre 1,49 mi em 2021 → 1,33 mi em 2022); per capita antes e depois de 2022 não é diretamente comparável.
6. **Convenções do SIDRA:** "-" = zero absoluto (convertido para 0); "..", "...", "X" = ausente.
7. **Pobreza (proxy):** parcela de moradores com renda domiciliar per capita até 1/4 e até 1/2 salário mínimo
   (Censo 2022), incluindo "sem rendimento". Não é a linha de pobreza do CadÚnico.
8. **FPM do Tesouro Transparente:** mês de referência lido das colunas ANO/Mês (o nome do arquivo às vezes
   indica outro mês); linhas idênticas repetidas entre arquivos contadas uma vez; total anual só para anos
   com os 12 meses no portal (2019 e 2021). O valor é o creditado no item FPM/FPM; **não** é tratado como FPM bruto.
9. **PIB:** deflacionado pelo IPCA, como pede o projeto (não pelo deflator do PIB).
10. **IPS entre edições:** o site e o relatório metodológico avisam que 2024, 2025 e 2026 não são estritamente
    comparáveis; a base usa só a edição 2026.
11. **Despesas (DCA):** estágio liquidado; receitas: brutas realizadas, com deduções em colunas próprias;
    subcontas descartadas quando a conta-mãe também casa com a regra (evita dupla contagem).
12. **Intraorçamentárias:** nas despesas por natureza (Anexo I-D) os agregados 3.0/3.1/4.0 **incluem**
    as intraorçamentárias (linhas …91…); por isso a base traz `desp_intra_liq` e `desp_pessoal_intra_liq`
    e o total do Anexo I-E sem intraorçamentárias (`desp_total_exceto_intra_liq`). As despesas por função
    vêm só do bloco "exceto intraorçamentárias". Receitas intraorçamentárias (7.x/8.x) ficam de fora.
13. **FPM na DCA:** `fpm_bruto` = conta-mãe "Cota-Parte do FPM" (receita bruta realizada, inclui as cotas
    extraordinárias de 1%); `fpm_liquido` = bruto − dedução FUNDEB − outras deduções do FPM.
14. **Linha ausente na DCA** fica ausente na base (não vira zero): a ausência pode ser falta de lançamento ou zero.

# Decisões metodológicas — Fase II (28/12/2026)

1. **FPM:** fonte principal passa a ser "FPM por município" (Tesouro, Transferências Obrigatórias da União): todos os meses, 5.570 municípios,
   valor creditado (líquido de FUNDEB, com as parcelas de 1%). Mediana DCA ÷ Tesouro = 1,000 em 2019-2025. O FPM bruto da DCA só entra na razão FPM ÷ receita corrente.
2. **Ligação de nomes:** além das tabelas da Fase I, 17 nomes antigos ou grafias em `code/federa/tesouro_correspondencia_fase2.csv`; conferidos pela igualdade com o FPM líquido da DCA de 2024 (exceto Tabocão/TO, sem DCA para conferir naquele ano).
3. **População do coeficiente:** a que o IBGE enviou ao TCU no ano anterior (Censo 2022 para o FPM de 2024). 2023 fica fora por ter tido duas regras no ano.
4. **Coeficiente implícito:** crédito anual ÷ valor da cota de coeficiente 1,0 no Estado; a cota é o valor mais frequente (janela de 0,3%) de crédito ÷ coeficiente legal. "Igual à regra" = diferença menor que 1%.
5. **Declarações anômalas:** DCA do ano ignorada quando receita corrente ou despesa total fica abaixo de 1/3 ou acima de 3 vezes a mediana real do próprio município (91 casos listados em `declaracoes_anomalas_excluidas`). Receita própria negativa é ignorada.
6. **Faixas de população** seguem limites do FPM (10.188, 16.980, 30.564, 50.940, 101.880, 156.216), com cortes extras em 5 mil e 500 mil. Classificação pela população de 2025.
7. **Capacidade fiscal:** receita tributária própria (perguntas 2 e 7); no cenário 7, própria + transferências correntes do Estado.
8. **Regressões:** log, efeitos de Estado, erros agrupados por Estado; painel com efeitos de município e ano, erros agrupados por município. Todas descritivas.
9. **Parte fixa do custo administrativo:** regressão quantílica (10% e mediana) do gasto em administração + Legislativo contra população, até 20 mil habitantes; intervalo por bootstrap (200 repetições, semente fixa).
10. **Cenários:** repartem o total creditado em 2025; dados de receita de 2025 ou, na falta, de 2024 em reais de 2025. Município sem o dado exigido mantém o FPM atual e sai do rateio.

# Decisões metodológicas — Fase III (28/12/2026)

1. **Resultado:** três medidas (IPS publicado; IPS sem os 10 indicadores sobrepostos; serviços municipais, com 10 indicadores). Pesos recuperados por regressão dos componentes publicados nos indicadores normalizados com os limites oficiais.
2. **Gasto:** despesa total exceto intraorçamentárias por habitante, média 2019-2025 sem 2023 e sem as 91 declarações anômalas da Fase II. Sensibilidade: sem previdência e encargos; janela 2023-2025.
3. **Controles:** Censo 2022 (renda mediana, pobreza, densidade, urbanização, 0-14 e 65+), Censo 2010 (condições anteriores), população e Estado.
4. **Inferência:** erros agrupados e reamostragem por região geográfica intermediária do IBGE.
5. **Modelo aditivo:** P-splines cúbicas (14 bases, penalidade de 2ª ordem), suavidade por validação cruzada generalizada, 500 reamostragens.
6. **Espacial:** 6 vizinhos mais próximos (sensibilidade: 10). Teste de Moran antes; depois, erro espacial e Durbin por máxima verossimilhança.
7. **DEA:** retornos variáveis, 3 insumos e 3 resultados por habitante, duas orientações; 2ª etapa por regressão truncada com bootstrap; ordem-m com m = 100 (50 e 300 na sensibilidade).
8. **SFA:** principal com ineficiência exponencial (menor AIC que a meia-normal simples); meia-normal, normal truncada e variância por porte registradas em `sfa_modelos`.
9. **Posições:** 200 reamostragens. DEA: 40% dos municípios como referência, sem reposição. SFA: regiões inteiras, mais o sorteio da ineficiência dado o erro composto.

# Decisões metodológicas — Fase IV (28/12/2026)

1. **Matriz de saúde:** percentuais da REGIC 2018 (Q3 baixa e média, Q4 alta complexidade). "Procura" = população de 2022 da origem × percentual do destino. Não é número de pacientes.
2. **Anos separados:** REGIC 2018, MUNIC 2021, Censo 2010 (com destino) e Censo 2022 (sem destino) ficam em tabelas ou colunas com o ano no nome.
3. **Censo 2010:** estudo por nível (básico = creche a fundamental e alfabetização; médio; superior) e trabalho com retorno diário ou não. Fluxo publicado só com 5 ou mais registros; os totais por município usam todos.
4. **Polo regional:** procura ≥ 50 mil habitantes e ≥ 0,25 por morador, na alta complexidade. Sensibilidade com 9 combinações.
5. **Presta ou depende:** saúde, ensino superior e trabalho; precisa de dois sinais no mesmo sentido e nenhum contrário. Limites: 10 pessoas por mil habitantes no trabalho e 2 por mil no estudo.
6. **Custos:** realocação da despesa declarada, com soma nacional constante. Remuneração do SUS nunca é somada à despesa. Versão bruta e versão líquida de repasses (atenção especializada, Estado e outros municípios).
7. **Parcela que se interna fora:** suposição calibrada a 23,3%, 29,3% e 45% no total, com pesos 4 : 1 : 0,5 entre cidades sem parto hospitalar, com parto que enviam e com parto que não enviam; teto de 95%.
8. **Educação:** despesa do ensino básico (12.361, 365, 366, 367, 368) repartida pelos alunos da rede pública de 2010. **Serviços urbanos:** funções 06, 15 e 26, com o trabalhador de fora valendo 1/3 de morador.
9. **Linha da DCA ausente** em declaração entregue conta como zero só nas contas de hospital e repasses; `anos_hosp` mostra em quantos anos a linha existiu.
10. **Diferença por porte:** mesma regressão, amostra e erros agrupados da Fase III; só a despesa muda.
11. **Internações reais (substitui o item 7 nos resultados principais):** SIH 2024, tabelas do TabNet. A cidade de cada hospital é deduzida das tabelas por microrregião; depois, uma consulta por cidade com hospital dá a residência dos pacientes. Conferido: total nacional e total de cada cidade do hospital iguais aos publicados.
12. **Entre Estados:** par estimado por ajuste proporcional às saídas e entradas publicadas, com peso inicial da REGIC e da distância. Não é publicado como dado.
13. **Peso das internações:** valor médio do SUS por complexidade, só como peso. Onde a prefeitura gere contratos, contam só os hospitais dela.
14. **Dependente:** 80% ou mais das internações fora. **Polo:** 2 mil ou mais internações de fora e 25% do total. **Fluxo publicado:** 5 ou mais internações; os menores são somados por origem.
15. **Presta ou depende, versão atual:** internações do SUS no lugar da REGIC (`sih_papel_regional`).

# Decisões metodológicas — Fase V (28/12/2026)

1. **Faixas:** cinco, pelo intervalo de 95% da posição (quinto superior ou inferior com segurança, acima ou abaixo do meio, sem posição definida). A segurança vale para cada cidade, não para todas juntas.
2. **Intervalo do IPS:** 1.000 sorteios. Acaso: 17 indicadores contados, Bayes empírico (gama, Estado e porte) e nova contagem de 5 anos. Pesos: dimensões, componentes e indicadores com coeficiente de variação de 25%; 10% e 50% em `folga_dos_pesos`.
3. **Exposição:** pessoas do Censo 2022 vezes 5. Conferido nos homicídios: a menor taxa não nula das cidades pequenas equivale a 1 caso em 5 anos.
4. **Capacidade fiscal:** tributos próprios + transferências correntes, menos deduções (Fundeb e outras), por habitante, reais de 2025, 2019-2025 sem 2023 e sem as declarações anômalas. Ano fora de 1/3 a 3 vezes a mediana da cidade é ignorado.
5. **Potencial de tributos:** regressão em PIB, composição, renda, pobreza, urbanização, densidade e população, sem efeito de Estado. Só alternativa.
6. **Ranking 3:** IPS menos o previsto por curva suave da capacidade (spline natural, 4 graus de liberdade). Versão 3b: mais população, condições de 2022 e de 2010. Regiões intermediárias reamostradas.
7. **Ranking 4:** média dos percentis do DEA e da SFA de resultado da Fase III. O DEA passou a sortear também os indicadores. Intervalo com os sorteios dos dois métodos juntos.
8. **Ranking 5:** como o 3, tirando da capacidade do polo a despesa hospitalar municipal com gente de fora (Fase IV, conta bruta, fator de 0,5 a 1,5 nos sorteios). Quem usa o vizinho não é cobrado.
9. **Cidades parecidas:** 15 vizinhas pela distância de Mahalanobis em 10 características, sem o IPS, com população de 1/3 a 3 vezes.
10. **Rankings estaduais:** mesmas notas e sorteios do nacional; só Estados com 5 cidades ou mais.

# Decisões metodológicas — Fase VI (29/12/2026)

1. **Variável de corte:** população enviada pelo IBGE ao TCU no ano anterior ao FPM. Distância relativa ao limite mais próximo. Cidades com nota judicial na planilha ficam fora.
2. **Limites:** principal com os oito primeiros (até 50.940), onde o FPM pesa mais; três e quinze na sensibilidade. Reserva (coeficiente 3,8 ou mais) e capitais fora.
3. **Anos aceitos:** populações de referência de 2013 a 2021. Contagem 2007, Censos 2010 e 2022 rejeitados por acúmulo; 2011 e 2012 herdam o de 2010; 2024 e 2025 partem do Censo 2022.
4. **Método do salto:** regressão linear local com viés corrigido (rdrobust), núcleo triangular, janela automática, erros agrupados por município, ajuste por Estado, ano, limite, inclinação por limite e condições de 2010.
5. **Dentes de serra (acrescentado depois de ver a imprecisão do salto):** instrumento = log do coeficiente da lei menos log do coeficiente sem degraus da Fase II; controle por curva natural da população (6 graus), Estado e ano, condições de 2010; 8.490 a 61.128 habitantes.
6. **Mesma cidade ao longo do tempo:** igual ao anterior, com efeito fixo de município.
7. **Por habitante:** população que fixou o FPM do ano, não a do próprio ano (que em 2022 é o Censo com acúmulo). Reais de 2025.
8. **Resultados sociais:** IPS 2026 e blocos da Fase III, Censo 2022, mortalidade infantil e pré-natal (2022 a 2024). Exposição: FPM médio de 2014 a 2022. Rankings da Fase V não são usados.
9. **Vários testes:** correção de Holm por bloco (fiscal, anual, social).
10. **Validação:** limites falsos, exclusão de quem está colado no limite, sorteio local, exclusão dos limites perto de outras regras (10.188, 30.564 e 50.940).
11. **Contas de 2014 a 2018 (segunda versão):** mesmas especificações da primeira, fixadas antes de ver os resultados. Regras de classificação em `code/federa/regras_dca_2014_2018.csv`. As contas de 2019 a 2022 não mudaram.
12. **Outras transferências:** sem valor quando o FPM declarado dividido pelo FPM pago fica fora de 0,9 a 1,6, porque a cidade lançou outros repasses como FPM.
13. **Declarações anômalas:** saem as que têm receita ou despesa abaixo de um terço ou acima do triplo da mediana real da própria cidade.
14. **Dinâmica (acrescentada depois de o teste simples do ano anterior falhar):** degraus do ano anterior, do próprio ano e do seguinte no mesmo modelo, com efeito fixo de município.

# Decisões metodológicas — Fase VII (29/12/2026)

1. **Base:** FPM creditado em 2025, total nacional fixo; receita de 2025 (ou 2024 em reais de 2025). Gastos das simulações 4 e 5: média de 2019 a 2025.
2. **Necessidades:** Censo 2022. Pesos centrais: 1/3 população, 1/3 moradores com até meio salário mínimo, 1/12 cada para crianças, idosos, falta de saneamento e analfabetismo. Sorteio: Dirichlet sem preferência, 4.000 conjuntos sem e 4.000 com custo de escala.
3. **Custo de escala:** curva de gasto para os mesmos resultados da Fase III, interpolada pela população; abaixo da mediana da menor faixa segue a mesma inclinação. Multiplicada por 0, 0,5, 1 ou sorteio entre 0 e 1.
4. **Critérios testados à parte:** território, população rural e parte igual por cidade.
5. **Fundeb:** retenção igual para todos (deduções ÷ crédito); devolução pela parcela atual de cada rede no Estado, com o governo estadual incluído. Matrículas e complementação da União paradas.
6. **Redução gradual:** população parada em 2025; três mecanismos (troca linear, perda anual máxima, valor real congelado).
7. **Três níveis de economia:** contábil (elasticidade só da população, Fase II), com a mesma receita (soma das elasticidades de população e receita) e realizável. O realizável conta só administração e Câmara.
8. **Suposições do realizável, sem fonte pública usada:** saídas sem reposição de 2% a 5% ao ano; captura de 50% a 100% nos outros gastos, em três anos; parte compartilhável de 30% a 70%; coordenação de 2% a 10%; transição de 5% a 20%. 2.000 sorteios, faixa de 90%.
9. **Grupos e fusões:** vizinhas na malha do IBGE, mesmo Estado, da menor para a maior. Fusão pela regra pura do FPM antes e depois. Regra da PEC 188/2019 (arquivada) com IPTU, ISS e ITBI de 2025.
10. **Polos:** contas bruta e líquida da Fase IV. "Cidades parecidas": regressão do gasto próprio em saúde nas cidades que não são polo; a curva da população para em 500 mil.
11. **Efeitos:** os da Fase VI só para 8.490 a 61.128 habitantes e mudança de até 33% no FPM. Nenhum efeito social simulado.

# Decisões metodológicas — revisão pós-auditoria (29/12/2026)

1. **Internações entre Estados (C06):** ajuste separado para média e alta complexidade, com as margens fechando na origem e no destino. Células de até 0,01 internação saem e o ajuste é refeito. Os pares reais, dos arquivos reduzidos do SIH, servem para validar e não são publicados.
2. **Sorteio local (C08):** troca trajetórias inteiras entre cidades com os mesmos limites e anos. As outras formas são publicadas ao lado, inclusive a antiga.
3. **Pessoal (C09):** sem a parte intraorçamentária, no mesmo perímetro da despesa total. Linha intra ausente em declaração entregue vale zero.
4. **Despesa (C11):** nenhum modelo é tratado como definitivo. A família inteira é publicada, com o caráter exploratório marcado.
5. **Controles por receita, FPM ou população (C13):** mostrados só para explicar por que não decompõem a diferença de gasto.
6. **Fusões (C04, C14):** seis contas separadas, valor presente a 3%, 5% e 8% e dois tipos de limiar. Nenhuma é chamada de previsão.
7. **Limites do FPM (C16):** a Fase II usa os 15 primeiros limites e o ponto entre o último habitante da faixa e o seguinte, como a Fase VI.
8. **Pesos sorteados (C16):** cada critério volta a somar 1 depois do custo de escala, como nos cenários fixos.
9. **Coeficientes (C18):** o deduzido do pagamento continua na conta principal. O oficial do TCU entra como conferência e como variante.
10. **Classes de evidência:** fato descritivo; associação; causal, sob hipóteses; causal provisório; simulação condicional; hipótese exploratória; não identificado.

# Infraestrutura pública (1º/01/2027)

11. **Definição:** equipamentos por dono, escolhida por quem conduz o projeto. O dono é o da natureza jurídica no cadastro. Empresa pública fica em coluna própria, e vazio não vira zero. Regras completas em `docs/infraestrutura.md`.
