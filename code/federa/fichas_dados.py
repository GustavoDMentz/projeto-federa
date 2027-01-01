"""Dados das fichas municipais: só lê as tabelas das Fases I a VII e o Ideb; não recalcula nenhum resultado.

As únicas contas feitas aqui são a mediana de cada medida por porte e no país, divisões por habitante e mudanças de unidade.
Valor ausente na fonte continua ausente, e `faltas()` diz o motivo de cada um."""
from __future__ import annotations
import numpy as np
import pandas as pd
from . import config, fase2_dados, fpm

P = config.PROCESSED
PORTES = ["até 5 mil", "5 a 10,2 mil", "10,2 a 20 mil", "20 a 50 mil", "50 a 100 mil", "100 a 500 mil", "mais de 500 mil"]   # Fase V, Censo 2022
REGIOES = {"N": "Norte", "NE": "Nordeste", "CO": "Centro-Oeste", "SE": "Sudeste", "S": "Sul"}
ESTADOS = {"AC": "Acre", "AL": "Alagoas", "AP": "Amapá", "AM": "Amazonas", "BA": "Bahia", "CE": "Ceará", "DF": "Distrito Federal", "ES": "Espírito Santo", "GO": "Goiás", "MA": "Maranhão", "MT": "Mato Grosso",
           "MS": "Mato Grosso do Sul", "MG": "Minas Gerais", "PA": "Pará", "PB": "Paraíba", "PR": "Paraná", "PE": "Pernambuco", "PI": "Piauí", "RJ": "Rio de Janeiro", "RN": "Rio Grande do Norte",
           "RS": "Rio Grande do Sul", "RO": "Rondônia", "RR": "Roraima", "SC": "Santa Catarina", "SP": "São Paulo", "SE": "Sergipe", "TO": "Tocantins"}
DIMENSOES = [("Necessidades Humanas Básicas", ["Nutrição e Cuidados Médicos Básicos", "Água e Saneamento", "Moradia", "Segurança Pessoal"]),
             ("Fundamentos do Bem-estar", ["Acesso ao Conhecimento Básico", "Acesso à Informação e Comunicação", "Saúde e Bem-estar", "Qualidade do Meio Ambiente"]),
             ("Oportunidades", ["Direitos Individuais", "Liberdades Individuais e de Escolha", "Inclusão Social", "Acesso à Educação Superior"])]
CENARIOS = ["S2", "P1", "P2", "P2c", "P3d"]
ANOS, ANOS_IDEB = list(range(2019, 2026)), [2015, 2017, 2019, 2021, 2023, 2025]
ler = lambda fase, nome: pd.read_parquet(P / f"fase{fase}" / f"{nome}.parquet").set_index("cod_ibge")


