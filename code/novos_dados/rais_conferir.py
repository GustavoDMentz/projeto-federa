"""Reconta a região Norte com código separado (texto puro, sem pandas na leitura) e compara com o agregado."""
from collections import Counter; from pathlib import Path
import py7zr, pandas as pd
from py7zr.io import Py7zIO, WriterFactory
B = Path(__file__).resolve().parents[2]; NAT = {b"1031", b"1066", b"1120", b"1155", b"1180", b"1244", b"1279", b"1333"}; C = Counter(); F = Counter()
class X(Py7zIO):
    r = b""; h = None
    def write(s, b):
        L = (s.r + b).split(b"\n"); s.r = L.pop()
        for l in L: s.linha(l)
        return len(b)
    def linha(s, l):
        import csv
        if s.h is None: t = l.decode("latin1"); s.sep = b";" if t.count(";") > t.count(",") else b","; h = [c.strip().strip('"') for c in t.strip().split(s.sep.decode())]; s.h = [h.index(c) for c in ("Natureza Jurídica - Código", "Município - Código", "Ind Vínculo Ativo 31/12 - Código", "Vl Rem Média Nom")]; s.nc = len(h); return
        c = l.split(s.sep)
        if len(c) != s.nc: c = [x.encode("latin1") for x in next(csv.reader([l.decode("latin1")], delimiter=s.sep.decode()))]
        c = [c[i].strip().strip(b'"') for i in s.h]
        if c[0] in NAT and c[2].lstrip(b"0") == b"1": C[int(c[1])] += 1; F[int(c[1])] += max(float(c[3].replace(b",", b".") or 0), 0)
    def read(s, n=None): return b""
    def seek(s, o, w=0): return 0
    def flush(s): pass
    def size(s): return 0
class W(WriterFactory):
    def create(s, n): s.x = X(); return s.x
w = W()
with py7zr.SevenZipFile(B / "raw/novos_dados/rais/2024_NORTE.7z") as z: z.extractall(factory=w)
if w.x.r: w.x.linha(w.x.r)
a = pd.read_parquet(B / "raw/novos_dados/rais/agregado_2024_NORTE.parquet"); a = a[a.ativo == 1].groupby("mun")[["n", "folha"]].sum(); c = pd.Series(C); f = pd.Series(F)
print("cidades", len(c), "| vínculos iguais em", int((a.n.reindex(c.index) == c).sum()), "| total", c.sum(), a.n.sum(), "| maior diferença relativa da folha", float((a.folha.reindex(f.index) / f - 1).abs().max()))
