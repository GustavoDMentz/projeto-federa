"""Testes da infraestrutura pública por dono: refaz as contagens por outro caminho, direto dos arquivos brutos.
Uso: python3 -I code/tests/test_infraestrutura.py"""
import gzip, hashlib, json, os, sys
from pathlib import Path
import pandas as pd

R = Path(__file__).resolve().parents[2]; B = Path(os.environ.get("FEDERA_ROOT", R)); S, W = R / "processed/infraestrutura", R / "raw/infraestrutura"
T = pd.read_parquet(S / "infraestrutura_municipal.parquet"); D = pd.read_parquet(S / "dicionario.parquet"); PUB = ["municipal", "estadual", "federal", "empresa_publica", "consorcio"]
sys.path.insert(0, str(R / "code/infraestrutura")); import infraestrutura as I


def test_uma_linha_por_municipio():
    L = json.loads((B / "raw/ibge/localidades_municipios.json").read_text(encoding="utf-8")); assert len(T) == 5571 and set(T.cod_ibge) == {int(x["id"]) for x in L} and T.cod_ibge.is_unique


def test_escolas_valor_a_valor():
    j = json.loads(gzip.decompress((W / "ibge_pesquisa13_escolas_2024.json.gz").read_bytes())); v = {}
    for p in j["partes"]:
        for x in p["resposta"]:
            for r in x["res"]: v[(x["id"], r["localidade"])] = r["res"]["2024"]
    assert j["periodo"][0]["periodo"] == "2024" and "Educação Básica 2024" in j["periodo"][0]["fonte"][0]; z = lambda s: 0 if s == "-" else int(s); n = 0
    for r in T.itertuples():
        l = "53" if r.cod_ibge == 5300108 else str(r.cod_ibge)[:6]
        for k, ids in I.ESCOLAS.items():
            for o, i in zip(I.DONOS_ESC, ids):
                a = getattr(r, f"escolas_{k}__{o}"); b = v.get((i, l)); assert (pd.isna(a) and b is None) or int(a) == z(b), (r.municipio, k, o, a, b); n += 1
        for k, i in I.ESC_TOTAL.items():
            a, b = getattr(r, f"escolas_{k}__total"), v.get((i, l)); assert (pd.isna(a) and b is None) or int(a) == z(b), (r.municipio, k)
    assert n == 5571 * 16


def test_donos_somam_o_total_da_etapa():
    for k in I.ESCOLAS: d = T[[f"escolas_{k}__{o}" for o in I.DONOS_ESC]].sum(axis=1, min_count=4) - T[f"escolas_{k}__total"]; assert (d.dropna() == 0).all(), k
    d = T[[f"matriculas_medio__{o}" for o in I.DONOS_ESC]].sum(axis=1, min_count=4) - T.matriculas_medio__total; assert (d.dropna() == 0).all()
    f = T[["escolas_anos_iniciais__total", "escolas_anos_finais__total"]].max(axis=1); assert (T.escolas_fundamental__total >= f).fillna(True).all()


def test_saude_por_outro_caminho():
    d = pd.read_parquet(W / "cnes_estabelecimentos_dez2024.parquet"); c = d.municipio_cnes.str[:6]; x = d[(d.municipio_cnes != "Total") & (d.tipo != "Total")]
    for e, o in I.ESFERA.items():
        for k, t in I.GRUPOS.items():
            n = f"{k}__{o}"
            if n not in T: continue
            s = x[(x.esfera == e) & x.tipo.isin(t)].groupby(c).quantidade.sum(); s.index = s.index.astype(int); a = T.set_index(T.cod_ibge // 10)[n].dropna().astype(int); a = a[a > 0]; assert a.to_dict() == s.astype(int).to_dict(), n
    t = d[(d.municipio_cnes != "Total") & (d.tipo == "Total")]                                     # a coluna Total da fonte é a soma dos tipos
    assert (x.groupby(["esfera", "municipio_cnes"]).quantidade.sum() == t.set_index(["esfera", "municipio_cnes"]).quantidade.reindex(x.groupby(["esfera", "municipio_cnes"]).quantidade.sum().index)).all()


def test_todo_tipo_classificado_uma_vez():
    g = [t for l in I.GRUPOS.values() for t in l]; assert len(g) == len(set(g)) and not set(g) & set(I.FORA); d = pd.read_parquet(S / "saude_por_tipo_e_dono.parquet"); assert set(d.tipo) <= set(g) | set(I.FORA) and (d[d.tipo.isin(I.FORA)].grupo == "fora_da_contagem").all()


def test_soma_dos_grupos():
    for o in PUB: assert (T[[f"{k}__{o}" for k in I.GRUPOS]].sum(axis=1) == T[f"saude__{o}"].fillna(0)).all(), o


def test_totais_batem_com_a_fonte():
    c = pd.read_parquet(S / "conferencia_totais.parquet"); assert len(c) > 60 and (c.diferenca == 0).all()


def test_leitos_iguais_aos_da_fase_4():
    b = pd.read_parquet(B / "raw/datasus/cnes_leitos_sus_dez2024.parquet")
    for e, o in I.ESFERA.items(): assert T[f"leitos_sus__{o}"].sum() == b[e].sum(), o


def test_vazio_nao_vira_zero():
    b = T[T.cod_ibge == 5101837].iloc[0]; n = [c for c in T if "__" in c]; assert b[n].isna().all() and T[T.cod_ibge != 5101837][n].notna().all().all(); L = pd.read_parquet(S / "lacunas.parquet"); assert set(L[L.cod_ibge == 5101837].bloco) == {"unidades de saúde", "escolas"}


def test_dicionario():
    assert list(D.coluna) == list(T.columns) and D.o_que_e.str.len().gt(0).all() and (D.municipios_com_dado == [T[c].notna().sum() for c in D.coluna]).all()


def test_manifesto():
    n = 0
    for l in (R / "manifest/manifest.jsonl").read_text(encoding="utf-8").splitlines():
        x = json.loads(l)
        if x.get("fase") == "infraestrutura": p = R / x["arquivo"]; assert hashlib.sha256(p.read_bytes()).hexdigest() == x["sha256"] and p.stat().st_size == x["bytes"], p; n += 1
    assert n == 4


if __name__ == "__main__":
    f = 0
    for k, v in list(globals().items()):
        if k.startswith("test_"):
            try: v(); print("ok", k)
            except AssertionError as e: print("FALHOU", k, e); f = 1
    sys.exit(f)
