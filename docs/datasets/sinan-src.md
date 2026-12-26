---
dataset:
  id: sinan-src
  fonte: datasus
  titulo: Síndrome da Rubéola Congênita
  resumo: 'Síndrome da Rubéola Congênita do DATASUS: uma ficha de notificação/investigação
    de síndrome da Rubéola Congênita.'
  orgao: Ministério da Saúde — Secretaria de Vigilância em Saúde e Ambiente (SVSA),
    GT-SINAN
  pagina_oficial: ftp://ftp.datasus.gov.br/dissemin/publicos/SINAN/
  licenca: 'Sem licença declarada; dados públicos pela Lei 12.527/2011 (LAI) e Decreto
    8.777/2016 (declaração do próprio fetcher, `FetcherInfo.licenca`); os informes
    técnicos do DATASUS citam o art. 8º da LAI (transparência ativa): https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2011/lei/l12527.htm'
  periodicidade: anual (um arquivo por UF ou nacional, por ano)
  cobertura:
    inicio: '2007'
    fim: em-curso
  unidade: uma ficha de notificação/investigação de síndrome da Rubéola Congênita
  granularidade:
    espacial: município de notificação e de residência do paciente; arquivo nacional
    temporal: data da notificação e de início dos sintomas; arquivo anual
  formato_bruto: DBC (DBF comprimido com PKWARE DCL), codificação latin1, um arquivo
    nacional (`BR`) por ano; o ano corrente fica em diretório de preliminares
  lake:
    estado: convertido
    particoes:
    - ano
    chave: []
    colunas: 81
  unidades_de_medida: null
  dados_pessoais:
  - coluna: ano_nasc
    categoria: ano de nascimento
  eras: []
  revisado_em: '2026-11-16'
  versao_fetcher: 0.19.0
---

# Síndrome da Rubéola Congênita (`sinan-src`)

## Resumo

Notificações de casos suspeitos de síndrome da rubéola congênita (SRC) registradas no SINAN. Cada linha representa uma ficha de investigação de um caso suspeito, confirmado ou descartado de SRC em criança.

## Ficha técnica

<!-- gerado:ficha -->

## Origem e coleta

- **Arquivos preliminares:** Sim (diretório PRELIM)
- **Documentação oficial no FTP:** `/dissemin/publicos/SINAN/DOCS`
- **Tabelas auxiliares no FTP:** `/dissemin/publicos/SINAN/AUXILIAR`

### Diretórios e Padrões de Arquivos (`meta.py`)

| Diretório FTP (`dir`) | Prefixo (`filename_prefix`) | Padrão (`filename_pattern`) | Extensão | Preliminar |
|---|---|---|---|---|
| `/dissemin/publicos/SINAN/DADOS/FINAIS` | `SRC` | UF + AA (`uf_year2_pattern`) | `dbc` | Não |
| `/dissemin/publicos/SINAN/DADOS/PRELIM` | `SRC` | UF + AA (`uf_year2_pattern`) | `dbc` | Sim |

### Nomenclatura e Armazenamento Local

- **No servidor FTP (`ftp.datasus.gov.br`)**: exemplo `SRCBR26.dbc`, em que `SRC` é o prefixo do agravo, `BR` indica a base nacional (o SINAN publica um único arquivo por ano para o Brasil) e `26` é o ano com 2 dígitos (2026).
- **No armazenamento local do `datasus-fetcher`**: `data/sinan-src/<AAAA>/sinan-src_<AAAA>-<uf>@<AAAAMMDD>.dbc`, por exemplo `data/sinan-src/2024/sinan-src_2024-br@20261016.dbc` (o sufixo `@AAAAMMDD` é a data do arquivo no FTP; arquivos preliminares levam `-preliminar` no nome do dataset).
- **Documentação e tabelas auxiliares associadas** (grupo `sinan`, compartilhadas por todos os agravos):
  - Documentação (`/SINAN/DOCS`):
  - `Docs_TAB_SINAN.zip` — pacote de documentação e dicionários para tabulação (~65 MB)
  - `Nota_Tecnica_Toxoplasmose.pdf` — nota técnica sobre toxoplasmose
  - `POP_I_Acesso_a_Microdados_5.pdf` — POP I: acesso a microdados
  - `POP_II_Descompactacao_expansao_conversao_3.pdf` — POP II: descompactação, expansão e conversão (.dbc → .dbf)
  - `POP_III_Instalacao_do_tabulador_TabWin_3.pdf` — POP III: instalação do TabWin
  - `Nota_Tecnica_Intoxicacao_Exogena.pdf` — nota técnica de intoxicação exógena (agravo de outro dataset do mesmo grupo)
  - Tabelas auxiliares (`/SINAN/AUXILIAR`):
  - `TAB_SINANNET.zip` — tabelas de conversão/tabulação (.cnv, .def) do SINAN Net (~44 MB)
  - `TAB_SINANONLINE.zip` — tabelas do SINAN Online (~240 KB)
  - `POPT_Estimativa_TCU_2019_Sinan.zip` — estimativas populacionais TCU 2019 para uso no SINAN
  - O dicionário de dados desta base (`Ficha de Investigação Síndrome da Rubéola Congênita`) está contido em `Docs_TAB_SINAN.zip`; os dicionários por agravo não são publicados como arquivos separados.

