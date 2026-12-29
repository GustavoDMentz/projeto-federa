"""Fase V do Projeto Federa: rankings dos municípios.

Uso:  python3 -I run_phase5.py [--etapas base,sorteios,rankings,analises,relatorio] [--sorteios 1000] [--fronteira 200]

Só lê as Fases I a IV. Saídas: processed/fase5/, relatorios/fase5/ e manifest/fase5_saidas.jsonl. `sorteios` leva poucos minutos e guarda
as simulações em disco temporário (FEDERA_FASE5); `rankings`, `analises` e `relatorio` leem de lá."""
from __future__ import annotations
import argparse, json, os, sys, time, warnings
from pathlib import Path
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
sys.path.insert(0, str(Path(__file__).resolve().parent)); warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
from federa import config, fase5_dados as D, fase5_rankings as K
from federa.fetch import sha256

CACHE = Path(os.environ.get("FEDERA_FASE5", "/tmp/federa_fase5"))


def chave(**k):
    p = D.OUT / "resultados_chave.json"; a = json.loads(p.read_text()) if p.exists() else {}; a.update(k); p.write_text(json.dumps(a, ensure_ascii=False, indent=1, default=float))


def etapa_base():
    d, mod = K.base_rank(); D.salvar(d, "base_rankings"); chave(modelo_tributos=mod)


def etapa_sorteios(B, Bf):
    CACHE.mkdir(parents=True, exist_ok=True); M, c = K.sorteios(D.ler("base_rankings"), B, Bf); np.savez(CACHE / "sorteios.npz", **M); np.savez(CACHE / "codigos.npz", **c)


def carregar(): return tuple({k: z[k] for k in z.files} for z in (np.load(CACHE / "sorteios.npz"), np.load(CACHE / "codigos.npz")))


