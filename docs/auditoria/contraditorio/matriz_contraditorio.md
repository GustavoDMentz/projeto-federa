# Matriz do contraditório

A mesma tabela está em `matriz_contraditorio.csv`, para abrir em planilha. Linhas de código remetem ao commit `941fca1`, em `code/federa/`.

## Resumo

| ID | Veredito | Gravidade: auditor → revisada | Confiança |
|:---|:---|:---|:---|
| A01 | Integralmente procedente | Grave → Moderada | Alta |
| A02 | Parcialmente procedente | Grave → Moderada | Alta |
| A03 | Integralmente procedente | Grave → Moderada | Alta |
| A04 | Integralmente procedente | Moderado → Leve | Alta |
| A05 | Parcialmente procedente | Grave → Grave | Alta nos números; média na causa |
| A06 | Integralmente procedente | Grave → Moderada | Alta |
| A07 | Integralmente procedente | Moderado → Moderada | Alta |
| A08 | Integralmente procedente | Moderado → Leve | Alta |
| A09 | Integralmente procedente | Moderado → Moderada | Alta |
| A10 | Integralmente procedente | Moderado → Leve | Alta para 2025 |
| A11 | Integralmente procedente | Grave → Grave | Alta nas contas; baixa sobre o mundo real |
| A12 | Integralmente procedente | Moderado → Leve | Alta |
| A13 | Integralmente procedente | Moderado → Leve | Alta |
| A14 | Parcialmente procedente | Leve → Leve | Alta |

## Fichas

### A01. 88% atribuídos a União e Estados

- **Gravidade original:** Grave
- **Resultado da reprodução:** Reproduzido: 88,40% e 73,13% (5.569 cidades)
- **Evidências favoráveis:** Executivo l. 53 contradiz a Fase II l. 110; `fase2_dados.py` l. 61-70
- **Evidências contrárias:** Com Fundeb, União e Estados chegam a 87,2% (2025)
- **Veredito:** Integralmente procedente
- **Gravidade revisada:** Moderada
- **Impacto:** Rótulo errado em 15,3 p.p.; a dependência alta permanece
- **Correção recomendada:** Trocar a frase; informar 73% e 88%
- **Confiança:** Alta
- **Pendências:** Origem econômica do Fundeb por cidade
- **Saídas em resultados/:** a01_transferencias; a01_liquida; fonte_siconfi

### A02. Sorteio não segue a descrição

- **Gravidade original:** Grave
- **Resultado da reprodução:** Reproduzido: p de 0,045; 0,238; 0,720 pelo código do projeto
- **Evidências favoráveis:** `fase6_analises.py` l. 157-165 embaralha médias no país todo; 337 de 802 cidades trocam de lado
- **Evidências contrárias:** O erro é conservador (0% de falso alarme); p da despesa vai de 0,016 a 0,12 entre métodos válidos
- **Veredito:** Parcialmente procedente
- **Gravidade revisada:** Moderada
- **Impacto:** Teste acessório; nenhuma conclusão central muda
- **Correção recomendada:** Sortear trajetórias ou erro agrupado, definido antes
- **Confiança:** Alta
- **Pendências:** Intercambialidade das cidades sem par (138 de 802)
- **Saídas em resultados/:** a02_valores_p; a02_calibracao_erro_tipo1; a02b_pesos

### A03. Matriz interestadual perde massa

- **Gravidade original:** Grave
- **Resultado da reprodução:** Reproduzido: 5.395,05; 28.726,63; 5.533,12
- **Evidências favoráveis:** `fase4_sih.py` l. 30-37 e 114-115
- **Evidências contrárias:** 36,0%, 57,4% e 412 polos ficam iguais; saldos mudam 0,03% do gasto na mediana
- **Veredito:** Integralmente procedente
- **Gravidade revisada:** Moderada
- **Impacto:** R$ 1,14 bi em módulo; 20 cidades trocam de sinal; +0,15 bi realocado
- **Correção recomendada:** Ajuste por complexidade, sem corte (código pronto)
- **Confiança:** Alta
- **Pendências:** Par origem-destino real não é publicado
- **Saídas em resultados/:** a03_massa; a03_custos; a03_polos

### A04. Pessoal e total com perímetros diferentes

