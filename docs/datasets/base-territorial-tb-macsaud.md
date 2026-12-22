---
dataset:
  id: base-territorial-tb-macsaud
  fonte: datasus
  colecao: base-territorial
  titulo: Base Territorial - Macrorregiões de Saúde
  resumo: As macrorregiões de saúde da Base Territorial do DATASUS, com código de
    4 dígitos e nome.
  orgao: Ministério da Saúde — DATASUS
  pagina_oficial: ftp://ftp.datasus.gov.br/territorio/
  licenca: 'Sem licença declarada; dados públicos pela Lei 12.527/2011 (LAI) e Decreto
    8.777/2016 (declaração do próprio fetcher, `FetcherInfo.licenca`); os informes
    técnicos do DATASUS citam o art. 8º da LAI (transparência ativa): https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2011/lei/l12527.htm'
  periodicidade: por versão publicada (sem periodicidade regular)
  cobertura:
    inicio: '2023'
    fim: em-curso
  unidade: 'uma macrorregião de saúde (ou uma linha de apoio: município ignorado,
    região não definida)'
  granularidade:
    espacial: macrorregião de saúde
    temporal: versão (mês de publicação)
  formato_bruto: ZIP mensal com uma tabela em DBF (e em CSV, XML e TXT); o conversor
    lê o DBF
  lake:
    estado: convertido
    particoes: []
    chave:
    - codigo_macrorregiao_saude
    colunas: 6
  dados_pessoais: nenhum
  eras: []
  revisado_em: '2026-12-09'
  versao_fetcher: 0.22.2
---

# Base Territorial - Macrorregiões de Saúde (`base-territorial-tb-macsaud`)

## Resumo

