"""Confere uma amostra aleatória das contas direto na API pública do Tesouro (Siconfi/DCA) e mede a dependência líquida do Fundeb."""
from comum import *; import urllib.request, urllib.parse; from concurrent.futures import ThreadPoolExecutor
p = pq("painel_municipal_anual"); p["cod_ibge"] = p.cod_ibge.astype(int); v18 = pd.read_parquet(R/"interim/siconfi_dca_2016_variaveis.parquet"); v18["cod_ibge"] = v18.cod_ibge.astype(int)
C = {"rec_corrente_bruta": ("I-C", ("1.0.0.0.00.",)), "rec_transf_uniao": ("I-C", ("1.7.1.0.00.", "1.7.2.1.00.00")), "rec_transf_estados": ("I-C", ("1.7.2.0.00.0.0", "1.7.2.2.00.00")), "desp_total_exceto_intra_liq": ("I-E", None)}
def pega(a):
    ano, c, x = a; u = "https://apidatalake.tesouro.gov.br/ords/siconfi/tt/dca?"+urllib.parse.urlencode({"an_exercicio": ano, "no_anexo": "DCA-Anexo "+x, "id_ente": c})
    for t in range(3):
        try: return a, json.load(urllib.request.urlopen(u, timeout=25))["items"]
        except Exception as e: err = str(e)
    return a, err
rng = np.random.default_rng(2026); J = []; ref = {2025: p[(p.ano == 2025) & p.rec_corrente_bruta.notna()].set_index("cod_ibge"), 2016: v18[v18.rec_corrente_bruta.notna()].set_index("cod_ibge")}
for ano, r in ref.items(): J += [(ano, int(c), x) for c in rng.choice(r.index, 30, replace=False) for x in ("I-C", "I-E")]
with ThreadPoolExecutor(6) as e: D = list(e.map(pega, J))
o = []
for (ano, c, x), it in D:
    if isinstance(it, str): o.append(dict(ano=ano, var="(sem resposta)", ok=False, dif=np.nan)); continue
    for v, (ax, pre) in C.items():
        if ax != x: continue
        if x == "I-C": pre_ = (pre[-1:] if ano == 2016 and len(pre) > 1 else pre[:1]); val = [i["valor"] for i in it if str(i["conta"]).startswith(pre_) and "Brutas Realizadas" in i["coluna"]]
        else: val = [i["valor"] for i in it if str(i["conta"]).startswith(("Despesas Exceto Intra", "Despesas (Exceto Intra")) and "Liquidadas" in i["coluna"]]
        b = ref[ano][v].get(c); o.append(dict(ano=ano, var=v, ok=bool(val) and abs(float(val[0])-b) < .01, dif=(float(val[0])/b-1 if val and b else np.nan)))
o = pd.DataFrame(o); salvar(o.groupby(["ano", "var"]).agg(n=("ok", "size"), iguais=("ok", "sum"), maior_dif_rel=("dif", lambda s: s.abs().max())).reset_index(), "fonte_siconfi")
d = pd.read_parquet(R/"interim/siconfi_dca_2025_long.parquet", columns=["cod_ibge", "conta", "coluna", "valor"], filters=[("anexo_key", "==", "receitas")]); print(d.coluna.value_counts().to_string()); c = d.conta.astype(str); br = d.coluna.str.contains("Brutas Realizadas"); g = lambda pre, m: d[c.str.startswith(pre) & m].groupby("cod_ibge").valor.sum(); T, Rr = g("1.7.0.0.00.0.0", br), g("1.0.0.0.00.0.0", br); dT, dR = (g(k, ~br).reindex(Rr.index).fillna(0) for k in ("1.7.0.0.00.0.0", "1.0.0.0.00.0.0")); F = g("1.7.5.1.00.0.0", br).reindex(Rr.index).fillna(0); UE = g("1.7.1.0.00.0.0", br)+g("1.7.2.0.00.0.0", br)
salvar(pd.DataFrame([dict(bruta=100*(T/Rr).median(), liquida_de_deducoes=100*((T-dT)/(Rr-dR)).median(), uniao_estados_bruta=100*(UE/Rr).median(), uniao_estados_liquida=100*((UE-dT)/(Rr-dR)).median(), fundeb_liquido=100*(F/(Rr-dR)).median(), deducoes_pct_receita_bruta=100*(dR/Rr).median())]), "a01_liquida")
