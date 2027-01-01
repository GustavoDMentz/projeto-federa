# Fichas dos municípios

Um PDF de duas páginas para cada um dos 5.571 municípios: quem mora, dinheiro da prefeitura, progresso social, rankings com intervalo, serviços em outras cidades, Ideb e simulações do FPM. Veja um exemplo: [Porto Alegre](fichas/RS/porto-alegre-rs.pdf).

**Escolha o Estado** e depois a cidade:

| Estado | Fichas |
|:---|---:|
| [Acre](estados/AC.md) | 22 |
| [Alagoas](estados/AL.md) | 102 |
| [Amapá](estados/AP.md) | 16 |
| [Amazonas](estados/AM.md) | 62 |
| [Bahia](estados/BA.md) | 417 |
| [Ceará](estados/CE.md) | 184 |
| [Distrito Federal](estados/DF.md) | 1 |
| [Espírito Santo](estados/ES.md) | 78 |
| [Goiás](estados/GO.md) | 246 |
| [Maranhão](estados/MA.md) | 217 |
| [Mato Grosso](estados/MT.md) | 142 |
| [Mato Grosso do Sul](estados/MS.md) | 79 |
| [Minas Gerais](estados/MG.md) | 853 |
| [Pará](estados/PA.md) | 144 |
| [Paraíba](estados/PB.md) | 223 |
| [Paraná](estados/PR.md) | 399 |
| [Pernambuco](estados/PE.md) | 185 |
| [Piauí](estados/PI.md) | 224 |
| [Rio de Janeiro](estados/RJ.md) | 92 |
| [Rio Grande do Norte](estados/RN.md) | 167 |
| [Rio Grande do Sul](estados/RS.md) | 497 |
| [Rondônia](estados/RO.md) | 52 |
| [Roraima](estados/RR.md) | 15 |
| [Santa Catarina](estados/SC.md) | 295 |
| [São Paulo](estados/SP.md) | 645 |
| [Sergipe](estados/SE.md) | 75 |
| [Tocantins](estados/TO.md) | 139 |

**No computador:** depois de baixar o repositório, abra `relatorios/fichas/indice.html` e digite o nome da cidade. Funciona sem internet.

> **Antes de citar.** Nada aqui mostra irregularidade de nenhum município nem mede a qualidade da gestão. Nos rankings, leia o intervalo, nunca a posição sozinha. As outras regras do FPM são simulações, não previsões nem propostas.

- **"Sem dado" e traço** são valores que a fonte não tem. A seção "O que falta nesta ficha" diz o motivo.
- **Ficam fora** os 57 indicadores do IPS, por direitos reservados, e a economia de fusões por cidade, que o estudo não consegue prever.
- **Refazer:** `python3 -I code/run_fichas.py`, que também monta um caderno em PDF por Estado, com índice clicável. Conferir com as tabelas: `python3 -I code/tests/test_fichas.py`.

Dados da versão de 30/12/2026 (f353731). Textos em CC BY 4.0 e dados em ODbL 1.0: cite o Projeto Federa e a fonte original.