def etapa_rankings():
    d = D.ler("base_rankings").set_index("cod_ibge"); M, c = carregar(); S = D.Sorteio(D.base1()); K._g["med_acaso"] = np.median(M["r1_acaso"], axis=0); L, r3, r3a, r5 = K.variantes(d.reset_index(), S); L4, r4, e = K.variantes_r4(d.reset_index()); D.salvar(pd.DataFrame(L + L4), "sensibilidade")
    esc = {"r1": d.ips.loc[c["r1"]], "r2": d.capacidade.loc[c["r2"]], "r3": r3.loc[c["r3"]], "r4": r4.loc[c["r4"]], "r5": r5.loc[c["r5"]]}
    R = {k: K.postos(M[k]) for k in ("r1", "r1_acaso", "r1_pesos", "r2", "r3", "r5", "dea", "sfa")}; R["r4"] = np.r_[R["dea"], R["sfa"]]; T, Q = {}, []
    for k in ("r1", "r2", "r3", "r4", "r5"):
        t = K.tabela(c[k], esc[k].values, R[k], d.uf.loc[c[k]].values)
        if k == "r1":
            for s in ("acaso", "pesos"): lo, hi = np.quantile(R["r1_" + s], [.025, .975], axis=0); t[f"pos_inf_{s}"], t[f"pos_sup_{s}"] = np.floor(lo).astype(int), np.ceil(hi).astype(int)
            x = d.ips_restrito.loc[c[k]].values; t["ips_sem_sobreposicao"], t["posicao_sem_sobreposicao"] = x, K.posto(x).astype(int)
        if k == "r3": t["escore_com_condicoes"] = t.cod_ibge.map(r3a); t["posicao_com_condicoes"] = t.escore_com_condicoes.rank(ascending=False, method="min")
        if k == "r3": A = M["r3_amb"]; ok = np.isfinite(A).all(0) & t.escore_com_condicoes.notna().values; q = np.stack([K.rankdata(-v[ok], method="min") for v in A]); lo, hi = np.quantile(q, [.025, .975], axis=0); t.loc[ok, "pos_inf_com_condicoes"], t.loc[ok, "pos_sup_com_condicoes"] = np.floor(lo), np.ceil(hi); Q.append(K.resumo("r3_condicoes", K.tabela(c[k][ok], t.escore_com_condicoes.values[ok], q, d.uf.loc[c[k][ok]].values), q))
        if k == "r4":
            for s, col in (("dea", "dea_produto"), ("sfa", "sfa_producao")): v = e[col].loc[c["r4"]].values; t["posicao_" + s] = K.posto(v).astype(int); lo, hi = np.quantile(R[s], [.025, .975], axis=0); t[f"pos_inf_{s}"], t[f"pos_sup_{s}"] = np.floor(lo).astype(int), np.ceil(hi).astype(int); Q.append(K.resumo("r4_" + s, K.tabela(c["r4"], v, R[s], d.uf.loc[c["r4"]].values), R[s]))
        t.insert(1, "municipio", d.municipio.loc[t.cod_ibge].values); t.insert(2, "uf", d.uf.loc[t.cod_ibge].values); t.insert(3, "porte", d.faixa.loc[t.cod_ibge].values); T[k] = t; Q.append(K.resumo(k, t, R[k])); col = [x for x in t if not x.endswith("_uf") and "uf_" not in x]
        t = t.sort_values(["posicao", "municipio"]); D.salvar(t[["cod_ibge", "municipio", "uf", "porte"] + [x for x in col if x not in ("cod_ibge", "municipio", "porte", "uf")]], f"ranking_{k[1]}_nacional")
        u = t[["uf", "cod_ibge", "municipio", "porte", "escore", "pos_uf", "pos_uf_inf", "pos_uf_sup", "municipios_uf", "faixa_posicao_uf", "posicao"]].rename(columns={"posicao": "posicao_nacional"}); u = u[u.municipios_uf >= 5].sort_values(["uf", "pos_uf"]); D.salvar(u.assign(cobertura_uf=u.uf.map(lambda s, n=d.groupby("uf").size(): n[s])), f"ranking_{k[1]}_estadual")
    Q = pd.DataFrame(Q); Q["nome"] = Q.ranking.str[:2].map(K.NOMES); D.salvar(Q, "resumo_confianca")
    D.salvar(pd.DataFrame([K.resumo("r1: só o acaso", K.tabela(c["r1"], esc["r1"].values, R["r1_acaso"], d.uf.loc[c["r1"]].values), R["r1_acaso"]), K.resumo("r1: só os pesos", K.tabela(c["r1"], esc["r1"].values, R["r1_pesos"], d.uf.loc[c["r1"]].values), R["r1_pesos"])]), "incerteza_ips_por_origem")
    # quadro único, com todos os municípios e o motivo de cada ausência
    q = d.reset_index()[["cod_ibge", "municipio", "uf", "regiao", "faixa", "pop_censo2022", "ips", "capacidade", "tributos", "transferencias", "anos", "recursos_moradores", "sai_bruto", "entra_bruto", "pct_fora", "papel_regional"]].rename(columns={"faixa": "porte", "anos": "anos_de_contas"})
    for k, t in T.items(): q = q.merge(t[["cod_ibge", "escore", "posicao", "pos_inf", "pos_sup", "faixa_posicao", "pos_uf"]].rename(columns=lambda x, k=k: x if x == "cod_ibge" else f"{k}_{x}"), on="cod_ibge", how="left")
    semc = ~q.cod_ibge.isin(d.index[d.capacidade.notna()]); mot = []
    for x in q.itertuples():
        f = [k for k in T if pd.isna(getattr(x, k + "_posicao"))]
        if not f: continue
        r = {"r1": "sem nota no IPS 2026", "r3": "sem nota no IPS 2026", "r5": "sem nota no IPS 2026 ou sem dados de internação"}
        for k in f: mot.append(dict(cod_ibge=x.cod_ibge, municipio=x.municipio, uf=x.uf, ranking=k, nome=K.NOMES[k], motivo="sem declaração de contas de prefeitura (não é um município comum)" if x.cod_ibge in (2605459, 5300108) and k != "r1" else r.get(k, "instalado depois do Censo 2010, sem as condições anteriores que o modelo exige" if not pd.isna(x.ips) else "sem nota no IPS 2026")))
    D.salvar(q, "quadro_municipios"); D.salvar(pd.DataFrame(mot), "municipios_sem_ranking"); n = len(d)
    cob = [dict(ranking=k, nome=K.NOMES[k], municipios=len(t), total=n, cobertura_pct=100 * len(t) / n, populacao_pct=100 * d.pop_censo2022.loc[t.cod_ibge].sum() / d.pop_censo2022.sum(), estados=int((t.groupby("uf").size() >= 5).sum())) for k, t in T.items()]; D.salvar(pd.DataFrame(cob), "cobertura")


def etapa_analises():
    from federa import fase5_analises as A
    A.rodar(*carregar())


def etapa_relatorio():
    from federa import fase5_figuras as G, fase5_relatorio as T
    G.todas(*carregar()); T.gerar(); time.sleep(10)                             # a pasta do projeto acrescenta metadados aos PNG depois de gravados
    raiz = config.ROOT; arq = sorted(p for q in (D.OUT, raiz / "relatorios" / "fase5") for p in q.rglob("*") if p.is_file())
    (config.MANIFEST / "fase5_saidas.jsonl").write_text("".join(json.dumps({"arquivo": str(p.relative_to(raiz)), "bytes": p.stat().st_size, "sha256": sha256(p)}, ensure_ascii=False) + "\n" for p in arq))


if __name__ == "__main__":
    q = argparse.ArgumentParser(); q.add_argument("--etapas", default="base,sorteios,rankings,analises,relatorio"); q.add_argument("--sorteios", type=int, default=1000); q.add_argument("--fronteira", type=int, default=200); o = q.parse_args()
    for e in o.etapas.split(","): t = time.time(); (etapa_sorteios(o.sorteios, o.fronteira) if e == "sorteios" else globals()["etapa_" + e]()); print("ok:", e, round(time.time() - t), "s", flush=True)
