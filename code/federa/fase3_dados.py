"""Fontes e base de trabalho da Fase III (não altera arquivos das Fases I e II)."""
from __future__ import annotations
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
import pandas as pd
from . import config
from .fetch import fetch, sha256, MANIFEST_FILE

OUT = config.PROCESSED / "fase3"
RAW10, RAWM, RAWI = config.RAW / "ibge" / "censo2010", config.RAW / "ibge" / "malha", config.RAW / "ips"
UFS = "11 12 13 14 15 16 17 21 22 23 24 25 26 27 28 29 31 32 33 35 41 42 43 50 51 52 53".split()
# Censo 2010 (SIDRA): nome -> consulta. Condições anteriores ao gasto de 2019-2025.
C10 = {"alfabetizacao_2010": "t/1383/n6/{n}/v/1646/p/2010/c2/6794",
       "renda_mediana_2010": "t/3974/n6/{n}/v/3993/p/2010/c12085/100543/c58/95253",
       "classes_renda_2010": "t/3261/n6/{n}/v/1000096/p/2010/c386/9681,9682,9692",
       "urbanizacao_2010": "t/1378/n6/{n}/v/1000093/p/2010/c1/1/c2/0/c287/0/c455/0",
       "agua_rede_2010": "t/3218/n6/{n}/v/1000096/p/2010/c61/92853/c299/0/c67/0/c309/0",
       "esgoto_2010": "t/3218/n6/{n}/v/1000096/p/2010/c61/0/c299/9678/c67/0/c309/0",
       "pop_2010": "t/1378/n6/{n}/v/93/p/2010/c1/0/c2/0/c287/0/c455/0"}
MALHA = "https://servicodados.ibge.gov.br/api/v3/malhas/paises/BR?formato=application/vnd.geo+json&qualidade=minima&intrarregiao=municipio"
METOD = "https://ipsbrasil.org.br/relatorios/download/IPSBrasil2026_RMETODOLOGICO_PT_DIGITAL.pdf"


def salvar(df, nome):
    OUT.mkdir(parents=True, exist_ok=True)
    df.to_parquet(OUT / f"{nome}.parquet", index=False); df.to_csv(OUT / f"{nome}.csv", index=False)
    return df


def ler(nome):
    return pd.read_parquet(OUT / f"{nome}.parquet")


def fontes():
    """Baixa só o que faltar. As consultas do Censo 2010 vão por Estado: a nacional estoura o tempo da API."""
    t = [(f"https://apisidra.ibge.gov.br/values/{q.format(n=f'in%20n3%20{u}')}", RAW10 / n / f"{u}.json", f"sidra_{n}") for n, q in C10.items() for u in UFS]
    t += [(MALHA, RAWM / "municipios_qualidade_minima.geojson", "ibge_malha_municipal"), (METOD, RAWI / "ips_brasil_2026_metodologia.pdf", "ips_2026_metodologia")]
    def um(a):
        """O IBGE às vezes corta a resposta no meio: JSON incompleto é descartado e baixado de novo."""
        for _ in range(6):
            p = fetch(*a, timeout=40, meta={"fase": "III"})
            if p.suffix == ".pdf": return
            try: json.loads(p.read_text()); return
            except ValueError: p.unlink()
        raise RuntimeError(f"resposta incompleta repetida: {a[0]}")
    with ThreadPoolExecutor(6) as ex: list(ex.map(um, t))
    # tira do manifesto só os registros da Fase III que ficaram de respostas cortadas (hash diferente do arquivo guardado)
    L = MANIFEST_FILE.read_text(encoding="utf-8").splitlines(); bom = []
    for l in L:
        r = json.loads(l)
        if r.get("fase") != "III" or r["sha256"] == sha256(config.ROOT / r["arquivo"]): bom.append(l)
    if len(bom) < len(L): MANIFEST_FILE.write_text("\n".join(bom) + "\n", encoding="utf-8")


def censo2010():
    s = []
    for n in C10:
        d = pd.DataFrame([r for u in UFS for r in json.loads((RAW10 / n / f"{u}.json").read_text())[1:]])
        # convenção do SIDRA: "-" é zero absoluto; "..", "..." e "X" são ausentes
        v = pd.to_numeric(d.V.replace("-", "0"), errors="coerce")
        s.append(v.groupby(d.D1C.astype(int)).sum(min_count=1).rename(n))
    c = pd.concat(s, axis=1); c.index.name = "cod_ibge"
    return c.rename(columns={"classes_renda_2010": "pobreza_dom_2010"}).reset_index()


