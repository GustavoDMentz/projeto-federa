# Novos dados: Ideb por ano, Rais e deslocamento (C19 e C20)

30/12/2026. As regras foram escritas antes dos resultados (`especificacoes_antes_dos_resultados.md`), menos o critério da Rais, trocado em `especificacoes_adendo_1.md` (hash e hora em `especificacoes_registro.txt`). O registro é local: nenhum terceiro atesta a hora.

| Correção | Antes | Agora |
|:---|:---|:---|
| C20, Ideb por ano | Bloqueada | **Feita, como análise exploratória.** Efeito não detectado |
| C19, deslocamento | Bloqueada | **Feita.** Tempo e tarifa até a nova sede |
| C19, transição e salários | Bloqueada | **Feita, com critério trocado depois da falha.** Taxa de saída medida; salários viram conta condicional |

As outras correções incompletas não entraram: C12 é limite de identificação, C15 é decisão de quem mantém o projeto e C21 depende de contas futuras.

## C20. Mais FPM e Ideb na mesma cidade

Rede municipal, 2015 a 2021. Pontos do Ideb (0 a 10) para 10% a mais de FPM.

| Teste principal | Efeito | IC de 95% | p | p de Holm | Menor efeito detectável | Cidades |
|:---|---:|:---:|---:|---:|---:|---:|
| Anos iniciais | +0,026 | −0,001 a 0,053 | 0,061 | 0,122 | 0,039 | 2.753 |
| Anos finais | +0,028 | −0,010 a 0,067 | 0,152 | 0,152 | 0,055 | 1.991 |

**Leitura:** efeito não detectado. Isso não prova que seja zero: os intervalos admitem um ganho pequeno, de até 0,05 a 0,07 ponto.

**O que aponta para efeito positivo.** De 16 recortes secundários, 5 têm p abaixo de 0,05, todos positivos:

| Recorte | Efeito | p |
|:---|---:|---:|
| Anos finais, 2009 a 2021 | +0,033 | 0,003 |
| Anos finais, sem 2021 | +0,049 | 0,011 |
| Anos iniciais, exposição de quatro anos | +0,033 | 0,033 |
| Anos iniciais, 2009 a 2021 | +0,018 | 0,039 |
| Anos iniciais, erro agrupado por Estado | +0,026 | 0,047 |

Eles não têm correção para vários testes. Servem para formular hipótese, não para concluir.

**O que aponta contra.** Só dentro dos períodos, ou com reta própria por cidade, o efeito cai e não se distingue de zero: +0,007 e +0,012 nos anos iniciais; +0,022 e +0,019 nos finais. Como na despesa, parte da variação vem da comparação entre 2014-18 e 2019-22.

**Testes de validade.** Os seis têm p acima de 0,05: FPM do biênio seguinte, rede estadual da mesma cidade e chance de ter Ideb. São testes fracos. Nos anos iniciais, o FPM **futuro** dá +0,024 (p 0,26), quase o tamanho do efeito principal, só que impreciso.

**Conferência.** Os dois arquivos do Inep têm o MD5 publicado. O Ideb é igual a nota vezes rendimento nos 271.499 casos, salvo arredondamento. Outra implementação, com outra curva de população, deu +0,028 e +0,029. Um efeito plantado de 0,1 foi recuperado.

## C19. Deslocamento até a nova sede

Cenário "todas até 5 mil habitantes", 1.067 cidades absorvidas. Rede de transporte público do IBGE, 2016.

| Medida | Valor |
|:---|---:|
| Cidades com caminho até a sede | 953 (91% da população) |
| Com ligação direta | 501 |
| Tempo mediano; 10% levam mais que | 50 min; 160 min |
| População a mais de 1 hora; de 2 horas | 39%; 17% |
| Tarifa mediana, só ida, em reais de 2025 | R$ 15,58 |
| **Uma** ida e volta por morador | R$ 156 milhões |

- O último valor não é custo anual: ninguém mediu quantas viagens seriam feitas.
- Com baldeação, a conta soma só o tempo dentro dos veículos, sem a espera. O tempo real é maior.
- Os tempos são os mínimos de 2016. Em 16 cidades eles implicam mais de 100 km/h em linha reta, o que sugere erro na base. Ficaram na conta e estão em `deslocamento_municipios.csv`.
- As 114 cidades sem caminho não têm transporte público registrado até a sede. A situação delas pode ser pior.

## C19. Rais: transição e salários

Li os 88 milhões de vínculos de 2024, sem identificação de pessoas, e somei 9 milhões de vínculos municipais por cidade.

**O critério mudou depois da falha.** O original comparava o total de servidores com a Munic 2024 e exigia 80% de cidades entre 0,67 e 1,5 vez: deu **75,0%** e reprovou. Os permanentes batiam em 93,8% das cidades; a diferença estava em temporários e comissionados. Como as contas usam só permanentes, o mantenedor aceitou o critério restrito a eles. Já se sabia que ele passaria; não se conhecia nenhuma taxa ou salário.

