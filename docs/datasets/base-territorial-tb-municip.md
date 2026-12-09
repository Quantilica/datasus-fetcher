---
dataset:
  id: base-territorial-tb-municip
  fonte: datasus
  colecao: base-territorial
  titulo: Base Territorial - Municípios
  resumo: Os municípios brasileiros da Base Territorial do DATASUS, com código IBGE de 6 e 7 dígitos, situação, UF, macrorregião de saúde e coordenadas da sede.
  orgao: Ministério da Saúde — DATASUS
  pagina_oficial: ftp://ftp.datasus.gov.br/territorio/
  licenca: 'Sem licença declarada; dados públicos pela Lei 12.527/2011 (LAI) e Decreto 8.777/2016 (declaração do próprio fetcher, `FetcherInfo.licenca`); os informes técnicos do DATASUS citam o art. 8º da LAI (transparência ativa): https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2011/lei/l12527.htm'
  periodicidade: por versão publicada (sem periodicidade regular)
  cobertura:
    inicio: '2023'
    fim: em-curso
  unidade: 'um município (ou um registro de apoio: município ignorado, região administrativa do DF, município transferido ou extinto)'
  granularidade:
    espacial: município
    temporal: versão (mês de publicação)
  formato_bruto: ZIP mensal com uma tabela em DBF (e em CSV, XML e TXT); o conversor lê o DBF
  lake:
    estado: convertido
    particoes: []
    chave:
    - co_municdv
    colunas: 26
  unidades_de_medida:
    nu_latitud: graus decimais (texto, vírgula decimal)
    nu_longit: graus decimais (texto, vírgula decimal)
    nu_altitud: m (texto)
    nu_area: km² (texto, vírgula decimal)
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

Descrições do layout oficial do ZIP quando o campo consta dele, do informe `bases_territoriais.pdf` e do que se observa nos valores (conferido em 2026-12-09 contra o ZIP de 2026-06). Quando o nome do campo no arquivo não corresponde ao do layout oficial, a descrição diz o que o campo contém. `Tipo` vem do esquema de referência; `Período` é `todos` porque há uma só versão convertida. `Na fonte` é o nome do campo no DBF.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `co_municip` | `CO_MUNICIP` | texto | Código IBGE do município, sem o dígito verificador (6 dígitos). Nulo em 1 linha: a de município ignorado nacional, cujo código `999999` o conversor trata como valor de preenchimento (`co_municdv` dessa linha é `9999999`) | — | todos |
| `co_municdv` | `CO_MUNICDV` | texto | Código IBGE do município, com o dígito verificador (7 dígitos). Nas linhas de município ignorado de cada UF repete o código de 6 dígitos (por exemplo, `110000`) | — | todos |
| `co_status` | `CO_STATUS` | texto | Situação do registro: `ATIVO` (5.571 municípios), `REG ADM` (63, entre elas as regiões administrativas do DF), `TRANS` (60, municípios transferidos), `IGNR` (27, município ignorado de cada UF), `EXTIN` (2) e `IGNOR` (2) | ATIVO, REG ADM, TRANS, IGNR, EXTIN, IGNOR | todos |
| `co_tipo` | `CO_TIPO` | texto | Tipo da unidade. No ZIP de 2026-06 é igual a `co_status` nas 5.725 linhas (o layout oficial os trata como campos distintos) | igual a `co_status` | todos |
| `ds_nome` | `DS_NOME` | texto | Nome do município, sem acentuação; os registros de município ignorado vêm em caixa mista (`Municipio Ignorado - Ro`) | — | todos |
| `uf` | `UF` | texto | Sigla da UF do município | — | todos |
| `macrorregi` | `MACRORREGI` | texto | Código da macrorregião de saúde do município, o mesmo valor de `co_macsaud` em `base-territorial-rl-municip-macsaud` (conferido nos 5.597 municípios com vínculo); não é a macrorregião do IBGE. Nulo em 3 linhas | código de `base-territorial-tb-macsaud` | todos |
| `ds_nomepad` | `DS_NOMEPAD` | texto | Nome padronizado, sem acentuação e em letras maiúsculas | — | todos |
| `ds_observ` | `DS_OBSERV` | texto | `S` ou `N` (5.607 e 118 linhas); apesar do nome, não é texto de observação. O `N` só ocorre em registros que não são município ativo (60 `TRANS`, 2 `EXTIN`, 2 `IGNOR`, 26 `IGNR` e 28 `REG ADM`). Significado não documentado | S, N | todos |
| `co_regiao` | `CO_REGIAO` | texto | Código da região do país do município; `X` em 2 linhas (os registros `IGNOR`) | 1 Norte, 2 Nordeste, 3 Sudeste, 4 Sul, 5 Centro-Oeste | todos |
| `co_uf` | `CO_UF` | texto | Código da UF (2 dígitos, padrão IBGE) | — | todos |
| `co_alter` | `CO_ALTER` | texto | Códigos alternativos usados para o município. Vazio (nulo) nas 5.725 linhas do ZIP de 2026-06 | — | todos |
| `co_alterdv` | `CO_ALTERDV` | texto | Códigos alternativos com o dígito verificador. Vazio (nulo) nas 5.725 linhas do ZIP de 2026-06 | — | todos |
| `in_capital` | `IN_CAPITAL` | texto | Indicador de capital de UF (`S` em 27 linhas) | S, N | todos |
| `in_amazleg` | `IN_AMAZLEG` | texto | Indicador de município da Amazônia Legal; nulo em 2 linhas | S, N | todos |
| `in_semiar` | `IN_SEMIAR` | texto | Indicador de município do Semiárido; nulo em 9 linhas | S, N | todos |
| `in_frontzn` | `IN_FRONTZN` | texto | Indicador de município da zona de fronteira; nulo em 2 linhas | S, N | todos |
| `dt_instal` | `DT_INSTAL` | texto | Ano de instalação do município (4 dígitos); nulo em 114 linhas | ano | todos |
| `dt_extin` | `DT_EXTIN` | texto | Ano de extinção ou de transferência do município (por exemplo, `1988` nos 60 transferidos); nulo em 5.664 linhas | ano | todos |
| `co_sucess` | `CO_SUCESS` | texto | Código IBGE (6 dígitos) do município sucessor do extinto ou transferido; nulo em 5.664 linhas | — | todos |
| `nu_ordem` | `NU_ORDEM` | texto | Ordem de apresentação do registro; vazio (nulo) nas 5.725 linhas do ZIP de 2026-06 | — | todos |
| `nu_ordmap` | `NU_ORDMAP` | texto | Ordem de apresentação do registro nos mapas; vazio (nulo) nas 5.725 linhas do ZIP de 2026-06 | — | todos |
| `nu_latitud` | `NU_LATITUD` | texto | Latitude da sede do município, em graus decimais, como texto com vírgula decimal (`-11,9355403047646`); nulo em 93 linhas | graus decimais | todos |
| `nu_longit` | `NU_LONGIT` | texto | Longitude da sede do município, em graus decimais, como texto com vírgula decimal; nulo em 93 linhas | graus decimais | todos |
| `nu_altitud` | `NU_ALTITUD` | texto | Altitude da sede do município, em metros, como texto; nulo em 47 linhas | m | todos |
| `nu_area` | `NU_AREA` | texto | Área do município, em quilômetros quadrados, como texto com vírgula decimal (`7066,702`); nulo em 100 linhas | km² | todos |

