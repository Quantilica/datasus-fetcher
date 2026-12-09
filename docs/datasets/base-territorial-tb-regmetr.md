---
dataset:
  id: base-territorial-tb-regmetr
  fonte: datasus
  colecao: base-territorial
  titulo: Base Territorial - Regiões Metropolitanas
  resumo: As regiões metropolitanas da Base Territorial do DATASUS, com código de 4 dígitos e nome.
  orgao: Ministério da Saúde — DATASUS
  pagina_oficial: ftp://ftp.datasus.gov.br/territorio/
  licenca: 'Sem licença declarada; dados públicos pela Lei 12.527/2011 (LAI) e Decreto 8.777/2016 (declaração do próprio fetcher, `FetcherInfo.licenca`); os informes técnicos do DATASUS citam o art. 8º da LAI (transparência ativa): https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2011/lei/l12527.htm'
  periodicidade: por versão publicada (sem periodicidade regular)
  cobertura:
    inicio: '2023'
    fim: em-curso
  unidade: 'uma região metropolitana (ou uma linha de apoio: município ignorado, fora da região metropolitana)'
  granularidade:
    espacial: região metropolitana
    temporal: versão (mês de publicação)
  formato_bruto: ZIP mensal com uma tabela em DBF (e em CSV, XML e TXT); o conversor lê o DBF
  lake:
    estado: convertido
    particoes: []
    chave:
    - co_regmetr
    colunas: 7
  dados_pessoais: nenhum
  eras: []
  revisado_em: '2026-12-09'
  versao_fetcher: 0.22.2
---

# Base Territorial - Regiões Metropolitanas (`base-territorial-tb-regmetr`)

## Resumo

