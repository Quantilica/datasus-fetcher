---
dataset:
  id: base-territorial-tb-uf
  fonte: datasus
  colecao: base-territorial
  titulo: Base Territorial - Unidades da Federação
  resumo: As 27 unidades da federação (e duas linhas de apoio) da Base Territorial do DATASUS, com código IBGE, sigla e nome.
  orgao: Ministério da Saúde — DATASUS
  pagina_oficial: ftp://ftp.datasus.gov.br/territorio/
  licenca: 'Sem licença declarada; dados públicos pela Lei 12.527/2011 (LAI) e Decreto 8.777/2016 (declaração do próprio fetcher, `FetcherInfo.licenca`); os informes técnicos do DATASUS citam o art. 8º da LAI (transparência ativa): https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2011/lei/l12527.htm'
  periodicidade: por versão publicada (sem periodicidade regular)
  cobertura:
    inicio: '2023'
    fim: em-curso
  unidade: uma unidade da federação (27 ativas, mais a linha de ignorado/exterior e a do extinto Território de Fernando de Noronha)
  granularidade:
    espacial: UF
    temporal: versão (mês de publicação)
  formato_bruto: ZIP mensal com uma tabela em DBF (e em CSV, XML e TXT); o conversor lê o DBF
  lake:
    estado: convertido
    particoes: []
    chave:
    - co_uf
    colunas: 8
  dados_pessoais: nenhum
  eras: []
  revisado_em: '2026-12-09'
  versao_fetcher: 0.22.2
---

# Base Territorial - Unidades da Federação (`base-territorial-tb-uf`)

## Resumo

