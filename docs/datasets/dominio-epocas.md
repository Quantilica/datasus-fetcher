---
dataset:
  id: dominio-epocas
  fonte: datasus
  titulo: 'Domínios - Vínculo coluna → tabela por época'
  resumo: 'Para as colunas cujo código muda de sentido com o tempo, a tabela de domínio de cada período.'
  orgao: Ministério da Saúde — DATASUS
  pagina_oficial: ftp://ftp.datasus.gov.br/dissemin/publicos/
  licenca: 'Sem licença declarada; dados públicos pela Lei 12.527/2011 (LAI) e Decreto 8.777/2016 (declaração do próprio fetcher, `FetcherInfo.licenca`)'
  periodicidade: 'a cada versão do fetcher'
  cobertura:
    inicio: '1979'
    fim: em-curso
  unidade: 'um período de uma coluna de um conjunto e a sua tabela de domínio'
  granularidade:
    espacial: 'não se aplica (tabela de referência)'
    temporal: 'vigência do pacote de tabelas'
  formato_bruto: 'gerado dos contratos (sem arquivo bruto)'
  lake:
    estado: convertido
    particoes: []
    chave: [dataset, coluna, desde, ate]
    colunas: 10
  unidades_de_medida:
    posicao: 'número inteiro: ordem ou posição (ver Descrição)'
    tamanho: 'número inteiro: ordem ou posição (ver Descrição)'
  dados_pessoais: nenhum
  eras: []
  revisado_em: '2026-12-31'
  versao_fetcher: 0.27.0
---

# Domínios - Vínculo coluna → tabela por época (`dominio-epocas`)

## Resumo

Alguns códigos mudam de sentido com o tempo (a especialidade `09` do SIH, o caráter da internação, a escolaridade do SIM). Para essas colunas, este conjunto diz qual tabela de domínio vale em cada período. Período sem linha não tem rótulo.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `datasus/dominio-epocas` |
| Órgão | Ministério da Saúde — DATASUS |
| Página oficial | ftp://ftp.datasus.gov.br/dissemin/publicos/ |
| Licença | Sem licença declarada; dados públicos pela Lei 12.527/2011 (LAI) e Decreto 8.777/2016 (declaração do próprio fetcher, `FetcherInfo.licenca`) |
| Periodicidade | a cada versão do fetcher |
| Cobertura | 1979 a em-curso |
| Unidade (uma linha) | um período de uma coluna de um conjunto e a sua tabela de domínio |
| Granularidade | espacial: não se aplica (tabela de referência); temporal: vigência do pacote de tabelas |
| Formato bruto | gerado dos contratos (sem arquivo bruto) |
| Estado no lake | convertido |
| Partições | — |
| Chave | `dataset`, `coluna`, `desde`, `ate` |
| Colunas | 10 |
| Unidades de medida | `posicao`: número inteiro: ordem ou posição (ver Descrição); `tamanho`: número inteiro: ordem ou posição (ver Descrição) |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-12-31 |
| Versão do fetcher | 0.27.0 |

## Origem e coleta

Este conjunto não vem do FTP: o conversor o gera a partir da chave `dominios_por_epoca` dos contratos de colunas empacotados (`contratos/*.columns.toml`), e lê o `tipo_tabela` real de cada tabela nos demais `dominio-*`.

## Conteúdo

162 linhas (período por coluna) de 118 colunas em 25 conjuntos.

Um período só entra quando a tabela confere com o dado e com o dicionário ou leiaute oficial em todos os anos dele.

## Variáveis

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `dataset` | `dataset` | texto | Dataset de dados que tem a coluna codificada. | — | — |
| `coluna` | `coluna` | texto | Nome da coluna no lake (contrato de colunas do dataset). | — | — |
| `nome_na_fonte` | `nome_na_fonte` | texto | Nome da coluna na fonte (primeiro `nome_na_fonte` do contrato). | — | — |
| `dominio_dataset` | `dominio_dataset` | texto | Dataset da tabela de domínio que vale no período. | — | — |
| `dominio_tabela` | `dominio_tabela` | texto | Tabela, dentro do dataset de domínio (coluna `tabela`), que vale no período. | — | — |
| `tipo_tabela` | `tipo_tabela` | texto | `tipo_tabela` da tabela de destino no dataset de domínio; nulo se a tabela não existe no lake. | — | — |
| `posicao` | `posicao` | inteiro | Posição (base 1) do código dentro do valor da coluna, quando só parte dele é o código; nulo se o valor inteiro é o código. | — | — |
| `tamanho` | `tamanho` | inteiro | Tamanho dessa parte; nulo se o valor inteiro é o código. | — | — |
| `desde` | `desde` | texto | Primeiro ano (`AAAA`) ou competência (`AAAA-MM`) do período, pela partição do lake (`ano`, `mes`); nulo se o período não tem início. | — | — |
| `ate` | `ate` | texto | Último ano ou competência do período (inclusive); nulo se o período não tem fim. Linha fora de todos os períodos da coluna fica sem rótulo. | — | — |

## No lake

- **Dataset no lake:** `datasus/dominio-epocas`, sem partições.
- **Chave:** `dataset`, `coluna`, `desde` e `ate`.
- **Esquema de referência:** `dominio-epocas.schema.json`.

## Cuidados de uso

- O período é o da partição do lake (`ano` e, nos conjuntos mensais, `mes`, a competência do arquivo), não a data do evento.
- `desde` e `ate` são `AAAA` ou `AAAA-MM` e valem as duas pontas; nulo é intervalo aberto.
- A vigência da tabela é a do fim do período; no período aberto, a corrente.
- Linha de ano fora de todos os períodos fica sem rótulo, de propósito.
- Exige um `quantilica-cli` que leia este conjunto; um anterior deixa essas colunas sem rótulo.

## Exemplos

### Consulta sobre o lake (polars)

Que tabelas valem para o caráter da internação do `sih-rd`?

```python
import polars as pl

epocas = pl.read_parquet("lake/datasus/dominio-epocas/*.parquet")

epocas.filter(
    pl.col("dataset") == "sih-rd", pl.col("coluna") == "codigo_carater_internacao"
).select("dominio_dataset", "dominio_tabela", "desde", "ate")
```

O caminho `lake/` é a raiz do lake (a pasta que contém `datasus/`).

### Pela linha de comando

```bash
# cada ano sai rotulado pela tabela do seu período
quantilica lake rotular datasus sih-rd -p ano=1999,2008 -c codigo_carater_internacao -o rd.parquet
```

## Referências

- **Dicionários e leiautes do DATASUS** (SIM, SINASC, SIH e SIA), que acompanham os pacotes de tabelas.
- **Portal de Transferência de Arquivos do DATASUS**: https://datasus.saude.gov.br/transferencia-de-arquivos/
