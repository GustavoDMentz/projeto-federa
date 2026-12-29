"""Fontes e bases de trabalho da Fase IV (não altera arquivos das fases anteriores).

Matrizes de origem e destino:
- saúde e ensino superior: REGIC 2018 (percentual de deslocamentos por destino, segundo informantes locais);
- trabalho e estudo: microdados da amostra do Censo 2010, agregados por município (registros individuais não são guardados);
- totais de saída em 2022: Censo 2022 (SIDRA 10324 e 10329), sem município de destino.
"""
from __future__ import annotations
import json, os, subprocess, urllib.request, zipfile
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path
import numpy as np
import pandas as pd
from . import config
from .fetch import fetch, sha256, _append, _now, MANIFEST_FILE
from .fase3_dados import UFS

OUT = config.PROCESSED / "fase4"
RAWR, RAWU, RAWS = config.RAW / "ibge" / "regic2018", config.RAW / "ibge" / "munic", config.RAW / "ibge" / "censo2022_deslocamento"
CACHE = Path(os.environ.get("FEDERA_CACHE", "/tmp/federa_censo2010"))      # microdados: só em disco temporário
META = {"fase": "IV"}
R = "https://geoftp.ibge.gov.br/organizacao_do_territorio/divisao_regional/regioes_de_influencia_das_cidades"
RD, RP = R + "/Regioes_de_influencia_das_cidades_2018_Resultados_definitivos/base_tabular/", R + "/Regioes_de_influencia_das_cidades_2018_Resultados_preliminares/"
REGIC = [RD + "REGIC2018_Municipios_Ligacoes_e_atracao_xlsx.zip", RD + "REGIC2018_Cidades_v2.xlsx", RD + "REGIC2018_Municipios_Hierarquia_e_regiao.xlsx",
         RD + "REGIC2018_Arranjos_Populacionais_v2.xlsx", RP + "bases_tabulares_saude_20200609.zip", RP + "LEIA_ME.txt"]
P = "https://ftp.ibge.gov.br/Perfil_Municipios/"
MUNIC = {2018: P + "2018/Base_de_Dados/Base_MUNIC_2018_xlsx_20201103.zip", 2021: P + "2021/Base_de_Dados/Base_MUNIC_2021_20240425.xlsx"}
SIDRA = {"estudo_2022": "t/10324/n6/{n}/v/2021/p/2022/c468/all/c2/6794/c58/95253/c11322/all",
         "trabalho_2022": "t/10329/n6/{n}/v/13373/p/2022/c469/all/c2/6794/c386/9680/c2087/79177,79178"}
MICRO = "https://ftp.ibge.gov.br/Censos/Censo_Demografico_2010/Resultados_Gerais_da_Amostra/Microdados/{}.zip"
MICRO_ARQ = "SP1 SP2_RM MG RS BA PR RJ SC PE CE GO MA PA PB PI ES RN MT AL MS TO AM SE RO DF AC AP RR".split()
MIN_REG = 5                                                                  # fluxo publicado só com 5 ou mais registros da amostra
NIVEIS = {**{k: "basica" for k in ("01", "02", "03", "04", "05", "06")}, "07": "media", "08": "media", "09": "superior", "10": "superior", "11": "superior", "12": "superior"}


def salvar(df, nome):
    OUT.mkdir(parents=True, exist_ok=True)
    df.to_parquet(OUT / f"{nome}.parquet", index=False); df.to_csv(OUT / f"{nome}.csv", index=False)
    return df


def ler(nome):
    return pd.read_parquet(OUT / f"{nome}.parquet")