O `base-territorial-tb-uf` guarda a tabela `tb_uf` da Base Territorial do DATASUS. Cada linha é uma unidade da federação (27 ativas, mais a linha de ignorado/exterior e a do extinto Território de Fernando de Noronha); são 29 linhas na versão 2026-06 do ZIP. É uma das 22 tabelas da coleção `base-territorial`; o que vale para todas elas (de onde vêm, como o fetcher as baixa e a versão convertida) está na seção [Base territorial](../README.md#base-territorial) da página da fonte.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `datasus/base-territorial-tb-uf` |
| Órgão | Ministério da Saúde — DATASUS |
| Página oficial | ftp://ftp.datasus.gov.br/territorio/ |
| Licença | Sem licença declarada; dados públicos pela Lei 12.527/2011 (LAI) e Decreto 8.777/2016 (declaração do próprio fetcher, `FetcherInfo.licenca`); os informes técnicos do DATASUS citam o art. 8º da LAI (transparência ativa): https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2011/lei/l12527.htm |
| Periodicidade | por versão publicada (sem periodicidade regular) |
| Cobertura | 2023 a em-curso |
| Unidade (uma linha) | uma unidade da federação (27 ativas, mais a linha de ignorado/exterior e a do extinto Território de Fernando de Noronha) |
| Granularidade | espacial: UF; temporal: versão (mês de publicação) |
| Formato bruto | ZIP mensal com uma tabela em DBF (e em CSV, XML e TXT); o conversor lê o DBF |
| Estado no lake | convertido |
| Partições | — |
| Chave | `co_uf` |
| Colunas | 8 |
| Unidades de medida | — |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-12-09 |
| Versão do fetcher | 0.22.2 |

## Origem e coleta

- **Coleção:** `base-territorial`, o ZIP mensal da Base Territorial que o DATASUS publica em `/territorio/tabelas`. A coleta, os nomes dos arquivos e a escolha da versão são os mesmos das 22 tabelas (ver a seção [Base territorial](../README.md#base-territorial) da página da fonte).
- **Na fonte:** `tb_uf.dbf`, com os equivalentes `tb_uf.csv`, `tb_uf.xml` e `tb_uf.txt` e o layout oficial `tb_uf_layout.txt` dentro do ZIP.
- **No lake:** o conversor lê o `.dbf` (os tipos vêm declarados) e só usaria o `.csv` se a tabela não tivesse `.dbf`.

## Conteúdo

Tabela de domínio das UFs. Tem 29 linhas: as 27 UFs com `co_status` igual a `ATIVO`, a linha `IG` de ignorado/exterior (`co_uf` `0`) e `FN`, o extinto Território Federal de Fernando de Noronha (`co_uf` `20`, `EXTINT`). É a tabela a que os códigos de UF de `base-territorial-tb-municip` (`co_uf`) se referem.

- **Unidade de análise:** uma unidade da federação (27 ativas, mais a linha de ignorado/exterior e a do extinto Território de Fernando de Noronha).
- **Cobertura:** a versão 2026-06 do ZIP (`06-base_territorial_jun26`), a mais recente na conferência de 2026-12-09; a fonte publica uma versão por mês desde 2023 e cada versão é um retrato do cadastro, não uma série histórica.
- **Eras:** nenhuma quebra de layout ou de classificação registrada.

## Variáveis

Descrições do layout oficial do ZIP quando o campo consta dele, do informe `bases_territoriais.pdf` e do que se observa nos valores (conferido em 2026-12-09 contra o ZIP de 2026-06). Quando o nome do campo no arquivo não corresponde ao do layout oficial, a descrição diz o que o campo contém. `Tipo` vem do esquema de referência; `Período` é `todos` porque há uma só versão convertida. `Na fonte` é o nome do campo no DBF.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `co_uf` | `CO_UF` | texto | Código da UF (2 dígitos, padrão IBGE); `0` na linha de ignorado/exterior | — | todos |
| `ds_sigla` | `DS_SIGLA` | texto | Sigla da UF (`IG` na linha de ignorado/exterior, `FN` na de Fernando de Noronha) | — | todos |
| `co_status` | `CO_STATUS` | texto | Situação do registro: `ATIVO` nas 27 UFs, `EXTINT` no Território Federal de Fernando de Noronha e `IGNOR` na linha de ignorado/exterior | ATIVO, EXTINT, IGNOR | todos |
| `ds_nome` | `DS_NOME` | texto | Nome do registro | — | todos |
| `ds_nomepad` | `DS_NOMEPAD` | texto | Nome padronizado, sem acentuação e em letras maiúsculas | — | todos |
| `co_sucess` | `CO_SUCESS` | texto | Código da região do país a que a UF pertence (conferido contra as UFs de cada região; `0` nas linhas de ignorado e de UF extinta). O nome do campo, herdado do arquivo, não é o do layout oficial, que reserva `CO_SUCESS` ao sucessor da UF | 1 Norte, 2 Nordeste, 3 Sudeste, 4 Sul, 5 Centro-Oeste, 0 sem região | todos |
| `co_regiao` | `CO_REGIAO` | texto | Valor numérico de significado não documentado (RO 34082366, AC 9222577, CE 31314). Pela posição no layout oficial seria a área (`NU_AREA`), mas não guarda proporção com a área das UFs: não serve como código de região nem como área | — | todos |
| `nu_area` | `NU_AREA` | texto | Código de ordenação do registro (`1` nas 27 UFs, `6` na UF extinta, `8` no ignorado). O layout oficial chama esse campo `NU_ORDEM`; o arquivo traz o nome `NU_AREA` | 1, 6, 8 | todos |

## No lake

- **Dataset no lake:** `datasus/base-territorial-tb-uf`, sem partições, com um arquivo Parquet (`tb_uf.parquet`) regravado quando chega um ZIP mais novo. O Parquet registra o ZIP de origem.
- **Chave:** `co_uf`, única nas 29 linhas (conferido em 2026-12-09).
- **Tipos** (8 colunas): texto: 8. Os códigos ficam como texto, preservando os zeros à esquerda.
- **Transformações do conversor:** nomes de coluna em minúsculas; textos aparados (espaços das pontas saem); valores de preenchimento (texto vazio, `NA`, `null`, `None`, `999999`, `00000000`, conforme `SENTINEL_NULLS`) viram nulo; registros marcados como excluídos no DBF são descartados. A tabela não leva coluna de UF nem `_origem`.
- **Esquema de referência:** `base-territorial-tb-uf.schema.json`, gerado por conversão local do ZIP de 2026-06.

## Cuidados de uso

- Três colunas do arquivo não têm o conteúdo que o nome indica: `co_sucess` traz o código da região do país (1 a 5; conferido contra as UFs de cada região), `co_regiao` traz um número de significado não documentado e `nu_area` traz o código de ordenação (`1`, `6` ou `8`). Para a região da UF, use `co_sucess` ou `base-territorial-tb-regiao`; não use `co_regiao` como região nem como área (RO `34082366`, CE `31314`). O layout oficial (`tb_uf_layout.txt`) lista dez campos, de `CO_SUCESS` a `NU_ORDEM`, e o arquivo traz oito: os três últimos valores correspondem a `CO_REGIAO`, `NU_AREA` e `NU_ORDEM` do layout, mas levam os nomes `co_sucess`, `co_regiao` e `nu_area`. Conferido em 2026-12-09 contra o ZIP de 2026-06.
- Para as 27 UFs, filtre `co_status == "ATIVO"`: sem o filtro entram a linha de ignorado/exterior e Fernando de Noronha.
- Só a versão mais recente do ZIP (a de 2026-06, na conferência desta página) está no lake: o dataset reflete o cadastro de um mês, não uma série histórica. Para analisar outra versão, converta o ZIP dela separadamente, e não misture tabelas de versões diferentes.

## Exemplos

### Consulta sobre o lake (polars)

Quais são as 27 UFs ativas, com sigla e código?

```python
import polars as pl

(
    pl.scan_parquet("lake/datasus/base-territorial-tb-uf/*.parquet")
    .filter(pl.col("co_status") == "ATIVO")
    .select("co_uf", "ds_sigla", "ds_nome")
    .sort("co_uf")
    .collect()
)
```

O caminho `lake/` é a raiz do lake (a pasta que contém `datasus/`). A consulta foi executada em 2026-12-09 sobre a conversão do ZIP de 2026-06. Devolve 27 linhas.

### Pela linha de comando (`datasus-fetcher`)

```bash
# baixa o ZIP da coleção `base-territorial` (`--dry-run` só lista)
datasus-fetcher sync base-territorial -o ./data --docs --aux

# converte para o lake só esta tabela (a coleção inteira: --dataset base-territorial)
datasus-fetcher convert -i ./data -o ./lake --dataset base-territorial-tb-uf
```

## Referências

- **Servidor FTP do DATASUS**: `ftp://ftp.datasus.gov.br/territorio/tabelas`
- **Portal de Transferência de Arquivos do DATASUS**: https://datasus.saude.gov.br/transferencia-de-arquivos/
- **TabNet DATASUS**: https://datasus.saude.gov.br/informacoes-de-saude-tabnet/
- **Documentação `bases_territoriais.pdf` e `registro_de_alteracoes.pdf`**: `ftp://ftp.datasus.gov.br/territorio/doc`
- **IBGE — Divisão Político-Administrativa e malha territorial**: https://www.ibge.gov.br/geociencias/organizacao-do-territorio.html