def tabela() -> pd.DataFrame:
    """Uma linha por município, com tudo o que a ficha mostra fora das séries por ano."""
    q = ler(5, "quadro_municipios"); I = q.index
    b = pd.read_parquet(P / "base_municipal_consolidada.parquet"); b = b.set_index(b.cod_ibge.astype(int)).reindex(I)
    a, f, c2, s, r, par = (ler(k, n).reindex(I) for k, n in ((2, "indicadores_municipais"), (7, "fpm_municipios"), (2, "cenarios_municipios"), (4, "sih_municipios"), (4, "base_regional"), (5, "cidades_parecidas")))
    k = ler(2, "coeficientes_implicitos"); k = k[k.ano == 2025].reindex(I); d = {}
    d["nome"], d["uf"], d["regiao"], d["porte"] = q.municipio, q.uf, q.regiao.map(REGIOES), q.porte
    d["pop22"], d["pop25"] = q.pop_censo2022, a.pop2025; d["capital"] = pd.Series(I.isin(fpm.CAPITAIS), I); d["regic"] = r.hierarquia_nome
    # moradores
    d["densidade"], d["urbana"], d["jovens"], d["idosos"] = b.densidade_hab_km2, 100 * b.taxa_urbanizacao_2022, 100 * b.pop_0_14_share_2022, 100 * b.pop_65mais_share_2022
    d["renda"], d["pobreza"], d["pib"] = b.renda_dom_pc_media_2022, 100 * b.share_renda_pc_ate_1_2_sm_2022, a.pib_pc_m
    # FPM de 2025, valor creditado (já sem a parte do Fundeb)
    atual = f.fpm_A_atual.fillna(c2.fpm_atual); d["fpm"], d["fpm_hab"] = atual, atual / a.pop2025
    d["coef"], d["coef_pop"], d["coef_sit"] = k.coef_regra, k["pop"], k.situacao
    # contas da prefeitura, R$ de 2025 por habitante, média de 2019 a 2025 sem 2023 e sem declarações fora do padrão
    for n, c in (("receita", "rec_corrente_bruta"), ("tributos", "rec_tributaria_propria"), ("transf", "rec_transf_correntes"), ("gasto", "desp_total_exceto_intra_liq"), ("saude", "desp_f10_saude_liq"),
                 ("educ", "desp_f12_educacao_liq"), ("admleg", "admleg"), ("pessoal", "desp_pessoal_liq"), ("invest", "desp_investimentos_liq")): d[n] = a[c + "_pc_m"]
    d["capacidade"], d["dep_transf"], d["dep_fpm"], d["anos_pc"] = q.capacidade, 100 * a.dep_transf, 100 * a.dep_fpm, a.n_anos_pc
    # progresso social
    d["ips"] = b["ips26__Índice de Progresso Social"]
    for i, (n, cs) in enumerate(DIMENSOES):
        d[f"d{i}"] = b["ips26__" + n]
        for j, c in enumerate(cs): d[f"d{i}c{j}"] = b["ips26__" + c]
    # rankings
    for i in range(1, 6):
        x, e = ler(5, f"ranking_{i}_nacional").reindex(I), ler(5, f"ranking_{i}_estadual").reindex(I)
        for n, v in (("", x.posicao), ("i", x.pos_inf), ("s", x.pos_sup), ("n", x.municipios), ("f", x.faixa_posicao), ("u", e.pos_uf), ("ui", e.pos_uf_inf), ("us", e.pos_uf_sup), ("un", e.municipios_uf)): d[f"r{i}{n}"] = v
        if i == 3:
            d["r6"], d["r6i"], d["r6s"] = x.posicao_com_condicoes, x.pos_inf_com_condicoes, x.pos_sup_com_condicoes
            d["r6n"] = pd.Series(float(x.posicao_com_condicoes.notna().sum()), I).where(x.posicao_com_condicoes.notna())
    d["par_dif"], d["par_inf"], d["par_sup"], d["par_sit"], d["par_fraca"], d["parecidas"] = par.diferenca, par.ic_inf, par.ic_sup, par.situacao, par.comparacao_fraca, par.parecidas
    # serviços fora da cidade
    d["internacoes"], d["int_fora"], d["alta_fora"], d["int_na_cidade"], d["int_de_fora"] = s.internacoes_residentes, s.pct_fora, s.pct_fora_alta, s.internacoes_na_cidade, s.pct_de_fora
    d["destino"], d["destino_pct"], d["destino_km"], d["papel"] = s.principal_destino, s.pct_principal, s.km_principal, q.papel_regional
    d["trab_fora"], d["sup_fora"] = 100 * r.trab_fora_2022 / r.ocupados_2022, 100 * r.est_superior_fora_2022 / r.est_superior_2022
    # outras regras do FPM (Fases II e VII): valor que a cidade receberia e quanto isso muda na receita corrente bruta
    for n, v in (("S2", c2.S2_sem_degraus), ("P1", f.fpm_P1_por_habitante), ("P2", f.fpm_P2_necessidades), ("P2c", f.fpm_P2c_meia_escala), ("P3d", f.fpm_P3_metade)):
        if n in ("P2", "P2c", "P3d"): v = v.where(f.pobreza22.notna())      # sem dado de pobreza a Fase VII repete o FPM atual: não é um resultado
        d[n], d[n + "_dif"], d[n + "_rec"] = v, 100 * (v / atual - 1), 100 * (v - atual) / f.rec_corrente_bruta_r
    d["sorteios"] = f.ganha_pct_sorteios_com_escala
    return pd.DataFrame(d, index=I)


