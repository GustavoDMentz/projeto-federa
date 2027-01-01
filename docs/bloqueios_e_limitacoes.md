# Bloqueios e limitações — Fase I (25/12/2026)

## Pendente
1. ~~SICONFI/DCA~~ resolvido em 25/12/2026: 116.991 consultas, 0 falhas.
2. **Planilha completa do IPS 2026** está em `ips-brasil.fly.storage.tigris.dev`, domínio não liberado.
   A exportação CSV oficial do mesmo site já traz os 57 indicadores, 12 componentes e 3 dimensões;
   a planilha só seria necessária se tiver campos extras (ex.: anos de referência dos indicadores).
3. ~~Infraestrutura pública~~ definida e medida em 1º/01/2027 como equipamentos por dono: `processed/infraestrutura/` e `docs/infraestrutura.md`.
   O arquivo original do Censo Escolar, no site do Inep, não abriu no ambiente usado.

## Lacunas conhecidas
- DCA: municípios que não entregaram a declaração ficam ausentes naquele ano (de 6 a 51 por ano; 2025 é o
  ano com mais ausências). Linha de conta ausente fica ausente (não vira zero).
- FPM do Tesouro Transparente: em 2019 o item FPM parece excluir as parcelas de 1% (ver catálogo);
  usar `fpm_bruto`/`fpm_liquido` da DCA como fonte principal.
- Tesouro Transparente: faltam no portal dez/2020, out-dez/2022, jan-fev/2023, dez/2023, dez/2024 e dez/2025.
  Por isso o FPM anual do Tesouro existe só para 2019 e 2021.
