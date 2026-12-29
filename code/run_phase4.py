"""Fase IV: dependência regional. Uso: python3 -I code/run_phase4.py [--etapas fontes,base,analises,datasus,sih,relatorio]
`base` baixa 1,1 GB de microdados do Censo 2010 para um disco temporário (FEDERA_CACHE) e guarda só somas por município.
`datasus` consulta as tabelas públicas do TabNet (SIH, SIA e CNES); as respostas ficam em FEDERA_TABNET e a coleta pode ser retomada."""
import argparse, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from federa import config
from federa.fetch import sha256
from federa import fase4_dados as D


def etapa_fontes(): D.fontes()
def etapa_base():
    from federa import fase4_bases as B; B.montar()
def etapa_analises():
    from federa import fase4_analises as A; A.rodar()
def etapa_datasus():
    from federa import fase4_datasus as S; S.coletar()                          # cerca de 4 mil consultas ao TabNet, em ritmo lento
def etapa_sih():
    from federa import fase4_sih as I; I.rodar()
def etapa_relatorio():
    from federa import fase4_figuras as G, fase4_relatorio as T
    G.todas(); T.gerar(); raiz = config.ROOT; arq = sorted(p for q in (D.OUT, raiz / "relatorios" / "fase4") for p in q.rglob("*") if p.is_file())
    (config.MANIFEST / "fase4_saidas.jsonl").write_text("".join(json.dumps({"arquivo": str(p.relative_to(raiz)), "bytes": p.stat().st_size, "sha256": sha256(p)}, ensure_ascii=False) + "\n" for p in arq))


if __name__ == "__main__":
    q = argparse.ArgumentParser(); q.add_argument("--etapas", default="fontes,base,analises,datasus,sih,relatorio"); o = q.parse_args()
    for e in o.etapas.split(","): globals()["etapa_" + e](); print("ok:", e, flush=True)
