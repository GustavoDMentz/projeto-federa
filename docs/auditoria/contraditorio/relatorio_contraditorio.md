# Projeto Federa: contraditório do parecer independente

29 de dezembro de 2026. Commit examinado: `941fca1`. Nada foi alterado no repositório.

## 1. Resultado em uma página

**O parecer é sólido nos números e exagera em algumas gravidades.** Refiz as contas dele com código próprio e todos os valores que recalculei batem, salvo arredondamento, sorteio, uma linha a menos em A04 e 0,01 em um erro-padrão de A05. Dos 14 achados, 11 são integralmente procedentes e 3 são parcialmente procedentes (A02, A05 e A14). Nenhum é improcedente.

**Nenhum achado derruba o projeto inteiro, e o parecer também não diz isso.** Mas há problemas que nem o projeto nem o auditor viram. Os quatro que mais importam:

1. **O efeito de +2,1% na despesa depende de juntar dois períodos.** Dentro de cada período ele é +1,4%. O auditor atribuiu a queda às tendências de cada cidade; em 2014 a 2018, porém, a tendência não reduz nada (1,62 sem, 1,75 com).
2. **"Controlar pelo FPM por habitante" é quase o mesmo que controlar pelo tamanho.** Nas cidades de até 5 mil, população e Estado explicam 98,3% da variação do FPM por habitante. Só 0,15% delas têm um FPM por habitante dentro do que é comum nas cidades de referência. Pôr apenas a população no modelo já leva os 84,76% a 2,7%.
3. **A referência externa das fusões foi citada pela metade.** O estudo de Lima e Leite achou aumento também na despesa total (5%), saúde (7,6%), habitação (8,5%) e transporte (18,5%). O inverso aritmético do total daria R$ 4,5 bilhões, e não R$ 1,2 bilhão. O projeto diz que a referência fica abaixo do seu valor central; isso só vale para as duas áreas que escolheu.
4. **O teste de sorteio do projeto quase não consegue rejeitar.** Com efeito zero simulado, ele deu falso alarme em 0% das vezes, quando deveria dar 5%. O erro de A02 esconde efeitos; não os inventa.

| Conclusão do projeto | Situação após o contraditório |
|:---|:---|
| Até 5 mil habitantes: 2,0% da população e 10,1% do FPM | **Fica.** Conferida no arquivo bruto do Tesouro |
| 88% da receita vem da União e do Estado | **Corrigir.** São 73% diretos; 88% com Fundeb e outros repasses |
| Gastam 85% a mais por morador | **Fica como diferença.** Não mede eficiência nem desperdício |
| 10% a mais de FPM elevam a receita em 2,9% | **Direção fica.** Faixa de 2,0% a 3,1% nos modelos de 2014 a 2022, em boa parte contábil |
| 10% a mais de FPM elevam a despesa em 2,1% | **Reformular:** alta provável, de 1,1% a 2,6% nos modelos de 2014 a 2022 |
| Não há melhora social | **Reformular:** não detectada; ganhos acima de 0,33 ponto no IPS são pouco compatíveis com os dados |
| Pequenas perdem em qualquer peso testado | **Fica,** e com prova mais forte: queda mínima de 33% |
| Fundir renderia R$ 2,3 bilhões por ano | **Retirar do resumo como estimativa única.** É cenário; some se os serviços subirem 2,6% |

## 2. O que foi feito e o que não foi

- **Pacote do auditor:** não está disponível nesta máquina (procurei por `geral.py`, `fiscal.py`, `contraprovas.py` e pelo nome do projeto). Reconstruí as contas pelas descrições. Por isso não posso avaliar o código dele, a ordem em que os testes foram escolhidos, nem erros silenciosos.
- **Código independente:** scripts próprios em `codigo/`, sem importar nada de `code/federa`. A exceção de método é o teste do salto, que usa o mesmo pacote `rdrobust` do projeto.
- **Dados compartilhados:** como o auditor, parti das tabelas processadas. Um erro nelas atingiria as três análises. Para reduzir esse risco, conferi fontes:

