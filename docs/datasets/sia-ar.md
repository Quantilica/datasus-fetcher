---
dataset:
  id: sia-ar
  fonte: datasus
  titulo: APAC de Radioterapia
  resumo: 'APAC de Radioterapia do DATASUS: uma APAC de radioterapia, por competência.'
  orgao: Ministério da Saúde — Secretaria de Atenção Especializada à Saúde (SAES)
    e DATASUS
  pagina_oficial: ftp://ftp.datasus.gov.br/dissemin/publicos/SIASUS/
  licenca: 'Sem licença declarada; dados públicos pela Lei 12.527/2011 (LAI) e Decreto
    8.777/2016 (declaração do próprio fetcher, `FetcherInfo.licenca`); os informes
    técnicos do DATASUS citam o art. 8º da LAI (transparência ativa): https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2011/lei/l12527.htm'
  periodicidade: mensal (um arquivo por UF e competência)
  cobertura:
    inicio: 2008-01
    fim: em-curso
  unidade: uma APAC de radioterapia, por competência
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
    colunas: 78
  unidades_de_medida:
    valor_apac_aprovado: R$
  dados_pessoais:
  - coluna: ap_cnpjcpf
    categoria: CPF ou CNPJ (do estabelecimento ou do prestador; pode ser CPF de pessoa
      física)
  - coluna: ap_cnspcn
    categoria: Cartão Nacional de Saúde (CNS)
  - coluna: ap_ceppcn
    categoria: CEP
  eras: []
  revisado_em: '2026-11-16'
  versao_fetcher: 0.19.0
---

# APAC de Radioterapia (`sia-ar`)

## Resumo

`sia-ar` reúne as **APAC de Radioterapia** do SIA/SUS: cada linha é a cobrança mensal de uma APAC oncológica de radioterapia, com campos de estadiamento, finalidade do tratamento, CIDs tratados, datas de início e término e número de campos irradiados.

## Ficha técnica

<!-- gerado:ficha -->

## Origem e coleta

- **Arquivos preliminares:** Não
- **Documentação oficial no FTP:** `/dissemin/publicos/SIASUS/200801_/Doc`
- **Tabelas auxiliares no FTP:** `/dissemin/publicos/SIASUS/200801_/Auxiliar`

### Diretórios e Padrões de Arquivos (`meta.py`)

| Diretório FTP (`dir`) | Prefixo (`filename_prefix`) | Padrão (`filename_pattern`) | Extensão | Preliminar |
|---|---|---|---|---|
| `/dissemin/publicos/SIASUS/200801_/Dados` | `AR` | UF (2 letras minúsculas/maiúsculas, inclui `br`) + AA (ano, 2 dígitos) + MM (mês, `01`–`12`) | `dbc` | Não |

### Nomenclatura e Armazenamento Local

- **No servidor FTP (`ftp.datasus.gov.br`)**: `ARSP2401.dbc` — `AR` (APAC de Radioterapia) + `SP` (UF) + `24` + `01`.
- **No armazenamento local do `datasus-fetcher`**: `data/sia-ar/<AAAAMM>/sia-ar_<AAAAMM>-<uf>@<AAAAMMDD>.dbc`, por exemplo `data/sia-ar/202401/sia-ar_202401-sp@20261016.dbc` (o sufixo `@AAAAMMDD` é a data do arquivo no FTP; arquivos preliminares levam `-preliminar` no nome do dataset).
- **Documentação e Tabelas Auxiliares associadas**: `Doc/Informe_Tecnico_SIASUS_2019_07.pdf` (~1,1 MB, julho/2019) descreve o leiaute dos arquivos do SIA; `Auxiliar/TAB_SIA.zip` (~73,8 MB, tabelas SIGTAP e conversores) e as versões históricas `TAB_SIA_199407-199910.zip`, `TAB_SIA_199911-200307.zip` e `TAB_SIA_200308-200712.zip` cobrem as fases anteriores à Tabela Unificada.

## Conteúdo

O Sistema de Informações Ambulatoriais do SUS (SIA/SUS) é gerido pelo Ministério da Saúde — Secretaria de Atenção Especializada à Saúde (SAES) —, com processamento e disseminação a cargo do DATASUS. Sua finalidade é registrar, validar e remunerar a produção ambulatorial financiada pelo SUS (consultas, exames, terapias, procedimentos de média e alta complexidade, medicamentos do componente especializado e ações de reabilitação), permitindo ao gestor acompanhar a oferta, a cobertura e o gasto ambulatorial por estabelecimento, município e procedimento.