- **Gravidade original:** Moderado
- **Resultado da reprodução:** Reproduzido: 55,72% para 53,98%; efeito de -0,432 para -0,402
- **Evidências favoráveis:** `regras_dca.csv` l. 18 e 22; `fase6_dados.py` l. 225
- **Evidências contrárias:** Sinal e significado mantidos; a Fase VII já desconta
- **Veredito:** Integralmente procedente
- **Gravidade revisada:** Leve
- **Impacto:** 1,7 p.p. no nível
- **Correção recomendada:** Descontar a parte intra nos dois lados
- **Confiança:** Alta
- **Pendências:** Ausência tratada como zero
- **Saídas em resultados/:** a04_pessoal

### A05. Efeito na despesa sensível à trajetória

- **Gravidade original:** Grave
- **Resultado da reprodução:** Reproduzido: 2,116 e 1,325, e as demais especificações
- **Evidências favoráveis:** Diferença de 0,83 (IC 0,42 a 1,36)
- **Evidências contrárias:** Em 2014-18 a tendência não reduz (1,62 e 1,75); com 3 anos de FPM, 1,83 e 2,61; pico no limite verdadeiro
- **Veredito:** Parcialmente procedente
- **Gravidade revisada:** Grave
- **Impacto:** Faixa de 1,1% a 2,6%; o +2,1% depende da emenda entre períodos
- **Correção recomendada:** Publicar a família de modelos e separar dentro e entre períodos
- **Confiança:** Alta nos números; média na causa
- **Pendências:** Confusão, atraso ou troca de contas
- **Saídas em resultados/:** a05_modelos; a05b_mundos_simulados; a05b_diferencas; a05c_defasagens; n1_entre_periodos

### A06. Diferença de gasto não mede eficiência

- **Gravidade original:** Grave
- **Resultado da reprodução:** Reproduzido: 84,76%; 11,26%; 2,14%
- **Evidências favoráveis:** FPM/hab explicado em 98,3% por tamanho e Estado; 0,15% de sobreposição
- **Evidências contrárias:** O projeto já avisa que não separa as causas; diferença resiste à base populacional (85,5%)
- **Veredito:** Integralmente procedente
- **Gravidade revisada:** Moderada
- **Impacto:** Associação fica; frase de eficiência sai
- **Correção recomendada:** Retirar 'menos eficientes'; não publicar decomposição
- **Confiança:** Alta
- **Pendências:** Quanto é escala e quanto é dinheiro
- **Saídas em resultados/:** a06_modelos; a06_suporte; a06_mundos_opostos; a06_populacao

### A07. Placebos, seleção e testes múltiplos

- **Gravidade original:** Moderado
- **Resultado da reprodução:** Reproduzido: 1 de 28 (p = 0,011); cinco janelas; rdrobust igual ao publicado
- **Evidências favoráveis:** Receita não resiste na família de 54 testes pelo salto
- **Evidências contrárias:** Receita e despesa resistem em dois dos três métodos, na família de 54
- **Veredito:** Integralmente procedente
- **Gravidade revisada:** Moderada
- **Impacto:** Só a receita é confirmada pelo teste previsto
- **Correção recomendada:** Declarar famílias; separar previsto de acrescentado
- **Confiança:** Alta
- **Pendências:** Validação em dados futuros
- **Saídas em resultados/:** a07_salto; a07_salto_massa; a07_familias; a07_salto_instrumental

### A08. Contagem nos limites

- **Gravidade original:** Moderado
- **Resultado da reprodução:** Reproduzido: 182/537 em 2022 e demais anos
- **Evidências favoráveis:** Definições diferentes entre as Fases II (17 cortes) e VI (15)
- **Evidências contrárias:** Conclusão igual com ajuste de populações repetidas
- **Veredito:** Integralmente procedente
- **Gravidade revisada:** Leve
- **Impacto:** Nenhum na conclusão
- **Correção recomendada:** Definição única da janela
- **Confiança:** Alta
- **Pendências:** Causa do acúmulo
- **Saídas em resultados/:** a08_contagens; a08_densidade

### A09. Falta de detecção não é equivalência

