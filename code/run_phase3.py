"""Fase III do Projeto Federa: eficiência do gasto público municipal.

Uso:  python3 -I run_phase3.py [--etapas base,modelos,espacial,fronteira,bootstrap,relatorio] [--reamostragens 200]

Só lê as Fases I e II. Saídas: processed/fase3/, relatorios/fase3/ e manifest/fase3_saidas.jsonl. As etapas gravam
resultados intermediários; depois de `base`, `modelos`, `espacial` e `bootstrap` podem rodar ao mesmo tempo. O bootstrap leva alguns minutos."""
from __future__ import annotations
import argparse, json, os, sys, warnings
from pathlib import Path
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
sys.path.insert(0, str(Path(__file__).resolve().parent)); warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
from federa import config, fase3_dados as D, fase3_modelos as M, fase3_fronteira as F, fase3_incerteza as I
from federa.fetch import sha256

chave = lambda **k: (lambda p: p.write_text(json.dumps({**(json.loads(p.read_text()) if p.exists() else {}), **k}, ensure_ascii=False, indent=1)))(D.OUT / "resultados_chave.json")


def base_fase1():
    b = pd.read_parquet(config.PROCESSED / "base_municipal_consolidada.parquet"); b["cod_ibge"] = b.cod_ibge.astype(int); return b


def etapa_base():
    D.fontes(); d, dic, rep = D.base(); a = D.amostra(d); d["na_amostra"] = d.cod_ibge.isin(a.cod_ibge)
    D.salvar(d, "base_analise_fase3"); D.salvar(dic, "ips_dicionario_sobreposicao"); D.salvar(rep, "ips_reproducao_componentes")


def amostra(): return D.amostra(D.ler("base_analise_fase3"))


def etapa_modelos():
    a = amostra(); dic = D.ler("ips_dicionario_sobreposicao"); r, c = M.regressoes(a); D.salvar(r, "reg_gasto"); D.salvar(c, "reg_coeficientes"); D.salvar(M.porte(a), "porte_faixas")
    b = base_fase1(); D.salvar(I.janela_recente(a, b), "sens_janela_2023_2025"); b = b.set_index("cod_ibge").loc[a.cod_ibge].reset_index(); D.salvar(M.decomposicao(a, D.normalizados(b, dic), dic, {k: b["ips26__" + k].values for k in dic.componente.unique()}), "decomposicao_sobreposicao")
    h, s = M.hierarquico(a); D.salvar(h, "hierarquico"); D.salvar(s, "hierarquico_estados"); c, r, m = M.aditivo(a); D.salvar(c, "gam_curvas"); D.salvar(r, "gam_ajuste"); D.salvar(m, "gam_retorno_marginal"); l, f = M.retornos(a); D.salvar(l, "retornos_trechos"); D.salvar(f, "retornos_formas"); D.salvar(M.retornos_blocos(a), "retornos_blocos"); D.salvar(M.faixa_comum(a), "sens_faixa_comum_de_gasto")


def etapa_espacial():
    t, l = M.espacial(amostra()); D.salvar(t, "espacial_moran"); D.salvar(l, "espacial_modelos")


def etapa_fronteira():
    a = amostra(); E, R, mods, phi = I.escores(a); D.salvar(R, "sfa_modelos"); D.salvar(I.concordancia(E), "concordancia_metodos"); D.salvar(I.sensibilidade(a, E, phi), "dea_sensibilidade"); D.salvar(I.escala_custo(a), "custo_escala"); D.salvar(I.custo_por_funcao(a), "custo_por_funcao"); D.salvar(I.segunda_etapa(a, phi), "dea_segunda_etapa"); L = []
    for k in ("dea_produto", "dea_insumo", "ordem_m", "sfa_producao", "sfa_custo", "sfa_ips", "sfa_producao_porte", "sfa_custo_porte"):
        for f, m, d, lo, hi in zip(M.FXN, *I.dif_faixas(E[k].values, M.faixas(a), a.reg_intermediaria)): L.append(dict(metodo=k, faixa=f, media=m, dif=d, ic_inf=lo, ic_sup=hi))
    D.salvar(pd.DataFrame(L), "eficiencia_por_faixa")


def etapa_bootstrap(B):
    a = amostra(); E, _, mods, phi = I.escores(a); E, S, par = I.bootstrap(a, E, phi, mods, B, B); D.salvar(S, "estabilidade_posicoes"); D.salvar(E, "eficiencia_municipios")
    chave(elasticidade_custo_pop=dict(zip(("ic_inf", "mediana", "ic_sup"), map(float, np.quantile(par["sfa_custo"], [.025, .5, .975])))), ajustes_convergiram={k: float(v) for k, v in par.items() if k.endswith("_ok")}, reamostragens=B)


def etapa_diferencial():
    from federa import fase3_pos_auditoria as X; X.rodar()


def etapa_relatorio():
    from federa import fase3_figuras as G, fase3_relatorio as T
    G.todas(); T.gerar(); raiz = config.ROOT; arq = sorted(p for q in (D.OUT, raiz / "relatorios" / "fase3") for p in q.rglob("*") if p.is_file())
    (config.MANIFEST / "fase3_saidas.jsonl").write_text("".join(json.dumps({"arquivo": str(p.relative_to(raiz)), "bytes": p.stat().st_size, "sha256": sha256(p)}, ensure_ascii=False) + "\n" for p in arq))


if __name__ == "__main__":
    q = argparse.ArgumentParser(); q.add_argument("--etapas", default="base,modelos,espacial,fronteira,bootstrap,diferencial,relatorio"); q.add_argument("--reamostragens", type=int, default=200); o = q.parse_args()
    for e in o.etapas.split(","): (etapa_bootstrap(o.reamostragens) if e == "bootstrap" else globals()["etapa_" + e]()); print("ok:", e, flush=True)