| Fonte | Conferência | Resultado |
|:---|:---|:---|
| Tesouro, CSV bruto do FPM | Total e valor de cada cidade em 2025 | R$ 198,04 bilhões, diferença zero |
| API do Siconfi | 60 declarações sorteadas (30 de 2016, 30 de 2025), 4 contas | 240 de 240 iguais |
| TCU, Decisão Normativa 213/2024 | 5.351 cidades, contra 2 do auditor | População igual em 99,2%; coeficiente igual, salvo escala estadual, em 99,2% |
| SIH, tabelas arquivadas do TabNet | Entradas e saídas por complexidade | Confirmam A03 |
| Lima e Leite; Litschig e Morrison | Texto completo | Ver seções 4 e A11 |
| Roesel; Blom-Hansen e coautores | Só os resumos | Compatíveis com o parecer |

- **Testes do projeto:** 70 de 73 passam, 1 é pulado e 2 dependem de um arquivo do IPS deixado fora do repositório de propósito. Os 12 da Fase VI e os 14 da VII passam, inclusive os que o auditor não conseguiu rodar.
- **Não verificado:** a extração original do DATASUS e do IBGE, a exportação completa do IPS, as fronteiras de eficiência, os sorteios dos rankings e da transição, e as decisões judiciais. Monasterio e Araujo e Mattos não foram relidos: os sites devolveram página de bloqueio.

## 3. Os achados, um a um

### A01. Os 88% (integralmente procedente; grave → moderada)

- **Reprodução:** 88,40% para todas as transferências e 73,13% para União mais Estados, em 5.569 cidades. Igual ao parecer.
- **A favor:** a frase do executivo (linha 53) está errada, e o relatório da Fase II (linha 110) usa a forma certa.
- **Contra a gravidade:** a diferença é quase toda Fundeb. Em 2025, União + Estados + Fundeb somam 87,2%. O Fundeb é formado sobretudo por impostos estaduais e por repasses da União e dos Estados. A frase erra na conta contábil, mas não na ideia de dependência.
- **O que faltou:** a conta bruta soma o Fundeb retido e o recebido. Descontadas as deduções, os 87,4% de 2025 viram 86,0%.
- **Correção:** "88% vem de transferências correntes; 73% diretamente da União e do Estado".

### A02. O sorteio local (parcialmente procedente; grave → moderada)

- **O código:** `fase6_analises.py`, linhas 157 a 165. Ele calcula a média do lado de cada cidade e embaralha essas médias no país todo. A descrição promete trocas dentro de cada limite e ano. O auditor leu certo: 337 de 802 cidades trocam de lado.
- **O que faltou ao auditor:** dizer para que lado o erro puxa. Simulei 600 vezes dados sem efeito, com a mesma dependência entre anos:

| Procedimento | Falso alarme (ideal: 5%) | p da receita | p da despesa | p do IPS |
|:---|---:|---:|---:|---:|
| Código do projeto | 0,0% | 0,045 | 0,238 | 0,720 |
| Troca dentro de limite e ano (auditor) | 5,7 a 6,7% | 0,0005 | 0,026 | 0,471 |
| Sinais por cidade (auditor) | 5,0 a 6,5% | 0,0005 | 0,020 | 0,499 |
| Trajetórias inteiras entre cidades de mesmo padrão | 3,8 a 5,8% | 0,005 | 0,122 | 0,393 |
| Erro agrupado por cidade | 5,3 a 5,5% | 0,0001 | 0,016 | 0,496 |

- **As alternativas do auditor são aceitáveis na prática,** embora a primeira ignore a ligação entre anos. A troca de trajetórias preserva essa ligação, mas só 664 das 802 cidades têm com quem trocar.
- **Leitura:** a receita resiste em todas. **A despesa não:** vai de 0,016 a 0,12 conforme um método igualmente defensável, e a 0,17 com uma linha por cidade. Dizer que a correção "muda a leitura da despesa" vai além do que os testes mostram.
- **Gravidade:** o teste é acessório e o erro é conservador. Nenhuma conclusão central depende dele.

### A03. Internações entre Estados (integralmente procedente; grave → moderada)

