---
dataset:
  id: sih-rj
  fonte: datasus
  titulo: RJ - AIH Rejeitadas
  resumo: 'RJ - AIH Rejeitadas do DATASUS: uma AIH rejeitada no processamento, em
    uma competência.'
  orgao: Ministério da Saúde — Secretaria de Atenção Especializada à Saúde (SAES)
    e DATASUS
  pagina_oficial: ftp://ftp.datasus.gov.br/dissemin/publicos/SIHSUS/
  licenca: 'Sem licença declarada; dados públicos pela Lei 12.527/2011 (LAI) e Decreto
    8.777/2016 (declaração do próprio fetcher, `FetcherInfo.licenca`); os informes
    técnicos do DATASUS citam o art. 8º da LAI (transparência ativa): https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2011/lei/l12527.htm'
  periodicidade: mensal (um arquivo por UF e competência)
  cobertura:
    inicio: 2008-01
    fim: em-curso
  unidade: uma AIH rejeitada no processamento, em uma competência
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
    colunas: 95
  unidades_de_medida:
    dias_uti_mes_inicial: dias
    dias_uti_mes_anterior: dias
    dias_uti_mes_alta: dias
    dias_uti_mes_total: dias
    dias_uti_intermediaria_inicial: dias
    dias_uti_intermediaria_anterior: dias
    dias_uti_intermediaria_alta: dias
    dias_uti_intermediaria_total: dias
    dias_acompanhante: dias
    quantidade_diarias: dias
    valor_servicos_hospitalares: R$
    valor_servicos_profissionais: R$
    valor_sadt: R$
    valor_recem_nascido: R$
    valor_acompanhante: R$
    valor_ortese_protese: R$
    valor_sangue: R$
    valor_sadt_sem_rateio: R$
    valor_transplante: R$
    valor_obstetricia_sangue: R$
    valor_pediatria_primeiro_acompanhante: R$
    valor_total: R$
    valor_uti: R$
    dias_permanencia: dias
  dados_pessoais:
  - coluna: cep
    categoria: CEP
  - coluna: nasc
    categoria: data de nascimento
  - coluna: cpf_aut
    categoria: CPF
  - coluna: gestor_cpf
    categoria: CPF
  eras: []
  revisado_em: '2026-11-16'
  versao_fetcher: 0.19.0
---

# RJ - AIH Rejeitadas (`sih-rj`)

## Resumo

`sih-rj` contém as **AIH Rejeitadas** no processamento do SIH/SUS: cada linha é uma Autorização de Internação Hospitalar apresentada pelo hospital que **não foi aprovada** para pagamento na competência, com o mesmo leiaute do arquivo RD acrescido de campos de situação e bloqueio. Permite auditar glosas, qualidade do faturamento e o volume de internações não pagas.

## Ficha técnica

<!-- gerado:ficha -->

## Origem e coleta

- **Arquivos preliminares:** Não
- **Documentação oficial no FTP:** `/dissemin/publicos/SIHSUS/200801_/Doc`
- **Tabelas auxiliares no FTP:** `/dissemin/publicos/SIHSUS/200801_/Auxiliar`

### Diretórios e Padrões de Arquivos (`meta.py`)

| Diretório FTP (`dir`) | Prefixo (`filename_prefix`) | Padrão (`filename_pattern`) | Extensão | Preliminar |
|---|---|---|---|---|
| `/dissemin/publicos/SIHSUS/200801_/Dados` | `RJ` | UF (2 letras minúsculas/maiúsculas, inclui `br`) + AA (ano, 2 dígitos) + MM (mês, `01`–`12`) | `dbc` | Não |

### Nomenclatura e Armazenamento Local

