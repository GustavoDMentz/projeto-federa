"""Relatório técnico da Fase V: o texto lê os números das tabelas em processed/fase5/."""
from __future__ import annotations
import json, shutil, subprocess
import numpy as np
import pandas as pd
from . import config, fase5_rankings as K
from .fase2_figuras import br
from .fase2_relatorio import md
from .fase3_modelos import FXN
from .fase5_dados import ler, OUT

DEST = config.ROOT / "relatorios" / "fase5"
d0, d1, d2 = (lambda v: br(v)), (lambda v: br(v, 1)), (lambda v: br(v, 2))
sg = lambda v, d=1: ("+" if round(v, d) > 0 else "") + br(v, d)
o = lambda v: "s/d" if pd.isna(v) else br(v) + "º"
iv = lambda a, b: "s/d" if pd.isna(a) else f"{br(a)}º a {br(b)}º"
CURTO = {"Mulheres Empregadas com Ensino Superior": "mulheres empregadas com ensino superior", "Empregados com Ensino Superior": "empregados com ensino superior", "Existência de Ações para Direitos de Minorias": "ações para direitos de minorias", "Acesso a Programas de Direitos Humanos": "programas de direitos humanos", "Violência Contra Mulheres": "violência notificada contra mulheres", "Violência Contra Negros": "violência notificada contra negros", "Violência Contra Indígenas": "violência notificada contra indígenas"}
nm = lambda s: CURTO.get(s, s.lower().replace("cadúnico", "CadÚnico").replace("ivcad", "IVCAD").replace("co₂e", "CO₂e").replace("ideb", "Ideb").replace("enem", "Enem").replace("4g/5g", "4G/5G").replace("ivcm", "IVCM"))


def ficha(f, t):
    """Texto de uma cidade do top 20, montado só com os números das tabelas."""
    x = t[t.cod_ibge == f.cod_ibge]; up = x[x.efeito == "puxa para cima"].head(3); dn = x[x.efeito == "puxa para baixo"].head(2); lst = lambda q: ", ".join(f"{nm(r.indicador)} ({sg(r.pontos)})" for r in q.itertuples())
    s = f"**{f.municipio}/{f.uf}** ({br(f.pop_censo2022)} habitantes; {o(f.r1_posicao)} no país, {o(f.r1_pos_uf)} no Estado)\n\n- **A nota:** sobe com {lst(up)}. Perde com {lst(dn)}.\n"
    if pd.isna(f.capacidade): return s + "- **Contas:** não tem declaração de prefeitura, então fica fora dos rankings 2 a 5 e da comparação com cidades parecidas.\n" + (f"- **Cuidado:** o acaso dos eventos raros sozinho a levaria de {iv(f.pos_inf_acaso, f.pos_sup_acaso)}.\n" if f.pop_censo2022 < 1e4 else f"- **Cuidado:** é Estado e município ao mesmo tempo, e sem os dez indicadores sobrepostos seria a {br(f.posicao_sem_sobreposicao)}ª.\n")
    s += f"- **Dinheiro:** R$ {br(f.capacidade)} por habitante ({o(f.r2_posicao)}). Descontado isso, fica em {o(f.r3_posicao)}; com o uso regional, em {o(f.r5_posicao)}.\n"
    s += f"- **Parecidas:** {sg(f.par_diferenca)} pontos em relação às 15 mais parecidas (IC de {d1(f.par_ic_inf)} a {d1(f.par_ic_sup)}). Gasta R$ {br(f.gasto)} por habitante; elas, R$ {br(f.par_gasto_parecidas)}.\n"; c = []
    if f.posicao_sem_sobreposicao > 100: c.append(f"sem os dez indicadores sobrepostos, cai para {o(f.posicao_sem_sobreposicao)}")
    if f.pos_sup_acaso > 100: c.append(f"o acaso dos eventos raros sozinho a levaria de {iv(f.pos_inf_acaso, f.pos_sup_acaso)}")
    if f.r3_posicao_com_condicoes > 300: c.append(f"diante das suas condições sociais, fica em {o(f.r3_posicao_com_condicoes)}")
    if f.par_comparacao_fraca: c.append("há poucas cidades de fato parecidas com ela")
    return s + (f"- **Cuidado:** {'; '.join(c)}.\n" if c else "")


