# Matriz de resolução das 22 correções

C01 a C22 seguem a ordem do plano do contraditório. A01 a A14 são os achados do parecer; N1 a N11, os do contraditório.

- **Implementada e validada:** 20
- **Implementada parcialmente:** 1 (C21)
- **Bloqueada por ausência de dados:** 0 (C19 e C20 foram desbloqueadas em 30/12/2026)
- **Encerrada por limitação metodológica:** 1 (C12: investigada, mas o problema de identificação continua aberto)
- **Desnecessária:** 0

"Implementada" quer dizer que o texto, o cálculo e o teste mudaram. **Não quer dizer que o problema científico foi resolvido:** C11 e C13 mostram melhor uma limitação que continua existindo.

| Correção | Achados | Tipo | O que era | Situação | Resultado e evidência | Onde no código | Teste |
|:---|:---|:---|:---|:---|:---|:---|:---|
| C01 | A01 | Comunicação | Corrigir a frase dos 88% | Implementada e validada | 73,1% vêm direto da União e do Estado; 88,4% somam todas as transferências. Corrigido no executivo e na Fase II | `fase2_analises.uniao_e_estado`; `executivo_relatorio.py` | test_C01 |
| C02 | A09 | Comunicação | Trocar 'não melhora' por 'não detectada', com intervalo | Implementada e validada | Executivo, README, painel e Fases VI e VII. Quadro com o menor efeito visível e a margem de equivalência | `fase6_pos_auditoria.equivalencia` | test_linguagem |
| C03 | A06 | Comunicação | Retirar 'menos eficientes' | Implementada e validada | Os 85% ficam como associação. A Fase III passa a dizer que a eficiência não está identificada | `fase3_relatorio.py` | test_linguagem |
| C04 | A11 | Contábil e conceitual | Retirar o valor único das fusões | Implementada e validada | Seis contas separadas no executivo, na Fase VII e no painel | `fase7_pos_auditoria.metricas` | test_C04 |
| C05 | N2 | Bibliográfico | Citar Lima e Leite por inteiro | Implementada e validada | Todas as áreas publicadas, com as duas sem efeito detectado. Retirada a frase que usava o estudo como apoio | `fase7_pos_auditoria.emancipacoes` | test_C05 |
| C06 | A03, N10 | Computacional | Matriz interestadual por complexidade | Implementada e validada | Totais fecham em todas as cidades, na origem e no destino. **Validada nos totais; os pares continuam estimativa** e só 63% caem no lugar certo | `fase4_sih.interestadual` e `margens` | test_C06 (2) |
| C07 | A03 | Computacional | Refazer as simulações de polos | Implementada e validada | Saldos mudam até 1,8% no total de cada regra; os 412 polos são os mesmos | `fase7_polos.py` (sem mudança de código) | test_fase7 |
| C08 | A02, N7 | Inferência | Refazer o sorteio local | Implementada e validada | Trajetórias inteiras dentro de limite e ano. O p da despesa vai de 0,24 a 0,12. As quatro formas são publicadas | `fase6_analises.aleatorizacao` | test_C08 (2) |
| C09 | A04 | Contábil e conceitual | Pessoal no mesmo perímetro da despesa | Implementada e validada | Efeito na fatia de −0,43 a −0,40 p.p. | `fase6_dados.base_fiscal` | test_C09 |
| C10 | A14 | Computacional | Refazer o manifesto | Implementada e validada | Gerado por programa depois da última edição, com opção de conferência | `code/gerar_manifesto.py` | `--conferir` |
| C11 | A05, N1 | Identificação | Publicar a família de modelos da despesa | Implementada e validada | 28 especificações, dentro e entre períodos, defasagens, limites de inferência. **O problema de identificação continua aberto** | `fase6_pos_auditoria.familia` | test_C11 |
| C12 | A05, N1 | Identificação | Investigar a emenda de 2018 e 2019 | Encerrada por limitação metodológica | Além dos testes anteriores, a virada foi examinada ano a ano. Nenhuma das duas se distingue das demais; resposta lenta, troca contábil e proteção não se separam | `fase6_pos_auditoria.entre_periodos`, `fechamento/c12_viradas.py` | test_C11, test_C12 |
| C13 | A06, N3 | Identificação | Não usar receita ou FPM como decomposição | Implementada e validada | Seção 3.1 da Fase III: suporte, identidade, mundos simulados e quatro histórias causais | `fase3_pos_auditoria.py` | test_linguagem |
| C14 | A11, N5, N6 | Metodológica | Valor presente, reestimação conjunta, Câmara após o mandato | Implementada e validada | Dois limiares: 2,9% no 10º ano; 2,2% a 2,7% em valor presente | `fase7_pos_auditoria.py` | test_C04 |
| C15 | A07, A09 | Inferência | Declarar famílias de testes e margens antes | Implementada e validada | Famílias e protocolo prontos. Quem mantém o projeto decidiu não adotar margem: nada é declarado igual, e H3 deixa de ser testada | `protocolo_prospectivo.md`, `fechamento/relatorio.md` | test_C15 |
| C16 | A08, A13 | Metodológica | Uniformizar pesos, denominadores e janela | Implementada e validada | Menor queda de 41,77% a 41,89%; três denominadores publicados; Fases II e VI com a mesma janela | `fase7_fpm.sorteio_pesos`; `fase2_analises.py` | test_C16 |
| C17 | A12 | Metodológica | Uma linha por unidade fundida | Implementada e validada | Tabela `fusao_unidades`, com chave única | `fase7_pos_auditoria.unidades` | test_C17 |
| C18 | A10 | Novos dados | Anexos do TCU de 2014 a 2022 | Implementada e validada | Estava bloqueada; as planilhas oficiais foram obtidas. 99,6% a 99,9% iguais de 2014 a 2022, e o resultado não muda com o coeficiente oficial | `tcu.py`; `raw/tcu/` | test_C18 |
| C19 | A11 | Novos dados | Rais e custos de deslocamento | Implementada e validada | Rais 2024: 3,9% dos permanentes administrativos saem por ano, dentro da suposição de 2% a 5%. Padronização salarial e deslocamento são contas condicionais. O critério de cobertura foi restrito a permanentes depois de o original falhar (75% contra 80%) | `novos_dados/rais_analise.py`, `deslocamento.py` | test_C19 (3) |
| C20 | A09 | Novos dados | Ideb por ano | Implementada e validada | Ideb de 2015 a 2021 na mesma cidade, exploratório. Efeito não detectado: +0,026 (anos iniciais) e +0,028 (finais) para 10% a mais de FPM, p de Holm 0,12 e 0,15 | `novos_dados/ideb_fpm.py` | test_C20 (3) |
| C21 | A05, A07 | Teste adicional | Reservar dados futuros para confirmar | Implementada parcialmente | Sem contas de 2026. A população de 2026 foi testada antes de qualquer conta e ainda herda o acúmulo do Censo 2022: o FPM de 2027 também não serve | `protocolo_prospectivo.md`, `fechamento/c21_populacao_2026.py` | test_C21 |
| C22 | A03 | Teste adicional | Testar as somas na matriz real | Implementada e validada | Confere as 27 UFs, duas complexidades e os dois lados, com os dados reais | `test_pos_auditoria.py` | test_C06 (2) |
