# Guia das tabelas e do código, fase por fase

Comandos a partir da pasta do repositório. Para instalar tudo de uma vez: `python3 -m pip install -r requirements.txt`.

# Fase I: base municipal nacional

Situação em 25/12/2026: **Fase I concluída até onde os dados públicos permitem.** Base com IBGE,
Censo 2022, PIB, IPCA, IPS Brasil 2026, FPM do Tesouro Transparente e a DCA do SICONFI 2019-2025
(receitas, despesas por natureza e por função, FPM bruto e líquido). Lacunas em `docs/bloqueios_e_limitacoes.md`.

## Saídas principais (`processed/`)
- `base_municipal_consolidada` (.parquet/.csv): 1 linha por município (5.571; 280 colunas, das quais 60 do IPS só entram depois de `code/completar_ips.py`), com Censo 2022,
  IPS 2026 (prefixo `ips26__`) e médias plurianuais per capita em R$ de 2025 (com nº de anos usados)
  das variáveis fiscais (DCA), do PIB e do FPM do Tesouro.
- `painel_municipal_anual`: município × ano (2019-2025), valores correntes, reais (`_real`) e per capita (`_real_pc`).
- `cobertura_variaveis`: municípios com dado por variável e por ano.

## Estrutura
- `raw/` — arquivos como vieram da fonte (nunca editados)
- `interim/` — tabelas intermediárias e auditorias (ligação de nomes, meses cobertos)
- `code/` — `run_phase1.py` (etapas), pacote `federa/`, `federa/siconfi_crawl.py`, testes
- `manifest/manifest.jsonl` — URL, data de acesso, bytes e SHA-256 de cada arquivo bruto
- `docs/` — catálogo de fontes, decisões metodológicas, bloqueios e limitações

## Como reproduzir
```
python3 -m pip install pandas pyarrow
python3 -I code/run_phase1.py \
  --etapas ibge,ipca,sidra,ips,tesouro,consolidar
# DCA/SICONFI (116.991 consultas à API do Tesouro, ~4 h; retomável pelo cache):
python3 -I code/federa/siconfi_crawl.py --anos 2019-2025 --workers 6
python3 -I code/run_phase1.py --etapas siconfi --anos 2019-2022
python3 -I code/run_phase1.py --etapas siconfi --anos 2023-2025
python3 -I code/run_phase1.py --etapas consolidar
python3 -I code/tests/test_transform.py
```
Hosts necessários: `*.ibge.gov.br`, `*.tesouro.gov.br`, `*.tesourotransparente.gov.br`,
`api.bcb.gov.br`, `ipsbrasil.org.br`.

# Fase II: federalismo fiscal (28/12/2026)

Relatório: `relatorios/fase2/relatorio_tecnico_fase2.docx` (e `.md`), com gráficos em `relatorios/fase2/figuras/`.

- `code/run_phase2.py` refaz tudo em menos de um minuto, sem alterar arquivos da Fase I:
  `python3 -m pip install pandas pyarrow openpyxl xlrd scipy statsmodels matplotlib` e `python3 -I code/run_phase2.py`
  (o `.docx` exige o pandoc). Testes: `python3 -I code/tests/test_fase2.py`.
- `processed/fase2/`: tabelas em Parquet e CSV. `p1_` a `p7_` seguem as sete perguntas; `cenarios_*` são as simulações.
  `cenarios_municipios` traz cada município com o FPM atual, o de cada cenário e a diferença.
  `indicadores_municipais` e `coeficientes_implicitos` são as bases de trabalho.
- `manifest/manifest.jsonl` ganhou as fontes novas (campo `"fase": "II"`); `manifest/fase2_saidas.jsonl` tem o hash de cada saída.

# Fase III: eficiência do gasto público (28/12/2026)

Relatório: `relatorios/fase3/relatorio_tecnico_fase3.docx` (e `.md`), com gráficos em `relatorios/fase3/figuras/`.

