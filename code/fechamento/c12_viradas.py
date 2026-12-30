"""C12: em que ano aparece o excesso da comparação entre períodos. Regras em docs/auditoria/fechamento/especificacao.md. Uso: python3 -I code/fechamento/c12_viradas.py"""
import sys; from pathlib import Path
sys.dont_write_bytecode = True; sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np, pandas as pd
from scipy.stats import norm
from federa import config, fase6_pos_auditoria as P
OUT = config.PROCESSED / "fechamento"; K = ["efeito_10pct", "ep", "ic_inf", "ic_sup", "p_valor", "F_primeiro_estagio", "n", "municipios"]; dif = lambda a, b: 2 * norm.sf(abs(a["efeito_10pct"] - b["efeito_10pct"]) / np.hypot(a["ep"], b["ep"]))
def rodar():
    f = P.base(); L, B = [], []; pares = [(a, a + 1) for a in range(2014, 2022)]
    E = pd.concat([f[f.ano.isin(p)].assign(par=p[0]) for p in pares]); E["up"], E["gp"] = E.cod_ibge.astype(str) + "_" + E.par.astype(str), E.g + "_" + E.par.astype(str)
    f["bloco"] = np.select([f.ano < 2018, f.ano == 2018], [0, 1], 2)
    for y in ("l_desp", "l_rec"):
        o = P.estimar(E[~E.par.isin([2017, 2018])], y, unid="up", tempo="gp"); L.append(dict(variavel=y, par="os outros seis", **{k: o[k] for k in K}))
        for p in pares: r = P.estimar(f[f.ano.isin(p)], y); L.append(dict(variavel=y, par=f"{p[0]}-{p[1]}", **{k: r[k] for k in K}, p_contra_os_outros=dif(r, o) if p[0] in (2017, 2018) else np.nan))
        m = f[np.isfinite(f[y])].groupby(["cod_ibge", "bloco"]).agg(y=(y, "mean"), t=("t", "mean"), z=("z", "mean"), lp=("lp", "mean"), uf=("uf", "first")).reset_index(); m["ano"] = m.bloco; m["g"] = m.uf + m.bloco.astype(str)
        for a, b, n in ((0, 1, "2014-17 e 2018"), (1, 2, "2018 e 2019-22"), (0, 2, "2014-17 e 2019-22")): r = P.estimar(m[m.bloco.isin([a, b])], "y"); B.append(dict(variavel=y, blocos=n, **{k: r[k] for k in K}))
    return pd.DataFrame(L), pd.DataFrame(B)
if __name__ == "__main__":
    a, b = rodar(); OUT.mkdir(exist_ok=True); a.to_csv(OUT / "c12_pares.csv", index=False); b.to_csv(OUT / "c12_blocos.csv", index=False); print(a.round(3).to_string()); print(b.round(3).to_string())
