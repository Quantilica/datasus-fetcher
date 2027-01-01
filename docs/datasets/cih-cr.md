---
dataset:
  id: cih-cr
  fonte: datasus
  titulo: Comunicação de Internação Hospitalar
  resumo: 'Comunicação de Internação Hospitalar do DATASUS: uma internação comunicada
    (CIH) por um estabelecimento, em uma competência.'
  orgao: Ministério da Saúde — DATASUS
  pagina_oficial: ftp://ftp.datasus.gov.br/dissemin/publicos/CIH/
  licenca: 'Sem licença declarada; dados públicos pela Lei 12.527/2011 (LAI) e Decreto
    8.777/2016 (declaração do próprio fetcher, `FetcherInfo.licenca`); os informes
    técnicos do DATASUS citam o art. 8º da LAI (transparência ativa): https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2011/lei/l12527.htm'
  periodicidade: mensal (um arquivo por UF e competência)
  cobertura:
    inicio: 2008-01
    fim: 2011-04
  unidade: uma internação comunicada (CIH) por um estabelecimento, em uma competência
  granularidade:
    espacial: estabelecimento e município de residência do paciente; um arquivo por
      UF
    temporal: dia da internação e da saída; competência (mês)
  formato_bruto: DBC (DBF comprimido com PKWARE DCL), codificação latin1, um arquivo
    por UF e competência mensal
  lake:
    estado: convertido
    particoes:
    - ano
    - mes
    chave: []
    colunas: 31
  unidades_de_medida:
    dias_permanencia: dias
    dias_uti_mes: dias
    dias_uti_intermediaria: dias
  dados_pessoais:
  - coluna: nasc
    categoria: data de nascimento
  eras: []
  revisado_em: '2026-11-16'
  versao_fetcher: 0.19.0
---

# Comunicação de Internação Hospitalar (`cih-cr`)

## Resumo

`cih-cr` contém a **Comunicação de Internação Hospitalar (CIH)**: cada linha é uma internação ocorrida em estabelecimento de saúde que **não é remunerada por AIH do SUS** (por exemplo, hospitais próprios ou filantrópicos que informam a produção ao gestor), registrada para dar visibilidade à totalidade das internações do território. Cobre apenas o período 2008–2011 no FTP.

## Ficha técnica

<!-- gerado:ficha -->

## Origem e coleta

- **Arquivos preliminares:** Não
- **Documentação oficial no FTP:** Não aplicável
- **Tabelas auxiliares no FTP:** `/dissemin/publicos/CIH/200801_201012/Auxiliar`

### Diretórios e Padrões de Arquivos (`meta.py`)

| Diretório FTP (`dir`) | Prefixo (`filename_prefix`) | Padrão (`filename_pattern`) | Extensão | Preliminar |
|---|---|---|---|---|
| `/dissemin/publicos/CIH/200801_201012/Dados` | `CR` | UF (2 letras minúsculas/maiúsculas, inclui `br`) + AA (ano, 2 dígitos) + MM (mês, `01`–`12`) | `dbc` | Não |

### Nomenclatura e Armazenamento Local

- **No servidor FTP (`ftp.datasus.gov.br`)**: `CRSP0801.dbc` — `CR` (Comunicação de Internação Hospitalar) + `SP` (UF) + `08` (ano 2008) + `01` (mês de competência). Exemplo real de menor porte: `CRAC0801.dbc`.
- **No armazenamento local do `datasus-fetcher`**: `data/cih-cr/<AAAAMM>/cih-cr_<AAAAMM>-<uf>@<AAAAMMDD>.dbc`, por exemplo `data/cih-cr/202401/cih-cr_202401-sp@20261016.dbc` (o sufixo `@AAAAMMDD` é a data do arquivo no FTP; arquivos preliminares levam `-preliminar` no nome do dataset).
- **Documentação e Tabelas Auxiliares associadas**: o grupo `cih` **não possui diretório de documentação** em `meta.docs` (sem Informe Técnico próprio no FTP); o leiaute é semelhante ao do SIH/RD (consulte `IT_SIHSUS_1603.pdf` em `SIHSUS/200801_/Doc`). Em `Auxiliar/` há `TAB_CIH.zip` (~15,3 MB, tabelas e conversores `.cnv`/`.def` de procedimento, CID e municípios).

