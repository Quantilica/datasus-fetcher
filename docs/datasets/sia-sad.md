---
dataset:
  id: sia-sad
  fonte: datasus
  titulo: Atenção Domiciliar
  resumo: 'Atenção Domiciliar do DATASUS: um registro da RAAS de atenção domiciliar.'
  orgao: Ministério da Saúde — Secretaria de Atenção Especializada à Saúde (SAES)
    e DATASUS
  pagina_oficial: ftp://ftp.datasus.gov.br/dissemin/publicos/SIASUS/
  licenca: 'Sem licença declarada; dados públicos pela Lei 12.527/2011 (LAI) e Decreto
    8.777/2016 (declaração do próprio fetcher, `FetcherInfo.licenca`); os informes
    técnicos do DATASUS citam o art. 8º da LAI (transparência ativa): https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2011/lei/l12527.htm'
  periodicidade: mensal (um arquivo por UF e competência)
  cobertura:
    inicio: 2012-04
    fim: 2018-10
  unidade: um registro da RAAS de atenção domiciliar
  granularidade:
    espacial: estabelecimento (CNES) e município de atendimento e de residência; um
      arquivo por UF
    temporal: competência (mês) e data do atendimento
  formato_bruto: DBC (DBF comprimido com PKWARE DCL), codificação latin1, um arquivo
    por UF e competência mensal (a produção ambulatorial de UFs grandes pode vir em
    partes com sufixo de letra)
  lake:
    estado: convertido
    particoes:
    - ano
    - mes
    chave: []
    colunas: 50
  dados_pessoais:
  - coluna: cnpjcpf
    categoria: CPF ou CNPJ (do estabelecimento ou do prestador; pode ser CPF de pessoa
      física)
  - coluna: cns_pac
    categoria: Cartão Nacional de Saúde (CNS)
  - coluna: dtnasc
    categoria: data de nascimento
  eras: []
  revisado_em: '2026-11-16'
  versao_fetcher: 0.19.0
  unidades_de_medida: null
---

# Atenção Domiciliar (`sia-sad`)

## Resumo

`sia-sad` reúne os registros de **Atenção Domiciliar** do SIA/SUS, originados da RAAS-AD (Registro das Ações Ambulatoriais de Saúde — Atenção Domiciliar) entre 2012 e 2018: cada linha é uma ação de assistência domiciliar a um paciente (CNS codificado), com equipe, CID, origem do paciente e quantidades.

## Ficha técnica

<!-- gerado:ficha -->

## Origem e coleta

- **Arquivos preliminares:** Não
- **Documentação oficial no FTP:** `/dissemin/publicos/SIASUS/200801_/Doc`
- **Tabelas auxiliares no FTP:** `/dissemin/publicos/SIASUS/200801_/Auxiliar`

### Diretórios e Padrões de Arquivos (`meta.py`)

| Diretório FTP (`dir`) | Prefixo (`filename_prefix`) | Padrão (`filename_pattern`) | Extensão | Preliminar |
|---|---|---|---|---|
| `/dissemin/publicos/SIASUS/200801_/Dados` | `SAD` | UF (2 letras minúsculas/maiúsculas, inclui `br`) + AA (ano, 2 dígitos) + MM (mês, `01`–`12`) | `dbc` | Não |

### Nomenclatura e Armazenamento Local

- **No servidor FTP (`ftp.datasus.gov.br`)**: `SADSP1401.dbc` — `SAD` (Atenção Domiciliar / RAAS-AD) + `SP` (UF) + `14` (ano 2014) + `01` (mês). Prefixo de 3 letras.
- **No armazenamento local do `datasus-fetcher`**: `data/sia-sad/<AAAAMM>/sia-sad_<AAAAMM>-<uf>@<AAAAMMDD>.dbc`, por exemplo `data/sia-sad/202401/sia-sad_202401-sp@20261016.dbc` (o sufixo `@AAAAMMDD` é a data do arquivo no FTP; arquivos preliminares levam `-preliminar` no nome do dataset).
- **Documentação e Tabelas Auxiliares associadas**: `Doc/Informe_Tecnico_SIASUS_2019_07.pdf` (~1,1 MB, julho/2019) descreve o leiaute dos arquivos do SIA; `Auxiliar/TAB_SIA.zip` (~73,8 MB, tabelas SIGTAP e conversores) e as versões históricas `TAB_SIA_199407-199910.zip`, `TAB_SIA_199911-200307.zip` e `TAB_SIA_200308-200712.zip` cobrem as fases anteriores à Tabela Unificada.

## Conteúdo

