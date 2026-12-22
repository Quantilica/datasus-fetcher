---
dataset:
  id: base-territorial-tb-divadmant
  fonte: datasus
  colecao: base-territorial
  titulo: Base Territorial - Divisões Administrativas Estaduais (anterior)
  resumo: Cópia da tabela de divisões administrativas estaduais da Base Territorial
    do DATASUS, que o arquivo publica com o sufixo `ant`.
  orgao: Ministério da Saúde — DATASUS
  pagina_oficial: ftp://ftp.datasus.gov.br/territorio/
  licenca: 'Sem licença declarada; dados públicos pela Lei 12.527/2011 (LAI) e Decreto
    8.777/2016 (declaração do próprio fetcher, `FetcherInfo.licenca`); os informes
    técnicos do DATASUS citam o art. 8º da LAI (transparência ativa): https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2011/lei/l12527.htm'
  periodicidade: por versão publicada (sem periodicidade regular)
  cobertura:
    inicio: '2023'
    fim: em-curso
  unidade: 'uma divisão administrativa estadual (ou uma linha de apoio: ignorado,
    sem divisão)'
  granularidade:
    espacial: divisão administrativa estadual
    temporal: versão (mês de publicação)
  formato_bruto: ZIP mensal com uma tabela em DBF; o conversor lê o DBF
  lake:
    estado: convertido
    particoes: []
    chave:
    - codigo_divisao_administrativa
    colunas: 6
  dados_pessoais: nenhum
  eras: []
  revisado_em: '2026-12-09'
  versao_fetcher: 0.22.2
---

# Base Territorial - Divisões Administrativas Estaduais (anterior) (`base-territorial-tb-divadmant`)

## Resumo

