"""Testes do fechamento de C12, C15 e C21. Uso: python3 -I code/tests/test_fechamento.py"""
import hashlib, re, sys, traceback, warnings
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1])); sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "fechamento")); warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from federa import config

T = lambda n: pd.read_csv(config.PROCESSED / "fechamento" / f"{n}.csv"); md = lambda f: (config.ROOT / f).read_text(encoding="utf-8"); F = "docs/auditoria/fechamento/"


def test_C12_pares_se_repetem_e_nenhuma_virada_e_apontada():
    import c12_viradas as C
    a, b = C.rodar(); x, y = T("c12_pares"), T("c12_blocos"); assert np.allclose(a.efeito_10pct, x.efeito_10pct, atol=1e-6) and np.allclose(b.efeito_10pct, y.efeito_10pct, atol=1e-6)
    p = x.p_contra_os_outros.dropna(); assert len(p) == 4 and (p > .025).all() and "não se separam" in md(F + "relatorio.md").lower(); assert hashlib.sha256((config.ROOT / F / "especificacao.md").read_bytes()).hexdigest() in md(F + "registro.txt")


def test_C15_sem_margem_e_protocolo_antigo_preservado():
    p = md("docs/auditoria/protocolo_prospectivo.md"); assert "H3 deixa de ser testada" in p and "Proposta: 1 ponto percentual" in p and p.index("# Versão 2") > p.index("## Poder")
    m = md("docs/auditoria/matriz_de_resolucao.md"); s = re.findall(r"^\| C\d\d \|(?:[^|]*\|){3} ([^|]+) \|", m, re.M); assert len(s) == 22 and s.count("Implementada e validada") == 20 and s.count("Implementada parcialmente") == 1 and s.count("Encerrada por limitação metodológica") == 1


def test_C21_populacao_de_2026_refeita_e_acumulo_herdado():
    import c21_populacao_2026 as C
    q = C.ler_2026(); t = T("c21_populacao").set_index("ano_pop"); r = C.medir(q["pop"]); assert len(q) == 5571 and q.cod_ibge.is_unique and r["acima_2pct"] == t.acima_2pct[2026] and abs(r["p_densidade"] - t.p_densidade[2026]) < 1e-6
    k = "de_2_a_6pct_acima_dos_6_primeiros"; assert t[k][[2024, 2025, 2026]].min() > 1.2 * t[k][t.index < 2022].max() and "2026 também fica eliminada" in md(F + "relatorio.md")


if __name__ == "__main__":
    e = 0; so = sys.argv[1:]
    for n, t in list(globals().items()):
        if n.startswith("test_") and (not so or n in so):
            try: t(); print("ok", n, flush=True)
            except Exception: e += 1; print("FALHOU", n, flush=True); traceback.print_exc()
    sys.exit(e > 0)