- `code/run_phase3.py` refaz tudo sem alterar as Fases I e II:
  `python3 -m pip install pandas pyarrow scipy statsmodels matplotlib highspy` e `python3 -I code/run_phase3.py`.
  Depois da etapa `base`, as etapas `modelos`, `espacial`, `fronteira` e `bootstrap` podem rodar ao mesmo tempo; `relatorio` vem por último.
  Testes: `python3 -I code/tests/test_fase3.py`.
- `processed/fase3/`: `base_analise_fase3` (base de trabalho), `ips_dicionario_sobreposicao` (57 indicadores, correção de rótulos, pesos e sobreposição),
  `reg_*`, `gam_*`, `retornos_*`, `hierarquico*`, `espacial_*`, `porte_faixas`, `custo_*`, `dea_*`, `sfa_modelos`, `eficiencia_*`, `concordancia_metodos`, `estabilidade_posicoes`, `sens_*`.
  `eficiencia_municipios` traz escores com intervalo e **não é um ranking**.
- `manifest/manifest.jsonl` ganhou as fontes novas (`"fase": "III"`); `manifest/fase3_saidas.jsonl` tem o hash de cada saída.

# Fase IV: dependência regional (28/12/2026)

Relatório: `relatorios/fase4/relatorio_tecnico_fase4.docx` (e `.md`), com gráficos em `relatorios/fase4/figuras/`.

- `code/run_phase4.py` refaz tudo sem alterar as fases anteriores:
  `python3 -m pip install pandas pyarrow openpyxl statsmodels scipy matplotlib` e `python3 -I code/run_phase4.py`.
  Etapas: `fontes`, `base`, `analises`, `datasus`, `sih`, `relatorio`. A `datasus` faz cerca de 4,5 mil consultas ao TabNet (mais de uma hora) e pode ser retomada. A `base` baixa 1,1 GB de microdados do Censo 2010 para disco temporário e guarda só somas por município.
  `analises` usa dois arquivos temporários que a `base` cria no mesmo disco. Testes: `python3 -I code/tests/test_fase4.py`.
- `processed/fase4/`: `matriz_saude_ensino_regic2018` e `matriz_pendular_censo2010` (origem e destino), `base_regional`, `dependencia_saude`, `saldos_servicos`,
  `custo_nao_residentes`, `custo_ajustado_municipios`, `custo_porte_ajustado`, `polos_gasto`, `resumo_faixas`, `concentracao_destinos`, `sens_definicao_polo`,
  `suposicao_fracao_fora`, `conferencia_realocacao`, `validacao_fontes`.
- **Internações reais (SIH 2024):** `sih_matriz_internacoes_2024` (origem e destino), `sih_municipios`, `sih_faixas`, `sih_papel_regional`, `sih_gestor`, `sih_custo_nao_residentes`,
  `sih_custo_ajustado_municipios`, `sih_custo_porte`, `sih_conferencia_realocacao`, `sih_confronto_estimativa`, `sih_polos_gasto`, `sih_conferencia`, `apac_municipios`, `apac_resumo`.
  Use estas nas próximas fases. As tabelas sem o prefixo que dependem da suposição (`custo_ajustado_municipios`, `custo_porte_ajustado`, `custo_nao_residentes`) são da primeira versão e ficam para comparação.
- `manifest/manifest.jsonl` ganhou as fontes novas (`"fase": "IV"`); `manifest/fase4_saidas.jsonl` tem o hash de cada saída.

# Fase V: rankings (28/12/2026)

Relatório: `relatorios/fase5/relatorio_tecnico_fase5.docx` (e `.md`), com gráficos em `relatorios/fase5/figuras/`.

- `code/run_phase5.py` refaz tudo sem alterar as fases anteriores:
  `python3 -m pip install pandas pyarrow scipy statsmodels matplotlib highspy` e `python3 -I code/run_phase5.py` (cerca de 3 minutos).
  Etapas: `base`, `sorteios`, `rankings`, `analises`, `relatorio`. As simulações ficam em disco temporário (FEDERA_FASE5). Testes: `python3 -I code/tests/test_fase5.py`.
