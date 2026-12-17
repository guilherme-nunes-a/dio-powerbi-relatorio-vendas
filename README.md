# Relatório gerencial de vendas no Power BI — desafio DIO

Segundo desafio da Formação Power BI Analyst da DIO: um relatório de vendas de duas páginas em que a navegação é feita por botões, indicadores e um segmentador, e não pelas abas do Power BI.

![Navegação pelo relatório](docs/img/navegacao.gif)

## Em 30 segundos

O desafio pedia um relatório mais elaborado em cima da base Financial Sample, com estrutura definida, botões de navegação, segmentador com botão de imagem e indicadores para trocar o visual de um mesmo assunto. A pergunta que guiou a montagem foi: **quem vende mais é quem dá mais lucro?**

| | |
|---|---|
| **De onde parti** | Planilha `Financial Sample.xlsx` (700 linhas de vendas por segmento, país e produto, set/2013 a dez/2014) |
| **O que construí** | Relatório com 2 páginas (Vendas e Lucro), 4 botões que trocam visuais por indicadores, botão de imagem que limpa o filtro de período e navegação lateral entre as páginas |
| **O que o relatório mostrou** | O governo traz 44% das vendas, mas 67% do lucro. As grandes empresas compram US$ 19,6 mi e ainda assim dão prejuízo de US$ 615 mil. O Paseo é o produto que mais dá lucro (US$ 4,8 mi) |
| **Como sei que os números estão certos** | Uma consulta DAX compara nove números do relatório com a soma direta da planilha (todos batem), e um teste em Python confere os campos, os botões e as tabelas deste README |

> Base pública de exemplo da Microsoft. Os dados são fictícios.

## As páginas

**Página 1 — Vendas.** Cinco cartões (vendas, unidades, descontos, custo e lucro), vendas por mês, vendas por segmento, por produto e por país. No topo, o filtro de período e o botão de imagem que limpa esse filtro.

![Página 1](docs/img/pagina-1.png)

Os botões no canto de dois gráficos trocam o visual sem sair da página: o segmento aparece em **barras** ou **rosca**, e o país em **blocos** (treemap) ou **mapa**.

![Página 1 com os visuais alternativos](docs/img/pagina-1-alternativa.png)

**Página 2 — Lucro.** Cartões de lucro e margem, uma árvore de decomposição que abre o lucro por país, segmento e produto, uma cascata que mostra como cada segmento soma (ou tira) do lucro total e o lucro por produto. O filtro de ano fica em botões no topo.

![Página 2](docs/img/pagina-2.png)

## Como a navegação funciona

| Elemento | Onde | O que faz |
|---|---|---|
| Botões "Vendas" e "Lucro" | Barra lateral das duas páginas | Navegação de página. O botão da página atual fica destacado |
| "Barras" / "Rosca" | Gráfico de vendas por segmento | Indicadores do grupo **Segmento**: cada um mostra um visual e esconde o outro |
| "Blocos" / "Mapa" | Gráfico de vendas por país | Indicadores do grupo **País**, no mesmo esquema |
| Ícone de funil com X | Ao lado do filtro de período | Imagem ligada ao indicador **Limpar período**, que zera só o segmentador de data |

Os indicadores de troca de visual foram configurados para mexer só nos dois visuais do grupo e sem dados. Assim, trocar barras por rosca não desfaz o período escolhido. O de limpar faz o contrário: mexe só nos dados do segmentador e não esconde nada.

No Power BI Desktop, os botões precisam de Ctrl + clique. No modo de leitura, o clique simples funciona.

## O que mudei em relação à aula

- **Cartões sem repetição.** No relatório da aula, o cartão de descontos aparece duas vezes. Aqui são cinco medidas diferentes: Vendas, Unidades vendidas, Descontos, Custo e Lucro.
- **Medidas explícitas.** As medidas ficam na tabela `_Medidas`, cada uma com descrição. Os visuais não usam a soma automática das colunas.
- **Lucro por segmento em cascata, não em treemap.** O treemap não desenha valor negativo, e o prejuízo das grandes empresas sumiria do gráfico. Na cascata, ele aparece como a única barra que desce, em laranja.
- **Tudo em português.** A planilha vem em inglês. Segmentos, países e nomes de campo são traduzidos no Power Query, para o relatório não misturar idiomas.
- **Cores com significado.** Um tema próprio (`TemaRelatorio.json`) segue o azul-marinho e o verde-azulado da página. O laranja fica reservado para prejuízo.
- **Visuais nativos.** A aula usa dois visuais da AppSource (Chiclet Slicer e Radar Chart). Aqui o filtro de ano é o segmentador nativo em botões, e o radar deu lugar às barras de lucro por segmento. Quem abrir o arquivo não precisa instalar nada.

