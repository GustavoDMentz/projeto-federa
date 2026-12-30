from comum import *; import importlib; A = importlib.import_module("a05_fiscal"); f, fe = A.f, A.fe
v = [pq("painel_municipal_anual", columns=["cod_ibge", "ano", "desp_pessoal_liq", "desp_pessoal_intra_liq", "desp_intra_liq", "desp_total_exceto_intra_liq", "desp_total_liq"])]
for a in range(2014, 2019): v.append(pd.read_parquet(R/f"interim/siconfi_dca_{a}_variaveis.parquet").rename(columns=dict(exercicio="ano")).reindex(columns=v[0].columns))
v = pd.concat(v); v["cod_ibge"] = v.cod_ibge.astype(int); d = f.merge(v, on=["cod_ibge", "ano"], how="left"); d.loc[d.desp_pc.isna(), ["desp_pessoal_liq"]] = np.nan; i = d.desp_pessoal_intra_liq.fillna(0)
d["pub"] = d.pct_pessoal; d["sem_intra"] = 100*(d.desp_pessoal_liq-i)/d.desp_total_exceto_intra_liq; d["tot_incl"] = 100*d.desp_pessoal_liq/d.desp_total_liq
o = [dict(definicao=n, media=d[c].mean(), n_intra_pos=int(((i > 0) & d["pub"].notna()).sum()), dif_mediana_onde_intra=(d["pub"]-d[c])[(i > 0)].median(), pct_acima_100=100*(d[c] > 100).mean(), **{k: v/100 if k in ("ef", "ep") else v for k, v in fe(d, c).items()}) for n, c in (("publicada (pessoal com intra / total sem intra)", "pub"), ("sem intra nos dois", "sem_intra"), ("com intra nos dois", "tot_incl"))]
salvar(pd.DataFrame(o), "a04_pessoal")