- **Reprodução:** somem 5.395,05 internações no destino. Em alta complexidade, os desvios somam 28.726,63 e o maior é 5.533,12. Idêntico.
- **O que faltou:** o erro também existe na origem. Os desvios de alta complexidade por cidade de residência somam 25.658.
- **Refiz a matriz** com ajuste separado por complexidade e sem o corte de `W > .05` (`fase4_sih.py`, linha 37). Todos os totais fecham.
- **Impacto nos custos:** o valor realocado passa de R$ 32,50 para R$ 32,65 bilhões. A mudança nos saldos soma R$ 1,14 bilhão em módulo; 20 cidades trocam de sinal, a maior mudança é de R$ 132 milhões, e a mediana é de 0,03% do gasto. As cidades de até 5 mil mudam R$ 1,17 por habitante.
- **Não muda:** 36,0% fora, 57,4% na alta complexidade e os mesmos 412 polos.
- **Gravidade:** importa para saldos de algumas cidades, não para a conclusão nacional.

### A04. Pessoal sobre despesa (integralmente procedente; moderada → leve)

- **Reprodução:** a média cai de 55,72% para 53,98%, e o efeito vai de −0,432 para −0,402 (−0,426 com o total inclusivo). Contei 8.933 linhas com pessoal intraorçamentário, contra 8.934 no parecer.
- **Impacto:** 1,7 ponto no nível. Sinal e conclusão ficam iguais.

### A05. Efeito na despesa (parcialmente procedente; grave mantida, por outro motivo)

![Efeito na despesa por modelo](resultados/fig_despesa.png)

- **Reprodução:** todos os coeficientes da tabela dele batem na segunda casa. Só o erro-padrão da despesa com região × ano difere (0,286 contra 0,300), sem explicação encontrada.
- **O instrumento é forte** (F de 1.334 no conjunto e 287 em 2019 a 2022, quando a LC 165 enfraqueceu os degraus). Isso não prova a exclusão.
- **A tendência tira confusão ou efeito real?** Pode tirar os dois:
  - Com um efeito constante e imediato, todos os modelos dariam o mesmo número. A diferença observada é de 0,83 (IC de 0,42 a 1,36). Essa hipótese simples está descartada.
  - Com efeito que chega em dois anos, a tendência derruba o número de 1,42 para 1,18, sem haver viés nenhum. Com acúmulo em quatro anos, a queda seria de 49%; a observada é de 37%.
  - Somando três anos de FPM, a despesa sobe +2,61 (EP 0,38) sem tendência e +1,83 (EP 0,43) com ela. Parte da queda apontada pelo auditor era atraso.
- **A origem da queda é a emenda entre períodos:**

| Resultado (10% de FPM) | Conjunto | Dentro dos períodos | Entre períodos |
|:---|---:|---:|---:|
| Receita | +2,92 | +2,35 | +3,88 |
| Despesa | +2,12 | +1,36 | +3,30 |
| Educação | +1,43 | +0,53 | +2,99 |
| Investimento | +6,13 | +2,25 | +12,47 |

- **Por que preocupa:** o conjunto fica acima dos dois períodos (1,62 e 0,81 na despesa). Na emenda mudaram o plano de contas (2018) e a regra de proteção (2019). Efeito lento também explicaria. Os dados não decidem, e os cortes em anos vizinhos dão quedas parecidas.
- **Antecipação:** o degrau de hoje "afeta" a despesa do ano anterior em +1,42 (p < 0,001). Some com o degrau anterior no modelo (+0,23; p = 0,44) ou com tendência (+0,11; p = 0,69). As duas explicações, persistência e confusão, continuam possíveis.
- **Limites falsos:** o pico fica no limite verdadeiro com e sem tendência (1,53 e 0,98, na forma reduzida). É o melhor argumento a favor de um efeito real.
- **Parte contábil:** o FPM bruto é 30,2% da receita. Só por soma, 10% a mais dariam cerca de +2,9%. A alta da receita mostra que o repasse entrou e não foi compensado; não é descoberta de comportamento.

### A06. O gasto 85% maior (integralmente procedente; grave → moderada)

- **Reprodução:** 84,76%, 11,26% e 2,14%, com os mesmos intervalos, e as demais linhas também.
- **Por que as duas quedas não são decomposição:**