def anual() -> pd.DataFrame:
    """Município x ano, 2019 a 2025, reais de 2025; `situacao` diz por que as contas de um ano não aparecem."""
    b, p = fase2_dados.carregar(); x, _ = fase2_dados.painel_limpo(b, p, pd.read_parquet(P / "fase2" / "fpm_mensal_2018_2026.parquet"))
    x["situacao"] = np.select([x.dca_anomala, x.rec_corrente_bruta.isna() & x.desp_total_exceto_intra_liq.isna()], ["fora do padrão", "sem declaração"], "")
    x = x[["cod_ibge", "ano", "populacao", "fpm_r", "fpm_pc", "rec_corrente_bruta_r", "rec_corrente_bruta_pc", "desp_total_exceto_intra_liq_r", "desp_total_exceto_intra_liq_pc", "situacao"]]
    x = x.set_axis(["cod_ibge", "ano", "pop", "fpm", "fpm_hab", "rec", "rec_hab", "desp", "desp_hab", "situacao"], axis=1).set_index(["cod_ibge", "ano"])
    x = x.reindex(pd.MultiIndex.from_product([sorted(b.cod_ibge), ANOS], names=x.index.names)); x.loc[(5101837, slice(2019, 2024)), "situacao"] = "ainda não existia"
    return x


def ideb() -> pd.DataFrame:
    i = pd.read_parquet(P / "novos_dados" / "ideb_longo.parquet"); i["cod_ibge"] = i.cod_ibge.astype(int)
    return i[i.rede.isin(["Municipal", "Pública"]) & i.ano.isin(ANOS_IDEB)].pivot(index="cod_ibge", columns=["etapa", "rede", "ano"], values="ideb")


MEDIDAS = ["densidade", "urbana", "jovens", "idosos", "renda", "pobreza", "pib", "fpm_hab", "receita", "tributos", "transf", "gasto", "saude", "educ", "admleg", "pessoal", "invest", "capacidade", "dep_transf", "dep_fpm", "ips", "int_fora",
           "alta_fora", "trab_fora", "sup_fora"] + [f"d{i}" for i in range(3)] + [f"d{i}c{j}" for i in range(3) for j in range(4)]


def medianas(d: pd.DataFrame) -> pd.DataFrame:
    """Município mediano de cada porte e do país, entre os que têm o dado."""
    return pd.concat([d.groupby("porte")[MEDIDAS].median(), d[MEDIDAS].median().to_frame("Brasil").T])


def motivos_ranking() -> dict:
    m = {}
    for x in pd.read_parquet(P / "fase5" / "municipios_sem_ranking.parquet").itertuples(): m.setdefault(int(x.cod_ibge), {})[x.ranking] = x.motivo
    return m


GRUPOS = {"censo": ["pop22", "porte", "densidade", "urbana", "jovens", "idosos", "renda", "pobreza"], "pib": ["pib"], "fpm": ["fpm", "fpm_hab"], "contas": ["receita", "tributos", "transf", "gasto", "saude", "educ", "pessoal", "invest", "capacidade", "dep_transf", "dep_fpm"],
          "admleg": ["admleg"], "ips": ["ips", "r1"] + [f"d{i}" for i in range(3)] + [f"d{i}c{j}" for i in range(3) for j in range(4)], "r2": ["r2"], "r3": ["r3"], "r6": ["r6"], "r4": ["r4"], "r5": ["r5"], "parecidas": ["par_dif"],
          "regional": ["internacoes", "int_fora", "destino", "trab_fora", "sup_fora", "papel", "regic"], "alta": ["alta_fora"], "cenarios": CENARIOS, "sorteios": ["sorteios"], "cenarios_receita": [c + "_rec" for c in CENARIOS]}


