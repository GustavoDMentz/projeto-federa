"""Bases de trabalho da Fase VII (contrafactuais). Só lê as fases anteriores."""
from __future__ import annotations
import json, urllib.parse
import numpy as np
import pandas as pd
from . import config, fpm
from .fetch import fetch_json

OUT = config.PROCESSED / "fase7"
RAW7 = config.RAW / "siconfi" / "estados"
FAIXAS = ["até 5 mil", "5 a 10,2 mil", "10,2 a 17 mil", "17 a 30,6 mil", "30,6 a 50,9 mil", "50,9 a 101,9 mil", "101,9 a 156,2 mil", "156,2 a 500 mil", "mais de 500 mil"]
FUNCOES = {"adm": "desp_f04_administracao_liq", "leg": "desp_f01_legislativa_liq", "saude": "desp_f10_saude_liq", "educ": "desp_f12_educacao_liq"}


def salvar(d: pd.DataFrame, nome: str) -> pd.DataFrame:
    OUT.mkdir(parents=True, exist_ok=True); d.to_parquet(OUT / f"{nome}.parquet", index=False); d.to_csv(OUT / f"{nome}.csv", index=False); return d


def ler(nome: str, fase: str = "fase7") -> pd.DataFrame:
    return pd.read_parquet(config.PROCESSED / fase / f"{nome}.parquet")


def fontes():
    """Receita do Fundeb dos 26 governos estaduais em 2025 (27 consultas pequenas à API oficial do Tesouro)."""
    ufs = sorted(pd.read_parquet(config.INTERIM / "municipios_ibge.parquet").cod_uf.astype(int).unique())
    for c in ufs:
        q = urllib.parse.urlencode({"an_exercicio": 2025, "no_anexo": "DCA-Anexo I-C", "id_ente": c})
        fetch_json(f"{config.SICONFI_API}/dca?{q}", RAW7 / f"dca_2025_receitas_{c}.json", "siconfi_dca_estados", meta={"fase": "VII"})


def fundeb_estados() -> pd.Series:
    """Fundeb (sem a complementação da União) recebido pelo governo de cada Estado, 2025."""
    o = {}
    for p in RAW7.glob("dca_2025_receitas_*.json"):
        it = json.loads(p.read_text())["items"]; v = [i["valor"] for i in it if i["cod_conta"] and str(i["conta"]).startswith("1.7.5.1.00.0.0") and i["coluna"] == "Receitas Brutas Realizadas"]
        o[int(p.stem.split("_")[-1])] = sum(v) if v else np.nan
    m = pd.read_parquet(config.INTERIM / "municipios_ibge.parquet").drop_duplicates("cod_uf"); m = dict(zip(m.cod_uf.astype(int), m.uf))
    return pd.Series(o).rename(index=m)


def _censo22(v: str) -> pd.Series:
    j = json.loads((config.RAW / "ibge" / "fase6" / f"{v}_2022.json").read_text())[1:]; k = pd.DataFrame(dict(c=[int(i["D1C"]) for i in j], v=[0. if i["V"] == "-" else pd.to_numeric(i["V"], errors="coerce") for i in j])); assert k.c.is_unique, v
    return k.set_index("c").v


def _dca_extra(ano: int) -> pd.DataFrame:
    """Contas que a Fase I não separou: Fundeb recebido, ITBI, IPTU e ISS (nominais)."""
    d = pd.read_parquet(config.INTERIM / f"siconfi_dca_{ano}_long.parquet", columns=["cod_ibge", "conta", "coluna", "valor"], filters=[("anexo_key", "==", "receitas"), ("coluna", "==", "Receitas Brutas Realizadas")])
    d["cod_ibge"] = d.cod_ibge.astype(int); g = lambda m: d[m].groupby("cod_ibge").valor.sum()
    s = d.conta.astype(str)
    itbi = s.str.match(r"1\.1\.1\.2\.53\.0\.0") if s.str.match(r"1\.1\.1\.2\.53\.0\.0").any() else s.str.contains("Transmissão", regex=False) & s.str.contains(r"\.0\.0 - ") & s.str.contains("Inter Vivos", case=False)
    return pd.DataFrame({"fundeb": g(s.str.startswith("1.7.5.1.00.0.0")), "itbi": g(itbi), "iptu": g(s.str.match(r"1\.1\.1\.2\.50\.0\.0")), "iss": g(s.str.match(r"1\.1\.1\.4\.51\.0\.0"))})


