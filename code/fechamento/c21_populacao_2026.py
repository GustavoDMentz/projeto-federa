"""C21: a população de 2026 passa na regra do protocolo? Lê só população. Uso: python3 -I code/fechamento/c21_populacao_2026.py"""
import json, sys; from pathlib import Path
sys.dont_write_bytecode = True; sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np, pandas as pd
from rddensity import rddensity
from federa import config, fase6_dados as D
def ler_2026():
    j = json.loads((config.RAW / "ibge" / "populacao_tcu" / "estimativa2026_sidra6579.json").read_text(encoding="utf-8")); s = j[0]["resultados"][0]["series"]
    return pd.DataFrame([(int(x["localidade"]["id"]), pd.to_numeric(x["serie"]["2026"], errors="coerce")) for x in s], columns=["cod_ibge", "pop"]).dropna()
def medir(p):
    p = np.asarray(p, float); _, d, i = D.limite_proximo(p); d = np.asarray(d); a, b = int(((d <= 0) & (d >= -.02)).sum()), int(((d > 0) & (d <= .02)).sum()); t = rddensity(X=d[np.abs(d) < .12], c=0, massPoints=False); lim = D.L15[:6]; pd_, rz = float(t.test["p_jk"]), b / a
    return dict(municipios=len(p), abaixo_2pct=a, acima_2pct=b, razao_2pct=rz, p_densidade=pd_, eliminada=bool(pd_ < .05 or rz > 1.25), de_2_a_6pct_acima_dos_6_primeiros=int(sum(((p > x * 1.02) & (p <= x * 1.06)).sum() for x in lim)))
if __name__ == "__main__":
    P = D.ler("populacoes_referencia"); T = [dict(ano_pop=a, exercicio_do_fpm=int(a) + 1, **medir(g["pop"])) for a, g in P.groupby("ano_pop") if a in (*range(2013, 2022), 2024, 2025)]; q = ler_2026(); T.append(dict(ano_pop=2026, exercicio_do_fpm=2027, **medir(q["pop"])))
    t = pd.DataFrame(T); o = config.PROCESSED / "fechamento"; o.mkdir(exist_ok=True); t.to_csv(o / "c21_populacao.csv", index=False); print(t.round(3).to_string()); print("soma 2026:", int(q["pop"].sum()))