O Sistema de Informações Ambulatoriais do SUS (SIA/SUS) é gerido pelo Ministério da Saúde — Secretaria de Atenção Especializada à Saúde (SAES) —, com processamento e disseminação a cargo do DATASUS. Sua finalidade é registrar, validar e remunerar a produção ambulatorial financiada pelo SUS (consultas, exames, terapias, procedimentos de média e alta complexidade, medicamentos do componente especializado e ações de reabilitação), permitindo ao gestor acompanhar a oferta, a cobertura e o gasto ambulatorial por estabelecimento, município e procedimento.

O evento gerador é o **atendimento domiciliar** prestado por equipes do Programa Melhor em Casa (EMAD/EMAP) e serviços de atenção domiciliar, registrado na RAAS-AD. A unidade de análise é o **registro de ação por paciente, procedimento e período** (`DT_INICIO`–`DT_FIM`), com `QTDATE` e `QTDPCN`; os campos `PA_EQUIPE`/`PA_TP_EQP` identificam a equipe e `PA_CID` o CID do atendimento.

O FTP só traz competências de 2012-04 a 2018-10 (25 UFs, ~53 MB; última atualização em 2020): é um dataset **descontinuado** na publicação do SIA. A atenção domiciliar foi regulamentada pelo SUS a partir da Portaria GM/MS nº 2.527/2011 e redefinida na Portaria GM/MS nº 825/2016 (Programa Melhor em Casa). Depois de 2018 os registros não são mais publicados neste arquivo; consulte o `sia-pa` e o e-SUS/SISAB para a atenção domiciliar mais recente.

Aplicações: cobertura e produção de equipes de atenção domiciliar por município; perfil dos usuários (CID, idade, sexo); substituição de internações por atendimento domiciliar (cruzar com `sih-rd`); intensidade do cuidado; distribuição de EMAD/EMAP; e avaliação do Programa Melhor em Casa.

### Cobertura observada

- Índice do FTP (2026-10): 1088 arquivos, de 2012-04 a 2018-10, 25 UF(s) com arquivos, última atualização em 2020-01-10.
- Conversão local de amostras (5 arquivo(s) Parquet, de 2012-07 a 2018-01), feita em 2026-11-16 com o `datasus-fetcher` 0.19.0: serve de base ao esquema de referência. Períodos fora das amostras podem ter colunas que não aparecem aqui.

### Variáveis de uso mais frequente (resumo da versão anterior desta página)

44 colunas no arquivo de 2014-01 (`SADAC1401.dbc`), com o mesmo leiaute-base do `sia-ps` e campos próprios de equipe.

| Coluna (DBF) | Tipo / Formato | Descrição |
|---|---|---|
| `CNES_EXEC` | String (7) | CNES do estabelecimento executor. |
| `GESTAO / UFMUN` | String (6) | Código do gestor e município do estabelecimento. |
| `DT_PROCESS / DT_ATEND` | String (AAAAMM) | Competência de processamento e do atendimento. |
| `CNS_PAC` | String (cifrado) | CNS do paciente, codificado. |
| `DTNASC / IDADEPAC / TPIDADEPAC` | String | Data de nascimento (`AAAAMMDD`), idade e unidade da idade. |
| `SEXOPAC / RACACOR` | String | Sexo (`M`/`F`) e raça/cor. |
| `MUNPAC` | String (6) | Município de residência do paciente. |
| `CIDPRI / CIDASSOC / PA_CID` | String (CID-10) | Diagnóstico principal, associado e CID do atendimento. |
| `ORIGEM_PAC / DESTINOPAC` | String | Origem do paciente e destino após a atenção domiciliar. |
| `DT_INICIO / DT_FIM` | String AAAAMMDD | Início e fim da assistência. |
| `PA_PROC_ID` | String (10) | Procedimento SIGTAP (visita domiciliar, atendimento fisioterapêutico, etc.). |
| `PA_QTDPRO / PA_QTDAPR` | String | Quantidade produzida e aprovada. |
| `PA_EQUIPE / PA_TP_EQP` | String | Equipe (INE) e tipo de equipe (EMAD, EMAP). |
| `QTDATE / QTDPCN` | String | Quantidade de atendimentos e de pacientes. |

## Variáveis

<!-- gerado:legenda-variaveis -->

Cada linha é uma coluna do Parquet do lake, na ordem do arquivo.

