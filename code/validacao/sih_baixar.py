"""SIH/SUS, arquivos reduzidos (RD) de 2024: soma internações por residência x internação x complexidade. O microdado é descartado depois de somado.
Uso: python3 -I code/validacao/sih_baixar.py <pasta de saída>      (exige o pacote datasus-dbc; cerca de 20 a 40 minutos)"""
import sys, os, io, time, subprocess, numpy as np, pandas as pd, datasus_dbc
from concurrent.futures import ProcessPoolExecutor
D = sys.argv[1]; os.makedirs(D, exist_ok=True)
UF = "RR AP AC RO TO SE AM AL MS DF ES MT PB RN PI MA PA GO CE SC PE RJ BA PR RS MG SP".split()
def um(a):
    uf, m = a; o = f"{D}/{uf}{m:02d}.parquet"
    if os.path.exists(o): return a, "pronto"
    for t in range(4):
        r = subprocess.run(["curl", "-s", "--max-time", "300", f"ftp://ftp.datasus.gov.br/dissemin/publicos/SIHSUS/200801_/Dados/RD{uf}24{m:02d}.dbc"], capture_output=True)
        try:
            b = datasus_dbc.decompress_bytes(r.stdout); b = bytes(b); n = int.from_bytes(b[4:8], "little"); h = int.from_bytes(b[8:10], "little"); L = int.from_bytes(b[10:12], "little"); f = []; p = 32; q = 1
            while b[p] != 13: f.append((b[p:p+11].split(b"\0")[0].decode(), q, b[p+16])); q += b[p+16]; p += 32
            A = np.frombuffer(b, np.uint8, n*L, h).reshape(n, L); g = {k: (i, w) for k, i, w in f}; c = lambda k: np.ascontiguousarray(A[:, g[k][0]:g[k][0]+g[k][1]]).view(f"S{g[k][1]}")[:, 0]
            d = pd.DataFrame(dict(res=c("MUNIC_RES").astype(str), mov=c("MUNIC_MOV").astype(str), cx=c("COMPLEX").astype(str), valor=np.char.strip(c("VAL_TOT")).astype(float))); d["n"] = 1
            d.groupby(["res", "mov", "cx"], as_index=False)[["n", "valor"]].sum().assign(uf=uf, mes=m).to_parquet(o, index=False); return a, n
        except Exception as e: err = repr(e)[:150]; time.sleep(3)
    return a, err
if __name__ == "__main__":
    t = time.time()
    with ProcessPoolExecutor(3) as e:
        for a, r in e.map(um, [(u, m) for u in UF for m in range(1, 13)]): print(a, r, round(time.time()-t), flush=True)
