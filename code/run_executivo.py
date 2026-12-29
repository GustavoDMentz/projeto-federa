"""Relatório executivo do Projeto Federa.

Uso:  python3 -I run_executivo.py      (menos de um minuto)

Só lê as tabelas das Fases II a VII. Saídas: relatorios/executivo/ e manifest/executivo_saidas.jsonl."""
from __future__ import annotations
import json, sys, time, warnings
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); warnings.filterwarnings("ignore")
from federa import config, executivo_dados as D, executivo_figuras as G, executivo_relatorio as T
from federa.fetch import sha256

if __name__ == "__main__":
    n = D.numeros(); G.todas(n); T.gerar(n)
    time.sleep(10)                                                    # a pasta do projeto acrescenta metadados aos PNG depois de gravados
    arq = sorted(p for p in T.DEST.rglob("*") if p.is_file())
    (config.MANIFEST / "executivo_saidas.jsonl").write_text("".join(json.dumps({"arquivo": str(p.relative_to(config.ROOT)), "bytes": p.stat().st_size, "sha256": sha256(p)}, ensure_ascii=False) + "\n" for p in arq))
    print("ok:", len(arq), "arquivos")
