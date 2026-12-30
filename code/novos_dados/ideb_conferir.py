"""Confere o resultado principal da C20 sem usar `estimar`: variáveis instrumentais com matriz esparsa de indicadores, curva com outra base (B-splines) e efeito plantado."""
import sys; from pathlib import Path
sys.dont_write_bytecode = True; sys.path.insert(0, str(Path(__file__).parent))
import numpy as np, pandas as pd, ideb_fpm as F
from scipy import sparse as S; from scipy.sparse.linalg import lsqr; from scipy.interpolate import BSpline
I = pd.read_parquet(F.B / "processed/novos_dados/ideb_longo.parquet"); e = F.exposicao(2)
for et in ("iniciais", "finais"):
    d = F.janela(F.montar(I, "Municipal", et, e), [2015, 2017, 2019, 2021]); d = d[d.ideb.notna()]; d = d[d.groupby("cod_ibge").ano.transform("size") > 1]; n = len(d); ind = lambda s: S.csr_matrix((np.ones(n), (np.arange(n), pd.factorize(s)[0])))
    x = d.lp.values; k = np.quantile(x, np.linspace(0, 1, 6)); k = np.r_[[k[0]] * 3, k, [k[-1] + 1e-9] * 3]; k[5+3-0:] = k[-1]; W = S.hstack([ind(d.cod_ibge), ind(d.g), S.csr_matrix(BSpline.design_matrix(x, k, 3))]).tocsr(); res = lambda v: v - W @ lsqr(W, v, atol=1e-12, btol=1e-12, iter_lim=5000)[0]
    y, t, z = (res(d[c].values.astype(float)) for c in ("ideb", "t", "z")); b = (z @ y) / (z @ t); u = y - b * t; s = np.sqrt((np.bincount(pd.factorize(d.cod_ibge)[0], z * u) ** 2).sum()) / abs(z @ t); l = np.log(1.1)
    p = d.assign(ideb=d.ideb + .1 * d.t / l); print(et, "independente:", round(b * l, 4), "ep", round(s * l, 4), "n", n, "| projeto:", round(F.um(({}, d, "ideb", {}))["efeito_10pct"], 4), "| com +0,1 plantado:", round(F.um(({}, p, "ideb", {}))["efeito_10pct"], 4))