## Conteúdo

O Sistema de Comunicação de Informação Hospitalar (CIH) foi criado pelo Ministério da Saúde/DATASUS para complementar o SIH/SUS, captando internações que não geram pagamento via AIH — por exemplo, as realizadas em hospitais sob outra forma de financiamento ou convênio — e que, sem a CIH, ficariam invisíveis nas estatísticas hospitalares. É gerido pela SAES/MS com processamento do DATASUS.

O evento gerador é a **internação hospitalar comunicada** pelo estabelecimento ao gestor por meio do leiaute CIH, com variáveis análogas às da AIH (paciente, município de residência, procedimento, diagnóstico principal e secundário, datas, tempo de permanência, óbito). A unidade de análise é a **internação comunicada por competência**. Não há valores financeiros (`VAL_*`) nem número de AIH, pois a CIH não é um instrumento de faturamento.

O inventário do FTP cobre apenas 2008-01 a 2011-04 (24 UFs com arquivos, ~165 MB, última atualização em 2017). O sistema foi sucedido pelo CIHA (`ciha`, a partir de 2011-01), que amplia a comunicação para o atendimento ambulatorial; por isso a CIH é um dataset **descontinuado**, com leiaute reduzido de 28 colunas e sem campos de valor. Os dados de CIH foram usados para melhorar a completude de internações hospitalares nos municípios que não registravam AIH.

Aplicações: completar o panorama de internações em municípios com hospitais fora do faturamento por AIH; análise de causas de internação (CID-10 do `DIAG_PRINC`), permanência e mortalidade hospitalar da rede não-SUS comunicante; estudos de oferta e fluxo de pacientes (`MUNIC_RES` vs. `MUNIC_MOV`); e como ponte histórica para a série do `ciha` (2011 em diante).

### Cobertura observada

- Índice do FTP (2026-10): 868 arquivos, de 2008-01 a 2011-04, 24 UF(s) com arquivos, última atualização em 2017-07-06.
- Conversão local de amostras (4 arquivo(s) Parquet, de 2008-02 a 2011-04), feita em 2026-11-16 com o `datasus-fetcher` 0.19.0: serve de base ao esquema de referência. Períodos fora das amostras podem ter colunas que não aparecem aqui.

### Variáveis de uso mais frequente (resumo da versão anterior desta página)

28 colunas no arquivo de 2008-01 (`CRAC0801.dbc`); a CIH não traz campos de valor financeiro nem número de AIH.

| Coluna (DBF) | Tipo / Formato | Descrição |
|---|---|---|
| `ANO_CMPT / MES_CMPT` | String (4 / 2) | Ano e mês da competência da comunicação. |
| `ESPEC` | String | Especialidade do leito. |
| `CGC_HOSP` | String (14) | CNPJ do hospital comunicante. |
| `CNES` | String (7) | Código CNES do estabelecimento. |
| `MUNIC_RES / MUNIC_MOV` | String (6) | Município de residência do paciente e do estabelecimento (IBGE 6 dígitos). |
| `NASC / IDADE / COD_IDADE` | String AAAAMMDD / Int / String | Data de nascimento, idade e unidade (`2` dias, `3` meses, `4` anos). |
| `SEXO` | Inteiro | Sexo (`1` masculino, `3` feminino, `0`/`9` ignorado). |
| `PROC_REA` | String (10) | Procedimento realizado na internação (SIGTAP). |
| `DT_INTER / DT_SAIDA` | String AAAAMMDD → `pl.Date` | Datas de internação e saída. |
| `DIAG_PRINC / DIAG_SECUN` | String (CID-10) | Diagnósticos principal e secundário. |
| `DIAS_PERM` | Inteiro | Dias de permanência. |
| `UTI_MES_TO / UTI_INT_TO` | Inteiro | Dias de UTI no mês e na internação. |
| `COBRANCA / NATUREZA / GESTAO` | String | Motivo de saída/cobrança, natureza do hospital e tipo de gestão. |
| `MORTE` | Inteiro | Indicador de óbito. |
| `CAR_INT / FONTE / HOMONIMO / NACIONAL` | String | Caráter da internação, fonte da informação, indicador de homônimo e nacionalidade. |