O `base-territorial-tb-macsaud` guarda a tabela `tb_macsaud` da Base Territorial do DATASUS. Cada linha é uma macrorregião de saúde (ou uma linha de apoio: município ignorado, região não definida); são 168 linhas na versão 2026-06 do ZIP. É uma das 22 tabelas da coleção `base-territorial`; o que vale para todas elas (de onde vêm, como o fetcher as baixa e a versão convertida) está na seção [Base territorial](../README.md#base-territorial) da página da fonte.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `datasus/base-territorial-tb-macsaud` |
| Órgão | Ministério da Saúde — DATASUS |
| Página oficial | ftp://ftp.datasus.gov.br/territorio/ |
| Licença | Sem licença declarada; dados públicos pela Lei 12.527/2011 (LAI) e Decreto 8.777/2016 (declaração do próprio fetcher, `FetcherInfo.licenca`); os informes técnicos do DATASUS citam o art. 8º da LAI (transparência ativa): https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2011/lei/l12527.htm |
| Periodicidade | por versão publicada (sem periodicidade regular) |
| Cobertura | 2023 a em-curso |
| Unidade (uma linha) | uma macrorregião de saúde (ou uma linha de apoio: município ignorado, região não definida) |
| Granularidade | espacial: macrorregião de saúde; temporal: versão (mês de publicação) |
| Formato bruto | ZIP mensal com uma tabela em DBF (e em CSV, XML e TXT); o conversor lê o DBF |
| Estado no lake | convertido |
| Partições | — |
| Chave | `co_macsaud` |
| Colunas | 6 |
| Unidades de medida | — |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-12-09 |
| Versão do fetcher | 0.22.2 |

## Origem e coleta

- **Coleção:** `base-territorial`, o ZIP mensal da Base Territorial que o DATASUS publica em `/territorio/tabelas`. A coleta, os nomes dos arquivos e a escolha da versão são os mesmos das 22 tabelas (ver a seção [Base territorial](../README.md#base-territorial) da página da fonte).
- **Na fonte:** `tb_macsaud.dbf`, com os equivalentes `tb_macsaud.csv`, `tb_macsaud.xml` e `tb_macsaud.txt` e o layout oficial `tb_macsaud_layout.txt` dentro do ZIP.
- **No lake:** o conversor lê o `.dbf` (os tipos vêm declarados) e só usaria o `.csv` se a tabela não tivesse `.dbf`.

## Conteúdo

Tabela de domínio das macrorregiões de saúde: 121 `S` (macrorregiões) e 47 `N` (linhas de apoio, como `MUNICIPIO IGNORADO - RO` e `REGIAO NAO DEFINIDA - RO`). O código tem 4 dígitos e começa pelo da UF. Os municípios vinculam-se às macrorregiões em `base-territorial-rl-municip-macsaud`, e as regiões de saúde, em `base-territorial-rl-regsaud-macsaud`.

- **Unidade de análise:** uma macrorregião de saúde (ou uma linha de apoio: município ignorado, região não definida).
- **Cobertura:** a versão 2026-06 do ZIP (`06-base_territorial_jun26`), a mais recente na conferência de 2026-12-09; a fonte publica uma versão por mês desde 2023 e cada versão é um retrato do cadastro, não uma série histórica.
- **Eras:** nenhuma quebra de layout ou de classificação registrada.

## Variáveis

<!-- gerado:legenda-variaveis -->

Cada linha é uma coluna do Parquet do lake, na ordem do arquivo.

- **Coluna no lake**: o nome gravado no arquivo, já padronizado. **Na fonte**: o cabeçalho com que a fonte publica a coluna.
- **Tipo**: o tipo declarado no contrato de colunas. O valor é convertido na carga e gravado já com esse tipo (`texto`, `inteiro`, `decimal`, `número`, `data`, `data e hora`, `hora` ou `lógico`); `decimal` guarda o valor exato, sem arredondamento de ponto flutuante.
- **Nulos**: o campo vazio e os marcadores de ausência que o contrato declara (as sentinelas) viram nulo. O valor que não converte ao tipo também vira nulo e é contado no rodapé do Parquet; se passa do limite do contrato, a carga falha em vez de gravar dado ruim.
- **Período**: o primeiro e o último período, nas partições do lake, em que a coluna aparece; `—` quando o dataset não tem partição de período.

<!-- /gerado:legenda-variaveis -->

Descrições do layout oficial do ZIP quando o campo consta dele, do informe `bases_territoriais.pdf` e do que se observa nos valores (conferido em 2026-12-09 contra o ZIP de 2026-06). Quando o nome do campo no arquivo não corresponde ao do layout oficial, a descrição diz o que o campo contém. `Tipo` vem do esquema de referência; `Período` é `todos` porque há uma só versão convertida. `Na fonte` é o nome do campo no DBF.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `codigo_macrorregiao_saude` | `CO_MACSAUD` | texto | Código da macrorregião de saúde (4 dígitos; os dois primeiros são o código da UF). | — | — |
| `situacao` | `CO_STATUS` | texto | Situação do registro (S nas macrorregiões de saúde; N nas linhas de apoio). | — | — |
| `nome` | `DS_NOME` | texto | Nome do registro. | — | — |
| `nome_padronizado` | `DS_NOMEPAD` | texto | Nome padronizado, sem acentuação e em letras maiúsculas. | — | — |
| `nome_abreviado` | `DS_ABREV` | texto | Nome abreviado, em caixa mista. | — | — |
| `ordem` | `NU_ORDEM` | inteiro | Código de ordenação do registro (1 macrorregiões; 8 linhas de apoio). | — | — |

## No lake

- **Dataset no lake:** `datasus/base-territorial-tb-macsaud`, sem partições, com um arquivo Parquet (`tb_macsaud.parquet`) regravado quando chega um ZIP mais novo. O Parquet registra o ZIP de origem.
- **Chave:** `codigo_macrorregiao_saude`, única nas 168 linhas (conferido em 2026-12-09).
- **Tipos** (6 colunas): inteiro: 1, texto: 5. Os códigos ficam como texto, preservando os zeros à esquerda.
- **Transformações do conversor:** nomes de coluna em minúsculas; textos aparados (espaços das pontas saem); valores de preenchimento (texto vazio, `NA`, `null`, `None`, `999999`, `00000000`, conforme `SENTINEL_NULLS`) viram nulo; registros marcados como excluídos no DBF são descartados. A tabela não leva coluna de UF nem `_origem`.
- **Esquema de referência:** `base-territorial-tb-macsaud.schema.json`, gerado por conversão local do ZIP de 2026-06.

## Cuidados de uso

- Filtre `co_status == "S"` para ficar só com as macrorregiões; as 47 linhas `N` são de apoio e recebem os municípios ignorados e sem região definida.
- Os acentos de `nome_abreviado` chegam trocados em 56 das 168 linhas (`Macrorregi\x84o I - Porto Velho`): o DBF desta tabela não declara a página de códigos e traz texto em código DOS, que o conversor lê como Latin-1; o `.csv` do mesmo ZIP, em UTF-8, traz os acentos corretos. `nome` e `nome_padronizado`, que vêm quase sem acentos, trazem caracteres estranhos em poucas linhas. Conferido em 2026-12-09 contra o ZIP de 2026-06.
- Só a versão mais recente do ZIP (a de 2026-06, na conferência desta página) está no lake: o dataset reflete o cadastro de um mês, não uma série histórica. Para analisar outra versão, converta o ZIP dela separadamente, e não misture tabelas de versões diferentes.

## Exemplos

### Consulta sobre o lake (polars)

Quantas macrorregiões de saúde há por UF?

```python
import polars as pl

(
    pl.scan_parquet("lake/datasus/base-territorial-tb-macsaud/*.parquet")
    .filter(pl.col("situacao") == "S")
    .group_by(pl.col("codigo_macrorregiao_saude").str.slice(0, 2).alias("co_uf"))
    .agg(pl.len().alias("macrorregioes"))
    .sort("macrorregioes", descending=True)
    .head(5)
    .collect()
)
```

O caminho `lake/` é a raiz do lake (a pasta que contém `datasus/`). A consulta foi executada em 2026-12-09 sobre a conversão do ZIP de 2026-06. Devolve 5 linhas.

### Pela linha de comando (`datasus-fetcher`)

```bash
# baixa o ZIP da coleção `base-territorial` (`--dry-run` só lista)
datasus-fetcher sync base-territorial -o ./data --docs --aux

# converte para o lake só esta tabela (a coleção inteira: --dataset base-territorial)
datasus-fetcher convert -i ./data -o ./lake --dataset base-territorial-tb-macsaud
```

## Referências

- **Servidor FTP do DATASUS**: `ftp://ftp.datasus.gov.br/territorio/tabelas`
- **Portal de Transferência de Arquivos do DATASUS**: https://datasus.saude.gov.br/transferencia-de-arquivos/
- **TabNet DATASUS**: https://datasus.saude.gov.br/informacoes-de-saude-tabnet/
- **Documentação `bases_territoriais.pdf` e `registro_de_alteracoes.pdf`**: `ftp://ftp.datasus.gov.br/territorio/doc`
- **IBGE — Divisão Político-Administrativa e malha territorial**: https://www.ibge.gov.br/geociencias/organizacao-do-territorio.html
