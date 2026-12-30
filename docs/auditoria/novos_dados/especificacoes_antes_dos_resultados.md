# Especificações registradas antes dos resultados (C19 e C20)

Escrito em 30/12/2026. O hash e a hora estão em `especificacoes_registro.txt`.

**O que já se conhecia ao escrever:** todos os resultados fiscais e sociais do projeto; a contagem de cidades com Ideb por ano; as colunas da Rais, da Munic 2024 e das ligações do IBGE. **O que não se conhecia:** qualquer relação entre Ideb e FPM, e qualquer número da Rais por cidade.

Todos os resultados são **exploratórios**. Os anos do Ideb usados já passaram, e o desenho "mesma cidade" foi acrescentado ao projeto depois de ver outros resultados.

## C20. Ideb e FPM na mesma cidade

- **Dado:** planilhas do Ideb 2025 do Inep, por município. Rede **municipal**, que é a paga pela prefeitura.
- **Anos principais:** 2015, 2017, 2019 e 2021. É a janela 2014 a 2022 do projeto; 2023 e 2025 ficam fora porque a população de referência de 2023 em diante carrega coeficientes por decisão judicial ou o acúmulo do Censo.
- **Exposição:** média, no ano do Ideb e no anterior, do dente de serra, do log do coeficiente e do log da população. Exige os dois anos e nenhuma nota judicial.
- **Modelo:** o de `fase6_pos_auditoria.estimar`: efeito fixo de cidade, Estado por ano, curva da população com 6 graus, dente de serra como instrumento, erro agrupado por município, cidades com população média de 8.490 a 61.128.
- **Unidade:** pontos do Ideb (0 a 10) para 10% a mais de FPM.
- **Dois testes principais:** Ideb dos anos iniciais e dos anos finais. Holm nos dois.
- **Secundários, todos publicados:** nota e rendimento em separado; exposição de quatro anos; sem 2021 (pandemia, aprovação automática e menos alunos na prova); só dentro de 2014-18 e 2019-22; reta própria; 2009 a 2021; erro por Estado e troca de sinais entre Estados.
- **Testes de validade:** (1) degrau do biênio seguinte sobre o Ideb de hoje, com o degrau de hoje no modelo; (2) rede **estadual** da mesma cidade, que a prefeitura não paga; (3) se o FPM muda a chance de a cidade ter Ideb.
- **Leitura fixada:** só se fala em indício de efeito se p de Holm < 0,05 **e** nenhum teste de validade dos resultados principais tiver p < 0,05. Sem isso, o texto é "não detectado", com intervalo e menor efeito detectável (2,8 erros-padrão). Não se afirma "igual": a margem de equivalência não foi definida (C15).

## C19. Rais, transição, salários e deslocamento

- **Dado:** Rais 2024, vínculos públicos sem identificação, lidos por fluxo e somados por cidade. Naturezas jurídicas municipais: 1031, 1066, 1120, 1155, 1180, 1244, 1279 e 1333. Células com menos de 3 vínculos não saem em tabela.
- **Cenário:** fusões "todas até 5 mil habitantes" da Fase VII, sem mudar os grupos.

**Critério para usar a Rais (fixado antes):** a cidade é válida se os vínculos ativos em 31/12 ficam entre 0,67 e 1,5 vez o total de servidores da Munic 2024 (direta e indireta, sem estagiários). Só se mede transição e salário se pelo menos **80%** das cidades dos grupos forem válidas. Abaixo disso, a C19 continua bloqueada nessa parte. Conferência adicional, sem poder de veto: folha da Rais (13,33 meses) sobre a despesa de pessoal da DCA.

1. **Transição.** Efetivos: tipos de vínculo 10, 15, 30 e 31. Saída: pedido, posse em outro cargo, morte ou aposentadoria (motivos 21, 22, 60 a 64, 70 a 82). Taxa = saídas / (ativos em 31/12 + saídas). Principal: ocupações administrativas (CBO 41, 42, 2521, 2522, 2524, 3511, 3513, 3514, 3515). Compara-se com a suposição atual, 2% a 5% ao ano, e refaz-se a economia do 10º ano com a taxa medida, sem trocar mais nada.
2. **Idade.** Parcela dos efetivos com 55 e 60 anos ou mais.
3. **Padronização salarial.** Remuneração média por hora contratada, por família de ocupação (CBO de 4 dígitos), efetivos ativos em 31/12. Custo anual, em 13,33 salários e sem encargos, de levar cada família (a) ao maior valor do grupo e (b) ao valor da sede. É conta condicional, não previsão.
4. **Deslocamento.** Menor tempo entre cada cidade absorvida e a nova sede na rede de transporte público do IBGE (Ligações Rodoviárias e Hidroviárias 2016), direto ou com baldeação, e a tarifa do mesmo caminho. Sem número de viagens não há custo total: só o custo de **uma** ida e volta por morador.
5. Nenhum destes números entra no resumo do projeto como previsão de economia ou custo.
