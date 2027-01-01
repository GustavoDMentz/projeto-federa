# Catálogo de fontes — Fase I (atualizado 25/12/2026)

Hashes SHA-256, datas de acesso e URLs exatas de cada arquivo: `manifest/manifest.jsonl`.

| Bloco | Fonte oficial | Endpoint / tabela | Cobertura obtida | Status |
|---|---|---|---|---|
| Lista de municípios (chave) | IBGE, API de localidades | servicodados.ibge.gov.br/api/v1/localidades/municipios | 5.571 municípios (inclui Boa Esperança do Norte/MT, criado em 2025) | ok |
| IPCA | BCB, SGS 433 | api.bcb.gov.br | mensal até nov/2026; base = média de 2025 | ok |
| População estimada | IBGE/SIDRA 6579 | v. 9324 | 2019, 2020, 2021, 2024, 2025 (IBGE não publicou 2022 e 2023) | ok |
| População, área, densidade | IBGE/SIDRA 4714 (Censo 2022) | v. 93, 6318, 614 | 5.570 | ok |
| Urbanização | IBGE/SIDRA 9923 (Censo 2022) | v. 93 × situação | 5.570 | ok |
| Estrutura etária | IBGE/SIDRA 9514 (Censo 2022) | grupos quinquenais | 5.570 | ok |
| Renda domiciliar per capita | IBGE/SIDRA 10295 (Censo 2022) | média e mediana (v. 13431, 13534) | 5.570 | ok |
| Pobreza (proxy) | IBGE/SIDRA 10296 (Censo 2022) | moradores por classe de renda pc em salários mínimos | 5.570 | ok |
| PIB municipal | IBGE/SIDRA 5938 | PIB 2019-2023; VAB por setor e impostos só 2019-2021 | 5.570 | ok, com lacunas |
| IPS Brasil 2026 | Instituto IPS Brasil | exportação CSV de ipsbrasil.org.br/explore/data (sem filtro) | 5.570 municípios, 57 indicadores, 12 componentes, 3 dimensões | ok |
| IPS 2026 planilha completa | Instituto IPS Brasil | ips-brasil.fly.storage.tigris.dev/downloads/ips-brasil-2026-tabela.xlsx | — | domínio bloqueado |
| FPM e transferências constitucionais | Tesouro Transparente (CKAN) | transferencias-constitucionais-para-municipios | 75 arquivos mensais 2019-2025; 9 meses ausentes no portal | ok, com lacunas |
| Receitas, despesas, FPM bruto/líquido | Tesouro, SICONFI (DCA Anexos I-C, I-D, I-E) | apidatalake.tesouro.gov.br/ords/siconfi/tt/dca | 2019-2025, 21 pacotes (116.991 consultas, 0 falhas); 5.520 a 5.565 municípios com DCA por ano | ok |
| FINBRA em lote | Tesouro, SICONFI | siconfi.tesouro.gov.br | — | exige hCaptcha; não usado |
| Infraestrutura pública: unidades de saúde por dono | Ministério da Saúde, CNES pelo TabNet | cnes/cnv/estabbr.def, dez/2024 | 5.570 | ok |
| Infraestrutura pública: escolas por dono | Inep, Sinopse da Educação Básica 2024, republicada pelo IBGE | servicodados.ibge.gov.br/api/v1/pesquisas/13 | 5.570 | ok; sem o total de escolas sem repetir etapa |
| Infraestrutura pública: hospitais de empresa pública | Ministério da Saúde, dados abertos | CNES/cnes_estabelecimentos_csv.zip, 26/12/2026 | 43 hospitais | ok; só o recorte é guardado |

## Variáveis da base
- Censo 2022: `pop_censo2022`, `area_km2`, `densidade_hab_km2`, `pop_urbana_2022`, `pop_rural_2022`,
  `taxa_urbanizacao_2022`, `pop_0_14_share_2022`, `pop_15_64_share_2022`, `pop_65mais_share_2022`,
  `razao_dependencia_2022`, `renda_dom_pc_media_2022`, `renda_dom_pc_mediana_2022`,
  `share_renda_pc_ate_1_4_sm_2022` e `share_renda_pc_ate_1_2_sm_2022` (inclui "sem rendimento").
- IPS 2026: todas as 75 colunas da exportação com prefixo `ips26__`; `ips26__ligacao` diz como a linha foi ligada ao código IBGE.
- Painel anual: `populacao` (+ `fonte_pop`), `pib`, `vab_*`, `impostos_liq` (R$), `fpm_credito_tesouro`
  (item FPM/FPM do Tesouro: valor creditado ao município), `fundeb_origem_fpm_tesouro`; cada monetária tem
  `_real` (R$ de 2025) e `_real_pc`.
- Médias: `<var>_real_pc__media_2019_2025` e `__media_2023_2025`, com `n_anos__<var>__<janela>`.

