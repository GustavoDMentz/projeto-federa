"""Tabelas, hipóteses, sensibilidade e referências do relatório técnico único."""
from __future__ import annotations
import csv


def ligar(amb): globals()["AMB"] = amb; globals().update({k: amb[k] for k in ("preencher", "ler", "num", "linha", "X", "V", "S", "I", "p", "tab", "F", "F3")})


cap = lambda s: s[0].upper() + s[1:]


# ---------------------------------------------------------------- Fase II
def faixas():
    a, c, k, d, e = "fase2/p1_fpm_por_habitante_faixa", "fase2/p5_concentracao", "fase2/p6_custo_faixa", "fase2/p4_dependencia_faixa", "fase2/p7_cobertura_faixa"
    return tab(["Faixa (habitantes)", "Cidades", "População (%)", "FPM (%)", "FPM por hab. (R$)", "Receita corrente por hab. (R$)", "Até meio salário mínimo (%)", "Transf. na receita (%)", "Adm. e Câmara por hab. (R$)", "Não pagam adm. e Câmara (%)"],
               [[f, V(a, "municipios", faixa=f), V(c, "populacao_pct", 1, faixa=f), V(c, "fpm_pct", 1, faixa=f), V(a, "fpm_pc_mediana", faixa=f), V(a, "receita_corrente_pc_mediana", faixa=f), V(a, "pobreza_mediana", 0, 100, faixa=f), V(d, "transferencias_sobre_receita", 0, 100, faixa=f), V(k, "admleg_pc_mediana", faixa=f), V(e, "pct_nao_cobre_admleg", 0, faixa=f)] for f in F],
               [2.9, 1.3, 1.5, 1.2, 1.5, 1.8, 1.6, 1.9, 1.8, 1.8])


def cenarios2():
    t = "fase2/cenarios_resumo"; nomes = ["1. Regra atual*", "2. Regra atual*", "3. Mesma*", "4. Valor*", "5. Pop*", "6. Parte*", "7. Compl*"]
    return tab(["Cenário (Fase II)", "Ganham", "Perdem", "FPM que muda de mãos (%)", "Perdem mais de 20% da receita", "FPM por hab. no quinto mais pobre (R$)"],
               [[linha(t, cenario=n).cenario, V(t, "ganham", cenario=n), V(t, "perdem", cenario=n), V(t, "valor_redistribuido_pct", 1, cenario=n), V(t, "perdem_mais_20pct_receita", cenario=n), V(t, "fpm_pc_quinto_mais_pobre", cenario=n)] for n in ["Atual*"] + nomes], [6.2, 1.7, 1.7, 2.4, 2.5, 2.5])


# ---------------------------------------------------------------- Fase III
def gasto():
    import math
    t = "fase3/reg_gasto"; k = math.log(1.1); R = ["ips", "ips_restrito", "servicos"]
    n = ["1. Só*", "2. + pop*", "3. + cond*", "4. + cond*", "5. Só*"]; lab = ["Só o gasto", "+ população", "+ condições atuais e Estado", "+ condições de 2010 (principal)", "Só condições de 2010 e Estado"]
    return tab(["O que entra no modelo", "IPS publicado", "IPS sem sobreposição", "Serviços municipais"], [[l] + [I(t, "coef", d=2, k=k, tabela="principal", resultado=r, especificacao=e) for r in R] for l, e in zip(lab, n)], [5.4, 3.8, 3.9, 3.9])


def porte():
    t, c = "fase3/porte_faixas", "fase3/custo_escala"; L = []
    for f in F3:
        if f == "20 a 50 mil": L.append([f, V(t, "municipios", resultado="ips", comparacao="sem controles", faixa=f), "referência", "referência", "referência"]); continue
        cm = "mesmos resultados, ambiente e Estado"
        L.append([f, V(t, "municipios", resultado="ips", comparacao="sem controles", faixa=f), I(c, "mqo_pct", d=0, comparacao=cm, faixa=f)] + [I(t, "dif", d=2, resultado=r, comparacao="com controles e mesmo gasto", faixa=f) for r in ("servicos", "ips_restrito")])
    return tab(["Faixa (habitantes)", "Cidades", "Gasto a mais por hab. (%)", "Serviços, mesmo gasto (pontos)", "IPS sem sobreposição, mesmo gasto (pontos)"], L, [3.2, 1.7, 3.6, 4.2, 4.3])


def controles():
    t = "fase3/diferencial_modelos"
    return tab(["Modelo", "Diferença até 5 mil (%)", "Como ler"], [[r.modelo, I(t, "diferenca_pct", modelo=r.modelo), r.leitura] for r in ler(t).itertuples()], [5.2, 3.8, 8.0], ["e", "d", "e"])


def fronteiras():
    t = "fase3/eficiencia_por_faixa"; M = ["dea_insumo", "dea_produto", "ordem_m", "sfa_producao", "sfa_custo"]
    return tab(["Faixa (habitantes)", "DEA: gasto", "DEA: resultado", "Ordem-m", "SFA: resultado", "SFA: custo"], [[f] + [V(t, "media", 1, 100, metodo=m, faixa=f) for m in M] for f in F3], [4.2, 2.4, 2.6, 2.4, 2.8, 2.6])


# ---------------------------------------------------------------- Fase IV
def internacoes():
    t, g = "fase4/sih_faixas", "fase4/sih_papel_regional"; d = ler(g)
    conta = lambda f, x: num(((d.papel_regional.str.contains(x)) & ((d.faixa4 == f) | (f == "Brasil"))).sum())
    return tab(["Faixa (habitantes)", "Cidades", "Internados fora (%)", "Fora, alta complexidade (%)", "Distância típica (km)", "Dependentes", "Polos", "Prestam serviços à região", "Dependem da região"],
               [[f, V(t, "municipios", faixa=f), V(t, "pct_fora", faixa=f), V(t, "pct_fora_alta", faixa=f), V(t, "km_mediana", faixa=f), V(t, "dependentes", faixa=f), V(t, "polos", faixa=f), conta(f, "presta"), conta(f, "depende")] for f in F3 + ["Brasil"]], [2.9, 1.5, 1.8, 2.0, 1.7, 2.0, 1.3, 1.9, 1.9])


