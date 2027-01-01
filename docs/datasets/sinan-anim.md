---
dataset:
  id: sinan-anim
  fonte: datasus
  titulo: Acidente por Animais Peçonhentos
  resumo: 'Acidente por Animais Peçonhentos do DATASUS: uma ficha de notificação/investigação
    de acidente por Animais Peçonhentos.'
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
  unidade: uma ficha de notificação/investigação de acidente por Animais Peçonhentos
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
    colunas: 79
  unidades_de_medida: null
  dados_pessoais:
  - coluna: ano_nasc
    categoria: ano de nascimento
  eras: []
  revisado_em: '2026-11-16'
  versao_fetcher: 0.19.0
---

# Acidente por Animais Peçonhentos (`sinan-anim`)

## Resumo

O `sinan-anim` contém os microdados das notificações de acidentes por animais peçonhentos (CID-10 X20-X29) registrados no Sistema de Informação de Agravos de Notificação (SINAN). Cada registro representa a ficha individual de notificação de um acidente por serpente (botrópico, crotálico, elapídico, laquético), aranha (foneutrismo/loxoscelismo/latrodectismo), escorpião, lagarta (lonomia), abelha ou outro animal peçonhento, digitada no SINAN Net/Sinan Online. O agravo é de notificação compulsória e é um dos maiores volumes do SINAN, pois os acidentes escorpiônicos no Brasil superam 150 mil casos por ano na atualidade.

## Ficha técnica

<!-- gerado:ficha -->

## Origem e coleta

- **Arquivos preliminares:** Sim (diretório `PRELIM`)
- **Documentação oficial no FTP:** `/dissemin/publicos/SINAN/DOCS`
- **Tabelas auxiliares no FTP:** `/dissemin/publicos/SINAN/AUXILIAR`

### Diretórios e Padrões de Arquivos (`meta.py`)

| Diretório FTP (`dir`) | Prefixo (`filename_prefix`) | Padrão (`filename_pattern`) | Extensão | Preliminar |
|---|---|---|---|---|
| `/dissemin/publicos/SINAN/DADOS/FINAIS` | `ANIM` | UF + AA (2 dígitos; na prática consolidações `BR` anuais) | `dbc` | Não |
| `/dissemin/publicos/SINAN/DADOS/PRELIM` | `ANIM` | UF + AA (2 dígitos) | `dbc` | Sim |

### Nomenclatura e Armazenamento Local

- **No servidor FTP (`ftp.datasus.gov.br`)**: exemplo real `ANIMBR07.dbc` — prefixo `ANIM`, `BR` (consolidação nacional) e `07` (ano 2007), até `ANIMBR22.dbc` (2022); os anos recentes ficam em `PRELIM` (ex.: `ANIMBR26.dbc`).
- **No armazenamento local do `datasus-fetcher`**: `data/sinan-anim/<AAAA>/sinan-anim_<AAAA>-<uf>@<AAAAMMDD>.dbc`, por exemplo `data/sinan-anim/2024/sinan-anim_2024-br@20261016.dbc` (o sufixo `@AAAAMMDD` é a data do arquivo no FTP; arquivos preliminares levam `-preliminar` no nome do dataset).
- **Documentação e Tabelas Auxiliares associadas**: em `SINAN/DOCS`: `Docs_TAB_SINAN.zip` e os PDFs de acesso/conversão/tabulação (`POP_I`, `POP_II`, `POP_III`); em `SINAN/AUXILIAR`: `TAB_SINANNET.zip`, `TAB_SINANONLINE.zip` e `POPT_Estimativa_TCU_2019_Sinan.zip`.

## Conteúdo

A vigilância dos acidentes por animais peçonhentos é gerida pela SVSA/MS com o programa de saneamento e controle de peçonhentos: serpentes (*Bothrops*, *Crotalus durissus*, *Micrurus*, *Lachesis*), aranhas (*Phoneutria*, *Loxosceles*, *Latrodectus*), escorpiões (sobretudo o *Tityus serrulatus* em expansão urbana), lagartas (*Lonomia obliqua*), abelhas e outros artrópodes. As notificações humanas — de grande impacto sanitário, sobretudo na população urbana em expansão do escorpionismo — são compulsórias desde a Portaria SVS/MS nº 5/2006 e permanecem na lista nacional consolidada (Portaria GM/MS nº 204/2016). A notificação usa ficha própria, notificação individual de acidente por animal peçonhento (ficha `Animais_Peconhentos_v5`), de interesse nacional.

