"""Compara cada tabela de processed/ com a da versão auditada (git show 941fca1:...) e lista o que mudou.
Uso: python3 -I code/validacao/comparar_versoes.py [commit]"""
import io, subprocess, sys
from pathlib import Path
import numpy as np
import pandas as pd

R = Path(__file__).resolve().parents[2]; C = sys.argv[1] if len(sys.argv) > 1 else "941fca1"; S = R / "docs/auditoria/evidencias"; S.mkdir(parents=True, exist_ok=True); L = []
velhos = set(subprocess.run(["git", "ls-tree", "-r", "--name-only", C, "processed"], cwd=R, capture_output=True, text=True).stdout.split("\n")); novos = {str(p.relative_to(R)) for p in (R / "processed").rglob("*.parquet")}
for a in sorted({x for x in velhos if x.endswith(".parquet")} | novos):
    if a not in velhos: L.append(dict(tabela=a, situacao="nova")); continue
    if a not in novos: L.append(dict(tabela=a, situacao="removida")); continue
    x = pd.read_parquet(io.BytesIO(subprocess.run(["git", "show", f"{C}:{a}"], cwd=R, capture_output=True).stdout)); y = pd.read_parquet(R / a)
    if x.shape != y.shape or list(x.columns) != list(y.columns): L.append(dict(tabela=a, situacao="forma mudou", detalhe=f"{x.shape} -> {y.shape}")); continue
    M = []; celulas = 0; mx = 0.
    for c in x:
        if pd.api.types.is_numeric_dtype(x[c]) and pd.api.types.is_numeric_dtype(y[c]):
            u, v = x[c].astype(float).to_numpy(), y[c].astype(float).to_numpy(); d = np.abs(u - v); e = (d > 1e-6 * np.maximum(np.abs(u), 1e-6)) | (np.isnan(u) != np.isnan(v))
            if e.any(): M.append(c); celulas += int(e.sum()); mx = max(mx, float(np.nanmax(np.where(e, d / np.maximum(np.abs(u), 1e-9), 0))))
        else:
            e = (x[c].astype(object).where(x[c].notna(), "").astype(str).values != y[c].astype(object).where(y[c].notna(), "").astype(str).values)      # nulo é nulo, seja None ou nan
            if e.any(): M.append(c); celulas += int(e.sum())
    L.append(dict(tabela=a, situacao="mudou" if M else "igual", colunas=len(M), celulas=celulas, maior_mudanca_relativa=mx or np.nan, detalhe=", ".join(M[:8])))
t = pd.DataFrame(L); t.to_csv(S / "comparacao_tabelas.csv", index=False); print(t.situacao.value_counts().to_string()); print(t[~t.situacao.isin(["igual", "nova"])].to_string(max_colwidth=90))