GI = "infraestrutura/"
def equipamentos():
    """Quantidade de equipamentos por dono; as escolas não têm empresa pública nem consórcio."""
    t = GI + "conferencia_totais"; n = lambda c: V(t, "soma_dos_municipios", coluna=c); D5 = ["municipal", "estadual", "federal", "empresa_publica", "consorcio"]
    L = [(k, [n(f"{c}__{o}") for o in D5]) for k, c in (("Postos e unidades básicas de saúde", "ubs"), ("Hospitais gerais e especializados", "hospital"), ("Unidades mistas, hospitais-dia e centros de parto", "hospital_pequeno"), ("Prontos atendimentos e prontos-socorros", "urgencia"), ("Centros de atenção psicossocial (Caps)", "caps"),
         ("Policlínicas, clínicas e consultórios", "especialidades"), ("Exames, laboratórios e bancos de sangue", "exames"), ("Saúde indígena", "saude_indigena"), ("Farmácias, vacinação, academias da saúde e outros", "outros_atendimento"), ("Leitos do SUS", "leitos_sus"))]
    L += [(k, [n(f"escolas_{c}__{o}") for o in D5[:3]] + ["não há", "não há"]) for k, c in (("Escolas com creche", "creche"), ("Escolas com pré-escola", "pre_escola"), ("Escolas com anos iniciais do fundamental", "anos_iniciais"), ("Escolas com anos finais do fundamental", "anos_finais"))]
    return tab(["Equipamento", "Município", "Estado ou DF", "União", "Empresa pública", "Consórcio e outros"], [[a, *b] for a, b in L], [6.2, 2.2, 2.2, 2.0, 2.2, 2.2])


def equipamentos_faixa():
    t = GI + "resumo_por_faixa"; c = lambda k, f: num(100 * X(t, k, grupo=f) / X(t, "municipios", grupo=f))
    return tab(["Faixa (habitantes)", "Hospital do município (% das cidades)", "Hospital do Estado (% das cidades)", "Só hospital sem fins lucrativos (% das cidades)", "Nem público nem sem fins lucrativos (% das cidades)", "Unidades básicas por 10 mil hab.", "Leitos públicos do SUS por 10 mil hab.", "Escolas públicas de anos finais que são do município (%)"],
               [[f, c("cidades_com_hospital__municipal", f), c("cidades_com_hospital__estadual", f), c("cidades_sem_publico_com_sem_fins", f), c("cidades_sem_publico_nem_sem_fins", f), V(t, "ubs_publico_por_100mil", 1, .1, grupo=f), V(t, "leitos_sus_publico_por_100mil", 1, .1, grupo=f), V(t, "escolas_anos_finais_parte_municipal_pct", grupo=f)] for f in F], [2.9, 2.0, 1.9, 2.2, 2.0, 1.9, 2.0, 2.1])


def confianca():
    t = "fase5/resumo_confianca"; N = [("r1", "1. IPS original"), ("r2", "2. Capacidade fiscal"), ("r3", "3. Ajustado pela capacidade fiscal"), ("r3_condicoes", "3b. O mesmo, com condições sociais"), ("r4_dea", "4. Eficiência, DEA"), ("r4_sfa", "4. Eficiência, SFA"), ("r4", "4. Eficiência, os dois juntos"), ("r5", "5. Ajustado pelo uso regional")]
    q = lambda r, c: num(100 * X(t, c, ranking=r) / X(t, "municipios", ranking=r))
    return tab(["Ranking", "Cidades", "Cobertura (%)", "Intervalo típico (% da lista)", "Seguem no quinto superior ao simular (%)", "Quinto superior com segurança (%)", "Sem posição definida (%)"],
               [[n, V(t, "municipios", ranking=r), num(100 * X(t, "municipios", ranking=r) / 5571, 2), V(t, "largura_mediana_pct", ranking=r), V(t, "permanencia_quinto_superior", ranking=r), q(r, "quinto superior, com segurança"), q(r, "sem posição definida")] for r, n in N], [5.0, 1.6, 1.8, 2.2, 2.4, 2.2, 1.9])


def top20():
    q, a = ler("fase5/quadro_municipios"), ler("fase5/ranking_1_nacional").set_index("cod_ibge"); b = ler("fase5/ranking_3_nacional").set_index("cod_ibge"); L = []
    o = lambda v: "s/d" if v != v else num(v) + "º"
    top = q.sort_values(["r1_posicao", "municipio"]).head(20); pa = q[(q.municipio == "Porto Alegre") & (q.uf == "RS")]
    for r in list(top.itertuples()) + list(pa.itertuples()):
        sb = a.posicao_sem_sobreposicao[r.cod_ibge]; c3 = b.posicao_com_condicoes.get(r.cod_ibge, float("nan"))
        L.append([f"{r.municipio}/{r.uf}", num(r.pop_censo2022), o(r.r1_posicao), f"{o(r.r1_pos_inf)} a {o(r.r1_pos_sup)}", o(sb), o(r.r2_posicao), o(r.r3_posicao), o(r.r5_posicao), o(c3)])
    return tab(["Cidade", "Habitantes", "IPS", "Onde pode estar (95%)", "Sem os 10 sobrepostos", "Capacidade fiscal", "Ajustado pela capacidade (3)", "Pelo uso regional (5)", "Com condições sociais (3b)"], L, [3.4, 1.7, 1.0, 2.3, 1.9, 1.9, 1.9, 1.5, 1.7])


