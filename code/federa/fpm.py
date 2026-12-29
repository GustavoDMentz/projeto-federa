"""Regras legais do FPM e leitura das fontes da Fase II.

Fontes das regras: CTN art. 91; Decreto-Lei 1.881/1981; LC 62/1989 (participação dos
Estados, Resolução TCU 242/1990); LC 91/1997 (arts. 1º, 3º, 4º, 5º-A); LC 165/2019; LC 198/2023;
Decisões Normativas TCU 207/2023 (exercício 2024) e 213/2024 (exercício 2025).
"""
from __future__ import annotations
import re, unicodedata
import numpy as np
import pandas as pd
from . import config

# Limite superior (habitantes) de cada faixa e coeficiente (DL 1.881/1981; Anexo VII da DN TCU 213/2024)
FAIXAS = [(10188, .6), (13584, .8), (16980, 1.0), (23772, 1.2), (30564, 1.4), (37356, 1.6), (44148, 1.8),
          (50940, 2.0), (61128, 2.2), (71316, 2.4), (81504, 2.6), (91692, 2.8), (101880, 3.0),
          (115464, 3.2), (129048, 3.4), (142632, 3.6), (156216, 3.8), (np.inf, 4.0)]
LIMIARES = [int(a) for a, _ in FAIXAS[:-1]]      # último habitante da faixa de baixo
PARTES = {"capitais": .10, "interior": .864, "reserva": .036}
POP_RESERVA = 142633                              # coeficiente >= 3,8 (LC 91/1997, art. 3º)
REDUTOR = {2024: .10, 2025: .20, 2026: .30}       # LC 91/1997, art. 5º-A, § 2º (LC 198/2023)

# Participação de cada Estado no FPM-Interior, % (Anexo VI da DN TCU 213/2024; LC 62/1989, Res. TCU 242/1990)
PART_UF = {"AC": .2630, "AL": 2.0883, "AP": .1392, "AM": 1.2452, "BA": 9.2695, "CE": 4.5864, "ES": 1.7595,
           "GO": 3.7318, "MA": 3.9715, "MT": 1.8949, "MS": 1.5004, "MG": 14.1846, "PA": 3.2948, "PB": 3.1942,
           "PR": 7.2857, "PE": 4.7952, "PI": 2.4015, "RJ": 2.7379, "RN": 2.4324, "RS": 7.3011, "RO": .7464,
           "RR": .0851, "SC": 4.1997, "SP": 14.2620, "SE": 1.3342, "TO": 1.2955}

CAPITAIS = [1100205, 1200401, 1302603, 1400100, 1501402, 1600303, 1721000, 2111300, 2211001, 2304400, 2408102,
            2507507, 2611606, 2704302, 2800308, 2927408, 3106200, 3205309, 3304557, 3550308, 4106902, 4205407,
            4314902, 5002704, 5103403, 5208707, 5300108]

# População que fixa o coeficiente de cada exercício: a que o IBGE enviou ao TCU no ano anterior.
# 2024 usa o Censo 2022; 2023 teve troca de regra no meio do ano (ADPF 1.043 e LC 198/2023).
POP_TCU = {2019: "POP2018_20220905.xls", 2020: "POP2019_20220905.xls", 2021: "POP2020_20220905.xls",
           2022: "POP2021_20240624.xls", 2024: "censo2022", 2025: "POP2024_20241230.xls",
           2026: "POP2025_20260828.xls"}
RAW_POP = config.RAW / "ibge" / "populacao_tcu"
RAW_FPM = config.RAW / "tesouro" / "transferencias-obrigatorias-da-uniao-por-municipio" / "fpm-por-municipio.csv"


def coeficiente(pop) -> np.ndarray:
    lim = np.array([a for a, _ in FAIXAS[:-1]]); co = np.array([b for _, b in FAIXAS])
    p = np.asarray(pop, float)
    return np.where(np.isnan(p), np.nan, co[np.searchsorted(lim, np.nan_to_num(p), side="left")])


def faixa_nome(pop) -> pd.Series:
    """Faixas usadas nos quadros descritivos."""
    cortes = [0, 5000, 10188, 16980, 30564, 50940, 101880, 156216, 500000, np.inf]
    nomes = ["até 5 mil", "5 a 10,2 mil", "10,2 a 17 mil", "17 a 30,6 mil", "30,6 a 50,9 mil", "50,9 a 101,9 mil",
             "101,9 a 156,2 mil", "156,2 a 500 mil", "mais de 500 mil"]
    return pd.cut(pop, cortes, labels=nomes)


def norm(s) -> str:
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().upper()
    return re.sub(r"[^A-Z0-9]+", " ", s).strip()


