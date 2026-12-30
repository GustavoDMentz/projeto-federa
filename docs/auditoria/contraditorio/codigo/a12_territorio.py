"""A12: contiguidade estrita dos grupos e risco de contar a economia mais de uma vez."""
from comum import *; from shapely.geometry import shape; from shapely import STRtree
g = json.loads((R/"raw/ibge/malha/municipios_qualidade_minima.geojson").read_text())["features"]; ids = np.array([int(f["properties"]["codarea"]) for f in g]); Gm = [shape(f["geometry"]).buffer(0) for f in g]; a, b = STRtree(Gm).query(Gm, predicate="intersects"); toca = {}; borda = {}
for i, j in zip(a, b):
    if i != j: toca.setdefault(ids[i], set()).add(ids[j]); x = Gm[i].intersection(Gm[j]); (borda.setdefault(ids[i], set()).add(ids[j]) if x.length > 1e-6 or x.area > 0 else None)
m = pq("fase7/fusao_municipios"); L = []; nm = dict(zip(m.cod_ibge, m.municipio+"/"+m.uf))
def conexo(v, V):
    v = set(v); f = [next(iter(v))]; ok = set(f)
    while f: f = [y for y in set().union(*(V.get(z, set()) for z in f)) & v - ok]; ok |= set(f)
    return ok == v
for k in ("pec188", "ate5mil", "ate10mil", "ate20mil"):
    q = m[m[k+"_papel"] != "sem mudança"]; gr = q.groupby(k+"_cod_sede").cod_ibge.apply(list); s = [c for c, v in gr.items() if not conexo(v, toca)]; e = [c for c, v in gr.items() if not conexo(v, borda)]; v = k+"_economia_realizavel_ano10_da_unidade"
    L.append(dict(regra=k, grupos=len(gr), sem_contato=len(s), sem_borda=len(e), ufs_misturadas=int((q.groupby(k+"_cod_sede").uf.nunique() > 1).sum()), soma_todas_as_linhas_bi=q[v].sum()/1e9, soma_so_sedes_bi=q.loc[q[k+"_papel"] == "sede", v].sum()/1e9, quais=", ".join(nm[c] for c in s[:6])))
salvar(pd.DataFrame(L), "a12_contiguidade")
