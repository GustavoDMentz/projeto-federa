"""Confere declarações sorteadas direto na API do Tesouro. Não usa code/federa. Critérios: docs/auditoria/criterios_de_amostragem.md
Uso: python3 -I code/validacao/siconfi.py"""
import json, re, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
import pandas as pd

R = Path(__file__).resolve().parents[2]; S = R / "docs/auditoria/evidencias"; g = np.random.default_rng(20261229)
LIM = [10188, 13584, 16980, 23772, 30564, 37356, 44148, 50940]
f = pd.read_parquet(R / "processed/fase6/base_fiscal.parquet"); p = pd.read_parquet(R / "processed/painel_municipal_anual.parquet"); p["cod_ibge"] = p.cod_ibge.astype(int)
N = pd.concat([p] + [pd.read_parquet(R / f"interim/siconfi_dca_{a}_variaveis.parquet").rename(columns={"exercicio": "ano"}).astype({"cod_ibge": int}) for a in range(2014, 2019)]).drop_duplicates(["cod_ibge", "ano"]); N = N[N.rec_corrente_bruta.notna()].set_index(["cod_ibge", "ano"])
tem = N.reset_index()[["cod_ibge", "ano"]]; uf = dict(zip(f.cod_ibge, f.uf)); A = []
for u in sorted(set(uf.values())): q = tem[tem.cod_ibge.map(uf) == u]; A.append((*q.iloc[g.integers(len(q))], "Todos os Estados"))
c = tem.groupby("cod_ibge").ano.apply(lambda s: {2017, 2018, 2019} <= set(s)); A += [(k, a, "Transição contábil") for k in g.choice(c.index[c], 8, replace=False) for a in (2017, 2018, 2019)]
q = f[(f.dist.abs() <= .01) & (f.i_limite < 8) & f.rec_pc.notna()]; q = q.iloc[g.choice(len(q), 12, replace=False)]; A += [(k, a, "Perto dos limites") for k, a in zip(q.cod_ibge, q.ano)]
b = pd.read_parquet(R / "processed/fase7/base_fase7.parquet").sort_values("pop2025"); b = b[b.cod_ibge.isin(tem.cod_ibge[tem.ano == 2024])]; A += [(k, 2024, "Extremos de população") for k in [*b.cod_ibge.head(4), *b.cod_ibge.tail(4)]]
q = f[f.desp_pc.notna()].sort_values("desp_pc"); A += [(k, a, "Valores atípicos") for k, a in [*zip(q.cod_ibge.head(6), q.ano.head(6)), *zip(q.cod_ibge.tail(6), q.ano.tail(6))]]
A = pd.DataFrame(A, columns=["cod_ibge", "ano", "estrato"]).astype({"cod_ibge": int, "ano": int})


CACHE = Path(__import__("os").environ.get("FEDERA_CACHE_API", "/tmp/federa_api")); CACHE.mkdir(parents=True, exist_ok=True)


def pega(t):
    c, a, x = t; arq = CACHE / f"{c}_{a}_{x}.json"
    if arq.exists(): return t, json.loads(arq.read_text())
    u = "https://apidatalake.tesouro.gov.br/ords/siconfi/tt/dca?" + urllib.parse.urlencode({"an_exercicio": a, "no_anexo": f"DCA-Anexo {x}", "id_ente": c})
    for k in range(4):
        try: v = json.load(urllib.request.urlopen(u, timeout=40))["items"]; arq.write_text(json.dumps(v)); return t, v
        except Exception: time.sleep(2 + 3 * k)
    return t, None