def centroides():
    """Centroide de área do maior polígono de cada município (graus), da malha do IBGE."""
    r = []
    for f in json.loads((RAWM / "municipios_qualidade_minima.geojson").read_text())["features"]:
        g = f["geometry"]; best = (-1, 0, 0)
        for p in ([g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]):
            a = np.array(p[0]); x, y = a[:, 0], a[:, 1]; k = x[:-1] * y[1:] - x[1:] * y[:-1]; A = k.sum() / 2
            if abs(A) > best[0]:
                best = (abs(A), *((((x[:-1] + x[1:]) * k).sum() / (6 * A), ((y[:-1] + y[1:]) * k).sum() / (6 * A)) if A else (x.mean(), y.mean())))
        r.append((int(f["properties"]["codarea"]), best[1], best[2]))
    return pd.DataFrame(r, columns=["cod_ibge", "lon", "lat"])


def regioes():
    r = []
    for m in json.loads((config.RAW / "ibge" / "localidades_municipios.json").read_text()):
        i = m.get("regiao-imediata") or {}
        r.append((m["id"], (i.get("regiao-intermediaria") or {}).get("id"), i.get("id")))
    return pd.DataFrame(r, columns=["cod_ibge", "reg_intermediaria", "reg_imediata"])


def dicionario():
    d = pd.read_csv(Path(__file__).parent / "ips_indicadores_2026.csv", sep=";", dtype={"ano": str, "transformacao": str, "bloco_servicos": str})
    d["coluna_exportacao"] = d.coluna_exportacao.where(d.coluna_exportacao != "=", d.indicador)
    return d.fillna({"transformacao": "", "bloco_servicos": ""})


def normalizados(b, dic, corrigir=True):
    """Indicadores de 0 (pior limite) a 1 (melhor limite), com limites e transformações do relatório metodológico."""
    col = {c[7:].strip(): c for c in b.columns if c.startswith("ips26__")}; U = {}
    for r in dic.itertuples():
        x = b[col[r.coluna_exportacao if corrigir else r.indicador]].astype(float); hi, lo = r.limite_superior, r.limite_inferior
        if r.indicador == "Violência Contra Indígenas": x = x.fillna(0)     # sem caso registrado: o cálculo oficial usa zero
        if r.transformacao.startswith("cat"): x = pd.Series(np.searchsorted([float(k) for k in r.transformacao.split(":")[1].split(",")], x, side="left") + 0., index=x.index)
        x = x.clip(min(hi, lo), max(hi, lo))
        if r.transformacao == "log": x, hi, lo = np.log1p(x), np.log1p(hi), np.log1p(lo)
        U[r.indicador] = (x - lo) / (hi - lo)
    return pd.DataFrame(U)


def pesos_efetivos(b, dic):
    """Recupera os pesos usados no IPS pela regressão de cada componente publicado nos seus indicadores normalizados.
    Serve de conferência (R² perto de 1 = componente reproduzido) e revela colunas trocadas na exportação do site."""
    res = []; P = {}
    for corr in (False, True):
        U = normalizados(b, dic, corr)
        for k, g in dic.groupby("componente", sort=False):
            y = b["ips26__" + k]; A = np.c_[np.ones(len(b)), U[g.indicador]]; be = np.linalg.lstsq(A, y, rcond=None)[0]; e = y - A @ be
            res.append(dict(componente=k, rotulos="corrigidos" if corr else "como na exportação", r2=1 - e.var() / y.var(), erro_padrao=e.std()))
            if corr: P.update(dict(zip(g.indicador, be[1:])))
    r = pd.DataFrame(res).pivot(index="componente", columns="rotulos", values=["r2", "erro_padrao"]); r.columns = [f"{a}_{'corrigido' if 'corr' in c else 'exportacao'}" for a, c in r.columns]
    return P, r.reindex(dic.componente.unique()).reset_index()