O evento gerador é o **tratamento radioterápico do câncer** autorizado por APAC (serviços de radioterapia habilitados em CACON/UNACON). A unidade de análise é a **APAC por competência**. A Autorização de Procedimentos de Alta Complexidade/Custo (APAC) é o instrumento de autorização e cobrança de procedimentos ambulatoriais de alta complexidade ou de uso continuado: o tratamento é autorizado por um gestor com validade de até três competências, e cada mês de cobrança gera uma linha no arquivo. A chave do registro é o número da APAC (`AP_AUTORIZ`, 13 dígitos) combinado com a competência (`AP_CMP`/`AP_MVM`); a APAC subsequente de um mesmo tratamento referencia a anterior em `AP_APACANT`. Os campos `AR_*` incluem `AR_FINALI` (finalidade do tratamento), `AR_CIDTR1…3` (CIDs tratados), `AR_INIAR1…3`/`AR_FIMAR1…3` (datas de início e fim de cada série) e `AR_NUMC1…3` (número de campos).

No FTP cobre 2008-01 a 2026-07, mas com apenas 26 UFs com arquivos (≈ 0,36 GB). A radioterapia depende de equipamentos e serviços habilitados, concentrados nas capitais e polos; a expansão do Plano de Expansão da Radioterapia no SUS (a partir de 2012) aumentou o número de serviços. O marco legal de oportunidade é o mesmo da quimioterapia (Lei nº 12.732/2012).

Aplicações: oferta e demanda de radioterapia por região; tempo de espera entre diagnóstico e início da radioterapia (`AR_DTIDEN` → `AR_INIAR1`); finalidade (curativa, paliativa); distribuição por CID; necessidade de aceleradores por 1.000 casos novos; e estudos de acesso/ deslocamento (`AP_MUNPCN` vs. município do serviço).

### Cobertura observada

- Índice do FTP (2026-10): 5491 arquivos, de 2008-01 a 2026-08, 26 UF(s) com arquivos, última atualização em 2026-10-30.
- Conversão local de amostras (5 arquivo(s) Parquet, de 2008-03 a 2026-02), feita em 2026-11-16 com o `datasus-fetcher` 0.19.0: serve de base ao esquema de referência. Períodos fora das amostras podem ter colunas que não aparecem aqui.

### Variáveis de uso mais frequente (resumo da versão anterior desta página)

75 colunas no arquivo de 2024-01 (`ARAC2401.dbc`).