def faltas(x, an: pd.DataFrame, motivos: dict, excl_cap: dict) -> list[tuple[str, str]]:
    """Lista de (o que falta, motivo) de um município. Levanta erro se um valor ausente não tiver motivo conhecido."""
    na = {g for g, cs in GRUPOS.items() if any(pd.isna(getattr(x, c)) for c in cs)}; L = []; novo = x.Index == 5101837; sem_contas = x.Index in (5300108, 2605459)
    def tira(gs, oque, porque):
        if na & set(gs): L.append((oque, porque)); na.difference_update(gs)
    if novo:
        tira(["censo", "pib", "regional", "alta"], "Censo 2022, porte, PIB, internações, trabalho e estudo", "o município foi instalado em 2025 e não aparece nessas fontes")
        tira(["ips", "r3", "r4", "r5", "r6", "parecidas"], "IPS, rankings 1, 3, 4 e 5 e cidades parecidas", "sem nota no IPS 2026")
        tira(["sorteios"], "sorteio de pesos do FPM", "depende do Censo 2022")
        tira(["cenarios", "cenarios_receita"], "regras do FPM por necessidades", "dependem da pobreza medida no Censo 2022")
    if sem_contas:
        tira(["contas", "admleg", "r2", "r3", "r4", "r5", "r6", "parecidas", "cenarios_receita"], "contas da prefeitura, rankings 2 a 5 e cidades parecidas", "não há declaração de contas de prefeitura, porque não é um município comum")
        tira(["fpm", "cenarios", "sorteios"], "FPM", "não recebe o fundo como município")
    m = motivos.get(x.Index, {})
    if "r4" in m: tira(["r4", "r6", "parecidas"], "ranking 4, desconto das condições sociais e cidades parecidas", "instalado depois do Censo 2010, que essas contas usam")
    tira(["admleg"], "administração e Câmara", "a despesa de uma das duas não aparece nas declarações usadas")
    tira(["cenarios_receita"], "efeito das outras regras na receita", "não há declaração de contas de 2025 que possa ser usada")
    tira(["alta"], "alta complexidade fora da cidade", "nenhum morador teve internação de alta complexidade pelo SUS em 2024")
    s = an.situacao; a1 = [str(a) for a in s.index[s == "sem declaração"]]; a2 = [str(a) for a in s.index[s == "fora do padrão"]]; junta = lambda t: t[0] if len(t) == 1 else ", ".join(t[:-1]) + " e " + t[-1]
    if novo: L.append(("contas de 2019 a 2024", "o município ainda não existia"))
    elif not sem_contas:
        if a1: L.append((f"contas de {junta(a1)}", "sem declaração no SICONFI"))
        if a2: L.append((f"contas de {junta(a2)}", "valor menos de 1/3 ou mais de 3 vezes o normal da própria cidade; em geral é erro de preenchimento, e o ano ficou fora das médias"))
        parcial = [str(a) for a, t in an.iterrows() if t.situacao == "" and (pd.isna(t.rec) or pd.isna(t.desp))]
        if parcial: L.append((f"parte das contas de {junta(parcial)}", "a declaração veio incompleta"))
        fp = [str(a) for a in an.index[an.fpm.isna()]]
        if fp: L.append((f"FPM de {junta(fp)}", "a série do Tesouro não traz os 12 meses"))
    if x.Index in excl_cap: L.append((f"capacidade fiscal de {junta([str(a) for a in excl_cap[x.Index]])}", "fora do padrão da própria cidade; não entra no ranking 2"))
    assert not na, (x.Index, x.nome, na)
    return L
