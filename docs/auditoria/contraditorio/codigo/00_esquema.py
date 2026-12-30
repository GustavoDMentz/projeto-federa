from comum import *
for n in "fase6/base_fiscal fase6/coeficientes_2008_2025 fase3/base_analise_fase3 fase7/base_fase7 painel_municipal_anual fase7/fusao_municipios fase2/cenarios_municipios".split():
    d = pq(n); print("\n", n, d.shape); print(" ".join(d.columns))
for n in "fase6/aleatorizacao_local fase6/serra_efeito_fixo fase7/fusao_resumo fase7/fusao_por_funcao fase7/escala_elasticidades fase4/sih_conferencia".split(): print("\n", n); print(pq(n).T.to_string() if len(pq(n)) < 6 else pq(n).to_string())