| Coluna (DBF) | Tipo / Formato | Descrição |
|---|---|---|
| `AP_MVM / AP_CMP` | String (AAAAMM) | Mês de movimentação (processamento) e mês de competência da APAC. |
| `AP_AUTORIZ` | String (13) | Número da APAC (chave do tratamento); `AP_APACANT` aponta a APAC anterior do mesmo paciente/tratamento. |
| `AP_CODUNI` | String (7) | Código CNES do estabelecimento executor. |
| `AP_GESTAO / AP_UFMUN` | String (6) | Código do gestor e município do estabelecimento (IBGE 6 dígitos). |
| `AP_PRIPAL` | String (10) | Procedimento principal SIGTAP da APAC. |
| `AP_VL_AP` | Float | Valor (R$) aprovado da APAC na competência. |
| `AP_CNSPCN` | String (cifrado) | CNS do paciente — gravado de forma codificada pelo DATASUS no DBF; usar apenas como chave de pareamento, não como CNS legível. |
| `AP_SEXO / AP_COIDADE / AP_NUIDADE` | String | Sexo (`M`/`F`); unidade da idade (`4` = anos) e idade. |
| `AP_RACACOR / AP_ETNIA` | String | Raça/cor (`01`–`05`, `99`) e etnia indígena. |
| `AP_MUNPCN / AP_CEPPCN` | String (6 / 8) | Município de residência e CEP do paciente. |
| `AP_DTINIC / AP_DTFIM` | String AAAAMMDD | Início e fim da validade da APAC no período. |
| `AP_DTSOLIC / AP_DTAUT` | String AAAAMMDD | Datas de solicitação e de autorização. |
| `AP_CIDPRI / AP_CIDSEC / AP_CIDCAS` | String (CID-10) | Diagnóstico principal, secundário e causas associadas (`0000` = não informado). |
| `AP_MOTSAI / AP_OBITO / AP_ALTA / AP_TRANSF / AP_PERMAN / AP_ENCERR` | String | Motivo de saída/cobrança e indicadores de óbito, alta, transferência, permanência e encerramento (flags `0`/`1`). |
| `AP_TPATEN / AP_TPAPAC` | String | Tipo de atendimento e tipo da APAC (`1` inicial, `2` continuidade, `3` única). |
| `AP_NATJUR / AP_TPUPS / AP_TIPPRE` | String | Natureza jurídica, tipo de unidade e tipo de prestador do estabelecimento. |
| `AR_ESTADI / AR_GRAHIS` | String | Estadiamento e grau histológico do tumor. |
| `AR_DTIDEN` | String AAAAMMDD | Data de identificação patológica do câncer. |
| `AR_FINALI` | String | Finalidade da radioterapia (códigos de domínio: curativa, paliativa, etc.). |
| `AR_CIDTR1…3` | String (CID-10) | CIDs tratados com radioterapia. |
| `AR_INIAR1…3 / AR_FIMAR1…3` | String AAAAMMDD | Datas de início e fim de cada série de radioterapia. |
| `AR_NUMC1…3` | String/Inteiro | Número de campos irradiados em cada série. |
| `AR_CONTTR / AR_DTINTR` | String / AAAAMMDD | Continuidade e data de início do tratamento. |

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
| `competencia_movimento` | `AP_MVM` | data | Data de Processamento / Movimento (AAAAMM). | — | — |
| `sigla_tipo_gestao` | `AP_CONDIC` | texto | Sigla do Tipo de Gestão no qual o Estado ou Município está habilitado. | — | — |
| `codigo_municipio_gestao` | `AP_GESTAO` | texto | Código da Unidade de Federação + Código do Município de Gestão, ou UF0000 se o estabelecimento está sob Gestão Estadual. | — | — |
| `codigo_cnes_executante` | `AP_CODUNI` | texto | Código do Estabelecimento no CNES (Cadastro Nacional de Estabelecimentos de Saúde). | — | — |
| `numero_apac` | `AP_AUTORIZ` | texto | Número da APAC. Lei de formação: UFAATsssssssd, onde: UF – Unid. da Federação, AA – ano, T – tipo, sssssss – sequencial, d – dígito. | — | — |
| `competencia_atendimento` | `AP_CMP` | data | Data de Atendimento ao paciente / Competência (AAAAMM). | — | — |
| `codigo_procedimento_principal` | `AP_PRIPAL` | texto | Procedimento Principal da APAC. | — | — |
| `valor_apac_aprovado` | `AP_VL_AP` | decimal | Valor Total da APAC Aprovado. | R$ | — |
| `codigo_municipio_estabelecimento` | `AP_UFMUN` | texto | Código da Unidade da Federação + Código do Município do Estabelecimento. | — | — |
| `codigo_tipo_estabelecimento` | `AP_TPUPS` | texto | Tipo de Estabelecimento. | — | — |
| `codigo_tipo_prestador` | `AP_TIPPRE` | texto | Tipo de Prestador. | — | — |
| `codigo_mantida_individual` | `AP_MN_IND` | texto | Estabelecimento Mantido / Individual. | — | — |
| `cnpj_estabelecimento_executante` | `AP_CNPJCPF` | texto | CNPJ do Estabelecimento executante. | — | — |
| `cnpj_mantenedora` | `AP_CNPJMNT` | texto | CNPJ da Mantenedora do estabelecimento ou zeros, caso não a tenha. | — | — |
| `cns_paciente` | `AP_CNSPCN` | texto | Número do CNS (Cartão Nacional de Saúde) do paciente. | — | — |
| `codigo_unidade_idade` | `AP_COIDADE` | texto | Código da Idade do paciente. | — | — |
| `idade_valor_texto` | `AP_NUIDADE` | texto | Número da Idade. | — | — |
| `idade_unidade` | `IDADE_UNIDADE` | texto | Unidade da idade (`minutos`, `horas`, `dias`, `meses` ou `anos`), derivada de `AP_COIDADE` e `AP_NUIDADE`; nula se a idade é ignorada ou impossível. | — | — |
| `idade_quantidade` | `IDADE_QUANTIDADE` | inteiro | Quantidade da idade na unidade de `idade_unidade`, derivada de `AP_COIDADE` e `AP_NUIDADE`; com o prefixo de 100 anos ou mais já vem somada (unidade `anos`). Nula se a idade é ignorada ou impossível. | — | — |
| `idade_anos` | `IDADE_ANOS` | inteiro | Anos completos, derivados de `AP_COIDADE` e `AP_NUIDADE`: a quantidade quando a unidade é `anos`, 0 para unidades menores. Nulo se a idade é ignorada ou impossível. | anos | — |
| `sexo` | `AP_SEXO` | texto | Sexo do paciente. | — | — |
| `codigo_raca_cor` | `AP_RACACOR` | texto | Raça/Cor do paciente: 01 - Branca, 02 - Preta, 03 - Parda, 04 - Amarela, 05 - Indígena, 99 - Sem informação. | — | — |
| `codigo_municipio_residencia_paciente` | `AP_MUNPCN` | texto | Código da Unidade de Federação + Código Município de Residência do paciente. | — | — |
| `codigo_nacionalidade` | `AP_UFNACIO` | texto | Código da Nacionalidade do paciente. | — | — |
| `cep_paciente` | `AP_CEPPCN` | texto | CEP do endereço do paciente. | — | — |
| `indicador_uf_diferente` | `AP_UFDIF` | texto | Indica se a UF de residência do paciente é diferente da UF de localização do estabelecimento: 0 = mesma UF; 1 = UF diferente. | — | — |
| `indicador_municipio_diferente` | `AP_MNDIF` | texto | Indica se o município de residência do paciente é diferente do município de localização do estabelecimento: 0 = mesmo município; 1 = município diferente. | — | — |
| `data_inicio_validade` | `AP_DTINIC` | data | Data de INÍCIO validade (AAAAMMDD). | — | — |
| `data_fim_validade` | `AP_DTFIM` | data | Data de FIM validade (AAAAMMDD). | — | — |
| `tipo_atendimento` | `AP_TPATEN` | texto | Tipo de Atendimento de APAC. | — | — |
| `tipo_apac` | `AP_TPAPAC` | texto | Indica se a APAC é 1 - inicial, 2 - continuidade, 3 - única. | — | — |
| `codigo_motivo_saida` | `AP_MOTSAI` | texto | Motivo de Saída e Permanência. | — | — |
| `indicador_obito` | `AP_OBITO` | texto | Indicador de Óbito. | — | — |
| `indicador_encerramento` | `AP_ENCERR` | texto | Indicador de Encerramento. | — | — |
| `indicador_permanencia` | `AP_PERMAN` | texto | Indicador de Permanência. | — | — |
| `indicador_alta` | `AP_ALTA` | texto | Indicador de Alta. | — | — |
| `indicador_transferencia` | `AP_TRANSF` | texto | Indicador de Transferência. | — | — |
| `data_ocorrencia` | `AP_DTOCOR` | data | Data de Ocorrência que substitui a data de FIM de validade. | — | — |
| `codigo_orgao_emissor` | `AP_CODEMI` | texto | Código do Órgão emissor. | — | — |
| `codigo_carater_atendimento` | `AP_CATEND` | texto | Caráter do Atendimento. | — | — |
| `numero_apac_anterior` | `AP_APACANT` | texto | Número APAC Anterior. | — | — |
| `codigo_cnes_solicitante` | `AP_UNISOL` | texto | Código do Estabelecimento solicitante no CNES (Cadastro Nacional de Estabelecimentos de Saúde). | — | — |
| `data_solicitacao` | `AP_DTSOLIC` | data | Data da Solicitação (AAAAMMDD). | — | — |
| `data_autorizacao` | `AP_DTAUT` | data | Data da Autorização (AAAAMMDD). | — | — |
| `cid_causas_associadas` | `AP_CIDCAS` | texto | CID Causas Associadas. | — | — |
| `cid_principal` | `AP_CIDPRI` | texto | CID Principal. | — | — |
| `cid_secundario` | `AP_CIDSEC` | texto | CID Secundário. | — | — |
| `codigo_etnia` | `AP_ETNIA` | texto | Etnia do paciente. | — | — |
| `radio_codigo_smrd` | `AR_SMRD` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `radio_cid_topografia` | `AR_CID10` | texto | CID-10 - Topografia. | — | — |
| `radio_codigo_linfonodos_invadidos` | `AR_LINFIN` | texto | Linfonodos regionais invadidos (S = Sim; N =Não; 3= Não Avaliáveis). | — | — |
| `radio_codigo_estadio` | `AR_ESTADI` | texto | Estádio - UICC (0; 1; 2; 3; 4). | — | — |
| `radio_codigo_grau_histopatologico` | `AR_GRAHIS` | texto | Grau Histopatológico. | — | — |
| `data_identificacao_patologica` | `AR_DTIDEN` | data | Data da identificação patológica do caso (AAAAMMDD). | — | — |
| `radio_indicador_tratamento_anterior` | `AR_TRANTE` | texto | Tratamentos anteriores (S = Sim; N = Não). | — | — |
| `radio_cid_tratamento_anterior_1` | `AR_CIDINI1` | texto | CID 1º Tratamento anterior. | — | — |
| `radio_data_inicio_tratamento_anterior_1` | `AR_DTINI1` | data | Data de INÍCIO (AAAAMMDD) 1º tratamento anterior. | — | — |
| `radio_cid_tratamento_anterior_2` | `AR_CIDINI2` | texto | CID 2º Tratamento anterior. | — | — |
| `data_inicio_tratamento_anterior_2` | `AR_DTINI2` | data | Data de INÍCIO (AAAAMMDD) 2º tratamento anterior. | — | — |
| `radio_cid_tratamento_anterior_3` | `AR_CIDINI3` | texto | CID 3º Tratamento anterior. | — | — |
| `data_inicio_tratamento_anterior_3` | `AR_DTINI3` | data | Data de início (AAAAMMDD) 3º tratamento anterior. | — | — |
| `radio_indicador_continuidade` | `AR_CONTTR` | texto | Continuidade do tratamento (S = Sim; N = Não). | — | — |
| `data_inicio_tratamento` | `AR_DTINTR` | data | Data de INÍCIO do tratamento solicitado (AAAAMMDD). | — | — |
| `radio_codigo_finalidade` | `AR_FINALI` | texto | Finalidade do Tratamento: (1 = RADICAL; 2 = ADJUVANTE; 3 = ANTIÁLGICA; 4 = PALIATIVA; 5 = PRÉVIA; 6 = ANTIHEMORRÁGICA). | — | — |
| `radio_cid_topografico_1` | `AR_CIDTR1` | texto | CID Topográfico 1º. | — | — |
| `radio_cid_topografico_2` | `AR_CIDTR2` | texto | CID Topográfico 2º. | — | — |
| `radio_cid_topografico_3` | `AR_CIDTR3` | texto | CID Topográfico 3º. | — | — |
| `radio_numero_campos_1` | `AR_NUMC1` | texto | Nº Campo/Inserções 1º. | — | — |
| `data_inicio_area_1` | `AR_INIAR1` | data | Data de INÍCIO 1º (AAAAMMDD). | — | — |
| `data_inicio_area_2` | `AR_INIAR2` | data | Data de INÍCIO 2º (AAAAMMDD). | — | — |
| `data_inicio_area_3` | `AR_INIAR3` | data | Data de INÍCIO 3º (AAAAMMDD). | — | — |
| `data_fim_area_1` | `AR_FIMAR1` | data | Data de Fim 1º (AAAAMMDD). | — | — |
| `data_fim_area_2` | `AR_FIMAR2` | data | Data de FIM 2º (AAAAMMDD). | — | — |
| `data_fim_area_3` | `AR_FIMAR3` | data | Data de Fim 3º (AAAAMMDD). | — | — |
| `radio_numero_campos_2` | `AR_NUMC2` | texto | Nº Campo/Inserções 2º. | — | — |
| `radio_numero_campos_3` | `AR_NUMC3` | texto | Nº Campo/Inserções 3º. | — | — |
| `codigo_natureza_juridica` | `AP_NATJUR` | texto | Código da Natureza Jurídica. | — | — |
| `sigla_uf_arquivo` | `sigla_uf_arquivo` | texto | UF do arquivo de origem no FTP (sigla em minúsculas, ou br para arquivos nacionais), gravada pelo conversor. | — | — |

