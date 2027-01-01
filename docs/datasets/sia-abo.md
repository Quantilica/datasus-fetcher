---
dataset:
  id: sia-abo
  fonte: datasus
  titulo: APAC Acompanhamento Pós Cirurgia Bariátrica
  resumo: 'APAC Acompanhamento Pós Cirurgia Bariátrica do DATASUS: uma APAC de acompanhamento
    pós-cirurgia bariátrica, por competência.'
  orgao: Ministério da Saúde — Secretaria de Atenção Especializada à Saúde (SAES)
    e DATASUS
  pagina_oficial: ftp://ftp.datasus.gov.br/dissemin/publicos/SIASUS/
  licenca: 'Sem licença declarada; dados públicos pela Lei 12.527/2011 (LAI) e Decreto
    8.777/2016 (declaração do próprio fetcher, `FetcherInfo.licenca`); os informes
    técnicos do DATASUS citam o art. 8º da LAI (transparência ativa): https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2011/lei/l12527.htm'
  periodicidade: mensal (um arquivo por UF e competência)
  cobertura:
    inicio: 2014-01
    fim: em-curso
  unidade: uma APAC de acompanhamento pós-cirurgia bariátrica, por competência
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
    colunas: 82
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

# APAC Acompanhamento Pós Cirurgia Bariátrica (`sia-abo`)

## Resumo

`sia-abo` registra as **APAC de Acompanhamento Pós-Cirurgia Bariátrica** do SIA/SUS: cada linha é a cobrança mensal de uma APAC que financia o seguimento multiprofissional de longo prazo do paciente após a cirurgia bariátrica, com os mesmos campos `AB_*` do `sia-ab` e campos adicionais de adesão ao seguimento.

## Ficha técnica

<!-- gerado:ficha -->

## Origem e coleta

- **Arquivos preliminares:** Não
- **Documentação oficial no FTP:** `/dissemin/publicos/SIASUS/200801_/Doc`
- **Tabelas auxiliares no FTP:** `/dissemin/publicos/SIASUS/200801_/Auxiliar`

### Diretórios e Padrões de Arquivos (`meta.py`)

| Diretório FTP (`dir`) | Prefixo (`filename_prefix`) | Padrão (`filename_pattern`) | Extensão | Preliminar |
|---|---|---|---|---|
| `/dissemin/publicos/SIASUS/200801_/Dados` | `ABO` | UF (2 letras minúsculas/maiúsculas, inclui `br`) + AA (ano, 2 dígitos) + MM (mês, `01`–`12`) | `dbc` | Não |

### Nomenclatura e Armazenamento Local

- **No servidor FTP (`ftp.datasus.gov.br`)**: `ABOSP2401.dbc` — `ABO` (APAC Acompanhamento Pós-Cirurgia Bariátrica) + `SP` (UF) + `24` (ano) + `01` (mês). Prefixo de 3 letras: não confunda com `AB`.
- **No armazenamento local do `datasus-fetcher`**: `data/sia-abo/<AAAAMM>/sia-abo_<AAAAMM>-<uf>@<AAAAMMDD>.dbc`, por exemplo `data/sia-abo/202401/sia-abo_202401-sp@20261016.dbc` (o sufixo `@AAAAMMDD` é a data do arquivo no FTP; arquivos preliminares levam `-preliminar` no nome do dataset).
- **Documentação e Tabelas Auxiliares associadas**: `Doc/Informe_Tecnico_SIASUS_2019_07.pdf` (~1,1 MB, julho/2019) descreve o leiaute dos arquivos do SIA; `Auxiliar/TAB_SIA.zip` (~73,8 MB, tabelas SIGTAP e conversores) e as versões históricas `TAB_SIA_199407-199910.zip`, `TAB_SIA_199911-200307.zip` e `TAB_SIA_200308-200712.zip` cobrem as fases anteriores à Tabela Unificada.

## Conteúdo