def ler(it, x, novo):
    """Valores por conta, só com o texto que a API devolve."""
    def um(cod, col, bloco=None):
        v, dentro = [], None
        for i in it:
            k = str(i["conta"]).strip()
            if re.match(r"Despesas \(?Exceto Intra", k): dentro = "exceto"
            elif re.match(r"Despesas \(?Intra", k): dentro = "intra"
            if i["coluna"].strip() == col and re.match(cod, k): v.append((dentro, float(i["valor"])))
        return sum(z for d, z in v) if v else np.nan
    if x == "I-C":
        B = "Receitas Brutas Realizadas"; z = r"\.0+\.0+ "
        # cota mensal e parcelas de 1% ficam em contas próprias; quando há conta-mãe, as filhas não são somadas de novo
        F = {re.match(r"[\d.]+", str(i["conta"]))[0]: float(i["valor"]) for i in it if i["coluna"].strip() == B and re.match(r"1\.7", str(i["conta"])) and re.search(r"Fundo de Participação d\w* Municípios", str(i["conta"]))}
        raiz = {k: re.sub(r"(\.0+)+$", "", k) for k in F}; fpm = [v for k, v in F.items() if not any(o != k and raiz[k].startswith(raiz[o] + ".") for o in F)]
        return dict(rec_corrente_bruta=um(r"1\.0\.0\.0\.00" + z, B), rec_transf_correntes=um(r"1\.7\.0\.0\.00" + z, B), rec_tributaria_propria=um(r"1\.1\.0\.0\.00" + z, B), rec_transf_uniao=um((r"1\.7\.1\.0\.00" if novo else r"1\.7\.2\.1\.00") + z, B), rec_transf_estados=um((r"1\.7\.2\.0\.00" if novo else r"1\.7\.2\.2\.00") + z, B), fpm_bruto=sum(fpm) if fpm else np.nan)
    L = "Despesas Liquidadas"
    if x == "I-D": return dict(desp_pessoal_liq=um(r"3\.1\.00\.00\.00", L), desp_pessoal_intra_liq=um(r"3\.1\.91\.00\.00", L), desp_investimentos_liq=um(r"4\.4\.00\.00\.00", L))
    o = {}; bloco = None                                                                     # Anexo I-E: os blocos vêm em sequência dentro de cada coluna
    for i in it:
        if i["coluna"].strip() != L: continue
        k = str(i["conta"]).strip()
        if re.match(r"Despesas \(?Exceto Intra", k): bloco = "e"; o["desp_total_exceto_intra_liq"] = float(i["valor"])
        elif re.match(r"Despesas \(?Intra", k): bloco = "i"
        elif bloco == "e" or bloco is None:
            for cod, n in (("01", "desp_f01_legislativa_liq"), ("04", "desp_f04_administracao_liq"), ("10", "desp_f10_saude_liq"), ("12", "desp_f12_educacao_liq")):
                if k.startswith(cod + " - "): o[n] = float(i["valor"])
    return o


J = [(int(c), int(a), x) for c, a in A[["cod_ibge", "ano"]].drop_duplicates().itertuples(index=False) for x in ("I-C", "I-D", "I-E")]
with ThreadPoolExecutor(8) as e: Q = {t: v for t, v in e.map(pega, J)}
L = []
for r in A.itertuples():
    for x in ("I-C", "I-D", "I-E"):
        it = Q[(r.cod_ibge, r.ano, x)]; base = N.loc[(r.cod_ibge, r.ano)]
        if not it: L.append(dict(estrato=r.estrato, cod_ibge=r.cod_ibge, ano=r.ano, conta=f"({x})", situacao="não verificada")); continue
        for k, v in ler(it, x, r.ano >= 2018).items():
            u = base.get(k, np.nan); s = "ausente nos dois" if pd.isna(u) and pd.isna(v) else "igual" if pd.notna(u) and pd.notna(v) and abs(u - v) <= .01 else "diferente"; L.append(dict(estrato=r.estrato, cod_ibge=r.cod_ibge, ano=r.ano, conta=k, na_base=u, na_api=v, situacao=s))
t = pd.DataFrame(L); S.mkdir(parents=True, exist_ok=True); t.to_csv(S / "fonte_siconfi_amostra.csv", index=False); z = pd.crosstab(t.estrato, t.situacao); z["declaracoes"] = A.groupby("estrato").size(); z.reset_index().to_csv(S / "fonte_siconfi_resumo.csv", index=False)
print(z.to_string()); print(t[t.situacao == "diferente"].to_string())
