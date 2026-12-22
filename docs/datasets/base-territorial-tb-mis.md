---
dataset:
  id: base-territorial-tb-mis
  fonte: datasus
  colecao: base-territorial
  titulo: Base Territorial - Macrorregião Interestadual de Saúde
  resumo: Os municípios da Macrorregião Interestadual de Saúde do Vale do Médio São
    Francisco (MIS-PEBA), da Base Territorial do DATASUS.
  orgao: Ministério da Saúde — DATASUS
  pagina_oficial: ftp://ftp.datasus.gov.br/territorio/
  licenca: 'Sem licença declarada; dados públicos pela Lei 12.527/2011 (LAI) e Decreto
    8.777/2016 (declaração do próprio fetcher, `FetcherInfo.licenca`); os informes
    técnicos do DATASUS citam o art. 8º da LAI (transparência ativa): https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2011/lei/l12527.htm'
  periodicidade: por versão publicada (sem periodicidade regular)
  cobertura:
    inicio: '2023'
    fim: em-curso
  unidade: um município que integra a macrorregião interestadual de saúde (MIS-PEBA)
  granularidade:
    espacial: município
    temporal: versão (mês de publicação)
  formato_bruto: ZIP mensal com uma tabela em DBF (e em CSV, XML e TXT); o conversor
    lê o DBF
  lake:
    estado: convertido
    particoes: []
    chave:
    - codigo_municipio_ibge
    colunas: 4
  dados_pessoais: nenhum
  eras: []
  revisado_em: '2026-12-09'
  versao_fetcher: 0.22.2
---

# Base Territorial - Macrorregião Interestadual de Saúde (`base-territorial-tb-mis`)

## Resumo

