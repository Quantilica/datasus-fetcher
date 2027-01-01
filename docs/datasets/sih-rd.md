---
dataset:
  id: sih-rd
  fonte: datasus
  titulo: RD - AIH Reduzida
  resumo: 'RD - AIH Reduzida do DATASUS: uma AIH (Autorização de Internação Hospitalar)
    aprovada, em uma competência de processamento.'
  orgao: Ministério da Saúde — Secretaria de Atenção Especializada à Saúde (SAES)
    e DATASUS
  pagina_oficial: ftp://ftp.datasus.gov.br/dissemin/publicos/SIHSUS/
  licenca: 'Sem licença declarada; dados públicos pela Lei 12.527/2011 (LAI) e Decreto
    8.777/2016 (declaração do próprio fetcher, `FetcherInfo.licenca`); os informes
    técnicos do DATASUS citam o art. 8º da LAI (transparência ativa): https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2011/lei/l12527.htm'
  periodicidade: mensal (um arquivo por UF e competência)
  cobertura:
    inicio: 1992-01
    fim: em-curso
  unidade: uma AIH (Autorização de Internação Hospitalar) aprovada, em uma competência
    de processamento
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
    colunas: 132
  unidades_de_medida:
    dias_uti_total_legado: dias
    valor_servicos_hospitalares: R$
    valor_servicos_profissionais: R$
    valor_sadt: R$
    valor_ortese_protese: R$
    valor_sangue: R$
    valor_total: R$
    dias_permanencia: dias
    dias_uti_mes_inicial: dias
    dias_uti_mes_anterior: dias
    dias_uti_mes_alta: dias
    dias_uti_mes_total: dias
    dias_uti_intermediaria_inicial: dias
    dias_uti_intermediaria_anterior: dias
    dias_uti_intermediaria_alta: dias
    dias_uti_intermediaria_total: dias
    valor_recem_nascido: R$
    valor_sadt_sem_rateio: R$
    valor_transplante: R$
    valor_obstetricia_sangue: R$
    valor_pediatria_primeiro_acompanhante: R$
    valor_uti: R$
    dias_acompanhante: dias
    quantidade_diarias: dias
    valor_acompanhante: R$
    valor_servicos_hospitalares_federal: R$
    valor_servicos_profissionais_federal: R$
    valor_servicos_hospitalares_gestor: R$
    valor_servicos_profissionais_gestor: R$
    valor_uci: R$
    valor_sangue_legado: R$
  dados_pessoais:
  - coluna: nasc
    categoria: data de nascimento
  - coluna: cep
    categoria: CEP
  - coluna: cpf_aut
    categoria: CPF
  - coluna: gestor_cpf
    categoria: CPF
  eras:
  - desde: 1998-01
    mudanca: a CID-10 passa a ser usada no SIH (informação da documentação do DATASUS;
      antes, CID-9)
  - desde: 2008-01
    mudanca: 'Tabela Unificada de Procedimentos (SIGTAP): códigos de 10 dígitos e
      novo diretório/leiaute (`200801_`)'
  - desde: 2015-01
    mudanca: '`DIAG_SECUN` passa a vir preenchido com zeros, conforme o informe técnico'
  revisado_em: '2026-11-16'
  versao_fetcher: 0.19.0
---

# RD - AIH Reduzida (`sih-rd`)

## Resumo

`sih-rd` reúne as **AIH Reduzidas**: o arquivo principal do Sistema de Informações Hospitalares do SUS (SIH/SUS), em que cada linha é uma Autorização de Internação Hospitalar **aprovada e paga** em uma competência de processamento, com dados do paciente, do estabelecimento, do diagnóstico, do procedimento realizado, da permanência e dos valores faturados. É a base mais usada no Brasil para estudar internações financiadas pelo SUS.

## Ficha técnica

<!-- gerado:ficha -->

## Origem e coleta

- **Arquivos preliminares:** Não
- **Documentação oficial no FTP:** `/dissemin/publicos/SIHSUS/200801_/Doc`
- **Tabelas auxiliares no FTP:** `/dissemin/publicos/SIHSUS/200801_/Auxiliar`

### Diretórios e Padrões de Arquivos (`meta.py`)

| Diretório FTP (`dir`) | Prefixo (`filename_prefix`) | Padrão (`filename_pattern`) | Extensão | Preliminar |
|---|---|---|---|---|
| `/dissemin/publicos/SIHSUS/199201_200712/Dados` | `RD` | UF (2 letras minúsculas/maiúsculas, inclui `br`) + AA (ano, 2 dígitos) + MM (mês, `01`–`12`) | `dbc` | Não |
| `/dissemin/publicos/SIHSUS/200801_/Dados` | `RD` | UF (2 letras minúsculas/maiúsculas, inclui `br`) + AA (ano, 2 dígitos) + MM (mês, `01`–`12`) | `dbc` | Não |

