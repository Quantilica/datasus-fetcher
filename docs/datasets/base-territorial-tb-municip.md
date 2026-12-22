---
dataset:
  id: base-territorial-tb-municip
  fonte: datasus
  colecao: base-territorial
  titulo: Base Territorial - Municípios
  resumo: Os municípios brasileiros da Base Territorial do DATASUS, com código IBGE
    de 6 e 7 dígitos, situação, UF, macrorregião de saúde e coordenadas da sede.
  orgao: Ministério da Saúde — DATASUS
  pagina_oficial: ftp://ftp.datasus.gov.br/territorio/
  licenca: 'Sem licença declarada; dados públicos pela Lei 12.527/2011 (LAI) e Decreto
    8.777/2016 (declaração do próprio fetcher, `FetcherInfo.licenca`); os informes
    técnicos do DATASUS citam o art. 8º da LAI (transparência ativa): https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2011/lei/l12527.htm'
  periodicidade: por versão publicada (sem periodicidade regular)
  cobertura:
    inicio: '2023'
    fim: em-curso
  unidade: 'um município (ou um registro de apoio: município ignorado, região administrativa
    do DF, município transferido ou extinto)'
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
    colunas: 26
  unidades_de_medida:
    latitude: graus decimais
    longitude: graus decimais
    altitude: m
    area_km2: km²
  dados_pessoais: nenhum
  eras: []
  revisado_em: '2026-12-09'
  versao_fetcher: 0.22.2
---

# Base Territorial - Municípios (`base-territorial-tb-municip`)

## Resumo

