---
dataset:
  id: sinan-ltan
  fonte: datasus
  titulo: Leishmaniose Tegumentar Americana
  resumo: 'Leishmaniose Tegumentar Americana do DATASUS: uma ficha de notificação/investigação
    de leishmaniose Tegumentar Americana.'
  orgao: Ministério da Saúde — Secretaria de Vigilância em Saúde e Ambiente (SVSA),
    GT-SINAN
  pagina_oficial: ftp://ftp.datasus.gov.br/dissemin/publicos/SINAN/
  licenca: 'Sem licença declarada; dados públicos pela Lei 12.527/2011 (LAI) e Decreto
    8.777/2016 (declaração do próprio fetcher, `FetcherInfo.licenca`); os informes
    técnicos do DATASUS citam o art. 8º da LAI (transparência ativa): https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2011/lei/l12527.htm'
  periodicidade: anual (um arquivo por UF ou nacional, por ano)
  cobertura:
    inicio: '2000'
    fim: em-curso
  unidade: uma ficha de notificação/investigação de leishmaniose Tegumentar Americana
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
    colunas: 118
  unidades_de_medida: null
  dados_pessoais:
  - coluna: ano_nasc
    categoria: ano de nascimento
  eras: []
  revisado_em: '2026-11-16'
  versao_fetcher: 0.19.0
---

# Leishmaniose Tegumentar Americana (`sinan-ltan`)

## Resumo

O `sinan-ltan` contém os microdados das notificações e investigações de casos de Leishmaniose Tegumentar Americana (LTA, CID-10 B55.1) registrados no Sistema de Informação de Agravos de Notificação (SINAN). Cada registro representa a ficha individual de notificação/investigação de um caso suspeito ou confirmado de LTA — formas cutânea, mucocutânea e disseminada — digitado no SINAN Net/Sinan Online pelos serviços de saúde. A LTA é de notificação compulsória em todo o país e constitui a base oficial para monitorar a incidência, a distribuição e o desfecho dos casos humanos.

## Ficha técnica

<!-- gerado:ficha -->

## Origem e coleta

- **Arquivos preliminares:** Sim (diretório `PRELIM`)
- **Documentação oficial no FTP:** `/dissemin/publicos/SINAN/DOCS`
- **Tabelas auxiliares no FTP:** `/dissemin/publicos/SINAN/AUXILIAR`

### Diretórios e Padrões de Arquivos (`meta.py`)

| Diretório FTP (`dir`) | Prefixo (`filename_prefix`) | Padrão (`filename_pattern`) | Extensão | Preliminar |
|---|---|---|---|---|
| `/dissemin/publicos/SINAN/DADOS/FINAIS` | `LTAN` | UF + AA (2 dígitos; na prática consolidações `BR` anuais) | `dbc` | Não |
| `/dissemin/publicos/SINAN/DADOS/PRELIM` | `LTAN` | UF + AA (2 dígitos) | `dbc` | Sim |

### Nomenclatura e Armazenamento Local

- **No servidor FTP (`ftp.datasus.gov.br`)**: exemplo real `LTANBR00.dbc` — prefixo `LTAN`, `BR` (consolidação nacional) e `00` (ano 2000, início da série disponível), até `LTANBR25.dbc` (2025). Não há arquivo em `PRELIM` para o `sinan-ltan` no inventário atual.
- **No armazenamento local do `datasus-fetcher`**: `data/sinan-ltan/<AAAA>/sinan-ltan_<AAAA>-<uf>@<AAAAMMDD>.dbc`, por exemplo `data/sinan-ltan/2024/sinan-ltan_2024-br@20261016.dbc` (o sufixo `@AAAAMMDD` é a data do arquivo no FTP; arquivos preliminares levam `-preliminar` no nome do dataset).
- **Documentação e Tabelas Auxiliares associadas**: em `SINAN/DOCS`: `Docs_TAB_SINAN.zip` e os PDFs de acesso/conversão/tabulação (`POP_I`, `POP_II`, `POP_III`); em `SINAN/AUXILIAR`: `TAB_SINANNET.zip`, `TAB_SINANONLINE.zip` e `POPT_Estimativa_TCU_2019_Sinan.zip`.

## Conteúdo

A leishmaniose tegumentar americana é uma zoonose parasitária causada por espécies do complexo *Leishmania (Viannia) braziliensis* e afins, transmitida por flebotomíneos (popularmente "mosquito palha") com ampla gama de reservatórios silvestres. A vigilância é coordenada pela SVSA/MS, por meio do Programa de Vigilância e Controle da Leishmaniose Tegumentar, cuja ficha de investigação é revisada periodicamente. A notificação é compulsória de acordo com a Portaria SVS/MS nº 104/2011 (consolidação da Portaria GM/MS nº 204/2016), de forma individual para casos humanos confirmados e suspeitos.