def porte_rank():
    t = "fase5/porte_nos_rankings"; R = ["r1", "r2", "r3", "r3_condicoes", "dea"]
    return tab(["Faixa (habitantes)", "IPS", "Capacidade fiscal", "Ajustado (3)", "Com condições sociais (3b)", "DEA"], [[f] + [V(t, "pct_no_quinto_superior", ranking=r, porte=f) for r in R] for f in F3], [4, 2.2, 2.8, 2.6, 3.2, 2.2])


# ---------------------------------------------------------------- Fase VI
def densidade():
    t = ler("fase6/densidade_por_ano"); c = ler("fechamento/c21_populacao").set_index("ano_pop"); L = []
    uso = {2007: "não", 2008: "com ressalva", 2009: "com ressalva", 2010: "não", 2011: "não", 2012: "com ressalva", 2021: "com ressalva", 2022: "não", 2022.5: "não", 2024: "não", 2025: "não"}
    nome = {2007: "Contagem de 2007", 2010: "Censo 2010", 2022: "Censo 2022, prévia", 2022.5: "Censo 2022, final"}
    for r in t.itertuples():
        if r.ano_pop < 2007: continue
        L.append([nome.get(r.ano_pop, f"Estimativa de {int(r.ano_pop)}"), num(r.abaixo_2pct), num(r.acima_2pct), num(r.razao_2pct, 2), "menos de 0,001" if r.p_densidade < .001 else num(r.p_densidade, 2), uso.get(r.ano_pop, "sim")])
    x = c.loc[2026]; L.append(["Estimativa de 2026", num(x.abaixo_2pct), num(x.acima_2pct), num(x.razao_2pct, 2), num(x.p_densidade, 2), "não"])
    return tab(["População usada", "Até 2% abaixo", "Até 2% acima", "Razão", "Teste de densidade (p)", "Serve para o teste causal?"], L, [4.4, 2.2, 2.2, 1.6, 3.4, 3.2], ["e", "d", "d", "d", "d", "e"])


def fiscal():
    a, b, c = "fase6/rdd_efeitos", "fase6/serra_efeitos", "fase6/serra_efeito_fixo"
    N = [("l_rec", "Receita corrente (%)"), ("l_propria", "Tributos próprios (%)"), ("l_transf_outras", "Outras transferências (%)"), ("l_desp", "Despesa total (%)"), ("l_admleg", "Administração e Legislativo (%)"), ("l_saude", "Saúde (%)"), ("l_educ", "Educação (%)"), ("l_pessoal", "Pessoal (%)"), ("l_invest", "Investimentos (%)"), ("pct_admleg", "Fatia de administração e Legislativo (p.p.)")]; L = []
    for v, n in N:
        k, d = (1, 2) if v.startswith("pct") else (100, 1)
        L.append([n, I(a, "efeito_corrigido", d=d, k=k, variavel=v, bloco="fiscal"), I(b, "efeito_10pct", d=d, k=k, variavel=v, principal=True, bloco="fiscal"), I(c, "efeito_10pct", d=d, k=k, variavel=v)])
    return tab(["Resultado, por habitante", "Salto no limite (FPM +15,3%)", "Dentes de serra (FPM +10%)", "Mesma cidade (FPM +10%)"], L, [5.3, 3.9, 3.9, 3.9])


def familia():
    t = "fase6/despesa_familia"; N = [("Versão auditada*", "Conjunto, 2014 a 2022"), ("Efeito fixo por cidade e período*", "Só dentro dos períodos"), ("Reta própria de cada cidade", "Com reta própria de cada cidade"), ("20 graus e reta própria", "Curva mais flexível e reta própria"), ("Só 2014 a 2018", "Só 2014 a 2018"), ("Só 2019 a 2022", "Só 2019 a 2022"), ("Coeficiente oficial do TCU", "Coeficiente oficial do TCU"), ("Sem 2022", "Sem 2022")]
    return tab(["Modelo", "Receita (%)", "Despesa (%)", "p da despesa, por Estado"], [[n, I(t, "efeito_10pct", variavel="l_rec", especificacao=e), I(t, "efeito_10pct", variavel="l_desp", especificacao=e), p(t, "p_sinais_por_estado", variavel="l_desp", especificacao=e)] for e, n in N], [6, 3.8, 3.8, 3.4])


def social():
    a, b = "fase6/rdd_efeitos", "fase6/serra_efeitos"; V_ = ["ips", "ips_restrito", "servicos", "serv_saude", "serv_educacao", "serv_urbano", "alfabetizacao_2022", "agua_rede_2022", "esgoto_2022", "lixo_coletado_2022", "mort_inf", "prenatal"]; L = []
    for v in V_:
        f = dict(variavel=v, bloco="social"); g = dict(f, principal=True)
        L.append([linha(a, **f).nome, I(a, "efeito_corrigido", d=2, **f), I(b, "efeito_10pct", d=2, **g), p(b, "p_valor", **g), p(b, "p_holm", **g), V(b, "menor_efeito_detectavel", 2, **g)])
    return tab(["Resultado", "Salto no limite", "Dentes de serra, FPM +10%", "p isolado", "p corrigido", "Efeito que seria visto"], L, [5.0, 3.5, 3.5, 1.5, 1.6, 1.9])


# ---------------------------------------------------------------- Fase VII
C7 = ["FPM de 2025*", "1. *", "1b. *", "1c. *", "2. *", "2b. *", "2c. *", "2d. *", "3a. *", "3b. *", "3c. *", "3d. *"]