def base():
    """Monta a base de análise: resultados (IPS e duas versões), gasto por habitante, controles e localização."""
    b = pd.read_parquet(config.PROCESSED / "base_municipal_consolidada.parquet"); b["cod_ibge"] = b.cod_ibge.astype(int)
    b = b[b["ips26__Índice de Progresso Social"].notna()].reset_index(drop=True)
    f2 = pd.read_parquet(config.PROCESSED / "fase2" / "indicadores_municipais.parquet")
    dic = dicionario(); P, rep = pesos_efetivos(b, dic); dic["peso_efetivo"] = dic.indicador.map(P); U = normalizados(b, dic)
    comps = list(dic.componente.unique()); C = pd.DataFrame({k: b["ips26__" + k] for k in comps})
    for k, g in dic.groupby("componente"):                                   # refeito só onde algo sai
        if (g.no_restrito == 0).any():
            s = g[g.no_restrito == 1]; C[k] = 100 * (U[s.indicador] * s.peso_efetivo.values).sum(axis=1) / s.peso_efetivo.sum()
    d = pd.DataFrame({"cod_ibge": b.cod_ibge, "ips": b["ips26__Índice de Progresso Social"], "ips_restrito": C.values.reshape(-1, 3, 4).mean(2).mean(1)})
    for q in ("saude", "educacao", "urbano"):
        s = dic[dic.bloco_servicos == q]; d["serv_" + q] = 100 * (U[s.indicador] * s.peso_efetivo.values).sum(axis=1) / s.peso_efetivo.sum()
    d["servicos"] = d[["serv_saude", "serv_educacao", "serv_urbano"]].mean(axis=1)
    d["coleta_lixo"] = 100 * U["Domicílios com Coleta de Resíduos Adequada"]
    for n, k in (("dim_necessidades", "Necessidades Humanas Básicas"), ("dim_fundamentos", "Fundamentos do Bem-estar"), ("dim_oportunidades", "Oportunidades")): d[n] = b["ips26__" + k]
    d = d.merge(f2, on="cod_ibge", how="left").merge(censo2010(), on="cod_ibge", how="left").merge(centroides(), on="cod_ibge", how="left").merge(regioes(), on="cod_ibge", how="left")
    d["renda_mediana_2022"] = d.cod_ibge.map(b.set_index("cod_ibge").renda_dom_pc_mediana_2022)
    # gasto por habitante, R$ de 2025, média 2019-2025 sem 2023 e sem as declarações anômalas da Fase II
    d["gasto"] = d.desp_total_exceto_intra_liq_pc_m; d["g_saude"], d["g_educ"], d["g_admleg"] = d.desp_f10_saude_liq_pc_m, d.desp_f12_educacao_liq_pc_m, d.admleg_pc_m
    prev = b.set_index("cod_ibge")["desp_f09_previdencia_liq_real_pc__media_2019_2025"].fillna(0) + b.set_index("cod_ibge")["desp_f28_encargos_especiais_liq_real_pc__media_2019_2025"].fillna(0)
    d["gasto_sem_prev"] = d.gasto - d.cod_ibge.map(prev); d.loc[d.gasto_sem_prev <= 0, "gasto_sem_prev"] = np.nan
    d["g_outros"] = d.gasto - d.g_saude - d.g_educ
    for n, s in dict(lgasto="gasto", lgasto_sp="gasto_sem_prev", lsaude="g_saude", leduc="g_educ", ladm="g_admleg", lpop="pop_censo2022", ldens="densidade_hab_km2", lrenda22="renda_mediana_2022", lrenda10="renda_mediana_2010", lpib="pib_pc_m").items():
        d[n] = np.log(d[s].where(d[s] > 0))
    d = d.rename(columns={"taxa_urbanizacao_2022": "urb22", "share_renda_pc_ate_1_2_sm_2022": "pobreza22", "pop_65mais_share_2022": "idosos22", "pop_0_14_share_2022": "jovens22"})
    if d.urb22.max() > 1.5: d["urb22"] /= 100
    for c in ("urbanizacao_2010", "agua_rede_2010", "esgoto_2010", "pobreza_dom_2010", "alfabetizacao_2010"): d[c] /= 100
    d["motivo_exclusao"] = np.select([d.gasto.isna(), d.renda_mediana_2010.isna()], ["sem declaração de contas municipal", "município sem dados no Censo 2010"], "")
    return d, dic, rep


CONT22 = ["lrenda22", "pobreza22", "ldens", "urb22", "idosos22", "jovens22"]
PRE10 = ["lrenda10", "pobreza_dom_2010", "alfabetizacao_2010", "urbanizacao_2010", "agua_rede_2010", "esgoto_2010"]


def amostra(d):
    c = ["ips", "ips_restrito", "servicos", "lgasto", "lgasto_sp", "lsaude", "leduc", "g_outros", "lpop", "lat", "reg_intermediaria"] + CONT22 + PRE10
    a = d.dropna(subset=c); return a[a.g_outros > 0].reset_index(drop=True)