### Nomenclatura e Armazenamento Local

- **No servidor FTP (`ftp.datasus.gov.br`)**: `RDSP2401.dbc` — `RD` (AIH Reduzida) + `SP` (UF de gestão/internação: São Paulo) + `24` (ano 2024) + `01` (mês de competência janeiro). Arquivos de 1992–2007 seguem o mesmo padrão, p.ex. `RDAC9201.dbc`.
- **No armazenamento local do `datasus-fetcher`**: `data/sih-rd/<AAAAMM>/sih-rd_<AAAAMM>-<uf>@<AAAAMMDD>.dbc`, por exemplo `data/sih-rd/202401/sih-rd_202401-sp@20261016.dbc` (o sufixo `@AAAAMMDD` é a data do arquivo no FTP; arquivos preliminares levam `-preliminar` no nome do dataset).
- **Documentação e Tabelas Auxiliares associadas**: `Doc/IT_SIHSUS_1603.pdf` (Informe Técnico do SIHSUS, 57 KB, 2016) é o dicionário oficial de variáveis; `Auxiliar/TAB_SIH.zip` (~6,1 MB, tabelas e conversores `.cnv`/`.def` atuais) e as versões históricas `TAB_SIH_199201-199712.zip`, `TAB_SIH_199801-200307.zip` e `TAB_SIH_200308-200712.zip` trazem as tabelas de procedimentos, CID e códigos usadas em cada fase.

## Conteúdo

O Sistema de Informações Hospitalares do SUS (SIH/SUS) é gerido pelo Ministério da Saúde — Secretaria de Atenção Especializada à Saúde (SAES), com processamento e disseminação a cargo do DATASUS — e tem como finalidade operacionalizar o pagamento das internações realizadas em hospitais públicos e privados conveniados ao SUS. Por ser um sistema de faturamento, cobre apenas a assistência financiada pelo SUS (não inclui saúde suplementar nem internações particulares) e é a principal fonte nacional para estudar morbidade hospitalar, perfil assistencial e gasto hospitalar.

O evento gerador é a **internação hospitalar** formalizada pela Autorização de Internação Hospitalar (AIH). A unidade de análise do RD é a **AIH aprovada** (e não o paciente: o SIH não possui identificador único de pessoa, de modo que reinternações do mesmo indivíduo aparecem como AIH distintas). Cada hospital preenche a Autorização de Internação Hospitalar (AIH) e a remete mensalmente ao gestor municipal/estadual, que a valida e a envia ao DATASUS para processamento na competência (`ANO_CMPT`/`MES_CMPT`). O processamento classifica cada AIH como aprovada (arquivo RD), rejeitada (RJ/ER) e detalha os atos profissionais (SP). O campo `IDENT` distingue a AIH normal (tipo 1) da AIH de continuação/longa permanência (tipo 5), que reaparece em competências sucessivas com o mesmo paciente e deve ser tratada para evitar dupla contagem de internações.

O FTP mantém duas séries contínuas: 1992-01 a 2007-12 (diretório `199201_200712`, antes da Tabela Unificada) e 2008-01 em diante (`200801_`). Marcos relevantes: adoção da CID-10 em substituição à CID-9 (a partir de 1998 no SIH), a implantação da Tabela Unificada de Procedimentos, Medicamentos e OPM do SUS (SIGTAP) a partir de 2008, que alterou os códigos de procedimento (10 dígitos) e o leiaute, e a inclusão de campos de diagnósticos secundários (`DIAGSEC1`–`DIAGSEC9`) e de repasse federal/gestor (`VAL_*_FED`/`VAL_*_GES`) nos leiautes recentes. O mês do arquivo é a **competência de processamento**, não a data da internação: use `DT_INTER`/`DT_SAIDA` para análises temporais clínicas.

Indicadores típicos: taxa de internação por 10.000 habitantes por causa (CID-10 do `DIAG_PRINC`) e por município de residência; internações por condições sensíveis à atenção primária (ICSAP); tempo médio de permanência (`DIAS_PERM`); letalidade hospitalar (`MORTE`); taxa de ocupação de UTI (`UTI_MES_TO`); custo médio por internação e por procedimento (`VAL_TOT`, `VAL_SH`, `VAL_SP`); fluxos de pacientes entre município de residência (`MUNIC_RES`) e de internação (`MUNIC_MOV`); e partos, cesarianas e mortalidade materna/neonatal hospitalar.

### Cobertura observada