def regras():
    t = "fase7/fpm_resumo"
    return tab(["Regra", "Ganham", "Perdem", "Muda de mãos (R$ bi)", "Perdem mais de 20% da receita", "FPM/hab. até 5 mil", "FPM/hab. no quinto mais pobre", "Não pagam administração e Câmara"],
               [[linha(t, cenario=c).cenario, V(t, "ganham", cenario=c), V(t, "perdem", cenario=c), V(t, "muda_de_maos_bi", 1, cenario=c), V(t, "perdem_mais_20pct_receita", cenario=c), V(t, "fpm_hab_ate5mil", cenario=c), V(t, "fpm_hab_mais_pobre", cenario=c), V(t, "nao_pagam_adm_e_camara", cenario=c)] for c in C7], [4.9, 1.4, 1.4, 1.5, 1.9, 1.8, 2.0, 2.1])


def por_faixa():
    t = "fase7/fpm_por_faixa"; C = ["1. *", "2. *", "2b. *", "2d. *", "3a. *", "3b. *"]
    return tab(["Faixa (habitantes)", "1. Igual por hab.", "2. Necessidades", "2b. Com todo o custo de escala", "2d. Menos capacidade", "3a. Faixas novas", "3b. Teto de 4 vezes"], [[f] + [S(t, "variacao_pct", cenario=c, faixa=f) + "%" for c in C] for f in F], [3.5, 2.1, 2.3, 2.6, 2.3, 2.0, 2.2])


def empate():
    t = "fase7/fpm_escala_de_empate"
    return tab(["Critério de divisão", "Até 5 mil, sem custo de escala", "Até 5 mil, com todo o custo medido", "Vezes o custo medido para empatar com hoje", "Quinto mais pobre, sem custo de escala"],
               [[r.criterio, S(t, "var_sem_escala_pct", criterio=r.criterio) + "%", S(t, "var_escala_inteira_pct", criterio=r.criterio) + "%", V(t, "vezes_o_custo_da_fase3_para_empatar", 2, criterio=r.criterio), S(t, "var_mais_pobre_sem_escala_pct", criterio=r.criterio) + "%"] for r in ler(t).itertuples()], [5.4, 2.8, 2.9, 3.1, 2.8])


def gradual():
    t = "fase7/gradual_trajetorias"; d = ler(t); d = d[(d.destino == "necessidades com metade da escala")]; L = []
    for c in d.caminho.unique():
        f = dict(destino="necessidades com metade da escala", caminho=c)
        L.append([cap(c), V(t, "distorcao_eliminada_pct", ano=10, **f), V(t, "distorcao_eliminada_pct", ano=20, **f), V(t, "fpm_hab_ate5mil", ano=10, **f), V(t, "maior_perda_no_ano_pct_receita", 1, ano=10, **f)])
    return tab(["Caminho", "Diferença eliminada em 10 anos (%)", "Em 20 anos (%)", "FPM/hab. até 5 mil no ano 10 (R$)", "Maior perda num ano (% da receita)"], L, [6, 2.9, 2.3, 2.9, 2.9])


def dobrar():
    t = "fase7/escala_elasticidades"; g = lambda f, r: V(t, "economia_ao_dobrar_pct", 1, funcao=f, porte="até 30,6 mil", com_receita=r)
    return tab(["Área", "Dobrando só a população (%)", "Dobrando população e receita (%)"], [[f, g(f, False), g(f, True)] for f in ("Câmara", "Administração", "Saúde", "Educação", "Demais áreas")], [6, 5.5, 5.5])


def compartilhar():
    t = "fase7/compartilhar_resumo"; J = lambda c, k: I(t, k + "_central", k + "_ic_inf", k + "_ic_sup", sinal=False, cenario=c)
    return tab(["Quem entra", "Cidades", "Grupos", "Contábil", "Com a mesma receita", "1º ano", "10º ano", "Transição, uma vez"], [[cap(c), V(t, "municipios", cenario=c), V(t, "grupos", cenario=c)] + [J(c, k) for k in ("contabil", "mesma_receita", "realizavel_ano1", "realizavel_ano10", "transicao_unica")] for c in ler(t).cenario], [3.6, 1.3, 1.3, 2.2, 2.2, 2.3, 2.1, 2.1])


def fusao():
    t = "fase7/fusao_metricas"; L = []
    for r in ler(t).itertuples():
        f = dict(medida=r.medida); tem = r.faixa90_inf == r.faixa90_inf
        L.append([cap(r.medida.strip()), r.suposicao, (I(t, "central", "faixa90_inf", "faixa90_sup", sinal=False, **f) if tem else V(t, "central", 1, **f)) + ", " + r.periodicidade, V(t, "pct_do_gasto_das_envolvidas", 1, **f)])
    return tab(["Conta", "O que supõe", "R$ bilhões", "% do gasto das envolvidas"], L, [4.6, 6.2, 4.0, 2.2], ["e", "e", "d", "d"])


def fusao_regras():
    t, m, q = "fase7/fusao_resumo", "fase7/fusao_por_funcao", "fase7/economias_quadro"; L = []
    for c in ler(t).cenario:
        k = "5. Fundir: " + c
        L.append([c, V(t, "extintos", cenario=c), V(t, "municipios_depois", cenario=c), V(q, "economia_contabil_bi", 1, simulacao=k), I(q, "realizavel_ano10_bi", "realizavel_min_bi", "realizavel_max_bi", sinal=False, simulacao=k), V(t, "fpm_perdido_bi", 1, cenario=c), V(q, "realizavel_pct_da_despesa_municipal", 2, simulacao=k)])
    return tab(["Regra de fusão", "Deixam de existir", "Restam", "Contábil (R$ bi)", "10º ano, serviços sem mudança (R$ bi)", "FPM que vai para outras (R$ bi)", "Cenário, % da despesa municipal"], L, [4.4, 1.9, 1.5, 1.9, 2.9, 2.3, 2.1])