- `processed/fase5/`: **`quadro_municipios`** (uma linha por cidade, com os cinco rankings), `ranking_1` a `ranking_5` `_nacional` e `_estadual` (posição, intervalo de 95% e faixa),
  `municipios_sem_ranking` (quem ficou fora e por quê), `cobertura`, `resumo_confianca`, `sensibilidade`, `folga_dos_pesos`, `incerteza_ips_por_origem`,
  `fichas_top20`, `top20_indicadores`, `top20_componentes`, `comparacao_direta_quatro_cidades`, `cidades_parecidas`, `porte_nos_rankings`, `oscilacao_por_porte`, `resumo_estados`, `efeito_uso_regional`, `anos_fiscais_excluidos`, `base_rankings`.
- Leia as faixas, não a posição exata. `ranking_3` traz também a versão com condições sociais (colunas `_com_condicoes`), e `ranking_1`, a posição sem os dez indicadores sobrepostos.
- Nenhuma fonte nova. `manifest/fase5_saidas.jsonl` tem o hash de cada saída.

# Fase VI: investigação causal (29/12/2026)

Relatório: `relatorios/fase6/relatorio_tecnico_fase6.docx` (e `.md`), com gráficos em `relatorios/fase6/figuras/`. É a segunda versão, com contas de 2014 a 2022. A primeira, de 2019 a 2022, está em `relatorios/fase6/versao1_2019_2022/`.

- `code/run_phase6.py` refaz tudo sem alterar as fases anteriores:
  `python3 -m pip install pandas pyarrow openpyxl xlrd scipy statsmodels matplotlib rdrobust rddensity` e `python3 -I code/run_phase6.py` (cerca de 15 minutos).
  As contas de 2014 a 2018 vêm antes, com `python3 -I code/federa/siconfi_crawl.py --anos 2014-2018 --pular-prontos` (cerca de 3 horas); os pacotes já estão em `raw/siconfi/dca/`.
  Etapas: `fontes`, `base`, `efeitos`, as demais análises (podem rodar ao mesmo tempo depois de `efeitos`) e `relatorio`. Testes: `python3 -I code/tests/test_fase6.py`.
- `processed/fase6/`: `populacoes_referencia` (população enviada ao TCU, 2006 a 2025, mais a prévia e o final do Censo 2022), `coeficientes_2008_2025`, `resultados_anuais`, `base_fiscal`, `base_social`, `base_anual`,
  `densidade_por_ano`, `densidade_limites_falsos`, `previa_final_resumo` e `_municipios`, `regras_transicao`, `persistencia_do_salto`, `continuidade_covariaveis`, `rdd_efeitos`, `serra_efeitos`, `serra_efeito_fixo`, `efeito_fixo_por_grupo`,
  `robustez_rdd`, `limites_falsos_rdd`, `limites_falsos_serra`, `aleatorizacao_local`, `serra_por_porte_e_ano`, `serra_covariaveis`, `serra_anual_sem_2009_2010`, `comparacao_periodos` (versão 1, anos novos e conjunto), `entrega_das_contas`, `declaracoes_anomalas_2014_2018`, `dinamica_mesma_cidade`. As tabelas `*_reais_por_real` são imprecisas e não devem ser citadas.
- `previa_final_municipios` descreve mudança de população por cidade. **Não é indício de irregularidade de nenhuma.**
- `manifest/manifest.jsonl` ganhou as fontes novas (`"fase": "VI"`); `manifest/fase6_saidas.jsonl` tem o hash de cada saída.

# Fase VII: contrafactuais (29/12/2026)

Relatório: `relatorios/fase7/relatorio_tecnico_fase7.docx` (e `.md`), com gráficos em `relatorios/fase7/figuras/`. **Tudo é simulação hipotética.**

- `code/run_phase7.py` refaz tudo sem alterar as fases anteriores:
  `python3 -m pip install pandas pyarrow scipy statsmodels matplotlib shapely python-docx` e `python3 -I code/run_phase7.py` (cerca de 2 minutos).
  Etapas: `fontes`, `base`, `fpm`, `estruturas`, `polos`, `quadro`, `relatorio`. As três do meio podem rodar ao mesmo tempo. Testes: `python3 -I code/tests/test_fase7.py`.
