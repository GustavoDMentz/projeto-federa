"""Testes criados depois da auditoria, para os erros corrigidos não voltarem. Cada um cita a correção (C) e o achado (A ou N) que protege.
Uso: python3 -I code/tests/test_pos_auditoria.py"""
import re, sys, traceback, warnings
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1])); warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from federa import config, fpm

P = config.PROCESSED; ler = lambda f, n: pd.read_parquet(P / f"fase{f}" / f"{n}.parquet"); md = lambda f: (config.ROOT / f).read_text(encoding="utf-8")
EXEC, F3, F6, F7 = (f"relatorios/{x}" for x in ("executivo/relatorio_executivo.md", "fase3/relatorio_tecnico_fase3.md", "fase6/relatorio_tecnico_fase6.md", "fase7/relatorio_tecnico_fase7.md"))


# ---- conservação
def test_C06_A03_matriz_interestadual_fecha_nos_dados_reais():
    from federa import fase4_sih as I
    b, M, T, Q, _, _ = I.dados(); X, sai, ent = I.interestadual(b, M, T, Q); uf = b.set_index("cod_ibge").uf; assert abs(sai - ent) < .01 and (uf.reindex(X.origem).values != uf.reindex(X.destino).values).all() and (X[["media", "alta"]] >= 0).all().all()
    for lado, R in (("origem", T), ("destino", Q)):
        for c in ("media", "alta"): t = pd.concat([M, X]).groupby(lado)[c].sum().reindex(R.index).fillna(0); assert (t - R[c]).abs().max() < .01, (lado, c)


def test_C06_margens_publicadas():
    m = ler(4, "sih_margens"); assert len(m) == 27 * 4 and m.maior_desvio_municipal.max() < .01 and abs(m[m["lado"] == "internação"].publicado.sum() - 14037828) < 1


def test_fpm_conserva_o_total_e_bate_com_o_arquivo_bruto():
    d = pd.read_csv(fpm.RAW_FPM, sep=";", encoding="latin1", dtype=str); d.columns = [c.strip() for c in d.columns]; s = pd.to_numeric(d.dropna(subset=["COD_MUN"])["2025"].str.strip().str.replace(".", "", regex=False).str.replace(",", "."), errors="coerce").sum(); m = ler(7, "fpm_municipios")
    for c in m.columns[m.columns.str.startswith("fpm_")]:
        if m[c].sum() > 1e11: assert abs(m[c].sum() - s) < 1, c


def test_C09_A04_pessoal_e_total_no_mesmo_perimetro():
    f = ler(6, "base_fiscal"); p = pd.read_parquet(P / "painel_municipal_anual.parquet", columns=["cod_ibge", "ano", "desp_pessoal_liq", "desp_pessoal_intra_liq", "desp_total_exceto_intra_liq"]); p["cod_ibge"] = p.cod_ibge.astype(int); j = f[f.ano >= 2019].merge(p, on=["cod_ibge", "ano"]); r = 100 * (j.desp_pessoal_liq - j.desp_pessoal_intra_liq.fillna(0)) / j.desp_total_exceto_intra_liq; k = j.pct_pessoal.notna(); assert k.sum() > 20000 and np.allclose(j.pct_pessoal[k], r[k]); assert (j.desp_pessoal_intra_liq > 0).sum() > 3000
    assert np.allclose((f.pessoal_pc + f.invest_pc + f.custeio_pc).dropna(), f.desp_pc[f.custeio_pc.notna()])


# ---- chaves, integridade, unidades e tempo
def test_chaves_unicas():
    for f, n, k in ((6, "base_fiscal", ["cod_ibge", "ano"]), (6, "base_social", ["cod_ibge", "ano"]), (6, "coeficientes_2008_2025", ["cod_ibge", "ano"]), (6, "coeficientes_tcu", ["cod_ibge", "ano"]), (4, "sih_municipios", ["cod_ibge"]), (4, "sih_mudancas_municipios", ["cod_ibge"]), (7, "base_fase7", ["cod_ibge"]), (7, "fpm_municipios", ["cod_ibge"]), (7, "fusao_unidades", ["regra", "cod_sede"])): assert not ler(f, n).duplicated(k).any(), n


def test_integridade_dos_codigos():
    ok = set(pd.read_parquet(config.INTERIM / "municipios_ibge.parquet").cod_ibge.astype(int))
    for f, n, k in ((6, "base_fiscal", "cod_ibge"), (4, "sih_municipios", "cod_ibge"), (7, "fusao_municipios", "ate5mil_cod_sede"), (7, "fusao_unidades", "cod_sede"), (5, "quadro_municipios", "cod_ibge")): assert set(ler(f, n)[k].dropna().astype(int)) <= ok, n
    x = ler(4, "sih_matriz_internacoes_2024"); assert set(x.origem) <= ok and set(x.destino) - {0, -1} <= ok


