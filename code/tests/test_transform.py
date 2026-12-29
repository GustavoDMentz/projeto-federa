"""Testes das transformações com DADOS SINTÉTICOS de teste (não são dados reais
e não entram em nenhuma saída da base)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from federa import transform


def test_ipca_fatores_base_e_incompleto():
    datas = pd.date_range("2023-01-01", "2025-06-01", freq="MS")
    ipca = pd.DataFrame({"data": datas, "var_pct": 1.0})
    try:
        transform.ipca_fatores(ipca, 2025)
        assert False, "ano-base incompleto deveria falhar"
    except ValueError:
        pass
    f = transform.ipca_fatores(ipca, 2024)
    assert np.isclose(f.loc[f.ano == 2024, "fator_para_base"].iloc[0], 1.0)
    # 1% ao mês por 12 meses: média anual de 2024 / média de 2023 = 1.01**12
    assert np.isclose(f.loc[f.ano == 2023, "fator_para_base"].iloc[0], 1.01 ** 12)
    assert f.loc[f.ano == 2025, "fator_para_base"].isna().all()


def test_medias_sem_imputacao():
    df = pd.DataFrame({"cod_ibge": ["1"] * 3 + ["2"], "ano": [2023, 2024, 2025, 2025],
                       "x": [1.0, np.nan, 3.0, 5.0]})
    m = transform.medias_plurianuais(df, "cod_ibge", "ano", ["x"], {"w": [2023, 2024, 2025]})
    r1 = m.set_index("cod_ibge").loc["1"]
    assert r1["x__media_w"] == 2.0 and r1["n_anos__x__w"] == 2
    assert m.set_index("cod_ibge").loc["2", "n_anos__x__w"] == 1


def test_classificar_usa_nivel_mais_agregado():
    dca = pd.DataFrame({
        "cod_ibge": ["0000001"] * 3, "exercicio": [2024] * 3, "anexo_key": ["receitas"] * 3,
        "conta": ["1.7.1.1.51.0.0 - Cota-Parte do Fundo de Participação dos Municípios",
                  "1.7.1.1.51.1.0 - Cota-Parte do Fundo de Participação dos Municípios - Cota Mensal",
                  "1.7.1.1.52.0.0 - Cota-Parte do Fundo de Participação dos Municípios - 1% Dezembro"],
        "coluna": ["Receitas Brutas Realizadas"] * 3, "valor": [110.0, 100.0, 10.0]})
    regras = pd.DataFrame([{"variavel": "fpm_bruto", "anexo_key": "receitas",
                            "regex_conta": "Fundo de Participação dos Municípios",
                            "regex_coluna": "Brutas Realizadas"}])
    val, aud = transform.classificar_contas(dca, regras)
    # 51.1 descende de 51 (descartada); 52 é conta irmã e soma: 110 + 10
    assert val["fpm_bruto"].iloc[0] == 120.0
    assert len(aud) == 2


def test_deflacionar():
    fat = pd.DataFrame({"ano": [2024, 2025], "fator_para_base": [1.05, 1.0]})
    df = pd.DataFrame({"cod_ibge": ["1", "1"], "ano": [2024, 2025], "v": [100.0, 100.0]})
    out = transform.deflacionar(df, ["v"], fat)
    assert list(out["v_real"]) == [105.0, 100.0]


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            f(); print("ok", n)