## DCA: cobertura e regras
Municípios com DCA entregue (receitas / despesas): 2019 5.554/5.557; 2020 5.559/5.560; 2021 5.562/5.565;
2022 5.559/5.561; 2023 5.559/5.561; 2024 5.550/5.552; 2025 5.520/5.521. Lista dos que não entregaram por
ano e anexo: `interim/siconfi_dca_<ano>_<anexo>_sem_dados.csv`; resumo: `interim/siconfi_dca_cobertura`.

Regras em `code/federa/regras_dca.csv`; contas usadas por ano em `interim/siconfi_dca_<ano>_auditoria_contas`.
O plano de contas mudou em 2022: FPM em `1.7.1.8.01.x` (2019-2021, cota mensal + 1% dezembro + 1% julho,
sem conta-mãe) e `1.7.1.1.51.x` (2022+, conta-mãe; 1% em "Cotas Extraordinárias" a partir de 2023);
ISS `1.1.1.8.02.3` → `1.1.1.4.51.1`; IPTU `1.1.1.8.01.1` → `1.1.1.2.50`. As regras cobrem os dois.

Variáveis fiscais (todas R$ correntes, com `_real` e `_real_pc`): receitas brutas correntes, de capital,
tributária própria, IPTU, ISS, transferências correntes (total, União, Estados) e de capital (União, Estados);
`fpm_bruto`, `fpm_cotas_extraordinarias`, `fpm_deducao_fundeb`, `fpm_outras_deducoes`, `fpm_liquido`;
despesas liquidadas totais, correntes, capital, pessoal, investimentos, intraorçamentárias, total exceto
intraorçamentárias e 16 funções (01 Legislativa, 04 Administração, 06, 08, 09, 10, 12, 13, 15, 16, 17, 18, 20, 26, 27, 28).

**Conferência cruzada:** em 2021, FPM líquido da DCA ÷ FPM creditado no Tesouro Transparente = 1,000
(mediana, 5.547 municípios). Em 2019 a razão é 1,087, consistente com o Tesouro não incluir as duas
parcelas de 1% no item FPM naquele ano (2/22,5 ≈ 8,9%): o FPM do Tesouro não é comparável entre anos.

# Fontes acrescentadas na Fase II (28/12/2026)

| Bloco | Fonte oficial | Arquivo | Cobertura | Status |
|---|---|---|---|---|
| FPM mensal por município | Tesouro Transparente, Transferências Obrigatórias da União por Município | `raw/tesouro/transferencias-obrigatorias-da-uniao-por-municipio/fpm-por-municipio.csv` | 1996 a nov/2026, 5.570 municípios | ok |
| População enviada ao TCU | IBGE, Estimativas de População (2018, 2019, 2020, 2021, 2024, 2025) | `raw/ibge/populacao_tcu/POP*.xls` | 5.570 ou 5.571 municípios | ok |
| Decisões judiciais sobre população do FPM | IBGE | `raw/ibge/populacao_tcu/dec_2024.pdf` a `dec_2026.pdf` | lista das comunicadas ao IBGE | ok, só consulta |
| Regras do FPM | CTN, DL 1.881/1981, LC 91/1997, LC 198/2023, DN TCU 207/2023 e 213/2024 | lidas na web, sem arquivo | faixas, percentuais, participação dos Estados | conferidas contra os pagamentos |
| Coeficientes por município | TCU, anexos das decisões normativas | — | — | domínio não liberado; deduzidos dos pagamentos |

# Fontes acrescentadas na Fase III (28/12/2026)

| Bloco | Fonte oficial | Arquivo | Cobertura | Status |
|---|---|---|---|---|
| Condições de 2010 | IBGE/SIDRA, Censo 2010: tabelas 1383 (alfabetização), 3974 (renda mediana), 3261 (classes de renda), 1378 (população e urbanização), 3218 (água e esgoto) | `raw/ibge/censo2010/<variável>/<UF>.json` | 5.565 municípios (5 foram instalados depois) | ok; consulta por Estado, porque a nacional é cortada pela API |
| Malha municipal | IBGE, API de malhas, qualidade mínima | `raw/ibge/malha/municipios_qualidade_minima.geojson` | 5.570 | ok; usada só para centroides |
| Metodologia do IPS 2026 | Instituto IPS Brasil | `raw/ips/ips_brasil_2026_metodologia.pdf` | limites, pesos, anos e fontes dos 57 indicadores | ok |

**Rótulos trocados na exportação CSV do IPS 2026.** Conteúdo de cada coluna (nome no arquivo → o que ela traz):
Áreas Verdes Urbanas → Emissões de CO₂e; Emissões de CO₂e → Focos de Calor; Focos de Calor → Supressão da Vegetação; IVCM → Áreas Verdes Urbanas;
Supressão da Vegetação → IVCM; Índice de Atendimento à Demanda → Resposta a Processos Familiares; Resposta a Processos Familiares → Taxa de Congestionamento;
Taxa de Congestionamento → Índice de Atendimento à Demanda. As colunas `ips26__` da base da Fase I seguem o arquivo original: use `ips_dicionario_sobreposicao` para lê-las.

