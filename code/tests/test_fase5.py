"""Testes da Fase V. Uso: python3 -I code/tests/test_fase5.py"""
import csv, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np, pandas as pd
from federa import config, fase5_dados as D, fase5_rankings as K

def test_ips_igual_ao_arquivo_original():
    L = list(csv.reader((config.RAW / "ips" / "ips_brasil_2026_export.csv").read_text(encoding="utf-8-sig").splitlines(), delimiter=";" if ";" in (config.RAW / "ips" / "ips_brasil_2026_export.csv").read_text(encoding="utf-8-sig")[:2000] else ","))
    h = next(i for i, l in enumerate(L) if any("Índice de Progresso Social" == c.strip() for c in l)); j = [c.strip() for c in L[h]].index("Índice de Progresso Social"); v = sorted((float(l[j].replace(",", ".")) for l in L[h + 1:] if len(l) > j and l[j].strip()), reverse=True); t = D.ler("ranking_1_nacional").sort_values("posicao"); assert len(v) == len(t) == 5570 and np.allclose(v, t.escore)

def test_sem_acaso_e_sem_pesos_devolve_o_ips():
    S = D.Sorteio(D.base1()); assert np.allclose(S.sorteia(np.random.default_rng(0), acaso=False, pesos=False), S.ips)
    v = np.stack([S.sorteia(np.random.default_rng(i), pesos=False) for i in range(60)]); assert abs((v.mean(0) - S.ips).mean()) < .05, "o acaso não pode empurrar o país inteiro para um lado"

def test_intervalo_do_acaso_cobre_uma_repeticao():
    """Dados sintéticos: o intervalo tirado das primeiras contagens precisa cobrir perto de 95% das segundas."""
    r = np.random.default_rng(3); n = 3000; E = 5 * np.exp(r.normal(9.5, 1, n)); m = np.where(np.arange(n) % 2, 2e-4, 1e-4); t = r.gamma(4, m / 4); y1, y2 = r.poisson(t * E), r.poisson(t * E); Z = pd.DataFrame({"c": 1., "g": np.arange(n) % 2}); fm, k = D.risco_de_fundo(y1, E, Z); assert 3 < k < 5.3 and abs(fm[0] / 1e-4 - 1) < .1
    s = r.poisson(r.gamma(k + y1, 1 / (k / fm + E), (800, n)) * E); lo, hi = np.quantile(s, [.025, .975], axis=0); c = ((y2 >= lo) & (y2 <= hi)).mean(); assert .94 < c < .985, c

def test_capacidade_refeita_a_mao():
    d = pd.read_parquet(config.INTERIM / "siconfi_dca_2024_long.parquet", filters=[("anexo_key", "==", "receitas")]); x = d[d.cod_ibge.astype(int) == 4106902]; g = lambda c, k: x[x.conta.str.startswith(c) & x.coluna.str.contains(k)].valor.sum()
    v = g("1.1.0.0.00.0.0", "Brutas") + g("1.7.0.0.00.0.0", "Brutas") - g("1.1.0.0.00.0.0", "Outras Dedu") - g("1.7.0.0.00.0.0", "Dedu"); p = D.painel(); f = pd.read_parquet(config.INTERIM / "ipca_fatores_anuais.parquet").set_index("ano").fator_para_base[2024]; q = pd.read_parquet(config.PROCESSED / "painel_municipal_anual.parquet", columns=["cod_ibge", "ano", "populacao"]); pop = q[(q.cod_ibge.astype(int) == 4106902) & (q.ano == 2024)].populacao.iloc[0]
    assert abs(p[(p.cod_ibge == 4106902) & (p.ano == 2024)].capacidade.iloc[0] - v * f / pop) < .01

def test_residuo_tira_a_capacidade():
    b = D.ler("base_rankings").dropna(subset=["ips", "capacidade"]); x = np.log(b.capacidade.values); e = K.residuo(b.ips.values, x); assert abs(e.mean()) < 1e-8 and abs(np.corrcoef(e, x)[0, 1]) < 1e-8
    t = D.ler("ranking_3_nacional").set_index("cod_ibge").escore; assert np.allclose(t.loc[b.cod_ibge], e)

def test_quem_depende_nao_e_cobrado():
    b = D.ler("base_rankings"); q = b[b.sai_bruto == 0]; assert len(q) > 2000 and np.allclose(q.recursos_moradores, q.capacidade) and (b.recursos_moradores <= b.capacidade + 1e-9)[b.sai_bruto.notna()].all()

def test_ausentes_ficam_fora_e_com_motivo():
    q = D.ler("quadro_municipios"); m = D.ler("municipios_sem_ranking"); assert len(q) == 5571
    for k in ("r1", "r2", "r3", "r4", "r5"): f = set(q.cod_ibge[q[k + "_posicao"].isna()]); assert f == set(m.cod_ibge[m.ranking == k]), k
    assert m.motivo.str.len().min() > 5; assert q.r2_posicao[q.cod_ibge.isin([5300108, 2605459])].isna().all()

def test_posicoes_e_faixas_coerentes():
    for i in range(1, 6):
        t = D.ler(f"ranking_{i}_nacional"); n = len(t); assert (t.pos_inf <= t.pos_sup).all() and t.pos_inf.min() >= 1 and t.pos_sup.max() <= n; s = t[t.faixa_posicao == K.CLASSES[0]]; assert (s.pos_sup <= .2 * n + 1).all(); assert t.cod_ibge.is_unique
        u = D.ler(f"ranking_{i}_estadual"); g = u.groupby("uf"); assert (g.pos_uf.min() == 1).all() and (g.size() == g.municipios_uf.first()).all(); assert (u.sort_values(["uf", "posicao_nacional"]).pos_uf.values == u.sort_values(["uf", "pos_uf"]).pos_uf.values).all()

def test_alto_alegre_e_porto_alegre():
    t = D.ler("ranking_1_nacional").set_index("cod_ibge"); assert t.posicao[4300554] <= 20 and t.uf[4300554] == "RS" and t.posicao[3501103] > 1000 and t.posicao[1400050] > 5000 and t.posicao[4314902] > 20

def test_simulacoes_bastam():
    p = Path("/tmp/federa_fase5/sorteios.npz")
    if not p.exists(): print("   (sem o cache das simulações, teste pulado)"); return
    z = np.load(p)
    for k in ("r1", "r3", "r5"): R = K.postos(z[k]); a, b = (np.quantile(q, [.025, .975], axis=0) for q in (R[:500], R[500:])); d = np.abs(a - b) / R.shape[1] * 100; assert np.median(d) < 1.5 and np.quantile(d, .95) < 6, (k, np.median(d), np.quantile(d, .95))

if __name__ == "__main__":
    import traceback; so = sys.argv[1:]; e = 0
    for n, f in list(globals().items()):
        if n.startswith("test_") and (not so or n in so):
            try: f(); print("ok ", n, flush=True)
            except Exception: e += 1; print("FALHOU", n); traceback.print_exc()
    sys.exit(e > 0)