def fontes():
    t = [(u, RAWR / u.split("/")[-1], "ibge_regic2018") for u in REGIC] + [(u, RAWU / u.split("/")[-1], f"ibge_munic_{a}") for a, u in MUNIC.items()]
    with ThreadPoolExecutor(4) as ex: list(ex.map(lambda a: fetch(*a, timeout=60, meta=META), t))
    def um(a):
        n, q, u = a
        for _ in range(6):                                                   # a API às vezes corta a resposta: JSON incompleto é baixado de novo
            p = fetch(f"https://apisidra.ibge.gov.br/values/{q.format(n=f'in%20n3%20{u}')}", RAWS / n / f"{u}.json", f"sidra_{n}", timeout=60, meta=META)
            try: json.loads(p.read_text()); return
            except ValueError: p.unlink()
        raise RuntimeError(f"resposta incompleta repetida: {a}")
    with ThreadPoolExecutor(5) as ex: list(ex.map(um, [(n, q, u) for n, q in SIDRA.items() for u in UFS]))


# --------------------------------------------------------------------------------------------- Censo 2010, microdados
def _micro_um(arq):
    """Baixa um arquivo de microdados, registra o hash e devolve só somas por origem, destino e motivo."""
    CACHE.mkdir(parents=True, exist_ok=True); z = CACHE / f"{arq}.zip"; url = MICRO.format(arq); saida = CACHE / f"{arq}.parquet"
    if saida.exists(): return pd.read_parquet(saida)
    if not z.exists():
        part = z.with_suffix(".part"); urllib.request.urlretrieve(url, part); part.rename(z)
        _append(MANIFEST_FILE, {"fonte": "censo2010_microdados_amostra", "url": url, "arquivo": None, "bytes": z.stat().st_size, "sha256": sha256(z), "http_status": 200, "acesso_utc": _now(),
                                "obs": "registros individuais não guardados; só agregados municipais", **META})
    nome = [n for n in zipfile.ZipFile(z).namelist() if "Pessoas" in n]; S = []
    for n in nome:
        f = zipfile.ZipFile(z).open(n); l = f.readline(); L = len(l); resto = l
        while True:
            b = resto + f.read(L * 200_000 - len(resto)); k = len(b) // L; resto = b""
            if k == 0: break
            a = np.frombuffer(b[:k * L], dtype=np.uint8).reshape(k, L)
            if not (a[:, L - 1] == 10).all(): raise RuntimeError(f"{arq}: linha com tamanho diferente")
            c = lambda i, j: a[:, i - 1:j].copy().view(f"S{j - i + 1}").ravel()
            num = lambda x: pd.to_numeric(pd.Series(x).str.decode("latin1").str.strip(), errors="coerce")
            peso = num(c(29, 44)).to_numpy() / 1e13; ori = num(c(1, 7)).astype(int).to_numpy()
            esc, curso, lesc, mesc = c(147, 147), c(148, 149), c(168, 168), c(176, 182); ltr, mtr, ret = c(328, 328), c(336, 342), c(350, 350)
            for i, motivo in ((np.isin(esc, [b"1", b"2"]), "estudo"), (ltr != b" ", "trabalho")):
                loc, mun = (lesc, mesc) if motivo == "estudo" else (ltr, mtr)
                d = pd.DataFrame({"origem": ori[i], "local": pd.Series(loc[i]).str.decode("latin1"), "destino": num(mun[i]).fillna(0).astype(int).to_numpy(), "peso": peso[i]})
                if motivo == "estudo": d["tipo"] = pd.Series(curso[i]).str.decode("latin1").map(NIVEIS).fillna("ignorado"); d["rede"] = np.where(esc[i] == b"1", "publica", "particular")
                else: d["tipo"] = np.where(ret[i] == b"1", "retorno_diario", "outros"); d["rede"] = ""
                g = d.assign(motivo=motivo).groupby(["motivo", "tipo", "rede", "origem", "local", "destino"], as_index=False).agg(pessoas=("peso", "sum"), registros=("peso", "size")); S.append(g)
            if len(b) < L * 200_000 and k * L == len(b): break
    r = pd.concat(S).groupby(["motivo", "tipo", "rede", "origem", "local", "destino"], as_index=False).sum(); r.to_parquet(saida); return r


def censo2010_fluxos():
    with ProcessPoolExecutor(4) as ex: S = list(ex.map(_micro_um, MICRO_ARQ))
    return pd.concat(S).groupby(["motivo", "tipo", "rede", "origem", "local", "destino"], as_index=False).sum()