- Tesouro: 21 nomes antigos (2019-2021) e 2 nomes persistentes (Pau D'Arco do Piauí e Serra Caiada) sem ligação ao código IBGE; afeta esses municípios nesses meses.
- PIB: VAB por setor e impostos disponíveis só até 2021 na tabela 5938; PIB total até 2023; 2024-2025 ainda não publicados.
- População 2023 ausente (sem estimativa oficial) → per capita de 2023 ausente.
- IPS: "Violência Contra Indígenas" sem valor em 4.078 municípios (ausente na fonte).
- A pasta do projeto limita o tamanho de cada arquivo: tabelas acima de 500 mil linhas vão em `.csv.gz`.

## Para fases seguintes
- DATASUS (Fase IV) publica microdados por FTP, protocolo que o proxy deste ambiente não suporta.

# Fase II (28/12/2026)

- **Resolvido:** a falta de 9 meses do FPM no Tesouro Transparente. A série "FPM por município" tem todos os meses.
- **Bloqueio:** `portal.tcu.gov.br` e `www.planalto.gov.br` não estão liberados na rede deste ambiente. As normas foram lidas por leitor de páginas; os coeficientes por município das decisões normativas do TCU não foram ingeridos. Foram deduzidos dos pagamentos.
- As proteções legais (LC 165/2019, LC 198/2023) e as decisões judiciais não são separadas nos pagamentos.
- **Censo 2022 com acúmulo nos limites do FPM:** 546 municípios até 2% acima e 189 até 2% abaixo. Causa desconhecida. Afeta a Fase VI.
- Cenários são contábeis: sem FUNDEB, sem reação de prefeituras e contribuintes.
- Hipóteses rejeitadas e não testadas: seção 4 do relatório técnico da Fase II.

# Fase III (28/12/2026)

- **Erro na fonte:** oito indicadores da exportação CSV do IPS 2026 estão com o nome trocado (ver catálogo). A base da Fase I não foi alterada. IPS, dimensões e componentes estão certos.
- **IPS não reproduzido por inteiro:** Liberdades Individuais (R² 0,73) e Segurança Pessoal (0,94) não são refeitos exatamente com os dados publicados.
- **Escala e receita não se separam:** o custo maior por habitante nas pequenas pode ser falta de escala ou despesa que segue o FPM maior. Fica para a Fase VI.
- **Não residentes:** o gasto dos polos com pacientes e alunos de fora não é descontado (Fase IV).
- **DEA sem ruído:** o intervalo das posições no DEA mede só a fronteira, não o erro dos indicadores.
- Hipóteses rejeitadas e demais limitações: seções 5 e 6 do relatório técnico da Fase III.

# Fase IV (28/12/2026)

- **Resolvido em parte: SIH, SIA/APAC e CNES.** `tabnet.datasus.gov.br` abriu e deu tabelas somadas de 2024. `dadosabertos.saude.gov.br` e `apidadosabertos.saude.gov.br` derrubam a conexão, e `ftp.datasus.gov.br` não funciona aqui. Continuam faltando: par de cidades nas internações entre Estados (1,3% do total, estimado), APAC de cidade para cidade, outros anos.
- **Histórico do acesso.** Em 28/12/2026, `tabnet.datasus.gov.br` e `dadosabertos.saude.gov.br` foram recusados no primeiro teste (403), e `ftp.datasus.gov.br` não abriu (FTP não suportado). O TabNet abriu depois. Nenhum espelho ou cópia foi usado.
- **Microdados do Censo 2022:** a versão aberta só identifica o Estado. A versão com áreas menores exige conta Gov.br e termo de responsabilidade, que cabem ao pesquisador.
- **Suposição central da primeira versão, substituída:** a parcela que se interna fora agora vem do SIH 2024. A mesma proporção vale para toda a despesa hospitalar da cidade, inclusive ambulatórios.
- **Polos e gasto:** os polos também gastam menos em educação, então a comparação com cidades parecidas não isola o atendimento regional.
- **Hospitais estaduais e federais** não aparecem na despesa municipal; a diferença de custo por porte vale só para o gasto das prefeituras.
- **Regiões metropolitanas:** 67 cidades grandes não foram entrevistadas pela REGIC e entram sem envio de pacientes.
- Hipóteses rejeitadas e demais limitações: seções 7 e 8 do relatório técnico da Fase IV.
- **Hash das imagens:** a pasta do projeto acrescenta um bloco de metadados (`caBX`) aos PNG depois de gravados. Os hashes de `manifest/fase4_saidas.jsonl` foram calculados depois disso; numa nova execução, recalcule-os alguns segundos após o fim.

# Fase V (28/12/2026)

- **Eficiência técnica não separa as cidades:** 96% ficam sem posição definida. O ranking 4 não deve ser usado para apontar cidades.
- **A folga dos pesos do IPS é uma escolha do estudo** e muda a largura dos intervalos (17%, 26% ou 43% da lista).
- **Fora do intervalo do IPS:** falha de registro, erro nos cadastros, preenchimento de ausentes feito pelo IPS, Enem e pesquisas de nutrição com poucos participantes, violência contra negros e indígenas (faltam os denominadores na base).
- **Brasília e Fernando de Noronha** estão no top 20 do IPS e não têm contas de prefeitura: fora dos rankings 2 a 5.
- **Uso regional:** só hospitais das prefeituras; hospitais estaduais e federais não entram.
- **Para a Fase VI:** não usar os rankings 3 e 5 como resultado, porque já descontam a receita.
- Hipóteses rejeitadas e demais limitações: seções 7 e 8 do relatório técnico da Fase V.

# Fase VI (29/12/2026)

- **Bloqueio:** `download.inep.gov.br` foi recusado pela rede do ambiente (403). Daria o Ideb por ano e por município, para testar educação em série.
- **Ainda bloqueado:** `portal.tcu.gov.br` (coeficientes por município). Continuam deduzidos dos pagamentos.
- **Contas de 2014 a 2018:** coletadas em 29/12, com 83.565 consultas e nenhuma falha. Faltam contas de 385 cidades em 2014, 143 em 2015, 170 em 2016, 45 em 2017 e 56 em 2018 (interior, coeficiente abaixo de 3,8). Nada foi preenchido.
- **Plano de contas diferente até 2017:** exige regras próprias. O Legislativo falta em cerca de 15% das declarações de 2014.
- **Teste do ano anterior:** falhou na forma simples; passou com os degraus de três anos no mesmo modelo (seção 5.5 do relatório).
- **Cidades de até 8,5 mil habitantes:** sem limite do FPM por perto, sem identificação causal.
- **Censo 2022, Censo 2010 e Contagem 2007:** acúmulo de cidades logo acima dos limites. Causa não identificável com estes dados.
- Hipóteses rejeitadas e demais limitações: seções 7 e 8 do relatório técnico da Fase VI.

# Fase VII (29/12/2026)

- **Nenhum bloqueio novo.** `portal.tcu.gov.br` não foi testado de novo; segue valendo o registro das Fases II e VI.
- **Sem dado para o ritmo da economia:** servidores por área e idade (Rais) não foram coletados. As faixas usadas são suposições.
- **Fora da simulação:** reação de prefeituras e contribuintes, complementação da União ao Fundeb, cotas de ICMS das cidades fundidas, igualação de salários, custo de deslocamento, efeito nos indicadores sociais.
- **Erro achado e corrigido durante a fase:** a tabela social da Fase VI não traz as capitais nem outras 167 cidades maiores; usá-la deixaria essas cidades com o FPM atual. As necessidades agora vêm direto dos arquivos do IBGE, e um teste confere a cobertura.
- Hipóteses rejeitadas e demais limitações: seções 10 e 11 do relatório técnico da Fase VII.

# Relatório executivo (29/12/2026)

- **Nenhum número divergente entre as fases.** Diferenças de definição, não de erro: FPM por habitante até 5 mil (R$ 4.636, total da faixa em 2025; R$ 3.719, município mediano de 2019 a 2025); acúmulo no Censo 2022 (546 e 189 com 17 limites na Fase II; 537 e 182 com 15 limites e sem cidades com nota judicial na Fase VI).
- **Alcance de uma frase da Fase VII.** "As cidades de até 5 mil perdem em todos os cenários" vale para os cenários daquele relatório. Na Fase II, tirar proteções, tirar degraus ou igualar os Estados dá a elas de 1% a 3% a mais.
- **Referências conferidas na página original em 29/12/2026:** Decreto-Lei 1.881/1981, Araujo e Mattos (2021), Lima e Leite (2021) e a tramitação da PEC 188/2019. De Litschig e Morrison (2013), só o resumo. As demais referências dos relatórios técnicos continuam como cada um deles registra.
- **Ajuste na Fase VI (feito em 29/12/2026):** o texto dizia que Araujo e Mattos acharam acúmulo nos censos "mas não nas estimativas". É o que diz o resumo do artigo, mas a nota de rodapé 16 admite acúmulo nas estimativas de alguns anos. Não muda os resultados da fase, que testou cada ano por conta própria.
- **Firmeza (alta, boa, média, baixa):** classificação deste relatório, com a definição na primeira página; amplia a da seção 6 da Fase VI.

# Painel interativo (29/12/2026)

- **Teste fora do navegador.** O painel foi testado com o DOM simulado (cada controle) e com imagens geradas a partir do mesmo código, em larguras de computador, painel lateral e celular, nos temas claro e escuro. Não foi testado em navegador real.
- **Contornos:** malha do IBGE na qualidade mínima, a mesma da Fase III, com três casas decimais. Servem para localizar, não para medir. Boa Esperança do Norte/MT, instalada em 2025, não tem contorno na malha e aparece só na busca e nas listas.
- **Faixa da versão 3b:** a Fase V não publica a faixa dela por cidade. O painel a refaz com o intervalo arredondado; a contagem por faixa difere da Fase V em no máximo uma cidade. A 3b não tem posição por Estado.
- **Três contas de FPM por morador:** o painel mostra o município mediano em 2025 (até 5 mil habitantes no Censo 2022: R$ 4.586). O relatório executivo usa o total da faixa dividido pelos moradores (R$ 4.636), e a Fase II, a mediana na média de 2019 a 2025 (R$ 3.719). Definições diferentes, sem erro.
- **População e limites do FPM (página acrescentada em 29/12/2026).** Conta as cidades até exatos 2% do limite; a Fase VI mede a partir de meio habitante além dele. A diferença é de até três cidades por ano (535 e 537 acima, no Censo 2022).
- **Achado novo, já corrigido na Fase VI:** as estimativas de 2024 e 2025 não estão limpas. A sobra do Censo 2022 aparece de 2% a 6% acima dos seis primeiros limites: 590 e 554 cidades, contra 342 a 426 nas estimativas de 2014 a 2021. Das 590, 474 estavam até 4% acima no Censo. O teste da Fase VI olha só a vizinhança do limite e não vê isso. O mesmo vale para 2008 e 2009, depois da Contagem de 2007, que lá aparecem como "sim" para o teste. Os resultados principais da fase usam populações de 2013 a 2021 e não mudam; as checagens ano a ano com exercícios de 2009 e 2010 (seção 4 daquele relatório) pedem ressalva ou nova conta. O relatório foi corrigido em seguida (abaixo).
- **Fora do painel:** os 57 indicadores do IPS um a um (fora também das fichas municipais, por direitos reservados) e a infraestrutura pública, definida só em 1º/01/2027.
- **Correção na Fase VI (29/12/2026):** o relatório dizia que as estimativas de 2024 e 2025 pareciam limpas. O acúmulo está nelas, de 2% a 6% acima dos limites. Depois da Contagem de 2007 o sinal é fraco (2008) ou ausente (2009). As análises principais usam populações de 2013 a 2021 e não mudam; a checagem ano a ano foi refeita sem 2009 e 2010 (`serra_anual_sem_2009_2010`).

# Revisão pós-auditoria (29/12/2026)

- **Resolvido: coeficientes do TCU.** `portal.tcu.gov.br` abriu. As planilhas oficiais de 2014 a 2025 estão em `raw/tcu/` e coincidem com o coeficiente deduzido em 99,2% a 99,9% das cidades.
- **Resolvido: microdados do SIH.** `ftp.datasus.gov.br` abriu. Os 324 arquivos reduzidos de 2024 foram somados e descartados. Servem só para validar a matriz entre Estados.
- **Resolvido em 30/12/2026: Ideb e Rais.** `download.inep.gov.br` respondeu, e a Rais veio de `ftp.mtps.gov.br`. A Rais cobre bem os servidores permanentes e mal os temporários. Ver `docs/auditoria/novos_dados/relatorio.md`.
- **O que segue sem resposta:** ver `docs/auditoria/limitacoes_remanescentes.md`.

# Fichas municipais (1º/01/2027)

- **Boa Esperança do Norte/MT:** nos cenários por necessidades, a Fase VII repete o FPM atual por falta do dado de pobreza. Esse valor não é um resultado: o painel mostra "sem dado" e as fichas, "sem cálculo". Quem usar a tabela `fase7/fpm_municipios` direto deve ignorá-lo.
- **Lacunas de cada cidade** estão na seção "O que falta nesta ficha".
