---
dataset:
  id: sih-sp
  fonte: datasus
  titulo: SP - Serviços Profissionais
  resumo: 'SP - Serviços Profissionais do DATASUS: um serviço profissional (ato) lançado
    em uma AIH aprovada.'
  orgao: Ministério da Saúde — Secretaria de Atenção Especializada à Saúde (SAES)
    e DATASUS
  pagina_oficial: ftp://ftp.datasus.gov.br/dissemin/publicos/SIHSUS/
  licenca: 'Sem licença declarada; dados públicos pela Lei 12.527/2011 (LAI) e Decreto
    8.777/2016 (declaração do próprio fetcher, `FetcherInfo.licenca`); os informes
    técnicos do DATASUS citam o art. 8º da LAI (transparência ativa): https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2011/lei/l12527.htm'
  periodicidade: mensal (um arquivo por UF e competência)
  cobertura:
    inicio: 1997-06
    fim: em-curso
  unidade: um serviço profissional (ato) lançado em uma AIH aprovada
  granularidade:
    espacial: estabelecimento (CNES) e município de residência do paciente; um arquivo
      por UF
    temporal: dia da internação e da saída; competência de processamento (mês)
  formato_bruto: DBC (DBF comprimido com PKWARE DCL), codificação latin1, um arquivo
    por UF e competência mensal
  lake:
    estado: convertido
    particoes:
    - ano
    - mes
    chave: []
    colunas: 39
  unidades_de_medida:
    valor_ato: R$
  dados_pessoais:
  - coluna: sp_cpfcgc
    categoria: CPF ou CNPJ (do estabelecimento ou do prestador; pode ser CPF de pessoa
      física)
  eras:
  - desde: 2008-01
    mudanca: Tabela Unificada (SIGTAP) e novo diretório/leiaute (`200801_`)
  revisado_em: '2026-11-16'
  versao_fetcher: 0.19.0
---

# SP - Serviços Profissionais (`sih-sp`)

## Resumo

`sih-sp` contém os **Serviços Profissionais** do SIH/SUS: cada linha é um ato profissional ou serviço (procedimento, quantidade e valor) lançado dentro de uma AIH aprovada, com o profissional/estabelecimento executor e o município do hospital e do paciente. Complementa o RD detalhando a composição do valor de serviços profissionais (`VAL_SP`) por AIH.

## Ficha técnica

<!-- gerado:ficha -->

## Origem e coleta

- **Arquivos preliminares:** Não
- **Documentação oficial no FTP:** `/dissemin/publicos/SIHSUS/200801_/Doc`
- **Tabelas auxiliares no FTP:** `/dissemin/publicos/SIHSUS/200801_/Auxiliar`

### Diretórios e Padrões de Arquivos (`meta.py`)

| Diretório FTP (`dir`) | Prefixo (`filename_prefix`) | Padrão (`filename_pattern`) | Extensão | Preliminar |
|---|---|---|---|---|
| `/dissemin/publicos/SIHSUS/199201_200712/Dados` | `SP` | UF (2 letras minúsculas/maiúsculas, inclui `br`) + AA (ano, 2 dígitos) + MM (mês, `01`–`12`) | `dbc` | Não |
| `/dissemin/publicos/SIHSUS/200801_/Dados` | `SP` | UF (2 letras minúsculas/maiúsculas, inclui `br`) + AA (ano, 2 dígitos) + MM (mês, `01`–`12`) | `dbc` | Não |

### Nomenclatura e Armazenamento Local