## Conteúdo

A SRC é de notificação compulsória e imediata, e integra a vigilância de doenças exantemáticas e a estratégia de eliminação da rubéola e da SRC, coordenada pela SVSA/MS (Coordenação-Geral de Vigilância das Doenças Imunopreveníveis). O Brasil recebeu a certificação de eliminação da rubéola em 2015.

O evento gerador é o nascimento ou a identificação de criança com suspeita de infecção congênita pelo vírus da rubéola (malformações cardíacas, catarata, surdez) ou de mãe com rubéola ou exposição na gestação. A ficha registra dados clínicos, laboratoriais (IgM, IgG) e a classificação final; a unidade de análise é o caso suspeito notificado.

O FTP traz arquivos nacionais anuais de 2007 a 2026, de volume muito pequeno (cerca de 190 KB no total), pois o número de casos suspeitos é baixo. Poucos casos são confirmados em anos recentes.

Usos: vigilância pós-eliminação, taxa de notificação de casos suspeitos, proporção de casos investigados e laboratorialmente classificados, e avaliação de risco de reintrodução do vírus.

### Cobertura observada

- Índice do FTP (2026-10): 20 arquivos, de 2007 a 2026, 1 UF(s) com arquivos, última atualização em 2026-09-25.
- Conversão local de amostras (5 arquivo(s) Parquet, de 2007 a 2026), feita em 2026-11-16 com o `datasus-fetcher` 0.19.0: serve de base ao esquema de referência. Períodos fora das amostras podem ter colunas que não aparecem aqui.

### Variáveis de uso mais frequente (resumo da versão anterior desta página)

Os nomes de coluna abaixo foram verificados diretamente no cabeçalho do arquivo real `SRCBR26.dbc` do FTP (campos da ficha do SINAN Net; o leiaute pode variar entre anos).

