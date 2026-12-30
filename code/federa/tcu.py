"""Coeficientes oficiais do FPM-Interior, por município e exercício, das planilhas do Tribunal de Contas da União (correção C18, achado A10).

As planilhas vêm de portal.tcu.gov.br, página "Coeficientes FPE e FPM"; os endereços estão em manifest/manifest.jsonl. O exercício de 2023 teve duas
decisões (DN 201 e DN 205) e não é usado no estudo."""
from __future__ import annotations
import re, warnings
import numpy as np
import pandas as pd
from . import config, fpm

RAW = config.RAW / "tcu"; ANOS = [*range(2014, 2023), 2024, 2025]


def ler(ano: int) -> pd.DataFrame:
    """Uma linha por município do interior: população usada, coeficiente da faixa e coeficiente final (com proteções, ganhos adicionais e redutor)."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore"); x = pd.read_excel(RAW / f"coeficientes_fpm_{ano}.xls", sheet_name=None, header=None, dtype=str, engine="xlrd")
    L = []
    for uf, d in x.items():
        if uf.strip() not in fpm.PART_UF: continue
        for l in d.itertuples(index=False):
            v = [str(c).strip() for c in l if str(c) != "nan"]
            if len(v) < 7 or not re.fullmatch(r"\d{6}(\.0)?", v[1]): continue
            n = [float(c) for c in v[4:]]
            # até 2023: população, coeficiente, participação. 2024 em diante: coef. de 2023, população, coef. da população, ganho, coef. final, ..., coef. com ganho redistribuído (K = J / total), participação
            pop, faixa, final, part = (n[0], np.nan, n[1], n[2]) if ano < 2024 else (n[1], n[2], n[-2], n[-1])
            L.append((int(float(v[1])), uf.strip(), v[3], ano, pop, faixa, final, part, "*" in v[3]))
    t = pd.DataFrame(L, columns=["cod6", "uf", "nome_tcu", "ano", "pop_tcu", "coef_populacao", "coef_tcu", "participacao_pct", "observacao"]); assert not t.duplicated("cod6").any(), ano
    return t


def comparar(k: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Junta os coeficientes oficiais aos deduzidos do pagamento (`k` = coeficientes_2008_2025) e resume as diferenças por ano.

    `dif_relativa` desconta um fator comum por Estado e ano, porque a cota deduzida só define o coeficiente a menos de escala."""
    t = pd.concat([ler(a) for a in ANOS]); k = k[k.ano.isin(ANOS) & (k.coef_regra < 3.8)].assign(cod6=lambda d: d.cod_ibge // 10); m = k.merge(t.drop(columns="uf"), on=["cod6", "ano"], how="left"); r = m.coef_implicito / m.coef_tcu
    m["dif_relativa"] = r / r.groupby([m.uf, m.ano]).transform("median") - 1; g = m.groupby("ano"); s = pd.DataFrame(dict(no_tcu=t.groupby("ano").size(), comparados=g.coef_tcu.count(), sem_par=g.coef_tcu.apply(lambda v: v.isna().sum()), populacao_igual_pct=100 * (m["pop"] == m.pop_tcu).groupby(m.ano).mean(),
                          coeficiente_igual_pct=100 * (m.dif_relativa.abs() < .01).groupby(m.ano).mean(), diferentes=(m.dif_relativa.abs() >= .01).groupby(m.ano).sum(), diferentes_sem_nota=((m.dif_relativa.abs() >= .01) & ~m.nota_judicial.astype(bool)).groupby(m.ano).sum())).reset_index()
    return m[["cod_ibge", "municipio", "uf", "ano", "pop", "pop_tcu", "coef_regra", "coef_implicito", "coef_tcu", "dif_relativa", "nota_judicial", "observacao"]], s
