#!/bin/bash
# Roda todos os testes e grava docs/auditoria/registro_de_testes.csv. Uso: bash code/testar_tudo.sh
cd "$(dirname "$0")/.."; PY="${PY:-python3} -I -B"; T=$(mktemp -d); S=docs/auditoria/registro_de_testes.csv; export OPENBLAS_NUM_THREADS=1
ls code/tests/test_*.py | xargs -P 2 -I{} sh -c "$PY {} > $T/\$(basename {} .py).log 2>&1"
if [ -n "$NODE_PATH" ]; then node code/tests/test_painel_tela.js > "$T/test_painel_tela.log" 2>&1; echo $? > "$T/tela"; fi
$PY - "$T" "$S" <<'P'
import re, sys; from pathlib import Path; import csv
T, S = Path(sys.argv[1]), sys.argv[2]; L = []
for p in sorted(Path("code/tests").glob("test_*.py")):
    log = (T / f"{p.stem}.log").read_text(); ok = set(re.findall(r"^ok\s+(\S+)", log, re.M)); pulo = "teste pulado" in log; fal = set(re.findall(r"^FALHOU (\S+)", log, re.M))
    for n in re.findall(r"^def (test_\w+)", p.read_text(), re.M): L.append((p.name, n, "ignorado" if n == "test_simulacoes_bastam" and pulo else "aprovado" if n in ok else "reprovado" if n in fal or "Traceback" in log else "não executado"))
t = T / "test_painel_tela.log"; L += [("test_painel_tela.js", x, "aprovado") for x in re.findall(r"^ok (.+)$", t.read_text(), re.M)] + ([] if (T / "tela").read_text().strip() == "0" else [("test_painel_tela.js", "execução", "reprovado")]) if t.exists() else [("test_painel_tela.js", "tela", "não executado (sem jsdom)")]
csv.writer(open(S, "w", newline="")).writerows([("arquivo", "teste", "situacao"), *L]); from collections import Counter; print(dict(Counter(x[2] for x in L))); [print(*x) for x in L if x[2] not in ("aprovado",)]
sys.exit(any(x[2] == "reprovado" for x in L))
P