O Sistema de Informações Ambulatoriais do SUS (SIA/SUS) é gerido pelo Ministério da Saúde — Secretaria de Atenção Especializada à Saúde (SAES) —, com processamento e disseminação a cargo do DATASUS. Sua finalidade é registrar, validar e remunerar a produção ambulatorial financiada pelo SUS (consultas, exames, terapias, procedimentos de média e alta complexidade, medicamentos do componente especializado e ações de reabilitação), permitindo ao gestor acompanhar a oferta, a cobertura e o gasto ambulatorial por estabelecimento, município e procedimento.

O evento gerador é o **seguimento pós-operatório** (consultas, suplementação e orientação nutricional, atividade física) autorizado por APAC aos pacientes operados pelo SUS. A unidade de análise é a **APAC por competência**. A Autorização de Procedimentos de Alta Complexidade/Custo (APAC) é o instrumento de autorização e cobrança de procedimentos ambulatoriais de alta complexidade ou de uso continuado: o tratamento é autorizado por um gestor com validade de até três competências, e cada mês de cobrança gera uma linha no arquivo. A chave do registro é o número da APAC (`AP_AUTORIZ`, 13 dígitos) combinado com a competência (`AP_CMP`/`AP_MVM`); a APAC subsequente de um mesmo tratamento referencia a anterior em `AP_APACANT`. Além do IMC e do vínculo com a internação cirúrgica (`AB_NUMAIH`), o leiaute inclui comorbidades (`AP_COMORB`, `AP_CID_C1…C5`, `AP_CID_CO`), uso de medicamentos/polivitamínico (`AP_MEDICAM`, `AP_POLIVIT`), atividade física (`AP_ATV_FIS`) e adesão (`AP_ADESAO`).

No FTP cobre 2014-01 a 2026-07 e sucede o `sia-ab` na prática, após a reformulação da linha de cuidado em 2013 (Portarias GM/MS nº 424 e nº 425/2013), que determinou o acompanhamento pós-operatório obrigatório. São 79 colunas (as maiores do grupo de APACs bariátricas) e arquivos de 18 UFs. O campo `AP_NATJUR` (natureza jurídica) está presente, assim como os campos de segundo procedimento (`AB_PRCAIH2…6`, `AB_T_PRC2…6`).

Aplicações: monitoramento da adesão ao seguimento pós-bariátrico, uso de polivitamínicos e atividade física, comorbidades associadas e tempo de acompanhamento (`AB_MESACOM`/`AB_ANOACOM`); estimativa do custo da linha de cuidado; avaliação da cobertura do seguimento por serviço habilitado; análise de desfechos (`AP_OBITO`, `AP_ALTA`, `AP_TRANSF`, `AP_MOTSAI`) em estudos de coorte pós-bariátrica quando ligado ao SIH.

### Cobertura observada

- Índice do FTP (2026-10): 1621 arquivos, de 2014-01 a 2026-08, 18 UF(s) com arquivos, última atualização em 2026-10-30.
- Conversão local de amostras (5 arquivo(s) Parquet, de 2014-08 a 2026-01), feita em 2026-11-16 com o `datasus-fetcher` 0.19.0: serve de base ao esquema de referência. Períodos fora das amostras podem ter colunas que não aparecem aqui.

### Variáveis de uso mais frequente (resumo da versão anterior desta página)