O `base-territorial-tb-municip` guarda a tabela `tb_municip` da Base Territorial do DATASUS. Cada linha é um município (ou um registro de apoio: município ignorado, região administrativa do DF, município transferido ou extinto); são 5.725 linhas na versão 2026-06 do ZIP. É uma das 22 tabelas da coleção `base-territorial`; o que vale para todas elas (de onde vêm, como o fetcher as baixa e a versão convertida) está na seção [Base territorial](../README.md#base-territorial) da página da fonte.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `datasus/base-territorial-tb-municip` |
| Órgão | Ministério da Saúde — DATASUS |
| Página oficial | ftp://ftp.datasus.gov.br/territorio/ |
| Licença | Sem licença declarada; dados públicos pela Lei 12.527/2011 (LAI) e Decreto 8.777/2016 (declaração do próprio fetcher, `FetcherInfo.licenca`); os informes técnicos do DATASUS citam o art. 8º da LAI (transparência ativa): https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2011/lei/l12527.htm |
| Periodicidade | por versão publicada (sem periodicidade regular) |
| Cobertura | 2023 a em-curso |
| Unidade (uma linha) | um município (ou um registro de apoio: município ignorado, região administrativa do DF, município transferido ou extinto) |
| Granularidade | espacial: município; temporal: versão (mês de publicação) |
| Formato bruto | ZIP mensal com uma tabela em DBF (e em CSV, XML e TXT); o conversor lê o DBF |
| Estado no lake | convertido |
| Partições | — |
| Chave | `co_municdv` |
| Colunas | 26 |
| Unidades de medida | `nu_latitud`: graus decimais (texto, vírgula decimal); `nu_longit`: graus decimais (texto, vírgula decimal); `nu_altitud`: m (texto); `nu_area`: km² (texto, vírgula decimal) |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-12-09 |
| Versão do fetcher | 0.22.2 |

## Origem e coleta

- **Coleção:** `base-territorial`, o ZIP mensal da Base Territorial que o DATASUS publica em `/territorio/tabelas`. A coleta, os nomes dos arquivos e a escolha da versão são os mesmos das 22 tabelas (ver a seção [Base territorial](../README.md#base-territorial) da página da fonte).
- **Na fonte:** `tb_municip.dbf`, com os equivalentes `tb_municip.csv`, `tb_municip.xml` e `tb_municip.txt` e o layout oficial `tb_municip_layout.txt` dentro do ZIP.
- **No lake:** o conversor lê o `.dbf` (os tipos vêm declarados) e só usaria o `.csv` se a tabela não tivesse `.dbf`.

## Conteúdo

Tabela de domínio dos municípios, a maior da coleção (5.725 linhas). Além dos 5.571 municípios ativos, traz registros de apoio para as séries históricas e para os códigos que os sistemas de saúde registram: regiões administrativas do DF (`REG ADM`), municípios transferidos (`TRANS`, como os de Goiás que passaram ao Tocantins em 1988), extintos (`EXTIN`) e municípios ignorados (`IGNR`, um por UF, e dois `IGNOR`). Cada município tem os códigos de 6 e 7 dígitos, a UF, a macrorregião de saúde, indicadores (capital, Amazônia Legal, Semiárido, zona de fronteira) e coordenadas, altitude e área da sede.

- **Unidade de análise:** um município (ou um registro de apoio: município ignorado, região administrativa do DF, município transferido ou extinto).
- **Cobertura:** a versão 2026-06 do ZIP (`06-base_territorial_jun26`), a mais recente na conferência de 2026-12-09; a fonte publica uma versão por mês desde 2023 e cada versão é um retrato do cadastro, não uma série histórica.
- **Eras:** nenhuma quebra de layout ou de classificação registrada.

## Variáveis

<!-- gerado:legenda-variaveis -->

Cada linha é uma coluna do Parquet do lake, na ordem do arquivo.

- **Coluna no lake**: o nome gravado no arquivo, já padronizado. **Na fonte**: o cabeçalho com que a fonte publica a coluna.
- **Tipo**: o tipo declarado no contrato de colunas. O valor é convertido na carga e gravado já com esse tipo (`texto`, `inteiro`, `decimal`, `número`, `data`, `data e hora`, `hora` ou `lógico`); `decimal` guarda o valor exato, sem arredondamento de ponto flutuante.
- **Nulos**: o campo vazio e os marcadores de ausência que o contrato declara (as sentinelas) viram nulo. O valor que não converte ao tipo também vira nulo e é contado no rodapé do Parquet; se passa do limite do contrato, a carga falha em vez de gravar dado ruim.
- **Unidade / códigos**: a unidade de medida da coluna ou o significado dos códigos; `—` quando o contrato não informa.
- **Período**: o primeiro e o último período, nas partições do lake, em que a coluna aparece; `—` quando o dataset não tem partição de período.

<!-- /gerado:legenda-variaveis -->

Descrições do layout oficial do ZIP quando o campo consta dele, do informe `bases_territoriais.pdf` e do que se observa nos valores (conferido em 2026-12-09 contra o ZIP de 2026-06). Quando o nome do campo no arquivo não corresponde ao do layout oficial, a descrição diz o que o campo contém. `Tipo` vem do esquema de referência; `Período` é `todos` porque há uma só versão convertida. `Na fonte` é o nome do campo no DBF.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `codigo_municipio_ibge_6` | `CO_MUNICIP` | texto | Código IBGE do município sem o dígito verificador (6 dígitos); nulo no registro de município ignorado nacional (999999 tratado como sentinela). | — | — |
| `codigo_municipio_ibge` | `CO_MUNICDV` | texto | Código IBGE do município com o dígito verificador (7 dígitos); chave única da tabela. | — | — |
| `situacao` | `CO_STATUS` | texto | Situação do registro (ATIVO, REG ADM, TRANS, IGNR, EXTIN ou IGNOR). | — | — |
| `tipo_unidade` | `CO_TIPO` | texto | Tipo da unidade territorial (na versão conferida repete a coluna situacao). | — | — |
| `nome` | `DS_NOME` | texto | Nome do município, sem acentuação. | — | — |
| `sigla_uf` | `UF` | texto | Sigla da unidade da federação do município. | — | — |
| `codigo_macrorregiao_saude` | `MACRORREGI` | texto | Código da macrorregião de saúde do município (não é a macrorregião do IBGE). | — | — |
| `nome_padronizado` | `DS_NOMEPAD` | texto | Nome padronizado, sem acentuação e em letras maiúsculas. | — | — |
| `indicador_observacao` | `DS_OBSERV` | texto | Marcador S ou N com significado não documentado (apesar do nome na fonte, não é texto livre). | — | — |
| `codigo_regiao` | `CO_REGIAO` | texto | Código da região do país (1 Norte, 2 Nordeste, 3 Sudeste, 4 Sul, 5 Centro-Oeste; X nos registros IGNOR). | — | — |
| `codigo_uf` | `CO_UF` | texto | Código IBGE da unidade da federação (2 dígitos). | — | — |
| `codigo_alternativo` | `CO_ALTER` | texto | Códigos alternativos usados para o município (vazio na versão conferida). | — | — |
| `codigo_alternativo_dv` | `CO_ALTERDV` | texto | Códigos alternativos do município com dígito verificador (vazio na versão conferida). | — | — |
| `capital` | `IN_CAPITAL` | lógico | Indica se o município é capital de unidade da federação. | — | — |
| `amazonia_legal` | `IN_AMAZLEG` | lógico | Indica se o município integra a Amazônia Legal. | — | — |
| `semiarido` | `IN_SEMIAR` | lógico | Indica se o município integra o Semiárido. | — | — |
| `zona_fronteira` | `IN_FRONTZN` | lógico | Indica se o município integra a zona de fronteira. | — | — |
| `ano_instalacao` | `DT_INSTAL` | inteiro | Ano de instalação do município (4 dígitos). | — | — |
| `ano_extincao` | `DT_EXTIN` | inteiro | Ano de extinção ou transferência do município (4 dígitos). | — | — |
| `codigo_municipio_sucessor` | `CO_SUCESS` | texto | Código IBGE (6 dígitos) do município sucessor do extinto ou transferido. | — | — |
| `ordem` | `NU_ORDEM` | inteiro | Ordem de apresentação do registro (vazio na versão conferida). | — | — |
| `ordem_mapa` | `NU_ORDMAP` | inteiro | Ordem de apresentação do registro nos mapas (vazio na versão conferida). | — | — |
| `latitude` | `NU_LATITUD` | número | Latitude da sede do município em graus decimais (WGS84). | graus | — |
| `longitude` | `NU_LONGIT` | número | Longitude da sede do município em graus decimais (WGS84). | graus | — |
| `altitude` | `NU_ALTITUD` | inteiro | Altitude da sede do município em metros. | m | — |
| `area_km2` | `NU_AREA` | número | Área do município em quilômetros quadrados. | km² | — |

## No lake

- **Dataset no lake:** `datasus/base-territorial-tb-municip`, sem partições, com um arquivo Parquet (`tb_municip.parquet`) regravado quando chega um ZIP mais novo. O Parquet registra o ZIP de origem.
- **Chave:** `codigo_municipio_ibge`, única nas 5.725 linhas (conferido em 2026-12-09).
- **Tipos** (26 colunas): booleano: 4, double: 3, inteiro: 5, texto: 14. Os campos numéricos (`latitude`, `longitude`, `altitude`, `area_km2`), indicadores (`capital`, `amazonia_legal`, `semiarido`, `zona_fronteira`) e anos (`ano_instalacao`, `ano_extincao`) são tipados pelo contrato de colunas.
- **Transformações do conversor:** nomes de coluna em minúsculas; textos aparados (espaços das pontas saem); valores de preenchimento (texto vazio, `NA`, `null`, `None`, `999999`, `00000000`, conforme `SENTINEL_NULLS`) viram nulo; registros marcados como excluídos no DBF são descartados. A tabela não leva coluna de UF nem `_origem`.
- **Esquema de referência:** `base-territorial-tb-municip.schema.json`, gerado por conversão local do ZIP de 2026-06.

## Cuidados de uso

- Filtre `co_status == "ATIVO"` para ficar só com os municípios: sem o filtro entram regiões administrativas, municípios transferidos ou extintos e os de apoio (5.725 linhas contra 5.571).
- `tipo_unidade` repete `situacao` nas 5.725 linhas, e `indicador_observacao` não é texto de observação (vale `S` ou `N`). Os nomes das colunas seguem o arquivo, que difere do layout oficial (`tb_municip_layout.txt`): o arquivo traz `sigla_uf` e `codigo_macrorregiao_saude`, que o layout não lista, e não traz `IN_FRONTFX` nem `IN_POBREZA`, que o layout lista. Conferido em 2026-12-09 contra o ZIP de 2026-06.
- `codigo_macrorregiao_saude` é a macrorregião de saúde (igual a `co_macsaud` de `base-territorial-rl-municip-macsaud` nos 5.597 municípios com vínculo), não a macrorregião do IBGE.
- O município ignorado nacional (`codigo_municipio_ibge` `9999999`) tem `codigo_municipio_ibge_6` nulo: o conversor trata `999999` como valor de preenchimento. Não use `codigo_municipio_ibge_6` como chave sem excluir esse registro; `codigo_municipio_ibge` é único nas 5.725 linhas.
- Latitude, longitude, altitude e área já vêm tipados (`float64` e `int32`) pelo contrato de colunas. Há nulos (93 sem coordenadas, 100 sem área).
- Os nomes (`nome`) vêm sem acentuação (`Brazlandia`, `Sao Paulo`); os registros de município ignorado vêm em caixa mista.
- `codigo_alternativo`, `codigo_alternativo_dv`, `ordem` e `ordem_mapa` estão vazias nas 5.725 linhas do ZIP de 2026-06.
- Só a versão mais recente do ZIP (a de 2026-06, na conferência desta página) está no lake: o dataset reflete o cadastro de um mês, não uma série histórica. Para analisar outra versão, converta o ZIP dela separadamente, e não misture tabelas de versões diferentes.

## Exemplos

### Consulta sobre o lake (polars)

Quantos municípios ativos há por UF?

```python
import polars as pl

(
    pl.scan_parquet("lake/datasus/base-territorial-tb-municip/*.parquet")
    .filter(pl.col("situacao") == "ATIVO")
    .group_by("sigla_uf")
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
datasus-fetcher convert -i ./data -o ./lake --dataset base-territorial-tb-municip
```

## Referências

- **Servidor FTP do DATASUS**: `ftp://ftp.datasus.gov.br/territorio/tabelas`
- **Portal de Transferência de Arquivos do DATASUS**: https://datasus.saude.gov.br/transferencia-de-arquivos/
- **TabNet DATASUS**: https://datasus.saude.gov.br/informacoes-de-saude-tabnet/
- **Documentação `bases_territoriais.pdf` e `registro_de_alteracoes.pdf`**: `ftp://ftp.datasus.gov.br/territorio/doc`
- **IBGE — Divisão Político-Administrativa e malha territorial**: https://www.ibge.gov.br/geociencias/organizacao-do-territorio.html