O evento gerador é a ficha de acidente por animais peçonhentos, que registra o tipo de animal (1-Serpente, 2-Aranha, 3-Escorpião, 4-Lagarta, 5-Abelha, 6-Outros), tipo de serpente (botrópico, crotálico, elapídico, laquético e não peçonhenta); aranha (foneutrismo, loxoscelismo, latrodectismo, outra); manifestações locais e sistêmicas, tempo de coagulação e soroterapia — o caso confirmado é definido por evidências clínicas de envenenamento, independentemente da identificação do animal. A unidade de análise é o acidente notificado individualmente (não o atendimento de soroterapia em si, registrado na internação).

A série de 2007 em diante coincide com a expansão da notificação obrigatória e do conhecimento (decada 2007 unluvutitlus): os acidentes explosivos nos anos 2010-2020 em zoneamento urbano — escorpões (*Tityus serrulatus* sinte e tipo presente) — são mais notados emuther Télba-água municípios das regiões Sudeste e Norte; no ambiente rural, as serpentes ainda predominam em trabalhador rural (CBO grandes grupos agropastoris). O OGMB/SINAN foi crescentamente e a base espaço-temporal é sólida para séries de acidentes.

Aplicações analíticas: coeficiente de incidência por 100 mil habitantes, letalidade específica por tipo de acidente (escorpionismo, ofidismo, araneismo e lonomismo), distribuição por parte do corpo picada (local da picada), tempo decorrido picada/atendimento (qualidade da assistência), uso de soroterapia (soro antibotrópico/anticrotálico/antielapídico/antilonômico) e vigilância ocupacional (fichas com campo de relação com trabalho).

### Cobertura observada

- Índice do FTP (2026-10): 20 arquivos, de 2007 a 2026, 1 UF(s) com arquivos, última atualização em 2026-10-29.
- Conversão local de amostras (4 arquivo(s) Parquet, de 2007 a 2026), feita em 2026-11-16 com o `datasus-fetcher` 0.19.0: serve de base ao esquema de referência. Períodos fora das amostras podem ter colunas que não aparecem aqui.

### Variáveis de uso mais frequente (resumo da versão anterior desta página)