- **No servidor FTP (`ftp.datasus.gov.br`)**: `SPSP2401.dbc` — `SP` (Serviços Profissionais) + `SP` (UF) + `24` (ano) + `01` (mês de competência). Atenção: prefixo e UF podem coincidir (`SPSP…`), o que é esperado.
- **No armazenamento local do `datasus-fetcher`**: `data/sih-sp/<AAAAMM>/sih-sp_<AAAAMM>-<uf>@<AAAAMMDD>.dbc`, por exemplo `data/sih-sp/202401/sih-sp_202401-sp@20261016.dbc` (o sufixo `@AAAAMMDD` é a data do arquivo no FTP; arquivos preliminares levam `-preliminar` no nome do dataset).
- **Documentação e Tabelas Auxiliares associadas**: `Doc/IT_SIHSUS_1603.pdf` (Informe Técnico do SIHSUS, 57 KB, 2016) é o dicionário oficial de variáveis; `Auxiliar/TAB_SIH.zip` (~6,1 MB, tabelas e conversores `.cnv`/`.def` atuais) e as versões históricas `TAB_SIH_199201-199712.zip`, `TAB_SIH_199801-200307.zip` e `TAB_SIH_200308-200712.zip` trazem as tabelas de procedimentos, CID e códigos usadas em cada fase.

## Conteúdo

O Sistema de Informações Hospitalares do SUS (SIH/SUS) é gerido pelo Ministério da Saúde — Secretaria de Atenção Especializada à Saúde (SAES), com processamento e disseminação a cargo do DATASUS — e tem como finalidade operacionalizar o pagamento das internações realizadas em hospitais públicos e privados conveniados ao SUS. Por ser um sistema de faturamento, cobre apenas a assistência financiada pelo SUS (não inclui saúde suplementar nem internações particulares) e é a principal fonte nacional para estudar morbidade hospitalar, perfil assistencial e gasto hospitalar.

O evento gerador são os **atos profissionais registrados na AIH** (cirurgias, anestesias, partos, consultas e outros procedimentos remunerados como serviço profissional, além de procedimentos especiais). A unidade de análise é o **ato/serviço profissional por AIH** — uma AIH pode ter dezenas de linhas, ligadas ao RD por `SP_NAIH` = `N_AIH`, `SP_CNES` = `CNES` e à competência. Cada hospital preenche a Autorização de Internação Hospitalar (AIH) e a remete mensalmente ao gestor municipal/estadual, que a valida e a envia ao DATASUS para processamento na competência (`ANO_CMPT`/`MES_CMPT`). O processamento classifica cada AIH como aprovada (arquivo RD), rejeitada (RJ/ER) e detalha os atos profissionais (SP).

O FTP traz o SP em duas séries (1992–2007 e 2008 em diante), com início efetivo do inventário em 1997-06. O arquivo é o maior do SIH (~57 GB para 9.466 arquivos), porque replica o detalhamento por ato. Com a Tabela Unificada/SIGTAP (2008) o campo `SP_ATOPROF` passou a usar códigos de procedimento de 10 dígitos e foram incluídos campos de complexidade (`SP_COMPLEX`), financiamento (`SP_FINANC`/`SP_CO_FAEC`) e CBO/documento do profissional (`SP_PF_CBO`, `SP_PF_DOC`).

Usos principais: análise do gasto com serviços profissionais por procedimento, especialidade (CBO) e hospital; produção por tipo de ato (cirurgias, partos, anestesia); verificação de pontos (`SP_PTSP`) e valor unitário dos atos; estudos de remuneração e de cobertura de especialidades; e reconciliação com `VAL_SP` do RD. Não contém dados clínicos do paciente além de `SP_CIDPRI`/`SP_CIDSEC` e das datas da AIH.

### Cobertura observada

- Índice do FTP (2026-10): 9492 arquivos, de 1997-06 a 2026-09, 27 UF(s) com arquivos, última atualização em 2026-11-10.
- Conversão local de amostras (5 arquivo(s) Parquet, de 1997-07 a 2026-08), feita em 2026-11-16 com o `datasus-fetcher` 0.19.0: serve de base ao esquema de referência. Períodos fora das amostras podem ter colunas que não aparecem aqui.

### Eras

- **2008-01**: Tabela Unificada (SIGTAP) e novo diretório/leiaute (`200801_`)

### Variáveis de uso mais frequente (resumo da versão anterior desta página)

37 colunas no arquivo de 2024-01 (`SPAC2401.dbc`).

