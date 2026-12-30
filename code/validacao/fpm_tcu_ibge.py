"""Confere, para todas as cidades, o FPM pago (CSV do Tesouro), a população (planilhas do IBGE) e os coeficientes (planilhas do TCU). Leitores próprios; não usa code/federa.
Uso: python3 -I code/validacao/fpm_tcu_ibge.py"""
import re, unicodedata, warnings, zipfile
from pathlib import Path
import numpy as np
import pandas as pd

warnings.filterwarnings("ignore"); R = Path(__file__).resolve().parents[2]; S = R / "docs/auditoria/evidencias"; S.mkdir(parents=True, exist_ok=True); K = pd.read_parquet(R / "processed/fase6/coeficientes_2008_2025.parquet")
n_ = lambda s: re.sub(r"[^A-Z0-9]", "", unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().upper())
# ---- FPM: soma do ano no CSV bruto; ligação por nome refeita só com nomes idênticos do IBGE (o resto fica como "sem nome igual")
c = pd.read_csv(R / "raw/tesouro/transferencias-obrigatorias-da-uniao-por-municipio/fpm-por-municipio.csv", sep=";", encoding="latin1", dtype=str); c.columns = [x.strip() for x in c.columns]; c = c.dropna(subset=["COD_MUN"]); m = pd.read_csv(R / "interim/municipios_ibge.csv"); d = {(n_(a), u): i for a, u, i in zip(m.municipio, m.uf, m.cod_ibge)}
c["cod"] = [d.get((n_(a), u.strip())) for a, u in zip(c["Município"], c["UF"])]; A = [str(a) for a in range(2014, 2026)]
for a in A: c[a] = pd.to_numeric(c[a].str.replace(".", "", regex=False).str.replace(",", ".").str.strip(), errors="coerce")
s = c.dropna(subset=["cod"]).groupby("cod")[A].sum().rename_axis("cod_ibge").reset_index().melt("cod_ibge", var_name="ano", value_name="csv"); s["ano"] = s.ano.astype(int); s["cod_ibge"] = s.cod_ibge.astype(int); j = K.merge(s, on=["cod_ibge", "ano"], how="left"); j = j[j.ano.between(2014, 2025)]; g = j.groupby("ano")
F = pd.DataFrame(dict(cidades=g.size(), conferidas=g.csv.count(), iguais=g.apply(lambda q: int(((q.csv - q.credito).abs() < .01).sum())), maior_diferenca=g.apply(lambda q: (q.csv - q.credito).abs().max()))).reset_index(); F.to_csv(S / "fonte_fpm.csv", index=False); print("FPM\n", F.to_string())
# ---- População: linhas com UF de 2 dígitos, município de 5 e o último número plausível da linha
def pop(arq):
    x = zipfile.ZipFile(arq).open([n for n in zipfile.ZipFile(arq).namelist() if n.lower().endswith("xls")][0]) if str(arq).endswith("zip") else arq; L = {}
    for d in pd.read_excel(x, sheet_name=None, header=None, dtype=str).values():
        for l in d.itertuples(index=False):
            v = [re.sub(r"\.0$", "", str(k).strip()) for k in l if str(k) != "nan"]
            for i in range(len(v) - 3):
                if re.fullmatch(r"[1-5]\d", v[i]) and re.fullmatch(r"\d{1,5}", v[i + 1]) and re.search(r"[A-Za-z]", v[i + 2]): t = re.sub(r"\(.*?\)", "", v[i + 3]); t = re.sub(r"\D", "", t); L.setdefault(int(v[i] + v[i + 1].zfill(5)), int(t) if t else np.nan); break
    return pd.Series(L)
P = pd.read_parquet(R / "processed/fase6/populacoes_referencia.parquet"); D = R / "raw/ibge/populacao_tcu"; Q = {a: D / f"tcu{a}.xls" for a in range(2013, 2018)} | {int(re.search(r"POP(\d{4})", f.name)[1]): f for f in D.glob("POP20*.xls") if re.search(r"POP(2018|2019|2020|2021|2024|2025)", f.name)}; L = []
T = {}
for a in [*range(2014, 2023), 2024, 2025]:
    o = {}
    for u, d in pd.read_excel(R / f"raw/tcu/coeficientes_fpm_{a}.xls", sheet_name=None, header=None, dtype=str).items():
        if not re.fullmatch(r"[A-Z]{2}", u.strip()): continue
        for l in d.itertuples(index=False):
            v = [str(k).strip() for k in l if str(k) != "nan"]
            if len(v) > 6 and re.fullmatch(r"\d{6}(\.0)?", v[1]): w = [float(k) for k in v[4:]]; o[int(float(v[1]))] = (w[0], w[1]) if a < 2024 else (w[1], w[-2])
    T[a] = pd.DataFrame(o, index=["pop", "coef"]).T
for a, f in sorted(Q.items()):
    x = pop(f); y = P[P.ano_pop == a].set_index("cod_ibge")["pop"]; i = x.index.intersection(y.index); r = dict(populacao_de=a, cidades=len(y), relidas=len(i), iguais=int((x[i] == y[i]).sum()))
    if a + 1 in T: t = T[a + 1]["pop"]; z = y.copy(); z.index = z.index // 10; k = z.index.intersection(t.index); r |= dict(no_tcu=len(k), iguais_no_tcu=int((z[k] == t[k]).sum()))
    L.append(r)
L = pd.DataFrame(L); L.to_csv(S / "fonte_populacao.csv", index=False); print("População\n", L.to_string())
# ---- Coeficientes: o deduzido do pagamento contra o oficial, depois de um fator comum por Estado e ano
L, X = [], []
for a, t in T.items():
    q = K[(K.ano == a) & (K.coef_regra < 3.8)].copy(); q["tcu"] = (q.cod_ibge // 10).map(t.coef); r = q.coef_implicito / q.tcu; q["dif"] = r / r.groupby(q.uf).transform("median") - 1; e = q.dif.abs() >= .01; L.append(dict(exercicio=a, cidades=len(q), com_par=int(q.tcu.notna().sum()), iguais=int((q.dif.abs() < .01).sum()), diferentes=int(e.sum()), diferentes_com_nota_judicial=int((e & q.nota_judicial.astype(bool)).sum()))); X.append(q.loc[e, ["cod_ibge", "municipio", "uf", "ano", "pop", "coef_regra", "coef_implicito", "tcu", "dif", "nota_judicial"]])
L = pd.DataFrame(L); L.to_csv(S / "fonte_coeficientes_tcu.csv", index=False); pd.concat(X).to_csv(S / "fonte_coeficientes_tcu_diferentes.csv", index=False); print("Coeficientes\n", L.to_string())
