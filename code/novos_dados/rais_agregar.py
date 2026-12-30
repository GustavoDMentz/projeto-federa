"""Lê a Rais pública (sem identificação) por fluxo, sem gravar o arquivo aberto, e soma os vínculos de prefeituras, câmaras e autarquias por cidade. Uso: rais_agregar.py REGIAO"""
import io, re, sys, unicodedata
from pathlib import Path
import pandas as pd, py7zr, pyarrow as pa, pyarrow.csv as pc
from py7zr.io import Py7zIO, WriterFactory
B = Path(__file__).resolve().parents[2]; NAT = {1031, 1066, 1120, 1155, 1180, 1244, 1279, 1333}
norm = lambda s: re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower())
def achar(h):
    n = {norm(c): c for c in h}; r = {}
    P = dict(mun=r"^municipio(codigo)?$", nat=r"^naturezajuridica", tipo=r"^(ind)?tipovinculo|^tpvinculo", ativo=r"vinculoativo|^empem3112|ativo3112", motivo=r"^motivodesligamento", cbo=r"^cbo(ocupacao)?2002|cbo.*2002", idade=r"^idade", horas=r"qtdhoracontr|horascontr|horacontrat", rem=r"^vlremmedianom$|remunmedia(nom|nominal)|remmed(nom|r)|remuneracaomedianominal|vlremunmedianom", dez=r"^vlremdezembronom$|remundezembro(nom)|remuneracaodezembronominal|vlremundezembronom")
    for k, p in P.items():
        c = [v for q, v in n.items() if re.search(p, q) and not q.startswith("faixa") and "sm" != q[-2:]]
        r[k] = c[0] if c else None
    return r
class Fluxo(Py7zIO):
    BLOCO = 48 << 20
    def __init__(s): s.buf = bytearray(); s.h = None; s.p = []; s.lidos = 0; s.tam = 0
    def write(s, b):
        s.buf += b; s.tam += len(b)
        if len(s.buf) >= s.BLOCO: i = s.buf.rfind(b"\n") + 1; s.tratar(bytes(s.buf[:i])); del s.buf[:i]
        return len(b)
    def fim(s):
        if s.buf: s.tratar(bytes(s.buf)); s.buf.clear()
    def tratar(s, b):
        if s.h is None:
            l, b = b.split(b"\n", 1); l = l.decode("latin1").strip("\r"); s.sep = ";" if l.count(";") > l.count(",") else ","; s.h = [c.strip().strip('"') for c in l.split(s.sep)]; s.c = achar(s.h); print("colunas:", s.c, flush=True)
            if None in [v for k, v in s.c.items() if k != "dez"]: raise SystemExit(f"coluna não achada em {s.h}")
        if not b.strip(): return
        v = [c for c in s.c.values() if c]; t = pc.read_csv(pa.BufferReader(b), read_options=pc.ReadOptions(column_names=s.h, encoding="latin1", use_threads=False), parse_options=pc.ParseOptions(delimiter=s.sep), convert_options=pc.ConvertOptions(include_columns=v, column_types={c: pa.string() for c in v}))
        s.lidos += t.num_rows; d = t.to_pandas(); d.columns = [k for k, c in s.c.items() if c]; i = lambda x: pd.to_numeric(x.str.strip(), errors="coerce").fillna(-1).astype("int64"); d["nat"] = i(d.nat); d = d[d.nat.isin(NAT)]
        if d.empty: return
        f = lambda x: pd.to_numeric(x.str.strip().str.replace(".", "", regex=False).str.replace(",", ".", regex=False) if x.str.contains(",").any() else x, errors="coerce")
        o = pd.DataFrame(dict(mun=i(d.mun), nat=d.nat, tipo=i(d.tipo), ativo=i(d.ativo), motivo=i(d.motivo), cbo4=i(d.cbo) // 100, idade=pd.cut(i(d.idade), [-2, 0, 24, 34, 44, 49, 54, 59, 64, 69, 74, 200], labels=[-1, 0, 25, 35, 45, 50, 55, 60, 65, 70, 75]).astype(int))); h, r = f(d.horas), f(d.rem); ok = (h > 0) & (r > 0); o["n"] = 1; o["n_rem"] = ok.astype(int); o["rem"] = r.where(ok, 0); o["horas"] = h.where(ok, 0); o["folha"] = r.clip(lower=0).fillna(0)
        s.p.append(o.groupby(list(o.columns[:7]), as_index=False).sum())
        if len(s.p) > 20: s.p = [juntar(s.p)]
    def read(s, n=None): return b""
    def seek(s, o, w=0): return 0
    def flush(s): pass
    def size(s): return s.tam
def juntar(L): d = pd.concat(L); return d.groupby(["mun", "nat", "tipo", "ativo", "motivo", "cbo4", "idade"], as_index=False).sum()
class Fab(WriterFactory):
    def __init__(s): s.f = []
    def create(s, nome): print("arquivo", nome, flush=True); s.f.append(Fluxo()); return s.f[-1]
if __name__ == "__main__":
    reg = sys.argv[1]; fab = Fab()
    with py7zr.SevenZipFile(B / f"raw/novos_dados/rais/2024_{reg}.7z") as z: z.extractall(factory=fab)          # confere o CRC de cada arquivo
    for x in fab.f: x.fim()
    p = [q for x in fab.f for q in x.p]; print(reg, "vínculos lidos", sum(x.lidos for x in fab.f), "bytes", sum(x.tam for x in fab.f))
    if p: d = juntar(p); d.to_parquet(B / f"raw/novos_dados/rais/agregado_2024_{reg}.parquet"); print(reg, "municipais", d.n.sum(), "ativos", d.n[d.ativo == 1].sum(), "cidades", d.mun.nunique())