## No lake

- **Dataset no lake:** `datasus/sia-ar`, particionado por `ano`, `mes` (diretórios `chave=valor`). A UF do arquivo de origem vai na coluna `sigla_uf_arquivo` (as linhas do período saem ordenadas por ela) e o nome do arquivo bruto, na coluna `_origem`; os arquivos de uma mesma partição compartilham um Parquet.
- **Chave:** sem chave natural declarada. Nenhuma combinação de colunas foi conferida como única nas amostras; para tirar duplicatas, defina a chave por consulta (ver Cuidados de uso).
- **Tipos nas amostras** (número de colunas): data: 16, decimal: 1, texto: 58.
- **Transformações do conversor** (`datasus-fetcher` 0.19.0, `wrangle_datasus` e `LakeConverter`): nomes de coluna em minúsculas; textos aparados (espaços das pontas saem); valores de preenchimento (texto vazio, `NA`, `null`, `None` e códigos como `999999` e `00000000`, conforme a lista `SENTINEL_NULLS` do pacote) viram nulo; colunas de código (CID, CNES, município, procedimento, CEP, número de AIH e semelhantes) ficam como texto, preservando zeros à esquerda; colunas de data no formato `AAAAMMDD` viram data (valores inválidos interrompem a conversão em vez de virarem nulo); valores monetários com casas decimais ficam como decimal exato; registros marcados como excluídos no DBF são descartados; arquivos DBC sem nenhuma linha passam pela mesma limpeza dos demais (desde a 0.25.2; até a 0.25.1 saíam sem a limpeza).
- **Esquema de referência:** `sia-ar.schema.json`, gerado por conversão local de amostras. Tipos listados com mais de um valor variam entre partições.