## Variáveis

<!-- gerado:legenda-variaveis -->

Cada linha é uma coluna do Parquet do lake, na ordem do arquivo.

- **Coluna no lake**: o nome gravado no arquivo, já padronizado. **Na fonte**: o cabeçalho com que a fonte publica a coluna.
- **Tipo**: o tipo declarado no contrato de colunas. O valor é convertido na carga e gravado já com esse tipo (`texto`, `inteiro`, `decimal`, `número`, `data`, `data e hora`, `hora` ou `lógico`); `decimal` guarda o valor exato, sem arredondamento de ponto flutuante. As datas e horas são lidas no formato da fonte e gravadas no padrão do lake.
- **Nulos**: o campo vazio e os marcadores de ausência que o contrato declara (as sentinelas) viram nulo. O valor que não converte ao tipo também vira nulo e é contado no rodapé do Parquet; se passa do limite do contrato, a carga falha em vez de gravar dado ruim.
- **Unidade / códigos**: a unidade de medida da coluna ou o significado dos códigos; `—` quando o contrato não informa.
- **Período**: o primeiro e o último período, nas partições do lake, em que a coluna aparece; `—` quando o dataset não tem partição de período.

<!-- /gerado:legenda-variaveis -->

Descrições tiradas do informe técnico ou do dicionário de dados do DATASUS quando o campo consta do documento; textos marcados "inferido do nome do campo" não têm definição oficial; "Sem descrição na documentação oficial consultada" é lacuna a preencher. `Tipo` e `Período` vêm do esquema de referência (conversão local de amostras): `Período` é o intervalo de partições amostradas em que a coluna existe, e `todos` significa todas as amostras. `Na fonte` é o nome do campo no DBF.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `ano` | `ANO_CMPT` | inteiro | Ano de competência da comunicação de internação hospitalar; coincide com a partição ano e não é gravado dentro do arquivo quando igual a ela. | — | — |
| `mes` | `MES_CMPT` | inteiro | Mês de competência da comunicação de internação hospitalar (1 a 12); coincide com a partição mes e não é gravado dentro do arquivo quando igual a ela. | — | — |
| `especialidade` | `ESPEC` | texto | Especialidade do leito (vazio nas versões publicadas conferidas). | — | — |
| `cnpj_hospital` | `CGC_HOSP` | texto | CNPJ do estabelecimento de saúde. | — | — |
| `codigo_municipio_residencia` | `MUNIC_RES` | texto | Código IBGE do município de residência do paciente (6 dígitos). | — | — |
| `data_nascimento` | `NASC` | data | Data de nascimento do paciente. | — | — |
| `sexo` | `SEXO` | texto | Sexo do paciente (código da fonte). | — | — |
| `dias_uti_mes` | `UTI_MES_TO` | inteiro | Total de dias de UTI no mês (zerado nas versões conferidas). | dias | — |
| `dias_uti_intermediaria` | `UTI_INT_TO` | inteiro | Total de dias de UTI intermediária durante a internação. | dias | — |
| `codigo_procedimento_realizado` | `PROC_REA` | texto | Código do procedimento principal realizado. | — | — |
| `data_internacao` | `DT_INTER` | data | Data de internação do paciente. | — | — |
| `data_saida` | `DT_SAIDA` | data | Data de saída do paciente. | — | — |
| `cid_diagnostico_principal` | `DIAG_PRINC` | texto | Diagnóstico principal segundo a CID-10. | — | — |
| `cid_diagnostico_secundario` | `DIAG_SECUN` | texto | Diagnóstico secundário segundo a CID-10. | — | — |
| `codigo_cobranca` | `COBRANCA` | texto | Código do motivo de cobrança ou saída. | — | — |
| `codigo_natureza` | `NATUREZA` | texto | Natureza da relação do hospital com o SUS. | — | — |
| `tipo_gestao` | `GESTAO` | texto | Tipo de gestão do hospital (D, E, M ou S). | — | — |
| `codigo_municipio_movimento` | `MUNIC_MOV` | texto | Código IBGE do município onde se localiza o hospital (6 dígitos). | — | — |
| `codigo_unidade_idade` | `COD_IDADE` | texto | Unidade de medida da idade (0 ignorada, 2 dias, 3 meses, 4 anos, 5 anos acima de 100). | — | — |
| `idade_valor` | `IDADE` | texto | Valor da idade na unidade indicada por codigo_unidade_idade. | — | — |
| `idade_unidade` | `IDADE_UNIDADE` | texto | Unidade da idade (`minutos`, `horas`, `dias`, `meses` ou `anos`), derivada de `COD_IDADE` e `IDADE`; nula se a idade é ignorada ou impossível. | — | — |
| `idade_quantidade` | `IDADE_QUANTIDADE` | inteiro | Quantidade da idade na unidade de `idade_unidade`, derivada de `COD_IDADE` e `IDADE`. Só há quantidade em anos, até 99: a fonte não informa quantos dias ou meses e, a partir de 100 anos, guarda só a dezena da idade. Nula nesses casos e se a idade é ignorada ou impossível. | — | — |
| `idade_anos` | `IDADE_ANOS` | inteiro | Anos completos, derivados de `COD_IDADE` e `IDADE`: a quantidade quando a unidade é `anos`, 0 para unidades menores. Nulo se a idade é ignorada ou impossível e a partir de 100 anos (`codigo_unidade_idade` 5), em que `idade_valor` guarda só a dezena (10 = 100 a 109 anos). | anos | — |
| `dias_permanencia` | `DIAS_PERM` | inteiro | Dias de permanência na internação. | dias | — |
| `obito` | `MORTE` | lógico | Indica se a saída do paciente ocorreu por óbito. | — | — |
| `codigo_nacionalidade` | `NACIONAL` | texto | Código de nacionalidade do paciente (vazio nas versões conferidas). | — | — |
| `codigo_carater_internacao` | `CAR_INT` | texto | Código do caráter da internação (vazio nas versões conferidas). | — | — |
| `indicador_homonimo` | `HOMONIMO` | texto | Indicador de paciente homônimo (vazio nas versões conferidas). | — | — |
| `codigo_cnes` | `CNES` | texto | Código CNES do estabelecimento de saúde (7 dígitos). | — | — |
| `codigo_fonte_remuneracao` | `FONTE` | texto | Código da fonte de remuneração do atendimento. | — | — |
| `sigla_uf_arquivo` | `sigla_uf_arquivo` | texto | UF do arquivo de origem no FTP (sigla em minúsculas, ou br para arquivos nacionais), gravada pelo conversor. | — | — |