| Coluna (DBF) | Tipo / Formato | Descrição |
|---|---|---|
| `TP_NOT` | String | Tipo de notificação (individual ou negativa). |
| `ID_AGRAVO` | String | Código CID-10 do agravo notificado. |
| `DT_NOTIFIC` | Data (AAAAMMDD) | Data da notificação. |
| `SEM_NOT` | String | Semana epidemiológica da notificação (AAAASS). |
| `NU_ANO` | Inteiro | Ano da notificação. |
| `SG_UF_NOT` | String | UF de notificação (código IBGE de 2 dígitos). |
| `ID_MUNICIP` | String | Município de notificação (código IBGE). |
| `ID_UNIDADE` | String | Código CNES da unidade de saúde notificadora (7 dígitos). |
| `DT_DIAG` | Data (AAAAMMDD) | Data do diagnóstico. |
| `SEM_DIAG` | String | Semana epidemiológica do diagnóstico (AAAASS). |
| `NU_IDADE_N` | Inteiro codificado | Idade no formato `TNNN`: primeiro dígito = unidade (1 hora, 2 dia, 3 mês, 4 ano) e três dígitos = valor. |
| `CS_SEXO` | String | Sexo (M, F, I = ignorado). |
| `CS_RACA` | String | Raça/cor (1 branca, 2 preta, 3 amarela, 4 parda, 5 indígena, 9 ignorado). |
| `SG_UF` | String | UF de residência. |
| `ID_MN_RESI` | String | Município de residência (código IBGE, 6 dígitos). |
| `DT_INVEST` | Data (AAAAMMDD) | Data da investigação. |
| `RECEM_NASC` | String | Indicador de recém-nascido. |
| `PESO` | String | Peso ao nascer. |
| `CATARATA` | String | Alteração: catarata. |
| `RETINOPA` | String | Alteração: retinopatia. |
| `GLAUCOMA` | String | Alteração: glaucoma. |
| `AUDITIVA` | String | Alteração auditiva. |
| `CARDIOPATI` | String | Alteração: cardiopatia. |
| `RETAR_PM` | String | Retardo psicomotor. |
| `MICROCEFA` | String | Microcefalia. |
| `ICTERICIA` | String | Icterícia. |
| `PURPURA` | String | Púrpura. |
| `DT_COL1` | Data (AAAAMMDD) | Data da 1ª coleta de amostra. |
| `S1_IGM` | String | Resultado IgM da 1ª amostra. |
| `S1_IGG` | String | Resultado IgG da 1ª amostra. |
| `CS_RESULTA` | String | Resultado final do exame. |
| `IDADEMAE` | Inteiro | Idade da mãe (anos). |
| `VACINACAO` | String | Situação de vacinação da mãe. |
| `DT_VACINA` | Data (AAAAMMDD) | Data da vacinação. |
| `CLASSI_FIN` | String | Classificação final do caso. |
| `CRITERIO` | String | Critério de confirmação/descarte. |
| `EVOLUCAO` | String | Evolução do caso. |
| `DT_OBITO` | Data (AAAAMMDD) | Data do óbito. |
| `DT_ENCERRA` | Data (AAAAMMDD) | Data de encerramento da investigação. |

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
| `tipo_notificacao` | `TP_NOT` | texto | Tipo de Notificação. Identifica o tipo da notificação. | — | — |
| `codigo_agravo` | `ID_AGRAVO` | texto | Agravo. Tabela de agravos do sistema com códigos (classificação internacional de doenças –CID 10) e nomes dos agravos classificados como notificação compulsória ( nacional, estadual ou municipal) e as síndromes ( febre hemorragia aguda;respiratória aguda; diarréia aguda; sanguinolenta;. | — | — |
| `data_notificacao` | `DT_NOTIFIC` | data | Data da Notificação. Data de preenchimento da ficha de notificação. | — | — |
| `semana_epidemiologica_notificacao` | `SEM_NOT` | texto | Semana epidemiológic a da notificação (campo interno). | — | — |
| `ano_notificacao` | `NU_ANO` | inteiro | (campo interno). Ano da notificação. | — | — |
| `codigo_uf_notificacao` | `SG_UF_NOT` | texto | UF de Notificação. Sigla da Unidade Federativa onde está localizada a unidade de saúde (ou outra fonte notificadora) que realizou a notificação. A sigla é uma variável que está associada ao código na tabela. | — | — |
| `codigo_municipio_notificacao` | `ID_MUNICIP` | texto | Município de Notificação. | — | — |
| `codigo_regional_notificacao` | `ID_REGIONA` | texto | (campo interno). Regional de saúde onde está localizado o município da unidade de saúde ou outra fonte notificadora. | — | — |
| `codigo_unidade_notificadora` | `ID_UNIDADE` | texto | Unidade de saúde ou outra fonte notificadora. | — | — |
| `data_diagnostico` | `DT_DIAG` | data | Data dos primeiros sintomas / Diagnóstico. Data dos primeiros sintomas do caso de agravo agudo. Data do diagnóstico do caso de agravo crônico e DRTs Data do acidente nos acidentes da saúde do trabalhador. | — | — |
| `semana_epidemiologica_diagnostico` | `SEM_DIAG` | texto | Semana epidemiológica dos primeiros sintomas/ diagnósticos. (campo interno). Semanas do calendário epidemiológico padronizado. | — | — |
| `ano_nascimento` | `ANO_NASC` | inteiro | Ano de nascimento do paciente (campo do SINAN-Windows) (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `codigo_idade` | `NU_IDADE_N` | texto | Idade. A composição da variável obedece o seguinte critério: 1o. | — | — |
| `idade_unidade` | `IDADE_UNIDADE` | texto | Unidade da idade (`minutos`, `horas`, `dias`, `meses` ou `anos`), derivada de `NU_IDADE_N`; nula se a idade é ignorada ou impossível. | — | — |
| `idade_quantidade` | `IDADE_QUANTIDADE` | inteiro | Quantidade da idade na unidade de `idade_unidade`, derivada de `NU_IDADE_N`; com o prefixo de 100 anos ou mais já vem somada (unidade `anos`). Nula se a idade é ignorada ou impossível. | — | — |
| `idade_anos` | `IDADE_ANOS` | inteiro | Anos completos, derivados de `NU_IDADE_N`: a quantidade quando a unidade é `anos`, 0 para unidades menores. Nulo se a idade é ignorada ou impossível. | anos | — |
| `sexo` | `CS_SEXO` | texto | Sexo. M- Masculino F- Feminino I- Ignorado. | — | — |
| `codigo_gestante` | `CS_GESTANT` | texto | Gestante. Gestante 1. 1º Trimestre 2. 2º Trimestre 3. 3º Trimestre 4. Idade gestacional ignorada 5. Não 6. Não se aplica 9. Ignorado. | — | — |
| `codigo_raca_cor` | `CS_RACA` | texto | Raça/Cor. Considera-se cor ou raça declarada pela pessoa. 1. branca 2. preta 3. amarela (pessoa que se declarou de raça amarela) 4. parda (pessoa que se declarou mulata, cabocla, cafuza, mameluca ou mestiça de preto com pessoa de outra cor ou raça) 5. indígena (pessoa que se declarou indígena ou índia). | — | — |
| `codigo_escolaridade` | `CS_ESCOL_N` | texto | Escolaridade. 43 Analfabeto 1. 1ª a 4ª série incompleta do EF 2. 4ª série completa do EF ( antigo 1° grau) 3. 5ª à 8ª série incompleta do EF (antigo ginásio ou 1° grau) 4. Ensino fundamental completo (antigo ginásio ou 1° grau) 5. Ensino médio incompleto (antigo colegial ou 2° grau) 6. Ensino médio completo (antigo colegial ou 2° grau) 7. Educação superior incompleta 8. Educação superior completa 9. Ignorado 10. N... | — | — |
| `codigo_uf_residencia` | `SG_UF` | texto | UF. Sigla da Unidade Federada de residência do paciente por ocasião da notificação. A sigla é uma variável que está associada ao código na tabela. | — | — |
| `codigo_municipio_residencia` | `ID_MN_RESI` | texto | Município de residência. | — | — |
| `codigo_regional_residencia` | `ID_RG_RESI` | texto | (campo interno). Regional de saúde onde está localizado o município de residência do paciente por ocasião da notificação. | — | — |
| `codigo_pais_residencia` | `ID_PAIS` | texto | País (se residente fora do Brasil). | — | — |
| `data_investigacao` | `DT_INVEST` | data | Data da investigação. Data do início da investigação. | — | — |
| `recem_nasc` | `RECEM_NASC` | texto | Recém nascido. Refere-se à idade gestacional. | — | — |
| `peso_kg` | `PESO` | decimal | Peso ao nascer (em gramas). | — | — |
| `catarata` | `CATARATA` | texto | Sinais Maiores – Grupo I Catarata. Se a criança apresentar (ou) Catarata. | — | — |
| `retinopa` | `RETINOPA` | texto | Sinais Maiores – Grupo I– Retinopatia pigmentar. a. | — | — |
| `glaucoma` | `GLAUCOMA` | texto | Sinais Maiores – Grupo I – Glaucoma congênito. Se a criança apresentar (ou) Glaucoma congênito. | — | — |
| `auditiva` | `AUDITIVA` | texto | Sinais Maiores – Grupo I–Deficiência auditiva. a. | — | — |
| `cardiopati` | `CARDIOPATI` | texto | Sinais Maiores – Grupo I – Cardiopatia congênita. a. | — | — |
| `dscardiop` | `DSCARDIOP` | texto | Especificar Cardiopatia. | — | — |
| `retar_pm` | `RETAR_PM` | texto | Sinais Menores - Grupo II – Retardo Psico-Motor. Se a criança apresentar (ou) Retardo Psico - Motor. | — | — |
| `microcefa` | `MICROCEFA` | texto | Sinais Menores - Grupo II – Microcefalia. | — | — |
| `meningo` | `MENINGO` | texto | Sinais Menores - Grupo II – Meningoencefalite. | — | — |
| `hepa_esp` | `HEPA_ESP` | texto | Sinais Menores -Grupo II – Hepatoesplenomegalia. | — | — |
| `ictericia` | `ICTERICIA` | texto | Sinais Menores - Grupo II – Icterícia. Se a criança apresentar (ou) Icterícia. | — | — |
| `purpura` | `PURPURA` | texto | Sinais Menores - Grupo II – Púrpura. Se a criança apresentar (ou) Púrpura. | — | — |
| `ossea` | `OSSEA` | texto | Sinais Menores - Grupo II – Alterações Ósseas. _ossea. | — | — |
| `data_col1` | `DT_COL1` | data | Data da coleta da 1ª amostra. 1. | — | — |
| `data_col2` | `DT_COL2` | data | Data da coleta da 2ª amostra. 2. | — | — |
| `data_col3` | `DT_COL3` | data | Data da coleta da 3ª amostra. 3. | — | — |
| `s1_igm` | `S1_IGM` | texto | Resultado dos Exames Sorológicos - criança IgM S1. Resultado da 1ª sorologia – IgM - S1. | — | — |
| `s1_igg` | `S1_IGG` | texto | Resultado dos Exames Sorológicos IgG – S1. Resultado da 3ª sorologia - IgG - S1. | — | — |
| `s2_igm` | `S2_IGM` | texto | Resultado dos Exames Sorológicos - criança IgM S2. Resultado da 2ª sorologia - IgM - S2. | — | — |
| `s2_igg` | `S2_IGG` | texto | Resultado dos Exames Sorológicos IgG – S2. Resultado da 3ª sorologia - IgG - S2. | — | — |
| `s3_igm` | `S3_IGM` | texto | Resultado dos Exames Sorológicos - criança IgM S3. Resultado da 3ª sorologia - IgM - S3. | — | — |
| `s3_igg` | `S3_IGG` | texto | Resultado dos Exames Sorológicos IgG – S3. Resultado da 3ª sorologia - IgG - S3. | — | — |
| `codigo_sangue` | `CS_SANGUE` | texto | Detecção Viral Amostra Clínica - Sangue total. _total. | — | — |
| `codigo_secreca` | `CS_SECRECA` | texto | Detecção Viral Amostra Clínica - Secreção Nasofaríngea. | — | — |
| `codigo_urina` | `CS_URINA` | texto | Detecção Viral Amostra Clínica - Urina. Se todos os campos da amostra clínica (sangue total, secreção nasofaríngea, urina, e liquor) = 2, 9 ou null pular para o campo 42 (Bloqueio vacinal de contatos). | — | — |
| `codigo_liquor` | `CS_LIQUOR` | texto | Detecção Viral Amostra Clínica - Líquor. Se todos os campos da amostra clínica (sangue total, secreção nasofaríngea, urina, e liquor) = 2, 9 ou null pular para o campo 42 (Bloqueio vacinal de contatos). | — | — |
| `codigo_resulta` | `CS_RESULTA` | texto | Resultado. Habilitar se algum dos campos da amostra clínica (sangue total, secreção nasofaríngea, urina, e liquor) = 1. | — | — |
| `descricao_resu_ou` | `DS_RESU_OU` | texto | Resultado Outros Vírus especificar. Informar resultado se, outros vírus especificar. | — | — |
| `bloqueio` | `BLOQUEIO` | texto | Bloqueio Vacinal de Contatos. _contato. | — | — |
| `isolamento` | `ISOLAMENTO` | texto | Isolamento de Recém - Nascido na Maternidade. m_nascido. | — | — |
| `idademae` | `IDADEMAE` | inteiro | Idade da mãe. Informar idade da mãe. | — | — |
| `vacinacao` | `VACINACAO` | texto | Vacinação tríplice viral (sarampo, rubéola, cachumba). e_viral. | — | — |
| `vacinarube` | `VACINARUBE` | texto | Vacinação rubéola (monovalente). | — | — |
| `vacinadupl` | `VACINADUPL` | texto | Vacinação dupla viral (sarampo e rubéola). _viral. | — | — |
| `data_vacina` | `DT_VACINA` | data | Data da última dose da vacina. Informar a data da última dose da vacina caso tenha vacinado recentemente. | — | — |
| `sinais` | `SINAIS` | texto | Sinais e Sintomas. Informar se apresentou ou não sinais e sintomas de rubéola. | — | — |
| `periodo` | `PERIODO` | texto | Período da gestação em que foi acometida/exposta. o. | — | — |
| `diag_mae` | `DIAG_MAE` | texto | Critério de confirmação de diagnóstico da mãe. | — | — |
| `codigo_classificacao_final` | `CLASSI_FIN` | texto | Classificação final. | — | — |
| `codigo_criterio_confirmacao` | `CRITERIO` | texto | Critério de Confirmação/Descarte. | — | — |
| `id_dg_des` | `ID_DG_DES` | texto | Diagnóstico de descarte. | — | — |
| `dg_out_n` | `DG_OUT_N` | texto | Diagnóstico de descarte Outras (Especificar). | — | — |
| `codigo_evolucao` | `EVOLUCAO` | texto | Evolução. Evolução do caso. | — | — |
| `data_obito` | `DT_OBITO` | data | Data do óbito. | — | — |
| `data_encerramento` | `DT_ENCERRA` | data | Data do encerramento. Data do encerramento do caso. | — | — |
| `data_digitacao` | `DT_DIGITA` | data | Data de digitação. Data de Digitação da primeira inclusão da notificação no sistema. | — | — |
| `data_transferencia_unidade` | `DT_TRANSUS` | data | Data de transferência da unidade de saúde. Data de Transferência do registro da Unidade de Saúde para do nível superior do sistema. | — | — |
| `data_transferencia_distrito_municipal` | `DT_TRANSDM` | data | Data de transferência do distrito municipal. Data de Transferência do registro do Distrito Municipal para do nível superior do sistema. | — | — |
| `data_transferencia_secretaria_municipal` | `DT_TRANSSM` | data | Data de transferência da secretaria municipal de saúde. Data de Transferência do registro da secretaria municipal para do nível superior do sistema. | — | — |
| `data_transferencia_regional_saude` | `DT_TRANSRS` | data | Data de transferência da regional de saúde. Data de Transferência do registro da Regional de Saúde para do nível superior do sistema. | — | — |
| `data_transferencia_secretaria_estadual` | `DT_TRANSSE` | data | Data de transferência da secretaria estadual de saúde. Data de Transferência do registro da Secretaria Estadual para do nível superior do sistema. | — | — |
| `numero_lote_vertical` | `NU_LOTE_V` | texto | Número do lote vertical. Descrever aqui a estrutura da composição do número do lote. | — | — |
| `numero_lote_horizontal` | `NU_LOTE_H` | texto | Número do lote horizontal. | — | — |
| `sigla_uf_arquivo` | `sigla_uf_arquivo` | texto | UF do arquivo de origem no FTP (sigla em minúsculas, ou br para arquivos nacionais), gravada pelo conversor. | — | — |

## No lake

- **Dataset no lake:** `datasus/sinan-src`, particionado por `ano` (diretórios `chave=valor`). A UF do arquivo de origem vai na coluna `sigla_uf_arquivo` (as linhas do período saem ordenadas por ela) e o nome do arquivo bruto, na coluna `_origem`; os arquivos de uma mesma partição compartilham um Parquet.
- **Chave:** sem chave natural declarada. Nenhuma combinação de colunas foi conferida como única nas amostras; para tirar duplicatas, defina a chave por consulta (ver Cuidados de uso).
- **Tipos nas amostras** (número de colunas): data: 5, decimal: 1, inteiro: 3, texto: 69.
- **Transformações do conversor** (`datasus-fetcher` 0.19.0, `wrangle_datasus` e `LakeConverter`): nomes de coluna em minúsculas; textos aparados (espaços das pontas saem); valores de preenchimento (texto vazio, `NA`, `null`, `None` e códigos como `999999` e `00000000`, conforme a lista `SENTINEL_NULLS` do pacote) viram nulo; colunas de código (CID, CNES, município, procedimento, CEP, número de AIH e semelhantes) ficam como texto, preservando zeros à esquerda; colunas de data no formato `AAAAMMDD` viram data (valores inválidos interrompem a conversão em vez de virarem nulo); valores monetários com casas decimais ficam como decimal exato; registros marcados como excluídos no DBF são descartados; arquivos DBC sem nenhuma linha passam pela mesma limpeza dos demais (desde a 0.25.2; até a 0.25.1 saíam sem a limpeza).
- **Colunas renomeadas por colidir com partição** (SINAN): `UF` vira `uf_hospital`.
- **Esquema de referência:** `sinan-src.schema.json`, gerado por conversão local de amostras. Tipos listados com mais de um valor variam entre partições.

## Cuidados de uso

- Os registros incluem muitos casos descartados; filtrar por `CLASSI_FIN` ao contar casos confirmados. Contagens por UF/ano são pequenas e sujeitas a grande variação. Dados do ano corrente são preliminares. Os arquivos `BR` reúnem todas as UFs; use `SG_UF_NOT` (UF de notificação) ou `SG_UF`/`ID_MN_RESI` (residência) conforme a pergunta, pois os dois podem diferir. Arquivos do diretório PRELIM são preliminares e substituídos pelos finais; prefira sempre os arquivos finais quando o mesmo ano existir nas duas fontes, evitando somar PRELIM e FINAIS. (texto da versão anterior desta página; não reconferido nesta revisão.)
- **Colunas que não existem em todo o período:** 1 colunas aparecem só em parte das amostras (a coluna `Período` do dicionário dá o intervalo amostrado); consultas sobre vários períodos devem tolerar colunas ausentes (ex.: `pl.scan_parquet(..., missing_columns="insert")` ou `diagonal_relaxed`). Evidência: conversão local de amostras em 2026-11-16, `datasus-fetcher` 0.19.0.
- **Dado pessoal:** as colunas listadas em `dados_pessoais` no cabeçalho são o inventário por nome de coluna; atributos demográficos e territoriais (sexo, raça/cor, idade, município de residência) não entram na lista, mas combinados podem identificar uma pessoa.

## Exemplos

### Consulta sobre o lake (polars)

Quantas fichas foram notificadas por ano e UF de notificação?

```python
from pathlib import Path

import polars as pl

arquivos = sorted(Path("lake/datasus/sinan-src").glob("**/*.parquet"))
dados = pl.concat(  # períodos diferentes têm colunas e tipos diferentes
    [pl.scan_parquet(a, hive_partitioning=True) for a in arquivos],
    how="diagonal_relaxed",
)

(
    dados.group_by("ano", "sg_uf_not")
    .agg(pl.len().alias("fichas"))
    .sort("ano", "sg_uf_not")
    .collect()
)
```

O caminho `lake/` é a raiz do lake (a pasta que contém `datasus/`). A consulta foi executada sobre a conversão local de amostras de 2026-11-16.

### Pela linha de comando (`datasus-fetcher`)

```bash
# o que o FTP publica para o dataset (arquivos e tamanho)
datasus-fetcher list sinan-src

# baixa um recorte, com a documentação oficial e as tabelas auxiliares (`--dry-run` só lista)
datasus-fetcher sync sinan-src -o ./data --start 2020 --end 2024 --regions br --docs --aux

# converte o que foi baixado para o lake (Parquet particionado)
datasus-fetcher convert -i ./data -o ./lake --dataset sinan-src
```

## Referências

- **Servidor FTP do DATASUS**: `ftp://ftp.datasus.gov.br/dissemin/publicos/SINAN/DADOS/`
- **Portal de Transferência de Arquivos do DATASUS**: https://datasus.saude.gov.br/transferencia-de-arquivos/
- **TabNet DATASUS**: https://datasus.saude.gov.br/informacoes-de-saude-tabnet/
- **Portal SINAN (Ministério da Saúde)**: https://portalsinan.saude.gov.br/
- Guia de Vigilância em Saúde (SVSA/MS), capítulo Rubéola e SRC: https://www.gov.br/saude/pt-br/centrais-de-conteudo/publicacoes/svsa/guia-de-vigilancia-em-saude
- Programa Nacional de Imunizações (SVSA/MS): https://www.gov.br/saude/pt-br/vacinacao