- **No servidor FTP (`ftp.datasus.gov.br`)**: `RJSP2401.dbc` — `RJ` (AIH Rejeitada) + `SP` (UF) + `24` (ano 2024) + `01` (mês de competência). Disponível apenas no diretório `200801_`.
- **No armazenamento local do `datasus-fetcher`**: `data/sih-rj/<AAAAMM>/sih-rj_<AAAAMM>-<uf>@<AAAAMMDD>.dbc`, por exemplo `data/sih-rj/202401/sih-rj_202401-sp@20261016.dbc` (o sufixo `@AAAAMMDD` é a data do arquivo no FTP; arquivos preliminares levam `-preliminar` no nome do dataset).
- **Documentação e Tabelas Auxiliares associadas**: `Doc/IT_SIHSUS_1603.pdf` (Informe Técnico do SIHSUS, 57 KB, 2016) é o dicionário oficial de variáveis; `Auxiliar/TAB_SIH.zip` (~6,1 MB, tabelas e conversores `.cnv`/`.def` atuais) e as versões históricas `TAB_SIH_199201-199712.zip`, `TAB_SIH_199801-200307.zip` e `TAB_SIH_200308-200712.zip` trazem as tabelas de procedimentos, CID e códigos usadas em cada fase.

## Conteúdo

O Sistema de Informações Hospitalares do SUS (SIH/SUS) é gerido pelo Ministério da Saúde — Secretaria de Atenção Especializada à Saúde (SAES), com processamento e disseminação a cargo do DATASUS — e tem como finalidade operacionalizar o pagamento das internações realizadas em hospitais públicos e privados conveniados ao SUS. Por ser um sistema de faturamento, cobre apenas a assistência financiada pelo SUS (não inclui saúde suplementar nem internações particulares) e é a principal fonte nacional para estudar morbidade hospitalar, perfil assistencial e gasto hospitalar.

O evento gerador é a **apresentação de uma AIH que falha nas críticas do processamento** (inconsistência cadastral, procedimento incompatível com CID/sexo/idade, teto financeiro, duplicidade, entre outras). A unidade de análise é a **AIH rejeitada por competência**. Cada hospital preenche a Autorização de Internação Hospitalar (AIH) e a remete mensalmente ao gestor municipal/estadual, que a valida e a envia ao DATASUS para processamento na competência (`ANO_CMPT`/`MES_CMPT`). O processamento classifica cada AIH como aprovada (arquivo RD), rejeitada (RJ/ER) e detalha os atos profissionais (SP). O motivo detalhado da rejeição não está no RJ: ele é registrado, por AIH, no arquivo `sih-er` (campo `CO_ERRO`), que pode ser ligado ao RJ por `N_AIH`/`AIH`, `CNES` e competência.

O RJ existe no FTP somente a partir de 2008-01, na estrutura do SIH com Tabela Unificada (SIGTAP); não há RJ para o período 1992–2007. As colunas de valores e diagnóstico seguem o RD, porém sem os diagnósticos secundários adicionais (`DIAGSEC1–9`) e sem os campos de repasse (`VAL_SH_FED`…), e com três campos extras de situação (`ST_SITUAC`, `ST_BLOQ`, `ST_MOT_BLO`). Uma AIH rejeitada pode ser corrigida e reapresentada, voltando como aprovada (RD) em competência posterior.

Aplicações: taxa de rejeição/glosa por hospital, município e gestor (RJ ÷ (RD + RJ)); valor financeiro retido (`VAL_TOT` das AIH rejeitadas); identificação de hospitais com maior inconsistência de faturamento; análise de causas de rejeição quando combinado com `sih-er`; auditoria e controle e avaliação de contratos; e estimativa de subnotificação de internações quando se compara a produção apresentada com a aprovada.

### Cobertura observada

- Índice do FTP (2026-10): 5913 arquivos, de 2008-01 a 2026-09, 27 UF(s) com arquivos, última atualização em 2026-11-10.
- Conversão local de amostras (5 arquivo(s) Parquet, de 2008-04 a 2026-03), feita em 2026-11-16 com o `datasus-fetcher` 0.19.0: serve de base ao esquema de referência. Períodos fora das amostras podem ter colunas que não aparecem aqui.