## Cuidados de uso

- (i) as séries 1–3 (`AR_*1`, `AR_*2`, `AR_*3`) são colunas wide: transforme com `pl.unpivot` quando precisar de formato longo; (ii) campos vazios devem virar `null`; (iii) apenas 26 UFs têm arquivos — a ausência de uma UF provavelmente reflete a inexistência de serviço com APAC de radioterapia no período (confirme em `datasus list sia-ar`), não necessariamente falha de coleta; (iv) o paciente pode aparecer em várias competências: use `AP_AUTORIZ`/`AP_CNSPCN` para contar tratamentos. (texto da versão anterior desta página; não reconferido nesta revisão.)
- **Colunas que não existem em todo o período:** 1 colunas aparecem só em parte das amostras (a coluna `Período` do dicionário dá o intervalo amostrado); consultas sobre vários períodos devem tolerar colunas ausentes (ex.: `pl.scan_parquet(..., missing_columns="insert")` ou `diagonal_relaxed`). Evidência: conversão local de amostras em 2026-11-16, `datasus-fetcher` 0.19.0.
- **Dado pessoal:** as colunas listadas em `dados_pessoais` no cabeçalho são o inventário por nome de coluna; atributos demográficos e territoriais (sexo, raça/cor, idade, município de residência) não entram na lista, mas combinados podem identificar uma pessoa.