| Coluna (DBF) | Tipo / Formato | Descrição |
|---|---|---|
| `TP_NOT` | String / Inteiro | Tipo de notificação (2 - Individual) |
| `ID_AGRAVO` | String | Agravo notificado (Acidente por animais peçonhentos — CID-10 X20-X29) |
| `DT_NOTIF` | Data (`AAAAMMDD`) | Data da notificação (campo-chave) |
| `SEM_NOT` | Inteiro (`AAAASS`) | Semana epidemiológica da notificação |
| `NU_ANO` | Inteiro | Ano de notificação |
| `SG_UF_NOT` | String (2) | UF do município de notificação |
| `ID_MUNICIP` | String (6/7) | Código IBGE do município de notificação |
| `ID_UNIDADE` | String (7) | CNES da unidade notificadora |
| `DT_ACID` | Data (`AAAAMMDD`) | Data do acidente (campo específico da ficha) |
| `CS_SEXO` | String (1) | Sexo (M/F/I) |
| `NU_IDADE_N` | Inteiro composto | Idade com dígito de unidade na primeira posição |
| `CS_RACA` | Inteiro | Raça/cor (1-Branca ... 5-Indígena, 9-Ignorado) |
| `ID_OCUPA_C` | String (6) | Ocupação do paciente, código CBO (trabalhador rural predominante) |
| `DOENCA_TRA` | Inteiro | Relação do acidente com o trabalho (1 - Sim, 2 - Não, 9 - Ignorado) |
| `ID_MN_RESI` | String (6/7) | Município de residência (IBGE) |
| `CLASSI_FIN` | Inteiro | Classificação final do caso (conforme dicionário específico do agravo) |
| `CRITERIO` | Inteiro | Critério de confirmação (conforme dicionário; acidente é estruturalmente clínico) |
| `EVOLUCAO` | Inteiro | Evolução (1 - Cura, 2 - Óbito por acidente, 3 - Óbito por outras causas, 9 - Ignorado) |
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
| `tipo_notificacao` | `TP_NOT` | texto | Tipo de Notificação. Identifica o tipo da notificação. | — | — |
| `codigo_agravo` | `ID_AGRAVO` | texto | Agravo. Tabela de agravos do sistema com códigos (classificação internacional de doenças –CID 10) e nomes dos agravos classificados como notificação compulsória ( nacional, estadual ou municipal) e as síndromes ( febre hemorragia aguda;respiratória aguda; diarréia aguda; sanguinolenta;. | — | — |
| `data_notificacao` | `DT_NOTIFIC` | data | Data da Notificação. Data de preenchimento da ficha de notificação. | — | — |
| `semana_epidemiologica_notificacao` | `SEM_NOT` | texto | Semana epidemiológic a da notificação (campo interno). | — | — |
| `ano_notificacao` | `NU_ANO` | inteiro | (campo interno). Ano da notificação. | — | — |
| `codigo_uf_notificacao` | `SG_UF_NOT` | texto | UF de Notificação. Sigla da Unidade Federativa onde está localizada a unidade de saúde (ou outra fonte notificadora) que realizou a notificação. A sigla é uma variável que está associada ao código na tabela. | — | — |
| `codigo_municipio_notificacao` | `ID_MUNICIP` | texto | Município de Notificação. | — | — |
| `codigo_regional_notificacao` | `ID_REGIONA` | texto | (campo interno). Regional de saúde onde está localizado o município da unidade de saúde ou outra fonte notificadora. | — | — |
| `data_primeiros_sintomas` | `DT_SIN_PRI` | data | Data dos primeiros sintomas / Diagnóstico. | — | — |
| `semana_epidemiologica_primeiros_sintomas` | `SEM_PRI` | texto | Semana epidemiológic a dos primeiros sintomas/ diagnósticos. (campo interno). | — | — |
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
| `data_investigacao` | `DT_INVEST` | data | Data da investigação. data de início da investigação do caso. | — | — |
| `codigo_ocupacao` | `ID_OCUPA_N` | texto | Ocupação. Ocupação do indivíduo que sofreu o agravo. | — | — |
| `ant_dt_aci` | `ANT_DT_ACI` | texto | Data do acidente. Informar o nome do município onde ocorreu o acidente. | — | — |
| `ant_uf` | `ANT_UF` | texto | UF. co_uf_ocorrência. | — | — |
| `ant_munic` | `ANT_MUNIC_` | texto | Município de Ocorrência do Acidente. Informar o nome do município onde ocorreu o acidente. | — | — |
| `ant_tempo` | `ANT_TEMPO_` | texto | Tempo Decorrido Picada/Atendimento. Informar o tempo decorrido entre o acidente e o atendimento. | — | — |
| `ant_loca_1` | `ANT_LOCA_1` | texto | Local da Picada. Informar a localização da picada. | — | — |
| `mcli_local` | `MCLI_LOCAL` | texto | Manifestações locais. Informar se houve manifestações locais. | — | — |
| `cli_dor` | `CLI_DOR` | texto | Se Manifestações. Se manifestações locais. | — | — |
| `cli_edema` | `CLI_EDEMA` | texto | Se Manifestações locais sim, especificar (Edema). Se manifestações locais sim, informar se houve (edema). | — | — |
| `cli_equimo` | `CLI_EQUIMO` | texto | Se Manifestações locais sim, especificar (Equimose). Se manifestações locais sim, informar se houve (equimose). | — | — |
| `cli_necros` | `CLI_NECROS` | texto | Se Manifestações locais sim, especificar (Necrose). Se manifestações locais sim, informar se houve (necrose). | — | — |
| `cli_local` | `CLI_LOCAL_` | texto | Se Manifestações locais sim, especificar (Outras). Se manifestações locais sim, informar se houve (outras). | — | — |
| `cli_loca_1` | `CLI_LOCA_1` | texto | No caso de Outras(especificar). Especificar outras manifestações locais. | — | — |
| `mcli_sist` | `MCLI_SIST` | texto | Manifestações sistêmicas. Informar se houve manifestações sistêmicas. | — | — |
| `cli_neuro` | `CLI_NEURO` | texto | Se manifestações sistêmicas sim, especificar neuroparalíticas (ptose palpebral, turvação visual). | — | — |
| `cli_hemorr` | `CLI_HEMORR` | texto | Se manifestações sistêmicas sim, especificar Hemorrágicas (gengivorragia, outros sangramentos). | — | — |
| `cli_vagais` | `CLI_VAGAIS` | texto | Se manifestações sistêmicas sim, especificar vagais (vômitos/ diarréia). Se manifestações sistêmicas sim, informar se houve manifestações vagais (vômitos/ diarréia). | — | — |
| `cli_miolit` | `CLI_MIOLIT` | texto | Se manifestações sistêmicas sim, especificar miolíticas/ hemolíticas (mialgia, anemia, urina escura). a. | — | — |
| `cli_renal` | `CLI_RENAL` | texto | Se manifestações sistêmicas sim, especificar renais (oligúria/ anúria). Se manifestações sistêmicas sim, informar se houve manifestações renais (oligúria/ anúria). | — | — |
| `cli_outr_2` | `CLI_OUTR_2` | texto | Se manifestações sistêmicas sim, especificar (Outras). Se manifestações sistêmicas sim informar se houve outras. | — | — |
| `cli_outr_3` | `CLI_OUTR_3` | texto | No caso de Outras(especificar). Especificar outras manifestações sistêmicas. | — | — |
| `cli_tempo` | `CLI_TEMPO_` | texto | Tempo de Coagulação. Informar o tempo de coagulação. | — | — |
| `tipo_acident` | `TP_ACIDENT` | texto | Tipo de Acidente. Informar o tipo de acidente segundo o animal responsável pela agressão. | — | — |
| `ani_tipo_1` | `ANI_TIPO_1` | texto | No caso de Outros especificar. Especificar outro animal responsável pela agressão. | — | — |
| `ani_serpen` | `ANI_SERPEN` | texto | Serpente – Tipo de acidente. Informar o tipo de acidente ofídico conforme as manifestações clinicas do envenenamento. | — | — |
| `ani_aranha` | `ANI_ARANHA` | texto | Aranha – Tipo de acidente. Informar o tipo de acidente araneídico conforme as manifestações clinicas do envenenamento. | — | — |
| `ani_lagart` | `ANI_LAGART` | texto | Lagarta – Tipo de acidente. Informar o tipo de acidente conforme as manifestações clinicas do envenenamento. | — | — |
| `tra_classi` | `TRA_CLASSI` | texto | Classificação do Caso. Informar a classificação do caso segundo a gravidade do envenenamento. | — | — |
| `con_sorote` | `CON_SOROTE` | texto | Soroterapia. Informar se foi feita Soroterapia. | — | — |
| `numero_ampolas` | `NU_AMPOLAS` | inteiro | Se soroterapia sim, especificar, número. Informar o número de ampolas aplicadas (soro. | — | — |
| `numero_ampol_1` | `NU_AMPOL_1` | inteiro | Se soroterapia sim, especificar, número de ampolas de soro: anticrotálico (SAC). Informar o número de ampolas aplicadas (soro anticrotálico). | — | — |
| `numero_ampol_8` | `NU_AMPOL_8` | inteiro | Se soroterapia sim, especificar, número de ampolas de soro: antiaracnídico (SAAr). Informar o número de ampolas aplicadas (soro antiaracnídico). | — | — |
| `numero_ampol_6` | `NU_AMPOL_6` | inteiro | Se soroterapia sim, especificar, número de ampolas de soro: antibrotópico- laquético (SABL). Informar o número de ampolas aplicadas (soro antibrotópico-crotálico). | — | — |
| `numero_ampol_4` | `NU_AMPOL_4` | inteiro | Se soroterapia sim, especificar, número de ampolas de soro: antielapídico (SAEL). Informar o número de ampolas aplicadas (soro antielapídico). | — | — |
| `numero_ampo_7` | `NU_AMPO_7` | inteiro | Número ou quantidade registrado na ficha de Acidente por Animais Peçonhentos (`NU_AMPO_7`); o dicionário consultado não define o campo isoladamente. | — | — |
| `numero_ampo_5` | `NU_AMPO_5` | inteiro | Número ou quantidade registrado na ficha de Acidente por Animais Peçonhentos (`NU_AMPO_5`); o dicionário consultado não define o campo isoladamente. | — | — |
| `numero_ampol_9` | `NU_AMPOL_9` | inteiro | Se soroterapia sim, especificar, número de ampolas de soro: antiescorpiônico (SAEsc). Informar o número de ampolas aplicadas (soro antiescorpiônico). | — | — |
| `numero_ampol_3` | `NU_AMPOL_3` | inteiro | Se soroterapia sim, especificar, número. Informar o número de ampolas aplicadas (soro. | — | — |
| `com_loc` | `COM_LOC` | texto | complicações Locais. Informar se houve complicações locais. | — | — |
| `com_secund` | `COM_SECUND` | texto | Se complicações locais Sim, especificar - Infecção Secundária. o. | — | — |
| `com_necros` | `COM_NECROS` | texto | Se complicações locais Sim, especificar - Necrose Extensa. e. | — | — |
| `com_compor` | `COM_COMPOR` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `com_defict` | `COM_DEFICT` | texto | Se complicações locais Sim, especificar - Déficit Funcional. Se complicações locais sim, informar se houve Déficit Funcional. | — | — |
| `com_aputac` | `COM_APUTAC` | texto | Se complicações locais Sim, especificar - Amputação. | — | — |
| `com_sistem` | `COM_SISTEM` | texto | Complicações Sistêmicas. Informar se houve complicações sistêmicas. | — | — |
| `com_renal` | `COM_RENAL` | texto | Se complicações sistêmicas, especificar -. Se complicações sistemicas sim, informar se houve Insuficiência. | — | — |
| `com_edema` | `COM_EDEMA` | texto | Se complicações sistêmicas, especificar - Insuficiência Respiratória/ Edema Pulmonar Agudo. | — | — |
| `com_septic` | `COM_SEPTIC` | texto | Se complicações sistêmicas, especificar - Septicemia. | — | — |
| `com_choque` | `COM_CHOQUE` | texto | Se complicações sistêmicas, especificar - Choque. Se complicações sistêmicas sim, Informar se houve Choque. | — | — |
| `codigo_doenca_trabalho` | `DOENCA_TRA` | texto | Acidente relacionada ao trabalho. Informar se a doença é relacionada ao trabalho. | — | — |
| `codigo_evolucao` | `EVOLUCAO` | texto | Evolução do Caso. | — | — |
| `data_obito` | `DT_OBITO` | data | Data do óbito. | — | — |
| `data_encerramento` | `DT_ENCERRA` | data | Data do encerramento. | — | — |
| `data_digitacao` | `DT_DIGITA` | data | Data de digitação. Data de Digitação da primeira inclusão da notificação no sistema. | — | — |
| `sigla_uf_arquivo` | `sigla_uf_arquivo` | texto | UF do arquivo de origem no FTP (sigla em minúsculas, ou br para arquivos nacionais), gravada pelo conversor. | — | — |

## No lake

- **Dataset no lake:** `datasus/sinan-anim`, particionado por `ano` (diretórios `chave=valor`). A UF do arquivo de origem vai na coluna `sigla_uf_arquivo` (as linhas do período saem ordenadas por ela) e o nome do arquivo bruto, na coluna `_origem`; os arquivos de uma mesma partição compartilham um Parquet.
- **Chave:** sem chave natural declarada. Nenhuma combinação de colunas foi conferida como única nas amostras; para tirar duplicatas, defina a chave por consulta (ver Cuidados de uso).
- **Tipos nas amostras** (número de colunas): data: 5, inteiro: 11, texto: 60.
- **Transformações do conversor** (`datasus-fetcher` 0.19.0, `wrangle_datasus` e `LakeConverter`): nomes de coluna em minúsculas; textos aparados (espaços das pontas saem); valores de preenchimento (texto vazio, `NA`, `null`, `None` e códigos como `999999` e `00000000`, conforme a lista `SENTINEL_NULLS` do pacote) viram nulo; colunas de código (CID, CNES, município, procedimento, CEP, número de AIH e semelhantes) ficam como texto, preservando zeros à esquerda; colunas de data no formato `AAAAMMDD` viram data (valores inválidos interrompem a conversão em vez de virarem nulo); valores monetários com casas decimais ficam como decimal exato; registros marcados como excluídos no DBF são descartados; arquivos DBC sem nenhuma linha passam pela mesma limpeza dos demais (desde a 0.25.2; até a 0.25.1 saíam sem a limpeza).
- **Colunas renomeadas por colidir com partição** (SINAN): `UF` vira `uf_hospital`.
- **Esquema de referência:** `sinan-anim.schema.json`, gerado por conversão local de amostras. Tipos listados com mais de um valor variam entre partições.

## Cuidados de uso

- volume enorme (20 consolidações anuais com ~207 MB) e sazonalidade de pico em estações quentes; o tipo de acidente e o gênero da serpente/aranha podem ficar em branco quando o animal não é identificado — não tratar blank como "outros"; município de residência vs. município de ocorrência do acidente podem divergir (campos específicos da ficha registram UF/localidade de ocorrência); acidentes de trabalho exigem o cruzamento de `DOENCA_TRA` com `ID_OCUPA_C`, como fazem as análises oficiais do Boletim Epidemiológico da SVSA. (texto da versão anterior desta página; não reconferido nesta revisão.)
- **Tipo que varia entre períodos:** `ano_nasc` aparecem com mais de um tipo nas amostras (por exemplo, inteiro em alguns períodos e texto em outros); leia a coluna `Tipo` do dicionário e converta explicitamente antes de empilhar períodos. Evidência: conversão local de amostras em 2026-11-16, `datasus-fetcher` 0.19.0.
- **Dado pessoal:** as colunas listadas em `dados_pessoais` no cabeçalho são o inventário por nome de coluna; atributos demográficos e territoriais (sexo, raça/cor, idade, município de residência) não entram na lista, mas combinados podem identificar uma pessoa.

## Exemplos

### Consulta sobre o lake (polars)

Quantas fichas foram notificadas por ano e UF de notificação?

```python
from pathlib import Path

import polars as pl

arquivos = sorted(Path("lake/datasus/sinan-anim").glob("**/*.parquet"))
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
datasus-fetcher list sinan-anim

# baixa um recorte, com a documentação oficial e as tabelas auxiliares (`--dry-run` só lista)
datasus-fetcher sync sinan-anim -o ./data --start 2020 --end 2024 --regions br --docs --aux

# converte o que foi baixado para o lake (Parquet particionado)
datasus-fetcher convert -i ./data -o ./lake --dataset sinan-anim
```

## Referências

- **Servidor FTP do DATASUS**: `ftp://ftp.datasus.gov.br/dissemin/publicos/SINAN/DADOS/FINAIS` e `.../SINAN/DADOS/PRELIM`
- **Portal de Transferência de Arquivos do DATASUS**: https://datasus.saude.gov.br/transferencia-de-arquivos/
- **TabNet DATASUS**: https://datasus.saude.gov.br/informacoes-de-saude-tabnet/
- **Portal SINAN — Acidente por Animais Peçonhentos (ficha e instrucional)**: https://portalsinan.saude.gov.br/acidente-por-animais-peconhentos
- **Ficha de Investigação Acidentes por Animais Peçonhentos (Animais_Peconhentos_v5)**: http://portalsinan.saude.gov.br/images/documentos/Agravos/AAP/Animais_Peconhentos_v5.pdf
- **Boletim Epidemiológico SVSA — acidentes por animais peçonhentos**: https://www.gov.br/saude/pt-br/assuntos/saude-de-a-a-z/a/animais-peconhentos
- **Portaria GM/MS nº 204/2016** e **Guia de Vigilância em Saúde (SVSA/MS)** — capítulo peçonhentos
- **PCDaS/Fiocruz — SINAN**: https://pcdas.icict.fiocruz.br/conteudo/tecnico/sinan