O evento gerador é a **Ficha de Investigação da Leishmaniose Tegumentar Americana** do SINAN (ficha `LTA_v5`, com dicionário próprio), preenchida no caso suspeito — lesão cutânea ulcerada ou mucosa com tempo de evolução compatível e exposição em áreas de transmissão — e completada com exames parasitológicos (raspado/escarificação para amastigotas), intradermorreação de Montenegro e diagnóstico sorológico/molecular conforme disponibilidade. A unidade de análise é o caso notificado individual.

Marcos normativos e de leiaute: a ficha vigente data da revisão de 2006 e flui pelo SINAN Net (2007+) e Sinan Online (2014+), com dicionário de dados LTA próprio. A classificação final variou ao longo do tempo entre formas clínicas (cutânea, mucocutânea, cutânea difusa/disseminada). O registro histórico concentra-se em áreas rurais endêmicas (Amazônia Legal, Centro-Oeste e Nordeste), mas a expansão periurbana, os ecoturismos e o lazer em áreas endêmicas prescrevem vigilância permanente, particularmente em trabalhadores rurais (floresta, agropecuária, extrativismo).

Aplicações analíticas: coeficiente de detecção anual por 100 mil habitantes, distribuição por forma clínica, proporção de casos com comprometimento mucoso (maior gravidade), perfil ocupacional via CBO, acompanhamento de abandono de tratamento (possível dado da coluna `evolucao`) e mapeamento de recrudescentes endêmicos.

### Cobertura observada

- Índice do FTP (2026-10): 26 arquivos, de 2000 a 2025, 1 UF(s) com arquivos, última atualização em 2026-09-14.
- Conversão local de amostras (5 arquivo(s) Parquet, de 2000 a 2025), feita em 2026-11-16 com o `datasus-fetcher` 0.19.0: serve de base ao esquema de referência. Períodos fora das amostras podem ter colunas que não aparecem aqui.

### Variáveis de uso mais frequente (resumo da versão anterior desta página)