def limiares():
    t = "fase7/fusao_limiares"
    return tab(["Pergunta", "Taxa", "Economia da Câmara", "Alta do gasto com serviços que zera a conta (%)"], [[r.metrica, "" if r.taxa != r.taxa else num(100 * r.taxa) + "%", r.camara, num(r.limiar_pct, 2)] for r in ler(t).itertuples()], [5, 2, 4.5, 5.5], ["e", "d", "e", "d"])


def emancipacao():
    t = "fase7/fusao_emancipacoes"
    return tab(["Área", "Efeito de virar município (%)", "Erro-padrão", "Distingue-se de zero?"], [[r.area, num(r.efeito_da_emancipacao_pct, 1, True), num(r.erro_padrao_pct, 1), "sim" if r.significativo_a_5pct else "não"] for r in ler(t).itertuples()], [6.5, 4.5, 2.8, 3.2])


def polos():
    t = "fase7/polos_resumo"
    return tab(["Regra de compensação", "Movimenta (R$ bi)", "Muda de mãos (R$ bi)", "Ganham", "Perdem", "Saldo por hab., até 5 mil (R$)", "Saldo por hab., quinto mais pobre (R$)"], [[r.cenario, num(r.movimentado_bi, 1), num(r.saldo_que_muda_de_maos_bi, 1), num(r.ganham), num(r.perdem), num(r.saldo_ate5mil_hab, 0, True), num(r.saldo_mais_pobre_hab, 0, True)] for r in ler(t).itertuples()], [5.8, 1.8, 1.9, 1.5, 1.5, 2.2, 2.3])


# ---------------------------------------------------------------- Sensibilidade consolidada
def ordem(t, c, d=0, k=1, **f):
    x = ler(t)
    for a, b in f.items(): x = x[x[a].isin(b)] if isinstance(b, list) else x[x[a] == b]
    return num(x[c].min() * k, d), num(x[c].max() * k, d)


