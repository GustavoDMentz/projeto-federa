"""Painel interativo do Projeto Federa.

Uso:  python3 -I run_painel.py      (menos de um minuto)

Só lê as tabelas das Fases I a VII, o relatório executivo e o contorno do IBGE. Saídas: relatorios/painel/ e manifest/painel_saidas.jsonl."""
from __future__ import annotations
import json, sys, warnings
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); warnings.filterwarnings("ignore")
from federa import config, painel_gerar as G
from federa.fetch import sha256

if __name__ == "__main__":
    d = G.gerar(); arq = sorted(p for p in G.DEST.rglob("*") if p.is_file())
    (config.MANIFEST / "painel_saidas.jsonl").write_text("".join(json.dumps({"arquivo": str(p.relative_to(config.ROOT)), "bytes": p.stat().st_size, "sha256": sha256(p)}, ensure_ascii=False) + "\n" for p in arq))
    print("ok:", len(d), "municípios;", *(f"{p.name} {p.stat().st_size / 1e6:.2f} MB" for p in arq))