### Variáveis de uso mais frequente (resumo da versão anterior desta página)

91 colunas no arquivo de 2024-01 (`RJAC2401.dbc`); o leiaute coincide com o do RD, exceto pelas colunas de situação/bloqueio.

| Coluna (DBF) | Tipo / Formato | Descrição |
|---|---|---|
| `UF_ZI` | String (6) | Código do gestor/UF de gestão do estabelecimento. |
| `ANO_CMPT / MES_CMPT` | String | Competência de processamento em que a AIH foi rejeitada. |
| `N_AIH` | String (13) | Número da AIH rejeitada (chave de ligação com `sih-er`). |
| `CNES` | String (7) | Estabelecimento que apresentou a AIH. |
| `MUNIC_RES / MUNIC_MOV` | String (6) | Município de residência do paciente e do estabelecimento. |
| `NASC / IDADE / COD_IDADE / SEXO` | String / Int / String / Int | Dados demográficos do paciente informados na AIH. |
| `DT_INTER / DT_SAIDA` | `pl.Date` | Datas de internação e saída informadas. |
| `PROC_SOLIC / PROC_REA` | String (10) | Procedimento SIGTAP solicitado e realizado. |
| `DIAG_PRINC / DIAG_SECUN` | String (CID-10) | Diagnósticos informados. |
| `VAL_SH / VAL_SP / VAL_TOT` | Float | Valores calculados da AIH que **não foram pagos** (R$). |
| `COBRANCA` | String | Motivo de saída/cobrança informado na AIH. |
| `ST_SITUAC` | String | Situação da AIH no processamento (códigos do Informe Técnico do SIHSUS). |
| `ST_BLOQ / ST_MOT_BLO` | String | Indicador e motivo de bloqueio da AIH. |
| `SEQUENCIA / REMESSA` | Inteiro / String | Sequência do registro e nome da remessa (`HE<gestor>…<AAAAMM>.DTS`) enviada pelo gestor; útil para rastrear o lote de origem. |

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
| `codigo_uf_gestao` | `UF_ZI` | texto | Município Gestor. | — | — |
| `ano` | `ANO_CMPT` | inteiro | Ano de competência de processamento da AIH rejeitada; coincide com a partição ano e não é gravado dentro do arquivo quando igual a ela. | — | — |
| `mes` | `MES_CMPT` | inteiro | Mês de competência de processamento (1 a 12); coincide com a partição mes e não é gravado dentro do arquivo quando igual a ela. | — | — |
| `especialidade` | `ESPEC` | texto | Especialidade do Leito. | — | — |
| `cnpj_hospital` | `CGC_HOSP` | texto | CNPJ do Estabelecimento. | — | — |
| `numero_aih` | `N_AIH` | texto | Número da AIH. | — | — |
| `codigo_identificacao_aih` | `IDENT` | texto | Identificação do tipo da AIH. | — | — |
| `cep` | `CEP` | texto | CEP do paciente. | — | — |
| `codigo_municipio_residencia` | `MUNIC_RES` | texto | Município de Residência do Paciente. | — | — |
| `data_nascimento` | `NASC` | data | Data de nascimento do paciente (aaaammdd). | — | — |
| `sexo` | `SEXO` | texto | Sexo do paciente. | — | — |
| `dias_uti_mes_inicial` | `UTI_MES_IN` | inteiro | Zerado. | dias | — |
| `dias_uti_mes_anterior` | `UTI_MES_AN` | inteiro | Zerado. | dias | — |
| `dias_uti_mes_alta` | `UTI_MES_AL` | inteiro | Zerado. | dias | — |
| `dias_uti_mes_total` | `UTI_MES_TO` | inteiro | Quantidade de dias de UTI no mês. | dias | — |
| `codigo_marca_uti` | `MARCA_UTI` | texto | Indica qual o tipo de UTI utilizada pelo paciente. | — | — |
| `dias_uti_intermediaria_inicial` | `UTI_INT_IN` | inteiro | Zerado. | dias | — |
| `dias_uti_intermediaria_anterior` | `UTI_INT_AN` | inteiro | Zerado. | dias | — |
| `dias_uti_intermediaria_alta` | `UTI_INT_AL` | inteiro | Zerado. | dias | — |
| `dias_uti_intermediaria_total` | `UTI_INT_TO` | inteiro | Quantidade de diárias em unidade intermediaria. | dias | — |
| `dias_acompanhante` | `DIAR_ACOM` | inteiro | Quantidade de diárias de acompanhante. | dias | — |
| `quantidade_diarias` | `QT_DIARIAS` | inteiro | Quantidade de diárias. | dias | — |
| `codigo_procedimento_solicitado` | `PROC_SOLIC` | texto | Procedimento solicitado. | — | — |
| `codigo_procedimento_realizado` | `PROC_REA` | texto | Procedimento realizado. | — | — |
| `valor_servicos_hospitalares` | `VAL_SH` | decimal | Valor de serviços hospitalares. | R$ | — |
| `valor_servicos_profissionais` | `VAL_SP` | decimal | Valor de serviços profissionais. | R$ | — |
| `valor_sadt` | `VAL_SADT` | decimal | Zerado. | R$ | — |
| `valor_recem_nascido` | `VAL_RN` | decimal | Zerado. | R$ | — |
| `valor_acompanhante` | `VAL_ACOMP` | decimal | Zerado. | R$ | — |
| `valor_ortese_protese` | `VAL_ORTP` | decimal | Zerado. | R$ | — |
| `valor_sangue` | `VAL_SANGUE` | decimal | Zerado. | R$ | — |
| `valor_sadt_sem_rateio` | `VAL_SADTSR` | decimal | Zerado. | R$ | — |
| `valor_transplante` | `VAL_TRANSP` | decimal | Zerado. | R$ | — |
| `valor_obstetricia_sangue` | `VAL_OBSANG` | decimal | Zerado. | R$ | — |
| `valor_pediatria_primeiro_acompanhante` | `VAL_PED1AC` | decimal | Zerado. | R$ | — |
| `valor_total` | `VAL_TOT` | decimal | Valor total da AIH. | R$ | — |
| `valor_uti` | `VAL_UTI` | decimal | Valor de UTI. | R$ | — |
| `valor_us_total` | `US_TOT` | decimal | Valor total, em dólar. | — | — |
| `data_internacao` | `DT_INTER` | data | Data de internação (AAAAMMDD, convertida para data); o informe técnico a grafa `DI_INTER`. | — | — |
| `data_saida` | `DT_SAIDA` | data | Data de saída, no formato aaaammdd. | — | — |
| `cid_diagnostico_principal` | `DIAG_PRINC` | texto | Código do diagnóstico principal (CID10). | — | — |
| `cid_diagnostico_secundario` | `DIAG_SECUN` | texto | Código do diagnostico secundário (CID10). Preenchido com zeros a partir de 201501. | — | — |
| `codigo_cobranca` | `COBRANCA` | texto | Motivo de Saída/Permanência. | — | — |
| `codigo_natureza` | `NATUREZA` | texto | Natureza jurídica do hospital (com conteúdo até maio/12). Era utilizada a classificação de Regime e Natureza. | — | — |
| `codigo_gestao` | `GESTAO` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `rubrica` | `RUBRICA` | inteiro | Zerado. | — | — |
| `indicador_vdrl` | `IND_VDRL` | texto | Indica exame VDRL. | — | — |
| `codigo_municipio_movimento` | `MUNIC_MOV` | texto | Município do Estabelecimento. | — | — |
| `codigo_unidade_idade` | `COD_IDADE` | texto | Unidade de medida da idade. | — | — |
| `idade_valor` | `IDADE` | inteiro | Valor do campo IDADE, na unidade de `codigo_unidade_idade` (com a unidade 5, 100 anos ou mais, é o que passa de 100: 15 são 115 anos). Original; `idade_quantidade` traz o valor já somado. | — | — |
| `idade_unidade` | `IDADE_UNIDADE` | texto | Unidade da idade (`minutos`, `horas`, `dias`, `meses` ou `anos`), derivada de `COD_IDADE` e `IDADE`; nula se a idade é ignorada ou impossível. | — | — |
| `idade_quantidade` | `IDADE_QUANTIDADE` | inteiro | Quantidade da idade na unidade de `idade_unidade`, derivada de `COD_IDADE` e `IDADE` (100 anos ou mais já somado: unidade 5 e IDADE 5 dão 105). Nula se a idade é ignorada ou impossível. | — | — |
| `idade_anos` | `IDADE_ANOS` | inteiro | Anos completos, derivados de `COD_IDADE` e `IDADE`: a quantidade quando a unidade é `anos`, 0 para unidades menores. Nulo se a idade é ignorada ou impossível. | anos | — |
| `dias_permanencia` | `DIAS_PERM` | inteiro | Dias de Permanência. | dias | — |
| `obito` | `MORTE` | lógico | Indica Óbito. | — | — |
| `codigo_nacionalidade` | `NACIONAL` | texto | Código da nacionalidade do paciente. | — | — |
| `numero_processo` | `NUM_PROC` | texto | Zerado. | — | — |
| `codigo_carater_internacao` | `CAR_INT` | texto | Caráter da internação. | — | — |
| `total_pontos_sp` | `TOT_PT_SP` | inteiro | Zerado. | — | — |
| `cpf_auditor` | `CPF_AUT` | texto | Zerado. | — | — |
| `indicador_homonimo` | `HOMONIMO` | texto | Indicador se o paciente da AIH é homônimo do paciente de outra AIH. | — | — |
| `quantidade_filhos` | `NUM_FILHOS` | inteiro | Número de filhos do paciente. | — | — |
| `codigo_instrucao` | `INSTRU` | texto | Grau de instrução do paciente. | — | — |
| `cid_notificacao` | `CID_NOTIF` | texto | CID de Notificação. | — | — |
| `codigo_contraceptivo_1` | `CONTRACEP1` | texto | Tipo de contraceptivo utilizado. | — | — |
| `codigo_contraceptivo_2` | `CONTRACEP2` | texto | Segundo tipo de contraceptivo utilizado. | — | — |
| `indicador_gestacao_risco` | `GESTRISCO` | texto | Indicador se é gestante de risco. | — | — |
| `numero_inscricao_pre_natal` | `INSC_PN` | texto | Número da gestante no pré-natal. | — | — |
| `sequencial_aih5` | `SEQ_AIH5` | texto | Sequencial de longa permanência (AIH tipo 5). | — | — |
| `codigo_cbo` | `CBOR` | texto | Ocupação do paciente, segundo a Classificação Brasileira de Ocupações – CBO. | — | — |
| `codigo_cnae` | `CNAER` | texto | Código de acidente de trabalho. | — | — |
| `codigo_vinculo_previdenciario` | `VINCPREV` | texto | Vínculo com a Previdência. | — | — |
| `codigo_gestor` | `GESTOR_COD` | texto | Motivo de autorização da AIH pelo Gestor. | — | — |
| `tipo_gestor` | `GESTOR_TP` | texto | Tipo de gestor. | — | — |
| `cpf_gestor` | `GESTOR_CPF` | texto | Número do CPF do Gestor. | — | — |
| `data_autorizacao_gestor` | `GESTOR_DT` | data | Data da autorização dada pelo Gestor (AAAAMMDD; em parte dos arquivos de 2004, DDMMAAAA). | — | — |
| `codigo_cnes` | `CNES` | texto | Código CNES do hospital. | — | — |
| `cnpj_mantenedora` | `CNPJ_MANT` | texto | CNPJ da mantenedora. | — | — |
| `indicador_infeccao_hospitalar` | `INFEHOSP` | texto | Status de infecção hospitalar. | — | — |
| `cid_associado` | `CID_ASSO` | texto | CID causa. | — | — |
| `cid_obito` | `CID_MORTE` | texto | CID da morte. | — | — |
| `codigo_complexidade` | `COMPLEX` | texto | Complexidade. | — | — |
| `codigo_financiamento` | `FINANC` | texto | Tipo de financiamento. | — | — |
| `codigo_tipo_faec` | `FAEC_TP` | texto | Subtipo de financiamento FAEC. | — | — |
| `codigo_regra_contratual` | `REGCT` | texto | Regra contratual. | — | — |
| `codigo_raca_cor` | `RACA_COR` | texto | Raça/Cor do paciente. | — | — |
| `codigo_etnia` | `ETNIA` | texto | Etnia do paciente, se raça cor for indígena. | — | — |
| `codigo_situacao_aih` | `ST_SITUAC` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `codigo_bloqueio_aih` | `ST_BLOQ` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `codigo_motivo_bloqueio_aih` | `ST_MOT_BLO` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `sequencia` | `SEQUENCIA` | inteiro | Sequencial da AIH na remessa. | — | — |
| `remessa` | `REMESSA` | texto | Número da remessa. | — | — |
| `codigo_natureza_juridica` | `NAT_JUR` | texto | Natureza jurídica do Estabelecimento, conforme a Comissão Nacional de Classificação - CONCLA. | — | — |
| `codigo_fonte_orcamentaria` | `FONTE_ORC` | texto | Fonte orçamentária do pagamento (campo presente só nas partições mais recentes) (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `sigla_uf_arquivo` | `sigla_uf_arquivo` | texto | UF do arquivo de origem no FTP (sigla em minúsculas, ou br para arquivos nacionais), gravada pelo conversor. | — | — |

## No lake

- **Dataset no lake:** `datasus/sih-rj`, particionado por `ano`, `mes` (diretórios `chave=valor`). A UF do arquivo de origem vai na coluna `sigla_uf_arquivo` (as linhas do período saem ordenadas por ela) e o nome do arquivo bruto, na coluna `_origem`; os arquivos de uma mesma partição compartilham um Parquet.
- **Chave:** sem chave natural declarada. Nenhuma combinação de colunas foi conferida como única nas amostras; para tirar duplicatas, defina a chave por consulta (ver Cuidados de uso).
- **Tipos nas amostras** (número de colunas): data: 3, decimal: 14, inteiro: 16, lógico: 1, texto: 56.
- **Transformações do conversor** (`datasus-fetcher` 0.19.0, `wrangle_datasus` e `LakeConverter`): nomes de coluna em minúsculas; textos aparados (espaços das pontas saem); valores de preenchimento (texto vazio, `NA`, `null`, `None` e códigos como `999999` e `00000000`, conforme a lista `SENTINEL_NULLS` do pacote) viram nulo; colunas de código (CID, CNES, município, procedimento, CEP, número de AIH e semelhantes) ficam como texto, preservando zeros à esquerda; colunas de data no formato `AAAAMMDD` viram data (valores inválidos interrompem a conversão em vez de virarem nulo); valores monetários com casas decimais ficam como decimal exato; registros marcados como excluídos no DBF são descartados; arquivos DBC sem nenhuma linha passam pela mesma limpeza dos demais (desde a 0.25.2; até a 0.25.1 saíam sem a limpeza).
- **Esquema de referência:** `sih-rj.schema.json`, gerado por conversão local de amostras. Tipos listados com mais de um valor variam entre partições.

## Cuidados de uso

<!-- gerado:epocas -->
- **Rótulo por época:** nestas colunas o código muda de sentido com o tempo, e a tabela de cada período está em [`dominio-epocas`](dominio-epocas.md). Fora dos períodos abaixo a linha fica sem rótulo, de propósito.
  - `codigo_cobranca`: 2008 a 2010 (`dominio-sih/quantilica_saidaperm`); de 2011 em diante (`dominio-comum/saidaperm`).
<!-- /gerado:epocas -->
- **Motivo de saída de 2008 a 2010 (`codigo_cobranca`):** os códigos `24` e `25` ficam sem rótulo, como em `sih-rd`: nesses anos os sentidos se misturam, o antigo, de permanência, e o de doação de órgãos da tabela atual. Os demais saem por `dominio-sih/quantilica_saidaperm`, que é nossa.
- **Partos com o código `14` ("Alta a pedido"):** um hospital do RJ tem 2.395 partos lançados assim em 2011. O rótulo é o da tabela oficial, mas não leia essas linhas como alta a pedido.
- (i) o RJ **não** contém o motivo da rejeição — junte com `sih-er` pelo número da AIH, CNES e competência; (ii) a mesma AIH pode ser rejeitada em mais de uma competência e depois aprovada, então deduplique antes de calcular taxas; (iii) os valores representam o que o hospital apresentou e **não foi pago**, não despesa do SUS; (iv) `ST_SITUAC`/`ST_BLOQ`/`ST_MOT_BLO` seguem tabelas de domínio do SIHSUS presentes em `TAB_SIH.zip`. (texto da versão anterior desta página; não reconferido nesta revisão.)
- **Colunas que não existem em todo o período:** 2 colunas aparecem só em parte das amostras (a coluna `Período` do dicionário dá o intervalo amostrado); consultas sobre vários períodos devem tolerar colunas ausentes (ex.: `pl.scan_parquet(..., missing_columns="insert")` ou `diagonal_relaxed`). Evidência: conversão local de amostras em 2026-11-16, `datasus-fetcher` 0.19.0.
- **Dado pessoal:** as colunas listadas em `dados_pessoais` no cabeçalho são o inventário por nome de coluna; atributos demográficos e territoriais (sexo, raça/cor, idade, município de residência) não entram na lista, mas combinados podem identificar uma pessoa.

## Exemplos

### Consulta sobre o lake (polars)

Quantas linhas há por período e por UF do arquivo de origem? (confere a cobertura do lake antes de qualquer análise)

```python
from pathlib import Path

import polars as pl

arquivos = sorted(Path("lake/datasus/sih-rj").glob("**/*.parquet"))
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
datasus-fetcher list sih-rj

# baixa um recorte, com a documentação oficial e as tabelas auxiliares (`--dry-run` só lista)
datasus-fetcher sync sih-rj -o ./data --start 2024-01 --end 2024-12 --regions sp rj --docs --aux

# converte o que foi baixado para o lake (Parquet particionado)
datasus-fetcher convert -i ./data -o ./lake --dataset sih-rj
```

## Referências

- **Servidor FTP do DATASUS**: `ftp://ftp.datasus.gov.br/dissemin/publicos/SIHSUS/200801_/`
- **Portal de Transferência de Arquivos do DATASUS**: https://datasus.saude.gov.br/transferencia-de-arquivos/
- **TabNet DATASUS**: https://datasus.saude.gov.br/informacoes-de-saude-tabnet/
- **Informe Técnico SIHSUS**: `ftp://ftp.datasus.gov.br/dissemin/publicos/SIHSUS/200801_/Doc/IT_SIHSUS_1603.pdf`
- **Manual Técnico Operacional do SIH/SUS (SAES/MS)** — disponíveis na Biblioteca Virtual em Saúde do Ministério da Saúde: https://bvsms.saude.gov.br/
- **SIGTAP — Tabela de Procedimentos, Medicamentos e OPM do SUS**: http://sigtap.datasus.gov.br/
- **PCDaS/Fiocruz** (SIH/SUS para pesquisa): https://pcdas.icict.fiocruz.br/