## No lake

- **Dataset no lake:** `datasus/cih-cr`, particionado por `ano`, `mes` (diretórios `chave=valor`). A UF do arquivo de origem vai na coluna `sigla_uf_arquivo` (as linhas do período saem ordenadas por ela) e o nome do arquivo bruto, na coluna `_origem`; os arquivos de uma mesma partição compartilham um Parquet.
- **Chave:** sem chave natural declarada. Nenhuma combinação de colunas foi conferida como única nas amostras; para tirar duplicatas, defina a chave por consulta (ver Cuidados de uso).
- **Tipos nas amostras** (número de colunas): data: 3, inteiro: 3, lógico: 1, texto: 20.
- **Transformações do conversor** (`datasus-fetcher` 0.19.0, `wrangle_datasus` e `LakeConverter`): nomes de coluna em minúsculas; textos aparados (espaços das pontas saem); valores de preenchimento (texto vazio, `NA`, `null`, `None` e códigos como `999999` e `00000000`, conforme a lista `SENTINEL_NULLS` do pacote) viram nulo; colunas de código (CID, CNES, município, procedimento, CEP, número de AIH e semelhantes) ficam como texto, preservando zeros à esquerda; colunas de data no formato `AAAAMMDD` viram data (valores inválidos interrompem a conversão em vez de virarem nulo); valores monetários com casas decimais ficam como decimal exato; registros marcados como excluídos no DBF são descartados; arquivos DBC sem nenhuma linha passam pela mesma limpeza dos demais (desde a 0.25.2; até a 0.25.1 saíam sem a limpeza).
- **Esquema de referência:** `cih-cr.schema.json`, gerado por conversão local de amostras. Tipos listados com mais de um valor variam entre partições.