| Coluna (DBF) | Tipo / Formato | Descrição |
|---|---|---|
| `SP_GESTOR` | String (6) | Código do gestor responsável pelo estabelecimento. |
| `SP_UF` | String (2) | Código IBGE da UF do estabelecimento (p.ex. `12` = Acre). |
| `SP_AA / SP_MM` | String | Ano e mês da competência. |
| `SP_CNES` | String (7) | Estabelecimento (CNES) que realizou a internação. |
| `SP_NAIH` | String (13) | Número da AIH a que o ato pertence (chave para o RD). |
| `SP_PROCREA` | String (10) | Procedimento principal realizado na AIH. |
| `SP_DTINTER / SP_DTSAIDA` | String AAAAMMDD | Datas de internação e saída da AIH. |
| `SP_ATOPROF` | String (10) | Código SIGTAP do ato profissional executado. |
| `SP_QTD_ATO / SP_QT_PROC` | Inteiro | Quantidade do ato e de procedimentos. |
| `SP_PTSP` | String | Pontos de serviços profissionais do ato. |
| `SP_VALATO` | Float | Valor (R$) do ato profissional. |
| `SP_M_HOSP / SP_M_PAC` | String (6) | Município do hospital e município de residência do paciente. |
| `SP_PF_CBO` | String (6) | CBO da ocupação do profissional que executou o ato. |
| `SP_PF_DOC / SP_PJ_DOC` | String | Documento do profissional (pessoa física, CPF/CNS) e da pessoa jurídica (CNPJ); dados pessoais, tratar conforme a LGPD. |
| `SP_CIDPRI / SP_CIDSEC` | String (CID-10) | Diagnóstico principal e secundário da AIH. |
| `SP_COMPLEX / SP_FINANC / SP_CO_FAEC` | String | Complexidade, tipo de financiamento e subtipo FAEC do ato. |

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
| `codigo_uf_estabelecimento` | `SP_UF` | texto | Unidade da Federação. | — | — |
| `ano` | `SP_AA` | inteiro | Ano de competência; coincide com a partição ano e não é gravado dentro do arquivo quando igual a ela. | — | — |
| `mes` | `SP_MM` | inteiro | Mês de competência de processamento (1 a 12); coincide com a partição mes e não é gravado dentro do arquivo quando igual a ela. | — | — |
| `cnpj_hospital_legado` | `SP_CGCHOSP` | texto | CNPJ do hospital (estabelecimento onde a AIH foi realizada). | — | — |
| `numero_aih` | `SP_NAIH` | texto | Número da AIH. | — | — |
| `codigo_procedimento_realizado` | `SP_PROCREA` | texto | Procedimento principal realizado na AIH. | — | — |
| `data_internacao` | `SP_DTINTER` | data | Data da internação. | — | — |
| `data_saida` | `SP_DTSAIDA` | data | Data de saída. | — | — |
| `numero_prontuario` | `SP_NUM_PR` | texto | Zerado. | — | — |
| `tipo_ato_legado` | `SP_TIPO` | texto | Zerado. | — | — |
| `documento_profissional_ou_cnpj` | `SP_CPFCGC` | texto | CNES, CPF ou CNPJ do prestador do serviço do ato profissional. | — | — |
| `codigo_ato_profissional` | `SP_ATOPROF` | texto | Procedimento referente ao ato profissional. | — | — |
| `tipo_ato_profissional_legado` | `SP_TP_ATO` | texto | Zerado. | — | — |
| `quantidade_atos` | `SP_QTD_ATO` | inteiro | Quantidade de atos profissionais. | — | — |
| `pontos_sp_nota_fiscal` | `SP_PTSP_NF` | inteiro | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `valor_ato` | `SP_VALATO` | decimal | Valor do ato profissional. | R$ | — |
| `codigo_gestor` | `SP_GESTOR` | texto | Unidade de Federação + Código Município de Gestão ou UF0000 se o Estabelecimento Executante está sob Gestão Estadual. | — | — |
| `codigo_cnes` | `SP_CNES` | texto | Código do CNES do Estabelecimento de Saúde executante da AIH. | — | — |
| `pontos_sp_texto` | `SP_PTSP` | texto | Quantidade de pontos. | — | — |
| `numero_nota_fiscal` | `SP_NF` | texto | Nota fiscal do material empregado quando órtese/prótese, quando não, o campo representa a data do ato. | — | — |
| `codigo_municipio_hospital` | `SP_M_HOSP` | texto | Município de localização do Estabelecimento Executante da AIH. | — | — |
| `codigo_municipio_paciente` | `SP_M_PAC` | texto | Município de residência do paciente. | — | — |
| `indicador_desconto_hospital` | `SP_DES_HOS` | texto | Indica se a UF de residência do paciente é diferente da UF de localização do estabelecimento. | — | — |
| `indicador_desconto_paciente` | `SP_DES_PAC` | texto | Indica se a UF de residência do paciente é diferente da UF de localização do estabelecimento. | — | — |
| `codigo_complexidade` | `SP_COMPLEX` | texto | Complexidade do ato profissional. | — | — |
| `codigo_financiamento` | `SP_FINANC` | texto | Tipo de financiamento do ato profissional. | — | — |
| `codigo_tipo_faec` | `SP_CO_FAEC` | texto | Tipo de financiamento (04-FAEC) + Subtipo de financiamento relacionado ao tipo de financiamento (04-FAEC) do ato profissional. | — | — |
| `codigo_cbo_profissional` | `SP_PF_CBO` | texto | Código de Ocupação Brasileira do Profissional que realizou o ato ou “00000” caso não tenha sido. | — | — |
| `documento_pessoa_fisica` | `SP_PF_DOC` | texto | Documento de pessoa jurídica. | — | — |
| `cnpj_pessoa_juridica` | `SP_PJ_DOC` | texto | Documento de pessoa física. | — | — |
| `codigo_tipo_valor` | `IN_TP_VAL` | texto | Tipo de valor: 1 - SP /2 –SH. | — | — |
| `sequencia` | `SEQUENCIA` | inteiro | Código sequencial. | — | — |
| `remessa` | `REMESSA` | texto | Nome da remessa. | — | — |
| `codigo_servico_classificacao` | `SERV_CLA` | texto | Serviço/Classificação. | — | — |
| `cid_diagnostico_principal` | `SP_CIDPRI` | texto | CID Principal. | — | — |
| `cid_diagnostico_secundario` | `SP_CIDSEC` | texto | CID Secundário. | — | — |
| `quantidade_procedimentos` | `SP_QT_PROC` | inteiro | Quantidade de procedimentos realizados. | — | — |
| `indicador_unica_aih` | `SP_U_AIH` | texto | Indicador único da AIH. Contabiliza a AIH sem repetições. | — | — |
| `codigo_fonte_orcamentaria` | `FONTE_ORC` | texto | Fonte orçamentária do pagamento (campo presente só nas partições mais recentes) (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `sigla_uf_arquivo` | `sigla_uf_arquivo` | texto | UF do arquivo de origem no FTP (sigla em minúsculas, ou br para arquivos nacionais), gravada pelo conversor. | — | — |

## No lake

- **Dataset no lake:** `datasus/sih-sp`, particionado por `ano`, `mes` (diretórios `chave=valor`). A UF do arquivo de origem vai na coluna `sigla_uf_arquivo` (as linhas do período saem ordenadas por ela) e o nome do arquivo bruto, na coluna `_origem`; os arquivos de uma mesma partição compartilham um Parquet.
- **Chave:** sem chave natural declarada. Nenhuma combinação de colunas foi conferida como única nas amostras; para tirar duplicatas, defina a chave por consulta (ver Cuidados de uso).
- **Tipos nas amostras** (número de colunas): data: 2, decimal: 1, inteiro: 4, texto: 31.
- **Transformações do conversor** (`datasus-fetcher` 0.19.0, `wrangle_datasus` e `LakeConverter`): nomes de coluna em minúsculas; textos aparados (espaços das pontas saem); valores de preenchimento (texto vazio, `NA`, `null`, `None` e códigos como `999999` e `00000000`, conforme a lista `SENTINEL_NULLS` do pacote) viram nulo; colunas de código (CID, CNES, município, procedimento, CEP, número de AIH e semelhantes) ficam como texto, preservando zeros à esquerda; colunas de data no formato `AAAAMMDD` viram data (valores inválidos interrompem a conversão em vez de virarem nulo); valores monetários com casas decimais ficam como decimal exato; registros marcados como excluídos no DBF são descartados; arquivos DBC sem nenhuma linha passam pela mesma limpeza dos demais (desde a 0.25.2; até a 0.25.1 saíam sem a limpeza).
- **Esquema de referência:** `sih-sp.schema.json`, gerado por conversão local de amostras. Tipos listados com mais de um valor variam entre partições.

## Cuidados de uso

- (i) é um arquivo **muito grande** — prefira filtrar por UF/mês e usar leitura em pedaços/Parquet; (ii) o grão é o ato, então some `SP_VALATO` por `SP_NAIH` antes de comparar com `VAL_SP` do RD; (iii) `SP_PF_DOC` identifica pessoas físicas — não publique sem anonimização; (iv) atos de AIH tipo 5 repetem-se por competência. (texto da versão anterior desta página; não reconferido nesta revisão.)
- **Tipo que varia entre períodos:** `sp_aa`, `sp_mm`, `sp_naih`, `sp_procrea`, `sp_dtinter`, `sp_dtsaida`, `sp_num_pr`, `sp_tipo`, `sp_cpfcgc`, `sp_atoprof`, `sp_tp_ato` aparecem com mais de um tipo nas amostras (por exemplo, inteiro em alguns períodos e texto em outros); leia a coluna `Tipo` do dicionário e converta explicitamente antes de empilhar períodos. Evidência: conversão local de amostras em 2026-11-16, `datasus-fetcher` 0.19.0.
- **Colunas que não existem em todo o período:** 25 colunas aparecem só em parte das amostras (a coluna `Período` do dicionário dá o intervalo amostrado); consultas sobre vários períodos devem tolerar colunas ausentes (ex.: `pl.scan_parquet(..., missing_columns="insert")` ou `diagonal_relaxed`). Evidência: conversão local de amostras em 2026-11-16, `datasus-fetcher` 0.19.0.
- **Dado pessoal:** as colunas listadas em `dados_pessoais` no cabeçalho são o inventário por nome de coluna; atributos demográficos e territoriais (sexo, raça/cor, idade, município de residência) não entram na lista, mas combinados podem identificar uma pessoa.

## Exemplos

### Consulta sobre o lake (polars)

Quantas linhas há por período e por UF do arquivo de origem? (confere a cobertura do lake antes de qualquer análise)

```python
from pathlib import Path

import polars as pl

arquivos = sorted(Path("lake/datasus/sih-sp").glob("**/*.parquet"))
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
datasus-fetcher list sih-sp

# baixa um recorte, com a documentação oficial e as tabelas auxiliares (`--dry-run` só lista)
datasus-fetcher sync sih-sp -o ./data --start 2024-01 --end 2024-12 --regions sp rj --docs --aux

# converte o que foi baixado para o lake (Parquet particionado)
datasus-fetcher convert -i ./data -o ./lake --dataset sih-sp
```

## Referências

- **Servidor FTP do DATASUS**: `ftp://ftp.datasus.gov.br/dissemin/publicos/SIHSUS/200801_/`
- **Portal de Transferência de Arquivos do DATASUS**: https://datasus.saude.gov.br/transferencia-de-arquivos/
- **TabNet DATASUS**: https://datasus.saude.gov.br/informacoes-de-saude-tabnet/
- **Informe Técnico SIHSUS**: `ftp://ftp.datasus.gov.br/dissemin/publicos/SIHSUS/200801_/Doc/IT_SIHSUS_1603.pdf`
- **Manual Técnico Operacional do SIH/SUS (SAES/MS)** — disponíveis na Biblioteca Virtual em Saúde do Ministério da Saúde: https://bvsms.saude.gov.br/
- **SIGTAP — Tabela de Procedimentos, Medicamentos e OPM do SUS**: http://sigtap.datasus.gov.br/
- **PCDaS/Fiocruz** (SIH/SUS para pesquisa): https://pcdas.icict.fiocruz.br/