| Controle acrescentado | Diferença | O que ele faz |
|:---|---:|:---|
| Nenhum | 84,8% | |
| FPM por habitante | 11,3% | Repete o tamanho: abaixo de 5 mil, é um valor fixo dividido pela população |
| **Só a população** | **2,7%** (−7 a +13) | Mostra que a queda não é específica do dinheiro |
| Receita por habitante | 2,1% | Repete o gasto: a mediana gasta 87% a 92% da receita em todas as faixas |
| Tributos próprios por habitante | 92,2% | A diferença aumenta |

- **Sem comparação possível:** 95% das pequenas recebem mais de R$ 2.389 de FPM por morador; 95% das de referência recebem menos de R$ 1.323. O 11,26% é projeção da reta, não comparação.
- **Prova por simulação:** criei dois mundos opostos. Em um, não existe custo extra e a cidade gasta o que recebe. No outro, todo o custo extra é inevitável. O controle por receita dá −0,2% e 5,1%; por FPM, 8,9% e 12,9%. O modelo não distingue um mundo do outro.

![Quatro diagramas causais possíveis](resultados/fig_diagramas.png)

| Diagrama | Hipótese | O que a queda significaria |
|:---|:---|:---|
| 1 | O custo por morador é tecnologicamente maior e a receita o acompanha | Nada: apaga um efeito real |
| 2 | A cidade gasta o que recebe | O caminho passa pelo dinheiro, mas o controle não mede quanto |
| 3 | As duas coisas | Sem variação do FPM que não venha do tamanho, não se separam |
| 4 | Capacidade de gestão não medida afeta receita e gasto | O controle cria um viés novo |

- **Pode-se dizer:** as pequenas gastam 80% a 90% a mais, em associação ajustada; receita e gasto andam juntos; escala e dinheiro não se separam aqui.
- **Não se pode dizer:** "88% da diferença vem do FPM", "com a mesma receita são tão eficientes", "o custo de escala é de 2%" ou "são 85% menos eficientes".
- **Robustez que faltava:** trocar a população por ano pelo Censo 2022 em todos os anos dá 85,5%. A quebra entre estimativas e Censo não explica a diferença.
- **Gravidade:** o projeto já avisa, no executivo e na Fase III, que não separa as duas causas. Falta retirar a frase "no custo por habitante, sim [são menos eficientes]" (Fase III, linha 14).

### A07. Placebos e testes múltiplos (integralmente procedente; moderada)

- **Reprodução:** 1 de 28 limites falsos com p < 0,05, no próprio FPM (−6%; p = 0,011). Não resiste à correção. As cinco janelas do salto instrumental batem.
- **O que o auditor não conseguiu rodar:** refiz o `rdrobust`. Receita: 0,0437 (p = 0,0025). Despesa: 0,0277 (p = 0,051). Iguais ao publicado. Tratar populações repetidas não muda (0,0024 e 0,053).
- **Famílias mais amplas:** juntando os três métodos fiscais (54 testes), 12 resultados resistem, entre eles receita e despesa em duas comparações. Nenhum vem do salto, o único previsto no projeto. A receita resiste na família do salto (18 testes), mas não na conjunta.
- **O salto em escala de 10%:** estimado diretamente, dá +2,5 na receita (EP 1,1) e +1,1 na despesa (EP 1,1; p = 0,34), abaixo dos 2,9 que o relatório obtém por divisão. A janela automática é menor.

### A08. Acúmulo nos limites (integralmente procedente; moderada → leve)

- **Reprodução:** todas as contagens batem, inclusive 182/537 em 2022 e os limites deslocados.
- **O ajuste para populações repetidas não muda nada:** p < 0,001 em 2007, 2010 e 2022; 0,64 em 2013; 0,14 em 2021.
- **Resta** publicar uma só definição de janela (Fase II usa 17 cortes; Fase VI, 15). A causa continua desconhecida, como o projeto já diz.

### A09. "Não melhora" e faixas do ranking (integralmente procedente; moderada)

- **Reprodução:** IPS +0,123 (EP 0,106); serviços +0,173 (EP 0,190); larguras de 26,57%, 13,47%, 27,48%, 79,63% e 27,59%; 21 posições fora do próprio intervalo no primeiro ranking.
- **Três coisas diferentes:**

