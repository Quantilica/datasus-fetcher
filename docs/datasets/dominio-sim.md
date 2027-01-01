---
dataset:
  id: dominio-sim
  fonte: datasus
  titulo: 'Domínios - SIM'
  resumo: 'Tabelas de domínio do SIM (DATASUS): código e rótulo das colunas codificadas.'
  orgao: Ministério da Saúde — DATASUS
  pagina_oficial: ftp://ftp.datasus.gov.br/dissemin/publicos/
  licenca: 'Sem licença declarada; dados públicos pela Lei 12.527/2011 (LAI) e Decreto 8.777/2016 (declaração do próprio fetcher, `FetcherInfo.licenca`)'
  periodicidade: 'quando o DATASUS publica um pacote novo'
  cobertura:
    inicio: '1979'
    fim: em-curso
  unidade: 'um código de uma tabela de domínio, num nível e numa vigência'
  granularidade:
    espacial: 'não se aplica (tabela de referência)'
    temporal: 'vigência do pacote de tabelas'
  formato_bruto: 'ZIP com tabelas do TabWin (`.cnv` em texto e `.dbf`)'
  lake:
    estado: convertido
    particoes: []
    chave: [tabela, codigo, nivel, data_inicio_vigencia]
    colunas: 10
  unidades_de_medida:
    sequencia: 'número inteiro: ordem ou posição (ver Descrição)'
    nivel: 'número inteiro: ordem ou posição (ver Descrição)'
  dados_pessoais: nenhum
  eras: []
  revisado_em: '2026-12-31'
  versao_fetcher: 0.27.0
---

# Domínios - SIM (`dominio-sim`)

## Resumo

Tabelas de domínio do SIM (DATASUS): código e rótulo das colunas codificadas. Os dados ficam com o código como a fonte publica; o rótulo vem destas tabelas, juntado na consulta.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `datasus/dominio-sim` |
| Órgão | Ministério da Saúde — DATASUS |
| Página oficial | ftp://ftp.datasus.gov.br/dissemin/publicos/ |
| Licença | Sem licença declarada; dados públicos pela Lei 12.527/2011 (LAI) e Decreto 8.777/2016 (declaração do próprio fetcher, `FetcherInfo.licenca`) |
| Periodicidade | quando o DATASUS publica um pacote novo |
| Cobertura | 1979 a em-curso |
| Unidade (uma linha) | um código de uma tabela de domínio, num nível e numa vigência |
| Granularidade | espacial: não se aplica (tabela de referência); temporal: vigência do pacote de tabelas |
| Formato bruto | ZIP com tabelas do TabWin (`.cnv` em texto e `.dbf`) |
| Estado no lake | convertido |
| Partições | — |
| Chave | `tabela`, `codigo`, `nivel`, `data_inicio_vigencia` |
| Colunas | 10 |
| Unidades de medida | `sequencia`: número inteiro: ordem ou posição (ver Descrição); `nivel`: número inteiro: ordem ou posição (ver Descrição) |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-12-31 |
| Versão do fetcher | 0.27.0 |

## Origem e coleta

Pacotes de tabelas auxiliares do SIM, publicados no FTP em:

- `/dissemin/publicos/SIM/CID9/TAB`
- `/dissemin/publicos/SIM/CID10/TAB`

Baixados com `sync --aux` de qualquer conjunto do sistema e guardados em `_auxiliar/sim/<pacote>@<AAAAMMDD>.zip`. O conversor lê os arquivos `.cnv` e `.dbf` dos ZIPs sem extraí-los para o disco.

## Conteúdo

Reúne as tabelas próprias do SIM. As de conteúdo igual em outro sistema estão no `dominio-comum`; as de município e território, no `base-territorial-conversao`. 296 colunas de 10 conjuntos apontam para este.

343 tabelas (216 de rótulo e 127 de agrupamento) e 517514 linhas, dos pacotes `OBITOS_CID10_TAB.zip`, `OBITOS_CID9_TAB.zip` (medido em 2026-12-31).

**Tabelas próprias da Quantilica** (não vêm do DATASUS, têm o prefixo `quantilica_` e `arquivo_origem` começando por "tabela própria Quantilica"): `quantilica_numfilh` (número de filhos: `00` = nenhum; fonte: TIDOS.CNV do SINASC e NUMFILH.CNV do SIM; ligada a partir de 1997, menos em 1998, porque em 1996 e, em MG, em 1998 o `00` serve de ignorado), `quantilica_momento_obito` (momento do óbito; fonte: dicionário de dados do SIM, campo `TPOBITOCOR`) e `quantilica_ocupacao` (ocupação dos óbitos da CID-9, 1984 a 1995; só nomes do `OCUPACAO.CNV` e da `TABOCUP.DBF`, gerada por `scripts/gerar_ocupacao_cid9.py`; ver [`sim-do-cid09`](sim-do-cid09.md)).