| Coluna (DBF) | Tipo / Formato | Descrição |
|---|---|---|
| `TP_NOT` | String / Inteiro | Tipo de notificação (2 - Individual) |
| `ID_AGRAVO` | String | Agravo notificado (LTA — CID-10 B55.1) |
| `DT_NOTIF` | Data (`AAAAMMDD`) | Data da notificação (campo-chave) |
| `SEM_NOT` | Inteiro (`AAAASS`) | Semana epidemiológica da notificação |
| `NU_ANO` | Inteiro | Ano de notificação |
| `SG_UF_NOT` | String (2) | UF do município de notificação |
| `ID_MUNICIP` | String (6/7) | Código IBGE do município de notificação |
| `ID_UNIDADE` | String (7) | CNES da unidade notificadora |
| `DT_SIN_PRI` | Data (`AAAAMMDD`) | Data de início dos sintomas (lesão cutânea/mucosa) |
| `SEM_PRI` | Inteiro (`AAAASS`) | Semana epidemiológica de início dos sintomas |
| `CS_SEXO` | String (1) | Sexo (M/F/I) — forte predominância de homens em áreas ocupacionais |
| `NU_IDADE_N` | Inteiro composto | Idade com dígito de unidade na primeira posição |
| `CS_RACA` | Inteiro | Raça/cor (1-Branca ... 5-Indígena, 9-Ignorado) |
| `ID_OCUPA_C` | String (6) | Ocupação do paciente, código CBO (trabalhadores rurais predominantes) |
| `ID_MN_RESI` | String (6/7) | Município de residência (IBGE) |
| `DT_INVEST` | Data (`AAAAMMDD`) | Data da investigação |
| `CLASSI_FIN` | Inteiro | Classificação final (1 - Confirmado, 5 - Descartado; dicionário específico do agravo) |
| `CRITERIO` | Inteiro | Critério de confirmação (1 - Laboratorial, 2 - Clínico-epidemiológico, 3 - Em investigação) |
| `EVOLUCAO` | Inteiro | Evolução (1 - Cura, 2 - Abandono, 3 - Óbito por LTA, 4 - Óbito por outras causas, 5 - Transferência, 6 - Mudança de diagnóstico) |
| `DT_OBITO` | Data (`AAAAMMDD`) | Data do óbito |
| `DT_ENCERRA` | Data (`AAAAMMDD`) | Data de encerramento do caso |
| `HOSPITAL` | Inteiro | Hospitalização (1 - Sim, 2 - Não, 9 - Ignorado) |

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
| `codigo_municipio_notificacao` | `ID_MUNICIP` | texto | Município de Notificação. | — | — |
| `codigo_unidade_notificadora` | `ID_UNIDADE` | texto | Unidade de saúde ou outra fonte notificadora. | — | — |
| `data_notificacao` | `DT_NOTIFIC` | data | Data da Notificação. Data de preenchimento da ficha de notificação. | — | — |
| `codigo_raca_cor` | `CS_RACA` | texto | Raça/Cor. Considera-se cor ou raça declarada pela pessoa. 1. branca 2. preta 3. amarela (pessoa que se declarou de raça amarela) 4. parda (pessoa que se declarou mulata, cabocla, cafuza, mameluca ou mestiça de preto com pessoa de outra cor ou raça) 5. indígena (pessoa que se declarou indígena ou índia). | — | — |
| `codigo_escolar` | `CS_ESCOLAR` | texto | Escolaridade do paciente (formato do SINAN-Windows) (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `ano_notificacao` | `NU_ANO` | inteiro | (campo interno). Ano da notificação. | — | — |
| `semana_epidemiologica_notificacao` | `SEM_NOT` | texto | Semana epidemiológic a da notificação (campo interno). | — | — |
| `codigo_uf_notificacao` | `SG_UF_NOT` | texto | UF de Notificação. Sigla da Unidade Federativa onde está localizada a unidade de saúde (ou outra fonte notificadora) que realizou a notificação. A sigla é uma variável que está associada ao código na tabela. | — | — |
| `codigo_regional_notificacao` | `ID_REGIONA` | texto | (campo interno). Regional de saúde onde está localizado o município da unidade de saúde ou outra fonte notificadora. | — | — |
| `data_diagnostico` | `DT_DIAG` | data | Data dos primeiros sintomas / Diagnóstico. Data dos primeiros sintomas do caso de agravo agudo. Data do diagnóstico do caso de agravo crônico e DRTs Data do acidente nos acidentes da saúde do trabalhador. | — | — |
| `semana_epidemiologica_primeiros_sintomas` | `SEM_PRI` | texto | Semana epidemiológic a dos primeiros sintomas/ diagnósticos. (campo interno). | — | — |
| `ano_nascimento` | `ANO_NASC` | inteiro | Ano de nascimento do paciente (campo do SINAN-Windows) (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `numero_idade` | `NU_IDADE` | texto | Idade do paciente (formato do SINAN-Windows) (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `sexo` | `CS_SEXO` | texto | Sexo. M- Masculino F- Feminino I- Ignorado. | — | — |
| `codigo_municipio_residencia` | `ID_MN_RESI` | texto | Município de residência. | — | — |
| `codigo_uf_residencia` | `SG_UF` | texto | UF. Sigla da Unidade Federada de residência do paciente por ocasião da notificação. A sigla é uma variável que está associada ao código na tabela. | — | — |
| `codigo_pais_residencia` | `ID_PAIS` | texto | País (se residente fora do Brasil). | — | — |
| `id_dg_not` | `ID_DG_NOT` | texto | Código (tipo, identificação ou classificação) registrado na ficha de Leishmaniose Tegumentar Americana (`ID_DG_NOT`); o dicionário consultado não define o campo isoladamente. | — | — |
| `id_ev_not` | `ID_EV_NOT` | texto | Código (tipo, identificação ou classificação) registrado na ficha de Leishmaniose Tegumentar Americana (`ID_EV_NOT`); o dicionário consultado não define o campo isoladamente. | — | — |
| `data_investigacao_anterior` | `ANT_DT_INV` | data | Data da investigação. | — | — |
| `id_ocupaca` | `ID_OCUPACA` | texto | Código (tipo, identificação ou classificação) registrado na ficha de Leishmaniose Tegumentar Americana (`ID_OCUPACA`); o dicionário consultado não define o campo isoladamente. | — | — |
| `cli_cutane` | `CLI_CUTANE` | texto | Presença de lesão Cutânea. Informar o tipo de lesão que o paciente apresenta. | — | — |
| `cli_mucosa` | `CLI_MUCOSA` | texto | Presença de lesão mucosa. Informar o tipo de lesão que o paciente apresenta. | — | — |
| `cli_cut_di` | `CLI_CUT_DI` | texto | Manifestação clínica registrada na ficha de Leishmaniose Tegumentar Americana (`CLI_CUT_DI`); o dicionário consultado não define o campo isoladamente. | — | — |
| `cli_cicatr` | `CLI_CICATR` | texto | Em caso de presença de lesão Mucosa, há presença de cicatrizes cutâneas. Informar se há presença de cicatriz cutânea em casos de presença de lesão mucosa. | — | — |
| `lab_parasi` | `LAB_PARASI` | texto | Parasitológico Direto. Informar o resultado do exame do parasitológico direto. | — | — |
| `lab_irm` | `LAB_IRM` | texto | IRM. Informar o resultado do IRM (Intradermoreação de Montenegro). | — | — |
| `lab_histop` | `LAB_HISTOP` | texto | Histopatologia. Informar o resultado do exame histopatológico. | — | — |
| `clas_tipo` | `CLAS_TIPO_` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `clas_forma` | `CLAS_FORMA` | texto | Forma Clínica. Informar a forma clínica. | — | — |
| `data_inic_tr` | `DT_INIC_TR` | data | Data do Início do Tratamento. Informar a data do início do tratamento. | — | — |
| `tra_droga` | `TRA_DROGA_` | texto | Droga Inicial Administrada. Informar o medicamento prescrito para o tratamento inicial. | — | — |
| `tra_peso` | `TRA_PESO` | texto | Peso. Informar o peso do paciente em Kg. | — | — |
| `tra_dose` | `TRA_DOSE` | texto | Dose Prescrita em mg/kg/dia Sb+5. Informar a dose prescrita para o tratamento do paciente. | — | — |
| `tra_ampola` | `TRA_AMPOLA` | texto | Nº Total de Ampolas Prescritas. Informar o número total de ampolas prescritas no tratamento inicial. | — | — |
| `tra_outra` | `TRA_OUTRA_` | texto | Dado do inquérito/tratamento de tracoma (`TRA_OUTRA_`). | — | — |
| `ento_local` | `ENTO_LOCAL` | texto | Dado da investigação entomológica ou ambiental na ficha de Leishmaniose Tegumentar Americana (`ENTO_LOCAL`). | — | — |
| `ento_exist` | `ENTO_EXIST` | texto | Dado da investigação entomológica ou ambiental na ficha de Leishmaniose Tegumentar Americana (`ENTO_EXIST`). | — | — |
| `ento_exi_1` | `ENTO_EXI_1` | texto | Dado da investigação entomológica ou ambiental na ficha de Leishmaniose Tegumentar Americana (`ENTO_EXI_1`). | — | — |
| `ento_exi_2` | `ENTO_EXI_2` | texto | Dado da investigação entomológica ou ambiental na ficha de Leishmaniose Tegumentar Americana (`ENTO_EXI_2`). | — | — |
| `ento_exi_3` | `ENTO_EXI_3` | texto | Dado da investigação entomológica ou ambiental na ficha de Leishmaniose Tegumentar Americana (`ENTO_EXI_3`). | — | — |
| `ento_exi_4` | `ENTO_EXI_4` | texto | Dado da investigação entomológica ou ambiental na ficha de Leishmaniose Tegumentar Americana (`ENTO_EXI_4`). | — | — |
| `ento_proxi` | `ENTO_PROXI` | texto | Dado da investigação entomológica ou ambiental na ficha de Leishmaniose Tegumentar Americana (`ENTO_PROXI`). | — | — |
| `ento_flebo` | `ENTO_FLEBO` | texto | Dado da investigação entomológica ou ambiental na ficha de Leishmaniose Tegumentar Americana (`ENTO_FLEBO`). | — | — |
| `ento_intra` | `ENTO_INTRA` | texto | Dado da investigação entomológica ou ambiental na ficha de Leishmaniose Tegumentar Americana (`ENTO_INTRA`). | — | — |
| `ento_perid` | `ENTO_PERID` | texto | Dado da investigação entomológica ou ambiental na ficha de Leishmaniose Tegumentar Americana (`ENTO_PERID`). | — | — |
| `ento_extra` | `ENTO_EXTRA` | texto | Dado da investigação entomológica ou ambiental na ficha de Leishmaniose Tegumentar Americana (`ENTO_EXTRA`). | — | — |
| `ento_cao` | `ENTO_CAO` | texto | Dado da investigação entomológica ou ambiental na ficha de Leishmaniose Tegumentar Americana (`ENTO_CAO`). | — | — |
| `ento_equin` | `ENTO_EQUIN` | texto | Dado da investigação entomológica ou ambiental na ficha de Leishmaniose Tegumentar Americana (`ENTO_EQUIN`). | — | — |
| `ento_outro` | `ENTO_OUTRO` | texto | Dado da investigação entomológica ou ambiental na ficha de Leishmaniose Tegumentar Americana (`ENTO_OUTRO`). | — | — |
| `ento_anima` | `ENTO_ANIMA` | texto | Dado da investigação entomológica ou ambiental na ficha de Leishmaniose Tegumentar Americana (`ENTO_ANIMA`). | — | — |
| `ento_captu` | `ENTO_CAPTU` | texto | Dado da investigação entomológica ou ambiental na ficha de Leishmaniose Tegumentar Americana (`ENTO_CAPTU`). | — | — |
| `ento_trans` | `ENTO_TRANS` | texto | Dado da investigação entomológica ou ambiental na ficha de Leishmaniose Tegumentar Americana (`ENTO_TRANS`). | — | — |
| `ento_inset` | `ENTO_INSET` | texto | Dado da investigação entomológica ou ambiental na ficha de Leishmaniose Tegumentar Americana (`ENTO_INSET`). | — | — |
| `con_classi` | `CON_CLASSI` | texto | Classificação da forma clínica. | — | — |
| `con_criter` | `CON_CRITER` | texto | Dado de conclusão do caso na ficha de Leishmaniose Tegumentar Americana (`CON_CRITER`): classificação, critério de confirmação, local provável de infecção ou evolução. | — | — |
| `con_auto_u` | `CON_AUTO_U` | texto | Dado de conclusão do caso na ficha de Leishmaniose Tegumentar Americana (`CON_AUTO_U`): classificação, critério de confirmação, local provável de infecção ou evolução. | — | — |
| `con_auto_m` | `CON_AUTO_M` | texto | Dado de conclusão do caso na ficha de Leishmaniose Tegumentar Americana (`CON_AUTO_M`): classificação, critério de confirmação, local provável de infecção ou evolução. | — | — |
| `con_import` | `CON_IMPORT` | texto | Dado de conclusão do caso na ficha de Leishmaniose Tegumentar Americana (`CON_IMPORT`): classificação, critério de confirmação, local provável de infecção ou evolução. | — | — |
| `con_uf` | `CON_UF` | texto | Dado de conclusão do caso na ficha de Leishmaniose Tegumentar Americana (`CON_UF`): classificação, critério de confirmação, local provável de infecção ou evolução. | — | — |
| `con_pais` | `CON_PAIS` | texto | Dado de conclusão do caso na ficha de Leishmaniose Tegumentar Americana (`CON_PAIS`): classificação, critério de confirmação, local provável de infecção ou evolução. | — | — |
| `con_munici` | `CON_MUNICI` | texto | Dado de conclusão do caso na ficha de Leishmaniose Tegumentar Americana (`CON_MUNICI`): classificação, critério de confirmação, local provável de infecção ou evolução. | — | — |
| `con_doenca` | `CON_DOENCA` | texto | Dado de conclusão do caso na ficha de Leishmaniose Tegumentar Americana (`CON_DOENCA`): classificação, critério de confirmação, local provável de infecção ou evolução. | — | — |
| `con_evoluc` | `CON_EVOLUC` | texto | Dado de conclusão do caso na ficha de Leishmaniose Tegumentar Americana (`CON_EVOLUC`): classificação, critério de confirmação, local provável de infecção ou evolução. | — | — |
| `data_obito_conclusao` | `CON_DT_OBI` | data | Dado de conclusão do caso na ficha de Leishmaniose Tegumentar Americana (`CON_DT_OBI`): classificação, critério de confirmação, local provável de infecção ou evolução. | — | — |
| `data_encerramento_conclusao` | `CON_DT_ENC` | data | Dado de conclusão do caso na ficha de Leishmaniose Tegumentar Americana (`CON_DT_ENC`): classificação, critério de confirmação, local provável de infecção ou evolução. | — | — |
| `tipo_notificacao` | `TP_NOT` | texto | Tipo de Notificação. Identifica o tipo da notificação. | — | — |
| `codigo_agravo` | `ID_AGRAVO` | texto | Agravo. Tabela de agravos do sistema com códigos (classificação internacional de doenças –CID 10) e nomes dos agravos classificados como notificação compulsória ( nacional, estadual ou municipal) e as síndromes ( febre hemorragia aguda;respiratória aguda; diarréia aguda; sanguinolenta;. | — | — |
| `semana_epidemiologica_diagnostico` | `SEM_DIAG` | texto | Semana epidemiológica dos primeiros sintomas/ diagnósticos. (campo interno). Semanas do calendário epidemiológico padronizado. | — | — |
| `codigo_idade` | `NU_IDADE_N` | texto | Idade. A composição da variável obedece o seguinte critério: 1o. | — | — |
| `idade_unidade` | `IDADE_UNIDADE` | texto | Unidade da idade (`minutos`, `horas`, `dias`, `meses` ou `anos`), derivada de `NU_IDADE_N` (ou `NU_IDADE`, nos arquivos antigos); nula se a idade é ignorada ou impossível. | — | — |
| `idade_quantidade` | `IDADE_QUANTIDADE` | inteiro | Quantidade da idade na unidade de `idade_unidade`, derivada de `NU_IDADE_N` (ou `NU_IDADE`, nos arquivos antigos); com o prefixo de 100 anos ou mais já vem somada (unidade `anos`). Nula se a idade é ignorada ou impossível. | — | — |
| `idade_anos` | `IDADE_ANOS` | inteiro | Anos completos, derivados de `NU_IDADE_N` (ou `NU_IDADE`, nos arquivos antigos): a quantidade quando a unidade é `anos`, 0 para unidades menores. Nulo se a idade é ignorada ou impossível. | anos | — |
| `codigo_gestante` | `CS_GESTANT` | texto | Gestante. Gestante 1. 1º Trimestre 2. 2º Trimestre 3. 3º Trimestre 4. Idade gestacional ignorada 5. Não 6. Não se aplica 9. Ignorado. | — | — |
| `codigo_escolaridade` | `CS_ESCOL_N` | texto | Escolaridade. 43 Analfabeto 1. 1ª a 4ª série incompleta do EF 2. 4ª série completa do EF ( antigo 1° grau) 3. 5ª à 8ª série incompleta do EF (antigo ginásio ou 1° grau) 4. Ensino fundamental completo (antigo ginásio ou 1° grau) 5. Ensino médio incompleto (antigo colegial ou 2° grau) 6. Ensino médio completo (antigo colegial ou 2° grau) 7. Educação superior incompleta 8. Educação superior completa 9. Ignorado 10. N... | — | — |
| `codigo_regional_residencia` | `ID_RG_RESI` | texto | (campo interno). Regional de saúde onde está localizado o município de residência do paciente por ocasião da notificação. | — | — |
| `codigo_duplicidade` | `NDUPLIC_N` | texto | Não Listar/ Não Contar. 0 ou branco – Não identificado 1 – Não é duplicidade (não listar) 2 – Duplicidade (não contar). | — | — |
| `data_digitacao` | `DT_DIGITA` | data | Data de digitação. Data de Digitação da primeira inclusão da notificação no sistema. | — | — |
| `data_transferencia_unidade` | `DT_TRANSUS` | data | Data de transferência da unidade de saúde. Data de Transferência do registro da Unidade de Saúde para do nível superior do sistema. | — | — |
| `data_transferencia_distrito_municipal` | `DT_TRANSDM` | data | Data de transferência do distrito municipal. Data de Transferência do registro do Distrito Municipal para do nível superior do sistema. | — | — |
| `data_transferencia_secretaria_municipal` | `DT_TRANSSM` | data | Data de transferência da secretaria municipal de saúde. Data de Transferência do registro da secretaria municipal para do nível superior do sistema. | — | — |
| `data_transferencia_regional_municipal` | `DT_TRANSRM` | data | Data de transferência da regional municipal. Data de Transferência do registro da Regional Municipal para do nível superior do sistema. | — | — |
| `data_transferencia_regional_saude` | `DT_TRANSRS` | data | Data de transferência da regional de saúde. Data de Transferência do registro da Regional de Saúde para do nível superior do sistema. | — | — |
| `data_transferencia_secretaria_estadual` | `DT_TRANSSE` | data | Data de transferência da secretaria estadual de saúde. Data de Transferência do registro da Secretaria Estadual para do nível superior do sistema. | — | — |
| `numero_lote_vertical` | `NU_LOTE_V` | texto | Número do lote vertical. Descrever aqui a estrutura da composição do número do lote. | — | — |
| `numero_lote_horizontal` | `NU_LOTE_H` | texto | Número do lote horizontal. | — | — |
| `codigo_flxret` | `CS_FLXRET` | texto | Fluxo de retorno. Identifica se o registro está habilitado ou foi enviado pelo fluxo de retorno para o município de residência. | — | — |
| `flxrecebi` | `FLXRECEBI` | texto | Recebida por fluxo de retorno (campo interno). Colocar a estrutura do nº atribuído pelo sistema. | — | — |
| `migrado_w` | `MIGRADO_W` | texto | Identifica migração (campo interno). Identifica se o registro é oriundo da rotina de migração da base Windows. | — | — |
| `data_investigacao` | `DT_INVEST` | data | Data da Investigação. Informe a Data de início da investigação do caso. | — | — |
| `codigo_ocupacao` | `ID_OCUPA_N` | texto | Ocupação. Nomes e códigos das ocupações e ramos de atividades da tabela correspondente. | — | — |
| `cli_co_hiv` | `CLI_CO_HIV` | texto | Co-infecção HIV. Informar se o paciente apresenta co-infecção LTA/HIV. | — | — |
| `cla_tipo_n` | `CLA_TIPO_N` | texto | Tipo de Entrada. Informar o tipo de entrada do caso. | — | — |
| `tra_outr_n` | `TRA_OUTR_N` | texto | Outra Droga Utilizada, na Falência do Tratamento Inicial. Informar qual droga foi utilizada na falência do tratamento inicial. | — | — |
| `codigo_criterio_confirmacao` | `CRITERIO` | texto | Critério de confirmação. Informar o critério de confirmação. | — | — |
| `con_class` | `CON_CLASS_` | texto | Classificação epidemiológica. | — | — |
| `codigo_autoctone` | `TPAUTOCTO` | texto | O caso é Autóctone de residência?. Indica se o caso é autóctone do município de residência. | — | — |
| `codigo_uf_infeccao` | `COUFINF` | texto | UF (provável da fonte de infecção). Sigla da unidade federada onde o paciente foi provavelment e infectado. | — | — |
| `codigo_pais_infeccao` | `COPAISINF` | texto | País (provável da fonte de infecção). País onde o paciente foi provavelmente infectado. | — | — |
| `codigo_municipio_infeccao` | `COMUNINF` | texto | Município (provável da fonte de infecção). Código do município onde o paciente foi provavelmente infectado. O nome está associado ao código na tabela de municípios. | — | — |
| `codigo_doenca_trabalho` | `DOENCA_TRA` | texto | Doença relacionada ao Trabalho. Informar se a doença está relacionada ao ambiente de trabalho do paciente. | — | — |
| `codigo_evolucao` | `EVOLUCAO` | texto | Evolução do caso. Informar a evolução do caso. | — | — |
| `data_obito` | `DT_OBITO` | data | Data do Óbito. Informar a data do óbito. | — | — |
| `data_encerramento` | `DT_ENCERRA` | data | Data do Encerramento. Informar a data do encerramento do caso. | — | — |
| `numero_lote_i` | `NU_LOTE_I` | texto | Transferência vertical da investigação. Descrever aqui a estrutura da composição do número do lote. | — | — |
| `data_desc1` | `DT_DESC1` | data | Informações complementares e observações Data de deslocamento 1. informar data de deslocamento 1. | — | — |
| `data_desc2` | `DT_DESC2` | data | Informações complementares e observações Data de deslocamento 2. informar data de deslocamento 2. | — | — |
| `data_desc3` | `DT_DESC3` | data | Informações complementares e observações Data de deslocamento 3. informar data de deslocamento 3. | — | — |
| `codigo_uf_des1` | `CO_UF_DES1` | texto | Informações complementares e observações UF deslocamento 1. 1. | — | — |
| `codigo_uf_des2` | `CO_UF_DES2` | texto | Informações complementares e observações UF deslocamento 2. 2. | — | — |
| `codigo_uf_des3` | `CO_UF_DES3` | texto | Informações complementares e. 3. | — | — |
| `mun_des1` | `MUN_DES1` | texto | Informações complementares e observações Município deslocamento 1. mento_1. | — | — |
| `mun_des2` | `MUN_DES2` | texto | Informações complementares e observações Município deslocamento 2. mento_2. | — | — |
| `mun_des3` | `MUN_DES3` | texto | Informações complementares e observações Município deslocamento 3. mento_3. | — | — |
| `pa_des1` | `PA_DES1` | texto | Informações complementares e observações País deslocamento 1. o_1. | — | — |
| `pa_des2` | `PA_DES2` | texto | Informações complementares e observações País deslocamento 2. o_2. | — | — |
| `pa_des3` | `PA_DES3` | texto | Informações complementares e observações País deslocamento. o_3. | — | — |
| `sigla_uf_arquivo` | `sigla_uf_arquivo` | texto | UF do arquivo de origem no FTP (sigla em minúsculas, ou br para arquivos nacionais), gravada pelo conversor. | — | — |

## No lake

- **Dataset no lake:** `datasus/sinan-ltan`, particionado por `ano` (diretórios `chave=valor`). A UF do arquivo de origem vai na coluna `sigla_uf_arquivo` (as linhas do período saem ordenadas por ela) e o nome do arquivo bruto, na coluna `_origem`; os arquivos de uma mesma partição compartilham um Parquet.
- **Chave:** sem chave natural declarada. Nenhuma combinação de colunas foi conferida como única nas amostras; para tirar duplicatas, defina a chave por consulta (ver Cuidados de uso).
- **Tipos nas amostras** (número de colunas): data: 5, inteiro: 2, texto: 108.
- **Transformações do conversor** (`datasus-fetcher` 0.19.0, `wrangle_datasus` e `LakeConverter`): nomes de coluna em minúsculas; textos aparados (espaços das pontas saem); valores de preenchimento (texto vazio, `NA`, `null`, `None` e códigos como `999999` e `00000000`, conforme a lista `SENTINEL_NULLS` do pacote) viram nulo; colunas de código (CID, CNES, município, procedimento, CEP, número de AIH e semelhantes) ficam como texto, preservando zeros à esquerda; colunas de data no formato `AAAAMMDD` viram data (valores inválidos interrompem a conversão em vez de virarem nulo); valores monetários com casas decimais ficam como decimal exato; registros marcados como excluídos no DBF são descartados; arquivos DBC sem nenhuma linha passam pela mesma limpeza dos demais (desde a 0.25.2; até a 0.25.1 saíam sem a limpeza).
- **Colunas renomeadas por colidir com partição** (SINAN): `UF` vira `uf_hospital`.
- **Esquema de referência:** `sinan-ltan.schema.json`, gerado por conversão local de amostras. Tipos listados com mais de um valor variam entre partições.

## Cuidados de uso

<!-- gerado:epocas -->
- **Rótulo por época:** nestas colunas o código muda de sentido com o tempo, e a tabela de cada período está em [`dominio-epocas`](dominio-epocas.md). Fora dos períodos abaixo a linha fica sem rótulo, de propósito.
  - `codigo_pais_residencia`: de 2007 em diante (`dominio-sinan/paisnet`). Sem rótulo no dado em 2000 a 2006.
<!-- /gerado:epocas -->
- **Autóctone (`codigo_autoctone`):** rotulado. "Não" comparáveis: 42.601, 24,2% com infecção na residência; "Sim" ou "Não" com municípios diferentes: 32.731, 98,6% deles "Não". Os "Não" com infecção na residência contradizem o rótulo. Para decidir autoctonia, compare `codigo_municipio_infeccao` com `codigo_municipio_residencia`.
- a completude dos resultados laboratoriais é frequentemente insuficiente — boa parte dos casos é confirmado por critério clínico-epidemiológico (`CRITERIO = 2`); volume considerável por ano (~38,8 MB em 26 consolidações), pois a LTA é endêmica em dezenas de países municipais, sobretudo no Norte e Centro-Oeste; a ausência de arquivos `PRELIM` no inventário atual para este agravo (ver `quantilica datasus list sinan-ltan`) recomenda o uso dos FINAIS como fonte principal. (texto da versão anterior desta página; não reconferido nesta revisão.)
- **Tipo que varia entre períodos:** `tra_peso`, `tra_ampola`, `dt_transrm`, `nu_lote_v`, `nu_lote_h` aparecem com mais de um tipo nas amostras (por exemplo, inteiro em alguns períodos e texto em outros); leia a coluna `Tipo` do dicionário e converta explicitamente antes de empilhar períodos. Evidência: conversão local de amostras em 2026-11-16, `datasus-fetcher` 0.19.0.
- **Colunas que não existem em todo o período:** 89 colunas aparecem só em parte das amostras (a coluna `Período` do dicionário dá o intervalo amostrado); consultas sobre vários períodos devem tolerar colunas ausentes (ex.: `pl.scan_parquet(..., missing_columns="insert")` ou `diagonal_relaxed`). Evidência: conversão local de amostras em 2026-11-16, `datasus-fetcher` 0.19.0.
- **Dado pessoal:** as colunas listadas em `dados_pessoais` no cabeçalho são o inventário por nome de coluna; atributos demográficos e territoriais (sexo, raça/cor, idade, município de residência) não entram na lista, mas combinados podem identificar uma pessoa.

## Exemplos

### Consulta sobre o lake (polars)

Quantas fichas foram notificadas por ano e UF de notificação?

```python
from pathlib import Path

import polars as pl

arquivos = sorted(Path("lake/datasus/sinan-ltan").glob("**/*.parquet"))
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
datasus-fetcher list sinan-ltan

# baixa um recorte, com a documentação oficial e as tabelas auxiliares (`--dry-run` só lista)
datasus-fetcher sync sinan-ltan -o ./data --start 2020 --end 2024 --regions br --docs --aux

# converte o que foi baixado para o lake (Parquet particionado)
datasus-fetcher convert -i ./data -o ./lake --dataset sinan-ltan
```

## Referências

- **Servidor FTP do DATASUS**: `ftp://ftp.datasus.gov.br/dissemin/publicos/SINAN/DADOS/FINAIS` e `.../SINAN/DADOS/PRELIM`
- **Portal de Transferência de Arquivos do DATASUS**: https://datasus.saude.gov.br/transferencia-de-arquivos/
- **TabNet DATASUS**: https://datasus.saude.gov.br/informacoes-de-saude-tabnet/
- **Portal SINAN — Leishmaniose Tegumentar Americana**: https://portalsinan.saude.gov.br/leishmaniose-tegumentar-americana
- **Dicionário de Dados LTA v5 (SINAN NET)**: http://portalsinan.saude.gov.br/images/documentos/Agravos/Leishmaniose%20Tegumentar%20Americana/DIC_DADOS_LTA_v5.pdf
- **Portaria GM/MS nº 204/2016** e **Guia de Vigilância em Saúde (SVSA/MS)** — capítulo Leishmanioses
- **PCDaS/Fiocruz — SINAN**: https://pcdas.icict.fiocruz.br/conteudo/tecnico/sinan