## Exemplos

### Consulta sobre o lake (polars)

Quantas linhas há por período e por UF do arquivo de origem? (confere a cobertura do lake antes de qualquer análise)

```python
from pathlib import Path

import polars as pl

arquivos = sorted(Path("lake/datasus/sia-ar").glob("**/*.parquet"))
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
datasus-fetcher list sia-ar

# baixa um recorte, com a documentação oficial e as tabelas auxiliares (`--dry-run` só lista)
datasus-fetcher sync sia-ar -o ./data --start 2024-01 --end 2024-12 --regions sp rj --docs --aux

# converte o que foi baixado para o lake (Parquet particionado)
datasus-fetcher convert -i ./data -o ./lake --dataset sia-ar
```

## Referências

- **Servidor FTP do DATASUS**: `ftp://ftp.datasus.gov.br/dissemin/publicos/SIASUS/200801_/`
- **Portal de Transferência de Arquivos do DATASUS**: https://datasus.saude.gov.br/transferencia-de-arquivos/
- **TabNet DATASUS**: https://datasus.saude.gov.br/informacoes-de-saude-tabnet/
- **Informe Técnico SIASUS (jul/2019)**: `ftp://ftp.datasus.gov.br/dissemin/publicos/SIASUS/200801_/Doc/Informe_Tecnico_SIASUS_2019_07.pdf`
- **SIGTAP — Tabela de Procedimentos, Medicamentos e OPM do SUS**: http://sigtap.datasus.gov.br/
- **Manual Técnico Operacional do SIA/SUS (SAES/MS)** — disponíveis na Biblioteca Virtual em Saúde do Ministério da Saúde: https://bvsms.saude.gov.br/
- **PCDaS/Fiocruz** (Plataforma de Ciência de Dados aplicada à Saúde), que disponibiliza o SIA/SUS para pesquisa: https://pcdas.icict.fiocruz.br/