def _sens():
    g = lambda *a, **k: "de {} a {}".format(*ordem(*a, **k)); cp, sc = "fase3/diferencial_modelos", "fase4/sih_custo_porte"
    yield "II", "FPM por habitante é muito desigual (Gini de " + V("fase2/p1_fpm_por_habitante_ano", "gini_hab", 3, ano=2025) + " em 2025)", "Cada ano isolado, de 2019 a 2025", "Gini " + g("fase2/p1_fpm_por_habitante_ano", "gini_hab", 3), "Resiste"
    yield "II", "Valor igual por habitante faz " + V("fase2/cenarios_resumo", "perdem", cenario="4. Valor*") + " cidades perderem", "População do Censo; manter os 10% das capitais", f"Perdem {V('fase2/cenarios_sensibilidade', 'perdem', cenario='S4 com*')} e {V('fase2/cenarios_sensibilidade', 'perdem', cenario='S4 mantendo*')}", "O sentido resiste; o tamanho muda"
    yield "II", "Parte fixa por cidade cobre de 23% a 30% do que as de até 5 mil recebem a mais", "Cidade típica ou os 10% mais enxutos", f"{V('fase2/p6_excesso_e_parte_fixa', 'fixo_p10_pct_do_excesso', grupo='até 5 mil')}% e {V('fase2/p6_excesso_e_parte_fixa', 'fixo_mediana_pct_do_excesso', grupo='até 5 mil')}%", "Resiste"
    yield "III", "10% mais gasto, IPS +" + V("fase3/reg_gasto", "coef", 2, 0.0953102, tabela="principal", resultado="ips", especificacao="4. + cond*") + " ponto", "Tirar os indicadores que já contêm gasto ou renda", S("fase3/reg_gasto", "coef", 2, 0.0953102, tabela="principal", resultado="ips_restrito", especificacao="4. + cond*") + " ponto, sem se distinguir de zero", "Não resiste"
    yield "III", "Cidades de até 5 mil gastam " + V(cp, "diferenca_pct", modelo="Principal") + "% a mais por habitante", "Sem resultados sociais; só Estado; sem previdência; com tributos próprios; Censo em todos os anos; só 2024 e 2025", f"de {num(min(X(cp, 'diferenca_pct', modelo='Sem os*'), ler('fase3/diferencial_base_populacional').diferenca_pct.min()))}% a {V(cp, 'diferenca_pct', modelo='+ log dos trib*')}%", "Resiste como associação; a causa não é identificada"
    yield "III", "O mesmo, com receita, FPM ou população no modelo", "Controles que repetem o gasto ou o tamanho", f"de {V(cp, 'diferenca_pct', modelo='+ log da rec*')}% a {V(cp, 'diferenca_pct', modelo='+ log do FPM*')}%", "Não é parcela explicada (seção 4.3)"
    yield "III", "Retorno decrescente nos serviços municipais", "Quatro grupos de porte; outros índices", "Mesmo sinal nos quatro portes, nenhum com p abaixo de 0,05; sem sinal no IPS", "Evidência moderada"
    yield "III", "Ordem das cidades no DEA", "Nove variantes de insumo, resultado, extremos e método", "Correlação com a principal " + g("fase3/dea_sensibilidade", "spearman_com_principal", 2), "Resiste dentro do DEA"
    yield "III", "Ordem das cidades entre métodos", "DEA de resultado contra SFA de resultado", "Correlação de " + V("fase3/concordancia_metodos", "spearman", 2, metodo_1="dea_produto", metodo_2="sfa_producao"), "Não resiste"
    yield "IV", "Descontar pacientes de fora leva os " + V(cp, "diferenca_pct", modelo="Principal") + "% a " + V(sc, "dif_pct", 1, despesa="internações reais, bruto, principal", faixa="até 5 mil") + "%", "Conta bruta e líquida, peso das internações, todos os hospitais, sem fluxos entre Estados, pares reais", "de {}% a {}%".format(*ordem(sc, "dif_pct", 1, faixa="até 5 mil", despesa=[x for x in ler(sc).despesa.unique() if x != "gasto"])), "Resiste"
    yield "IV", "Há " + V("fase4/sih_faixas", "polos", faixa="Brasil") + " polos de internação", "Pares estimados, seis versões, e pares reais", "412 em todas", "Resiste"
    yield "IV", "Saldo hospitalar de cada cidade", "Pares estimados contra pares reais", V("fase4/sih_validacao_matrizes", "saldo_bruto_sinal_trocado", matriz="corrigida*") + " cidades com sinal trocado na conta bruta", "Não usar para uma cidade isolada"
    yield "IV", "Polos gastam mais com hospital", "Polos das internações ou da pesquisa do IBGE", f"{S('fase4/sih_polos_gasto', 'dif', medida='Hospitais*', variavel='polo')} (não se distingue de zero) ou {S('fase4/polos_gasto', 'dif_reais_hab', medida='Hospitais*')} reais por morador", "Não resiste"
    yield "V", "Intervalo típico no IPS cobre " + V("fase5/resumo_confianca", "largura_mediana_pct", ranking="r1") + "% da lista", "Pesos variando 10%, 25% ou 50%", ", ".join(V("fase5/folga_dos_pesos", "largura_mediana_pct", folga_dos_pesos_pct=x) + "%" for x in (10, 25, 50)), "A largura é em parte escolha do estudo"
    s5 = ler("fase5/sensibilidade"); k1 = s5[s5.ranking == "r1"]
    yield "V", "As 20 primeiras do IPS", f"{len(k1)} mudanças de peso, de indicadores e de componentes", f"de {num(k1.top20_mantidos.min())} a {num(k1.top20_mantidos.max())} continuam entre as 20", "O grupo do alto resiste; a lista, não"
    yield "V", "Desempenho ajustado pelo dinheiro", "Somar condições sociais ao ajuste", "Correlação entre as versões cai para " + V("fase5/sensibilidade", "spearman", 2, ranking="r3", variante="+ população, renda*"), "Não resiste: é outra pergunta"
    fa = "fase6/despesa_familia"; niv = ler(fa); niv = niv[(niv.variavel == "l_desp") & niv.efeito_10pct.notna()]; rec = ler(fa)[ler(fa).variavel == "l_rec"]
    yield "VI", "10% mais FPM, receita " + S(fa, "efeito_10pct", 1, variavel="l_rec", especificacao="Versão*") + "%", f"{len(rec)} modelos de tempo, curva, amostra e erro-padrão", f"de {num(rec.efeito_10pct.min(), 1, True)}% a {num(rec.efeito_10pct.max(), 1, True)}%, todos com p abaixo de 0,05", "Resiste"
    yield "VI", "10% mais FPM, despesa " + S(fa, "efeito_10pct", 1, variavel="l_desp", especificacao="Versão*") + "%", "Os mesmos modelos", f"de {num(niv.efeito_10pct.min(), 1, True)}% a {num(niv.efeito_10pct.max(), 1, True)}%; só em 2019 a 2022 não se distingue de zero", "O sinal resiste; o tamanho, não"
    yield "VI", "Investimento sobe " + S("fase6/serra_efeito_fixo", "efeito_10pct", 1, 100, variavel="l_invest") + "%", "Só dentro dos períodos; com atrasos e reta própria", f"{S('fase6/despesa_entre_periodos', 'dentro', 1, corte=2019, variavel='l_invest')}% e {S('fase6/despesa_defasagens', 'soma', 1, variavel='l_invest', modelo='reta própria')}%, sem se distinguir de zero", "Não resiste"
    yield "VI", "Ganho no IPS não detectado", "Três limites a menos; curva da população; janelas; sorteio local", "Um caso com p abaixo de 0,05 (+0,35 ponto, sem três limites), sem correção para vários testes", "Resiste, com um indício isolado"
    yield "VI", "Ganho no Ideb não detectado", "16 recortes secundários", "5 com p abaixo de 0,05, todos positivos, sem correção", "Resiste no teste principal; fica a hipótese"
    so = "fase7/fpm_sorteio_pesos"
    yield "VII", "Até 5 mil perdem FPM com pesos de população, pobreza e necessidades", "8 mil sorteios de pesos, com e sem custo de escala", f"queda de {num(-X(so, 'var_ate5mil_max', custo_de_escala='de zero*'))}% a {num(-X(so, 'var_ate5mil_min', custo_de_escala='nenhum'))}%", "Resiste"
    yield "VII", "O mesmo, com território ou população rural", "Até 30% do fundo em cada critério", "queda de {} a {}%".format(num(-X("fase7/fpm_outros_criterios", "var_com_30pct_do_fundo", criterio="Área*", custo_de_escala="inteiro")), num(-X("fase7/fpm_outros_criterios", "var_com_10pct_do_fundo", criterio="População rural", custo_de_escala="nenhum"))), "Resiste"
    yield "VII", "Quinto mais pobre da população ganha com necessidades", "Pesos sorteados, com custo de escala", "Ganha em " + V(so, "mais_pobre_ganha_pct_sorteios", custo_de_escala="de zero*") + "% dos sorteios", "Depende do peso da pobreza"
    yield "VII", "Cidades que perdem mais de 20% da receita, no cenário 2", "Três medidas de receita", " / ".join(V("fase7/fpm_perdas_por_denominador", c, cenario="P2_necessidades") for c in ("receita_bruta", "receita_menos_retencao_do_fpm", "receita_media_2019_2025")), "A ordem de grandeza resiste"
    vp = ler("fase7/fusao_valor_presente")
    yield "VII", "Fusão até 5 mil rende " + V("fase7/fusao_metricas", "central", 1, medida="Realizável no 10º ano, serviços fixos") + " bilhões no 10º ano, com serviços parados", "Serviços 1% a 5% mais caros; Câmara depois de 4 anos; juros de 3% a 8%", f"Valor presente de 20 anos de {num(vp.valor_presente_3pct_bi.min(), 1)} a {num(vp.valor_presente_3pct_bi.max(), 1)} bilhões, a 3%", "Não resiste: o sinal muda"
    yield "VII", "Ritmo de saída de servidores (suposição de 2% a 5% ao ano)", "Taxa medida na Rais 2024 (" + V("novos_dados/rais_saidas", "taxa_pct", 1, conjunto="Administrativos, grupos até 5 mil*") + "%)", f"Cenário vai de {V('novos_dados/transicao_com_taxa_medida', 'com_camara_bi', 2, hipotese='Suposição*', ano=10)} para {V('novos_dados/transicao_com_taxa_medida', 'com_camara_bi', 2, hipotese='Taxa medida, adm*', ano=10)} bilhões", "Resiste"
    yield "VII", "Compensação aos polos pesa sobre as menores", "Oito outras formas de medir o uso", "Mesmo sinal do saldo em {}% ou mais das cidades".format(num(ler("fase7/polos_sensibilidade").mesmo_sinal_da_conta_principal_pct.min())), "Resiste"


