"""Fase VII do Projeto Federa: contrafactuais (simulações hipotéticas).

Uso:  python3 -I run_phase7.py [--etapas fontes,base,fpm,estruturas,pos_auditoria,polos,quadro,relatorio]      (cerca de 2 minutos)

Só lê as Fases I a VI. Saídas: processed/fase7/, relatorios/fase7/ e manifest/fase7_saidas.jsonl.
Depois de `base`, as etapas `fpm`, `estruturas` e `polos` podem rodar ao mesmo tempo."""
from __future__ import annotations
import argparse, json, sys, time, warnings
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); warnings.filterwarnings("ignore")
from federa import config, fase7_dados as D
from federa.fetch import sha256

base = lambda: D.ler("base_fase7")
def etapa_fontes(): D.fontes()
def etapa_base(): D.salvar(D.carregar(), "base_fase7")
def etapa_fpm(): from federa import fase7_fpm as M; M.rodar(base())
def etapa_estruturas(): from federa import fase7_estruturas as M; M.rodar(base())
def etapa_polos(): from federa import fase7_polos as M; M.rodar(base())
def etapa_pos_auditoria(): from federa import fase7_pos_auditoria as M; M.rodar(base())
def etapa_quadro(): from federa import fase7_estruturas as M; D.salvar(M.quadro(base()), "economias_quadro")


def etapa_relatorio():
    from federa import fase7_figuras as G, fase7_relatorio as T
    G.todas(); T.gerar(); time.sleep(10)                                          # a pasta do projeto acrescenta metadados aos PNG depois de gravados
    raiz = config.ROOT; arq = sorted(p for q in (D.OUT, raiz / "relatorios" / "fase7") for p in q.rglob("*") if p.is_file())
    (config.MANIFEST / "fase7_saidas.jsonl").write_text("".join(json.dumps({"arquivo": str(p.relative_to(raiz)), "bytes": p.stat().st_size, "sha256": sha256(p)}, ensure_ascii=False) + "\n" for p in arq))


if __name__ == "__main__":
    q = argparse.ArgumentParser(); q.add_argument("--etapas", default="fontes,base,fpm,estruturas,pos_auditoria,polos,quadro,relatorio")
    for e in q.parse_args().etapas.split(","): t = time.time(); globals()["etapa_" + e](); print("ok:", e, round(time.time() - t), "s", flush=True)
