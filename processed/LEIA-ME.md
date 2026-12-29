# Antes de usar estas tabelas

- **Nada aqui mostra irregularidade de nenhum município.** As tabelas descrevem população, contas, uso de serviços e simulações. Não medem honestidade nem qualidade da gestão.
- **População perto dos limites do FPM:** `fase6/previa_final_municipios`, `fase6/populacoes_referencia` e as tabelas de densidade descrevem mudanças de população. A causa do acúmulo de cidades acima dos limites é desconhecida, e uma cidade estar ali não é indício de nada.
- **Contas marcadas como anômalas** (`declaracoes_anomalas_*`) são valores fora do padrão da própria cidade, em geral erro de preenchimento. Foram postas de lado nas contas, sem juízo sobre a prefeitura.
- **Rankings:** leia a faixa e o intervalo, nunca a posição sozinha. O de eficiência técnica (ranking 4) não serve para apontar cidades.
- **Cenários, fusões e economias** são contas hipotéticas, não previsões nem propostas.
- **Indicadores do IPS:** `base_municipal_consolidada` traz a nota geral, as três dimensões e os 12 componentes. Os 57 indicadores entram com `python3 -I code/completar_ips.py`. Oito deles vêm com o nome trocado na fonte; a correção está em `fase3/ips_dicionario_sobreposicao`.

O que cada tabela traz está em [`docs/guia_das_tabelas.md`](../docs/guia_das_tabelas.md).
