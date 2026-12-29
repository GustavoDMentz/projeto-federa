"""Caminhos e catálogo de fontes da Fase I.

Cada fonte declara o host oficial, o endpoint e se o formato já foi
conferido contra a resposta real (`verificado`). Fontes não verificadas
são baixadas e gravadas em raw/ como vieram; o parser valida as colunas
esperadas e falha explicitamente em vez de adivinhar.
"""
from pathlib import Path
import os

ROOT = Path(os.environ.get("FEDERA_ROOT", Path(__file__).resolve().parents[2]))
RAW, INTERIM, PROCESSED = ROOT / "raw", ROOT / "interim", ROOT / "processed"
DOCS, MANIFEST = ROOT / "docs", ROOT / "manifest"

ANOS_FISCAIS = list(range(2019, 2026))          # exercícios 2019 a 2025
ANO_BASE_PRECOS = 2025                          # valores em R$ de 2025 (média anual do IPCA)
JANELAS_MEDIAS = {"2019_2025": ANOS_FISCAIS, "2023_2025": [2023, 2024, 2025]}

SICONFI_API = "https://apidatalake.tesouro.gov.br/ords/siconfi/tt"
# Anexos da DCA (Declaração de Contas Anuais) — nomes como usados pela API do SICONFI.
DCA_ANEXOS = {
    "receitas": "DCA-Anexo I-C",
    "despesas_natureza": "DCA-Anexo I-D",
    "despesas_funcao": "DCA-Anexo I-E",
}

IBGE_LOCALIDADES = "https://servicodados.ibge.gov.br/api/v1/localidades/municipios"
SIDRA_API = "https://apisidra.ibge.gov.br/values"
BCB_SGS = "https://api.bcb.gov.br/dados/serie/bcdata.sgs.{serie}/dados?formato=json"
TESOURO_CKAN = "https://www.tesourotransparente.gov.br/ckan/api/3/action/package_show?id={pkg}"

# Tabelas SIDRA. `verificado=False`: número de tabela/variável a conferir no primeiro acesso.
IDADES_9514 = ["93070,93084,93085,93086,93087,93088,93089,93090,93091,93092",
               "93093,93094,93095,93096,93097,93098,49108,49109,60040,60041,6653"]
SIDRA_TABELAS = {
    "pop_estimada": dict(tabela=6579, variaveis="9324", periodos=["2019-2025"], verificado=True,
                         descricao="Estimativas de população residente (IBGE); sem 2022 e 2023"),
    "censo2022_pop_area_densidade": dict(tabela=4714, variaveis="93,6318,614", periodos=["2022"],
                                         verificado=True,
                                         descricao="Censo 2022: população, área (km²) e densidade"),
    "censo2022_situacao": dict(tabela=9923, variaveis="93", periodos=["2022"], classif="c1/6795,1,2",
                               verificado=True, descricao="Censo 2022: população urbana e rural"),
    "censo2022_idade": dict(tabela=9514, variaveis="93", periodos=["2022"],
                            classif=[f"c2/6794/c287/{g}/c286/113635" for g in IDADES_9514], verificado=True,
                            descricao="Censo 2022: população por grupos quinquenais de idade"),
    "censo2022_renda_pc": dict(tabela=10295, variaveis="13604,13431,13534", periodos=["2022"],
                               classif="c2/6794/c86/95251/c58/95253", verificado=True,
                               descricao="Censo 2022: rendimento domiciliar per capita médio e mediano"),
    "censo2022_classes_renda_pc": dict(tabela=10296, variaveis="13604", periodos=["2022"],
                                       classif="c2/6794/c86/95251/c386/all", verificado=True,
                                       descricao="Censo 2022: moradores por classes de rendimento domiciliar per capita (salários mínimos)"),
    "pib_municipal": dict(tabela=5938, variaveis="37,498,513,517,6575,525,543",
                          periodos=["2019", "2020", "2021", "2022", "2023"], verificado=True,
                          descricao="PIB dos municípios: PIB corrente, VAB total e por setor, impostos (mil R$)"),
}

BCB_SERIES = {"ipca_var_mensal": 433}
TESOURO_PACOTES = {"transferencias_constitucionais": "transferencias-constitucionais-para-municipios"}

# IPS Brasil 2026: o relatório metodológico não indica arquivo de dados.
# A URL de download deve ser conferida em ipsbrasil.org.br; enquanto isso o
# loader aceita o arquivo colocado manualmente em raw/ips/.
IPS_SITE = "https://ipsbrasil.org.br/"
# Exportação CSV oficial da página /explore/data (edição 2026, sem filtro = todos os municípios).
# Não traz o código IBGE: a ligação é feita por nome + UF e auditada.
IPS_EXPORT_2026 = "https://ipsbrasil.org.br/explore/data/export?edition_id=8723347c-668a-4ab0-9af8-4b180315bdd8"
# Planilha completa indicada pelo site (hospedada em domínio de armazenamento externo).
IPS_XLSX_2026 = "https://ips-brasil.fly.storage.tigris.dev/downloads/ips-brasil-2026-tabela.xlsx"
IPS_RAW_DIR = RAW / "ips"

USER_AGENT = "projeto-federa/0.1 (pesquisa academica; dados publicos)"
