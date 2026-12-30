"""Fase VI do Projeto Federa: investigação causal nos limites do FPM.

Uso:  python3 -I run_phase6.py [--etapas fontes,base,populacao,transicao,covariaveis,efeitos,dentes,robustez,limites_falsos,aleatorizacao,por_porte,periodos,dinamica,anual_limpo,pos_auditoria,relatorio]

As contas de 2014 a 2018 vêm antes, com `federa/siconfi_crawl.py --anos 2014-2018 --pular-prontos` (cerca de 3 horas).
Só lê as Fases I a V. Saídas: processed/fase6/, relatorios/fase6/ e manifest/fase6_saidas.jsonl. Depois de `base` e `efeitos`, as demais análises podem rodar ao mesmo tempo."""
from __future__ import annotations
import argparse, json, os, sys, time, warnings
from pathlib import Path
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
sys.path.insert(0, str(Path(__file__).resolve().parent)); warnings.filterwarnings("ignore")
from federa import config, fase6_dados as D
from federa.fetch import sha256

ANALISES = ["populacao", "transicao", "covariaveis", "efeitos", "dentes", "robustez", "limites_falsos", "aleatorizacao", "por_porte", "periodos", "dinamica", "anual_limpo", "pos_auditoria"]


def etapa_fontes(): D.fontes(); D.fontes_resultados()


def etapa_base():
    b, p0 = D.carregar(); P = D.populacoes(b); D.salvar(P, "populacoes_referencia"); k = D.coeficientes(P, D.fpm_anual(), b); k = k[k.ano >= 2008]; D.salvar(k, "coeficientes_2008_2025"); r, c = D.resultados_anuais(); D.salvar(r, "resultados_anuais")
    D.salvar(D.base_fiscal(k, b, p0), "base_fiscal"); D.salvar(D.base_social(k, r, c, b), "base_social"); D.salvar(D.base_anual(k, r, b), "base_anual")


def etapa_relatorio():
    from federa import fase6_figuras as G, fase6_relatorio as T
    G.todas(); T.gerar(); time.sleep(10)                                          # a pasta do projeto acrescenta metadados aos PNG depois de gravados
    raiz = config.ROOT; arq = sorted(p for q in (D.OUT, raiz / "relatorios" / "fase6") for p in q.rglob("*") if p.is_file())
    (config.MANIFEST / "fase6_saidas.jsonl").write_text("".join(json.dumps({"arquivo": str(p.relative_to(raiz)), "bytes": p.stat().st_size, "sha256": sha256(p)}, ensure_ascii=False) + "\n" for p in arq))


if __name__ == "__main__":
    q = argparse.ArgumentParser(); q.add_argument("--etapas", default=",".join(["fontes", "base"] + ANALISES + ["relatorio"])); o = q.parse_args()
    for e in o.etapas.split(","):
        t = time.time()
        if e == "pos_auditoria": from federa import fase6_pos_auditoria as X; X.rodar()
        elif e in ANALISES: from federa import fase6_analises as A; getattr(A, e)()
        else: globals()["etapa_" + e]()
        print("ok:", e, round(time.time() - t), "s", flush=True)