O `base-territorial-tb-divadmant` guarda a tabela `tb_divadmant` da Base Territorial do DATASUS. Cada linha é uma divisão administrativa estadual (ou uma linha de apoio: ignorado, sem divisão); são 261 linhas na versão 2026-06 do ZIP. É uma das 22 tabelas da coleção `base-territorial`; o que vale para todas elas (de onde vêm, como o fetcher as baixa e a versão convertida) está na seção [Base territorial](../README.md#base-territorial) da página da fonte.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `datasus/base-territorial-tb-divadmant` |
| Órgão | Ministério da Saúde — DATASUS |
| Página oficial | ftp://ftp.datasus.gov.br/territorio/ |
| Licença | Sem licença declarada; dados públicos pela Lei 12.527/2011 (LAI) e Decreto 8.777/2016 (declaração do próprio fetcher, `FetcherInfo.licenca`); os informes técnicos do DATASUS citam o art. 8º da LAI (transparência ativa): https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2011/lei/l12527.htm |
| Periodicidade | por versão publicada (sem periodicidade regular) |
| Cobertura | 2023 a em-curso |
| Unidade (uma linha) | uma divisão administrativa estadual (ou uma linha de apoio: ignorado, sem divisão) |
| Granularidade | espacial: divisão administrativa estadual; temporal: versão (mês de publicação) |
| Formato bruto | ZIP mensal com uma tabela em DBF; o conversor lê o DBF |
| Estado no lake | convertido |
| Partições | — |
| Chave | `co_divadm` |
| Colunas | 6 |
| Unidades de medida | — |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-12-09 |
| Versão do fetcher | 0.22.2 |

## Origem e coleta

- **Coleção:** `base-territorial`, o ZIP mensal da Base Territorial que o DATASUS publica em `/territorio/tabelas`. A coleta, os nomes dos arquivos e a escolha da versão são os mesmos das 22 tabelas (ver a seção [Base territorial](../README.md#base-territorial) da página da fonte).
- **Na fonte:** `tb_divadmant.dbf` dentro do ZIP.
- **No lake:** o conversor lê o `.dbf` (os tipos vêm declarados) e só usaria o `.csv` se a tabela não tivesse `.dbf`.

## Conteúdo

O ZIP traz, ao lado de `tb_divadm`, a tabela `tb_divadmant`, só em formato DBF (sem `.csv`, `.xml`, `.txt` nem layout). O sufixo `ant` sugere uma versão anterior da tabela, mas no ZIP de 2026-06 as 261 linhas são idênticas às de `base-territorial-tb-divadm`, coluna a coluna (conferido em 2026-12-09). O significado de `ant` não consta da documentação oficial consultada.

- **Unidade de análise:** uma divisão administrativa estadual (ou uma linha de apoio: ignorado, sem divisão).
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
| `codigo_divisao_administrativa` | `CO_DIVADM` | texto | Código da divisão administrativa estadual anterior (4 dígitos; os dois primeiros são o código da UF; 0000 é ignorado/exterior). | — | — |
| `situacao` | `CO_STATUS` | texto | Situação do registro (ATIVO, IGNOR, OUTROS ou TRANSF). | — | — |
| `nome` | `DS_NOME` | texto | Nome do registro. | — | — |
| `nome_padronizado` | `DS_NOMEPAD` | texto | Nome padronizado, sem acentuação e em letras maiúsculas. | — | — |
| `nome_abreviado` | `DS_ABREV` | texto | Nome abreviado. | — | — |
| `ordem` | `NU_ORDEM` | inteiro | Código de ordenação do registro (1 ATIVO, 5 OUTROS, 7 TRANSF, 8 IGNOR). | — | — |

## No lake

- **Dataset no lake:** `datasus/base-territorial-tb-divadmant`, sem partições, com um arquivo Parquet (`tb_divadmant.parquet`) regravado quando chega um ZIP mais novo. O Parquet registra o ZIP de origem.
- **Chave:** `codigo_divisao_administrativa`, única nas 261 linhas (conferido em 2026-12-09).
- **Tipos** (6 colunas): inteiro: 1, texto: 5. Os códigos ficam como texto, preservando os zeros à esquerda.
- **Transformações do conversor:** nomes de coluna em minúsculas; textos aparados (espaços das pontas saem); valores de preenchimento (texto vazio, `NA`, `null`, `None`, `999999`, `00000000`, conforme `SENTINEL_NULLS`) viram nulo; registros marcados como excluídos no DBF são descartados. A tabela não leva coluna de UF nem `_origem`.
- **Esquema de referência:** `base-territorial-tb-divadmant.schema.json`, gerado por conversão local do ZIP de 2026-06.

## Cuidados de uso

- No ZIP de 2026-06 a tabela é igual a `base-territorial-tb-divadm`; confira a diferença antes de usá-la como versão anterior, porque em outras versões do ZIP pode divergir.
- Filtre `co_status == "ATIVO"` para ficar só com as divisões; as demais são linhas de apoio.
- Só a versão mais recente do ZIP (a de 2026-06, na conferência desta página) está no lake: o dataset reflete o cadastro de um mês, não uma série histórica. Para analisar outra versão, converta o ZIP dela separadamente, e não misture tabelas de versões diferentes.

## Exemplos

### Consulta sobre o lake (polars)

Esta tabela difere de `base-territorial-tb-divadm`?

```python
import polars as pl

antes = pl.scan_parquet("lake/datasus/base-territorial-tb-divadmant/*.parquet")
atual = pl.scan_parquet("lake/datasus/base-territorial-tb-divadm/*.parquet")

# linhas de uma que não estão na outra (0 e 0 quando são iguais)
(
    antes.join(atual, on=antes.collect_schema().names(), how="anti")
    .select(pl.len())
    .collect()
    .item(),
    atual.join(antes, on=atual.collect_schema().names(), how="anti")
    .select(pl.len())
    .collect()
    .item(),
)
```

O caminho `lake/` é a raiz do lake (a pasta que contém `datasus/`). A consulta foi executada em 2026-12-09 sobre a conversão do ZIP de 2026-06.

### Pela linha de comando (`datasus-fetcher`)

```bash
# baixa o ZIP da coleção `base-territorial` (`--dry-run` só lista)
datasus-fetcher sync base-territorial -o ./data --docs --aux

# converte para o lake só esta tabela (a coleção inteira: --dataset base-territorial)
datasus-fetcher convert -i ./data -o ./lake --dataset base-territorial-tb-divadmant
```

## Referências

- **Servidor FTP do DATASUS**: `ftp://ftp.datasus.gov.br/territorio/tabelas`
- **Portal de Transferência de Arquivos do DATASUS**: https://datasus.saude.gov.br/transferencia-de-arquivos/
- **TabNet DATASUS**: https://datasus.saude.gov.br/informacoes-de-saude-tabnet/
- **Documentação `bases_territoriais.pdf` e `registro_de_alteracoes.pdf`**: `ftp://ftp.datasus.gov.br/territorio/doc`
- **IBGE — Divisão Político-Administrativa e malha territorial**: https://www.ibge.gov.br/geociencias/organizacao-do-territorio.html
