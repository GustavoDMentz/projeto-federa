# Pacote para a próxima auditoria independente

| Item | Onde |
|:---|:---|
| Versão exata do código | Branch `correcoes-pos-auditoria`; o commit está no nome do pacote |
| Manifesto | `manifest/repositorio_sha256.txt`; conferir com `python3 -I code/gerar_manifesto.py --conferir` (num clone) ou `sha256sum -c manifest/repositorio_sha256.txt` (no pacote) |
| Dependências | `requirements.txt` (projeto) e `requirements-lock.txt` (ambiente exato desta rodada) |
| Refazer e testar | `bash code/reproduzir.sh`; só testar: `bash code/testar_tudo.sh` |
| Fontes brutas | `raw/`, com endereço e hash em `manifest/manifest.jsonl` |
| Refazer desde a coleta | `code/run_phase1.py` a `run_phase7.py`; `code/federa/siconfi_crawl.py` (cerca de 7 horas) |
| Conferir as fontes | `code/validacao/`: `siconfi.py`, `fpm_tcu_ibge.py`, `sih_baixar.py`, `sih_pares_reais.py`, `indicadores_sociais.py` |
| Resultados esperados | `processed/` e `comparacao_quantitativa.csv`, coluna "depois" |
| Resultados obtidos | `registro_de_testes.csv` e `evidencias/` |
| Limitações | `limitacoes_remanescentes.md` |

**Fora do pacote:** a exportação do IPS e os 57 indicadores (direitos reservados; `code/completar_ips.py` baixa do site), as respostas brutas do SICONFI (tamanho) e os microdados do SIH (só somas, por privacidade).

**Diferenças esperadas ao repetir:** o ranking 4 e o teste de covariáveis no Censo 2010 mudam um pouco conforme o ambiente. O código auditado já se comportava assim.

**Sugestões para quem auditar:**

1. Comece pelas fontes, não por `processed/`.
2. Teste a exclusão do instrumento com uma lista de outras regras que usam população.
3. Examine a classificação das contas de 2014 a 2018 fora das declarações já sorteadas.
4. Critique a escolha do sorteio local e das especificações da Fase VI, seção 6.