## Tratamento dos dados

Feito no Power Query:

- A coluna de vendas vem da planilha como `" Sales"`, com um espaço no começo, e é renomeada para `Sales`.
- Cada coluna recebe o tipo certo (texto, número, data).
- Uma coluna nova, **Mês** (primeiro dia do mês), para o eixo do gráfico de área.
- Segmentos e países são traduzidos (Government vira Governo, Enterprise vira Grandes empresas, e assim por diante), e as colunas que aparecem no relatório ganham nome em português (Segmento, País, Produto, Data, Ano).
- As colunas de valor (vendas, custo, lucro…) ficam escondidas. O relatório usa só as medidas.

## Conferência dos números

Soma direta da planilha. O arquivo `powerbi/conferencia.dax` compara esses valores com o relatório, e `tests/test_relatorio.py` confere estas tabelas contra a planilha.

| Indicador | Valor (US$) |
|---|---:|
| Vendas | 118.726.350,26 |
| Descontos | 9.205.248,24 |
| Custo (COGS) | 101.832.648,00 |
| Lucro | 16.893.702,26 |
| Vendas de 2014 | 92.311.094,75 |

| Segmento | Vendas (US$) | Lucro (US$) |
|---|---:|---:|
| Governo (Government) | 52.504.260,67 | 11.388.173,17 |
| Pequenas empresas (Small Business) | 42.427.918,50 | 4.143.168,50 |
| Grandes empresas (Enterprise) | 19.611.694,38 | -614.545,62 |
| Médias empresas (Midmarket) | 2.381.883,08 | 660.103,07 |
| Parceiros de canal (Channel Partners) | 1.800.593,64 | 1.316.803,14 |

## Publicação

O desafio pede para publicar o relatório no Power BI Service. Isso exige uma conta corporativa ou de escola no Power BI, que eu não tenho. Por isso, a entrega traz o projeto salvo em dois formatos (`.pbix` para abrir direto e PBIP para ver as mudanças no Git) e o GIF do topo, que mostra a navegação funcionando.

## Como abrir

O jeito mais simples é abrir `powerbi/RelatorioVendas.pbix` no Power BI Desktop. Para o mapa aparecer, marque "Usar visuais de Mapa e Mapa Preenchido" em Arquivo > Opções > Global > Segurança.

Para abrir o projeto em PBIP:

1. Clone o repositório.
2. Abra `powerbi/RelatorioVendas.pbip` no Power BI Desktop.
3. Se a pasta for diferente de `C:\Users\user\Documents\dio-powerbi-relatorio-vendas\`, ajuste o parâmetro **PastaProjeto** em Transformar dados e clique em Atualizar.

Para rodar o teste: `pip install pandas openpyxl pytest` e depois `python -m pytest tests/`.

## Arquivos

```
dados/Financial Sample.xlsx    base do curso
powerbi/RelatorioVendas.pbix   relatório pronto para abrir
powerbi/RelatorioVendas.pbip   projeto do Power BI (formato PBIP, legível no Git)
powerbi/conferencia.dax        consulta que confere o relatório contra a planilha
tests/test_relatorio.py        teste dos campos, dos botões e das tabelas do README
docs/img/                      prints e GIF da navegação
```

Baseado no repositório da professora [julianazanelatto/power_bi_analyst](https://github.com/julianazanelatto/power_bi_analyst) (Módulo 2, Desafio de Projeto).

## Sobre o uso de IA

Este projeto foi montado com o Claude: ele gerou os arquivos do Power BI (modelo, medidas, páginas, botões e indicadores) e os testes a partir do roteiro do desafio, e conferiu o relatório no Power BI Desktop.