# Fontes acrescentadas na Fase IV (28/12/2026)

| Bloco | Fonte oficial | Arquivo | Cobertura | Status |
|---|---|---|---|---|
| Destinos em saúde e ensino superior | IBGE, REGIC 2018, dados dos questionários por município | `raw/ibge/regic2018/REGIC2018_Municipios_Ligacoes_e_atracao_xlsx.zip` | 5.503 municípios de origem (67 grandes não entrevistados) | ok |
| Hierarquia urbana, leitos de 2018 | IBGE, REGIC 2018 | `raw/ibge/regic2018/REGIC2018_Cidades_v2.xlsx`, `REGIC2018_Municipios_Hierarquia_e_regiao.xlsx` | 5.570 | ok |
| Envio de internações, parto hospitalar pelo SUS | IBGE, MUNIC 2018 e 2021 | `raw/ibge/munic/` | 5.570, com 0 a 78 sem resposta por item | ok |
| Trabalho e estudo, origem e destino | IBGE, Censo 2010, microdados da amostra | só hash no manifesto; registros não guardados | 5.565 municípios | ok |
| Trabalho e estudo fora, totais | IBGE, Censo 2022, SIDRA 10324 e 10329 | `raw/ibge/censo2022_deslocamento/` | 5.570 | ok, sem destino |
| Contas de hospital, repasses do SUS, consórcios | Tesouro, DCA (já baixada na Fase I) | `interim/siconfi_dca_<ano>_long` | 5.568 | ok |
| Parcela de internações fora do município | Ipea, PPP 60 (2021), tabela 1 | lida na web, sem arquivo | nacional, 2002 a 2015 | conferir no original |
| Internações por residência e cidade do hospital | Ministério da Saúde, SIH/SUS, TabNet | `raw/datasus/sih_*_2024.parquet` | 14.037.828 internações, 27 UFs, 2024 | ok; par entre Estados não publicado |
| Alta complexidade ambulatorial (APAC) | Ministério da Saúde, SIA/SUS, TabNet | `raw/datasus/sia_apac_2024.parquet` | valor por residência e por atendimento, 2024 | ok; sem par origem e destino |
| Leitos do SUS por dono do hospital | Ministério da Saúde, CNES, TabNet | `raw/datasus/cnes_leitos_sus_dez2024.parquet` | dezembro de 2024 | ok |
| Arquivos completos do SIH, SIA e CNES | Ministério da Saúde, DATASUS | nenhum | nenhuma | FTP não funciona neste ambiente |

# Fontes acrescentadas na Fase VI (29/12/2026)

| Bloco | Fonte oficial | Arquivo | Cobertura | Status |
|---|---|---|---|---|
| População enviada ao TCU, 2006 a 2017 | IBGE, Estimativas de População | `raw/ibge/populacao_tcu/tcu*.xls`, `tcu*.zip`, `dou2008.zip` | 5.540 a 5.570 municípios por ano; 2006 sem 24 | ok; totais conferidos com a série 2001-2017 do IBGE |
| Contagem da População 2007 | IBGE/SIDRA 793 | `raw/ibge/populacao_tcu/contagem2007_sidra793.json` | 5.564 | ok |
| Prévia do Censo 2022 e nota metodológica | IBGE | `raw/ibge/populacao_tcu/previa_censo2022.xls`, `previa_censo2022_nota.pdf` | 5.570 | ok |
| Alfabetização, água, esgoto e lixo em 2022 | IBGE/SIDRA 9543, 6804, 6805, 6892 (Censo 2022) | `raw/ibge/fase6/` | 5.570 | ok |
| PIB e administração pública, 2009 a 2021 | IBGE/SIDRA 5938 | `raw/ibge/fase6/pib_<ano>.json` | 5.565 a 5.570 | ok |
| Óbitos infantis, nascidos vivos, pré-natal | Ministério da Saúde, SIM e Sinasc, TabNet | `raw/datasus/sim_sinasc_2009_2024.parquet` | 5.570, 2009 a 2024 | ok |
| Contas municipais (DCA), 2014 a 2018 | Tesouro Nacional, API SICONFI, anexos I-C, I-D e I-E | `raw/siconfi/dca/<ano>_<anexo>.jsonl.gz` | 5.201 a 5.557 municípios por ano com contas | ok; 83.565 consultas, 0 falhas |
| Ideb por município, 2005 a 2025 | Inep, planilhas de 2025 | `processed/novos_dados/ideb_longo.parquet` | 5.570 | ok |
| Vínculos de servidores municipais, 2024 | Ministério do Trabalho, Rais, vínculos públicos | fora do repositório | 5.565 | só permanentes; ver `docs/auditoria/novos_dados/relatorio.md` |
| Servidores por tipo de vínculo, 2024 | IBGE, Munic 2024 | fora do repositório | 5.545 | ok, usado para conferir a Rais |
| Tempo e tarifa entre cidades, 2016 | IBGE, Ligações Rodoviárias e Hidroviárias | fora do repositório | 5.386 | ok, só transporte público |