def carregar() -> pd.DataFrame:
    """Uma linha por município que recebe FPM. Fluxos de 2025; na falta, 2024 em reais de 2025 (coluna ano_dca)."""
    c = ler("cenarios_municipios", "fase2"); c = c[[k for k in c.columns if not k.startswith(("S", "dif_"))]].copy()
    b3 = ler("base_analise_fase3", "fase3"); b = c.merge(b3[["cod_ibge", "lon", "lat", "reg_imediata", "area_km2", "densidade_hab_km2", "urb22", "pobreza22", "share_renda_pc_ate_1_4_sm_2022", "jovens22", "idosos22", "pib_pc_m", "renda_mediana_2022"]], on="cod_ibge", how="left")
    fat = pd.read_parquet(config.INTERIM / "ipca_fatores_anuais.parquet").set_index("ano").fator_para_base
    p = pd.read_parquet(config.PROCESSED / "painel_municipal_anual.parquet", columns=["cod_ibge", "ano", "desp_total_exceto_intra_liq", "desp_pessoal_liq", "desp_pessoal_intra_liq", "fpm_bruto", "fpm_deducao_fundeb", "rec_corrente_bruta"] + list(FUNCOES.values())); p["cod_ibge"] = p.cod_ibge.astype(int)
    ruim = set(map(tuple, ler("declaracoes_anomalas_excluidas", "fase2")[["cod_ibge", "ano"]].drop_duplicates().astype(int).values))
    x, e = {}, {}
    for a in (2025, 2024):
        q = p[p.ano == a].set_index("cod_ibge").drop(columns="ano"); q = q[[(i, a) not in ruim for i in q.index]].join(_dca_extra(a)); q = q[q.rec_corrente_bruta.notna()]; x[a] = q * fat[a]
    usa = b.ano_dca
    for v in x[2025].columns:
        b[v] = np.where(usa == 2025, b.cod_ibge.map(x[2025][v]), np.where(usa == 2024, b.cod_ibge.map(x[2024][v]), np.nan))
    b["desp"] = b.pop("desp_total_exceto_intra_liq"); b = b.rename(columns={v: k for k, v in FUNCOES.items()}); b = b.drop(columns=["rec_corrente_bruta"])
    b["outras"] = b.desp - b[["adm", "leg", "saude", "educ"]].sum(axis=1, min_count=4)
    b.loc[b.desp <= 0, "desp"] = np.nan
    b["pct_pessoal"] = (b.desp_pessoal_liq - b.desp_pessoal_intra_liq.fillna(0)) / b.desp
    # necessidades sociais: Censo 2022 (as tabelas foram baixadas na Fase VI)
    for v in ("alfabetizacao", "agua_rede", "esgoto", "lixo_coletado"): b[v + "_2022"] = b.cod_ibge.map(_censo22(v))   # direto do arquivo do IBGE: a base da Fase VI não traz as cidades maiores
    b["analfabetismo"] = 1 - b.alfabetizacao_2022 / 100
    b["sem_saneamento"] = 1 - b[["agua_rede_2022", "esgoto_2022", "lixo_coletado_2022"]].mean(axis=1, skipna=False) / 100
    # médias de vários anos (reais de 2025) para os gastos usados nas simulações 4 e 5
    m = ler("indicadores_municipais", "fase2").set_index("cod_ibge")
    for k, v in {**FUNCOES, "desp": "desp_total_exceto_intra_liq", "rec": "rec_corrente_bruta"}.items(): b[k + "_m"] = b.cod_ibge.map(m[v + "_r_m"])
    b["outras_m"] = b.desp_m - b[["adm_m", "leg_m", "saude_m", "educ_m"]].sum(axis=1, min_count=4)
    b.loc[b.outras_m <= 0, "outras_m"] = np.nan
    return b.reset_index(drop=True)


def vizinhos(cods) -> dict[int, set[int]]:
    """Municípios que se tocam na malha do IBGE (tolerância de 0,005 grau, cerca de 500 m)."""
    from shapely.geometry import shape
    from shapely import STRtree
    g = json.loads((config.RAW / "ibge" / "malha" / "municipios_qualidade_minima.geojson").read_text())["features"]
    ids = np.array([int(f["properties"]["codarea"]) for f in g]); G = [shape(f["geometry"]).buffer(0) for f in g]
    a, b = STRtree(G).query([x.buffer(.005) for x in G], predicate="intersects"); ok = set(cods); o = {int(i): set() for i in ids if i in ok}
    for i, j in zip(ids[a], ids[b]):
        if i != j and i in ok and j in ok: o[int(i)].add(int(j))
    return o


def km(lon1, lat1, lon2, lat2):
    a, b, c, d = map(np.radians, (lon1, lat1, lon2, lat2)); h = np.sin((d - b) / 2) ** 2 + np.cos(b) * np.cos(d) * np.sin((c - a) / 2) ** 2; return 2 * 6371 * np.arcsin(np.sqrt(h))
