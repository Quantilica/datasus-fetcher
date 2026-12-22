---
dataset:
  id: base-territorial-rl-municip-regmetr
  fonte: datasus
  colecao: base-territorial
  titulo: Base Territorial - Municípios por Região Metropolitana
  resumo: O vínculo de cada município à sua região metropolitana (ou a `Fora da região
    metropolitana`) na Base Territorial do DATASUS.
  orgao: Ministério da Saúde — DATASUS
  pagina_oficial: ftp://ftp.datasus.gov.br/territorio/
  licenca: 'Sem licença declarada; dados públicos pela Lei 12.527/2011 (LAI) e Decreto
    8.777/2016 (declaração do próprio fetcher, `FetcherInfo.licenca`); os informes
    técnicos do DATASUS citam o art. 8º da LAI (transparência ativa): https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2011/lei/l12527.htm'
  periodicidade: por versão publicada (sem periodicidade regular)
  cobertura:
    inicio: '2023'
    fim: em-curso
  unidade: um vínculo município-região metropolitana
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
    - codigo_regiao_metropolitana
    colunas: 2
  dados_pessoais: nenhum
  eras: []
  revisado_em: '2026-12-09'
  versao_fetcher: 0.22.2
---

# Base Territorial - Municípios por Região Metropolitana (`base-territorial-rl-municip-regmetr`)

## Resumo