def test_unidades_monetarias():
    from federa.fase6_dados import serie_ipca
    s = serie_ipca(); f = ler(6, "base_fiscal"); assert abs(s[2025] - 1) < 1e-12 and s.is_monotonic_decreasing; k = f.fpm_pc.notna(); assert np.allclose(f.fpm_pc[k], (f.credito * f.ano.map(s) / f["pop"])[k]) and f.desp_pc[~k].isna().all() and f.rec_pc[~k].isna().all();      # só fica ausente quem não entregou contas
    assert f.rec_pc.median() > 1000 and f.rec_pc.median() < 20000 and (f.fpm_pc < f.rec_pc * 1.5)[f.rec_pc.notna()].mean() > .999


def test_consistencia_temporal():
    f = ler(6, "base_fiscal"); assert sorted(f.ano.unique()) == list(range(2014, 2023)); k = ler(6, "coeficientes_2008_2025"); p = ler(6, "populacoes_referencia").set_index(["cod_ibge", "ano_pop"])["pop"]
    for a in (2014, 2018, 2022): q = k[k.ano == a]; assert (q["pop"].values == p.reindex(pd.MultiIndex.from_arrays([q.cod_ibge, [a - 1.] * len(q)])).values).all(), a


def test_C18_A10_coeficiente_deduzido_bate_com_o_tcu():
    s = ler(6, "coeficientes_tcu_resumo").set_index("ano"); assert set(range(2014, 2023)) <= set(s.index) and s.sem_par.sum() == 0 and s.coeficiente_igual_pct.loc[2014:2022].min() > 99.5 and s.coeficiente_igual_pct.min() > 99 and s.populacao_igual_pct.loc[2014:2022].min() > 99.5      # em 2024 o TCU usou o Censo antes de revisões do IBGE (3% das cidades); o ano não entra na Fase VI


# ---- inferência
def test_C08_A02_troca_fica_dentro_de_limite_e_ano_e_mantem_a_trajetoria():
    from federa.fase6_analises import trocar_trajetorias
    g = np.random.default_rng(1); c = np.repeat(np.arange(60), 3); e = pd.Series([f"{'AB'[j % 2]}_{t}" for j in range(60) for t in range(3)]); a = g.integers(0, 2, 180).astype(float); T, _ = trocar_trajetorias(a, c, e, 50, g); assert set(np.unique(T)) <= {0., 1.}
    for r in range(50):
        for k in e.unique(): assert T[(e == k).values, r].sum() == a[(e == k).values].sum()
        for z in (0, 1): assert sorted(map(tuple, T[:, r].reshape(60, 3)[z::2])) == sorted(map(tuple, a.reshape(60, 3)[z::2]))


def test_C08_A02_falso_alarme_perto_de_5_por_cento():
    """Dados simulados sem efeito, com forte ligação entre os anos de cada cidade. O algoritmo antigo dava 0%."""
    from federa.fase6_analises import trocar_trajetorias
    g = np.random.default_rng(7); G, n = 120, 199; c = np.repeat(np.arange(G), 3); e = pd.Series([f"L{j % 3}_{t}" for j in range(G) for t in range(3)]); novo = velho = 0; B = 300; a = np.repeat(g.integers(0, 2, G), 3) * 1.; a[g.random(len(a)) < .15] = 1 - a[0]; D = pd.get_dummies(e, dtype=float).values; res = lambda A: A - D @ np.linalg.pinv(D) @ A
    T, _ = trocar_trajetorias(a, c, e, n, g); v = np.bincount(c, a) / 3; V = np.stack([v[g.permutation(G)][c] for _ in range(n)], 1); est = lambda y, A: (y @ (R := res(A))) / np.einsum("ij,ij->j", R, R)
    for _ in range(B):
        y = res(g.normal(0, 1, G)[c] + g.normal(0, .4, 3 * G)); r = abs(est(y, a[:, None])[0]); novo += (1 + (np.abs(est(y, T)) >= r).sum()) / (n + 1) <= .05; velho += (1 + (np.abs(est(y, V)) >= r).sum()) / (n + 1) <= .05
    assert .015 <= novo / B <= .09, novo / B


