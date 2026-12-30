# Registro dos testes

Última execução: 30/12/2026, Python 3.12.3, ambiente em `requirements-lock.txt`. Refazer: `bash code/testar_tudo.sh`.

| Situação | Testes |
|:---|---:|
| Aprovados | 113 |
| Reprovados | 1 (depende do IPS; ver abaixo) |
| Ignorados | 0 |
| Não executados | 0 |

| Arquivo | Aprovados | Total |
|:---|---:|---:|
| `test_executivo.py` | 7 | 7 |
| `test_fase2.py` | 5 | 5 |
| `test_fase3.py` | 5 | 5 |
| `test_fase4.py` | 8 | 8 |
| `test_fase5.py` | 9 | 10 |
| `test_fase6.py` | 12 | 12 |
| `test_fase7.py` | 14 | 14 |
| `test_fechamento.py` | 3 | 3 |
| `test_novos_dados.py` | 6 | 6 |
| `test_painel.py` | 8 | 8 |
| `test_pos_auditoria.py` | 19 | 19 |
| `test_readme.py` | 5 | 5 |
| `test_transform.py` | 4 | 4 |
| `test_painel_tela.js` | 8 | 8 |

`test_sem_acaso_e_sem_pesos_devolve_o_ips` reprova em qualquer cópia sem as colunas do IPS, como a deste repositório. Na rodada anterior, também de 30/12/2026, passou numa cópia temporária com o arquivo completo. O CSV dessa cópia tem o hash do manifesto; o parquet não tem, mas suas 273 colunas numéricas são iguais às do CSV.

A lista completa está em `registro_de_testes.csv`.

## Três condições que um clone novo não tem

- **`test_fase5.py`:** dois testes precisam da exportação do IPS. Sem `python3 -I code/completar_ips.py` antes, eles reprovam.
- **`test_simulacoes_bastam`:** só roda depois da etapa `sorteios` da Fase V. Sem ela, é ignorado.
- **`test_painel_tela.js`:** precisa de Node e `jsdom`, com `NODE_PATH` definido.

## Reprovações no caminho

| Teste | Causa | O que foi feito |
|:---|:---|:---|
| `test_interestadual_respeita_saidas_e_entradas` | O novo ajuste falhava sem saídas em uma complexidade | Código corrigido |
| `test_relatorios` (painel) | Ranking 5 de duas cidades mudou uma posição com C06; o quadro de efeitos passou a ter seis linhas | Referência atualizada, com o motivo no teste |
| `test_linguagem_proporcional_a_evidencia` | Restava "a fatia não muda" na Fase VI | Texto corrigido |
| `test_unidades_monetarias` (novo) | O teste tratava falta de contas como erro de unidade | Teste corrigido: a ausência tem de coincidir com a falta de contas |
| `test_C18` (novo) | Antes de rodar, exigia de 2024 mais de 99% de população igual à do TCU; são 96,9% | O limite passou a valer de 2014 a 2022, anos da análise causal, e ficou mais rígido (99,5%) |
| Nenhum: revisão manual do pull request | Quatro gráficos ainda traziam no título conclusões já corrigidas no texto | Títulos corrigidos e teste novo, `test_titulos_dos_graficos` |

Nenhum critério de teste antigo foi afrouxado.

## Repetição das análises

O código auditado foi rodado sem mudança neste ambiente (Fases II, IV, V, VII e covariáveis da VI). Diferenças que já apareciam ali foram tratadas como efeito do ambiente: ranking 4, covariáveis no Censo 2010 e última casa de um intervalo da Fase II.
