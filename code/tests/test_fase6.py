"""Testes da Fase VI. Uso: python3 -I code/tests/test_fase6.py"""
import sys, warnings
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1])); warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from federa import config, fpm, fase6_dados as D, fase6_rdd as R

def test_populacao_bate_com_total_nacional():
    P = D.ler("populacoes_referencia"); s = P.groupby("ano_pop")["pop"].sum(); assert not P.duplicated(["cod_ibge", "ano_pop"]).any()
    for a, v in {2011: 192379287, 2012: 193946886, 2013: 201032714, 2014: 202768562, 2016: 206081432, 2017: 207660929}.items(): assert abs(s[a] - v) < 1000, (a, s[a])   # serie_2001_2017_TCU, Brasil

def test_limite_proximo():
    L, d, i = D.limite_proximo(np.array([10188, 10189, 13584, 13585, 50000])); assert list(L) == [10188, 10188, 13584, 13584, 50940] and list(d > 0) == [False, True, False, True, False] and i[0] == 0

def test_regra_paga_ate_2018():
    k = D.ler("coeficientes_2008_2025"); q = k[(k.coef_regra < 3.8) & k.ano.between(2008, 2018)]; assert (q.situacao == "igual").mean() > .995

def test_dente_de_serra():
    p = np.array([10188, 10189, 5000]); z = R.dente(p); assert z[0] < 0 < z[1] and abs(z[2]) < 1e-12 and abs((z[1] - z[0]) - np.log(.8 / .6)) < 1e-3

def _sintetico(n=6000, efeito=0., semente=1):
    g = np.random.default_rng(semente); cod = np.repeat(np.arange(n // 4), 4); ano = np.tile([2019, 2020, 2021, 2022], n // 4); base = np.exp(g.uniform(np.log(8500), np.log(60000), n // 4)); p = np.round(base[cod] * np.exp(g.normal(0, .02, n))); c = fpm.coeficiente(p); a = g.normal(0, .1, n // 4)[cod]
    L, d, i = D.limite_proximo(p); return pd.DataFrame(dict(cod_ibge=cod, ano=ano, uf=np.array(["A", "B", "C"])[cod % 3], pop=p, limite=L, dist=d, i_limite=i, acima=(d > 0).astype(int), t=np.log(c), z=R.dente(p), lp=np.log(p), y=.3 * np.log(p) + efeito * np.log(c) + a + g.normal(0, .05, n)))

def test_metodos_recuperam_efeito_conhecido_e_nao_inventam_efeito():
    for ef in (0., .5):
        d = _sintetico(12000, ef); r = R.rd(d, "y", pre=None); salto = R.rd(d, "t", pre=None)["efeito"]; assert abs(r["efeito_corrigido"] - ef * salto) < 3.5 * r["ep"]
        s = R.serra(d, ["y"], pre=None, painel=True).iloc[0]; assert abs(s.efeito_10pct - ef * np.log(1.1)) < 3.5 * s.ep, (ef, s.to_dict()); e = R.serra_efeito_fixo(d, ["y"]).iloc[0]; assert abs(e.efeito_10pct - ef * np.log(1.1)) < 3.5 * e.ep

def test_despesas_por_funcao_somam_o_total():
    f = D.ler("base_fiscal"); q = f.dropna(subset=["outras_pc"]); s = q[[n + "_pc" for n in D.FUNCOES]].sum(axis=1) + q.outras_pc; assert np.allclose(s, q.desp_pc); assert np.allclose((f.pessoal_pc + f.invest_pc + f.custeio_pc).dropna(), f.desp_pc[f.custeio_pc.notna()])

def test_fpm_igual_ao_da_fase2():
    k = D.ler("coeficientes_2008_2025"); a = k[k.ano == 2021].set_index("cod_ibge").credito; b = pd.read_parquet(config.PROCESSED / "fase2" / "coeficientes_implicitos.parquet"); b = b[b.ano == 2021].set_index("cod_ibge").credito; i = a.index.intersection(b.index); assert len(i) > 5500 and np.allclose(a[i], b[i])

def test_holm():
    assert np.allclose(R.holm([.01, .04, .03]), [.03, .06, .06])

def test_contas_novas_cobrem_os_anos_e_batem_com_o_fpm_pago():
    f = D.ler("base_fiscal"); q = f[f.ano.between(2014, 2018)]; assert set(q.ano.unique()) == set(range(2014, 2019)) and not f.duplicated(["cod_ibge", "ano"]).any()
    assert (q.groupby("ano").desp_pc.apply(lambda x: x.notna().mean()) > .9).all(); assert f.loc[f.desp_pc.isna() | f.rec_pc.isna(), "admleg_pc"].isna().mean() > .9

def test_primeira_versao_se_reproduz_com_2019_a_2022():
    t = D.ler("comparacao_periodos").set_index(["periodo", "metodo", "variavel"]).estimativa   # valores publicados na versão 1
    for m, v, x in (("dentes de serra", "l_rec", .0304), ("mesma cidade", "l_rec", .0251), ("mesma cidade", "l_desp", .0073)): assert abs(t[("2019 a 2022", m, v)] - x) < 1e-3, (m, v)

def test_periodo_completo_igual_a_tabela_principal():
    t = D.ler("comparacao_periodos").set_index(["periodo", "metodo", "variavel"]).estimativa["2014 a 2022"]; e = D.ler("serra_efeito_fixo").set_index("variavel").efeito_10pct; r = D.ler("rdd_efeitos"); r = r[r.bloco == "fiscal"].set_index("variavel").efeito_corrigido
    for v in ("l_rec", "l_desp", "l_admleg"): assert np.isclose(t[("mesma cidade", v)], e[v]) and np.isclose(t[("salto", v)], r[v])

def test_degrau_futuro_nao_muda_a_receita_de_hoje():
    d = D.ler("dinamica_mesma_cidade"); q = d[(d.modelo == "três anos") & (d.degrau_do_ano == 1) & (d.variavel != "l_fpm")]; assert len(q) == 6 and (q.p_valor > .05).all()

if __name__ == "__main__":
    for n, t in list(globals().items()):
        if n.startswith("test_"): t(); print("ok", n)