O `base-territorial-tb-regmetr` guarda a tabela `tb_regmetr` da Base Territorial do DATASUS. Cada linha é uma região metropolitana (ou uma linha de apoio: município ignorado, fora da região metropolitana); são 114 linhas na versão 2026-06 do ZIP. É uma das 22 tabelas da coleção `base-territorial`; o que vale para todas elas (de onde vêm, como o fetcher as baixa e a versão convertida) está na seção [Base territorial](../README.md#base-territorial) da página da fonte.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `datasus/base-territorial-tb-regmetr` |
| Órgão | Ministério da Saúde — DATASUS |
| Página oficial | ftp://ftp.datasus.gov.br/territorio/ |
| Licença | Sem licença declarada; dados públicos pela Lei 12.527/2011 (LAI) e Decreto 8.777/2016 (declaração do próprio fetcher, `FetcherInfo.licenca`); os informes técnicos do DATASUS citam o art. 8º da LAI (transparência ativa): https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2011/lei/l12527.htm |
| Periodicidade | por versão publicada (sem periodicidade regular) |
| Cobertura | 2023 a em-curso |
| Unidade (uma linha) | uma região metropolitana (ou uma linha de apoio: município ignorado, fora da região metropolitana) |
| Granularidade | espacial: região metropolitana; temporal: versão (mês de publicação) |
| Formato bruto | ZIP mensal com uma tabela em DBF (e em CSV, XML e TXT); o conversor lê o DBF |
| Estado no lake | convertido |
| Partições | — |
| Chave | `co_regmetr` |
| Colunas | 7 |
| Unidades de medida | — |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-12-09 |
| Versão do fetcher | 0.22.2 |

## Origem e coleta

- **Coleção:** `base-territorial`, o ZIP mensal da Base Territorial que o DATASUS publica em `/territorio/tabelas`. A coleta, os nomes dos arquivos e a escolha da versão são os mesmos das 22 tabelas (ver a seção [Base territorial](../README.md#base-territorial) da página da fonte).
- **Na fonte:** `tb_regmetr.dbf`, com os equivalentes `tb_regmetr.csv`, `tb_regmetr.xml` e `tb_regmetr.txt` e o layout oficial `tb_regmetr_layout.txt` dentro do ZIP.
- **No lake:** o conversor lê o `.dbf` (os tipos vêm declarados) e só usaria o `.csv` se a tabela não tivesse `.dbf`.

## Conteúdo

Tabela de domínio das regiões metropolitanas: 62 `S` (regiões) e 52 `N` (linhas de apoio, como `Fora Da Regiao Metropolitana - <UF>`, de código terminado em `90`, e `Municipio Ignorado - <UF>`). O vínculo dos municípios às regiões está em `base-territorial-rl-municip-regmetr`.

- **Unidade de análise:** uma região metropolitana (ou uma linha de apoio: município ignorado, fora da região metropolitana).
- **Cobertura:** a versão 2026-06 do ZIP (`06-base_territorial_jun26`), a mais recente na conferência de 2026-12-09; a fonte publica uma versão por mês desde 2023 e cada versão é um retrato do cadastro, não uma série histórica.
- **Eras:** nenhuma quebra de layout ou de classificação registrada.

## Variáveis

Descrições do layout oficial do ZIP quando o campo consta dele, do informe `bases_territoriais.pdf` e do que se observa nos valores (conferido em 2026-12-09 contra o ZIP de 2026-06). Quando o nome do campo no arquivo não corresponde ao do layout oficial, a descrição diz o que o campo contém. `Tipo` vem do esquema de referência; `Período` é `todos` porque há uma só versão convertida. `Na fonte` é o nome do campo no DBF.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `co_regmetr` | `CO_REGMETR` | texto | Código da região metropolitana (4 dígitos; os dois primeiros são o código da UF); os terminados em `90` são `Fora da região metropolitana` | — | todos |
| `co_status` | `CO_STATUS` | texto | `S` nas 62 regiões metropolitanas e `N` nas 52 linhas de apoio (município ignorado, fora da região metropolitana) | S, N | todos |
| `co_tipo` | `CO_TIPO` | texto | Igual a `co_status` nas 114 linhas (`S` ou `N`) | S, N | todos |
| `ds_nome` | `DS_NOME` | texto | Nome do registro | — | todos |
| `ds_nomepad` | `DS_NOMEPAD` | texto | Nome padronizado, sem acentuação e em letras maiúsculas | — | todos |
| `ds_abrev` | `DS_ABREV` | texto | Nome abreviado | — | todos |
| `nu_ordem` | `NU_ORDEM` | texto | Código de ordenação do registro: `1` nas regiões metropolitanas (`S`) e `8` nas linhas de apoio (`N`) | 1, 8 | todos |

## No lake

- **Dataset no lake:** `datasus/base-territorial-tb-regmetr`, sem partições, com um arquivo Parquet (`tb_regmetr.parquet`) regravado quando chega um ZIP mais novo. O Parquet registra o ZIP de origem.
- **Chave:** `co_regmetr`, única nas 114 linhas (conferido em 2026-12-09).
- **Tipos** (7 colunas): texto: 7. Os códigos ficam como texto, preservando os zeros à esquerda.
- **Transformações do conversor:** nomes de coluna em minúsculas; textos aparados (espaços das pontas saem); valores de preenchimento (texto vazio, `NA`, `null`, `None`, `999999`, `00000000`, conforme `SENTINEL_NULLS`) viram nulo; registros marcados como excluídos no DBF são descartados. A tabela não leva coluna de UF nem `_origem`.
- **Esquema de referência:** `base-territorial-tb-regmetr.schema.json`, gerado por conversão local do ZIP de 2026-06.

## Cuidados de uso

- Filtre `co_status == "S"` para ficar só com as regiões metropolitanas; as 52 linhas `N` recebem os municípios que não pertencem a nenhuma. `co_tipo` repete `co_status` nas 114 linhas.
- O nome da coluna `co_regmetr` difere do da tabela de vínculos (`co_regmet` em `base-territorial-rl-municip-regmetr`); a junção é por valor.
- Só a versão mais recente do ZIP (a de 2026-06, na conferência desta página) está no lake: o dataset reflete o cadastro de um mês, não uma série histórica. Para analisar outra versão, converta o ZIP dela separadamente, e não misture tabelas de versões diferentes.

## Exemplos

### Consulta sobre o lake (polars)

Quantas regiões metropolitanas há por UF?

```python
import polars as pl

(
    pl.scan_parquet("lake/datasus/base-territorial-tb-regmetr/*.parquet")
    .filter(pl.col("co_status") == "S")
    .group_by(pl.col("co_regmetr").str.slice(0, 2).alias("co_uf"))
    .agg(pl.len().alias("regioes"))
    .sort("regioes", descending=True)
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
datasus-fetcher convert -i ./data -o ./lake --dataset base-territorial-tb-regmetr
```

## Referências

- **Servidor FTP do DATASUS**: `ftp://ftp.datasus.gov.br/territorio/tabelas`
- **Portal de Transferência de Arquivos do DATASUS**: https://datasus.saude.gov.br/transferencia-de-arquivos/
- **TabNet DATASUS**: https://datasus.saude.gov.br/informacoes-de-saude-tabnet/
- **Documentação `bases_territoriais.pdf` e `registro_de_alteracoes.pdf`**: `ftp://ftp.datasus.gov.br/territorio/doc`
- **IBGE — Divisão Político-Administrativa e malha territorial**: https://www.ibge.gov.br/geociencias/organizacao-do-territorio.html
