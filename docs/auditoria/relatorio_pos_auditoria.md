---
title: "Projeto Federa: relatório técnico pós-auditoria"
date: "29 de dezembro de 2026"
lang: pt-BR
---

# Resultado

**As 22 correções foram tratadas: 20 implementadas e validadas, 1 em parte (C21) e 1 encerrada por limitação metodológica (C12).** Na primeira entrega eram 17, 3 e 2 bloqueadas por falta de dados. Em 30/12/2026 vieram C19 e C20 ([relatório](novos_dados/relatorio.md)) e o fechamento de C12, C15 e C21 ([relatório](fechamento/relatorio.md)). Nenhum número central mudou de sinal. O que mais mudou foi o que se pode afirmar com eles.

| Afirmação antes | Afirmação agora | Classe |
|:---|:---|:---|
| 10% a mais de FPM elevam a despesa em 2,1% | A despesa provavelmente sobe. O valor vai de +0,8% (só 2019 a 2022) a +2,6% (soma de três anos), conforme o modelo | Causal provisório |
| 10% a mais de FPM elevam a receita em 2,9% | A receita sobe, em boa parte porque o FPM é receita | Causal, sob hipóteses |
| Não há melhora social mensurável | Melhora não detectada; ganhos pequenos ou lentos são possíveis | Causal provisório |
| Pequenas são menos eficientes no custo por habitante | Gastam 85% a mais, com resultados parecidos; a causa não está identificada | Associação |
| Fundir renderia R$ 2,3 bilhões por ano | Sem previsão. Cenários de R$ 1,4 a 2,3 bilhões, que somem se os serviços encarecerem de 2,2% a 2,9% | Simulação condicional |
| 88% da receita vêm da União e do Estado | 73% diretamente; 88% com todas as transferências | Fato descritivo |

A faixa entre modelos não é intervalo de confiança nem limite do efeito possível.

# O que se aprendeu de novo nesta rodada

1. **As tabelas copiam bem as fontes.** 1.086 valores de 82 declarações sorteadas são iguais aos da API do Tesouro. O FPM bate em todas as cidades conferidas, e a população relida, em todas. Era a maior dúvida que restava.
2. **O coeficiente do TCU deixou de ser pendência.** As planilhas oficiais de 2014 a 2025 foram obtidas. Usá-las no lugar do coeficiente deduzido não muda o resultado (despesa de +2,12% para +2,10%).
3. **A matriz de internações fecha, mas erra o endereço.** Os microdados do SIH mostram que só 63% das internações estimadas entre Estados caem no par certo. Os polos e a conclusão nacional não mudam; o saldo de uma cidade pode mudar.
4. **O aumento de investimento não se sustenta.** Ele vem da comparação entre períodos: +12,5% entre eles, +2,3% dentro (sem se distinguir de zero). Passou a hipótese exploratória.
5. **Trocar a medida contábil não resolve a emenda.** Somar a despesa por natureza dá a mesma distância entre conjunto e dentro dos períodos (2,2% e 1,4%).

# Como foi feito

- **Preservação:** branch `correcoes-pos-auditoria`, a partir do commit `941fca1`, que era a versão mais recente do repositório. A etiqueta local `auditado-941fca1` marca a versão auditada. Nada foi enviado ao GitHub.
- **Separar correção de ambiente:** o código antigo foi rodado sem mudança neste computador. O que também diferia ali não foi atribuído às correções.
- **Ordem:** erros de cálculo, tabelas que dependem deles, análises novas, textos, testes e manifesto.
- **Nenhum modelo foi escolhido pelo resultado.** A lista inteira está na Fase VI, seção 6. O sorteio novo foi escolhido por preservar a ligação entre os anos e é o **menos** favorável à despesa entre os válidos (p = 0,12).

# Por tipo de problema

| Tipo | Correções | Situação |
|:---|:---|:---|
| Erros de cálculo | C06, C07, C10 | Resolvidos |
| Erros contábeis e conceituais | C04, C09 | Resolvidos |
| Inferência estatística | C08, C15 | Resolvidos. Em C15, a decisão foi não ter margem |
| Identificação causal | C11, C12, C13 | **Mais bem descritos, não resolvidos** |
| Metodologia | C14, C16, C17 | Resolvidos |
| Bibliografia | C05 | Resolvido |
| Comunicação | C01, C02, C03 | Resolvidos |
| Novos dados | C18, C19, C20 | Obtidos. Ideb: efeito não detectado. Rais: só servidores permanentes |
| Testes adicionais | C21, C22 | C22 feito; C21 espera contas e uma população sem acúmulo |

# Erros cometidos durante a correção

Ficam registrados porque os testes ou a conferência os pegaram antes do fim:

- O leitor de conferência do SICONFI ignorava as parcelas de 1% do FPM.
- O novo ajuste das internações falhava quando não havia saída em uma complexidade. Um teste antigo acusou.
- Quatro gráficos ainda traziam no título conclusões já corrigidas no texto. A revisão do pull request achou.
- As barras de intervalo do painel saíram largas demais. Foi visto ao abrir a página.
- Dois testes novos tinham condições erradas: um tratava ausência de contas como erro de unidade, e o outro exigia de 2024 uma igualdade de população com o TCU que não vale nesse ano, fora da análise causal. Foram corrigidos com o motivo no código.
- Três referências de testes antigos mudaram: duas posições do ranking 5, por causa de C06, e o quadro de efeitos do painel, que passou de três números para seis.

# O que falta decidir

- **Margens de equivalência.** Sem dizer que mudança seria pequena demais para importar, "não muda" nunca poderá ser afirmado. O protocolo propõe 1 ponto percentual para a fatia administrativa; nada foi proposto para o IPS.
- **Usar os pares reais de internação** no lugar dos estimados. Seria melhor cientificamente, mas exige regra de privacidade para fluxos pequenos.

# Onde está cada coisa

Ver [`README.md`](README.md) desta pasta.
