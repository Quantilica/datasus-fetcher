---
dataset:
  id: sinan-hant
  fonte: datasus
  titulo: Hantavirose
  resumo: 'Hantavirose do DATASUS: uma ficha de notificação/investigação de hantavirose.'
  orgao: Ministério da Saúde — Secretaria de Vigilância em Saúde e Ambiente (SVSA),
    GT-SINAN
  pagina_oficial: ftp://ftp.datasus.gov.br/dissemin/publicos/SINAN/
  licenca: 'Sem licença declarada; dados públicos pela Lei 12.527/2011 (LAI) e Decreto
    8.777/2016 (declaração do próprio fetcher, `FetcherInfo.licenca`); os informes
    técnicos do DATASUS citam o art. 8º da LAI (transparência ativa): https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2011/lei/l12527.htm'
  periodicidade: anual (um arquivo por UF ou nacional, por ano)
  cobertura:
    inicio: '1999'
    fim: em-curso
  unidade: uma ficha de notificação/investigação de hantavirose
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
    colunas: 175
  unidades_de_medida: null
  dados_pessoais:
  - coluna: ano_nasc
    categoria: ano de nascimento
  eras: []
  revisado_em: '2026-11-16'
  versao_fetcher: 0.19.0
---

# Hantavirose (`sinan-hant`)

## Resumo

O `sinan-hant` contém os microdados das notificações e investigações de casos de Hantavirose (principalmente a síndrome cardiopulmonar por hantavírus, CID-10 B33.4) registrados no Sistema de Informação de Agravos de Notificação (SINAN). Cada registro representa a ficha individual de notificação/investigação de um caso suspeito ou confirmado de hantavirose, digitado no SINAN Net/Sinan Online. O agravo é de notificação compulsória imediata (até 24 horas) por tratar-se de zoonose grave, de alta letalidade e com potencial de surto, por exemplo em roedores silvestres.

## Ficha técnica

<!-- gerado:ficha -->

## Origem e coleta

- **Arquivos preliminares:** Sim (diretório `PRELIM`)
- **Documentação oficial no FTP:** `/dissemin/publicos/SINAN/DOCS`
- **Tabelas auxiliares no FTP:** `/dissemin/publicos/SINAN/AUXILIAR`

### Diretórios e Padrões de Arquivos (`meta.py`)

| Diretório FTP (`dir`) | Prefixo (`filename_prefix`) | Padrão (`filename_pattern`) | Extensão | Preliminar |
|---|---|---|---|---|
| `/dissemin/publicos/SINAN/DADOS/FINAIS` | `HANT` | UF + AA (2 dígitos; na prática consolidações `BR` anuais) | `dbc` | Não |
| `/dissemin/publicos/SINAN/DADOS/PRELIM` | `HANT` | UF + AA (2 dígitos) | `dbc` | Sim |

### Nomenclatura e Armazenamento Local

- **No servidor FTP (`ftp.datasus.gov.br`)**: exemplo real `HANTBR99.dbc` — prefixo `HANT`, `BR` (consolidação nacional) e `99` (ano 1999), até `HANTBR24.dbc` (2024); os anos recentes aparecem em `PRELIM` (ex.: `HANTBR26.dbc`).
- **No armazenamento local do `datasus-fetcher`**: `data/sinan-hant/<AAAA>/sinan-hant_<AAAA>-<uf>@<AAAAMMDD>.dbc`, por exemplo `data/sinan-hant/2024/sinan-hant_2024-br@20261016.dbc` (o sufixo `@AAAAMMDD` é a data do arquivo no FTP; arquivos preliminares levam `-preliminar` no nome do dataset).
- **Documentação e Tabelas Auxiliares associadas**: em `SINAN/DOCS`: `Docs_TAB_SINAN.zip` e os PDFs de acesso/conversão/tabulação (`POP_I`, `POP_II`, `POP_III`); em `SINAN/AUXILIAR`: `TAB_SINANNET.zip`, `TAB_SINANONLINE.zip` e `POPT_Estimativa_TCU_2019_Sinan.zip`.

## Conteúdo

A hantavirose brasileira é causada por hantavirus (Orthohantavirus da família Hantaviridae) mantidos por roedores silvestres das famílias Cricetidae (ex.: *Oligoryzomys nigripes*, *O. flavescens*, *Necromys lasiurus* — principais, com variantes regionais Araraquara, Juquitiba, Castelo dos Sonhos e Laguna Negra). A transmissão humana dá-se por inalação de aerossóis de urina, fezes e saliva de roedores infectados, tipicamente em ambientes rurais e florestais. A vigilância é da SVSA/MS; a doença é de notificação compulsória imediata desde a Portaria SVS/MS nº 5/2006 e está na LNC consolidada (Portaria GM/MS nº 204/2016). A forma mais comum no Brasil é a síndrome cardiopulmonar por hantavírus (SCPH), grave, em pacientes jovens, com letalidade historicamente em torno de 40%.

O evento gerador é a **Ficha de Investigação de Hantavirose** do SINAN (ficha `Hantavirose_v5`, de 19/05/2006, com instrucional e dicionário de dados próprios), preenchida no caso suspeito e completada com exames sorológicos — IgM (imunofluorescência), imunohistoquímica (em material de necropsia) e RT-PCR — e com a investigação do local provável de infecção (LPI). A unidade de análise é o caso suspeito/confirmado individual.

A literatura documenta três versões de ficha na série histórica (1996-2000 SINAN-DOS, 2001-2006 SINAN-Windows, 2007+ SINAN NET), o que introduz quebras de leiaute nos campos específicos. No FTP, a série de arquivos finais disponíveis inicia em 1999 e casos notificados concentram-se em biomas de Cerrado, Mata Atlântica e Pampa (Minas Gerais, São Paulo, Mato Grosso, Paraná, Santa Catarina, Rio Grande do Sul e oeste do Espírito Santo).