O `base-territorial-tb-mis` guarda a tabela `tb_mis` da Base Territorial do DATASUS. Cada linha é um município que integra a macrorregião interestadual de saúde (MIS-PEBA); são 53 linhas na versão 2026-06 do ZIP. É uma das 22 tabelas da coleção `base-territorial`; o que vale para todas elas (de onde vêm, como o fetcher as baixa e a versão convertida) está na seção [Base territorial](../README.md#base-territorial) da página da fonte.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `datasus/base-territorial-tb-mis` |
| Órgão | Ministério da Saúde — DATASUS |
| Página oficial | ftp://ftp.datasus.gov.br/territorio/ |
| Licença | Sem licença declarada; dados públicos pela Lei 12.527/2011 (LAI) e Decreto 8.777/2016 (declaração do próprio fetcher, `FetcherInfo.licenca`); os informes técnicos do DATASUS citam o art. 8º da LAI (transparência ativa): https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2011/lei/l12527.htm |
| Periodicidade | por versão publicada (sem periodicidade regular) |
| Cobertura | 2023 a em-curso |
| Unidade (uma linha) | um município que integra a macrorregião interestadual de saúde (MIS-PEBA) |
| Granularidade | espacial: município; temporal: versão (mês de publicação) |
| Formato bruto | ZIP mensal com uma tabela em DBF (e em CSV, XML e TXT); o conversor lê o DBF |
| Estado no lake | convertido |
| Partições | — |
| Chave | `co_munic_i` |
| Colunas | 4 |
| Unidades de medida | — |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-12-09 |
| Versão do fetcher | 0.22.2 |

## Origem e coleta

- **Coleção:** `base-territorial`, o ZIP mensal da Base Territorial que o DATASUS publica em `/territorio/tabelas`. A coleta, os nomes dos arquivos e a escolha da versão são os mesmos das 22 tabelas (ver a seção [Base territorial](../README.md#base-territorial) da página da fonte).
- **Na fonte:** `tb_mis.dbf`, com os equivalentes `tb_mis.csv`, `tb_mis.xml` e `tb_mis.txt` dentro do ZIP.
- **No lake:** o conversor lê o `.dbf` (os tipos vêm declarados) e só usaria o `.csv` se a tabela não tivesse `.dbf`.

## Conteúdo

Lista dos 53 municípios que formam a Macrorregião Interestadual de Saúde do Vale do Médio São Francisco, entre Pernambuco e Bahia (MIS-PEBA). O ZIP de 2026-06 traz uma única MIS (`co_mis` vale `1` nas 53 linhas), de modo que a tabela é, na prática, uma lista de municípios; os códigos de município são os de `base-territorial-tb-municip`. É a única tabela da coleção sem arquivo de layout no ZIP.

- **Unidade de análise:** um município que integra a macrorregião interestadual de saúde (MIS-PEBA).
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
| `codigo_macrorregiao_interestadual_saude` | `CO_MIS` | texto | Código da macrorregião interestadual de saúde (MIS). | — | — |
| `nome_macrorregiao_interestadual_saude` | `NOME_MIS` | texto | Nome da macrorregião interestadual de saúde (MIS). | — | — |
| `codigo_municipio_ibge` | `CO_MUNIC_I` | texto | Código IBGE (6 dígitos) de um município integrante da MIS. | — | — |
| `situacao_ordem` | `NU_ORDEM` | texto | Campo de situação ou marcador (vale S no arquivo; significado não documentado). | — | — |

## No lake

- **Dataset no lake:** `datasus/base-territorial-tb-mis`, sem partições, com um arquivo Parquet (`tb_mis.parquet`) regravado quando chega um ZIP mais novo. O Parquet registra o ZIP de origem.
- **Chave:** `codigo_municipio_ibge`, única nas 53 linhas (conferido em 2026-12-09).
- **Tipos** (4 colunas): texto: 4. Os códigos ficam como texto, preservando os zeros à esquerda.
- **Transformações do conversor:** nomes de coluna em minúsculas; textos aparados (espaços das pontas saem); valores de preenchimento (texto vazio, `NA`, `null`, `None`, `999999`, `00000000`, conforme `SENTINEL_NULLS`) viram nulo; registros marcados como excluídos no DBF são descartados. A tabela não leva coluna de UF nem `_origem`.
- **Esquema de referência:** `base-territorial-tb-mis.schema.json`, gerado por conversão local do ZIP de 2026-06.

## Cuidados de uso

- O nome da MIS (`nome_macrorregiao_interestadual_saude`) chega com os acentos trocados nas 53 linhas (`Macrorregi\x84o`, `Sa\xa3de`, `M\x82dio`, `S\x84o`): o DBF desta tabela não declara a página de códigos e traz texto em código DOS, que o conversor lê como Latin-1; o `.csv` do mesmo ZIP, em UTF-8, traz os acentos corretos. Conferido em 2026-12-09 contra o ZIP de 2026-06. Para identificar a MIS, use `codigo_macrorregiao_interestadual_saude` e os códigos de município, não o nome.
- `situacao_ordem` vale `S` nas 53 linhas e `codigo_macrorregiao_interestadual_saude` vale `1`: não há como distinguir mais de uma MIS neste ZIP.
- Só a versão mais recente do ZIP (a de 2026-06, na conferência desta página) está no lake: o dataset reflete o cadastro de um mês, não uma série histórica. Para analisar outra versão, converta o ZIP dela separadamente, e não misture tabelas de versões diferentes.

## Exemplos

### Consulta sobre o lake (polars)

Quais municípios (nome e UF) formam a MIS-PEBA?

```python
import polars as pl

(
    pl.scan_parquet("lake/datasus/base-territorial-tb-mis/*.parquet")
    .join(
        pl.scan_parquet("lake/datasus/base-territorial-tb-municip/*.parquet").select(
            "co_municip", "ds_nome", "uf"
        ),
        left_on="codigo_municipio_ibge",
        right_on="co_municip",
    )
    .select("codigo_municipio_ibge", "ds_nome", "uf")
    .sort("uf", "ds_nome")
    .collect()
)
```

O caminho `lake/` é a raiz do lake (a pasta que contém `datasus/`). A consulta foi executada em 2026-12-09 sobre a conversão do ZIP de 2026-06. Devolve 53 linhas.

### Pela linha de comando (`datasus-fetcher`)

```bash
# baixa o ZIP da coleção `base-territorial` (`--dry-run` só lista)
datasus-fetcher sync base-territorial -o ./data --docs --aux

# converte para o lake só esta tabela (a coleção inteira: --dataset base-territorial)
datasus-fetcher convert -i ./data -o ./lake --dataset base-territorial-tb-mis
```

## Referências

- **Servidor FTP do DATASUS**: `ftp://ftp.datasus.gov.br/territorio/tabelas`
- **Portal de Transferência de Arquivos do DATASUS**: https://datasus.saude.gov.br/transferencia-de-arquivos/
- **TabNet DATASUS**: https://datasus.saude.gov.br/informacoes-de-saude-tabnet/
- **Documentação `bases_territoriais.pdf` e `registro_de_alteracoes.pdf`**: `ftp://ftp.datasus.gov.br/territorio/doc`
- **IBGE — Divisão Político-Administrativa e malha territorial**: https://www.ibge.gov.br/geociencias/organizacao-do-territorio.html