| Grupos até 5 mil | Rais | Munic | Cidades entre 0,67 e 1,5 |
|:---|---:|---:|---:|
| Permanentes | 524.793 | 518.161 | 93,8% |
| Comissionados e sem vínculo permanente | 147.953 | 278.844 | 28,6% |

### Saídas e idade, 2024

| Permanentes | Saída ao ano | A pedido | Aposentadoria | Morte | Com 60 anos ou mais |
|:---|---:|---:|---:|---:|---:|
| **Administrativos, grupos até 5 mil (principal)** | **3,9%** | 2,5% | 1,2% | 0,2% | 8,9% |
| Todos, grupos até 5 mil | 3,8% | 2,2% | 1,4% | 0,2% | 10,1% |
| Administrativos, todas as cidades válidas | 3,4% | 1,8% | 1,3% | 0,2% | 14,2% |

- **A suposição do projeto, 2% a 5% ao ano, contém a taxa medida.** Só com cidades que passam também no critério original, a taxa é 4,0%.
- Trocar a suposição pela taxa medida quase não muda a economia simulada de administração e Câmara no 10º ano: de R$ 2,30 para R$ 2,32 bilhões. Se só contassem aposentadoria e morte (1,4%), seria R$ 2,15 bilhões. **Continua sendo o cenário de serviços fixos, e não uma previsão.**
- É um ano só. "A pedido" inclui quem trocou de prefeitura. Outros 4,1% saíram por motivos que não contei, como dispensa.
- Temporários e comissionados, mal cobertos, ficaram fora. Eles podem sair mais rápido.

### Padronização salarial

Custo anual de igualar a remuneração por hora contratada, por família de ocupação, dentro de cada grupo. Reais de 2024, sem encargos. Cobre 721 dos 828 grupos (87% da população).

| Regra | Todas as famílias com par | Só famílias com 3 ou mais pessoas em cada cidade |
|:---|---:|---:|
| Todos ao maior valor do grupo | R$ 3,6 bi (23% da folha comparada) | R$ 1,8 bi (17%) |
| Ao valor da sede, sem reduzir ninguém | R$ 1,1 bi (7%) | R$ 0,57 bi (5%) |
| Ao valor da sede, subindo e descendo | R$ 0,50 bi (3%) | R$ 0,19 bi (2%) |

- São contas condicionais. Nenhuma lei citada aqui obriga a escolher uma regra, e o projeto não estima qual ocorreria.
- **A ordem de grandeza importa:** igualar pelo teto custaria mais que a economia simulada; pela sede, sem reduzir ninguém, perto de metade dela. Os valores **não** podem ser subtraídos um do outro: anos, cobertura e efeitos das saídas são diferentes.
- A regra do maior valor tende a exagerar: a maior média do grupo carrega erro de registro, tempo de casa e gratificações. A Rais não separa isso.

**Conferência.** Recontei a região Norte com código separado: 449 de 449 cidades iguais. As demais regiões tiveram só a conferência de integridade do arquivo. A taxa principal e os três custos de "todas as famílias com par" foram refeitos com outro código e deram iguais.

## Fontes
- Inep, Ideb 2025 por município: `download.inep.gov.br/ideb/resultados/divulgacao_anos_{iniciais,finais}_municipios_2025.zip`
- Ministério do Trabalho, Rais 2024, vínculos públicos: `ftp.mtps.gov.br/pdet/microdados/RAIS/2024/`
- IBGE, Munic 2024: `ftp.ibge.gov.br/Perfil_Municipios/2024/Base_de_Dados/`
- IBGE, Ligações Rodoviárias e Hidroviárias 2016: `geoftp.ibge.gov.br/organizacao_do_territorio/redes_e_fluxos_geograficos/`

## Repetir
Código em `code/novos_dados/`, tabelas em `processed/novos_dados/`.
- **Sem baixar nada:** `ideb_fpm.py` e `ideb_conferir.py`.
- **Do começo:** pôr as planilhas do Inep em `raw/novos_dados/ideb/`, a do IBGE em `distancia/ligacoes2016.xlsx` e a Munic em `rais/munic2024.xlsx`; rodar `ideb_ler.py` e `deslocamento.py`. Para a Rais (3,6 GB), `rais_baixar.sh`, `rais_agregar.py REGIAO` (precisa de `py7zr`), `rais_analise.py`, `rais_diagnostico.py`, `rais_conferir.py` e `rais_conferir_contas.py`.
- Os arquivos brutos ficam fora do repositório; hashes em `manifest/fora_do_repositorio.csv`. As somas por ocupação e idade também, porque têm células com menos de três pessoas.
