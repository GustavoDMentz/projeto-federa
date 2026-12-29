"""Testes da Fase VII. Uso: python3 -I code/tests/test_fase7.py [nomes]"""
import sys, warnings
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1])); warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from federa import config, fase7_dados as D, fase7_fpm as F, fase7_estruturas as E

B = D.ler("base_fase7")

def test_necessidades_cobrem_o_pais():
    """Só Boa Esperança do Norte/MT (instalada depois do Censo) pode ficar sem dado; as capitais precisam estar dentro."""
    assert list(B.municipio[np.isnan(F.partes(B)).any(axis=1)]) == ["Boa Esperança do Norte"]; assert B[B.capital].sem_saneamento.notna().all() and len(B) == 5570
    c = D.ler("fpm_municipios"); assert (c.situacao_com_escala != "sem dados").sum() == 5569

def test_total_nacional_e_fase2():
    m = D.ler("fpm_municipios"); T = m.fpm_A_atual.sum(); v = [c for c in m if c.startswith("fpm_")]; assert (m[v].sum() - T).abs().max() < 1 and (m[v] >= -1e-6).all().all(); s = D.ler("cenarios_municipios", "fase2"); assert np.allclose(m.set_index("cod_ibge").loc[s.cod_ibge, "fpm_P1_por_habitante"], s.S4_por_habitante); assert abs(T - s.fpm_atual.sum()) < 1

def test_pobreza_pura_repete_a_fase2():
    s = D.ler("cenarios_municipios", "fase2").set_index("cod_ibge").S5_pop_pobreza; x = F.repartir(B, F.partes(B) @ np.eye(6)[1]); assert np.allclose(x.values, s.loc[B.cod_ibge].values, rtol=1e-9)

def test_fundeb_nao_cria_dinheiro():
    s = F.cenarios(B); dif = s.sub(B.fpm_atual, axis=0)[["P1_por_habitante"]]; f, r, cx = F.efeito_fundeb(B, dif, D.fundeb_estados()); assert .19 < r < .23 and abs(cx.sum().iloc[0]) < 1; a = f.groupby(B.uf).sum().iloc[:, 0]; assert (a.abs() <= cx.iloc[:, 0].abs() + 1).all()

def test_ninguem_perde_no_caminho_do_crescimento():
    a = F.repartir(B, B.pop2025.astype(float)); X = F.trajetoria(B, a, "so_crescimento", anos=12, g=.02); assert (X[1:] >= X[0] - 1e-3).all() and np.allclose(X.sum(1), X[0].sum() * 1.02 ** np.arange(13)); Y = F.trajetoria(B, a, "perda_maxima", anos=5); R = B.rec_corrente_bruta_r.fillna(B.rec_m).values; q = np.isfinite(R); assert (Y[:-1][:, q] - Y[1:][:, q] <= .01 * R[q] + 1).all()

def test_parte_igual_que_empata():
    o = D.ler("fpm_outros_criterios"); r = o[o.criterio.str.startswith("Parte") & (o.custo_de_escala == "nenhum")].iloc[0]; q = B.pobreza22.notna(); h = r.fatia_do_fundo_para_empatar_pct / 100; x = F.repartir(B, (1 - h) * F.partes(B) @ F.PESOS + h / q.sum()); p = B.pop2025 <= 5000; assert abs(x[p].sum() / B.fpm_atual[p].sum() - 1) < 1e-6; assert np.isclose(r.valor_por_cidade_para_empatar_mi * 1e6 * q.sum(), h * B.fpm_atual[q].sum())

def test_teto():
    for k in (2, 4): x = F.teto(B, k); lim = k * B.fpm_atual.sum() / B.pop2025.sum() * B.pop2025; assert (x <= lim + 1).all() and abs(x.sum() - B.fpm_atual.sum()) < 1

def test_economia_num_caso_de_conta_na_mao():
    """Duas cidades iguais, elasticidade 0,5: o par passa a gastar raiz de 2 vezes o de uma. Com elasticidade 1, nada muda."""
    G, P, A = np.array([0, 0]), np.array([4000., 4000.]), np.array([10., 10.]); assert np.isclose(E.economia(G, P, A, .5, .5)[0, 0], 20 - 10 * 2 ** .5) and abs(E.economia(G, P, A, 1., 1.)[0, 0]) < 1e-9