- `processed/fase7/`, por município: **`fpm_municipios`** (FPM atual e em cada cenário, diferença, efeito no Fundeb, % da receita, em quantos sorteios ganha), `gradual_municipios`, `compartilhar_municipios`, `fusao_municipios`, `polos_municipios`.
- Resumos: `fpm_resumo`, `fpm_por_faixa`, `_por_estado`, `_por_pobreza`, `fpm_sorteio_pesos`, `fpm_escala_de_empate`, `fpm_outros_criterios`, `fpm_fundeb`, `fpm_alcance_da_fase6`, `gradual_*`, `escala_elasticidades`, `compartilhar_resumo`, `compartilhar_sensibilidade`, `fusao_resumo`, `fusao_por_funcao`, `fusao_referencia_externa`, `polos_resumo`, `polos_por_faixa`, `polos_sensibilidade` e **`economias_quadro`** (contábil, realizável e troca de mãos, lado a lado).
- `manifest/manifest.jsonl` ganhou as contas de 2025 dos governos estaduais (`"fase": "VII"`); `manifest/fase7_saidas.jsonl` tem o hash de cada saída.

# Relatório executivo (29/12/2026)

Relatório: `relatorios/executivo/relatorio_executivo.docx` (e `.md`), com cinco gráficos em `relatorios/executivo/figuras/`. Resume as sete fases em seis páginas, para quem não vai ler os relatórios técnicos.

- `code/run_executivo.py` refaz tudo sem alterar as fases anteriores: `python3 -m pip install pandas pyarrow matplotlib scipy statsmodels shapely python-docx` e `python3 -I code/run_executivo.py` (menos de um minuto; o `.docx` exige o pandoc).
- Os números vêm das tabelas em `processed/` (Fase VI na segunda versão, Fase IV com as internações reais). `python3 -I code/tests/test_executivo.py` refaz os principais a partir das tabelas por município.
- `manifest/executivo_saidas.jsonl` tem o hash de cada saída.

# Painel interativo (29/12/2026)

Abrir: `relatorios/painel/painel_federa.html`, um arquivo só, que funciona no navegador do computador ou do celular, também sem internet. A mesma página em partes está em `relatorios/painel/publicacao/`.

- O que traz: mapa dos municípios com 23 indicadores; os cinco rankings da Fase V e a versão 3b, no país e por Estado, sempre com o intervalo de 95%; 14 regras simuladas para o FPM; a distribuição da população contra os limites do FPM, ano a ano, sem citar cidades; ficha de cada cidade, com comparação de até quatro; e um resumo do estudo com os cuidados ao citar.
- `code/run_painel.py` refaz tudo em segundos, sem alterar as fases anteriores: `python3 -m pip install pandas pyarrow` e `python3 -I code/run_painel.py`. O código está em `code/federa/painel_dados.py` (dados), `painel_gerar.py` (montagem) e `painel/modelo.html` (a página). Fonte Manrope, licença OFL em `painel/manrope-OFL.txt`.
- Nenhum resultado é recalculado: os números vêm das tabelas em `processed/`, e os textos de hipóteses e cuidados, do relatório executivo.
- Testes: `python3 -I code/tests/test_painel.py` compara os dados com as tabelas em CSV e com os relatórios; `code/tests/test_painel_tela.js` usa cada controle e confere o que a tela escreve (precisa de Node e jsdom).
- `manifest/painel_saidas.jsonl` tem o hash de cada saída.

# Revisão pós-auditoria (29/12/2026)