- Índice do FTP (2026-10): 11237 arquivos, de 1992-01 a 2026-09, 27 UF(s) com arquivos, última atualização em 2026-11-10.
- Conversão local de amostras (5 arquivo(s) Parquet, de 1992-10 a 2026-08), feita em 2026-11-16 com o `datasus-fetcher` 0.19.0: serve de base ao esquema de referência. Períodos fora das amostras podem ter colunas que não aparecem aqui.

### Eras

- **1998-01**: a CID-10 passa a ser usada no SIH (informação da documentação do DATASUS; antes, CID-9)
- **2008-01**: Tabela Unificada de Procedimentos (SIGTAP): códigos de 10 dígitos e novo diretório/leiaute (`200801_`)
- **2015-01**: `DIAG_SECUN` passa a vir preenchido com zeros, conforme o informe técnico

### Variáveis de uso mais frequente (resumo da versão anterior desta página)

Colunas do leiaute atual (114 campos no arquivo de 2024-01, `RDAC2401.dbc`); o leiaute antes de 2008 é mais enxuto.

| Coluna (DBF) | Tipo / Formato | Descrição |
|---|---|---|
| `UF_ZI` | String (6) | Código IBGE da UF/município de gestão (zona de informação) do estabelecimento; na prática o código do gestor, p.ex. `120000` para o Acre. |
| `ANO_CMPT / MES_CMPT` | String (4 / 2) | Ano e mês da competência de processamento da AIH (não é a data da internação). |
| `N_AIH` | String (13) | Número da AIH; chave do registro dentro da competência. Mantido como texto. |
| `IDENT` | String (1) | Tipo da AIH: `1` normal; `5` continuação/longa permanência. |
| `CNES` | String (7) | Código CNES do estabelecimento de saúde que realizou a internação. |
| `MUNIC_RES / MUNIC_MOV` | String (6) | Município de residência do paciente / município do estabelecimento (movimento), código IBGE de 6 dígitos. |
| `NASC / IDADE / COD_IDADE` | String AAAAMMDD / Int / String | Data de nascimento; idade; unidade da idade (`2` dias, `3` meses, `4` anos, `5` > 100 anos). |
| `SEXO` | Inteiro | Sexo do paciente (`1` masculino, `3` feminino, `0`/`9` ignorado). |
| `RACA_COR / ETNIA` | String | Raça/cor (`01` branca, `02` preta, `03` parda, `04` amarela, `05` indígena, `99` sem informação) e etnia indígena. |
| `DT_INTER / DT_SAIDA` | String AAAAMMDD → `pl.Date` | Datas de internação e de saída (alta, transferência ou óbito). |
| `PROC_SOLIC / PROC_REA` | String (10) | Procedimento SIGTAP solicitado e efetivamente realizado (principal da internação). |
| `DIAG_PRINC / DIAG_SECUN / DIAGSEC1–9` | String (CID-10) | Diagnóstico principal, secundário e diagnósticos secundários adicionais; `CID_NOTIF`, `CID_ASSO` e `CID_MORTE` completam as causas. |
| `DIAS_PERM / QT_DIARIAS` | Inteiro | Dias de permanência e quantidade de diárias. |
| `UTI_MES_TO / UTI_INT_TO / MARCA_UTI` | Inteiro / String | Total de diárias de UTI no mês e na internação; tipo de leito de UTI utilizado. |
| `VAL_SH / VAL_SP / VAL_SADT / VAL_UTI / VAL_TOT` | Float | Valores (R$) de serviços hospitalares, profissionais, SADT, UTI e total da AIH. |
| `MORTE` | Inteiro | Indicador de óbito durante a internação (`1` sim, `0` não). |
| `CAR_INT / COBRANCA` | String | Caráter da internação (`01` eletiva, `02` urgência …) e motivo de saída/cobrança (`11` alta curado, `41` óbito etc.). |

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
| `codigo_ano_competencia` | `ANO_CMPT` | texto | Ano de competência de processamento da AIH, preservado como texto porque os arquivos de 1992 a 1997 trazem dois dígitos ('92' a '97') e os de 1998 em diante trazem quatro dígitos ('1998' a '2026'). | — | — |
| `mes` | `MES_CMPT` | inteiro | Mês de competência de processamento (1 a 12); coincide com a partição mes e não é gravado dentro do arquivo quando igual a ela. | — | — |
| `especialidade` | `ESPEC` | texto | Especialidade do Leito. | — | — |
| `cnpj_hospital` | `CGC_HOSP` | texto | CNPJ do Estabelecimento. | — | — |
| `numero_aih` | `N_AIH` | texto | Número da AIH. | — | — |
| `codigo_identificacao_aih` | `IDENT` | texto | Identificação do tipo da AIH. | — | — |
| `texto_data_nascimento` | `NASC` | texto | Data de nascimento do paciente como veio: AAAAMMDD, ou AAMMDD nos arquivos de 1992 a 1997. Pode ser parcial (dia `00`, comum em 1998) ou só zeros (não informada). A data completa está em `data_nascimento`. | — | — |
| `data_nascimento` | `NASC_DATA` | data | Data de nascimento do paciente, derivada de `texto_data_nascimento`; nula quando o texto é parcial ou não é data. Nos arquivos de 1992 a 1997 (AAMMDD) o ano é 19AA; se o nascimento cair depois da saída, é 18AA quando a idade informada confirma e nulo quando não confirma. | — | — |
| `sexo` | `SEXO` | texto | Sexo do paciente. | — | — |
| `dias_uti_total_legado` | `UTI_TOTAL` | inteiro | Total de dias de UTI (leiaute antigo, anterior à separação por tipo de UTI) (inferido do nome do campo; sem definição na documentação oficial consultada). | dias | — |
| `codigo_procedimento_realizado` | `PROC_REA` | texto | Procedimento realizado. | — | — |
| `valor_servicos_hospitalares` | `VAL_SH` | decimal | Valor de serviços hospitalares. | R$ | — |
| `valor_servicos_profissionais` | `VAL_SP` | decimal | Valor de serviços profissionais. | R$ | — |
| `valor_sadt` | `VAL_SADT` | decimal | Zerado. | R$ | — |
| `valor_ortese_protese` | `VAL_ORTP` | decimal | Zerado. | R$ | — |
| `valor_sangue` | `VAL_SANGUE` | decimal | Zerado. | R$ | — |
| `valor_total` | `VAL_TOT` | decimal | Valor total da AIH. | R$ | — |
| `valor_us_servicos_hospitalares` | `US_SH` | decimal | Valor de serviços hospitalares em dólar (leiaute antigo) (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `valor_us_servicos_profissionais` | `US_SP` | decimal | Valor de serviços profissionais em dólar (leiaute antigo) (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `valor_us_sadt` | `US_SADT` | decimal | Valor de SADT (serviços auxiliares de diagnóstico e terapia) em dólar (leiaute antigo) (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `valor_us_ortese_protese` | `US_ORTP` | decimal | Valor de órteses e próteses em dólar (leiaute antigo) (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `valor_us_sangue` | `US_SANGUE` | decimal | Valor de sangue em dólar (leiaute antigo) (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `valor_us_total` | `US_TOT` | decimal | Valor total, em dólar. | — | — |
| `data_internacao` | `DT_INTER` | data | Data de internação (AAAAMMDD, convertida para data); o informe técnico a grafa `DI_INTER`. | — | — |
| `data_saida` | `DT_SAIDA` | data | Data de saída, no formato aaaammdd. | — | — |
| `cid_diagnostico_principal` | `DIAG_PRINC` | texto | Código do diagnóstico principal (CID10). | — | — |
| `codigo_cobranca` | `COBRANCA` | texto | Motivo de Saída/Permanência. | — | — |
| `codigo_natureza` | `NATUREZA` | texto | Natureza jurídica do hospital (com conteúdo até maio/12). Era utilizada a classificação de Regime e Natureza. | — | — |
| `codigo_municipio_movimento` | `MUNIC_MOV` | texto | Município do Estabelecimento. | — | — |
| `codigo_unidade_idade` | `COD_IDADE` | texto | Unidade de medida da idade. | — | — |
| `idade_valor` | `IDADE` | inteiro | Valor do campo IDADE, na unidade de `codigo_unidade_idade` (com a unidade 5, 100 anos ou mais, é o que passa de 100: 15 são 115 anos). Original; `idade_quantidade` traz o valor já somado. | — | — |
| `idade_unidade` | `IDADE_UNIDADE` | texto | Unidade da idade (`minutos`, `horas`, `dias`, `meses` ou `anos`), derivada de `COD_IDADE` e `IDADE`; nula se a idade é ignorada ou impossível. | — | — |
| `idade_quantidade` | `IDADE_QUANTIDADE` | inteiro | Quantidade da idade na unidade de `idade_unidade`, derivada de `COD_IDADE` e `IDADE` (100 anos ou mais já somado: unidade 5 e IDADE 5 dão 105). Nula se a idade é ignorada ou impossível. | — | — |
| `idade_anos` | `IDADE_ANOS` | inteiro | Anos completos, derivados de `COD_IDADE` e `IDADE`: a quantidade quando a unidade é `anos`, 0 para unidades menores. Nulo se a idade é ignorada ou impossível. | anos | — |
| `dias_permanencia` | `DIAS_PERM` | inteiro | Dias de Permanência. | dias | — |
| `obito` | `MORTE` | lógico | Indica Óbito. | — | — |
| `codigo_arquivo` | `COD_ARQ` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `contador_legado` | `CONT` | inteiro | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `cep` | `CEP` | texto | CEP do paciente. | — | — |
| `codigo_municipio_residencia` | `MUNIC_RES` | texto | Município de Residência do Paciente. | — | — |
| `dias_uti_mes_inicial` | `UTI_MES_IN` | inteiro | Zerado. | dias | — |
| `dias_uti_mes_anterior` | `UTI_MES_AN` | inteiro | Zerado. | dias | — |
| `dias_uti_mes_alta` | `UTI_MES_AL` | inteiro | Zerado. | dias | — |
| `dias_uti_mes_total` | `UTI_MES_TO` | inteiro | Quantidade de dias de UTI no mês. | dias | — |
| `codigo_marca_uti` | `MARCA_UTI` | texto | Indica qual o tipo de UTI utilizada pelo paciente. | — | — |
| `dias_uti_intermediaria_inicial` | `UTI_INT_IN` | inteiro | Zerado. | dias | — |
| `dias_uti_intermediaria_anterior` | `UTI_INT_AN` | inteiro | Zerado. | dias | — |
| `dias_uti_intermediaria_alta` | `UTI_INT_AL` | inteiro | Zerado. | dias | — |
| `dias_uti_intermediaria_total` | `UTI_INT_TO` | inteiro | Quantidade de diárias em unidade intermediaria. | dias | — |
| `valor_recem_nascido` | `VAL_RN` | decimal | Zerado. | R$ | — |
| `valor_sadt_sem_rateio` | `VAL_SADTSR` | decimal | Zerado. | R$ | — |
| `valor_transplante` | `VAL_TRANSP` | decimal | Zerado. | R$ | — |
| `valor_obstetricia_sangue` | `VAL_OBSANG` | decimal | Zerado. | R$ | — |
| `valor_pediatria_primeiro_acompanhante` | `VAL_PED1AC` | decimal | Zerado. | R$ | — |
| `valor_uti` | `VAL_UTI` | decimal | Valor de UTI. | R$ | — |
| `cid_diagnostico_secundario` | `DIAG_SECUN` | texto | Código do diagnostico secundário (CID10). Preenchido com zeros a partir de 201501. | — | — |
| `codigo_gestao` | `GESTAO` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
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
| `dias_acompanhante` | `DIAR_ACOM` | inteiro | Quantidade de diárias de acompanhante. | dias | — |
| `quantidade_diarias` | `QT_DIARIAS` | inteiro | Quantidade de diárias. | dias | — |
| `codigo_procedimento_solicitado` | `PROC_SOLIC` | texto | Procedimento solicitado. | — | — |
| `valor_acompanhante` | `VAL_ACOMP` | decimal | Zerado. | R$ | — |
| `rubrica` | `RUBRICA` | inteiro | Zerado. | — | — |
| `indicador_vdrl` | `IND_VDRL` | texto | Indica exame VDRL. | — | — |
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
| `sequencia` | `SEQUENCIA` | inteiro | Sequencial da AIH na remessa. | — | — |
| `remessa` | `REMESSA` | texto | Número da remessa. | — | — |
| `codigo_natureza_juridica` | `NAT_JUR` | texto | Natureza jurídica do Estabelecimento, conforme a Comissão Nacional de Classificação - CONCLA. | — | — |
| `justificativa_auditoria` | `AUD_JUST` | texto | Justificativa do auditor para aceitação da AIH sem o número do Cartão Nacional de Saúde. | — | — |
| `justificativa_sistema` | `SIS_JUST` | texto | Justificativa do estabelecimento para aceitação da AIH sem o número do Cartão Nacional de Saúde. | — | — |
| `valor_servicos_hospitalares_federal` | `VAL_SH_FED` | decimal | Valor do complemento federal de serviços hospitalares. Está incluído no valor total da AIH. | R$ | — |
| `valor_servicos_profissionais_federal` | `VAL_SP_FED` | decimal | Valor do complemento federal de serviços profissionais. Está incluído no valor total da AIH. | R$ | — |
| `valor_servicos_hospitalares_gestor` | `VAL_SH_GES` | decimal | Valor do complemento do gestor (estadual ou municipal) de serviços hospitalares. Está incluído no valor total da AIH. | R$ | — |
| `valor_servicos_profissionais_gestor` | `VAL_SP_GES` | decimal | Valor do complemento do gestor (estadual ou municipal) de serviços profissionais. Está incluído no valor total da AIH. | R$ | — |
| `valor_uci` | `VAL_UCI` | decimal | Valor de UCI. | R$ | — |
| `codigo_marca_uci` | `MARCA_UCI` | texto | Tipo de UCI utilizada pelo paciente. | — | — |
| `cid_diagnostico_secundario_1` | `DIAGSEC1` | texto | Diagnóstico secundário1. | — | — |
| `cid_diagnostico_secundario_2` | `DIAGSEC2` | texto | Diagnóstico secundário 2. | — | — |
| `cid_diagnostico_secundario_3` | `DIAGSEC3` | texto | Diagnóstico secundário 3. | — | — |
| `cid_diagnostico_secundario_4` | `DIAGSEC4` | texto | Diagnóstico secundário 4. | — | — |
| `cid_diagnostico_secundario_5` | `DIAGSEC5` | texto | Diagnóstico secundário 5. | — | — |
| `cid_diagnostico_secundario_6` | `DIAGSEC6` | texto | Diagnóstico secundário 6. | — | — |
| `cid_diagnostico_secundario_7` | `DIAGSEC7` | texto | Diagnóstico secundário 7. | — | — |
| `cid_diagnostico_secundario_8` | `DIAGSEC8` | texto | Diagnóstico secundário 8. | — | — |
| `cid_diagnostico_secundario_9` | `DIAGSEC9` | texto | Diagnóstico secundário 9. | — | — |
| `tipo_diagnostico_secundario_1` | `TPDISEC1` | texto | Tipo de diagnóstico secundário 1. | — | — |
| `tipo_diagnostico_secundario_2` | `TPDISEC2` | texto | Tipo de diagnóstico secundário 2. | — | — |
| `tipo_diagnostico_secundario_3` | `TPDISEC3` | texto | Tipo de diagnóstico secundário 3. | — | — |
| `tipo_diagnostico_secundario_4` | `TPDISEC4` | texto | Tipo de diagnóstico secundário 4. | — | — |
| `tipo_diagnostico_secundario_5` | `TPDISEC5` | texto | Tipo de diagnóstico secundário 5. | — | — |
| `tipo_diagnostico_secundario_6` | `TPDISEC6` | texto | Tipo de diagnóstico secundário 6. | — | — |
| `tipo_diagnostico_secundario_7` | `TPDISEC7` | texto | Tipo de diagnóstico secundário 7. | — | — |
| `tipo_diagnostico_secundario_8` | `TPDISEC8` | texto | Tipo de diagnóstico secundário 8. | — | — |
| `tipo_diagnostico_secundario_9` | `TPDISEC9` | texto | Tipo de diagnóstico secundário 9. | — | — |
| `codigo_fonte_orcamentaria` | `FONTE_ORC` | texto | Fonte orçamentária do pagamento (campo presente só nas partições mais recentes) (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `cnpj_mantenedora_legado` | `CGC_MANT` | texto | CNPJ da mantenedora do estabelecimento de saúde (14 dígitos). | — | — |
| `codigo_seguranca_aih` | `COD_SEG` | texto | Código de segurança ou segmento da AIH no leiaute histórico. | — | — |
| `cid_diagnostico_secundario_legado` | `DIAG_SEC` | texto | Diagnóstico secundário segundo a CID-9 no leiaute histórico. | — | — |
| `indicador_semiplena` | `SEMIPLEN` | texto | Indicador de gestão semiplena do estabelecimento no leiaute histórico. | — | — |
| `valor_us_recem_nascido` | `US_RN` | decimal | Valor em Unidade de Serviço (US) relativo a recém-nascido no leiaute histórico. | — | — |
| `valor_sangue_legado` | `VAL_SANG` | decimal | Valor de serviços de sangue no leiaute histórico (R$). | R$ | — |
| `sigla_uf_arquivo` | `sigla_uf_arquivo` | texto | UF do arquivo de origem no FTP (sigla em minúsculas, ou br para arquivos nacionais), gravada pelo conversor. | — | — |

## No lake

- **Dataset no lake:** `datasus/sih-rd`, particionado por `ano`, `mes` (diretórios `chave=valor`). A UF do arquivo de origem vai na coluna `sigla_uf_arquivo` (as linhas do período saem ordenadas por ela) e o nome do arquivo bruto, na coluna `_origem`; os arquivos de uma mesma partição compartilham um Parquet.
- **Chave:** sem chave natural declarada. Nenhuma combinação de colunas foi conferida como única nas amostras; para tirar duplicatas, defina a chave por consulta (ver Cuidados de uso).
- **Tipos nas amostras** (número de colunas): data: 2, decimal: 26, inteiro: 18, lógico: 1, texto: 81.
- **Transformações do conversor** (`datasus-fetcher` 0.19.0, `wrangle_datasus` e `LakeConverter`): nomes de coluna em minúsculas; textos aparados (espaços das pontas saem); valores de preenchimento (texto vazio, `NA`, `null`, `None` e códigos como `999999` e `00000000`, conforme a lista `SENTINEL_NULLS` do pacote) viram nulo; colunas de código (CID, CNES, município, procedimento, CEP, número de AIH e semelhantes) ficam como texto, preservando zeros à esquerda; colunas de data no formato `AAAAMMDD` viram data (valores inválidos interrompem a conversão em vez de virarem nulo); valores monetários com casas decimais ficam como decimal exato; registros marcados como excluídos no DBF são descartados; arquivos DBC sem nenhuma linha passam pela mesma limpeza dos demais (desde a 0.25.2; até a 0.25.1 saíam sem a limpeza).
- **Esquema de referência:** `sih-rd.schema.json`, gerado por conversão local de amostras. Tipos listados com mais de um valor variam entre partições.

## Cuidados de uso

<!-- gerado:epocas -->
- **Rótulo por época:** nestas colunas o código muda de sentido com o tempo, e a tabela de cada período está em [`dominio-epocas`](dominio-epocas.md). Fora dos períodos abaixo a linha fica sem rótulo, de propósito.
  - `especialidade`: 1992 a 1999 (`dominio-sih/especial1d`); 2000 a 2007 (`dominio-sih/especial`); de 2008 em diante (`dominio-sih/leitos`).
  - `codigo_cobranca`: 1992 a 2007 (`dominio-sih/cobrdet`); 2008 a 2010 (`dominio-sih/quantilica_saidaperm`); de 2011 em diante (`dominio-comum/saidaperm`).
  - `codigo_marca_uti`: 1998 a 2007 (`dominio-sih/marcauti`); de 2008 em diante (`dominio-sih/marcauti`).
  - `codigo_carater_internacao`: 1998 a 1999 (`dominio-sih/carint1d`); 2000 a 2007 (`dominio-sih/carint`); de 2008 em diante (`dominio-sih/caratend`).
<!-- /gerado:epocas -->
- **Caráter da internação `05` em 2008:** de janeiro a setembro, parte dos hospitais de RS, PE e SC ainda grava o `05` antigo (urgência com AIH pós-emitida), que a tabela de 2008 em diante rotula como acidente de trânsito (no RS, só 33% das linhas têm CID de lesão). De outubro de 2008 em diante o CID confirma o rótulo.
- **Motivo de cobrança `17` e `18` em RR, 1998-2005:** as linhas são de parturientes (84% a 99% de gravidez e parto), que o rótulo chama de alta por indisciplina e por evasão. No resto do país o perfil não é esse.
- **Motivo de cobrança `25` em TO, 2025-2026:** o CID confirma doação (Z52), mas o dado não confirma que o doador seja falecido, como diz o rótulo.
- **Motivo de cobrança de 1992 a 2007 (`codigo_cobranca`):** os códigos 41 e 51, 43 e 53, 44 e 54 saem com o mesmo rótulo, que não diz que houve óbito. `quantilica lake rotular --niveis` traz também o nível pai ("Óbito com necrópsia" nos 4x, "Óbito sem necrópsia" nos 5x).
- **Motivo de saída de 2008 a 2010 (`codigo_cobranca`):** os códigos `24` e `25` ficam sem rótulo (cerca de 10 mil linhas). Nesses anos os sentidos se misturam nos dois códigos: o antigo, de permanência, e o de doação de órgãos da tabela atual (no `25`, o CID de doador, Z52, está em 20% das linhas em 2008, 60% em 2009 e 51% em 2010). Os demais códigos saem por `dominio-sih/quantilica_saidaperm`, que é nossa: a tabela oficial sem esses dois.
- **Partos com o código `14` ("Alta a pedido") desde junho de 2010:** 29 hospitais passam a lançar o parto normal ou cesáreo assim, cerca de 10,2 mil linhas em 2010 e 17,2 mil em 2011, concentradas em PB, PE, MA, PA e AM. O rótulo é o da tabela oficial, mas não leia essas linhas como alta a pedido. No mesmo mês, no país todo, os códigos `11` e `12` somem dos partos e o `17` sobe.
- **Motivo de cobrança `16` em dezembro de 2007:** o rótulo ("alta administrativa") é o da tabela, mas cerca de 33 mil das 39 mil linhas do mês têm saída em 31/12/2007, a maioria internações longas, e 29 mil delas têm outra AIH no mesmo hospital, com a mesma data de nascimento e sexo, com internação em 01/01/2008. Não leia essas linhas como saídas reais.
- **Motivo de cobrança `19` no DF em 2010:** 73 das 74 linhas não têm CID de transtorno mental (F), ao contrário do que o rótulo ("paciente agudo em psiquiatria") indica.
- **Motivo de cobrança `21` em RO, 2009 e 2010:** 765 das 792 linhas são de um só hospital, com permanência média menor que 2 dias, que não é o esperado de uma permanência.
- **Nacionalidade 055 suspeita na fonte:** `codigo_nacionalidade` = `055` ("República Dominicana" na tabela oficial) aparece em cerca de 77 mil linhas, concentradas nas competências de 2015 a 2018. O rótulo é o da tabela, mas o volume indica erro de preenchimento na origem: não leia como internação de dominicanos sem conferir.
- (i) o RD contém apenas AIH **aprovadas**; AIH rejeitadas estão em `sih-rj`/`sih-er` e podem ser reapresentadas e aprovadas em competência posterior, portanto não some RD+RJ sem deduplicar `N_AIH`; (ii) AIH tipo 5 (`IDENT = 5`) repete-se por competência — exclua-as ao contar admissões; (iii) `MUNIC_RES` `999999`/ignorado vira `null`; (iv) UF do arquivo = UF de gestão (`UF_ZI`), não necessariamente a UF de residência — pacientes de outras UFs aparecem em `MUNIC_RES`; (v) valores monetários são nominais da época (não deflacionados) e mudam de regra com a SIGTAP. (texto da versão anterior desta página; não reconferido nesta revisão.)
- **Colunas que não existem em todo o período:** 95 colunas aparecem só em parte das amostras (a coluna `Período` do dicionário dá o intervalo amostrado); consultas sobre vários períodos devem tolerar colunas ausentes (ex.: `pl.scan_parquet(..., missing_columns="insert")` ou `diagonal_relaxed`). Evidência: conversão local de amostras em 2026-11-16, `datasus-fetcher` 0.19.0.
- **Dado pessoal:** as colunas listadas em `dados_pessoais` no cabeçalho são o inventário por nome de coluna; atributos demográficos e territoriais (sexo, raça/cor, idade, município de residência) não entram na lista, mas combinados podem identificar uma pessoa.

## Exemplos

### Consulta sobre o lake (polars)

Quantas internações aprovadas (AIH normais, sem as de continuação) houve por UF e ano, e qual o valor total pago?

```python
from pathlib import Path

import polars as pl

arquivos = sorted(Path("lake/datasus/sih-rd").glob("**/*.parquet"))
dados = pl.concat(  # períodos diferentes têm colunas e tipos diferentes
    [pl.scan_parquet(a, hive_partitioning=True) for a in arquivos],
    how="diagonal_relaxed",
)

(
    dados.filter(
        pl.col("ident") == "1"
    )  # exclui AIH de continuação (tipo 5), que repetem a internação
    .group_by("ano", "sigla_uf_arquivo")
    .agg(pl.len().alias("internacoes"), pl.col("val_tot").sum().alias("valor_total"))
    .sort("ano", "sigla_uf_arquivo")
    .collect()
)
```

O caminho `lake/` é a raiz do lake (a pasta que contém `datasus/`). A consulta foi executada sobre a conversão local de amostras de 2026-11-16.

### Pela linha de comando (`datasus-fetcher`)

```bash
# o que o FTP publica para o dataset (arquivos e tamanho)
datasus-fetcher list sih-rd

# baixa um recorte, com a documentação oficial e as tabelas auxiliares (`--dry-run` só lista)
datasus-fetcher sync sih-rd -o ./data --start 2024-01 --end 2024-12 --regions sp rj --docs --aux

# converte o que foi baixado para o lake (Parquet particionado)
datasus-fetcher convert -i ./data -o ./lake --dataset sih-rd
```

## Referências

- **Servidor FTP do DATASUS**: `ftp://ftp.datasus.gov.br/dissemin/publicos/SIHSUS/200801_/`
- **Portal de Transferência de Arquivos do DATASUS**: https://datasus.saude.gov.br/transferencia-de-arquivos/
- **TabNet DATASUS**: https://datasus.saude.gov.br/informacoes-de-saude-tabnet/
- **Informe Técnico SIHSUS**: `ftp://ftp.datasus.gov.br/dissemin/publicos/SIHSUS/200801_/Doc/IT_SIHSUS_1603.pdf`
- **Manual Técnico Operacional do SIH/SUS (SAES/MS)** — disponíveis na Biblioteca Virtual em Saúde do Ministério da Saúde: https://bvsms.saude.gov.br/
- **SIGTAP — Tabela de Procedimentos, Medicamentos e OPM do SUS**: http://sigtap.datasus.gov.br/
- **PCDaS/Fiocruz** (SIH/SUS para pesquisa): https://pcdas.icict.fiocruz.br/
- **Portal DATASUS — SIH/SUS (TabNet)**: https://datasus.saude.gov.br/informacoes-de-saude-tabnet/ (Assistência à Saúde → Morbidade Hospitalar do SUS).
