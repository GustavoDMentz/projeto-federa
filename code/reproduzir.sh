#!/bin/bash
# Refaz o que a revisão pós-auditoria mudou e roda todos os testes. Uso: bash code/reproduzir.sh        (cerca de 40 minutos, 4 núcleos, até 4 GB de memória)
# Precisa de internet só para completar_ips.py. Mexe em processed/ e relatorios/: use um clone à parte.
set -e; cd "$(dirname "$0")/.."; PY="${PY:-python3} -I -B"; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
$PY code/completar_ips.py
$PY code/run_phase2.py > /dev/null; $PY code/run_phase3.py --etapas diferencial; $PY code/run_phase4.py --etapas sih
$PY code/run_phase5.py --etapas base,sorteios,rankings,analises
$PY code/run_phase6.py --etapas base,efeitos,dentes,robustez,limites_falsos,aleatorizacao,por_porte,periodos,dinamica,populacao,transicao,covariaveis,anual_limpo
$PY code/run_phase7.py --etapas base,fpm,estruturas,polos,quadro
$PY code/run_phase6.py --etapas pos_auditoria; $PY code/run_phase7.py --etapas pos_auditoria
for f in 3 4 5 6 7; do $PY code/run_phase$f.py --etapas relatorio; done; $PY code/run_executivo.py; $PY code/run_painel.py
bash code/testar_tudo.sh