Tabela hierárquica tem uma linha por nível para o mesmo código (`nivel`, 0 é o mais amplo). Pacote encerrado entra com a sua vigência (`data_inicio_vigencia` a `data_fim_vigencia`); o pacote vigente tem o fim nulo.

## Variáveis

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `tabela` | `tabela` | texto | Nome do arquivo de origem da tabela de domínio (`.cnv` ou `.dbf` do pacote de tabelas auxiliares), em minúsculas e sem extensão. | — | — |
| `tipo_tabela` | `tipo_tabela` | texto | `rotulo` (um rótulo por código) ou `agrupamento` (faixa, capítulo, região ou mapa hierárquico). | — | — |
| `codigo` | `codigo` | texto | Código como aparece na coluna de dados, sempre texto. Nulo na categoria do código em branco (valor vazio na fonte). | — | — |
| `rotulo` | `rotulo` | texto | Descrição da categoria à qual o código pertence. | — | — |
| `sequencia` | `sequencia` | inteiro | Ordem da categoria no arquivo de origem (número de sequência do `.cnv`; posição da linha no `.dbf`). | — | — |
| `nivel` | `nivel` | inteiro | Nível hierárquico da linha: 0 é o grupo mais amplo e o último nível é a folha. Em tabela hierárquica (`agrupamento` em níveis: macrorregião→município, grupo→subgrupo de CID) o código ganha UMA LINHA POR NÍVEL em que aparece, com o `rotulo` da categoria daquele nível, então a chave de unicidade é (`tabela`, `codigo`, `nivel`, `data_inicio_vigencia`). Em tabela não hierárquica é sempre 0 e há uma linha por código. | — | — |
| `ignorado` | `ignorado` | lógico | Categoria de "ignorado", "não informado" ou "inválido", pela descrição (com exceções versionadas). | — | — |
| `data_inicio_vigencia` | `data_inicio_vigencia` | data | Início da vigência do pacote de origem; nulo quando o pacote não informa o início. | — | — |
| `data_fim_vigencia` | `data_fim_vigencia` | data | Fim da vigência do pacote de origem; nulo no pacote vigente. | — | — |
| `arquivo_origem` | `arquivo_origem` | texto | ZIP e membro de onde a linha veio (`<zip>!<caminho do membro>`). | — | — |

## No lake

- **Dataset no lake:** `datasus/dominio-sim`, sem partições.
- **Chave:** `tabela`, `codigo`, `nivel` e `data_inicio_vigencia`.
- **Esquema de referência:** `dominio-sim.schema.json`.

## Cuidados de uso

- A mesma tabela pode ter várias vigências: filtre `data_fim_vigencia` nula para a corrente, ou pela data do registro.
- Tabela hierárquica tem várias linhas por código: para juntar a um dado sem multiplicar linhas, use o maior `nivel`.
- Código é texto, com os zeros à esquerda; `codigo` nulo é a categoria do valor em branco.
- `ignorado` marca categorias como "ignorado" ou "não informado", pela descrição.

## Exemplos

### Consulta sobre o lake (polars)

Quais são os rótulos vigentes da tabela `sexo`?

```python
import polars as pl

tabelas = pl.read_parquet("lake/datasus/dominio-sim/*.parquet")

tabelas.filter(
    pl.col("tabela") == "sexo", pl.col("data_fim_vigencia").is_null()
).select("codigo", "rotulo", "nivel").sort("codigo", "nivel")
```

O caminho `lake/` é a raiz do lake (a pasta que contém `datasus/`).

### Pela linha de comando

```bash
# baixa os pacotes de tabelas e converte para o lake
datasus-fetcher sync sim-do-cid09 --aux -o ./data
datasus-fetcher convert -i ./data -o ./lake --dataset dominio-sim
```

## Referências

- **Tabelas auxiliares no FTP:** `ftp://ftp.datasus.gov.br/dissemin/publicos/SIM/CID9/TAB`
- **Tabelas auxiliares no FTP:** `ftp://ftp.datasus.gov.br/dissemin/publicos/SIM/CID10/TAB`
- **Portal de Transferência de Arquivos do DATASUS**: https://datasus.saude.gov.br/transferencia-de-arquivos/
- **TabNet DATASUS**: https://datasus.saude.gov.br/informacoes-de-saude-tabnet/