def gerar():
    f = ler("fichas_top20"); T = f.iloc[:20]; F = f.set_index("cod_ibge"); al, pl, cu, po = (F.loc[c] for c in K.FOCO.values()); r = ler("resumo_confianca").set_index("ranking"); s = ler("sensibilidade"); g = lambda k, t: s[(s.ranking == k) & s.variante.str.contains(t, regex=False)].iloc[0]; por = ler("porte_nos_rankings").set_index(["ranking", "porte"]); osc = ler("oscilacao_por_porte").set_index("porte"); uf = ler("resumo_estados"); U = uf.set_index("uf"); cob = ler("cobertura"); org = ler("incerteza_ips_por_origem").set_index("ranking"); fol = ler("folga_dos_pesos"); par = ler("cidades_parecidas"); sem = ler("municipios_sem_ranking"); ind = ler("top20_indicadores"); du = ler("comparacao_direta_quatro_cidades"); chv = json.loads((OUT / "resultados_chave.json").read_text()); b = ler("base_rankings"); t1 = ler("ranking_1_nacional"); exc = ler("anos_fiscais_excluidos")
    c18 = T[T.r3_posicao.notna()]; n3, n5, nc, nr = int((c18.r3_posicao <= 20).sum()), int((c18.r5_posicao <= 20).sum()), int((c18.r3_posicao_com_condicoes <= 20).sum()), int((T.posicao_sem_sobreposicao <= 20).sum()); fora = t1[(t1.posicao < t1.pos_inf) | (t1.posicao > t1.pos_sup)]; med = lambda k: d0(r.largura_mediana_pct[k]); C = K.CLASSES; spt = (T.uf == "SP").sum()
    duel = lambda k, a, z: (lambda q: 100 * (q.prob_a_acima_de_b.iloc[0] if len(q) else 1 - du[(du.ranking == k) & (du.cidade_a == z) & (du.cidade_b == a)].prob_a_acima_de_b.iloc[0]))(du[(du.ranking == k) & (du.cidade_a == a) & (du.cidade_b == z)])
    A = T.assign(cid=T.municipio + "/" + T.uf, **{k: [iv(a, z) for a, z in zip(T[k + "_pos_inf"], T[k + "_pos_sup"])] for k in ("r1", "r2", "r3", "r5")}); full = pd.concat([A, f.iloc[20:].assign(cid="Porto Alegre/RS", **{k: [iv(po[k + "_pos_inf"], po[k + "_pos_sup"])] for k in ("r1", "r2", "r3", "r5")})])
    full["r3b"] = [iv(a, z) for a, z in zip(full.r3_pos_inf_com_condicoes, full.r3_pos_sup_com_condicoes)]; full["dea"] = [iv(a, z) for a, z in zip(full.r4_pos_inf_dea, full.r4_pos_sup_dea)]; full["sfa"] = [iv(a, z) for a, z in zip(full.r4_pos_inf_sfa, full.r4_pos_sup_sfa)]
    for k, q in (("p1", "r1_posicao"), ("p3", "r3_posicao"), ("p5", "r5_posicao"), ("p2", "r2_posicao"), ("p3b", "r3_posicao_com_condicoes"), ("prest", "posicao_sem_sobreposicao")): full[k] = [o(v) for v in full[q]]
    full["pt20"] = full.prob_top20 * 100; Q = pd.DataFrame([dict(n=t, m=r.municipios[k], w=r.largura_mediana_pct[k], q=r.permanencia_quinto_superior[k], a=r.loc[k, C[0]] / r.municipios[k] * 100, z=r.loc[k, C[2]] / r.municipios[k] * 100) for k, t in (("r1", "1. IPS original"), ("r2", "2. Capacidade fiscal"), ("r3", "3. Ajustado pela capacidade fiscal"), ("r3_condicoes", "3b. O mesmo, com condições sociais"), ("r4_dea", "4. Eficiência, DEA"), ("r4_sfa", "4. Eficiência, SFA"), ("r4", "4. Eficiência, os dois juntos"), ("r5", "5. Ajustado pelo uso regional"))])
    S1 = s[(s.ranking == "r1") & ~s.variante.str.startswith("sem o componente")]; sc = s[(s.ranking == "r1") & s.variante.str.startswith("sem o componente")]; cs = {"variante": "Variante", "spearman": "Correlação", "no_quinto_superior_nos_dois": "Seguem no quinto superior (%)", "top20_mantidos": "Das 20 primeiras, quantas ficam", "troca_mediana": "Troca típica de posições"}; fs = {"spearman": d2, "no_quinto_superior_nos_dois": d0, "troca_mediana": d0}
    pp = pd.DataFrame([dict(porte=x, **{k: por.pct_no_quinto_superior[k, x] for k in ("r1", "r2", "r3", "r3_condicoes", "dea")}, n1=por.no_top100["r1", x], osc=osc.oscilacao_pontos[x]) for x in FXN]); sit = par.situacao.value_counts(); mg = par.groupby("faixa").situacao.apply(lambda q: 100 * (q == "acima das parecidas").mean())
    ut = uf[uf.uf != "DF"].copy(); grande, peq = por.pct_no_quinto_superior["r1", FXN[-1]], por.pct_no_quinto_superior["r1", FXN[0]]; ml = 100 * (b.capacidade.notna().sum()) / len(b)
    ef = ler("efeito_uso_regional").set_index("grupo"); co = ler("top20_componentes").set_index("cod_ibge"); nc_ = [c for c in co if c not in ("municipio", "uf") and not c.endswith("_pos")]; df = (co.loc[4106902, nc_] - co.loc[4314902, nc_]).astype(float).sort_values(ascending=False).head(4); dif_poa = ", ".join(f"{nm(k)} ({d1(v)} pontos)" for k, v in df.items())
    txt = f"""---
title: "Projeto Federa, Fase V: rankings dos municípios"
subtitle: "Relatório técnico"
date: "28 de dezembro de 2026"
lang: pt-BR
---

# Resumo

**Dá para dizer com segurança quem está no alto e quem está embaixo, mas quase nunca a posição exata de uma cidade.** No IPS original, o intervalo de uma cidade típica cobre {med('r1')}% da lista, cerca de {br(round(r.largura_mediana_pct['r1'] / 100 * 5570, -2))} posições. As 20 primeiras estão todas no quinto superior com segurança, mas a ordem entre elas não se sustenta.

**O que acontece com as 20 primeiras do IPS:**

- **Descontando o dinheiro.** Das {len(c18)} que têm contas de prefeitura, {n3} continuam entre as 20 quando se compara cada uma com cidades de mesma capacidade fiscal.
- **Descontando o uso regional de serviços.** Continuam {n5}. Este ajuste quase não muda a ordem do país.
- **Descontando também as condições sociais.** Só {nc} continuam. A renda mediana por pessoa nessas 20 cidades é de R$ {br(T.renda_mediana_2022.median())}, contra R$ {br(T.renda_mediana_2022_pais.iloc[0])} no município mediano.
- **Trocando os indicadores.** Sem os dez indicadores que se sobrepõem a gasto e renda, só {nr} das 20 ficam. A escolha do que entra no índice pesa mais que o dinheiro.

**As quatro cidades pedidas:**

| Cidade | IPS original | Intervalo | Pelo dinheiro (3) | Pelo uso regional (5) | Com condições sociais (3b) |
|:--------------------|----------:|:------------------|----------:|----------:|----------:|
""" + "".join(f"| {x.municipio}/{x.uf} | {o(x.r1_posicao)} | {iv(x.r1_pos_inf, x.r1_pos_sup)} | {o(x.r3_posicao)} | {o(x.r5_posicao)} | {o(x.r3_posicao_com_condicoes)} |\n" for x in (cu, pl, al, po)) + f"""
**Porto Alegre não está entre as 20 primeiras.** É a {br(po.r1_posicao)}ª do país.

**Quanto confiar em cada ranking:** muito no de capacidade fiscal; nas faixas, e não na ordem, dos rankings 1, 3 e 5; quase nada no de eficiência técnica, em que {d0(100 * r.loc['r4', C[2]] / r.municipios['r4'])}% das cidades não têm posição definida.

Nenhuma posição mede a qualidade de uma gestão, e nada aqui é efeito causal.

# 1. Como ler

**Faixas no lugar de posições exatas.** Cada cidade tem uma posição estimada e um intervalo onde ela ficou em 95% das simulações. Do intervalo sai a faixa:

| Faixa | Quando |
|:--------------------------------|:------------------------------------------------|
| Quinto superior, com segurança | O intervalo inteiro está entre os 20% de cima |
| Acima do meio | O intervalo inteiro está na metade de cima |
| Sem posição definida | O intervalo atravessa o meio da lista |
| Abaixo do meio | O intervalo inteiro está na metade de baixo |
| Quinto inferior, com segurança | O intervalo inteiro está entre os 20% de baixo |

Duas cidades cujos intervalos se cruzam bastante devem ser lidas como empatadas. A segurança de 95% vale para cada cidade isolada, não para todas ao mesmo tempo.

**O que o intervalo do IPS representa.** O IPS é um índice publicado e não tem margem de erro oficial. O intervalo daqui junta duas fontes de dúvida:

1. **Acaso.** Homicídios, mortes no trânsito, suicídios, mortalidade, internações evitáveis, violência contra mulheres, gravidez na adolescência e resultados escolares são contagens. Em cidade pequena, uma morte a mais muda a taxa. Para cada um dos 17 indicadores, o risco de fundo foi estimado com os dados da cidade e de outras do mesmo Estado e porte, e uma nova contagem foi sorteada 1.000 vezes.
2. **Pesos.** O IPS dá o mesmo peso às três dimensões e aos componentes de cada uma. É uma escolha razoável, não a única. Em cada simulação, os pesos variam cerca de 25% para mais ou para menos.

**O que ele deixa de fora:** falha de registro (violência não notificada parece ausência de violência), erro nos cadastros, o preenchimento de valores ausentes feito pelo IPS [1], a nota do Enem e as pesquisas de nutrição em cidades com poucos participantes. Por isso o intervalo real é maior, sobretudo nas pequenas.

**A folga dos pesos é uma escolha deste estudo, e ela pesa.** Com 10% de variação, o intervalo típico cobre {d0(fol.largura_mediana_pct[0])}% da lista; com 25%, {d0(fol.largura_mediana_pct[1])}%; com 50%, {d0(fol.largura_mediana_pct[2])}%. As 20 primeiras continuam no quinto superior nos dois primeiros casos, e {int(fol.top20_no_quinto_superior_com_seguranca[2])} delas no terceiro.

# 2. Os cinco rankings

| Ranking | O que ordena |
|:----------------------------------|:------------------------------------------------------|
| 1. IPS original | A nota publicada em 2026 |
| 2. Capacidade fiscal por habitante | Tributos próprios + transferências correntes, menos o que vai para o Fundeb |
| 3. Desempenho ajustado pela capacidade fiscal | IPS menos o IPS típico de cidades com a mesma capacidade |
| 4. Eficiência técnica estimada | Média das posições no DEA e na SFA da Fase III |
| 5. Desempenho ajustado pelo uso regional | Igual ao 3, sem contar no polo o dinheiro gasto com pacientes de fora |

## 2.1 Quanto confiar

![Confiança por ranking](figuras/f3_confianca_por_ranking.png)

{md(Q, {"n": "Ranking", "m": "Cidades", "w": "Intervalo típico (% da lista)", "q": "Seguem no quinto superior ao simular (%)", "a": "Quinto superior com segurança (%)", "z": "Sem posição definida (%)"}, {"m": d0, "w": d0, "q": d0, "a": d0, "z": d0})}
**De onde vem a dúvida no IPS.** Só com o acaso, o intervalo típico cobre {d0(org.largura_mediana_pct['r1: só o acaso'])}% da lista. Só com os pesos, {d0(org.largura_mediana_pct['r1: só os pesos'])}%. No topo, os pesos contam mais nas cidades grandes, e o acaso nas pequenas.

**A posição publicada pode cair fora do intervalo.** Isso ocorre em {len(fora)} cidades, {int((fora.porte == FXN[0]).sum())} delas com até 5 mil habitantes. Fernando de Noronha é o caso mais visível: 5º no IPS, com intervalo de {iv(F.r1_pos_inf[2605459], F.r1_pos_sup[2605459])}. Parte da nota depende de não ter tido nenhum caso em cinco anos, e isso dificilmente se repetiria em tudo.

## 2.2 Capacidade fiscal: a definição importa

**Definição usada.** Impostos, taxas e contribuições de melhoria, mais transferências correntes da União e do Estado, menos a contribuição ao Fundeb. Valor por habitante, em reais de 2025, média de 2019 a 2025 sem 2023 (não há população oficial).

**Por que esta.** É o dinheiro com que a prefeitura de fato conta e não depende de modelo. Ficam fora água e esgoto cobrados por autarquia, aplicações financeiras e contribuições, porque existem em umas cidades e não em outras. A Fase II usou só a receita própria para medir capacidade; aqui ela aparece como alternativa.

{md(s[s.ranking == "r2"], cs, fs)}
- **Com transferências, as definições concordam.** Usar o que a cidade arrecadaria com esforço médio, em vez do que arrecada, quase não muda a ordem.
- **Só com tributos próprios, é outro ranking** (correlação de {d2(g('r2', 'só tributos próprios arrecadados').spearman)}). As pequenas somem do alto e as grandes aparecem: Curitiba vai de {o(cu.r2_posicao)} para {o(g('r2', 'só tributos próprios arrecadados').pos_curitiba)}, e Porto Alegre, de {o(po.r2_posicao)} para {o(g('r2', 'só tributos próprios arrecadados').pos_porto_alegre)}.
- **O potencial de arrecadação** foi estimado com PIB, renda, pobreza, urbanização, densidade e população (R² de {d2(chv['modelo_tributos']['r2'])}). A diferença entre o arrecadado e o potencial mistura esforço com bases que o modelo não vê, como turismo, e não deve ser lida como esforço.

**Alto não quer dizer rico.** {d0(por.pct_no_quinto_superior['r2', FXN[0]])}% das cidades de até 5 mil habitantes estão no quinto superior de capacidade por habitante, e nenhuma das de mais de 500 mil. É o efeito do FPM descrito na Fase II.

## 2.3 IPS original: sensibilidade

{md(S1, cs, fs)}
Tirando um componente de cada vez, de {int(sc.top20_mantidos.min())} a {int(sc.top20_mantidos.max())} das 20 primeiras continuam entre as 20.

**A mudança maior é retirar os dez indicadores sobrepostos.** Dois deles, os de emprego com ensino superior, contam servidores públicos e cidades com grandes empregadores. Outros medem se a prefeitura tem políticas de direitos humanos, não o resultado delas. Sem os dez, a primeira passa a ser Presidente Lucena. A tabela `ranking_1_nacional` traz as duas posições.

## 2.4 Desempenho ajustado pela capacidade fiscal

A curva compara cada cidade com o IPS típico de quem tem a mesma capacidade. A correlação com o IPS original é de {d2(g('r3', 'comparado ao IPS original').spearman)}, porque capacidade e IPS andam pouco juntos (correlação de {d2(b[['ips', 'capacidade']].corr(method='spearman').iloc[0, 1])}).

{md(s[(s.ranking == "r3")], cs, fs)}
- **O dinheiro muda pouco; o contexto muda muito.** Com renda, pobreza, idade, densidade, urbanização e as condições de 2010, a correlação cai para {d2(g('r3', '+ população, renda').spearman)}. Esta versão, chamada de 3b, está na mesma tabela.
- **Qual usar.** A 3 responde "o IPS é alto para o dinheiro que a cidade tem?". A 3b responde "o IPS é alto para o dinheiro e as condições da cidade?". A 3b é mais justa com cidades pobres, mas menos firme, e renda e pobreza de 2022 podem já refletir a ação do poder público.

## 2.5 Eficiência técnica

**Não deve ser usada para apontar cidades.** DEA e SFA discordam, como na Fase III, e a SFA separa quase ninguém. Nesta fase o DEA também passou a incluir o acaso dos indicadores: o intervalo típico cresceu para {med('r4_dea')}% da lista, contra 9% na Fase III, que só media a dúvida da fronteira.

{md(s[s.ranking == "r4"], cs, fs)}
## 2.6 Uso regional de serviços

**O que foi ajustado.** Da capacidade fiscal do polo sai a despesa hospitalar da prefeitura que atendeu gente de fora, estimada na Fase IV com as internações de 2024. **De quem usa o hospital do vizinho nada se cobra**, porque depender não é defeito. Em cada simulação, essa despesa varia de metade a uma vez e meia, já que a proporção de internações foi aplicada também a ambulatórios.

{md(s[s.ranking == "r5"], cs, fs)}
**O ajuste é pequeno.** Ele muda a posição de uma cidade típica em {d0(g('r5', 'comparado ao ranking 3').troca_mediana)} lugares; nas {br(ef.cidades['prestam serviços à região'])} que prestam serviços à região, em {d0(ef.troca_mediana['prestam serviços à região'])}, e {d0(ef.sobe_pct['prestam serviços à região'])}% delas sobem, que são as que atendem gente de fora em hospital pago pela prefeitura. Cobrar também de quem usa fora, ou incluir escolas e serviços urbanos, dá quase a mesma ordem. As razões: hospitais estaduais não passam pela prefeitura, e o IPS responde pouco ao dinheiro.

# 3. As 20 primeiras do IPS original

![Intervalos do top 20](figuras/f1_top20_intervalos.png)

**{spt} das 20 são de São Paulo.** Há cidades de 1.800 a 2,8 milhões de habitantes. {br(r.candidatos_top20['r1'])} cidades têm intervalo que chega às 20 primeiras, e {br(r.candidatos_ao_1o['r1'])} poderiam ser a primeira.

{md(full, {"cid": "Cidade", "p1": "IPS original", "r1": "Intervalo de 95%", "pt20": "Fica entre as 20 (%)", "prest": "Sem os 10 sobrepostos"}, {"pt20": lambda v: "menos de 1" if v < .5 else d0(v)})}
{md(full, {"cid": "Cidade", "p3": "Ajustado pela capacidade (3)", "r3": "Intervalo de 95%", "p5": "Pelo uso regional (5)", "r5": "Intervalo de 95%"}, {})}
{md(full, {"cid": "Cidade", "p2": "Capacidade fiscal", "p3b": "Com condições sociais (3b)", "r3b": "Intervalo de 95%"}, {})}
{md(full, {"cid": "Cidade", "dea": "Eficiência, DEA (95%)", "sfa": "Eficiência, SFA (95%)"}, {})}
![Top 20 por critério](figuras/f2_top20_por_criterio.png)

## 3.1 As quatro cidades pedidas

**Conferência do nome.** Há três municípios chamados Alto Alegre: no RS (código 4300554, {o(al.r1_posicao)}), em SP (3501103, {o(t1.set_index('cod_ibge').posicao[3501103])}) e em RR (1400050, {o(t1.set_index('cod_ibge').posicao[1400050])}). O do topo é o gaúcho.

**Curitiba/PR.** É a posição mais resistente das quatro ao dinheiro e ao uso regional: {o(cu.r3_posicao)} e {o(cu.r5_posicao)}. Com receita por habitante perto da mediana do país, tem um dos IPS mais altos. Mas as suas condições sociais são muito melhores que a média; diante delas, fica em {o(cu.r3_posicao_com_condicoes)} (de {iv(cu.r3_pos_inf_com_condicoes, cu.r3_pos_sup_com_condicoes)}). Sem os indicadores sobrepostos, cai para {o(cu.posicao_sem_sobreposicao)}. Contra as 15 mais parecidas, faz {sg(cu.par_diferenca)} pontos (IC de {d1(cu.par_ic_inf)} a {d1(cu.par_ic_sup)}).

**Porto Alegre/RS.** É a {br(po.r1_posicao)}ª no IPS e a {br(po.pos_no_porte)}ª entre as {br(po.cidades_do_porte)} de mais de 500 mil habitantes. A capacidade fiscal é quase igual à de Curitiba (R$ {br(po.capacidade)} e R$ {br(cu.capacidade)} por habitante), mas {d1(cu.ips - po.ips)} pontos a menos de IPS. Curitiba ficou acima em praticamente todas as simulações. As maiores distâncias para Curitiba estão em {dif_poa}. O ajuste regional a ajuda um pouco, de {o(po.r3_posicao)} para {o(po.r5_posicao)}, porque {d0(po.pct_de_fora)}% das internações na cidade são de gente de fora. Diante das suas condições sociais, fica em {o(po.r3_posicao_com_condicoes)}, e contra as mais parecidas a diferença não é clara ({sg(po.par_diferenca)} ponto, IC de {d1(po.par_ic_inf)} a {d1(po.par_ic_sup)}).

**Presidente Lucena/RS.** Tem {br(pl.pop_censo2022)} habitantes. É a primeira do país sem os indicadores sobrepostos, então a nota não depende deles. O ponto fraco é o tamanho: só o acaso a levaria de {iv(pl.pos_inf_acaso, pl.pos_sup_acaso)}. Com capacidade fiscal alta ({o(pl.r2_posicao)}), desce para {o(pl.r3_posicao)} no ajuste.

**Alto Alegre/RS.** É a posição menos firme das 20. Com {br(al.pop_censo2022)} habitantes, não teve nenhum homicídio nem violência notificada contra mulheres ou negros nos dados do IPS, e os cinco indicadores de violência somam {d1(al.pontos_violencia)} pontos a mais que no município mediano. Se o acaso fosse outro, ficaria de {iv(al.pos_inf_acaso, al.pos_sup_acaso)}; com os pesos também, de {iv(al.r1_pos_inf, al.r1_pos_sup)}. Só continua entre as 20 em {d0(100 * al.prob_top20)}% das simulações. Zero violência notificada também pode ser falta de registro. Ainda assim, está {d1(al.par_diferenca)} pontos acima das cidades parecidas (IC de {d1(al.par_ic_inf)} a {d1(al.par_ic_sup)}).

**Em comparação direta no IPS:** Presidente Lucena fica acima de Porto Alegre em {d0(duel('r1', 'Presidente Lucena', 'Porto Alegre'))}% das simulações, Alto Alegre em {d0(duel('r1', 'Alto Alegre', 'Porto Alegre'))}%, e Curitiba fica acima de Presidente Lucena em {d0(duel('r1', 'Curitiba', 'Presidente Lucena'))}%.

## 3.2 Uma a uma

Entre parênteses, quantos pontos de IPS cada indicador soma ou tira em relação ao município mediano do país.

{chr(10).join(ficha(x, ind) for x in T.itertuples())}
**Um padrão comum.** Em {int(ind[(ind.efeito == 'puxa para cima') & ind.indicador.isin(['Mulheres Empregadas com Ensino Superior', 'Empregados com Ensino Superior']) & (ind.cod_ibge != 4314902)].cod_ibge.nunique())} das 20, emprego com ensino superior está entre os quatro indicadores que mais somam pontos. Nas grandes, famílias em situação de rua são a maior perda.

# 4. Porte e cidades parecidas

## 4.1 Por porte

![Porte](figuras/f4_porte.png)

{md(pp, {"porte": "Habitantes", "r1": "IPS (%)", "r2": "Recursos (%)", "r3": "Ajuste 3 (%)", "r3_condicoes": "Ajuste 3b (%)", "dea": "DEA (%)"}, {k: d0 for k in ("r1", "r2", "r3", "r3_condicoes", "dea")})}
Parte das cidades de cada porte no quinto superior. O esperado, se o porte não importasse, seria 20%. Recursos é o ranking 2.

- **As grandes lideram o IPS:** {d0(grande)}% das de mais de 500 mil estão no quinto superior, contra {d0(peq)}% das de até 5 mil. Quem fica pior são as de 10 a 20 mil.
- **Diante de condições parecidas, o porte quase não separa.** Todas as faixas ficam entre {d0(pp.r3_condicoes.min())}% e {d0(pp.r3_condicoes.max())}%.
- **Cidade pequena aparece mais nos extremos porque oscila mais.** O acaso move a nota de uma cidade de até 5 mil habitantes em {d2(osc.oscilacao_pontos[FXN[0]])} ponto; na de mais de 500 mil, em {d2(osc.oscilacao_pontos[FXN[-1]])}. {d0(osc.sem_homicidio_em_5_anos_pct[FXN[0]])}% das menores têm zero nos três indicadores de homicídio do IPS.

## 4.2 Com cidades estruturalmente semelhantes

Para {br(len(par))} cidades foram escolhidas as 15 mais parecidas em população, densidade, urbanização, renda, pobreza, idade, PIB por habitante, alfabetização de 2010 e capacidade fiscal. O IPS não entra na escolha.

- **{br(sit['acima das parecidas'])} cidades ({d0(100 * sit['acima das parecidas'] / len(par))}%) estão acima das parecidas**, {br(sit['abaixo das parecidas'])} ({d0(100 * sit['abaixo das parecidas'] / len(par))}%) abaixo, e {br(sit['sem diferença clara'])} sem diferença clara.
- **As 18 primeiras do IPS com contas estão todas acima das suas parecidas.** A vantagem vai de {sg(c18.par_diferenca.min())} pontos ({c18.sort_values('par_diferenca').municipio.iloc[0]}) a {sg(c18.par_diferenca.max())} ({c18.sort_values('par_diferenca').municipio.iloc[-1]}). Parte disso é esperada: quem é escolhido por ter nota alta tende a superar os parecidos.
- **Limite.** Curitiba, Porto Alegre e Nova Lima têm poucas equivalentes; a coluna `comparacao_fraca` marca esses casos.

A tabela `cidades_parecidas` traz a lista de cada cidade.

# 5. Estados

![Mapa](figuras/f5_mapa.png)

- **São Paulo domina o topo do IPS:** {d0(U.r1_no_quinto_superior_pct['SP'])}% das suas cidades estão no quinto superior do país. Com as condições sociais descontadas, {d0(U.r3_condicoes_no_quinto_superior_pct['SP'])}%.
- **O Rio Grande do Sul cai** de {d0(U.r1_no_quinto_superior_pct['RS'])}% para {d0(U.r3_condicoes_no_quinto_superior_pct['RS'])}%. **O Ceará sobe** de {d0(U.r1_no_quinto_superior_pct['CE'])}% para {d0(U.r3_condicoes_no_quinto_superior_pct['CE'])}%.
- **Dentro de cada Estado a dúvida é parecida:** de {d0(ut.com_posicao_definida_pct.min())}% a {d0(ut.com_posicao_definida_pct.max())}% das cidades têm posição definida.

{md(ut.assign(uf=ut.uf + ": " + ut.primeira_no_ips), {"uf": "Estado e primeira no IPS", "municipios": "Cidades", "candidatas_a_primeira": "Podem ser a primeira", "com_posicao_definida_pct": "Posição definida (%)", "r1_no_quinto_superior_pct": "No alto, IPS (%)", "r3_condicoes_no_quinto_superior_pct": "No alto, 3b (%)"}, {"candidatas_a_primeira": d0, "com_posicao_definida_pct": d0, "r1_no_quinto_superior_pct": d0, "r3_condicoes_no_quinto_superior_pct": d0})}
"No alto" é estar no quinto superior do país. Os rankings estaduais usam as mesmas notas e simulações do nacional. Brasília não tem ranking estadual, porque é a única cidade do DF. Em Roraima (15 cidades), Amapá (16) e Acre (22), um quinto são três ou quatro cidades, então a faixa muda com pouco.

# 6. Cobertura

{md(cob, {"nome": "Ranking", "municipios": "Cidades", "cobertura_pct": "Cobertura (%)", "populacao_pct": "População coberta (%)"}, {"municipios": d0, "cobertura_pct": d2, "populacao_pct": d1})}
**Quem ficou fora.** Boa Esperança do Norte/MT não tem nota no IPS. Brasília e Fernando de Noronha não têm contas de prefeitura e ficam fora dos rankings 2 a 5, embora estejam entre as 20 primeiras do IPS. Cinco cidades instaladas depois do Censo 2010 ficam fora do ranking 4 e da versão 3b. A lista com os motivos está em `municipios_sem_ranking`. Nada foi preenchido.

**Declarações fora do padrão.** Além das 91 excluídas na Fase II, {len(exc)} anos de {exc.cod_ibge.nunique()} cidades foram ignorados, porque a capacidade daquele ano era menor que 1/3 ou maior que 3 vezes a mediana da própria cidade (`anos_fiscais_excluidos`).

# 7. Hipóteses

| Hipótese | Resultado |
|:--------------------------------------------|:------------------------------------------------|
| O ranking do IPS mostra a ordem real das cidades | **Rejeitada.** Mostra faixas; {d0(100 * r.loc['r1', C[2]] / 5570)}% não têm nem o lado da lista definido |
| As primeiras do IPS só estão lá porque têm mais dinheiro | **Rejeitada.** {n3} de {len(c18)} continuam entre as 20 com a capacidade fiscal descontada |
| As primeiras do IPS estão lá porque vivem condições sociais melhores | **Compatível com os dados, em boa parte.** Só {nc} de {len(c18)} continuam entre as 20; {int((c18.r3_posicao_com_condicoes <= .2 * r.municipios['r3_condicoes']).sum())} das {len(c18)} seguem no quinto superior pela posição estimada |
| Descontar o atendimento regional muda a ordem | **Rejeitada** na despesa municipal: correlação de {d2(g('r5', 'comparado ao ranking 3').spearman)}, e nas cidades que prestam serviços à região a troca típica é de {d0(ef.troca_mediana['prestam serviços à região'])} posições |
| Cidades grandes têm desempenho melhor | **Só na nota bruta.** Com condições parecidas, a vantagem some |
| Cidades pequenas são mal colocadas | **Rejeitada:** {d0(peq)}% das de até 5 mil estão no quinto superior do IPS, mas com posição instável |
| A definição de capacidade fiscal não importa | **Rejeitada** se as transferências saem; sustentada entre as definições que as incluem |
| É possível apontar as cidades mais eficientes | **Rejeitada** com estes dados e métodos |

# 8. Limitações

- **Resíduo não é gestão.** Os rankings 3 e 5 medem a distância até o típico. Nela entram história, localização, ação do Estado e da União, erro de medida e acaso.
- **O acaso foi tratado indicador por indicador.** Homicídios de jovens e de mulheres fazem parte do total de homicídios, mas foram sorteados separadamente. As contagens foram refeitas a partir das taxas e da população, supondo médias de cinco anos, o que os dados confirmam nos homicídios; nos outros indicadores é a regra geral do IPS [1].
- **O risco de fundo puxa cada cidade para o padrão do seu Estado e porte.** Uma cidade pequena de fato excepcional pode ficar com intervalo mais pessimista do que merece.
- **Violência notificada.** Zero caso pode ser ausência de violência ou de registro. O IPS premia os dois.
- **Dois componentes do IPS não são refeitos por inteiro** (Fase III). As simulações somam a variação à nota publicada, em vez de recalcular tudo.
- **Posições do IPS com empate.** O site publica duas casas decimais e desempata com as demais, que não são públicas. Aqui, notas iguais têm a mesma posição.
- **Um IPS só.** Edições de 2024 e 2025 não são estritamente comparáveis, então não há como observar se a posição se repete de um ano para o outro.
- **Capacidade fiscal não desconta custo.** Prestar o mesmo serviço custa mais em cidade pequena ou espalhada (Fase III). A versão 3b considera isso só em parte.
- **Uso regional incompleto.** Hospitais estaduais e federais e consórcios não entram, e as internações são de um ano.
- **Fernando de Noronha** é um distrito de Pernambuco. O IPS o trata como município.

# 9. Próximo passo

A **Fase VI** pode testar o que os rankings não respondem: se o dinheiro extra do FPM melhora resultados ou aumenta a máquina. Ela começa pelo achado da Fase II, o acúmulo de cidades logo acima dos limites de população no Censo 2022, que pode impedir a análise causal. Os rankings 3 e 5 não devem entrar nela como resultado, porque já descontam a receita.

# Referências

1. Instituto IPS Brasil. [IPS Brasil 2026, relatório metodológico](https://ipsbrasil.org.br/relatorios/download/IPSBrasil2026_RMETODOLOGICO_PT_DIGITAL.pdf).
2. Goldstein, H.; Spiegelhalter, D. J. League tables and their limitations: statistical issues in comparisons of institutional performance. Journal of the Royal Statistical Society, Series A, 1996.
3. OCDE e Centro Comum de Pesquisa da Comissão Europeia. Handbook on constructing composite indicators, 2008.
4. Tesouro Nacional, SICONFI, Declaração de Contas Anuais 2019 a 2025. IBGE, Censos 2010 e 2022 e PIB dos Municípios. Ministério da Saúde, SIH/SUS 2024.

As referências 2 e 3 tratam dos métodos usados e são citadas pelos dados bibliográficos; os textos não foram consultados nesta fase. Nenhuma fonte nova foi baixada: hashes e datas de acesso estão em `manifest/manifest.jsonl`. Como reproduzir: `python3 -I code/run_phase5.py`.
"""
    DEST.mkdir(parents=True, exist_ok=True); p = DEST / "relatorio_tecnico_fase5.md"; p.write_text(txt, encoding="utf-8")
    if shutil.which("pandoc"): subprocess.run(["pandoc", str(p), "-o", str(DEST / "relatorio_tecnico_fase5.docx"), "--resource-path", str(DEST)], check=True)
