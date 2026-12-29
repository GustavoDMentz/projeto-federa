"""Testes da Fase II: regras legais (casos conhecidos) e invariantes dos cenários com DADOS SINTÉTICOS."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from federa import fpm, fase2_analises as A, fase2_cenarios as S


def test_faixas_legais():
    casos = {1: .6, 10188: .6, 10189: .8, 13584: .8, 13585: 1.0, 16980: 1.0, 16981: 1.2, 50940: 2.0, 50941: 2.2, 101880: 3.0, 101881: 3.2, 142632: 3.6, 142633: 3.8, 156216: 3.8, 156217: 4.0, 12e6: 4.0}
    for p, e in casos.items():
        assert np.isclose(fpm.coeficiente([p])[0], e), (p, e)
    assert np.isnan(fpm.coeficiente([np.nan])[0]) and abs(sum(fpm.PART_UF.values()) - 100) < .001 and abs(sum(fpm.PARTES.values()) - 1) < 1e-12


def test_fatores_capitais():
    assert fpm.fator_populacao([1, 2, 2.01, 2.5, 2.51, 4.5, 4.51, 24]).tolist() == [2, 2, 2.5, 2.5, 3, 4.5, 5, 5]
    assert fpm.fator_renda([100], 100)[0] == 1.0 and fpm.fator_renda([300], 100)[0] == .4 and fpm.fator_renda([40], 100)[0] == 2.5


def test_coeficiente_continuo_sem_saltos():
    p = np.arange(1000, 200000); c = fpm.coeficiente_continuo(p)
    assert np.abs(np.diff(c)).max() < 2e-4 and (np.diff(c) >= -1e-12).all() and c[0] == .6 and c[-1] == 4.0


def test_gini_theil():
    assert abs(A.gini([5, 5, 5], [1, 2, 3])) < 1e-12 and abs(A.gini([0, 1], [1, 1]) - .5) < 1e-12
    t, e = A.theil([1, 1, 3, 3], [1, 1, 1, 1], ["a", "a", "b", "b"]); assert np.isclose(t, e)


def test_cenarios_preservam_total():
    r = np.random.default_rng(1); n = 600; uf = r.choice(list(fpm.PART_UF), n); pop = np.exp(r.normal(9.5, 1.1, n)).round()
    d = pd.DataFrame({"uf": uf, "capital": False, "pop2025": pop, "tcu_pop": pop, "pop_censo2022": pop, "fpm_atual": 1e7 * (1 + r.random(n)), "share_renda_pc_ate_1_2_sm_2022": r.random(n), "capacidade": pop * r.uniform(200, 3000, n)})
    for u in fpm.PART_UF: d.loc[d.index[d.uf == u][:1], "capital"] = True
    d.loc[5, "share_renda_pc_ate_1_2_sm_2022"] = np.nan; pib = {u: 1.0 for u in fpm.PART_UF}
    s, se, T, G = S.cenarios(d, pib, 1.0, 1e6)
    assert (d.pop2025[~d.capital] >= fpm.POP_RESERVA).any()
    assert np.allclose(s.sum(), T, rtol=1e-12) and np.allclose(se.sum(), T, rtol=1e-12) and (s >= 0).all().all()
    assert s.loc[5, "S5_pop_pobreza"] == d.fpm_atual[5]           # sem dado: mantém o valor atual


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_"): f(); print("ok", n)