## Cuidados de uso

- **Motivo de cobrança `24` e `25`:** ficam sem rótulo (153 linhas, de 2008 a 2011). A tabela do CIH os chama de permanência por doação de órgãos, mas nenhuma dessas linhas tem CID de doador (Z52). Os outros códigos que a tabela do CIH traz saem por `dominio-cih/quantilica_saidaperm`, que é nossa: a tabela do CIH sem esses dois.
- **Motivos de cobrança fora da tabela do CIH:** 95.214 linhas ficam sem rótulo, quase todas com `61` (86.736) ou `62` (8.152).
- **Motivo de cobrança `51` ("Encerramento administrativo"):** as 37.817 linhas vêm todas com o campo `obito` marcado. A suspeita é do campo da fonte: não conte óbitos por ele nessas linhas sem conferir.
- (i) é uma série **encerrada** e pequena; (ii) não substitui o SIH — não há identificador de AIH, portanto não é possível deduplicar contra o `sih-rd` pelo número; (iii) `CGC_HOSP` e `CNES` identificam o hospital, mas a cobertura varia por UF (24 UFs com arquivo); (iv) a CIH foi sucedida pelo `ciha` a partir de 2011-01 — há sobreposição em 2011-01 a 2011-04, cuja deduplicação deve ser feita por hospital+competência. (texto da versão anterior desta página; não reconferido nesta revisão.)
- **Dado pessoal:** as colunas listadas em `dados_pessoais` no cabeçalho são o inventário por nome de coluna; atributos demográficos e territoriais (sexo, raça/cor, idade, município de residência) não entram na lista, mas combinados podem identificar uma pessoa.

## Exemplos

### Consulta sobre o lake (polars)

Quantas linhas há por período e por UF do arquivo de origem? (confere a cobertura do lake antes de qualquer análise)

```python
from pathlib import Path

import polars as pl

arquivos = sorted(Path("lake/datasus/cih-cr").glob("**/*.parquet"))
dados = pl.concat(  # períodos diferentes têm colunas e tipos diferentes
    [pl.scan_parquet(a, hive_partitioning=True) for a in arquivos],
    how="diagonal_relaxed",
)

(
    dados.group_by("ano", "mes", "sigla_uf_arquivo")
    .agg(pl.len().alias("linhas"))
    .sort("ano", "mes", "sigla_uf_arquivo")
    .collect()
)
```

O caminho `lake/` é a raiz do lake (a pasta que contém `datasus/`). A consulta foi executada sobre a conversão local de amostras de 2026-11-16.

### Pela linha de comando (`datasus-fetcher`)

```bash
# o que o FTP publica para o dataset (arquivos e tamanho)
datasus-fetcher list cih-cr

# baixa um recorte, com a documentação oficial e as tabelas auxiliares (`--dry-run` só lista)
datasus-fetcher sync cih-cr -o ./data --start 2024-01 --end 2024-12 --regions sp rj --docs --aux

# converte o que foi baixado para o lake (Parquet particionado)
datasus-fetcher convert -i ./data -o ./lake --dataset cih-cr
```

## Referências

- **Servidor FTP do DATASUS**: `ftp://ftp.datasus.gov.br/dissemin/publicos/CIH/200801_201012/`
- **Portal de Transferência de Arquivos do DATASUS**: https://datasus.saude.gov.br/transferencia-de-arquivos/
- **TabNet DATASUS**: https://datasus.saude.gov.br/informacoes-de-saude-tabnet/
- **Informe Técnico SIHSUS** (leiaute de referência): `ftp://ftp.datasus.gov.br/dissemin/publicos/SIHSUS/200801_/Doc/IT_SIHSUS_1603.pdf`
- **Tabelas auxiliares CIH**: `ftp://ftp.datasus.gov.br/dissemin/publicos/CIH/200801_201012/Auxiliar/TAB_CIH.zip`
- **Biblioteca Virtual em Saúde do Ministério da Saúde** (normas e manuais do SIH/SIA/CIHA): https://bvsms.saude.gov.br/
- **PCDaS/Fiocruz**: https://pcdas.icict.fiocruz.br/