- **Gravidade original:** Moderado
- **Resultado da reprodução:** Reproduzido: IPS +0,123 (EP 0,106); larguras de 13% a 80%
- **Evidências favoráveis:** Nenhuma margem foi fixada antes
- **Evidências contrárias:** O desenho veria 0,30 ponto (0,07 desvio); exclui ganhos grandes
- **Veredito:** Integralmente procedente
- **Gravidade revisada:** Moderada
- **Impacto:** 'Não melhora' vira 'não detectada'
- **Correção recomendada:** Fixar margem e publicar o intervalo
- **Confiança:** Alta
- **Pendências:** Que ganho seria relevante
- **Saídas em resultados/:** a09_social; a09_admleg; a09_rankings

### A10. Coeficiente deduzido não é o do TCU

- **Gravidade original:** Moderado
- **Resultado da reprodução:** Reproduzido e ampliado para 5.351 cidades
- **Evidências favoráveis:** 44 diferenças acima de 1% (33 no AM)
- **Evidências contrárias:** 5.307 iguais após escala estadual, que o modelo absorve
- **Veredito:** Integralmente procedente
- **Gravidade revisada:** Leve
- **Impacto:** Praticamente nulo na Fase VI
- **Correção recomendada:** Usar os anexos do TCU
- **Confiança:** Alta para 2025
- **Pendências:** Anos de 2014 a 2022
- **Saídas em resultados/:** a10_tcu; a10_divergentes

### A11. Economia de fusão sem custos posteriores

- **Gravidade original:** Grave
- **Resultado da reprodução:** Reproduzido: 17,770; 1,422; 2,297 bi; 2,899%
- **Evidências favoráveis:** Serviços supostos fixos; Câmara é um terço e entra no 1º ano; FPM cai 11,4% do gasto
- **Evidências contrárias:** Relatório já chama de simulação de baixa firmeza e cita R$ 1,5 bi; dependência entre parâmetros muda pouco
- **Veredito:** Integralmente procedente
- **Gravidade revisada:** Grave
- **Impacto:** Some se serviços subirem 2,6% (valor presente)
- **Correção recomendada:** Retirar o valor único; publicar faixa e valor presente
- **Confiança:** Alta nas contas; baixa sobre o mundo real
- **Pendências:** Salários, qualidade, deslocamento
- **Saídas em resultados/:** a11_curvas; a11_incerteza_conjunta; a11_realizavel; a11_reversao_vp

### A12. Contiguidade e repetição por unidade

- **Gravidade original:** Moderado
- **Resultado da reprodução:** Reproduzido: 3 de 828; 27 na PEC; R$ 5,90 e 2,30 bi
- **Evidências favoráveis:** Tolerância de 0,005 grau em `fase7_dados.py` l. 84-94
- **Evidências contrárias:** Total do relatório está certo; nenhum Estado misturado
- **Veredito:** Integralmente procedente
- **Gravidade revisada:** Leve
- **Impacto:** Nenhum no total
- **Correção recomendada:** Tabela única por unidade
- **Confiança:** Alta
- **Pendências:** Malha de maior resolução
- **Saídas em resultados/:** a12_contiguidade

### A13. Pesos e bases fiscais

- **Gravidade original:** Moderado
- **Resultado da reprodução:** Reproduzido: 1.355, 1.502 e 1.786; 5.511, 48 e 11
- **Evidências favoráveis:** Denominador muda o número de cidades em até 32%
- **Evidências contrárias:** Queda mínima exata de 32,98%, mais forte que os 27,79% do auditor
- **Veredito:** Integralmente procedente
- **Gravidade revisada:** Leve
- **Impacto:** Sinal garantido nos seis critérios
- **Correção recomendada:** Uniformizar a normalização; mostrar os três denominadores
- **Confiança:** Alta
- **Pendências:** Critérios fora dos seis
- **Saídas em resultados/:** a13_pesos; a13_perdas; a13_contagens

### A14. Manifesto desatualizado

- **Gravidade original:** Leve
- **Resultado da reprodução:** Ampliado: 1.066 iguais e 3 diferentes (parecer: 410 e 1)
- **Evidências favoráveis:** README, CITATION e LICENSE mudaram no último commit
- **Evidências contrárias:** Dados e código íntegros
- **Veredito:** Parcialmente procedente
- **Gravidade revisada:** Leve
- **Impacto:** Nenhum científico
- **Correção recomendada:** Refazer o manifesto após a última edição
- **Confiança:** Alta
- **Pendências:** Nenhuma
- **Saídas em resultados/:** a14_manifesto