def ler_pop_tcu(arquivo: str) -> pd.DataFrame:
    """População municipal da planilha do IBGE; `nota_judicial` marca linhas com nota de rodapé."""
    x = pd.ExcelFile(RAW_POP / arquivo)
    d = x.parse(x.sheet_names[-1], header=None, dtype=str)
    d = d[d.iloc[:, 1].astype(str).str.fullmatch(r"\d\d(\.0)?")]
    o = pd.DataFrame({"cod_ibge": (d.iloc[:, 1].str[:2] + d.iloc[:, 2].str.replace(r"\.0$", "", regex=True).str.zfill(5)).astype(int)})
    bruto = d.iloc[:, 4].astype(str)
    o["nota_judicial"] = bruto.str.contains(r"\(") | (d.iloc[:, 5].notna() if d.shape[1] > 5 else False)
    s = bruto.str.replace(r"\(.*?\)", "", regex=True).str.strip()
    s = s.where(~s.str.contains(r"\.\d{3}"), s.str.replace(".", "", regex=False)).str.replace(",", "", regex=False)
    o["pop"] = pd.to_numeric(s)
    return o.reset_index(drop=True)


def ler_fpm_mensal() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Série mensal do FPM creditado (líquido de FUNDEB) por município, 2018-2026, e tabela de ligação."""
    d = pd.read_csv(RAW_FPM, sep=";", encoding="latin1", dtype=str)
    d.columns = [c.strip() for c in d.columns]
    d = d.dropna(subset=["COD_MUN"])
    mun = pd.read_csv(config.INTERIM / "municipios_ibge.csv")
    chave = {(norm(a), u): (i, "nome") for a, u, i in zip(mun.municipio, mun.uf, mun.cod_ibge)}
    aqui = config.ROOT / "code" / "federa" / "tesouro_correspondencia_fase2.csv"
    for f, tipo in ((config.INTERIM / "tesouro_correspondencia_nomes_auto.csv", "similaridade (Fase I)"),
                    (config.INTERIM / "tesouro_correspondencia_complementar.csv", "complementar (Fase I)"),
                    (aqui, "nome antigo ou grafia (Fase II)")):
        a = pd.read_csv(f)
        for x, u, i in zip(a.municipio_fonte, a.uf, a.cod_ibge):
            chave.setdefault((norm(x), u), (i, tipo))
    lig = d[["COD_MUN", "Município", "UF"]].drop_duplicates("COD_MUN").copy()
    par = [chave.get((norm(a), str(u).strip()), (np.nan, "sem par")) for a, u in zip(lig["Município"], lig["UF"])]
    lig["cod_ibge"], lig["tipo_ligacao"] = [p[0] for p in par], [p[1] for p in par]
    assert lig.cod_ibge.dropna().is_unique
    anos = [c for c in d.columns if c.isdigit() and 2018 <= int(c) <= 2026]
    for c in anos:
        d[c] = pd.to_numeric(d[c].str.strip().str.replace(".", "", regex=False).str.replace(",", ".", regex=False), errors="coerce")
    m = d.merge(lig[["COD_MUN", "cod_ibge"]], on="COD_MUN").dropna(subset=["cod_ibge"])
    m = m.melt(["cod_ibge", "Mês"], anos, "ano", "fpm_creditado")
    m["cod_ibge"], m["ano"], m["mes"] = m.cod_ibge.astype(int), m.ano.astype(int), m.pop("Mês").astype(int)
    m = m[~((m.ano == 2026) & (m.mes == 12))].dropna(subset=["fpm_creditado"])   # dez/2026 ainda não publicado
    return m[["cod_ibge", "ano", "mes", "fpm_creditado"]], lig


# ---------------------------------------------------------------- capitais e Reserva (CTN art. 91, § 1º; LC 91/1997)
def fator_populacao(share_pct) -> np.ndarray:
    """Até 2% = 2,0; +0,5 a cada 0,5 ponto ou fração; acima de 4,5% = 5,0 (Anexo II da DN TCU 213/2024)."""
    s = np.asarray(share_pct, float)
    return np.where(s <= 2, 2.0, np.minimum(5.0, 2.0 + .5 * np.ceil(np.round((s - 2) / .5, 9))))


def fator_renda(pib_pc_uf, pib_pc_br) -> np.ndarray:
    """Fator do inverso do índice de renda per capita do Estado (Anexo III da DN TCU 213/2024)."""
    inv = 1 / (100 * np.asarray(pib_pc_uf, float) / pib_pc_br)
    lim = [.0045, .0055, .0065, .0075, .0085, .0095, .0110, .0130, .0150, .0170, .0190, .0220]
    return np.array([.4, .5, .6, .7, .8, .9, 1.0, 1.2, 1.4, 1.6, 1.8, 2.0, 2.5])[np.searchsorted(lim, inv, side="left")]


def coeficiente_continuo(pop) -> np.ndarray:
    """Versão sem degraus: linear entre os limites, passando em cada limite pela média dos dois coeficientes."""
    L = np.array(LIMIARES, float); co = np.array([b for _, b in FAIXAS])
    x = np.r_[L[0] - 1698, L, L[-1] + 6792]; y = np.r_[co[0], (co[:-1] + co[1:]) / 2, co[-1]]
    return np.interp(np.asarray(pop, float), x, y)