- **Coluna no lake**: o nome gravado no arquivo, já padronizado. **Na fonte**: o cabeçalho com que a fonte publica a coluna.
- **Tipo**: o tipo declarado no contrato de colunas. O valor é convertido na carga e gravado já com esse tipo (`texto`, `inteiro`, `decimal`, `número`, `data`, `data e hora`, `hora` ou `lógico`); `decimal` guarda o valor exato, sem arredondamento de ponto flutuante. As datas e horas são lidas no formato da fonte e gravadas no padrão do lake.
- **Nulos**: o campo vazio e os marcadores de ausência que o contrato declara (as sentinelas) viram nulo. O valor que não converte ao tipo também vira nulo e é contado no rodapé do Parquet; se passa do limite do contrato, a carga falha em vez de gravar dado ruim.
- **Período**: o primeiro e o último período, nas partições do lake, em que a coluna aparece; `—` quando o dataset não tem partição de período.

<!-- /gerado:legenda-variaveis -->

Descrições tiradas do informe técnico ou do dicionário de dados do DATASUS quando o campo consta do documento; textos marcados "inferido do nome do campo" não têm definição oficial; "Sem descrição na documentação oficial consultada" é lacuna a preencher. `Tipo` e `Período` vêm do esquema de referência (conversão local de amostras): `Período` é o intervalo de partições amostradas em que a coluna existe, e `todos` significa todas as amostras. `Na fonte` é o nome do campo no DBF.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `codigo_cnes_executante` | `CNES_EXEC` | texto | Código do SCNES do Estabelecimento de Saúde. | — | — |
| `codigo_municipio_gestao` | `GESTAO` | texto | Código da Unidade da Federação + Código do Município (IBGE) do Gestor, ou UF0000 se o estabelecimento estiver sob Gestão Estadual. | — | — |
| `sigla_tipo_gestao` | `CONDIC` | texto | Sigla do Tipo de Gestão no qual o Estado ou Município está habilitado. | — | — |
| `codigo_municipio_estabelecimento` | `UFMUN` | texto | Código da Unidade da Federação + Código do Município onde está localizado o estabelecimento. | — | — |
| `codigo_tipo_estabelecimento` | `TPUPS` | texto | Tipo de do Estabelecimento. | — | — |
| `codigo_mantida_individual` | `MN_IND` | texto | Estabelecimento Mantido / Individual. | — | — |
| `cnpj_estabelecimento_executante` | `CNPJCPF` | texto | CNPJ do Estabelecimento executante. | — | — |
| `cnpj_mantenedora` | `CNPJMNT` | texto | CNPJ da Mantenedora do Estabelecimento ou zeros, caso não a tenha. | — | — |
| `competencia_processamento` | `DT_PROCESS` | data | Ano e mês de Processamento da produção (AAAAMM). | — | — |
| `competencia_atendimento` | `DT_ATEND` | data | Ano e mês do Atendimento (AAAAMM). | — | — |
| `cns_paciente` | `CNS_PAC` | texto | Número do CNS (Cartão Nacional de Saúde) do paciente (criptografia). | — | — |
| `data_nascimento` | `DTNASC` | data | Data de nascimento do paciente. | — | — |
| `codigo_unidade_idade` | `TPIDADEPAC` | texto | Tipo da Idade do paciente em anos, meses ou dias. Calculado a partir da data de nascimento. | — | — |
| `idade_paciente_texto` | `IDADEPAC` | texto | Idade do paciente. | — | — |
| `idade_unidade` | `IDADE_UNIDADE` | texto | Unidade da idade (`minutos`, `horas`, `dias`, `meses` ou `anos`), derivada de `TPIDADEPAC` e `IDADEPAC`; nula se a idade é ignorada ou impossível. | — | — |
| `idade_quantidade` | `IDADE_QUANTIDADE` | inteiro | Quantidade da idade na unidade de `idade_unidade`, derivada de `TPIDADEPAC` e `IDADEPAC`; com o prefixo de 100 anos ou mais já vem somada (unidade `anos`). Nula se a idade é ignorada ou impossível. | — | — |
| `idade_anos` | `IDADE_ANOS` | inteiro | Anos completos, derivados de `TPIDADEPAC` e `IDADEPAC`: a quantidade quando a unidade é `anos`, 0 para unidades menores. Nulo se a idade é ignorada ou impossível. | anos | — |
| `codigo_nacionalidade_paciente` | `NACION_PAC` | texto | Nacionalidade do paciente. | — | — |
| `sexo` | `SEXOPAC` | texto | Sexo do paciente. | — | — |
| `codigo_raca_cor` | `RACACOR` | texto | Raça/Cor do paciente: 01 - Branca, 02 - Preta, 03 - Parda, 04 - Amarela, 05 - Indígena, 99 - Sem informação. | — | — |
| `codigo_etnia` | `ETNIA` | texto | Conteúdo definido conforme Portaria SAS Nº 508, de 28 de Setembro de 2010. Anexo I. Preencher somente se o campo RACACOR for 05 - Indígena. A partir da competência Out/2010. | — | — |
| `codigo_municipio_residencia_paciente` | `MUNPAC` | texto | Código da Unidade da Federação + Código do Município de residência do paciente ou do estabelecimento, caso não se tenha a identificação do paciente, o que ocorre no (BPA). | — | — |
| `codigo_motivo_saida` | `MOT_COB` | texto | Motivo de Saída/Permanência. | — | — |
| `texto_data_motivo_saida` | `DT_MOTCOB` | texto | Data da ocorrência no caso de alta, transferência ou óbito, como veio: AAAAMMDD, AAMMDD (arquivos recentes), data parcial e, em arquivos antigos, códigos digitados no campo errado (`F2`, `E145`). A data válida está em `data_motivo_saida`. | — | — |
| `data_motivo_saida` | `DT_MOTCOB_DATA` | data | Data da ocorrência no caso de alta, transferência ou óbito, derivada de `texto_data_motivo_saida` (AAAAMMDD ou AAMMDD): nula quando o texto é um código ou não é data. | — | — |
| `codigo_carater_atendimento` | `CATEND` | texto | Caráter de Atendimento. | — | — |
| `cid_principal` | `CIDPRI` | texto | CID Principal. | — | — |
| `cid_causas_associadas` | `CIDASSOC` | texto | CID Causas Associadas. | — | — |
| `codigo_origem_paciente` | `ORIGEM_PAC` | texto | Origem do paciente. | — | — |
| `data_inicio_atendimento` | `DT_INICIO` | data | Data de Início do Atendimento (DDMMAAAA). | — | — |
| `data_fim_atendimento` | `DT_FIM` | data | Data de Fim do Atendimento (DDMMAAAA). | — | — |
| `indicador_cobertura_esf` | `COB_ESF` | texto | Indica se a região de atendimento do paciente tem cobertura de Estratégia Saúde da Família. | — | — |
| `codigo_cnes_esf` | `CNES_ESF` | texto | Código do SCNES do Estabelecimento de Saúde Unidade da Saúde da Família da região. | — | — |
| `codigo_destino_paciente` | `DESTINOPAC` | texto | Destino do paciente. | — | — |
| `codigo_procedimento` | `PA_PROC_ID` | texto | Código do Procedimento Ambulatorial. | — | — |
| `quantidade_produzida` | `PA_QTDPRO` | inteiro | Quantidade Produzida (APRESENTADA). | — | — |
| `quantidade_aprovada` | `PA_QTDAPR` | inteiro | Quantidade Aprovada do procedimento. | — | — |
| `codigo_servico_especializado` | `PA_SRV` | texto | Serviço Especializado. | — | — |
| `codigo_classificacao_servico` | `PA_CLASS_S` | texto | Código da classificação do serviço especializado (CNES), no formato serviço+classificação (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `codigo_equipe` | `PA_EQUIPE` | texto | Código da Equipe (somente para o Instrumento de registro RAAS). | — | — |
| `tipo_equipe` | `PA_TP_EQP` | texto | Tipo de Equipe (somente para o Instrumento de registro RAAS). | — | — |
| `cid_procedimento` | `PA_CID` | texto | CID do Procedimento. | — | — |
| `data_inicio_periodo` | `INICIO` | data | Data de Início do Atendimento (DDMMAAAA). | — | — |
| `data_fim_periodo` | `FIM` | data | Data de Fim do Atendimento (DDMMAAAA). | — | — |
| `codigo_permanencia` | `PERMANEN` | texto | Permanência em Atendimento. | — | — |
| `quantidade_atendimentos` | `QTDATE` | inteiro | Quantidade de Atendimentos. | — | — |
| `quantidade_pacientes` | `QTDPCN` | inteiro | Quantidade de pacientes. | — | — |
| `codigo_ine_equipe` | `CO_INE` | texto | Código INE (Identificador Nacional de Equipes) da equipe que prestou o atendimento (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `codigo_natureza_juridica` | `NAT_JUR` | texto | Código da Natureza Jurídica. | — | — |
| `sigla_uf_arquivo` | `sigla_uf_arquivo` | texto | UF do arquivo de origem no FTP (sigla em minúsculas, ou br para arquivos nacionais), gravada pelo conversor. | — | — |

## No lake

- **Dataset no lake:** `datasus/sia-sad`, particionado por `ano`, `mes` (diretórios `chave=valor`). A UF do arquivo de origem vai na coluna `sigla_uf_arquivo` (as linhas do período saem ordenadas por ela) e o nome do arquivo bruto, na coluna `_origem`; os arquivos de uma mesma partição compartilham um Parquet.
- **Chave:** sem chave natural declarada. Nenhuma combinação de colunas foi conferida como única nas amostras; para tirar duplicatas, defina a chave por consulta (ver Cuidados de uso).
- **Tipos nas amostras** (número de colunas): data: 8, inteiro: 4, texto: 34.
- **Transformações do conversor** (`datasus-fetcher` 0.19.0, `wrangle_datasus` e `LakeConverter`): nomes de coluna em minúsculas; textos aparados (espaços das pontas saem); valores de preenchimento (texto vazio, `NA`, `null`, `None` e códigos como `999999` e `00000000`, conforme a lista `SENTINEL_NULLS` do pacote) viram nulo; colunas de código (CID, CNES, município, procedimento, CEP, número de AIH e semelhantes) ficam como texto, preservando zeros à esquerda; colunas de data no formato `AAAAMMDD` viram data (valores inválidos interrompem a conversão em vez de virarem nulo); valores monetários com casas decimais ficam como decimal exato; registros marcados como excluídos no DBF são descartados; arquivos DBC sem nenhuma linha passam pela mesma limpeza dos demais (desde a 0.25.2; até a 0.25.1 saíam sem a limpeza).
- **Esquema de referência:** `sia-sad.schema.json`, gerado por conversão local de amostras. Tipos listados com mais de um valor variam entre partições.

## Cuidados de uso

- (i) série **encerrada** em 2018-10; (ii) 25 UFs com arquivos; (iii) `PA_QTDPRO`/`PA_QTDAPR`/`QTDATE`/`QTDPCN` são texto — converta para `Int64`; (iv) o CNS é codificado, serve apenas para contar pacientes distintos. (texto da versão anterior desta página; não reconferido nesta revisão.)
- **Colunas que não existem em todo o período:** 2 colunas aparecem só em parte das amostras (a coluna `Período` do dicionário dá o intervalo amostrado); consultas sobre vários períodos devem tolerar colunas ausentes (ex.: `pl.scan_parquet(..., missing_columns="insert")` ou `diagonal_relaxed`). Evidência: conversão local de amostras em 2026-11-16, `datasus-fetcher` 0.19.0.
- **Dado pessoal:** as colunas listadas em `dados_pessoais` no cabeçalho são o inventário por nome de coluna; atributos demográficos e territoriais (sexo, raça/cor, idade, município de residência) não entram na lista, mas combinados podem identificar uma pessoa.

## Exemplos

### Consulta sobre o lake (polars)

Quantas linhas há por período e por UF do arquivo de origem? (confere a cobertura do lake antes de qualquer análise)

```python
from pathlib import Path

import polars as pl

arquivos = sorted(Path("lake/datasus/sia-sad").glob("**/*.parquet"))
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
datasus-fetcher list sia-sad

# baixa um recorte, com a documentação oficial e as tabelas auxiliares (`--dry-run` só lista)
datasus-fetcher sync sia-sad -o ./data --start 2024-01 --end 2024-12 --regions sp rj --docs --aux

# converte o que foi baixado para o lake (Parquet particionado)
datasus-fetcher convert -i ./data -o ./lake --dataset sia-sad
```

## Referências

- **Servidor FTP do DATASUS**: `ftp://ftp.datasus.gov.br/dissemin/publicos/SIASUS/200801_/`
- **Portal de Transferência de Arquivos do DATASUS**: https://datasus.saude.gov.br/transferencia-de-arquivos/
- **TabNet DATASUS**: https://datasus.saude.gov.br/informacoes-de-saude-tabnet/
- **Informe Técnico SIASUS (jul/2019)**: `ftp://ftp.datasus.gov.br/dissemin/publicos/SIASUS/200801_/Doc/Informe_Tecnico_SIASUS_2019_07.pdf`
- **SIGTAP — Tabela de Procedimentos, Medicamentos e OPM do SUS**: http://sigtap.datasus.gov.br/
- **Manual Técnico Operacional do SIA/SUS (SAES/MS)** — disponíveis na Biblioteca Virtual em Saúde do Ministério da Saúde: https://bvsms.saude.gov.br/
- **PCDaS/Fiocruz** (Plataforma de Ciência de Dados aplicada à Saúde), que disponibiliza o SIA/SUS para pesquisa: https://pcdas.icict.fiocruz.br/
- **Portarias GM/MS nº 2.527/2011 e nº 825/2016** (Atenção Domiciliar / Programa Melhor em Casa), na Biblioteca Virtual em Saúde: https://bvsms.saude.gov.br/