Aplicações analíticas: coeficiente de incidência e letalidade anual, distribuição geográfica pelo local provável de infecção (campo LPI), proporção de casos confirmados entre notificados (a maior parte descartada — relevância da qualidade de triagem), resultados de métodos laboratoriais (IgM, imunohistoquímica, RT-PCR), e vigilância de trabalhadores rurais e atividades de risco (colheitas, desmatamento, armazenamento de grãos).

### Cobertura observada

- Índice do FTP (2026-10): 28 arquivos, de 1999 a 2026, 1 UF(s) com arquivos, última atualização em 2026-05-15.
- Conversão local de amostras (5 arquivo(s) Parquet, de 1999 a 2026), feita em 2026-11-16 com o `datasus-fetcher` 0.19.0: serve de base ao esquema de referência. Períodos fora das amostras podem ter colunas que não aparecem aqui.

### Variáveis de uso mais frequente (resumo da versão anterior desta página)

| Coluna (DBF) | Tipo / Formato | Descrição |
|---|---|---|
| `TP_NOT` | String / Inteiro | Tipo de notificação (2 - Individual) |
| `ID_AGRAVO` | String | Agravo notificado (Hantavirose — CID-10 B33.4) |
| `DT_NOTIF` | Data (`AAAAMMDD`) | Data da notificação (campo-chave; notificação imediata) |
| `SEM_NOT` | Inteiro (`AAAASS`) | Semana epidemiológica da notificação |
| `NU_ANO` | Inteiro | Ano de notificação |
| `SG_UF_NOT` | String (2) | UF do município de notificação |
| `ID_MUNICIP` | String (6/7) | Código IBGE do município de notificação |
| `ID_UNIDADE` | String (7) | CNES da unidade notificadora |
| `DT_SIN_PRI` | Data (`AAAAMMDD`) | Data do início dos sintomas (síndrome febril, mialgia, dispnéia) |
| `SEM_PRI` | Inteiro (`AAAASS`) | Semana epidemiológica de início dos sintomas |
| `CS_SEXO` | String (1) | Sexo (M/F/I) |
| `NU_IDADE_N` | Inteiro composto | Idade com dígito de unidade na primeira posição |
| `ID_MN_RESI` | String (6/7) | Município de residência (IBGE) |
| `DT_INVEST` | Data (`AAAAMMDD`) | Data da investigação |
| `LPI` | String | Local provável de infecção (município/UF onde ocorreu a exposição) — campo essencial da ficha de hantavirose |
| `CLASSI_FIN` | Inteiro | Classificação final (1 - Confirmado, 5 - Descartado; dicionário específico do agravo) |
| `CRITERIO` | Inteiro | Critério de confirmação (1 - Laboratorial, 2 - Clínico-epidemiológico, 3 - Em investigação) |
| `EVOLUCAO` | Inteiro | Evolução (1 - Cura, 2 - Óbito pelo agravo, 3 - Óbito por outras causas, 9 - Ignorado) |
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
| `data_primeiros_sintomas` | `DT_SIN_PRI` | data | Data dos primeiros sintomas / Diagnóstico. | — | — |
| `semana_epidemiologica_primeiros_sintomas` | `SEM_PRI` | texto | Semana epidemiológic a dos primeiros sintomas/ diagnósticos. (campo interno). | — | — |
| `ano_nascimento` | `ANO_NASC` | inteiro | Ano de nascimento do paciente (campo do SINAN-Windows) (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `numero_idade` | `NU_IDADE` | texto | Idade do paciente (formato do SINAN-Windows) (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `sexo` | `CS_SEXO` | texto | Sexo. M- Masculino F- Feminino I- Ignorado. | — | — |
| `codigo_uf_residencia` | `SG_UF` | texto | UF. Sigla da Unidade Federada de residência do paciente por ocasião da notificação. A sigla é uma variável que está associada ao código na tabela. | — | — |
| `codigo_pais_residencia` | `ID_PAIS` | texto | País (se residente fora do Brasil). | — | — |
| `id_dg_not` | `ID_DG_NOT` | texto | Código (tipo, identificação ou classificação) registrado na ficha de Hantavirose (`ID_DG_NOT`); o dicionário consultado não define o campo isoladamente. | — | — |
| `id_ev_not` | `ID_EV_NOT` | texto | Código (tipo, identificação ou classificação) registrado na ficha de Hantavirose (`ID_EV_NOT`); o dicionário consultado não define o campo isoladamente. | — | — |
| `data_investigacao_anterior` | `ANT_DT_INV` | data | Data da investigação. | — | — |
| `ant_ocupac` | `ANT_OCUPAC` | texto | Ocupação do paciente (antecedente epidemiológico). | — | — |
| `ant_desmat` | `ANT_DESMAT` | inteiro | Antecedente epidemiológico ou exposição registrado na ficha de Hantavirose (`ANT_DESMAT`); o dicionário consultado não define o campo isoladamente. | — | — |
| `ant_arrumo` | `ANT_ARRUMO` | inteiro | Antecedente epidemiológico ou exposição registrado na ficha de Hantavirose (`ANT_ARRUMO`); o dicionário consultado não define o campo isoladamente. | — | — |
| `ant_colhei` | `ANT_COLHEI` | inteiro | Antecedente epidemiológico ou exposição registrado na ficha de Hantavirose (`ANT_COLHEI`); o dicionário consultado não define o campo isoladamente. | — | — |
| `ant_corte` | `ANT_CORTE` | inteiro | Antecedente epidemiológico ou exposição registrado na ficha de Hantavirose (`ANT_CORTE`); o dicionário consultado não define o campo isoladamente. | — | — |
| `ant_moagem` | `ANT_MOAGEM` | inteiro | Antecedente epidemiológico ou exposição registrado na ficha de Hantavirose (`ANT_MOAGEM`); o dicionário consultado não define o campo isoladamente. | — | — |
| `ant_planti` | `ANT_PLANTI` | inteiro | Antecedente epidemiológico ou exposição registrado na ficha de Hantavirose (`ANT_PLANTI`); o dicionário consultado não define o campo isoladamente. | — | — |
| `ant_aragem` | `ANT_ARAGEM` | inteiro | Antecedente epidemiológico ou exposição registrado na ficha de Hantavirose (`ANT_ARAGEM`); o dicionário consultado não define o campo isoladamente. | — | — |
| `ant_lazer` | `ANT_LAZER` | inteiro | Antecedente epidemiológico ou exposição registrado na ficha de Hantavirose (`ANT_LAZER`); o dicionário consultado não define o campo isoladamente. | — | — |
| `ant_roedor` | `ANT_ROEDOR` | inteiro | Antecedente epidemiológico ou exposição registrado na ficha de Hantavirose (`ANT_ROEDOR`); o dicionário consultado não define o campo isoladamente. | — | — |
| `ant_limpez` | `ANT_LIMPEZ` | inteiro | Antecedente epidemiológico ou exposição registrado na ficha de Hantavirose (`ANT_LIMPEZ`); o dicionário consultado não define o campo isoladamente. | — | — |
| `ant_contat` | `ANT_CONTAT` | texto | Antecedente epidemiológico ou exposição registrado na ficha de Hantavirose (`ANT_CONTAT`); o dicionário consultado não define o campo isoladamente. | — | — |
| `ant_exposi` | `ANT_EXPOSI` | inteiro | Antecedente epidemiológico ou exposição registrado na ficha de Hantavirose (`ANT_EXPOSI`); o dicionário consultado não define o campo isoladamente. | — | — |
| `data_atendimento_clinico` | `CLI_DT_ATE` | data | Data do 1º atendimento. o_1. | — | — |
| `cli_munici` | `CLI_MUNICI` | texto | Manifestação clínica registrada na ficha de Hantavirose (`CLI_MUNICI`); o dicionário consultado não define o campo isoladamente. | — | — |
| `cli_rinorr` | `CLI_RINORR` | inteiro | Manifestação clínica registrada na ficha de Hantavirose (`CLI_RINORR`); o dicionário consultado não define o campo isoladamente. | — | — |
| `cli_vomito` | `CLI_VOMITO` | texto | Manifestações clínicas (sinais e sintomas) Náusea/vômito. ao_nausea. | — | — |
| `cli_renal` | `CLI_RENAL` | texto | Manifestações clínicas (sinais e sintomas) Insuficiência renal. ao_insuf_rena l. | — | — |
| `cli_dispne` | `CLI_DISPNE` | texto | Manifestações clínicas (sinais e sintomas) Dispnéia ( alteração na respiração, dificuldade para respirar). ao_dispneia. | — | — |
| `cli_abdomi` | `CLI_ABDOMI` | texto | Manifestações clínicas (sinais e sintomas) Dor Abdominal. St_ manifestacao _dor_abdomin a. | — | — |
| `cli_cefale` | `CLI_CEFALE` | texto | Manifestações clínicas (sinais e sintomas). ao_cefaleia. | — | — |
| `cli_tontur` | `CLI_TONTUR` | texto | Manifestações clínicas (sinais e sintomas) Tontura/Vertigem. ao_tontura. | — | — |
| `cli_h` | `CLI_H` | inteiro | Manifestação clínica registrada na ficha de Hantavirose (`CLI_H`); o dicionário consultado não define o campo isoladamente. | — | — |
| `cli_h_desc` | `CLI_H_DESC` | texto | Manifestações clínicas (sinais e sintomas), Outras manifestações Hemorrágicas (especificar). ds_ manifestacao _hemor_outro. | — | — |
| `cli_febre` | `CLI_FEBRE` | texto | Manifestações clínicas (sinais e sintomas) Febre. ao_febre. | — | — |
| `cli_neurol` | `CLI_NEUROL` | texto | Manifestações clínicas (sinais e sintomas) Sintomas Neurológicos. ao_sintoma_n euro. | — | — |
| `cli_gargan` | `CLI_GARGAN` | inteiro | Manifestação clínica registrada na ficha de Hantavirose (`CLI_GARGAN`); o dicionário consultado não define o campo isoladamente. | — | — |
| `cli_mialgi` | `CLI_MIALGI` | texto | Sinais e sintomas – Mialgia. | — | — |
| `cli_mial_d` | `CLI_MIAL_D` | texto | Manifestação clínica registrada na ficha de Hantavirose (`CLI_MIAL_D`); o dicionário consultado não define o campo isoladamente. | — | — |
| `cli_tosse` | `CLI_TOSSE` | texto | Manifestações clínicas (sinais e sintomas) Tosse Seca. ao_tosse_sec a. | — | — |
| `cli_angust` | `CLI_ANGUST` | inteiro | Manifestação clínica registrada na ficha de Hantavirose (`CLI_ANGUST`); o dicionário consultado não define o campo isoladamente. | — | — |
| `cli_toraci` | `CLI_TORACI` | texto | Manifestações clínicas (sinais e sintomas) Dor Torácica. ao_dor_toraci ca. | — | — |
| `cli_outros` | `CLI_OUTROS` | texto | Manifestações clínicas (sinais e sintomas) /Outros. ao_outro. | — | — |
| `cli_out_d` | `CLI_OUT_D` | texto | Manifestações clínicas (sinais e sintomas)/ Outros (especificar). cao_outro. | — | — |
| `lab_realiz` | `LAB_REALIZ` | inteiro | Dado de exame laboratorial registrado na ficha de Hantavirose (`LAB_REALIZ`); o dicionário consultado não define o campo isoladamente. | — | — |
| `lab_igm_r` | `LAB_IGM_R` | texto | Resultado IgM. | — | — |
| `lab_igg_r` | `LAB_IGG_R` | inteiro | Dado de exame laboratorial registrado na ficha de Hantavirose (`LAB_IGG_R`); o dicionário consultado não define o campo isoladamente. | — | — |
| `lab_outro` | `LAB_OUTRO` | inteiro | Dado de exame laboratorial registrado na ficha de Hantavirose (`LAB_OUTRO`); o dicionário consultado não define o campo isoladamente. | — | — |
| `lab_out_d` | `LAB_OUT_D` | texto | Dado de exame laboratorial registrado na ficha de Hantavirose (`LAB_OUT_D`); o dicionário consultado não define o campo isoladamente. | — | — |
| `lab_igm` | `LAB_IGM` | inteiro | Dado de exame laboratorial registrado na ficha de Hantavirose (`LAB_IGM`); o dicionário consultado não define o campo isoladamente. | — | — |
| `lab_igg` | `LAB_IGG` | inteiro | Dado de exame laboratorial registrado na ficha de Hantavirose (`LAB_IGG`); o dicionário consultado não define o campo isoladamente. | — | — |
| `lab_l_out` | `LAB_L_OUT` | inteiro | Dado de exame laboratorial registrado na ficha de Hantavirose (`LAB_L_OUT`); o dicionário consultado não define o campo isoladamente. | — | — |
| `lab_out_e` | `LAB_OUT_E` | texto | Dado de exame laboratorial registrado na ficha de Hantavirose (`LAB_OUT_E`); o dicionário consultado não define o campo isoladamente. | — | — |
| `lab_bilate` | `LAB_BILATE` | inteiro | Dado de exame laboratorial registrado na ficha de Hantavirose (`LAB_BILATE`); o dicionário consultado não define o campo isoladamente. | — | — |
| `lab_hemato` | `LAB_HEMATO` | inteiro | Dado de exame laboratorial registrado na ficha de Hantavirose (`LAB_HEMATO`); o dicionário consultado não define o campo isoladamente. | — | — |
| `lab_leuc_n` | `LAB_LEUC_N` | inteiro | Dado de exame laboratorial registrado na ficha de Hantavirose (`LAB_LEUC_N`); o dicionário consultado não define o campo isoladamente. | — | — |
| `lab_micron` | `LAB_MICRON` | inteiro | Dado de exame laboratorial registrado na ficha de Hantavirose (`LAB_MICRON`); o dicionário consultado não define o campo isoladamente. | — | — |
| `lab_trombo` | `LAB_TROMBO` | texto | Resultado A Trombocitopenia. a_trombocitop enia. | — | — |
| `lab_l_c_de` | `LAB_L_C_DE` | inteiro | Dado de exame laboratorial registrado na ficha de Hantavirose (`LAB_L_C_DE`); o dicionário consultado não define o campo isoladamente. | — | — |
| `lab_histop` | `LAB_HISTOP` | texto | Histopatologia. Informar o resultado do exame histopatológico. | — | — |
| `lab_ureia` | `LAB_UREIA` | texto | Resultado A Aumento de Uréia e Creatinina. a_aumento. | — | — |
| `lab_l_s_de` | `LAB_L_S_DE` | inteiro | Dado de exame laboratorial registrado na ficha de Hantavirose (`LAB_L_S_DE`); o dicionário consultado não define o campo isoladamente. | — | — |
| `lab_atipic` | `LAB_ATIPIC` | texto | Resultado A Linfócitos Atípicos. a_linfocito. | — | — |
| `tra_hosp` | `TRA_HOSP` | texto | Ocorreu Hospitalização. | — | — |
| `data_internacao_tratamento` | `TRA_DT_INT` | data | Data da internação. Dia, mês e ano da internação, caso tenha ocorrido. | — | — |
| `tra_dt_alt` | `TRA_DT_ALT` | texto | Dado do inquérito/tratamento de tracoma (`TRA_DT_ALT`). | — | — |
| `tra_uf` | `TRA_UF` | texto | UF. l. | — | — |
| `tra_munici` | `TRA_MUNICI` | texto | Município do hospital. | — | — |
| `tra_mecani` | `TRA_MECANI` | texto | Suporte Terapêutico Ficou no Respirador mecânico. _respirador. | — | — |
| `tra_antivi` | `TRA_ANTIVI` | texto | Suporte Terapêutico Usou. | — | — |
| `tra_tratam` | `TRA_TRATAM` | texto | Suporte Terapêutico Outro tipo de tratamento. _outro. | — | — |
| `tra_especi` | `TRA_ESPECI` | texto | Suporte Terapêutico Outro Tipo de Tratamento (Especificar). o_outro. | — | — |
| `conf_inf_u` | `CONF_INF_U` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `con_inf_pa` | `CON_INF_PA` | texto | Dado de conclusão do caso na ficha de Hantavirose (`CON_INF_PA`): classificação, critério de confirmação, local provável de infecção ou evolução. | — | — |
| `conf_inf_m` | `CONF_INF_M` | inteiro | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `con_area` | `CON_AREA` | inteiro | Característica do local Provável da fonte de infecção Área provável de infecção. | — | — |
| `con_ambien` | `CON_AMBIEN` | texto | Tipo de Ambiente onde provavelmente ocorreu a infecção. | — | — |
| `con_diagno` | `CON_DIAGNO` | inteiro | Dado de conclusão do caso na ficha de Hantavirose (`CON_DIAGNO`): classificação, critério de confirmação, local provável de infecção ou evolução. | — | — |
| `con_diag_d` | `CON_DIAG_D` | texto | Dado de conclusão do caso na ficha de Hantavirose (`CON_DIAG_D`): classificação, critério de confirmação, local provável de infecção ou evolução. | — | — |
| `con_criter` | `CON_CRITER` | texto | Dado de conclusão do caso na ficha de Hantavirose (`CON_CRITER`): classificação, critério de confirmação, local provável de infecção ou evolução. | — | — |
| `con_evoluc` | `CON_EVOLUC` | texto | Dado de conclusão do caso na ficha de Hantavirose (`CON_EVOLUC`): classificação, critério de confirmação, local provável de infecção ou evolução. | — | — |
| `data_obito_conclusao` | `CON_DT_OBI` | data | Dado de conclusão do caso na ficha de Hantavirose (`CON_DT_OBI`): classificação, critério de confirmação, local provável de infecção ou evolução. | — | — |
| `con_autops` | `CON_AUTOPS` | texto | Se óbito, realizou autopsia. | — | — |
| `con_doenca` | `CON_DOENCA` | texto | Dado de conclusão do caso na ficha de Hantavirose (`CON_DOENCA`): classificação, critério de confirmação, local provável de infecção ou evolução. | — | — |
| `data_encerramento_conclusao` | `CON_DT_ENC` | data | Dado de conclusão do caso na ficha de Hantavirose (`CON_DT_ENC`): classificação, critério de confirmação, local provável de infecção ou evolução. | — | — |
| `tipo_notificacao` | `TP_NOT` | texto | Tipo de Notificação. Identifica o tipo da notificação. | — | — |
| `codigo_agravo` | `ID_AGRAVO` | texto | Agravo. Tabela de agravos do sistema com códigos (classificação internacional de doenças –CID 10) e nomes dos agravos classificados como notificação compulsória ( nacional, estadual ou municipal) e as síndromes ( febre hemorragia aguda;respiratória aguda; diarréia aguda; sanguinolenta;. | — | — |
| `codigo_suspeit` | `CS_SUSPEIT` | texto | Suspeita do Agravo. a) Doenças Exantemáticas 1 – Sarampo 2 – Rubéola b) Meningite 1 – Doenças Meningocócicas 2 – Outras Meningites c) AIDS (banco genérico) 1- Criança (<13) 2- Adulto (≥ 13 anos) AIDS (banco DBF) C- Criança (<13) A- Adulto (≥ 13 anos). | — | — |
| `in_aids` | `IN_AIDS` | texto | Código (tipo, identificação ou classificação) registrado na ficha de Hantavirose (`IN_AIDS`); o dicionário consultado não define o campo isoladamente. | — | — |
| `codigo_mening` | `CS_MENING` | texto | Tipo de meningite (campo do SINAN-Windows) (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `dtdiasinac` | `DTDIASINAC` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `codigo_idade` | `NU_IDADE_N` | texto | Idade. A composição da variável obedece o seguinte critério: 1o. | — | — |
| `idade_unidade` | `IDADE_UNIDADE` | texto | Unidade da idade (`minutos`, `horas`, `dias`, `meses` ou `anos`), derivada de `NU_IDADE_N` (ou `NU_IDADE`, nos arquivos antigos); nula se a idade é ignorada ou impossível. | — | — |
| `idade_quantidade` | `IDADE_QUANTIDADE` | inteiro | Quantidade da idade na unidade de `idade_unidade`, derivada de `NU_IDADE_N` (ou `NU_IDADE`, nos arquivos antigos); com o prefixo de 100 anos ou mais já vem somada (unidade `anos`). Nula se a idade é ignorada ou impossível. | — | — |
| `idade_anos` | `IDADE_ANOS` | inteiro | Anos completos, derivados de `NU_IDADE_N` (ou `NU_IDADE`, nos arquivos antigos): a quantidade quando a unidade é `anos`, 0 para unidades menores. Nulo se a idade é ignorada ou impossível. | anos | — |
| `codigo_gestante` | `CS_GESTANT` | texto | Gestante. Gestante 1. 1º Trimestre 2. 2º Trimestre 3. 3º Trimestre 4. Idade gestacional ignorada 5. Não 6. Não se aplica 9. Ignorado. | — | — |
| `codigo_escolaridade` | `CS_ESCOL_N` | texto | Escolaridade. 43 Analfabeto 1. 1ª a 4ª série incompleta do EF 2. 4ª série completa do EF ( antigo 1° grau) 3. 5ª à 8ª série incompleta do EF (antigo ginásio ou 1° grau) 4. Ensino fundamental completo (antigo ginásio ou 1° grau) 5. Ensino médio incompleto (antigo colegial ou 2° grau) 6. Ensino médio completo (antigo colegial ou 2° grau) 7. Educação superior incompleta 8. Educação superior completa 9. Ignorado 10. N... | — | — |
| `codigo_municipio_residencia` | `ID_MN_RESI` | texto | Município de residência. | — | — |
| `codigo_regional_residencia` | `ID_RG_RESI` | texto | (campo interno). Regional de saúde onde está localizado o município de residência do paciente por ocasião da notificação. | — | — |
| `data_investigacao` | `DT_INVEST` | data | Data da investigação. o. | — | — |
| `codigo_ocupacao` | `ID_OCUPA_N` | texto | Ocupação/Ramo de atividade econômica. | — | — |
| `treina_mil` | `TREINA_MIL` | texto | Nas últimas 8 semanas (60 dias antes do inicio dos sintomas) desenvolveu e/ ou expôs-se atividades ligada a: Treinamento militar em parques, área rural ou silvestre. | — | — |
| `desmata_n` | `DESMATA_N` | texto | Nas últimas 8 semanas (60 dias antes do inicio dos sintomas) desenvolveu e/ ou expôs-se atividades ligada a: Desmatamento, aragem de terra, plantio agrícola, e outros semelhantes.. o. | — | — |
| `expo_n` | `EXPO_N` | texto | Nas últimas 8 semanas (60 dias antes do inicio dos sintomas) desenvolveu e/ ou expôs-se atividades ligada a : Exposição e/ou Limpeza de casa abandonada, despensa, galpão, depósitos, sótão, porão, e outros semelhantes. | — | — |
| `moagem_n` | `MOAGEM_N` | texto | Nas últimas 8 semanas (60 dias antes do inicio dos sintomas) desenvolveu e/ ou expôs-se atividades ligada a : Moagem e/ou Armazenamento de grãos, arrumou ou moveu fardos de lenha, capim, ou outros semelhantes. | — | — |
| `dormiu_n` | `DORMIU_N` | texto | Nas últimas 8 semanas (60 dias antes do inicio dos sintomas) desenvolveu e/ ou expôs-se atividades ligada a : Dormiu em barraca, galpão, paiol, e outros locais semelhantes. | — | — |
| `transpo_n` | `TRANSPO_N` | texto | Nas últimas 8 semanas (60 dias antes do inicio dos sintomas) desenvolveu e/ ou expôs-se atividades ligada a: Transporte e/ou carregamento (em veículos motorizados) de cargas em geral. | — | — |
| `pescou_n` | `PESCOU_N` | texto | Nas últimas 8 semanas (60 dias antes do inicio dos sintomas) desenvolveu e/ ou expôs-se atividades ligada a: Pescou, caçou ou participou de atividades de eco turismo ou similares. | — | — |
| `roedor_n` | `ROEDOR_N` | texto | Nas últimas 8 semanas (60 dias antes do inicio dos sintomas) desenvolveu e/ ou expôs-se atividades ligada a: Teve contato direto e/ou viu rato vivo ou morto ou suas excretas/vestígios (fezes, urina e/ou cheiro de urina, sangue, saliva, roeduras,pegadas,trilhas, manchas e outros sinais de rato). ontato_rato. | — | — |
| `outra_ativ` | `OUTRA_ATIV` | texto | Nas últimas 8 semanas ( 60 dias antes do inicio dos sintomas) desenvolveu e/ ou expôs-se atividades ligada a : Outras atividades/ exposições. | — | — |
| `outr_ati_d` | `OUTR_ATI_D` | texto | Nas últimas 8 semanas (60 dias antes do inicio dos sintomas) desenvolveu e/ ou expôs-se atividades ligada a : Outras atividades/ exposições (outros animais ou suas instalações / outros casos humanos de hantavírus ou outras), se Outras especificar. | — | — |
| `cli_respi` | `CLI_RESPI` | texto | Manifestações clínicas (sinais e sintomas) Insuficiência Respiratória Aguda. ao_insuf_resp ira. | — | — |
| `cli_mial_g` | `CLI_MIAL_G` | texto | Manifestações clínicas (sinais e sintomas) Mialgia generalizada (dor em todo o corpo). ao_mialgia. | — | — |
| `cli_lombar` | `CLI_LOMBAR` | texto | Manifestações clínicas (sinais e sintomas) Dor Lombar ( dor na região dos rins). ao_dor_lomba r. | — | — |
| `cli_hipote` | `CLI_HIPOTE` | texto | Manifestações clínicas (sinais e sintomas) Hipotensão. ao_hipotensa o. | — | — |
| `cli_choque` | `CLI_CHOQUE` | texto | Manifestações clínicas (sinais e sintomas) Choque. ao_choque. | — | — |
| `cli_diarre` | `CLI_DIARRE` | texto | Manifestações clínicas (sinais e sintomas) Diarréia. ao_diarreia. | — | — |
| `cli_cardia` | `CLI_CARDIA` | texto | Manifestações clínicas (sinais e sintomas) Insuficiência Cardíaca. ao_insuf_card iaca. | — | — |
| `cli_asteni` | `CLI_ASTENI` | texto | Manifestações clínicas (sinais e sintomas) Astenia. ao_astenia. | — | — |
| `cli_petequ` | `CLI_PETEQU` | texto | Manifestações clínicas (sinais e sintomas) Petéquias (manchas de sangue sob a pele). ao_petequias. | — | — |
| `cli_hemo` | `CLI_HEMO` | texto | Manifestações clínicas (sinais e sintomas), Outras manifestações Hemorrágicas. st_ manifestacao _hemor_outro. | — | — |
| `am_sangue` | `AM_SANGUE` | texto | Colheu amostra de sangue para exames cllínicos/ bioquímicos. | — | — |
| `lab_hema_n` | `LAB_HEMA_N` | texto | Resultado A Hematócrito > 45%. a_hematocrito. | — | — |
| `lab_tgo` | `LAB_TGO` | texto | Resultado A TGO. a_tgo. | — | — |
| `lab_tgo_d` | `LAB_TGO_D` | texto | Especifique TGO. a_tgo. | — | — |
| `lab_tgp` | `LAB_TGP` | texto | Resultado A TGP. a_tgp. | — | — |
| `lab_tgp_d` | `LAB_TGP_D` | texto | Especifique TGP. a_tgp. | — | — |
| `lab_res_b` | `LAB_RES_B` | texto | Resultado B Leucócitos. b. | — | — |
| `lab_radiol` | `LAB_RADIOL` | texto | Realizou radiografia do Tórax. _torax. | — | — |
| `lab_difuso` | `LAB_DIFUSO` | texto | Se sim, apresentou alguma destas alterações? Infiltrado Pulmonar Difuso. eracao_difuso. | — | — |
| `lab_local` | `LAB_LOCAL` | texto | Se sim, apresentou alguma. Se o exame radiológico. | — | — |
| `lab_derram` | `LAB_DERRAM` | texto | Se sim, apresentou alguma destas alterações? Derrame Pleural. eracao_pleura l. | — | — |
| `lab_colheu` | `LAB_COLHEU` | texto | Dado de exame laboratorial registrado na ficha de Hantavirose (`LAB_COLHEU`); o dicionário consultado não define o campo isoladamente. | — | — |
| `data_col_igm` | `DT_COL_IGM` | data | Data da coleta do IgM. | — | — |
| `lab_imuno` | `LAB_IMUNO` | texto | Resultado Imunohistoquimica. mica. | — | — |
| `data_rtpcr` | `DT_RTPCR` | data | Data registrada na ficha de Hantavirose (`DT_RTPCR`); o dicionário consultado não define o campo isoladamente. | — | — |
| `lab_rtpcr` | `LAB_RTPCR` | texto | Resultado RT-PCR. amostra_rt_pc r. | — | — |
| `tra_cortic` | `TRA_CORTIC` | texto | Suporte Terapêutico Usou corticóide. _corticoide. | — | — |
| `tra_cpap` | `TRA_CPAP` | texto | Suporte Terapêutico CPAP/BIPAP. _cpap. | — | — |
| `tra_vasoat` | `TRA_VASOAT` | texto | Suporte Terapêutico Usou Drogas Vasoativas (dopamina, dobutamina ou similares). _droga. | — | — |
| `tra_antibi` | `TRA_ANTIBI` | texto | Suporte Terapêutico Usou Antibióticos. _antibiotico. | — | — |
| `codigo_classificacao_final` | `CLASSI_FIN` | texto | Classificação final. ao_final. | — | — |
| `con_forma` | `CON_FORMA` | texto | Forma clínica. | — | — |
| `codigo_criterio_confirmacao` | `CRITERIO` | texto | Critério Diagnóstico. | — | — |
| `codigo_autoctone` | `TPAUTOCTO` | texto | O caso é Autóctone de residência?. | — | — |
| `codigo_uf_infeccao` | `COUFINF` | texto | UF (provável da fonte de infecção). o. | — | — |
| `codigo_pais_infeccao` | `COPAISINF` | texto | País (provável da fonte de infecção). | — | — |
| `codigo_municipio_infeccao` | `COMUNINF` | texto | Município (provável da fonte de infecção). | — | — |
| `con_amb_de` | `CON_AMB_DE` | texto | Tipo de Ambiente onde provavelmente ocorreu a infecção Outro (Especificar). infeccao_outr o. | — | — |
| `con_locali` | `CON_LOCALI` | texto | Localização do LPI em relação à Sede do Município - Km. o_lpi. | — | — |
| `con_local2` | `CON_LOCAL2` | texto | Localização do LPI em relação à Sede do Município - Direção. _lpi. | — | — |
| `codigo_evolucao` | `EVOLUCAO` | texto | Evolução do caso. | — | — |
| `data_evoluc` | `DT_EVOLUC` | data | Data do óbito ou da alta hospitalar. | — | — |
| `codigo_doenca_trabalho` | `DOENCA_TRA` | texto | Doença relacionada ao Trabalho. | — | — |
| `data_encerramento` | `DT_ENCERRA` | data | Data do encerramento. | — | — |
| `data_digitacao` | `DT_DIGITA` | data | Data de digitação. Data de Digitação da primeira inclusão da notificação no sistema. | — | — |
| `data_transferencia_unidade` | `DT_TRANSUS` | data | Data de transferência da unidade de saúde. Data de Transferência do registro da Unidade de Saúde para do nível superior do sistema. | — | — |
| `data_transferencia_distrito_municipal` | `DT_TRANSDM` | data | Data de transferência do distrito municipal. Data de Transferência do registro do Distrito Municipal para do nível superior do sistema. | — | — |
| `data_transferencia_secretaria_municipal` | `DT_TRANSSM` | data | Data de transferência da secretaria municipal de saúde. Data de Transferência do registro da secretaria municipal para do nível superior do sistema. | — | — |
| `data_transferencia_regional_municipal` | `DT_TRANSRM` | data | Data de transferência da regional municipal. Data de Transferência do registro da Regional Municipal para do nível superior do sistema. | — | — |
| `data_trnasrs` | `DT_TRNASRS` | data | Data de transmissão do registro (nome gravado com erro de grafia na fonte) (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `data_transferencia_secretaria_estadual` | `DT_TRANSSE` | data | Data de transferência da secretaria estadual de saúde. Data de Transferência do registro da Secretaria Estadual para do nível superior do sistema. | — | — |
| `numero_lote_vertical` | `NU_LOTE_V` | texto | Número do lote vertical. Descrever aqui a estrutura da composição do número do lote. | — | — |
| `numero_lote_horizontal` | `NU_LOTE_H` | texto | Número do lote horizontal. | — | — |
| `ano_primeiros_sintomas` | `ANO_DT_SIN` | texto | Campo ANO_DT_SIN do dataset sinan-hant. | — | — |
| `sigla_uf_arquivo` | `sigla_uf_arquivo` | texto | UF do arquivo de origem no FTP (sigla em minúsculas, ou br para arquivos nacionais), gravada pelo conversor. | — | — |

## No lake

- **Dataset no lake:** `datasus/sinan-hant`, particionado por `ano` (diretórios `chave=valor`). A UF do arquivo de origem vai na coluna `sigla_uf_arquivo` (as linhas do período saem ordenadas por ela) e o nome do arquivo bruto, na coluna `_origem`; os arquivos de uma mesma partição compartilham um Parquet.
- **Chave:** sem chave natural declarada. Nenhuma combinação de colunas foi conferida como única nas amostras; para tirar duplicatas, defina a chave por consulta (ver Cuidados de uso).
- **Tipos nas amostras** (número de colunas): data: 4, inteiro: 32, texto: 136.
- **Transformações do conversor** (`datasus-fetcher` 0.19.0, `wrangle_datasus` e `LakeConverter`): nomes de coluna em minúsculas; textos aparados (espaços das pontas saem); valores de preenchimento (texto vazio, `NA`, `null`, `None` e códigos como `999999` e `00000000`, conforme a lista `SENTINEL_NULLS` do pacote) viram nulo; colunas de código (CID, CNES, município, procedimento, CEP, número de AIH e semelhantes) ficam como texto, preservando zeros à esquerda; colunas de data no formato `AAAAMMDD` viram data (valores inválidos interrompem a conversão em vez de virarem nulo); valores monetários com casas decimais ficam como decimal exato; registros marcados como excluídos no DBF são descartados; arquivos DBC sem nenhuma linha passam pela mesma limpeza dos demais (desde a 0.25.2; até a 0.25.1 saíam sem a limpeza).
- **Colunas renomeadas por colidir com partição** (SINAN): `UF` vira `uf_hospital`.
- **Esquema de referência:** `sinan-hant.schema.json`, gerado por conversão local de amostras. Tipos listados com mais de um valor variam entre partições.

## Cuidados de uso

<!-- gerado:epocas -->
- **Rótulo por época:** nestas colunas o código muda de sentido com o tempo, e a tabela de cada período está em [`dominio-epocas`](dominio-epocas.md). Fora dos períodos abaixo a linha fica sem rótulo, de propósito.
  - `codigo_pais_residencia`: de 2007 em diante (`dominio-sinan/paisnet`). Sem rótulo no dado em 1999 a 2006.
<!-- /gerado:epocas -->
- **Autóctone (`codigo_autoctone`) sem rótulo:** "Não" comparáveis: 402, 30,6% com infecção na residência; "Sim" ou "Não" com municípios diferentes: 293, 95,2% deles "Não". O `rotular` só liga a coluna com as três condições: no máximo 30% dos "Não" comparáveis (municípios de residência e de infecção preenchidos) com infecção na residência; pelo menos 90% de "Não" quando os municípios diferem; e 100 ou mais "Não" comparáveis. Os códigos seguem no dado. Para decidir autoctonia, compare `codigo_municipio_infeccao` com `codigo_municipio_residencia`.
- grande proporção de notificações descartadas (o agravo exige exclusão de outras causas de insuficiência respiratória aguda); o campo do local provável de infecção (LPI) tem alto índice de incompletude, e as vigilâncias estaduais costumam reconstruir a LPI para assegurar a distinção entre residência e exposição; há três versões de ficha históricas (leiautes distintos por período) e os casos anuais em consolidações `BR` são poucos (total ~2,3 MB em 28 arquivos), exigindo cautela no cálculo de coeficientes. (texto da versão anterior desta página; não reconferido nesta revisão.)
- **Tipo que varia entre períodos:** `id_municip`, `id_unidade`, `dt_notific`, `cs_raca`, `nu_ano`, `sem_not`, `id_regiona`, `sem_pri`, `ano_nasc`, `id_pais`, `cli_dt_ate`, `cli_vomito`, `cli_renal`, `cli_dispne`, `cli_abdomi`, `cli_cefale`, `cli_tontur`, `cli_febre`, `cli_neurol`, `cli_tosse`, `cli_toraci`, `cli_outros`, `lab_igm_r`, `lab_trombo`, `lab_ureia` e outras aparecem com mais de um tipo nas amostras (por exemplo, inteiro em alguns períodos e texto em outros); leia a coluna `Tipo` do dicionário e converta explicitamente antes de empilhar períodos. Evidência: conversão local de amostras em 2026-11-16, `datasus-fetcher` 0.19.0.
- **Colunas que não existem em todo o período:** 128 colunas aparecem só em parte das amostras (a coluna `Período` do dicionário dá o intervalo amostrado); consultas sobre vários períodos devem tolerar colunas ausentes (ex.: `pl.scan_parquet(..., missing_columns="insert")` ou `diagonal_relaxed`). Evidência: conversão local de amostras em 2026-11-16, `datasus-fetcher` 0.19.0.
- **Dado pessoal:** as colunas listadas em `dados_pessoais` no cabeçalho são o inventário por nome de coluna; atributos demográficos e territoriais (sexo, raça/cor, idade, município de residência) não entram na lista, mas combinados podem identificar uma pessoa.

## Exemplos

### Consulta sobre o lake (polars)

Quantas fichas foram notificadas por ano e UF de notificação?

```python
from pathlib import Path

import polars as pl

arquivos = sorted(Path("lake/datasus/sinan-hant").glob("**/*.parquet"))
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
datasus-fetcher list sinan-hant

# baixa um recorte, com a documentação oficial e as tabelas auxiliares (`--dry-run` só lista)
datasus-fetcher sync sinan-hant -o ./data --start 2020 --end 2024 --regions br --docs --aux

# converte o que foi baixado para o lake (Parquet particionado)
datasus-fetcher convert -i ./data -o ./lake --dataset sinan-hant
```

## Referências

- **Servidor FTP do DATASUS**: `ftp://ftp.datasus.gov.br/dissemin/publicos/SINAN/DADOS/FINAIS` e `.../SINAN/DADOS/PRELIM`
- **Portal de Transferência de Arquivos do DATASUS**: https://datasus.saude.gov.br/transferencia-de-arquivos/
- **TabNet DATASUS**: https://datasus.saude.gov.br/informacoes-de-saude-tabnet/
- **Portal SINAN — Hantavirose (ficha, instrucional e dicionário)**: https://portalsinan.saude.gov.br/hantavirose
- **Instrucional da ficha de hantavirose SINAN NET**: http://portalsinan.saude.gov.br/images/documentos/Agravos/Hantavirose/Hantavirose_v5_instr.pdf
- **Portaria GM/MS nº 204/2016** e **Guia de Vigilância em Saúde (SVSA/MS)** — capítulo Hantavirose
- **PCDaS/Fiocruz — SINAN**: https://pcdas.icict.fiocruz.br/conteudo/tecnico/sinan
