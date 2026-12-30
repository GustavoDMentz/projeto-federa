"""Relatório técnico da Fase IV: o texto lê os números das tabelas em processed/fase4/."""
from __future__ import annotations
import shutil, subprocess
import numpy as np
import pandas as pd
from . import config
from .fase2_figuras import br
from .fase2_relatorio import md
from .fase3_modelos import FXN
from .fase4_dados import ler
from .fase4_figuras import CEN, CSIH

DEST = config.ROOT / "relatorios" / "fase4"


def gerar():
    d0, d1, d2 = (lambda v: br(v).replace("-0", "0") if round(v) == 0 else br(v)), (lambda v: br(v, 1)), (lambda v: br(v, 2)); p5, ref = FXN[0], "20 a 50 mil"; sg = lambda v, d=0: ("+" if round(v, d) > 0 else "") + br(v, d)
    b, dep, sal = ler("base_regional"), ler("dependencia_saude"), ler("saldos_servicos"); r = ler("resumo_faixas").set_index("faixa"); BR = r.loc["Brasil"]; c = ler("custo_porte_ajustado"); C = c[c.faixa == p5].set_index("despesa"); med = c[c.despesa == "gasto"].set_index("faixa").mediana
    t = ler("conferencia_realocacao").set_index("cenario"); con = ler("concentracao_destinos").set_index("servico"); pg = ler("polos_gasto").set_index("medida"); sp = ler("sens_definicao_polo"); v = ler("validacao_fontes").set_index("medida").valor; su = ler("suposicao_fracao_fora"); M = ler("custo_ajustado_municipios").set_index("cod_ibge")
    pol = dep[dep.papel_saude == "polo regional"].sort_values("atracao_alta", ascending=False); g = lambda m: next(v[k] for k in v.index if m in k); iv = lambda q, d=0: f"{br(q.ic_inf, d)} a {br(q.ic_sup, d)}"; adj = [k for k in CEN if k != "gasto"]; lo, hi = C.dif_pct[C.index != "gasto"].min(), C.dif_pct[C.index != "gasto"].max(); peq = b.cod_ibge[b.pop_censo2022 <= 5000]
    fora = (M["ajustado: saúde, bruto, central"] - M.gasto).reindex(peq).median(); est = b[["est_basica_2022", "est_media_2022", "est_superior_2022"]].sum(); ef = b[["est_basica_fora_2022", "est_media_fora_2022", "est_superior_fora_2022"]].sum()
    s = sal.copy(); s["sal_t"], s["sal_s"] = s.trabalho_diario_entra - s.trabalho_diario_sai, s.estudo_superior_entra - s.estudo_superior_sai; nome = lambda q: ", ".join(q.municipio + "/" + q.uf); top = lambda k, a: s.dropna(subset=[k]).sort_values(k, ascending=a).head(5)
    tp = pol.head(15).assign(cid=lambda q: q.municipio + "/" + q.uf, at=lambda q: q.atracao_alta / 1e6); q = r.reset_index(); pp = pol[pol.pop_censo2022 <= 50000]
    eb = sal[(sal.pop_censo2022 <= 5000)].papel_ensino_basico.value_counts(normalize=True) * 100; ge = sal.papel_geral.value_counts()
    F, m, cp, tq, ps, gs, ap = (ler(f"sih_{x}") for x in ("faixas", "municipios", "custo_porte", "conferencia_realocacao", "polos_gasto", "gestor", "confronto_estimativa")); ap, cf = ler("apac_resumo").set_index("servico"), ap.set_index("medida").valor; F = F.set_index("faixa"); FB = F.loc["Brasil"]; cs = ler("sih_conferencia").set_index("medida").valor
    R5 = cp[cp.faixa == p5].set_index("despesa"); ra = [k for k in CSIH if k != "gasto"]; l2, h2 = R5.dif_pct[ra].min(), R5.dif_pct[ra].max(); tq = tq.set_index(["conta", "cenario"]).realocada_bi; ps = ps.set_index(["medida", "variavel"]); po = m[m.papel_internacoes == "polo"].sort_values("recebe_de_fora", ascending=False); rec = m.recebe_de_fora.sum(); n50 = int(cs["cidades para metade das internações de fora"])
    gc = gs[gs.corte == "gestor do contrato"].set_index("grupo"); dh = gs[gs.corte == "dono do hospital"].set_index("grupo").pct_de_todas; es = lambda k: float(dh[[i for i in dh.index if k in i]].sum()); pq = m[m.pop_censo2022 <= 5000]; aj = ler("sih_custo_ajustado_municipios").set_index("cod_ibge"); fora2 = (aj["internações reais, bruto, principal"] - aj.gasto).reindex(pq.cod_ibge).median(); cus = ler("sih_custo_nao_residentes")
    tp2 = po.head(15).assign(cid=lambda q: q.municipio + "/" + q.uf, mil=lambda q: q.recebe_de_fora / 1e3, cap=lambda q: q.pct_de_fora); pq50 = po[po.pop_censo2022 <= 50000]; hp = ps.loc[("Hospitais e ambulatórios", "polo")]; rp = ps.loc[("Repasses do SUS para especializada e do Estado", "polo")]; sr = ps.loc[("Saúde sem esses repasses", "polo")]; mun_h = es("Administração Pública Municipal")
    pr = ler("sih_papel_regional"); pv = pr.pivot_table(index="faixa4", columns="papel_regional", values="cod_ibge", aggfunc="count", observed=False).reindex(FXN).fillna(0).reset_index(); pv["total"] = pv.iloc[:, 1:].sum(axis=1); pc = pr.papel_regional.value_counts(); ed = ps.loc[("Educação (comparação)", "polo")]; gd = m[(m.papel_internacoes != "polo")].sort_values("recebe_de_fora", ascending=False).head(3)
    vm, vt, mu_ = ler("sih_validacao_matrizes").set_index("matriz"), ler("sih_validacao_totais").set_index("medida").valor, ler("sih_mudancas_municipios"); vr = vm.loc["corrigida (principal)"]
    tab_val = "| Matriz | No par certo (%) | Alta complexidade no par certo (%) | Principal destino certo (%) | Entre Estados certo (%) | Erro no saldo bruto (R$ mi) | Saldo com sinal errado (cidades) |\n|:---|---:|---:|---:|---:|---:|---:|\n" + "".join(f"| {n[0].upper() + n[1:]} | {d0(x.no_lugar_certo_pct)} | {d0(x.alta_no_lugar_certo_pct)} | {d0(x.principal_destino_certo_pct)} | {d0(x.entre_estados_certo_pct)} | {br(round(x.saldo_bruto_erro_total_mi))} | {br(int(x.saldo_bruto_sinal_trocado))} |\n" for n, x in vm.iterrows() if n != "pares reais")
    txt = f"""---
title: "Projeto Federa, Fase IV: dependência regional de serviços"
subtitle: "Relatório técnico"
date: "28 de dezembro de 2026"
lang: pt-BR
---

# Resumo

**Em 2024, {d0(FB.pct_fora)}% das internações pagas pelo SUS aconteceram fora da cidade do paciente, e isso não explica o gasto maior das cidades pequenas.**

- **Quem depende.** Nas cidades de até 5 mil habitantes, {d0(F.pct_fora[p5])}% das internações dos moradores são em outra cidade. Em {br(FB.dependentes)} das {br(FB.municipios)} cidades do país, 80% ou mais.
- **Quem atende.** {len(po)} polos recebem {d0(100 * po.recebe_de_fora.sum() / rec)}% das internações de gente de fora. Metade delas vai para {n50} cidades.
- **O custo por porte.** A Fase III achou que as cidades de até 5 mil habitantes gastam {d0(R5.dif_pct['gasto'])}% a mais por habitante que as de 20 a 50 mil. Com as internações reais, quando cada cidade paga pelo que os seus moradores usam fora, a diferença fica entre {d0(l2)}% e {d0(h2)}%.
- **Quem gere o hospital.** {d0(gc.pct_dos_de_fora['estadual'])}% das internações de gente de fora são em contratos geridos pelo Estado, e só {d0(mun_h)}% de todas as internações são em hospitais das prefeituras.

**O que mudou.** A primeira versão desta fase supunha que parcela dos moradores se interna fora, a partir de uma pesquisa do IBGE de 2018. Agora essa parcela vem das internações registradas no SIH/SUS em 2024. A seção 2 mostra onde a estimativa errou.

Tudo aqui é descrição ou associação. Nenhum número é efeito causal.

# 1. Dados

Cada fonte tem o seu ano. Eles não foram misturados numa mesma matriz.

| O que mede | Fonte | Ano | Limite principal |
|:------------------------|:--------------------|:------|:------------------------------------------|
| De onde para onde se interna pelo SUS | Ministério da Saúde, SIH/SUS (TabNet) | 2024 | Só SUS; par de cidades de Estados diferentes não é publicado |
| Alta complexidade sem internação (APAC) | Ministério da Saúde, SIA/SUS (TabNet) | 2024 | Só o valor por cidade de quem mora e de quem atende, sem o par |
| Leitos do SUS por dono do hospital | Ministério da Saúde, CNES (TabNet) | dez/2024 | Cadastro informado pelos gestores |
| Para onde se vai em saúde e ensino superior | IBGE, REGIC | 2018 | Respostas de três informantes por cidade; público e particular juntos |
| Se a cidade faz parto hospitalar pelo SUS e envia internações | IBGE, MUNIC | 2021 (e 2018) | Resposta da prefeitura |
| De onde para onde se trabalha e estuda | IBGE, Censo, microdados da amostra | 2010 | Antigo; é o último com destino aberto ao público |
| Quantos trabalham e estudam fora | IBGE, Censo (SIDRA 10324 e 10329) | 2022 | Não diz o destino |
| Despesas e repasses das prefeituras | Tesouro, DCA | 2019 a 2025, sem 2023 | Só o que passa pela prefeitura |

**Censo 2022.** Os microdados abertos só informam o Estado. Os que trazem áreas menores exigem conta Gov.br e assinatura de termo de responsabilidade [1].

**Internações.** O TabNet só entrega tabelas somadas, então nenhum registro de paciente foi baixado. Ele não oferece a tabela pronta de cidade de residência por cidade do hospital. Ela foi montada em duas etapas: primeiro se descobriu a cidade de cada hospital, depois se pediu, para cada cidade com hospital, a residência dos pacientes. Foram {d2(cs['internações publicadas para residentes de cidades brasileiras'] / 1e6)} milhões de internações, em {br(cs['cidades com hospital do SUS'])} cidades com internação pelo SUS. O total e o número de cada cidade do hospital são iguais aos publicados.

**Entre Estados.** {d1(FB.pct_outro_estado)}% das internações foram em outro Estado. O TabNet informa quantas saíram de cada cidade e quantas chegaram a cada cidade, mas não o par. O par foi **estimado** pela proximidade e pelas citações da REGIC, em separado para média e alta complexidade. **Correção depois da auditoria (C06):** a versão anterior dizia respeitar os dois totais, mas perdia 5.395 internações no destino e errava a complexidade. Agora os totais fecham em todas as cidades (`sih_margens`). A matriz publicada não traz esse par: mostra só o total de saídas.

**Fechar os totais não prova que os pares estejam certos.** Os arquivos reduzidos do SIH trazem o par real, e foram somados só para esta conferência:

{tab_val}
- **A estimativa acerta o tamanho e erra o endereço.** Só {d0(vr.no_lugar_certo_pct)}% das internações entre Estados caem no par certo, e em {d0(100 - vr.principal_destino_certo_pct)}% das cidades com dez ou mais saídas o principal destino estimado é outro. Entre Estados, sem olhar a cidade, o acerto é de {d0(vr.entre_estados_certo_pct)}%.
- **O que não muda:** os {br(vr.polos)} polos são os mesmos com os pares reais, e a diferença de gasto das cidades de até 5 mil fica em {d1(vm.diferencial_ate5mil_pct['pares reais'])}% (com a matriz estimada, {d1(vr.diferencial_ate5mil_pct)}%).
- **O que muda:** o saldo financeiro de cada cidade. Entre a versão auditada e a corrigida, {br(int(mu_.trocou_sinal_bruto.sum()))} cidades trocam de sinal na conta bruta e {br(int(mu_.trocou_sinal_liquido.sum()))} na líquida; em {br(int(mu_.material.sum()))} a mudança passa de 1% do gasto ou inverte um dos sinais. A lista, com o valor pelos pares reais, está em `sih_mudancas_municipios`. Não use o saldo de uma cidade sem olhar essa tabela.
- **Os totais conferem.** Em alta complexidade, todas as cidades batem com o microdado. Em média, o microdado tem {br(int(vt['soma dos desvios, destino, media']))} registros a mais, que são continuações de internações longas (AIH tipo 5) e que o TabNet não conta. Isso foi verificado em três Estados, com igualdade exata.

**Privacidade.** Na matriz de internações, fluxos com menos de 5 casos aparecem somados por cidade de origem. Os microdados de 2010 foram somados por município e não foram guardados. A matriz publicada só mostra fluxos com 5 ou mais registros na amostra; os menores aparecem somados por cidade de origem.

**A REGIC serve como aproximação?** No ensino superior dá para comparar as respostas dela com pessoas contadas no Censo 2010. Em {d0(g('mesmo destino principal'))}% de {br(g('municípios comparados'))} cidades o principal destino é o mesmo, e {d0(g('dos estudantes no mesmo destino'))}% dos estudantes estão nos destinos que a REGIC indica, na proporção indicada. É boa para achar o polo e só razoável para medir o tamanho do fluxo. Na saúde, a conferência com as internações reais está na seção 2.

# 2. Saúde: quem depende e quem atende

![Para onde vão os pacientes](figuras/mapa_internacoes_2024.png)

![Internações fora por porte](figuras/internacoes_por_porte.png)

{md(F.reset_index(), {"faixa": "Faixa (habitantes)", "municipios": "Cidades", "com_hospital": "Com internação pelo SUS", "pct_fora": "Internados fora (%)", "pct_fora_alta": "Fora, alta complexidade (%)", "km_mediana": "Distância ao principal destino (km)", "dependentes": "Dependentes", "polos": "Polos"}, {"municipios": d0, "com_hospital": d0, "pct_fora": d0, "pct_fora_alta": d0, "km_mediana": d0, "dependentes": d0, "polos": d0})}
Dependente: 80% ou mais das internações dos moradores em outra cidade. Polo: pelo menos 2 mil internações de gente de fora no ano, que somem 25% ou mais do total da cidade. Distância mediana em linha reta.

**Polos que mais recebem gente de fora.**

{md(tp2, {"cid": "Cidade", "mil": "Internações de fora (mil)", "cap": "Parte do total (%)", "origens": "Cidades de origem", "principal_para": "Principal destino de"}, {"mil": d0, "cap": d0, "origens": d0, "principal_para": d0})}
**Fora da lista.** {nome(gd)} também recebem muitos pacientes de fora ({", ".join(d0(x / 1e3) for x in gd.recebe_de_fora)} mil), mas eles são menos de 25% das internações dessas cidades.

**Nem todo polo é cidade grande.** {len(pq50)} dos {len(po)} têm até 50 mil habitantes. Os que mais recebem são {nome(pq50.head(5))}.

**Alta complexidade.** {d0(FB.pct_fora_alta)}% dessas internações são fora da cidade do paciente, contra {d0(FB.pct_fora)}% no total. No atendimento sem internação, metade do valor da quimioterapia e radioterapia está em {br(ap.cidades_para_50pct['oncologia'])} cidades, e metade da hemodiálise em {br(ap.cidades_para_50pct['nefrologia'])}. {d0(ap.residentes_em_cidade_sem_servico_pct['oncologia'])}% do valor usado em oncologia é de moradores de cidades que não oferecem o serviço.

**Quem gere e quem é dono.** {d0(gc.pct_dos_de_fora['estadual'])}% das internações de gente de fora do município, dentro do mesmo Estado, são em contratos geridos pelo governo estadual e {d0(gc.pct_dos_de_fora['municipal'])}% pelo municipal. Quanto ao dono, {d0(es('sem Fins Lucrativos'))}% das internações são em entidades sem fins lucrativos, como santas casas, {d0(es('Estadual'))}% em hospitais da administração estadual e {d0(mun_h)}% em hospitais da administração municipal. Isso importa para a conta de custos: grande parte do atendimento regional não é despesa da prefeitura onde o hospital fica.

**Onde a estimativa anterior errou.**

| Medida | Estimativa (REGIC) | Internações reais |
|:------------------------------------------------|---------:|---------:|
| Internados fora: país (%) | {d0(29.3)} (Ipea, 2015 [2]) | {d0(FB.pct_fora)} |
| Internados fora: cidades sem parto pelo SUS (%) | {d0(cf['% internado fora, suposto: sem parto hospitalar pelo SUS'])} | {d0(cf['% internado fora, real: sem parto hospitalar pelo SUS'])} |
| Internados fora: com parto, mas enviam pacientes (%) | {d0(cf['% internado fora, suposto: com parto, mas envia internações'])} | {d0(cf['% internado fora, real: com parto, mas envia internações'])} |
| Internados fora: com parto e não enviam (%) | {d0(cf['% internado fora, suposto: com parto e não envia'])} | {d0(cf['% internado fora, real: com parto e não envia'])} |
| Polos regionais | {d0(cf['polos na REGIC'])} | {d0(cf['polos nas internações reais'])} ({d0(cf['polos nas duas'])} em comum) |

O destino que a REGIC cita para baixa e média complexidade é o principal destino real em {d0(cf['% das cidades em que o destino de baixa e média complexidade na REGIC é o principal destino real'])}% das cidades. O de alta complexidade, em {d0(cf['% das cidades em que o destino da alta complexidade na REGIC é o principal destino real das internações'])}%. A REGIC inclui serviço particular e consultas, então as duas não medem a mesma coisa. Os resultados antigos continuam nas tabelas `dependencia_saude` e `custo_porte_ajustado`, para comparação.

# 3. Estudo e trabalho

![Dependência por porte](figuras/dependencia_por_porte.png)

**Em 2022, {d1(b.trab_fora_2022.sum() / 1e6)} milhões de pessoas trabalhavam em outra cidade**, {d1(100 * b.trab_fora_2022.sum() / b.ocupados_2022.sum())}% dos ocupados. No ensino superior, {d0(100 * ef.iloc[2] / est.iloc[2])}% estudavam fora. No básico, {d0(100 * ef.iloc[0] / est.iloc[0])}%; no médio, {d0(100 * ef.iloc[1] / est.iloc[1])}%.

**O trabalho não segue o porte.** Quem mais trabalha fora mora em cidades de 100 a 500 mil habitantes ({d0(r.pct_trabalha_fora_2022['100 a 500 mil'])}%), que são em boa parte periferias metropolitanas. No Censo 2010, os maiores saldos de trabalhadores diários eram de {nome(top('sal_t', False))}. Os maiores déficits, de {nome(top('sal_t', True))}.

**Ensino superior.** Os maiores saldos de estudantes eram de {nome(top('sal_s', False))}. {d0((sal.papel_ensino_superior == 'envia').sum())} cidades enviavam mais universitários do que recebiam.

**Ensino básico: a exceção.** Entre as cidades de até 5 mil habitantes, {d0(eb['recebe'])}% recebiam mais alunos do que enviavam e {d0(eb['envia'])}% faziam o contrário. As pequenas não dependem das vizinhas para a escola básica.

# 4. Exportadoras e importadoras de serviços

Três serviços entram na classificação: internações pelo SUS (2024), ensino superior e trabalho (Censo 2010). Em internações, recebe a cidade que atende pelo menos 2 mil pacientes de fora e mais do que envia; envia a que tem metade ou mais das internações dos moradores em outra cidade. Presta serviços à região a cidade que recebe em pelo menos dois e não envia em nenhum. Depende da região a que envia em pelo menos dois e não recebe em nenhum.

{md(pv, {"faixa4": "Faixa (habitantes)", "presta serviços à região": "Prestam serviços", "depende da região": "Dependem", "situação mista": "Situação mista", "total": "Total"}, {"presta serviços à região": d0, "depende da região": d0, "situação mista": d0, "total": d0})}
No país, {d0(pc['presta serviços à região'])} prestam, {d0(pc['depende da região'])} dependem e {d0(pc['situação mista'])} têm situação mista. Na primeira versão, com a REGIC no lugar das internações, eram {d0(ge['presta serviços à região'])}, {d0(ge['depende da região'])} e {d0(ge['situação mista'])}. **Depender não é defeito.** Usar o hospital do vizinho pode ser a forma mais barata de atender. Por isso a classificação não entra em nenhuma nota de eficiência.

# 5. Quanto custam os moradores de cada cidade

## 5.1 A conta, sem contar duas vezes

1. O ponto de partida é a despesa que cada prefeitura declarou. Nada é somado a ela.
2. **Remuneração do SUS não é custo.** O repasse que paga procedimentos é receita do hospital e já financia parte da despesa declarada. Somar os dois contaria o mesmo dinheiro duas vezes.
3. A parte da despesa do polo que atendeu gente de fora sai do polo e vai para a cidade onde a pessoa mora. A soma do país não muda, o que foi conferido em todos os cenários. Só R$ 0,1 bilhão, de pacientes de cidades sem contas declaradas, fica à parte.
4. Há duas versões. A **bruta** move toda a despesa hospitalar municipal. A **líquida** move só o que o polo pagou depois de descontar os repasses do SUS para atenção especializada, os do Estado e os de outros municípios.
5. Hospitais estaduais e federais, e contratos pagos direto pelo Estado, não passam pela prefeitura e ficam fora.
6. Consórcios e pagamentos a outras cidades já estão na despesa de quem paga.

**De onde vêm as proporções.** Da matriz de internações de 2024, com cada internação pesada pelo valor médio que o SUS paga por ela: R$ {br(cs['valor médio, média complexidade'])} na média complexidade e R$ {br(cs['valor médio, alta complexidade'])} na alta. O valor serve só de peso. Onde a prefeitura gere contratos, contam só os hospitais dela.

## 5.2 Resultado

| Cenário | Despesa inteira (R$ bi por ano) | Só recurso próprio (R$ bi por ano) |
|:------------------------------------------|------------:|------------:|
{chr(10).join(f"| {t_} | {d1(tq['bruto', k])} | {d1(tq['líquido', k])} |" for k, t_ in (("principal", "Hospitais, conta principal"), ("por número de internações", "Hospitais, toda internação com o mesmo peso"), ("todos os hospitais", "Hospitais, com a proporção de todos os hospitais da cidade"), ("sem outros Estados", "Hospitais, sem os fluxos entre Estados")))}
| Escolas de ensino básico | {d1(t.realocada_bi['educação básica'])} | |
| Serviços urbanos usados por trabalhadores de fora | {d1(t.realocada_bi['serviços urbanos (trabalhadores de fora, 1/3 do dia)'])} | |

É a despesa que muda de cidade, em reais de 2025. As prefeituras gastam R$ {d0(t.despesa_total_bi.iloc[0])} bilhões por ano. Na primeira versão, a estimativa para hospitais era de {d1(t.realocada_bi['saúde, bruto, central'])} bilhões. A tabela `sih_custo_nao_residentes` traz o valor por cidade. Ela não serve para cobrar uma cidade de outra: a despesa hospitalar inclui ambulatórios e pronto atendimento, que podem ter outra proporção de gente de fora.

**Os polos bancam os de fora?** {int(hp.polos)} polos foram comparados a cidades do mesmo porte, Estado e condição social.

![Polos e gasto](figuras/polos_gasto_internacoes.png)

A diferença no gasto com hospitais é de {sg(hp.dif)} reais por morador, mas a margem de erro inclui zero (IC de {iv(hp)}). Já os repasses do SUS e do Estado são R$ {d0(rp.dif)} maiores (IC de {iv(rp)}). Sem esses repasses, os polos gastam **menos** em saúde: {sg(sr.dif)} reais por morador (IC de {iv(sr)}). **Na média, os dados não mostram que os polos tiram do próprio bolso para atender os vizinhos.** Isso não exclui casos individuais.

**Cuidado com essa comparação.** Os polos também gastam menos em educação: {sg(ed.dif)} reais por morador (IC de {iv(ed)}). A educação não tem relação com o hospital, então os polos diferem das outras cidades em mais coisas. O gasto menor em saúde pode vir daí, e não do atendimento regional.

O resultado depende de quem é chamado de polo. Com os {int(pg.polos.iloc[0])} polos da pesquisa do IBGE, usados na primeira versão, o gasto hospitalar era R$ {d0(pg.dif_reais_hab['Hospitais e ambulatórios'])} maior. Nos {int(hp.polos)} de agora, só {d0(cs["% das internações dos polos em hospitais da administração municipal"])}% das internações são em hospitais da administração municipal, contra {d0(cs["% das internações das demais cidades em hospitais da administração municipal"])}% nas outras cidades.

# 6. A diferença de custo por porte muda?

![Custo por porte](figuras/custo_porte_internacoes.png)

**Muda pouco, e para cima.** Com as internações reais, a diferença fica entre {d0(l2)}% e {d0(h2)}%, conforme o cenário. A da Fase III é de {d0(R5.dif_pct['gasto'])}% (IC de {iv(R5.loc['gasto'])}). A primeira versão, com a suposição, dava de {d0(lo)}% a {d0(hi)}%.

**Por que não cai.** As cidades de até 5 mil habitantes usam mais serviço fora do que prestam. O ajuste soma cerca de R$ {d0(fora2)} por morador ao custo delas, na mediana. Mas as cidades de 20 a 50 mil também internam {d0(F.pct_fora[ref])}% dos seus moradores fora, e a comparação quase não se altera.

**O tamanho do ajuste também não permitiria outra conclusão.** A cidade mediana de até 5 mil habitantes gasta R$ {d0(med[p5])} por morador, contra R$ {d0(med[ref])} na de 20 a 50 mil. Toda a despesa hospitalar municipal do país é de R$ {d0(BR.hosp_pc)} por habitante.

**O que esse resultado não diz.** Ele vale para a despesa das prefeituras. Se o custo dos hospitais estaduais e federais fosse somado por morador, a diferença percentual provavelmente cairia, porque a base ficaria maior para todos. Para cair pela metade, seria preciso somar cerca de R$ {d0((1 + C.dif_pct['gasto'] / 100 - 1 - C.dif_pct['gasto'] / 200) / (C.dif_pct['gasto'] / 200) * med[ref])} por morador nos dois grupos, muito acima da despesa hospitalar conhecida.

# 7. Hipóteses

| Hipótese | Situação |
|:---------------------------------------------------|:-------------------------------------------|
| O gasto maior das pequenas vem de atenderem gente de fora | **Sem apoio.** Elas quase não atendem |
| Descontar o uso regional reduz a diferença de custo por porte | **Rejeitada** na despesa municipal: {d0(l2)}% a {d0(h2)}% |
| Os polos gastam mais com hospitais | **Incerta**: sim com os polos da pesquisa do IBGE, sem diferença clara com os das internações reais |
| Os polos pagam pelos vizinhos com dinheiro próprio | **Não confirmada** na média; a comparação tem limites (seção 5) |
| Só capitais e cidades grandes são polos | **Rejeitada**: {len(pq50)} polos têm até 50 mil habitantes |
| Cidades pequenas dependem das vizinhas em tudo | **Rejeitada** no ensino básico |
| A dependência diminui com o porte | Sustentada em saúde e ensino superior; rejeitada no trabalho |
| A pesquisa do IBGE bastava para estimar quem se interna fora | **Só em parte**: acerta para onde se vai na baixa e média complexidade em {d0(cf["% das cidades em que o destino de baixa e média complexidade na REGIC é o principal destino real"])}% das cidades, mas não mede quantos vão |

# 8. Limitações e o que ficou de fora

- **Acesso ao DATASUS.** tabnet.datasus.gov.br abriu em 28/12/2026, depois de liberado. dadosabertos.saude.gov.br e apidadosabertos.saude.gov.br derrubaram a conexão em todas as tentativas, e ftp.datasus.gov.br não funcionava naquele momento. Por isso foram usadas tabelas somadas. Na revisão de 29/12/2026 o FTP abriu, e os registros serviram só para validar a matriz entre Estados.
- **Um ano só.** As internações são de 2024 e foram usadas com despesas de 2019 a 2025.
- **Só o SUS.** Internações particulares e por plano de saúde não aparecem.
- **O par de cidades entre Estados é estimado, e o principal destino erra em mais da metade das cidades com dez ou mais saídas** (seção 1). Tirar esses fluxos da conta quase não muda a diferença de custo por porte ({d1(R5.dif_pct['internações reais, bruto, sem outros Estados'])}% em vez de {d1(R5.dif_pct['internações reais, bruto, principal'])}%).
- **APAC sem o par.** Dá para saber quanto cada cidade usa e quanto atende em alta complexidade sem internação, não de onde para onde.
- **O mesmo percentual de gente de fora vale para toda a despesa hospitalar da cidade**, inclusive ambulatórios e pronto atendimento. Onde a prefeitura não gere contrato de internação, usou-se o percentual de todos os hospitais da cidade.
- **Residência é a que o hospital informou.** Quem dá o endereço de um parente na cidade do hospital conta como morador de lá.
- **A despesa hospitalar depende de como a prefeitura classifica.** Quem lança hospital em "atenção básica" ou "administração" aparece com menos.
- **Os destinos de estudo e trabalho são de 2010** e foram usados com despesas de 2019 a 2025.
- **Parto hospitalar pelo SUS é um sinal, não uma medida, de estrutura hospitalar.** {d0(g('mesma resposta sobre parto'))}% das cidades deram a mesma resposta em 2018 e 2021.
- **Escala e FPM continuam sem separação**, como na Fase III. Essa pergunta é da Fase VI.

**O que ainda daria mais precisão.**

| Fonte oficial | O que permitiria |
|:-------------------------------------------|:------------------------------------------------|
| Arquivos completos do SIH e do SIA | Pares entre Estados, APAC de cidade para cidade, vários anos e tipo de doença |
| Censo 2022, acesso controlado | Matriz de trabalho e estudo de 2022 |

# Referências

1. IBGE. [Controle estatístico de confidencialidade dos microdados do Censo 2022](https://ftp.ibge.gov.br/Censos/Censo_Demografico_2022/Microdados_e_Areas_de_Ponderacao/Documentacao/). Notas metodológicas 03/2026.
2. Ipea. [Os caminhos da regionalização da saúde no Brasil](https://repositorio.ipea.gov.br/server/api/core/bitstreams/84f9c294-9b00-4723-ba83-5258a89a15ff/content). Planejamento e Políticas Públicas, 60, 2021, tabela 1.
3. IEPS. [A regionalização da saúde no Brasil](https://ieps.org.br/wp-content/uploads/2022/06/IEPS_Estudo_Institucional_07.pdf). Estudo institucional 7, 2022. Traz 15,3% de internações fora da região de saúde em 2019 e 32,4% nos casos de câncer.
4. Ministério da Saúde, DATASUS. [TabNet](https://tabnet.datasus.gov.br/): SIH/SUS e SIA/SUS, janeiro a dezembro de 2024; CNES, dezembro de 2024.
5. IBGE. [Regiões de Influência das Cidades 2018](https://www.ibge.gov.br/geociencias/cartas-e-mapas/redes-geograficas/15798-regioes-de-influencia-das-cidades.html); MUNIC 2018 e 2021; Censos 2010 e 2022. Tesouro Nacional, SICONFI, Declaração de Contas Anuais.

As referências 2 e 3 foram lidas por leitor de páginas, que resume o texto; os números citados devem ser conferidos no original antes de publicação. Hashes e datas de acesso: `manifest/manifest.jsonl`. Como reproduzir: `python3 -I code/run_phase4.py`.
"""
    DEST.mkdir(parents=True, exist_ok=True); p = DEST / "relatorio_tecnico_fase4.md"; p.write_text(txt, encoding="utf-8")
    if shutil.which("pandoc"): subprocess.run(["pandoc", str(p), "-o", str(DEST / "relatorio_tecnico_fase4.docx"), "--resource-path", str(DEST)], check=True)