- `processed/fase2/`: `p4_uniao_e_estado` (parte da receita que vem direto da União e do Estado).
- `processed/fase3/`: `diferencial_modelos`, `_suporte`, `_receita_e_gasto`, `_mundos_simulados`, `_base_populacional` (por que os 85% não se decompõem).
- `processed/fase4/`: `sih_margens` (a matriz fecha por Estado e complexidade), `sih_validacao_totais`, `sih_validacao_matrizes` (estimado contra pares reais), `sih_mudancas_municipios` e `sih_mudancas_estados` (antes, depois e com pares reais).
- `processed/fase6/`: `coeficientes_tcu` e `_resumo`, `despesa_familia`, `despesa_entre_periodos`, `despesa_defasagens`, `despesa_antecipacao`, `despesa_mundos_simulados`, `equivalencia`, `familias_de_testes`. Em `aleatorizacao_local`, `p_permutacao` é o teste novo e `p_versao_anterior`, o antigo.
- `processed/fase7/`: `fusao_metricas`, `fusao_valor_presente`, `fusao_limiares`, `fusao_servicos_extremos`, `fusao_incerteza_conjunta`, `fusao_emancipacoes`, `fusao_unidades` (uma linha por unidade: use esta para somar) e `fpm_perdas_por_denominador`.
- Etapas novas: `run_phase3.py --etapas diferencial`, `run_phase6.py --etapas pos_auditoria`, `run_phase7.py --etapas pos_auditoria`. Validação das fontes: `code/validacao/`.
- `processed/novos_dados/`: `ideb_longo` (Ideb por cidade, rede e ano), `ideb_fpm` (todas as especificações da C20), `rais_validade*`, `rais_diagnostico_*`, `rais_saidas`, `rais_salarios` e `transicao_com_taxa_medida` (C19), `deslocamento_*`. Regras e leitura em `docs/auditoria/novos_dados/`.
- `processed/fechamento/`: `c12_pares` e `c12_blocos` (efeito por par de anos e entre blocos) e `c21_populacao` (cidades perto dos limites, população de 2013 a 2026).

# Relatório técnico e infraestrutura (1º/01/2027)

- `processed/infraestrutura/`: `infraestrutura_municipal` (uma linha por cidade, 92 colunas), `dicionario`, `lacunas`, `conferencia_totais`, `saude_por_tipo_e_dono`, `situacao_das_cidades`, `hospitais_empresa_publica` e os resumos por faixa, região e Estado. Refazer: `python3 -B code/infraestrutura/infraestrutura.py montar`.
- `relatorios/tecnico/`: relatório técnico único. Refazer: `python3 -I -B code/relatorio_tecnico/relatorio_unico.py --raiz . --destino relatorios/tecnico`.

# Fichas municipais (1º/01/2027)

Abrir: `relatorios/fichas/README.md`, que leva à lista de cada Estado, ou `relatorios/fichas/indice.html`, que busca pelo nome no computador, sem internet.

- Um PDF de duas páginas por município em `relatorios/fichas/fichas/<UF>/`. O caderno em PDF por Estado repete as mesmas fichas e fica fora do repositório.
- `code/run_fichas.py` refaz tudo em cerca de um minuto, sem alterar as fases anteriores: `python3 -m pip install pandas pyarrow reportlab` e `python3 -I code/run_fichas.py`. Uma cidade só: `--cidades 4314902`. O código está em `code/federa/fichas_dados.py` (dados), `fichas_pdf.py` (desenho) e `fichas_indice.html`.
- Nenhum resultado é recalculado. As únicas contas novas são o município mediano de cada porte e do país, valores por habitante e mudanças de unidade.
- **Dado ausente** aparece como "sem dado" ou traço, e a seção "O que falta nesta ficha" diz o motivo. O gerador para se encontrar um valor ausente sem motivo conhecido.
- **Boa Esperança do Norte/MT:** a Fase VII repete o FPM atual nos cenários por necessidades, por falta do dado de pobreza. A ficha mostra "sem cálculo", e não "mudança de 0%".
- **Fora das fichas:** os 57 indicadores do IPS (direitos reservados), a economia de fusões por cidade (o estudo não a considera previsível) e a distância aos limites do FPM.
- `python3 -I code/tests/test_fichas.py` lê o texto de todos os PDFs e compara com as tabelas em CSV (precisa do poppler).
