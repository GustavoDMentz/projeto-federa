# Infraestrutura pública por dono (1º/01/2027)

**Definição.** Equipamentos que atendem o público, separados por dono: município, Estado ou União. Escolhida por quem conduz o projeto em 1º/01/2027. Ruas, água, esgoto e dinheiro investido não fazem parte dela.

## Arquivos em `processed/infraestrutura/`

- `infraestrutura_municipal`: uma linha por cidade (5.571) e 92 colunas. O nome da coluna é `o que se conta__dono`.
- `dicionario`: o que é cada coluna, unidade, fonte e quantas cidades têm dado.
- `lacunas`: cidades sem dado e zeros que podem ser falha de cadastro.
- `conferencia_totais`: soma dos municípios ao lado do total nacional da fonte.
- `saude_por_tipo_e_dono`: todos os tipos do cadastro, inclusive os que ficaram fora da contagem e os privados.
- `situacao_das_cidades`: quantas cidades têm hospital público, de quem, e quem mantém os anos finais.
- `hospitais_empresa_publica`: lista de dezembro de 2026, com o governo dono da empresa.
- `resumo_brasil`, `resumo_por_faixa`, `resumo_por_regiao`, `resumo_por_estado`.

## Fontes

| Dado | Fonte | Mês ou ano |
|:---|:---|:---|
| Unidades de saúde | Ministério da Saúde, CNES, TabNet, tabela de estabelecimentos por tipo, uma consulta por esfera jurídica | dez/2024 |
| Leitos do SUS | A mesma, tabela de leitos, já usada na Fase IV | dez/2024 |
| Escolas e matrículas | Inep, Sinopse Estatística da Educação Básica 2024, pela API de pesquisas do IBGE (pesquisa 13) | 2024 |
| Hospitais de empresa pública | Ministério da Saúde, dados abertos, cadastro de estabelecimentos | arquivo de 26/12/2026 |

Endereço, data e SHA-256 em `manifest/manifest.jsonl`, fase "infraestrutura".

**O que se tentou e não abriu.** O site do Inep, onde está o arquivo original do Censo Escolar, e o portal gov.br não abrem no ambiente usado. Não se insistiu nem se buscou cópia de terceiros. O IBGE, que é oficial, republica a contagem por etapa e dono. Falta nela o total de escolas sem repetir etapa e o número de escolas de ensino médio por dono.

## Regras

1. **Dono** é a esfera da natureza jurídica no cadastro. Não é quem administra nem quem paga.
2. **Empresa pública e economia mista** ficam em coluna própria, porque a fonte não diz de qual governo são. Em dezembro de 2026, 41 dos 43 hospitais desse tipo eram da União.
3. **Consórcio público e outros** também têm coluna própria.
4. **Entidades sem fins lucrativos e empresas** não são públicas. Aparecem em hospitais, leitos e escolas, só como contexto.
5. **Zero** entra quando a cidade está no cadastro e não tem aquele tipo. Traço na tabela do IBGE é zero de verdade.
6. **Vazio** fica vazio: Boa Esperança do Norte/MT, instalada em 2025, não está nas fontes de 2024.
7. **Zeros a conferir:** São Luiz do Anauá/RR e Israelândia/GO, sem posto de saúde no cadastro de dezembro de 2024. O valor foi mantido.
8. **Brasília:** o IBGE publica as escolas do Distrito Federal só na linha do Estado. Como o DF tem um só município na lista, a linha é a dele. Com ela, a soma dos municípios dá o total do Brasil.
9. **Escola com mais de uma etapa** conta em cada uma. Não some as etapas.

## Tipos de unidade de saúde em cada grupo

| Grupo | Tipos do CNES |
|:---|:---|
| `ubs` | Posto de saúde; centro de saúde ou unidade básica |
| `hospital` | Hospital geral; hospital especializado |
| `hospital_pequeno` | Unidade mista; hospital-dia isolado; centro de parto normal isolado |
| `urgencia` | Pronto atendimento; pronto-socorro geral; pronto-socorro especializado |
| `caps` | Centro de atenção psicossocial |
| `especialidades` | Policlínica; clínica ou centro de especialidade; consultório isolado |
| `exames` | Unidade de apoio a diagnóstico e terapia; laboratório de saúde pública; laboratório central; hemoterapia |
| `saude_indigena` | Unidade de atenção à saúde indígena |
| `outros_atendimento` | Farmácia; centro de imunização; academia da saúde; polo de prevenção; oficina ortopédica; atenção residencial |

Ficaram fora da contagem, mas estão em `saude_por_tipo_e_dono`: unidades móveis, atendimento em casa, telessaúde, equipes de apoio, centrais de gestão, regulação e abastecimento, vigilância e cooperativas de trabalho.

## Refazer

- `python3 -B code/infraestrutura/infraestrutura.py montar` refaz as tabelas a partir de `raw/`, sem internet.
- `python3 -B code/infraestrutura/infraestrutura.py coletar` baixa tudo de novo. O TabNet respondeu por http nesta coleta: `FEDERA_TABNET_BASE=http://tabnet.datasus.gov.br/cgi/`.
- `python3 -I code/tests/test_infraestrutura.py` confere, por outro caminho, os valores de cada cidade com os arquivos brutos.
