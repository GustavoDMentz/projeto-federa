"""Fase II do Projeto Federa: federalismo fiscal.

Uso:  python3 -I run_phase2.py        (cerca de 1 minuto; baixa as fontes só se faltarem)

Lê a base da Fase I sem alterá-la. Saídas: processed/fase2/, relatorios/fase2/ e manifest/fase2_saidas.jsonl."""
from __future__ import annotations
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import pandas as pd
from federa import config, fpm, fase2_dados as D, fase2_analises as A, fase2_cenarios as S, fase2_figuras as F
from federa.fetch import fetch, sha256

IBGE = "https://ftp.ibge.gov.br/Estimativas_de_Populacao/Estimativas_{a}/{f}"
STN = ("https://www.tesourotransparente.gov.br/ckan/dataset/3b5a779d-78f5-4602-a6b7-23ece6d60f27/resource/"
       "d69ff32a-6681-4114-81f0-233bb6b17f58/download/fpm-por-municipio.csv")


def fontes():
    fetch(STN, fpm.RAW_FPM, "tesouro_fpm_por_municipio")
    for f in ["POP2018_20220905.xls", "POP2019_20220905.xls", "POP2020_20220905.xls", "POP2021_20240624.xls", "POP2024_20241230.xls", "POP2025_20260828.xls"]:
        fetch(IBGE.format(a=f[3:7], f=f), fpm.RAW_POP / f, "ibge_populacao_tcu")
    for a in (2024, 2025, 2026):
        fetch(IBGE.format(a=a, f="Decisoes_judiciais_que_alteraram_coeficientes_do_FPM.pdf"), fpm.RAW_POP / f"dec_{a}.pdf", "ibge_decisoes_judiciais_fpm")