def test_C11_A05_familia_completa_e_sem_escolha():
    f = ler(6, "despesa_familia"); d = f[f.variavel == "l_desp"]; assert len(d) >= 28 and (d.p_valor > .05).any() and (d.p_valor < .05).any() and (f.carater == "exploratória").all(); x = md(F6)
    for e in d.especificacao: assert e in x, e
    for a, v in (("Versão auditada: 2014 a 2022", 2.12), ("Reta própria de cada cidade", 1.32), ("Efeito fixo por cidade e período (só dentro dos períodos)", 1.36), ("Só 2014 a 2018", 1.62), ("Só 2019 a 2022", .81)): assert abs(d.set_index("especificacao").efeito_10pct[a] - v) < .01, a      # valores do contraditório, código independente


# ---- fusões
def test_C04_C14_contas_de_fusao_separadas():
    m = ler(7, "fusao_metricas"); m["medida"] = m.medida.str.strip(); m = m.set_index("medida").central; r = ler(7, "fusao_resumo").set_index("cenario").loc["Todas até 5 mil hab."]; assert abs(m["Realizável no 10º ano, serviços fixos"] - r.realizavel_ano10_central) < .05 and m["Realizável no 10º ano, serviços pela curva com receita"] < m["Realizável no 10º ano, serviços fixos"]
    l = ler(7, "fusao_limiares"); a, v = l[l.taxa.isna()].limiar_pct.iloc[0], l[l.taxa.notna()].limiar_pct; assert (v < a).all() and abs(a - 2.9) < .1 and v.min() > 0; w = ler(7, "fusao_valor_presente"); assert (w[w.servicos == "+3%"].valor_presente_5pct_bi < 0).all() and (w[w.servicos == "não mudam"].valor_presente_5pct_bi > 0).all()


def test_C17_A12_uma_linha_por_unidade():
    u = ler(7, "fusao_unidades"); r = ler(7, "fusao_resumo").set_index("cenario"); q = u[u.regra == "Todas até 5 mil hab."]; assert len(q) == r.unidades_novas["Todas até 5 mil hab."] and abs(q.economia_realizavel_ano10.sum() / 1e9 - r.realizavel_ano10_central["Todas até 5 mil hab."]) < .05


def test_C05_N2_estudo_de_emancipacoes_completo():
    e = ler(7, "fusao_emancipacoes"); assert len(e) == 9 and (~e.significativo_a_5pct).sum() == 2; x = md(F7) + md(EXEC)
    for a in ("Transporte", "Saúde e saneamento", "Educação", "Assistência e previdência", "FPM por habitante"): assert a in md(F7), a
    assert "abaixo do nosso valor central" not in x and "menos que o nosso valor central" not in x


def test_C16_A13_normalizacao_dos_pesos():
    s = ler(7, "fpm_sorteio_pesos"); assert s.var_ate5mil_max.max() < -32.97, "pior caso exato dos seis critérios"; d = ler(7, "fpm_perdas_por_denominador").set_index("cenario").loc["P2_necessidades"]; assert d.receita_bruta == 1355 and d.receita_media_2019_2025 == 1786


# ---- linguagem
def test_C01_A01_origem_das_transferencias():
    assert abs(100 * ler(2, "p4_uniao_e_estado").mediana.iloc[0] - 73.1) < .1
    for f in (EXEC, "README.md", "relatorios/fase2/relatorio_tecnico_fase2.md"): assert not re.search(r"88%[^.]{0,60}(da|de) União e (do|dos) Estado", md(f)), f


def test_linguagem_proporcional_a_evidencia():
    for f in (EXEC, "README.md", F3, F6, F7):
        x = md(f)
        for ruim in ("melhora social que se consiga medir", "melhora social mensurável", "são menos eficientes. ", "No custo por habitante, sim", "economia que se sustenta", "a fatia não muda", "ganho mensurável no IPS", "não há melhora"): assert ruim not in x, (f, ruim)
    x = md(EXEC); assert "Não identificado" in x and "Causal provisório" in x and "Simulação condicional" in x and "não é intervalo de confiança" in x and "não há previsão confiável" in x


def test_titulos_dos_graficos():
    """O texto foi corrigido antes dos títulos escritos dentro das figuras; achado na revisão do pull request."""
    x = "".join(p.read_text(encoding="utf-8") for p in (config.ROOT / "code" / "federa").glob("*_figuras.py"))
    for ruim in ("de forma mensurável", "para chegar ao mesmo resultado", "segue igual", "o que daria para realizar", "sobem com clareza", "não entrega menos"): assert ruim not in x, ruim


if __name__ == "__main__":
    e = 0; so = sys.argv[1:]
    for n, t in list(globals().items()):
        if n.startswith("test_") and (not so or n in so):
            try: t(); print("ok", n, flush=True)
            except Exception: e += 1; print("FALHOU", n, flush=True); traceback.print_exc()
    sys.exit(e > 0)