def test_economia_no_tempo_respeita_as_saidas():
    U = dict(saidas_por_ano=np.array([.03]), captura_outros_gastos=np.array([1.])); A = np.array([[100.]]); p = np.array([[20.]]); v = [E.no_tempo(A, p, .5, h, U)[0, 0] for h in (1, 5, 10, 40)]; assert np.isclose(v[0], 100 * (.5 * .03 + .5 * .2 / 3)) and v == sorted(v) and np.isclose(v[-1], 20)

def test_fusao_na_regra_do_fpm():
    """Duas cidades de coeficiente 0,6 viram uma de 0,6 (soma até 10.188): a unidade perde metade e o Estado não muda."""
    u, b = F.pib_estados(B); x = B[(B.uf == "SC") & (B.pop2025 < 4000)].cod_ibge.values[:2]; dono = B.cod_ibge.where(~B.cod_ibge.isin(x), x[0]); a, w, n = E.fpm_pela_lei(B, dono, u, b); w = w.assign(n=n.values).set_index("dono"); antes = a[B.cod_ibge.isin(x)].sum(); assert .5 < w.n[x[0]] / antes < .505; assert np.allclose(w.groupby("uf").n.sum(), a.groupby(B.uf).sum())

def test_grupos_e_fusoes_validos():
    V = D.vizinhos(B.cod_ibge); uf = dict(zip(B.cod_ibge, B.uf)); m = D.ler("compartilhar_municipios"); g = m.groupby("cod_sede"); assert (m.uf.values == m.cod_sede.map(uf).values).all() and g.size().max() <= 8 and m.pop2025.max() <= 20000
    for s, k in list(g.cod_ibge)[::9]:
        k, vis, fila = set(k), {s}, [s]
        while fila: c = fila.pop(); n = (V[c] & k) - vis; vis |= n; fila += n
        assert vis == k, "grupo sem continuidade"
    o = D.ler("fusao_municipios"); p = o[o.pec188_papel == "absorvido"]; assert (p.pop_censo2022 <= 5000).all() and (p.impostos_art156_pct_receita < 10).all() and p.pec188_cod_sede.value_counts().max() <= 3 and all(s in V[c] for c, s in zip(p.cod_ibge, p.pec188_cod_sede)) and (p.uf.values == p.pec188_cod_sede.map(uf).values).all(); assert not set(p.pec188_cod_sede) & set(p.cod_ibge)

def test_realizavel_nao_passa_do_contabil():
    f = D.ler("fusao_por_funcao"); q = f[f.funcao.isin(["Câmara", "Administração"])]; assert (q.realizavel_ano10_central < q.contabil_central).all(); a = D.ler("compartilhar_resumo"); assert (a.realizavel_ano10_central < a.mesma_receita_central).all() and (a.mesma_receita_central < a.contabil_central).all()

def test_compensacao_soma_zero_e_repete_a_fase4():
    o = D.ler("polos_municipios"); S = [c for c in o if c.endswith("_saldo")]; assert len(S) == 5 and o[S].sum().abs().max() < 1; c = D.ler("sih_custo_nao_residentes", "fase4").set_index("cod_ibge").liquido_de_fora_mi; assert np.allclose(o.C1_uso_liquido_recebe, o.cod_ibge.map(c).fillna(0) * 1e6) and (o.C5_fundo_so_excesso_recebe <= o.C1_uso_liquido_recebe + 1e-6).all()

def test_sorteios_bastam():
    """Outra semente não pode mudar o quadro."""
    s = F.SEMENTE; F.SEMENTE = 7; a, m = F.sorteio_pesos(B, n=2000); F.SEMENTE = s; t = D.ler("fpm_sorteio_pesos"); assert (a.var_ate5mil_mediana - t.var_ate5mil_mediana).abs().max() < 1.5; n = D.ler("fpm_municipios"); assert (m.situacao_com_escala.values == n.situacao_com_escala.values).mean() > .97

if __name__ == "__main__":
    import traceback; so = sys.argv[1:]; e = 0
    for n, f in list(globals().items()):
        if n.startswith("test_") and (not so or n in so):
            try: f(); print("ok ", n, flush=True)
            except Exception: e += 1; print("FALHOU", n); traceback.print_exc()
    sys.exit(e > 0)