def main():
    fontes(); b, p0 = D.carregar(); mensal, lig = fpm.ler_fpm_mensal()
    p, exc = D.painel_limpo(b, p0, mensal); c = D.corte(b, p); k = D.coeficientes_implicitos(b, mensal); R = {}
    D.salvar(mensal, "fpm_mensal_2018_2026"); D.salvar(lig, "ligacao_nomes_tesouro"); D.salvar(exc, "declaracoes_anomalas_excluidas")
    D.salvar(k, "coeficientes_implicitos"); D.salvar(c, "indicadores_municipais")
    anual, faixa = A.q1(p, c); D.salvar(anual, "p1_fpm_por_habitante_ano"); D.salvar(faixa, "p1_fpm_por_habitante_faixa")
    mod2, comp2 = A.q2(c); D.salvar(mod2, "p2_modelos"); D.salvar(comp2, "p2_capacidade_faixa")
    lim, pool, cont, uf, prot, sit = A.q3(k, c)
    for n, x in (("p3_limiares", lim), ("p3_salto_conjunto", pool), ("p3_contagem_nos_limiares", cont), ("p3_cota_por_estado", uf), ("p3_acima_da_regra", prot), ("p3_situacao", sit)): D.salvar(x, n)
    pops = {f"FPM {a}: " + ("Censo 2022" if q == "censo2022" else f"estimativa {q[3:7]}"): (b.pop_censo2022.dropna().values if q == "censo2022" else fpm.ler_pop_tcu(q)["pop"].values) for a, q in fpm.POP_TCU.items()}
    dens = D.salvar(A.concentracao_nos_limites(pops), "p3_concentracao_nos_limites")
    D.salvar(A.uniao_e_estado(p), "p4_uniao_e_estado"); dep, depa, depm = A.q4(p, c); D.salvar(dep, "p4_dependencia_faixa"); D.salvar(depa, "p4_dependencia_ano"); D.salvar(depm, "p4_dependencia_municipios")
    conc, nfis = A.q5(p, c); D.salvar(conc, "p5_concentracao")
    ela, fixo, adm = A.q6(c); D.salvar(ela, "p6_elasticidades"); D.salvar(fixo, "p6_parte_fixa"); D.salvar(adm, "p6_custo_faixa")
    cob, tot7, mod7 = A.q7(p, c); D.salvar(cob, "p7_cobertura_faixa"); D.salvar(mod7, "p7_modelos_painel")
    # cenários
    z = p[p.ano == 2022].merge(c[["cod_ibge", "uf", "pop_censo2022"]], on="cod_ibge"); g = z.groupby("uf")[["pib", "pop_censo2022"]].sum()
    d = S.base_cenarios(p, c, k, mensal); F10 = float(fixo.loc[fixo["quantil"] == .1, "fixo_mi"].iloc[0]) * 1e6
    s, se, T, G = S.cenarios(d, g.pib / g.pop_censo2022, z.pib.sum() / z.pop_censo2022.sum(), F10)
    res = pd.DataFrame([S.resumo(d, d.fpm_atual, "Atual (2025)", T)] + [S.resumo(d, s[n], S.NOMES[n], T) for n in s]); sens = pd.DataFrame([S.resumo(d, se[n], n, T) for n in se])
    assert (pd.concat([res, sens]).erro_no_total_reais.abs() < 1).all(), "cenário não preserva o total nacional"
    porf, poru = S.por_grupo(d, s, "faixa"), S.por_grupo(d, s, "uf")
    D.salvar(res, "cenarios_resumo"); D.salvar(sens, "cenarios_sensibilidade"); D.salvar(porf, "cenarios_por_faixa"); D.salvar(poru, "cenarios_por_estado")
    D.salvar(pd.concat([d, s, s.sub(d.fpm_atual, axis=0).add_prefix("dif_")], axis=1), "cenarios_municipios")
    # conferência do motor da regra contra o pago
    r = s.S1_regra_sem_protecao / d.fpm_atual; ig = d.tcu_situacao == "igual à regra"; rs = d.tcu_situacao.astype(str).str.startswith("reserva")
    val = pd.DataFrame([dict(grupo=n, municipios=int(q.sum()), razao_p5=r[q].quantile(.05), razao_mediana=r[q].median(), razao_p95=r[q].quantile(.95)) for n, q in (("capitais", d.capital), ("interior pago pela regra", ig), ("reserva", rs))]); D.salvar(val, "conferencia_regra_vs_pago")
    # excesso das pequenas em relação à média nacional por habitante
    ex = []
    for n, q in (("até 5 mil", d.pop2025 <= 5000), ("até 10.188", d.pop2025 <= 10188)):
        e = (d.fpm_atual[q] - d.pop2025[q] * T / d.pop2025.sum()).sum()
        ex.append(dict(grupo=n, municipios=int(q.sum()), pop_pct=100 * d.pop2025[q].sum() / d.pop2025.sum(), fpm_pct=100 * d.fpm_atual[q].sum() / T, excesso_bi=e / 1e9,
                       fixo_p10_bi=q.sum() * fixo.fixo_mi.iloc[0] / 1e3, fixo_mediana_bi=q.sum() * fixo.fixo_mi.iloc[1] / 1e3))
    ex = pd.DataFrame(ex); ex["fixo_p10_pct_do_excesso"], ex["fixo_mediana_pct_do_excesso"] = 100 * ex.fixo_p10_bi / ex.excesso_bi, 100 * ex.fixo_mediana_bi / ex.excesso_bi; D.salvar(ex, "p6_excesso_e_parte_fixa")
    # associação entre FPM por habitante, porte e pobreza
    w = c.dropna(subset=["fpm_pc_m", "share_renda_pc_ate_1_2_sm_2022"]); i = w[~w.capital]
    R.update(sp_fpm_pobreza=float(i.fpm_pc_m.corr(i.share_renda_pc_ate_1_2_sm_2022, method="spearman")), sp_fpm_pop=float(i.fpm_pc_m.corr(i.pop2025, method="spearman")),
             sp_receita_pobreza=float(i.rec_corrente_bruta_pc_m.corr(i.share_renda_pc_ate_1_2_sm_2022, method="spearman")), T=T, G=G, fixo_S6=F10, n_fiscal=nfis, n_exc=len(exc), n_exc_ma=int(exc[["cod_ibge", "ano"]].drop_duplicates().shape[0]), **{f"p7_{a}": float(v) for a, v in tot7.items()})
    (D.OUT / "resultados_chave.json").write_text(json.dumps(R, indent=1, ensure_ascii=False))
    F.todas(c, k, faixa, conc, dep, adm, porf, uf, d, s); F.limites(pops)
    dif = lambda a, b_: 100 * (s[a] - s[b_]).abs().sum() / 2 / T
    R.update(s2_vs_s1_pct=dif("S2_sem_degraus", "S1_regra_sem_protecao"), s3_vs_s1_pct=dif("S3_cota_nacional", "S1_regra_sem_protecao"))
    (D.OUT / "resultados_chave.json").write_text(json.dumps(R, indent=1, ensure_ascii=False))
    from federa import fase2_relatorio; fase2_relatorio.gerar()
    with open(config.MANIFEST / "fase2_saidas.jsonl", "w", encoding="utf-8") as f:
        for q in sorted([*D.OUT.glob("*"), *(config.ROOT / "relatorios" / "fase2").rglob("*.*")]):
            f.write(json.dumps({"arquivo": str(q.relative_to(config.ROOT)), "bytes": q.stat().st_size, "sha256": sha256(q)}, ensure_ascii=False) + "\n")
    print(val.round(4).to_string()); print(ex.round(2).T.to_string()); print(R)


if __name__ == "__main__":
    main()
