---
dataset:
  id: dominio-colunas
  fonte: datasus
  titulo: 'Domínios - Vínculo coluna → tabela'
  resumo: 'Para cada coluna codificada dos conjuntos do DATASUS, a tabela de domínio que dá o rótulo do código.'
  orgao: Ministério da Saúde — DATASUS
  pagina_oficial: ftp://ftp.datasus.gov.br/dissemin/publicos/
  licenca: 'Sem licença declarada; dados públicos pela Lei 12.527/2011 (LAI) e Decreto 8.777/2016 (declaração do próprio fetcher, `FetcherInfo.licenca`)'
  periodicidade: 'a cada versão do fetcher'
  cobertura:
    inicio: '1979'
    fim: em-curso
  unidade: 'um vínculo entre uma coluna de um conjunto e uma tabela de domínio'
  granularidade:
    espacial: 'não se aplica (tabela de referência)'
    temporal: 'vigência do pacote de tabelas'
  formato_bruto: 'gerado dos contratos (sem arquivo bruto)'
  lake:
    estado: convertido
    particoes: []
    chave: [dataset, coluna, dominio_dataset, dominio_tabela]
    colunas: 9
  unidades_de_medida:
    posicao: 'número inteiro: ordem ou posição (ver Descrição)'
    tamanho: 'número inteiro: ordem ou posição (ver Descrição)'
  dados_pessoais: nenhum
  eras: []
  revisado_em: '2026-12-31'
  versao_fetcher: 0.27.0
---

# Domínios - Vínculo coluna → tabela (`dominio-colunas`)

## Resumo

Para cada coluna codificada dos conjuntos do DATASUS, a tabela de domínio que dá o rótulo do código. Os dados ficam com o código como a fonte publica; o rótulo vem destas tabelas, juntado na consulta.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `datasus/dominio-colunas` |
| Órgão | Ministério da Saúde — DATASUS |
| Página oficial | ftp://ftp.datasus.gov.br/dissemin/publicos/ |
| Licença | Sem licença declarada; dados públicos pela Lei 12.527/2011 (LAI) e Decreto 8.777/2016 (declaração do próprio fetcher, `FetcherInfo.licenca`) |
| Periodicidade | a cada versão do fetcher |
| Cobertura | 1979 a em-curso |
| Unidade (uma linha) | um vínculo entre uma coluna de um conjunto e uma tabela de domínio |
| Granularidade | espacial: não se aplica (tabela de referência); temporal: vigência do pacote de tabelas |
| Formato bruto | gerado dos contratos (sem arquivo bruto) |
| Estado no lake | convertido |
| Partições | — |
| Chave | `dataset`, `coluna`, `dominio_dataset`, `dominio_tabela` |
| Colunas | 9 |
| Unidades de medida | `posicao`: número inteiro: ordem ou posição (ver Descrição); `tamanho`: número inteiro: ordem ou posição (ver Descrição) |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-12-31 |
| Versão do fetcher | 0.27.0 |

## Origem e coleta

Este conjunto não vem do FTP: o conversor o gera a partir das chaves `dominio`, `dominio_posicao`, `dominio_tamanho` e `dominios_agrupamento` dos contratos de colunas empacotados (`contratos/*.columns.toml`), e lê o `tipo_tabela` real de cada tabela nos demais `dominio-*`.

## Conteúdo

3368 vínculos: 2875 principais (um por coluna codificada, em 106 conjuntos) e 493 de agrupamento. As colunas cujo código mudou de sentido com o tempo estão em [`dominio-epocas`](dominio-epocas.md), e não aqui.

Uma ligação só é declarada quando o `.def` do TabWin do conjunto aponta a tabela e os valores do lake a confirmam. As colunas sem ligação têm o motivo na lista versionada `scripts/mapa_dominios/sem_dominio.tsv` do repositório, e as ligações com menos de 99% dos registros rotulados, em `ressalvas.tsv`.

## Variáveis

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `dataset` | `dataset` | texto | Dataset de dados que tem a coluna codificada. | — | — |
| `coluna` | `coluna` | texto | Nome da coluna no lake (contrato de colunas do dataset). | — | — |
| `nome_na_fonte` | `nome_na_fonte` | texto | Nome da coluna na fonte (primeiro `nome_na_fonte` do contrato). | — | — |
| `dominio_dataset` | `dominio_dataset` | texto | Dataset da tabela de domínio (`dominio-<sistema>` ou `dominio-comum`). Só datasets no esquema de domínio: município/território (`base-territorial-conversao`) e outras fontes (`sigtap`, `ibge-referencia`) têm esquema próprio e ficam fora. | — | — |
| `dominio_tabela` | `dominio_tabela` | texto | Tabela dentro do dataset de domínio (coluna `tabela`). | — | — |
| `tipo_tabela` | `tipo_tabela` | texto | `tipo_tabela` REAL da tabela de destino no dataset de domínio (`rotulo` ou `agrupamento`: uma tabela de `dominio` pode ser `agrupamento`); nulo se a tabela não existe no lake. | — | — |
| `posicao` | `posicao` | inteiro | Posição (base 1) do código dentro do valor da coluna, quando só parte dele é o código; nulo se o valor inteiro é o código. | — | — |
| `tamanho` | `tamanho` | inteiro | Tamanho dessa parte; nulo se o valor inteiro é o código. | — | — |
| `principal` | `principal` | lógico | Verdadeiro na tabela que decodifica a coluna (`dominio`); falso nas de agrupamento. | — | — |

## No lake

- **Dataset no lake:** `datasus/dominio-colunas`, sem partições.
- **Chave:** `dataset`, `coluna`, `dominio_dataset` e `dominio_tabela`.
- **Esquema de referência:** `dominio-colunas.schema.json`.

## Cuidados de uso

- A ligação vale para o conjunto inteiro, e o `rotular` usa a vigência corrente. Coluna cujo código mudou de sentido entre épocas é ligada por período em `dominio-epocas`; sem isso, não tem ligação (motivo em `sem_dominio.tsv`).
- Anos antigos com outra numeração podem ficar sem rótulo (ver `ressalvas.tsv`). O que se sabe que pode sair com rótulo impreciso, ou não foi verificado, está em `conflitos_aceitos.tsv`, nas linhas "resíduo" e "não verificado".
- Coluna ausente daqui não significa que a coluna não seja codificada: veja o motivo em `sem_dominio.tsv`.
- Regenerado a cada conversão que cria ou atualiza um `dominio-*`, com os contratos da versão instalada.

## Exemplos

### Consulta sobre o lake (polars)

Quais colunas do `sim-do-cid10` têm rótulo, e em que tabela?

```python
import polars as pl

vinculos = pl.read_parquet("lake/datasus/dominio-colunas/*.parquet")

vinculos.filter(pl.col("dataset") == "sim-do-cid10", pl.col("principal")).select(
    "coluna", "dominio_dataset", "dominio_tabela", "posicao", "tamanho"
)
```

O caminho `lake/` é a raiz do lake (a pasta que contém `datasus/`).

### Pela linha de comando

```bash
# rótulos juntados a um conjunto, a partir deste vínculo
quantilica lake rotular datasus sim-do-cid10 -p ano=2022 -c sexo,codigo_raca_cor -o do_rotulado.csv
```

## Referências

- **TabWin — arquivos `.def`** dos pacotes de tabelas auxiliares, que dizem a tabela de cada campo.
- **Portal de Transferência de Arquivos do DATASUS**: https://datasus.saude.gov.br/transferencia-de-arquivos/
- **TabNet DATASUS**: https://datasus.saude.gov.br/informacoes-de-saude-tabnet/
