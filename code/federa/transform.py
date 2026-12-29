"""Transformações: deflação pelo IPCA, médias plurianuais, classificação de contas
da DCA e relatórios de cobertura. Funções puras, testadas em tests/."""
from __future__ import annotations
import re
import numpy as np
import pandas as pd


# ---------------------------------------------------------------- IPCA
def ipca_fatores(ipca_mensal: pd.DataFrame, ano_base: int) -> pd.DataFrame:
    """Fatores para levar fluxos anuais a preços médios de `ano_base`.

    Índice encadeado a partir das variações mensais (SGS 433); índice anual =
    média dos 12 meses; fator(ano) = índice_médio(ano_base) / índice_médio(ano).
    Anos com menos de 12 meses observados ficam sem fator (não se extrapola).
    """
    df = ipca_mensal.sort_values("data").copy()
    df["indice"] = 100 * np.cumprod(1 + df["var_pct"] / 100)
    df["ano"] = df["data"].dt.year
    anual = df.groupby("ano").agg(indice_medio=("indice", "mean"), meses=("indice", "size")).reset_index()
    anual.loc[anual["meses"] < 12, "indice_medio"] = np.nan
    base = anual.loc[anual["ano"] == ano_base, "indice_medio"]
    if base.empty or base.isna().all():
        raise ValueError(f"IPCA sem os 12 meses do ano-base {ano_base}")
    anual["fator_para_base"] = base.iloc[0] / anual["indice_medio"]
    anual["ano_base"] = ano_base
    return anual


def deflacionar(df: pd.DataFrame, cols: list[str], fatores: pd.DataFrame, col_ano: str = "ano",
                sufixo: str = "_real") -> pd.DataFrame:
    m = df.merge(fatores[["ano", "fator_para_base"]], left_on=col_ano, right_on="ano", how="left",
                 suffixes=("", "_ipca"))
    for c in cols:
        m[c + sufixo] = m[c] * m["fator_para_base"]
    return m.drop(columns=[c for c in ["ano_ipca"] if c in m.columns])


# ---------------------------------------------------------------- médias plurianuais
def medias_plurianuais(df: pd.DataFrame, id_col: str, ano_col: str, cols: list[str],
                       janelas: dict[str, list[int]]) -> pd.DataFrame:
    """Média por município em cada janela, só sobre anos observados (sem imputação),
    com o número de anos usados por variável (`n_anos__<col>__<janela>`)."""
    partes = []
    for nome, anos in janelas.items():
        sub = df[df[ano_col].isin(anos)]
        g = sub.groupby(id_col)[cols]
        med = g.mean().add_suffix(f"__media_{nome}")
        cnt = g.count().add_prefix("n_anos__").add_suffix(f"__{nome}")
        partes += [med, cnt]
    return pd.concat(partes, axis=1).reset_index()


# ---------------------------------------------------------------- DCA
def _codigo(conta: str) -> str:
    m = re.match(r"^\s*([\d.]+)", str(conta))
    return m.group(1).rstrip(".") if m else ""


def _segmentos(codigo: str) -> tuple:
    """Segmentos do código sem os zeros finais (ex.: 1.7.1.1.51.0.0 -> (1,7,1,1,51))."""
    seg = [int(x) for x in codigo.split(".") if x != ""]
    while seg and seg[-1] == 0:
        seg.pop()
    return tuple(seg)


def _remover_descendentes(sub: pd.DataFrame) -> pd.DataFrame:
    """Dentro de um ente/ano, descarta linhas cujo código descende de outra linha
    também selecionada (evita somar conta-mãe e subcontas)."""
    segs = sub["codigo"].map(_segmentos)
    conj = set(segs)
    def descende(s):
        return any(len(a) < len(s) and s[:len(a)] == a for a in conj if a)
    return sub[~segs.map(descende)]


def classificar_contas(dca: pd.DataFrame, regras: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Aplica regras (variavel, anexo_key, regex_conta, regex_coluna) às linhas da DCA.

    Para cada ente/ano/variável descarta as subcontas de contas que também casaram,
    para evitar dupla contagem. Devolve (valores, auditoria). A auditoria
    lista as contas efetivamente usadas por ano, para conferência humana.
    """
    dca = dca.copy()
    # Receitas intraorçamentárias (códigos 7.x/8.x) ficam de fora. Nas despesas por natureza os
    # agregados DO incluem as intraorçamentárias (linhas DI…91…), que viram variáveis próprias;
    # nas despesas por função, as linhas do bloco "Despesas Intraorçamentárias" (segmento) saem.
    if "cod_conta" in dca:
        cc = dca["cod_conta"].astype(str)
        dca = dca[~cc.str.match(r"^R[OI]?[78]\.")]
    if "segmento" in dca:
        dca = dca[dca["segmento"] != "intra"]
    dca["codigo"] = dca["conta"].map(_codigo)
    usados = []
    for r in regras.itertuples(index=False):
        sub = dca[(dca["anexo_key"] == r.anexo_key)
                  & dca["conta"].str.contains(r.regex_conta, case=False, regex=True, na=False)
                  & dca["coluna"].str.contains(r.regex_coluna, case=False, regex=True, na=False)]
        if sub.empty:
            continue
        manter = [_remover_descendentes(g).index for _, g in sub.groupby(["cod_ibge", "exercicio"])]
        sub = sub.loc[pd.Index([]).append(manter)].assign(variavel=r.variavel)
        usados.append(sub)
    if not usados:
        return pd.DataFrame(columns=["cod_ibge", "exercicio"]), pd.DataFrame()
    u = pd.concat(usados)
    valores = u.pivot_table(index=["cod_ibge", "exercicio"], columns="variavel", values="valor",
                            aggfunc="sum").reset_index()
    auditoria = (u.groupby(["variavel", "exercicio", "conta", "coluna"]).size()
                 .rename("n_entes").reset_index())
    return valores, auditoria


# ---------------------------------------------------------------- integração e cobertura
def validar_codigos(df: pd.DataFrame, oficiais: pd.Series, col: str = "cod_ibge") -> pd.DataFrame:
    """Linhas cujo código não está na lista oficial do IBGE (para o log de lacunas)."""
    return df[~df[col].isin(set(oficiais))]


def cobertura(df: pd.DataFrame, id_col: str = "cod_ibge", total: int | None = None) -> pd.DataFrame:
    total = total or df[id_col].nunique()
    linhas = []
    for c in df.columns:
        if c == id_col:
            continue
        n = df.loc[df[c].notna(), id_col].nunique()
        linhas.append({"variavel": c, "municipios_com_dado": n, "total": total,
                       "cobertura_pct": round(100 * n / total, 2) if total else np.nan})
    return pd.DataFrame(linhas)