| Resultado (10% de FPM) | Estimativa | Menor margem em que se poderia afirmar "igual" | Efeito que seria visto em 80% das vezes |
|:---|---:|---:|---:|
| IPS | +0,12 ponto | 0,30 (0,07 desvio) | 0,30 |
| Serviços municipais | +0,17 ponto | 0,48 (0,06 desvio) | 0,53 |
| Mortalidade infantil (por mil) | −0,32 | 0,76 (0,13 desvio) | 0,74 |
| Fatia administrativa | +0,04 p.p. | 0,21 p.p. | 0,30 p.p. |

- **Leitura:** há ausência de evidência de ganho. Há evidência contra ganhos grandes. **Só haveria evidência de "nenhum efeito" se alguém fixasse antes que 0,30 ponto é irrelevante,** e ninguém fixou. As margens acima foram calculadas depois e só servem de descrição.
- **Sem falta geral de poder:** o desenho vê efeitos de 0,07 desvio no IPS. Mas 10% de FPM também é pouco dinheiro, cerca de 2% a 3% da receita.

### A10. Coeficiente deduzido (integralmente procedente; moderada → leve)

- **Conferência ampla:** em 5.307 de 5.351 cidades, o deduzido é igual ao do TCU depois de um fator comum por Estado, de até 2,3%. Restam 44 diferenças acima de 1%: 33 no Amazonas, 6 no Maranhão e 5 em outros quatro Estados. Decisões judiciais ou mudanças durante o ano são explicações prováveis, não verificadas.
- **Impacto na Fase VI: praticamente nulo.** O fator comum some com o controle de Estado e ano. O projeto já avisava que o coeficiente era deduzido.
- **Limite:** só conferi 2025.

### A11. Fusões (integralmente procedente; grave mantida)

- **Reprodução com código próprio:** R$ 17,770 bilhões no papel; R$ 1,422 bilhão com receita; R$ 2,297 bilhões no décimo ano (faixa de 1,86 a 2,76); transição de R$ 0,65 bilhão; reversão com 2,899%.
- **São três contas diferentes,** não três estimativas da mesma coisa. A terceira supõe que os serviços não mudam; a segunda diz que eles custariam R$ 0,79 bilhão a mais.
- **Valor presente em 20 anos** (R$ bilhões, já descontada a transição):

| Se os serviços das fundidas… | Saldo no ano 10 | A 3% ao ano | A 5% | A 8% |
|:---|---:|---:|---:|---:|
| não mudam (projeto) | 2,30 | 31,3 | 25,8 | 19,9 |
| seguem a curva com receita | 1,51 | 19,5 | 16,0 | 12,1 |
| sobem 2% | 0,71 | 7,7 | 6,1 | 4,3 |
| sobem 2,9% | 0,00 | −2,9 | −2,8 | −2,7 |
| sobem 5% | −1,67 | −27,7 | −23,6 | −19,0 |

- **O limiar do auditor é otimista:** contando os primeiros anos e a transição, a economia some com alta de **2,6%**, não 2,9%.
- **Cobertura e qualidade:** elevar saúde e educação por morador ao nível da cidade que mais gasta em cada grupo custaria R$ 21,7 bilhões. Levar todos ao nível da sede reduziria R$ 4,0 bilhões, com corte nas absorvidas. São extremos, não previsões. A padronização de salários não pôde ser medida: falta base de servidores.
- **Dependência entre parâmetros:** reestimei tudo junto, sorteando Estados. No cenário com receita, a faixa quase não muda (0,89 a 2,13, contra 0,77 a 2,03). Na conta no papel, fica 1,6 vez mais larga. A crítica do auditor é correta, com efeito pequeno onde mais importa.
- **Resposta ao FPM:** as fundidas perderiam R$ 10,8 bilhões, 11,4% do que gastam. A economia realizável é 2,4%. A perda forçaria cortes muito maiores que o ganho de escala, e as cidades que recebem gastariam mais. Não há por que esperar queda no gasto municipal do país.
- **Câmara:** responde por um terço do ganho (R$ 0,78 bilhão), entra já no primeiro ano e passa do que a própria curva com receita indica (R$ 0,45 bilhão). Os mandatos em curso não entram na conta.

### A12. Contiguidade (integralmente procedente; moderada → leve)

