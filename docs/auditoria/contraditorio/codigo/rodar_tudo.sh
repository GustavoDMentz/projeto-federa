#!/bin/bash
# Refaz todas as tabelas de resultados/. Dois de cada vez, para caber em 8 GB.
cd "$(dirname "$0")/.."; PY=${PY:-python3}; export OPENBLAS_NUM_THREADS=2
printf '%s\n' "a01_a04_a08_a10" "a02_permutacao" "a02b_ips" "a03_sih" "a04_pessoal" "a05_fiscal" "a05b_mecanismo" "a05c_defasagens" "a06_gasto" "a07_salto resto" "a07_salto efeitos" "a07_salto massa" "a09_equivalencia" "a11_fusoes" "a12_territorio" "a13_a14_primarias" "a_restantes" "n_extras" "fonte_siconfi" |
xargs -P 2 -I{} sh -c 'set -- {}; '"$PY"' -B codigo/$1.py $2 > "resultados/_$1${2:+_$2}.log" 2>&1 && echo "ok     {}" || echo "FALHOU {}"'
$PY -B codigo/figuras.py