SENS = []


def sensibilidade():
    SENS[:] = list(_sens())
    return tab(["Fase", "Conclusão testada", "O que foi variado", "O que aconteceu", "Resiste?"], [list(x) for x in SENS], [1.0, 4.9, 4.2, 4.2, 2.7], ["e"] * 5)


# ---------------------------------------------------------------- Hipóteses. Situação depois da auditoria.
HIP = [
 ("II", "Cidades muito pequenas são muito beneficiadas pelo FPM", "Sustentada", "{{V('fase2/p5_concentracao','fpm_sobre_populacao',1,faixa='até 5 mil')}} vezes a fatia delas na população", "Fato descritivo"),
 ("II", "O FPM maior das pequenas acompanha a pobreza", "Rejeitada", "A faixa mais pobre é a de 17 a 30,6 mil habitantes", "Fato descritivo"),
 ("II", "O custo fixo da máquina explica o FPM extra das pequenas", "Rejeitada", "Cobre de 23% a 30% do que recebem acima da média por morador", "Associação"),
 ("II", "Os degraus são a principal causa da diferença entre portes", "Rejeitada", "Tirá-los move 1,1% do fundo", "Simulação condicional"),
 ("II", "Valor igual por habitante favorece os mais pobres", "Rejeitada", "O quinto mais pobre perderia {{num(-100*(X('fase2/cenarios_resumo','fpm_pc_quinto_mais_pobre',cenario='4. Valor*')/X('fase2/cenarios_resumo','fpm_pc_quinto_mais_pobre',cenario='Atual*')-1))}}%", "Simulação condicional"),
 ("II", "Pequenas arrecadam pouco só por serem pequenas", "Rejeitada", "Até 10.188 habitantes, associação com o tamanho não detectada; com a base econômica, sim", "Associação"),
 ("III", "Municípios pequenos são menos eficientes", "Não identificada", "Gastam mais por morador; com o mesmo gasto não se detecta resultado menor, e o DEA de segunda etapa aponta o contrário", "Associação"),
 ("III", "Municípios grandes são mais eficientes", "Sem apoio", "O gasto por morador quase para de cair perto de 50 mil; com o mesmo gasto, o resultado não é maior", "Associação"),
 ("III", "Mais gasto por habitante traz IPS melhor", "Sem apoio", "No IPS publicado, a associação vem de dois indicadores de emprego", "Associação"),
 ("III", "Os retornos do gasto diminuem", "Sustentada em parte", "Só nos serviços municipais, com evidência moderada", "Associação"),
 ("III", "O IPS publicado serve direto para medir eficiência", "Rejeitada", "Dez indicadores se sobrepõem ao gasto ou aos controles", "Associação"),
 ("III", "DEA e SFA apontam os mesmos municípios", "Rejeitada", "Correlação de {{V('fase3/concordancia_metodos','spearman',2,metodo_1='dea_produto',metodo_2='sfa_producao')}}", "Associação"),
 ("III", "Cidades vizinhas são independentes", "Rejeitada", "Há dependência espacial nos resíduos", "Associação"),
 ("IV", "O gasto maior das pequenas vem de atenderem gente de fora", "Rejeitada", "Elas quase não atendem: têm 1 dos 412 polos", "Fato descritivo"),
 ("IV", "Descontar o uso regional reduz a diferença de gasto por porte", "Rejeitada", "Fica entre 87% e 89%", "Associação"),
 ("IV", "Os polos gastam mais com hospitais", "Incerta", "Depende de quem é chamado de polo", "Associação"),
 ("IV", "Os polos pagam pelos vizinhos com dinheiro próprio", "Não confirmada", "Na média, gastam menos recurso próprio em saúde; a comparação tem limites", "Associação"),
 ("IV", "Só capitais e cidades grandes são polos", "Rejeitada", "110 dos 412 polos têm até 50 mil habitantes", "Fato descritivo"),
 ("IV", "Cidades pequenas dependem das vizinhas em tudo", "Rejeitada", "No ensino básico, mais recebem do que enviam alunos", "Fato descritivo"),
 ("IV", "A dependência diminui com o porte", "Sustentada em parte", "Em saúde e ensino superior; no trabalho, não", "Fato descritivo"),
 ("IV", "A pesquisa do IBGE basta para estimar quem se interna fora", "Sustentada em parte", "Acerta o destino comum em 67% das cidades, não a quantidade", "Fato descritivo"),
 ("V", "O ranking do IPS mostra a ordem real das cidades", "Rejeitada", "Mostra faixas; 36% das cidades não têm nem o lado da lista definido", "Associação"),
 ("V", "As primeiras do IPS só estão lá porque têm mais dinheiro", "Rejeitada", "13 de 18 continuam entre as 20 com a capacidade descontada", "Associação"),
 ("V", "As primeiras do IPS vivem condições sociais melhores", "Compatível com os dados", "Só 2 de 18 continuam entre as 20 quando elas são descontadas", "Associação"),
 ("V", "Descontar o atendimento regional muda a ordem", "Rejeitada", "Troca típica de 31 posições; 50 nas que prestam serviços", "Associação"),
 ("V", "Cidades grandes têm desempenho melhor", "Sustentada em parte", "Só na nota bruta; com condições parecidas a vantagem some", "Associação"),
 ("V", "Cidades pequenas são mal colocadas", "Rejeitada", "23% das de até 5 mil estão no quinto superior, com posição instável", "Associação"),
 ("V", "A definição de capacidade fiscal não importa", "Rejeitada", "Sem as transferências, a correlação cai para 0,34", "Fato descritivo"),
 ("V", "É possível apontar as cidades mais eficientes", "Rejeitada", "96% ficam sem posição definida", "Associação"),
 ("VI", "Os limites do FPM permitem um teste causal", "Sustentada em parte", "Só com as estimativas de população de 2013 a 2021", "Causal, sob hipóteses"),
 ("VI", "O acúmulo de cidades no Censo 2022 é um caso isolado", "Rejeitada", "Aparece em 2007 e em 2010", "Fato descritivo"),
 ("VI", "Cidades dos dois lados do limite já eram diferentes", "Rejeitada", "Nas estimativas, nenhuma diferença resiste à correção; no Censo 2022 há sinais", "Causal, sob hipóteses"),
 ("VI", "O FPM extra é compensado por menos imposto próprio", "Sem apoio", "Queda não detectada, dentro da precisão dos dados", "Causal, sob hipóteses"),
 ("VI", "O FPM extra vai principalmente para administração e Legislativo", "Sem apoio", "A fatia varia {{I('fase6/serra_efeito_fixo','efeito_10pct',d=2,variavel='pct_admleg')}} ponto", "Causal provisório"),
 ("VI", "O FPM extra melhora os indicadores sociais", "Não detectada", "IPS {{I('fase6/serra_efeitos','efeito_10pct',d=2,variavel='ips',principal=True)}} ponto; não prova que o efeito seja zero", "Causal provisório"),
 ("VI", "O FPM extra melhora o Ideb da rede municipal", "Não detectada", "Anos iniciais {{I('novos_dados/ideb_fpm','efeito_10pct',d=3,etapa='iniciais',papel='principal')}} ponto", "Hipótese exploratória"),
 ("VI", "O gasto maior das minicidades vem do FPM extra, e não da falta de escala", "Não identificada", "Não há degrau abaixo de 10.188 habitantes", "Não identificado"),
 ("VII", "Pobreza, necessidades e custo de escala explicam o que as minicidades recebem", "Rejeitada", "Em nenhum dos 8 mil sorteios de pesos, nem com território e população rural", "Simulação condicional"),
 ("VII", "O custo fixo de administração e Câmara explica o que elas recebem", "Rejeitada", "Seria preciso uma parte igual por cidade de 3 a 5 vezes o custo fixo medido", "Simulação condicional"),
 ("VII", "Distribuir por necessidade ajuda os mais pobres", "Depende", "Acontece em {{V('fase7/fpm_sorteio_pesos','mais_pobre_ganha_pct_sorteios',custo_de_escala='de zero*')}}% dos sorteios", "Simulação condicional"),
 ("VII", "Só dá para corrigir tirando dinheiro de alguém", "Rejeitada", "Se o fundo crescer acima da inflação; leva anos ou décadas", "Simulação condicional"),
 ("VII", "Mudar a regra do FPM gera economia", "Rejeitada", "Só muda quem recebe", "Simulação condicional"),
 ("VII", "Fundir cidades pequenas economiza o que a curva de custo indica", "Sem apoio", "Com a receita somada, sobram perto de 8% da conta teórica; o valor real não está identificado", "Simulação condicional"),
 ("VII", "O FPM que as cidades fundidas perdem é economia", "Rejeitada", "Vai para outras cidades do mesmo Estado", "Simulação condicional"),
 ("VII", "Compartilhar estruturas rende tanto quanto fundir", "Incerta", "Valores próximos por real de administração, com suposições diferentes", "Simulação condicional"),
 ("VII", "Os polos precisam de compensação geral", "Sem apoio", "Na média não bancam os vizinhos; 84 casos merecem exame", "Simulação condicional"),
]
NEG = ("Rejeitada", "Sem apoio", "Não confirmada")


def hipoteses(fase=None, neg=None):
    L = [h for h in HIP if (neg is None or (h[2] in NEG) == neg)]
    return tab(["Fase", "Hipótese", "Situação", "O que os dados mostram", "Classe"], [[preencher(x, AMB) for x in h] for h in L], [1.1, 5.3, 2.4, 5.6, 2.6], ["e"] * 5)


def contar(*s): return num(sum(h[2] in s for h in HIP))


def gravar_csv(dest, preencher, amb):
    for nome, cab, L in (("analise_de_sensibilidade.csv", ["fase", "conclusao_testada", "o_que_foi_variado", "o_que_aconteceu", "resiste"], SENS), ("registro_de_hipoteses.csv", ["fase", "hipotese", "situacao", "o_que_os_dados_mostram", "classe_de_evidencia"], HIP)):
        with open(dest / nome, "w", newline="", encoding="utf-8-sig") as a:
            w = csv.writer(a); w.writerow(cab); w.writerows([[preencher(x, amb) for x in l] for l in L])