- **Reprodução:** 3 de 828 grupos sem contato (sedes em Nazária, Jundiá do RN e Erebango); na PEC, 27 sem borda e 3 sem contato. Nenhum mistura Estados.
- **Contagem repetida:** somar todas as linhas dá R$ 5,90 bilhões; só as sedes, R$ 2,30 bilhões. É um risco para quem reutilizar a tabela, não um erro no relatório.

### A13. Pesos e bases (integralmente procedente; moderada → leve)

- **Reprodução:** 1.355, 1.502 e 1.786 cidades com perda acima de 20%; 5.511, 48 e 11 declarações; 174 mudanças de faixa.
- **Prova mais forte que a do auditor:** ele achou queda mínima de 27,79% com um limite frouxo. O pior caso exato, em todos os seis critérios e em toda a faixa de custo de escala, é de **32,98%**. Vale só para esses critérios.
- **A ordem da normalização** muda o extremo em 0,2 ponto.

### A14. Manifesto (parcialmente procedente; leve)

- **O auditor viu só um terço.** Ele conferiu 410 de 1.069 arquivos e achou 1 diferença. Com a cópia completa, 1.066 conferem e 3 diferem: `README.md`, `CITATION.cff` e `LICENSE`.
- **Explicação:** são exatamente os três arquivos alterados no último commit. O manifesto não foi refeito. Os 1.066 restantes, com todos os dados e códigos, estão íntegros.

## 4. Erros e omissões do auditor que consegui demonstrar

- **A14:** contagem incompleta das divergências (1 em vez de 3), com a limitação declarada por ele.
- **A05:** atribuiu a queda à tendência, sem testar que ela não ocorre dentro de 2014 a 2018 nem somar os atrasos.
- **A02:** não disse que o erro do projeto é conservador.
- **A11:** o limiar de 2,899% ignora transição e anos iniciais. E confirmou os 7,4% e 11,1% de Lima e Leite sem notar que o mesmo quadro traz a despesa total e outras três áreas.
- **A06:** não mostrou que a população sozinha produz a mesma queda. A tabela dele, lida sem o texto, convida à decomposição que ele mesmo desautoriza.
- **Gravidade:** quatro dos seis achados "graves" têm impacto demonstrado moderado.

**Não demonstrei** nenhum erro de cálculo dele. A independência que ele declara é real na estimação e limitada nos dados, como ele próprio informa.

## 5. As conclusões do projeto, reclassificadas

| Classe | Conclusões |
|:---|:---|
| **Fatos descritivos reproduzidos** | 2,0% da população e 10,1% do FPM; acúmulo acima dos limites em 2007, 2010 e 2022; 36% das internações fora e 412 polos; dependência de 88% em transferências correntes |
| **Associações robustas** | Gasto por morador 80% a 90% maior até 5 mil habitantes; posição típica do IPS varia por 27% da lista, dadas as hipóteses |
| **Causais identificados** | Só a direção: mais FPM eleva a receita entre 8,5 e 61 mil habitantes, sem compensação visível |
| **Causais provisórios** | Alta da despesa (1,1% a 2,6%); alta de investimento; administração no ritmo do resto |
| **Simulações condicionais** | Perdas com outras regras; 1.355 cidades; todas as contas de fusão, compartilhamento e polos |
| **Hipóteses não testadas ou sem resposta** | Desperdício ou eficiência; efeito abaixo de 8,5 mil habitantes; causa do acúmulo; ausência total de efeito social |
| **Refutadas** | "88% vêm da União e do Estado"; "a matriz respeita os dois totais" (Fase IV, linha 40); "trocas dentro de limite e ano" (Fase VI) |

- **Permanecem:** fatos descritivos, diferença de gasto como associação, direção da receita, perda das pequenas nos critérios testados.
- **Exigem reformulação:** despesa (+2,1%), "não melhora", "mais ou menos eficientes", a frase dos 88% e a comparação com Lima e Leite.
- **Retirar até haver nova evidência:** o valor único de R$ 2,3 bilhões no resumo e a leitura de que a referência externa o confirma por baixo.

## 6. Onde está o resto

- `matriz_contraditorio.md` e `.csv`: os 14 achados com evidências, veredito e pendências.
- `novos_problemas.md`, `plano_de_correcoes.md`, `divergencias_nao_resolvidas.md`.
- `codigo/` e `resultados/`: contas e saídas. `LEIAME.md` explica como repetir.