O `base-territorial-rl-municip-regmetr` guarda a tabela `rl_municip_regmetr` da Base Territorial do DATASUS. Cada linha é um vínculo município-região metropolitana; são 5.596 linhas na versão 2026-06 do ZIP. É uma das 22 tabelas da coleção `base-territorial`; o que vale para todas elas (de onde vêm, como o fetcher as baixa e a versão convertida) está na seção [Base territorial](../README.md#base-territorial) da página da fonte.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `datasus/base-territorial-rl-municip-regmetr` |
| Órgão | Ministério da Saúde — DATASUS |
| Página oficial | ftp://ftp.datasus.gov.br/territorio/ |
| Licença | Sem licença declarada; dados públicos pela Lei 12.527/2011 (LAI) e Decreto 8.777/2016 (declaração do próprio fetcher, `FetcherInfo.licenca`); os informes técnicos do DATASUS citam o art. 8º da LAI (transparência ativa): https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2011/lei/l12527.htm |
| Periodicidade | por versão publicada (sem periodicidade regular) |
| Cobertura | 2023 a em-curso |
| Unidade (uma linha) | um vínculo município-região metropolitana |
| Granularidade | espacial: município; temporal: versão (mês de publicação) |
| Formato bruto | ZIP mensal com uma tabela em DBF (e em CSV, XML e TXT); o conversor lê o DBF |
| Estado no lake | convertido |
| Partições | — |
| Chave | `co_municip`, `co_regmet` |
| Colunas | 2 |
| Unidades de medida | — |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-12-09 |
| Versão do fetcher | 0.22.2 |

## Origem e coleta

- **Coleção:** `base-territorial`, o ZIP mensal da Base Territorial que o DATASUS publica em `/territorio/tabelas`. A coleta, os nomes dos arquivos e a escolha da versão são os mesmos das 22 tabelas (ver a seção [Base territorial](../README.md#base-territorial) da página da fonte).
- **Na fonte:** `rl_municip_regmetr.dbf`, com os equivalentes `rl_municip_regmetr.csv`, `rl_municip_regmetr.xml` e `rl_municip_regmetr.txt` e o layout oficial `rl_municip_regmetr_layout.txt` dentro do ZIP.
- **No lake:** o conversor lê o `.dbf` (os tipos vêm declarados) e só usaria o `.csv` se a tabela não tivesse `.dbf`.

## Conteúdo

Vincula 5.596 municípios (um por linha) a 115 códigos de região metropolitana. A maior parte (4.783 vínculos) aponta para as linhas de apoio `Fora da região metropolitana` (código terminado em `90`) de `base-territorial-tb-regmetr`; só 790 vínculos são de municípios de uma região metropolitana.

- **Unidade de análise:** um vínculo município-região metropolitana.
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
| `codigo_municipio_ibge` | `CO_MUNICIP` | texto | Código IBGE do município, sem o dígito verificador (6 dígitos). | — | — |
| `codigo_regiao_metropolitana` | `CO_REGMET` | texto | Código da região metropolitana (4 dígitos; no arquivo o campo vem como CO_REGMET, sem o último R). | — | — |

## No lake

- **Dataset no lake:** `datasus/base-territorial-rl-municip-regmetr`, sem partições, com um arquivo Parquet (`rl_municip_regmetr.parquet`) regravado quando chega um ZIP mais novo. O Parquet registra o ZIP de origem.
- **Chave:** `codigo_municipio_ibge`, `codigo_regiao_metropolitana`, única nas 5.596 linhas (conferido em 2026-12-09).
- **Tipos** (2 colunas): texto: 2. Os códigos ficam como texto, preservando os zeros à esquerda.
- **Transformações do conversor:** nomes de coluna em minúsculas; textos aparados (espaços das pontas saem); valores de preenchimento (texto vazio, `NA`, `null`, `None`, `999999`, `00000000`, conforme `SENTINEL_NULLS`) viram nulo; registros marcados como excluídos no DBF são descartados. A tabela não leva coluna de UF nem `_origem`.
- **Esquema de referência:** `base-territorial-rl-municip-regmetr.schema.json`, gerado por conversão local do ZIP de 2026-06.

## Cuidados de uso

- Filtre `co_status == "S"` na tabela de domínio (`base-territorial-tb-regmetr`) para ficar só com as regiões metropolitanas; sem o filtro, a maioria dos municípios aparece em `Fora da região metropolitana`.
- O código `5301` (23 municípios de Minas Gerais) não existe em `base-territorial-tb-regmetr`. A coluna se chama `codigo_regiao_metropolitana` aqui e `co_regmetr` na tabela de domínio. Conferido em 2026-12-09 contra o ZIP de 2026-06.
- Só a versão mais recente do ZIP (a de 2026-06, na conferência desta página) está no lake: o dataset reflete o cadastro de um mês, não uma série histórica. Para analisar outra versão, converta o ZIP dela separadamente, e não misture tabelas de versões diferentes.

## Exemplos

### Consulta sobre o lake (polars)

Quantos municípios há nas cinco maiores regiões metropolitanas?

```python
import polars as pl

(
    pl.scan_parquet("lake/datasus/base-territorial-rl-municip-regmetr/*.parquet")
    .join(
        pl.scan_parquet("lake/datasus/base-territorial-tb-regmetr/*.parquet").filter(
            pl.col("co_status") == "S"
        ),
        left_on="codigo_regiao_metropolitana",
        right_on="co_regmetr",
    )
    .group_by("codigo_regiao_metropolitana", "ds_nomepad")
    .agg(pl.len().alias("municipios"))
    .sort("municipios", descending=True)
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
datasus-fetcher convert -i ./data -o ./lake --dataset base-territorial-rl-municip-regmetr
```

## Referências

- **Servidor FTP do DATASUS**: `ftp://ftp.datasus.gov.br/territorio/tabelas`
- **Portal de Transferência de Arquivos do DATASUS**: https://datasus.saude.gov.br/transferencia-de-arquivos/
- **TabNet DATASUS**: https://datasus.saude.gov.br/informacoes-de-saude-tabnet/
- **Documentação `bases_territoriais.pdf` e `registro_de_alteracoes.pdf`**: `ftp://ftp.datasus.gov.br/territorio/doc`
- **IBGE — Divisão Político-Administrativa e malha territorial**: https://www.ibge.gov.br/geociencias/organizacao-do-territorio.html