79 colunas no arquivo de 2024-01 (`ABOAC2401.dbc`): campos comuns `AP_*` mais `AB_*` e indicadores de seguimento.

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
| `AB_IMC` | String/Inteiro | Índice de massa corporal do paciente. |
| `AB_PROCAIH / AB_NUMAIH / AB_DTCIRUR` | String / String / AAAAMMDD | Procedimento, AIH e data da cirurgia bariátrica de origem. |
| `AB_PRCAIH2…6 / AB_T_PRC2…6` | String | Procedimentos adicionais da internação cirúrgica e respectivos tipos. |
| `AB_MESACOM / AB_ANOACOM` | String | Mês e ano de acompanhamento pós-operatório. |
| `AP_COMORB / AP_CID_C1…C5 / AP_CID_CO` | String | Indicador de comorbidade (`S`/`N`) e CIDs das comorbidades. |
| `AP_MEDICAM / AP_POLIVIT / AP_ATV_FIS / AP_REG_PES / AP_ADESAO` | String | Indicadores (códigos do Informe Técnico) de uso de medicamentos, polivitamínico, atividade física, registro de peso e adesão ao seguimento. |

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
| `tipo_prestador_legado` | `AP_TPPRE` | texto | Tipo de prestador do estabelecimento (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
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
| `tipo_atendimento_legado` | `AP_TPATEND` | texto | Tipo de atendimento (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `tipo_apac` | `AP_TPAPAC` | texto | Indica se a APAC é 1 - inicial, 2 - continuidade, 3 - única. | — | — |
| `codigo_motivo_saida` | `AP_MOTSAI` | texto | Motivo de Saída e Permanência. | — | — |
| `indicador_obito` | `AP_OBITO` | texto | Indicador de Óbito. | — | — |
| `indicador_encerramento` | `AP_ENCERR` | texto | Indicador de Encerramento. | — | — |
| `indicador_permanencia` | `AP_PERMAN` | texto | Indicador de Permanência. | — | — |
| `indicador_alta` | `AP_ALTA` | texto | Indicador de Alta. | — | — |
| `indicador_transferencia` | `AP_TRANSF` | texto | Indicador de Transferência. | — | — |
| `data_ocorrencia_apac` | `AP_DTOOCOR` | data | Data da ocorrência (APAC) (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `codigo_orgao_emissor` | `AP_CODEMI` | texto | Código do Órgão emissor. | — | — |
| `codigo_carater_atendimento` | `AP_CATEND` | texto | Caráter do Atendimento. | — | — |
| `numero_apac_anterior_legado` | `AP_APACAN` | texto | Número da APAC anterior (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `codigo_cnes_solicitante` | `AP_UNISOL` | texto | Código do Estabelecimento solicitante no CNES (Cadastro Nacional de Estabelecimentos de Saúde). | — | — |
| `data_solicitacao` | `AP_DTSOLIC` | data | Data da Solicitação (AAAAMMDD). | — | — |
| `data_autorizacao` | `AP_DTAUT` | data | Data da Autorização (AAAAMMDD). | — | — |
| `cid_causas_associadas` | `AP_CIDCAS` | texto | CID Causas Associadas. | — | — |
| `cid_principal` | `CO_CIDPRIM` | texto | CID-10 da doença principal (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `cid_secundario` | `CO_CIDSEC` | texto | CID-10 da doença secundária (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `codigo_etnia` | `AP_ETNIA` | texto | Etnia do paciente. | — | — |
| `bariatrica_imc_texto` | `AB_IMC` | texto | IMC do paciente. | — | — |
| `bariatrica_codigo_procedimento_aih` | `AB_PROCAIH` | texto | Procedimento do AIH. | — | — |
| `data_cirurgia` | `AB_DTCIRUR` | data | Data da Cirurgia. | — | — |
| `bariatrica_numero_aih` | `AB_NUMAIH` | texto | Número da AIH. | — | — |
| `bariatrica_codigo_procedimento_aih_2` | `AB_PRCAIH2` | texto | Procedimento do AIH. | — | — |
| `bariatrica_tipo_procedimento_2` | `AB_T_PRC2` | texto | Procedimento da cirurgia bariátrica (2º registro) — tipo (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `bariatrica_codigo_procedimento_aih_3` | `AB_PRCAIH3` | texto | Procedimento do AIH. | — | — |
| `bariatrica_tipo_procedimento_3` | `AB_T_PRC3` | texto | Procedimento da cirurgia bariátrica (3º registro) — tipo (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `bariatrica_codigo_procedimento_aih_4` | `AB_PRCAIH4` | texto | Procedimento da AIH da cirurgia (4º registro) (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `bariatrica_tipo_procedimento_4` | `AB_T_PRC4` | texto | Procedimento da cirurgia bariátrica (4º registro) — tipo (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `bariatrica_codigo_procedimento_aih_5` | `AB_PRCAIH5` | texto | Procedimento da AIH da cirurgia (5º registro) (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `bariatrica_tipo_procedimento_5` | `AB_T_PRC5` | texto | Procedimento da cirurgia bariátrica (5º registro) — tipo (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `bariatrica_codigo_procedimento_aih_6` | `AB_PRCAIH6` | texto | Procedimento da AIH da cirurgia (6º registro) (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `bariatrica_tipo_procedimento_6` | `AB_T_PRC6` | texto | Procedimento da cirurgia bariátrica (6º registro) — tipo (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `bariatrica_numero_aih_2` | `AB_NUMAIH2` | texto | Número da AIH. | — | — |
| `bariatrica_data_cirurgia_2` | `AB_DTCIRG2` | data | Data da Cirurgia. | — | — |
| `bariatrica_meses_acompanhamento` | `AB_MESACOM` | texto | Número em MESES de Acompanhamento. | — | — |
| `bariatrica_ano_acompanhamento` | `AB_ANOACOM` | texto | Ano de Acompanhamento. | — | — |
| `bariatrica_pontuacao_baros` | `AB_PONTBAR` | texto | Pontuação de Baros12. | — | — |
| `bariatrica_tabela_baros` | `AB_TABBARR` | texto | Tabela de Baros. | — | — |
| `indicador_comorbidades` | `AP_COMORB` | texto | Presença de comorbidades (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `cid_comorbidade_1` | `AP_CID_C1` | texto | CID-10 da comorbidade 1 (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `cid_comorbidade_2` | `AP_CID_C2` | texto | CID-10 da comorbidade 2 (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `cid_comorbidade_3` | `AP_CID_C3` | texto | CID-10 da comorbidade 3 (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `cid_comorbidade_4` | `AP_CID_C4` | texto | CID-10 da comorbidade 4 (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `cid_comorbidade_5` | `AP_CID_C5` | texto | CID-10 da comorbidade 5 (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `cid_comorbidade` | `AP_CID_CO` | texto | CID-10 da comorbidade (campo consolidado) (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `indicador_medicamentos` | `AP_MEDICAM` | texto | Uso de medicamentos no seguimento (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `indicador_polivitaminico` | `AP_POLIVIT` | texto | Uso de polivitamínico no seguimento (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `indicador_atividade_fisica` | `AP_ATV_FIS` | texto | Prática de atividade física no seguimento (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `indicador_registro_peso` | `AP_REG_PES` | texto | Registro do peso no seguimento (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `indicador_adesao` | `AP_ADESAO` | texto | Adesão do paciente ao seguimento (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `codigo_natureza_juridica` | `AP_NATJUR` | texto | Código da Natureza Jurídica. | — | — |
| `sigla_uf_arquivo` | `sigla_uf_arquivo` | texto | UF do arquivo de origem no FTP (sigla em minúsculas, ou br para arquivos nacionais), gravada pelo conversor. | — | — |

## No lake

- **Dataset no lake:** `datasus/sia-abo`, particionado por `ano`, `mes` (diretórios `chave=valor`). A UF do arquivo de origem vai na coluna `sigla_uf_arquivo` (as linhas do período saem ordenadas por ela) e o nome do arquivo bruto, na coluna `_origem`; os arquivos de uma mesma partição compartilham um Parquet.
- **Chave:** sem chave natural declarada. Nenhuma combinação de colunas foi conferida como única nas amostras; para tirar duplicatas, defina a chave por consulta (ver Cuidados de uso).
- **Tipos nas amostras** (número de colunas): data: 7, decimal: 1, texto: 71.
- **Transformações do conversor** (`datasus-fetcher` 0.19.0, `wrangle_datasus` e `LakeConverter`): nomes de coluna em minúsculas; textos aparados (espaços das pontas saem); valores de preenchimento (texto vazio, `NA`, `null`, `None` e códigos como `999999` e `00000000`, conforme a lista `SENTINEL_NULLS` do pacote) viram nulo; colunas de código (CID, CNES, município, procedimento, CEP, número de AIH e semelhantes) ficam como texto, preservando zeros à esquerda; colunas de data no formato `AAAAMMDD` viram data (valores inválidos interrompem a conversão em vez de virarem nulo); valores monetários com casas decimais ficam como decimal exato; registros marcados como excluídos no DBF são descartados; arquivos DBC sem nenhuma linha passam pela mesma limpeza dos demais (desde a 0.25.2; até a 0.25.1 saíam sem a limpeza).
- **Esquema de referência:** `sia-abo.schema.json`, gerado por conversão local de amostras. Tipos listados com mais de um valor variam entre partições.

## Cuidados de uso

- (i) é o conjunto "vivo" de seguimento pós-bariátrico, com a mesma lógica de APAC por competência do `sia-ab`; (ii) trate `AB_*` e `AP_*` vazios (`''`) como `null` — muitos campos só são preenchidos em determinadas APAC; (iii) os indicadores `AP_COMORB`, `AP_MEDICAM`, `AP_POLIVIT`, `AP_ATV_FIS`, `AP_REG_PES`, `AP_ADESAO` são códigos de domínio (consulte o Informe Técnico antes de interpretá-los como booleanos); (iv) para contar pacientes use `AP_CNSPCN` (codificado) e não a quantidade de linhas. (texto da versão anterior desta página; não reconferido nesta revisão.)
- **Colunas que não existem em todo o período:** 1 colunas aparecem só em parte das amostras (a coluna `Período` do dicionário dá o intervalo amostrado); consultas sobre vários períodos devem tolerar colunas ausentes (ex.: `pl.scan_parquet(..., missing_columns="insert")` ou `diagonal_relaxed`). Evidência: conversão local de amostras em 2026-11-16, `datasus-fetcher` 0.19.0.
- **Dado pessoal:** as colunas listadas em `dados_pessoais` no cabeçalho são o inventário por nome de coluna; atributos demográficos e territoriais (sexo, raça/cor, idade, município de residência) não entram na lista, mas combinados podem identificar uma pessoa.

## Exemplos

### Consulta sobre o lake (polars)

Quantas linhas há por período e por UF do arquivo de origem? (confere a cobertura do lake antes de qualquer análise)

```python
from pathlib import Path

import polars as pl

arquivos = sorted(Path("lake/datasus/sia-abo").glob("**/*.parquet"))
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
datasus-fetcher list sia-abo

# baixa um recorte, com a documentação oficial e as tabelas auxiliares (`--dry-run` só lista)
datasus-fetcher sync sia-abo -o ./data --start 2024-01 --end 2024-12 --regions sp rj --docs --aux

# converte o que foi baixado para o lake (Parquet particionado)
datasus-fetcher convert -i ./data -o ./lake --dataset sia-abo
```

## Referências

- **Servidor FTP do DATASUS**: `ftp://ftp.datasus.gov.br/dissemin/publicos/SIASUS/200801_/`
- **Portal de Transferência de Arquivos do DATASUS**: https://datasus.saude.gov.br/transferencia-de-arquivos/
- **TabNet DATASUS**: https://datasus.saude.gov.br/informacoes-de-saude-tabnet/
- **Informe Técnico SIASUS (jul/2019)**: `ftp://ftp.datasus.gov.br/dissemin/publicos/SIASUS/200801_/Doc/Informe_Tecnico_SIASUS_2019_07.pdf`
- **SIGTAP — Tabela de Procedimentos, Medicamentos e OPM do SUS**: http://sigtap.datasus.gov.br/
- **Manual Técnico Operacional do SIA/SUS (SAES/MS)** — disponíveis na Biblioteca Virtual em Saúde do Ministério da Saúde: https://bvsms.saude.gov.br/
- **PCDaS/Fiocruz** (Plataforma de Ciência de Dados aplicada à Saúde), que disponibiliza o SIA/SUS para pesquisa: https://pcdas.icict.fiocruz.br/
