"""Testes da Fase IV com dados sintéticos de valor conhecido (nenhum resultado do projeto sai daqui)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np, pandas as pd
from federa import fase4_analises as A, fase4_bases as B, fase4_datasus as S, fase4_sih as I
from federa.fase4_dados import MIN_REG, ler

def test_realocar_preserva_soma_e_reparte():
    tot = pd.Series({1: 100., 2: 50., 3: 10.}); f = pd.DataFrame({"origem": [2, 3], "destino": [1, 1], "w": [30., 10.]}); fica = pd.Series({1: 60., 2: 20., 3: 5.})
    s, nr, rec, perdido = A.realocar(tot, f, fica); assert abs(s[1] - .4) < 1e-12 and abs(nr[1] - 40) < 1e-9 and abs(rec[2] - 30) < 1e-9 and abs(rec[3] - 10) < 1e-9 and rec[1] == 0 and perdido == 0
    assert abs((tot - nr + rec).sum() - tot.sum()) < 1e-9
    _, _, _, p = A.realocar(tot, pd.DataFrame({"origem": [9], "destino": [1], "w": [60.]}), fica); assert abs(p - 50) < 1e-9, "o que vem de origem sem contas precisa aparecer como sem origem"

def test_fracao_fora_bate_com_o_alvo():
    n = 300; r = np.random.default_rng(1); b = pd.DataFrame({"cod_ibge": range(n), "pop_censo2022": r.integers(1e3, 1e5, n), "parto_hospitalar_sus_2021": r.integers(0, 2, n).astype(float), "refere_internacoes_2021": r.integers(0, 2, n).astype(float), "respondeu_regic": r.random(n) > .1})
    for alvo in (.233, .293, .45):
        f, g = A.fracao_fora(b, None, alvo); assert abs(np.average(f, weights=b.pop_censo2022) - alvo) < 1e-6 and (f[~b.respondeu_regic.values] == 0).all() and f.max() <= .95 + 1e-12

def test_distancia(): assert abs(B.hav(-51.23, -30.03, -46.63, -23.55) - 852) < 15          # Porto Alegre a São Paulo, em linha reta

def test_matriz_publicada_sem_celula_pequena():
    m = ler("matriz_pendular_censo2010"); assert (m.registros[m.destino > 0] >= MIN_REG).all()
    t = ler("conferencia_realocacao"); assert t.diferenca_soma_bi.abs().max() < 1e-6

def test_totais_oficiais_do_censo_2022():
    b = ler("base_regional"); assert abs(b.trab_fora_2022.sum() / 1e6 - 9.3) < .1 and abs(b[["est_basica_fora_2022", "est_media_fora_2022", "est_superior_fora_2022"]].sum().sum() / 1e6 - 3.8) < .1       # IBGE, divulgação de 09/10/2025

def test_leitura_do_tabnet_recusa_tabela_cortada():
    for r in ("", "<HTML>erro</HTML>"):
        try: S.ler_prn(r)
        except ValueError: continue
        raise AssertionError("resposta sem tabela foi aceita")

def test_interestadual_respeita_saidas_e_entradas():
    b = ler("base_regional"); u = b[b.uf.isin(["RS", "SC", "PR"])].reset_index(drop=True); o = u[u.uf == "RS"].cod_ibge.iloc[:3].tolist(); d = u[u.uf == "SC"].cod_ibge.iloc[:2].tolist(); c = ["internacoes", "media", "alta"]
    M = pd.DataFrame({"origem": o + d, "destino": o + d, "media": 90., "alta": 10., "internacoes": 100.}); T = pd.DataFrame({"internacoes": [130., 120, 110, 100, 100], "media": [120., 110, 100, 90, 90], "alta": 10.}, index=o + d); Q = pd.DataFrame({"internacoes": [100., 100, 100, 140, 120], "media": [90., 90, 90, 130, 110], "alta": 10.}, index=o + d)
    X, s, e = I.interestadual(u, M, T, Q); assert s == 60 and e == 60 and abs(X.internacoes.sum() - 60) < .5; assert np.allclose(X.groupby("destino").internacoes.sum().reindex(d), [40, 20], atol=.5) and np.allclose(X.groupby("origem").internacoes.sum().reindex(o), [30, 20, 10], atol=.5)

def test_internacoes_reais():
    m, P, C = ler("sih_municipios"), ler("sih_matriz_internacoes_2024"), ler("sih_conferencia_realocacao"); f = P[(P.destino > 0) & (P.origem != P.destino)]; assert (f.internacoes >= I.MIN).all() and C.diferenca_soma_bi.abs().max() < 1e-6
    assert abs(P.internacoes.sum() / m.internacoes_residentes.sum() - 1) < 1e-3 and abs(m.internacoes_residentes.sum() / 14037828 - 1) < .002, "total difere da tabela nacional do SIH"; assert m.pct_fora.dropna().between(-1e-6, 100).all()

if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_"): f(); print("ok", n)