## No lake

- **Dataset no lake:** `datasus/base-territorial-tb-municip`, sem partições, com um arquivo Parquet (`tb_municip.parquet`) regravado quando chega um ZIP mais novo. O Parquet registra o ZIP de origem.
- **Chave:** `co_municdv`, única nas 5.725 linhas (conferido em 2026-12-09).
- **Tipos** (26 colunas): texto: 26. Os campos numéricos do layout (latitude, longitude, altitude, área) vêm como texto, porque o DBF os declara como caractere.
- **Transformações do conversor:** nomes de coluna em minúsculas; textos aparados (espaços das pontas saem); valores de preenchimento (texto vazio, `NA`, `null`, `None`, `999999`, `00000000`, conforme `SENTINEL_NULLS`) viram nulo; registros marcados como excluídos no DBF são descartados. A tabela não leva coluna de UF nem `_origem`.
- **Esquema de referência:** `base-territorial-tb-municip.schema.json`, gerado por conversão local do ZIP de 2026-06.

## Cuidados de uso

- Filtre `co_status == "ATIVO"` para ficar só com os municípios: sem o filtro entram regiões administrativas, municípios transferidos ou extintos e os de apoio (5.725 linhas contra 5.571).
- `co_tipo` repete `co_status` nas 5.725 linhas, e `ds_observ` não é texto de observação (vale `S` ou `N`). Os nomes das colunas seguem o arquivo, que difere do layout oficial (`tb_municip_layout.txt`): o arquivo traz `uf` e `macrorregi`, que o layout não lista, e não traz `IN_FRONTFX` nem `IN_POBREZA`, que o layout lista. Conferido em 2026-12-09 contra o ZIP de 2026-06.
- `macrorregi` é a macrorregião de saúde (igual a `co_macsaud` de `base-territorial-rl-municip-macsaud` nos 5.597 municípios com vínculo), não a macrorregião do IBGE.
- O município ignorado nacional (`co_municdv` `9999999`) tem `co_municip` nulo: o conversor trata `999999` como valor de preenchimento. Não use `co_municip` como chave sem excluir esse registro; `co_municdv` é único nas 5.725 linhas.
- Latitude, longitude, altitude e área são texto, com vírgula decimal (`-11,9355403047646`, `7066,702`): troque a vírgula por ponto antes de converter para número. Há nulos (93 sem coordenadas, 100 sem área).
- Os nomes (`ds_nome`) vêm sem acentuação (`Brazlandia`, `Sao Paulo`); os registros de município ignorado vêm em caixa mista.
- `co_alter`, `co_alterdv`, `nu_ordem` e `nu_ordmap` estão vazias nas 5.725 linhas do ZIP de 2026-06.
- Só a versão mais recente do ZIP (a de 2026-06, na conferência desta página) está no lake: o dataset reflete o cadastro de um mês, não uma série histórica. Para analisar outra versão, converta o ZIP dela separadamente, e não misture tabelas de versões diferentes.

## Exemplos

### Consulta sobre o lake (polars)

Quantos municípios ativos há por UF?

```python
import polars as pl

(
    pl.scan_parquet("lake/datasus/base-territorial-tb-municip/*.parquet")
    .filter(pl.col("co_status") == "ATIVO")
    .group_by("uf")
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
