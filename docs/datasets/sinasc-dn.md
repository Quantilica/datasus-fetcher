---
dataset:
  id: sinasc-dn
  fonte: datasus
  titulo: Declarações de nascidos vivos
  resumo: 'Declarações de nascidos vivos do DATASUS: uma Declaração de Nascido Vivo
    (um nascimento).'
  orgao: Ministério da Saúde — Secretaria de Vigilância em Saúde e Ambiente (SVSA),
    Coordenação-Geral de Informações e Análise Epidemiológicas (CGIAE)
  pagina_oficial: ftp://ftp.datasus.gov.br/dissemin/publicos/SINASC/
  licenca: 'Sem licença declarada; dados públicos pela Lei 12.527/2011 (LAI) e Decreto
    8.777/2016 (declaração do próprio fetcher, `FetcherInfo.licenca`); os informes
    técnicos do DATASUS citam o art. 8º da LAI (transparência ativa): https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2011/lei/l12527.htm'
  periodicidade: anual (um arquivo por UF ou nacional, por ano)
  cobertura:
    inicio: '1994'
    fim: em-curso
  unidade: uma Declaração de Nascido Vivo (um nascimento)
  granularidade:
    espacial: município de residência da mãe e de ocorrência do nascimento
    temporal: dia do nascimento; arquivo anual
  formato_bruto: DBC (DBF comprimido com PKWARE DCL), codificação latin1, um arquivo
    por ano (por UF de residência da mãe)
  lake:
    estado: convertido
    particoes:
    - ano
    chave: []
    colunas: 101
  unidades_de_medida:
    peso_nascer_gramas: g
  dados_pessoais:
  - coluna: data_nasc
    categoria: data de nascimento
  - coluna: bairro_mae
    categoria: bairro (código) de residência ou ocorrência
  - coluna: codbainasc
    categoria: bairro (código) de residência ou ocorrência
  - coluna: codbaires
    categoria: bairro (código) de residência ou ocorrência
  - coluna: dtnasc
    categoria: data de nascimento
  - coluna: horanasc
    categoria: hora do nascimento
  - coluna: dtnascmae
    categoria: data de nascimento
  eras:
  - desde: 1996-01
    mudanca: novo diretório e leiaute (os arquivos de 1994 e 1995 têm prefixo `DNR`
      e leiaute anterior)
  revisado_em: '2026-11-16'
  versao_fetcher: 0.19.0
---

# Declarações de nascidos vivos (`sinasc-dn`)

## Resumo

Microdados do Sistema de Informações sobre Nascidos Vivos (SINASC/SVSA-MS) de 1994 em diante, agrupados por UF de residência da mãe. Cada linha representa uma Declaração de Nascido Vivo (um nascimento).

## Ficha técnica

<!-- gerado:ficha -->

## Origem e coleta

- **Arquivos preliminares:** Sim (diretório PRELIM)
- **Documentação oficial no FTP:** `/dissemin/publicos/SINASC/ANT/DOCS`, `/dissemin/publicos/SINASC/NOV/DOCS`
- **Tabelas auxiliares no FTP:** `/dissemin/publicos/SINASC/1994_1995/Auxiliar`, `/dissemin/publicos/SINASC/1996_/Auxiliar`

### Diretórios e Padrões de Arquivos (`meta.py`)

| Diretório FTP (`dir`) | Prefixo (`filename_prefix`) | Padrão (`filename_pattern`) | Extensão | Preliminar |
|---|---|---|---|---|
| `/dissemin/publicos/SINASC/1994_1995/Dados/DNRES` | `DNR` | `uf_year_pattern` — UF (2 letras) + ano com 4 dígitos | `dbc` | Não |
| `/dissemin/publicos/SINASC/1996_/Dados/DNRES` | `DN` | `uf_year_pattern` — UF (2 letras) + ano com 4 dígitos | `dbc` | Não |
| `/dissemin/publicos/SINASC/PRELIM/DNRES` | `DN` | `uf_year_pattern` — UF (2 letras) + ano com 4 dígitos (dados preliminares) | `dbc` | Sim |

### Nomenclatura e Armazenamento Local

- **No servidor FTP (`ftp.datasus.gov.br`)**: `DNSP2023.dbc` — `DN` (declaração de nascido vivo) + `SP` (UF de residência da mãe) + `2023` (ano do nascimento). Para 1994–1995 o prefixo é `DNR` (ex.: `DNRSP1994.dbc`). Preliminares ficam em `SINASC/PRELIM/DNRES`.
- **No armazenamento local do `datasus-fetcher`**: `data/sinasc-dn/<AAAA>/sinasc-dn_<AAAA>-<uf>@<AAAAMMDD>.dbc`, por exemplo `data/sinasc-dn/2024/sinasc-dn_2024-br@20261016.dbc` (o sufixo `@AAAAMMDD` é a data do arquivo no FTP; arquivos preliminares levam `-preliminar` no nome do dataset).
- **Documentação e Tabelas Auxiliares associadas**:
  - Documentação (`datasus-metadata/metadata/documentation/sinasc.json`):
    - `/dissemin/publicos/SINASC/ANT/DOCS/NASC98.HLP` (0.1 MB)
    - `/dissemin/publicos/SINASC/NOV/DOCS/Estrutura_SINASC_para_CD.pdf` (0.0 MB)
    - `/dissemin/publicos/SINASC/NOV/DOCS/Legislacao_PDF.pdf` (0.9 MB)
    - `/dissemin/publicos/SINASC/NOV/DOCS/Portaria.pdf` (0.0 MB)
  - Tabelas auxiliares (`datasus-metadata/metadata/auxiliary/sinasc.json`):
    - `/dissemin/publicos/SINASC/1994_1995/Auxiliar/Arq_Para_Tabulacao_Ate_1995.zip` (0.4 MB)
    - `/dissemin/publicos/SINASC/1996_/Auxiliar/Arq_Para_Tabulacao_A_Partir_1996.zip` (3.2 MB)

## Conteúdo

O Sistema de Informações sobre Nascidos Vivos (SINASC) foi implantado pelo Ministério da Saúde em 1990 e é gerido pela Secretaria de Vigilância em Saúde e Ambiente (SVSA/MS), com coleta descentralizada pelas secretarias municipais e estaduais de saúde. Sua finalidade é fornecer dados sobre nascimentos para vigilância e planejamento das ações de saúde da mulher e da criança, em especial indicadores de pré-natal, parto, prematuridade, peso ao nascer e anomalias congênitas, além de ser o denominador oficial de indicadores de mortalidade infantil e materna.

O evento gerador é o nascimento vivo, registrado na Declaração de Nascido Vivo (DN), documento padronizado em todo o território, preenchido no estabelecimento de saúde ou, em partos domiciliares, pelo cartório ou parteira tradicional. A unidade de análise é o nascido vivo; cada registro traz dados da criança, da mãe, da gestação e do parto.

A DN substituiu a coleta heterogênea feita a partir do registro civil, e o SINASC consolidou-se como a principal fonte de dados de natalidade do país, com cobertura estimada acima de 95% em nível nacional (variável entre regiões). A coleta é regulada pela Portaria SVS/MS nº 116/2009; a DN passou por revisões de leiaute, com inclusão de variáveis como o grupo de Robson e a anomalia congênita detalhada em CID-10. O FTP separa dois períodos: 1994–1995 (layout anterior, prefixo `DNR`) e 1996 em diante.

Aplicações: taxa bruta de natalidade e fecundidade, proporção de nascimentos prematuros e de baixo peso, proporção de cesáreas e grupos de Robson, adequação do pré-natal (7 ou mais consultas), gravidez na adolescência, nascidos com anomalias congênitas, perfil por raça/cor e escolaridade da mãe, e denominador para mortalidade infantil (`sim-doinf-*`) e materna (`sim-domat-cid10`).

### Cobertura observada

- Índice do FTP (2026-10): 922 arquivos, de 1994 a 2026, 28 UF(s) com arquivos, última atualização em 2026-09-28.
- Conversão local de amostras (5 arquivo(s) Parquet, de 1994 a 2026), feita em 2026-11-16 com o `datasus-fetcher` 0.19.0: serve de base ao esquema de referência. Períodos fora das amostras podem ter colunas que não aparecem aqui.

### Eras

- **1996-01**: novo diretório e leiaute (os arquivos de 1994 e 1995 têm prefixo `DNR` e leiaute anterior)

### Variáveis de uso mais frequente (resumo da versão anterior desta página)

Colunas do layout 1996 em diante; os anos recentes têm colunas adicionais. Confirme em `Estrutura_SINASC_para_CD.pdf` e use `frame.columns` por ano.

| Coluna (DBF) | Tipo / Formato | Descrição |
|---|---|---|
| `DTNASC` | String `DDMMAAAA` | Data de nascimento. |
| `HORANASC` | String `HHMM` | Hora do nascimento. |
| `SEXO` | Inteiro | Sexo do recém-nascido: `1` masculino, `2` feminino, `0`/`9` ignorado. Em arquivos antigos pode vir como `M`/`F`/`I`. |
| `PESO` | String / Inteiro (g) | Peso ao nascer em gramas. |
| `APGAR1 / APGAR5` | String / Inteiro (0–10) | Índice de Apgar no 1º e no 5º minuto. |
| `RACACOR` | String | Raça/cor do recém-nascido. |
| `CODMUNNASC` | String (IBGE, 6) | Município de ocorrência do nascimento. |
| `CODMUNRES` | String (IBGE, 6) | Município de residência da mãe. |
| `LOCNASC` | String | Local de nascimento: hospital, outro estabelecimento, domicílio, outros. |
| `CODESTAB` | String (CNES, 7) | Estabelecimento de saúde onde ocorreu o nascimento. |
| `IDADEMAE` | Inteiro | Idade da mãe em anos. |
| `ESCMAE` | String | Escolaridade da mãe (anos de estudo, em faixas). |
| `ESTCIVMAE` | String | Estado civil da mãe. |
| `QTDFILVIVO / QTDFILMORT` | Inteiro | Filhos nascidos vivos e perdas fetais/abortos anteriores. |
| `GESTACAO / SEMAGESTAC` | Inteiro | Faixa e número de semanas de gestação. |
| `GRAVIDEZ / PARTO` | Inteiro | Tipo de gravidez (única, dupla…) e de parto (vaginal, cesáreo). |
| `CONSULTAS / CONSPRENAT` | Inteiro | Faixa de consultas de pré-natal (`CONSULTAS`) e número informado (`CONSPRENAT`, layouts recentes). |
| `IDANOMAL / CODANOMAL` | String | Presença de anomalia congênita e sua descrição em CID-10 (capítulo XVII). |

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
| `numero_sequencial_registro` | `CONTADOR` | texto | Contador: número sequencial do registro no arquivo (campo interno) (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `codigo_cartorio` | `CARTORIO` | texto | Cartório de registro civil do nascimento (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `texto_data_registro_cartorio` | `DATA_CART` | texto | Data de registro no cartório (inferido do nome do campo; sem definição na documentação oficial consultada). Texto original (AAAAMMDD): pode ser parcial (dia ou mês zerado, só o ano ou mês e ano); a data completa está em `data_registro_cartorio_legado`. | — | — |
| `data_registro_cartorio_legado` | `DATA_CART_DATA` | data | Data derivada de `texto_data_registro_cartorio`: nula quando o texto é parcial (dia ou mês zerado, só o ano) ou não é uma data válida. | — | — |
| `codigo_local_ocorrencia_legado` | `LOCAL_OCOR` | texto | Local de ocorrência do nascimento (leiaute antigo; equivale a `LOCNASC`). | — | — |
| `codigo_municipio_ocorrencia_legado` | `MUNI_OCOR` | texto | Município de ocorrência do nascimento (leiaute antigo) (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `codigo_coordenadoria_ocorrencia` | `CRS_OCOR` | texto | Coordenadoria Regional de Saúde (CRS) de ocorrência do nascimento (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `codigo_estabelecimento_ocorrencia_legado` | `ESTAB_OCOR` | texto | Estabelecimento de ocorrência do nascimento (leiaute antigo) (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `texto_data_nascimento_legado` | `DATA_NASC` | texto | Data de nascimento (leiaute antigo; equivale a `DTNASC`). Texto original (AAAAMMDD): pode ser parcial (dia ou mês zerado, só o ano ou mês e ano); a data completa está em `data_nascimento_legado`. | — | — |
| `data_nascimento_legado` | `DATA_NASC_DATA` | data | Data derivada de `texto_data_nascimento_legado`: nula quando o texto é parcial (dia ou mês zerado, só o ano) ou não é uma data válida. | — | — |
| `sexo` | `SEXO` | texto | Sexo do falecido. “Ignorado” selecionada em casos especiais como cadáveres mutilados, em estado avançado de decomposição, genitália indefinida ou hermafroditismo. | — | — |
| `peso_nascer_gramas` | `PESO` | inteiro | Peso ao nascer em gramas. | g | — |
| `codigo_raca_cor_legado` | `RACCOR` | texto | Raça/cor do recém-nascido (leiaute antigo) (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `codigo_etnia` | `ETNIA` | texto | Etnia da mãe ou do recém-nascido, quando indígena (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `escore_apgar_1_minuto` | `APGAR1` | texto | Índice de Apgar no 1º minuto. | — | — |
| `escore_apgar_5_minutos` | `APGAR5` | texto | Índice de Apgar no 5º minuto. | — | — |
| `codigo_semanas_gestacao_faixa` | `GESTACAO` | texto | Faixas de semanas de gestação. | — | — |
| `codigo_tipo_gravidez_legado` | `TIPO_GRAV` | texto | Tipo de gravidez (leiaute antigo; equivale a `GRAVIDEZ`) (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `codigo_tipo_parto_legado` | `TIPO_PARTO` | texto | Tipo de parto (leiaute antigo; equivale a `PARTO`) (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `codigo_pre_natal_legado` | `PRE_NATAL` | texto | Número de consultas de pré-natal (leiaute antigo; equivale a `CONSULTAS`) (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `idade_mae_anos_legado` | `IDADE_MAE` | texto | Idade da mãe em anos (leiaute antigo; equivale a `IDADEMAE`). | — | — |
| `codigo_escolaridade_mae_legado` | `INSTR_MAE` | texto | Escolaridade da mãe (leiaute antigo; equivale a `ESCMAE`). | — | — |
| `codigo_area_residencia_legado` | `AREA` | texto | Área de residência da mãe (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `codigo_bairro_residencia_mae` | `BAIRRO_MAE` | texto | Bairro de residência da mãe (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `codigo_municipio_residencia_mae_legado` | `MUNI_MAE` | texto | Município de residência da mãe (leiaute antigo) (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `codigo_coordenadoria_residencia_mae` | `CRS_MAE` | texto | Coordenadoria Regional de Saúde (CRS) de residência da mãe (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `filhos_vivos_legado` | `FIL_VIVOS` | texto | Número de filhos nascidos vivos em gestações anteriores (leiaute antigo) (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `filhos_mortos_legado` | `FIL_MORTOS` | texto | Número de filhos nascidos mortos em gestações anteriores (leiaute antigo) (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `filhos_abortos_legado` | `FIL_ABORT` | texto | Número de perdas fetais e abortos em gestações anteriores (leiaute antigo) (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `numero_exportacao` | `NUM_EXPORT` | texto | Número de exportação do lote (campo interno) (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `indicador_critica` | `CRITICA` | texto | Código da crítica aplicada ao registro (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `codigo_uf_informante` | `UFINFORM` | texto | UF que informou o registro (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `codigo_local_nascimento` | `LOCNASC` | texto | Local de ocorrência do nascimento: 1 hospital; 2 outro estabelecimento de saúde; 3 domicílio; 4 outros; 9 ignorado. | — | — |
| `codigo_estabelecimento` | `CODESTAB` | texto | Código do estabelecimento de saúde constante do Cadastro Nacional de Estabelecimento de Saúde. | — | — |
| `codigo_bairro_nascimento` | `CODBAINASC` | texto | Código do bairro de ocorrência do nascimento (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `codigo_municipio_nascimento` | `CODMUNNASC` | texto | Código do município de ocorrência do nascimento (IBGE). | — | — |
| `idade_mae_anos` | `IDADEMAE` | texto | Idade da mãe. | — | — |
| `codigo_estado_civil_mae` | `ESTCIVMAE` | texto | Situação conjugal da mãe. | — | — |
| `codigo_escolaridade_mae` | `ESCMAE` | texto | Escolaridade da mãe em anos. | — | — |
| `codigo_ocupacao_mae` | `CODOCUPMAE` | texto | Ocupação habitual da mãe (CBO). | — | — |
| `filhos_vivos_codigo` | `QTDFILVIVO` | texto | Número de filhos vivos. | — | — |
| `filhos_mortos_codigo` | `QTDFILMORT` | texto | Número de filhos mortos. Não incluir a criança cujo óbito se notifica na respectiva DO. | — | — |
| `codigo_bairro_residencia` | `CODBAIRES` | texto | Código do bairro de residência da mãe (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `codigo_municipio_residencia` | `CODMUNRES` | texto | Código do município de residência. Em caso de óbito fetal, considerar o município de residência da mãe. | — | — |
| `codigo_tipo_gravidez` | `GRAVIDEZ` | texto | Tipo de gravidez. | — | — |
| `codigo_tipo_parto` | `PARTO` | texto | Tipo de parto. | — | — |
| `faixa_consultas_pre_natal` | `CONSULTAS` | texto | Número de consultas de pré-natal (categorias) (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `texto_data_nascimento` | `DTNASC` | texto | Data do nascimento do falecido. Em caso de óbito fetal as datas de óbito e nascimento deverão ser iguais. Texto original (DDMMAAAA): pode ser parcial (dia ou mês zerado, só o ano ou mês e ano); a data completa está em `data_nascimento`. | — | — |
| `data_nascimento` | `DTNASC_DATA` | data | Data derivada de `texto_data_nascimento`: nula quando o texto é parcial (dia ou mês zerado, só o ano) ou não é uma data válida. | — | — |
| `codigo_raca_cor` | `RACACOR` | texto | Cor informada pelo responsável pelas informações do falecido. | — | — |
| `codigo_anomalia_congenita` | `IDANOMAL` | texto | Indica se foi detectada anomalia congênita (1 sim; 2 não; 9 ignorado). | — | — |
| `cid_anomalia_congenita` | `CODANOMAL` | texto | Código da anomalia congênita (CID-10, capítulo Q). | — | — |
| `codigo_origem_registro` | `ORIGEM` | texto | Origem do registro (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `codigo_cartorio_registro` | `CODCART` | texto | Código do cartório de registro (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `numero_registro_cartorio` | `NUMREGCART` | texto | Número do registro no cartório (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `data_registro_cartorio` | `DTREGCART` | data | Data de registro no cartório (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `codigo_pais_residencia` | `CODPAISRES` | texto | Código do país de residência da mãe (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `texto_hora_nascimento` | `HORANASC` | texto | Hora do nascimento. | — | — |
| `data_cadastro` | `DTCADASTRO` | data | Data do cadastro do óbito. | — | — |
| `numero_lote` | `NUMEROLOTE` | texto | Número do lote. | — | — |
| `versao_sistema` | `VERSAOSIST` | texto | Versão do sistema. | — | — |
| `data_recebimento` | `DTRECEBIM` | data | Data do recebimento. | — | — |
| `diferenca_dias_nascimento_recebimento` | `DIFDATA` | texto | Diferença entre a data de óbito e data do recebimento original da DO ([DTOBITO] – [DTRECORIG]). | — | — |
| `data_recebimento_original_legado` | `DTRECORIG` | data | Data de recebimento original do registro (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `codigo_naturalidade_mae` | `NATURALMAE` | texto | Naturalidade da mãe (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `codigo_municipio_naturalidade_mae` | `CODMUNNATU` | texto | Código do município de naturalidade do falecido. | — | — |
| `serie_escolaridade_mae` | `SERIESCMAE` | texto | Última série escolar concluída pela mãe. | — | — |
| `data_nascimento_mae` | `DTNASCMAE` | data | Data de nascimento da mãe. | — | — |
| `codigo_raca_cor_mae` | `RACACORMAE` | texto | Raça/cor da mãe. | — | — |
| `gestacoes_anteriores_codigo` | `QTDGESTANT` | texto | Número de gestações anteriores. | — | — |
| `partos_normais_codigo` | `QTDPARTNOR` | texto | Número de partos vaginais anteriores. | — | — |
| `partos_cesareos_codigo` | `QTDPARTCES` | texto | Número de partos cesáreos anteriores. | — | — |
| `idade_pai_anos` | `IDADEPAI` | texto | Idade do pai em anos. | — | — |
| `data_ultima_menstruacao` | `DTULTMENST` | data | Data da última menstruação (DUM). | — | — |
| `semanas_gestacao_codigo` | `SEMAGESTAC` | texto | Semanas de gestação com dois algarismos. | — | — |
| `tipo_metodo_estimativa_gestacao` | `TPMETESTIM` | texto | Método usado para estimar a idade gestacional. | — | — |
| `consultas_pre_natal_codigo` | `CONSPRENAT` | texto | Número de consultas de pré-natal (categorias) (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `mes_inicio_pre_natal_codigo` | `MESPRENAT` | texto | Mês de gestação em que o pré-natal começou. | — | — |
| `tipo_apresentacao_recem_nascido` | `TPAPRESENT` | texto | Tipo de apresentação do recém-nascido (cefálico, pélvico ou transverso). | — | — |
| `codigo_trabalho_parto_induzido` | `STTRABPART` | texto | Trabalho de parto induzido (1 sim; 2 não; 3 não se aplica). | — | — |
| `codigo_cesarea_antes_trabalho_parto` | `STCESPARTO` | texto | Cesárea ocorreu antes do trabalho de parto (1 sim; 2 não; 3 não se aplica). | — | — |
| `codigo_grupo_robson` | `TPROBSON` | texto | Grupo de Robson (classificação de partos por perfil obstétrico). | — | — |
| `indicador_dn_epidemiologica` | `STDNEPIDEM` | texto | Indicador de DN do circuito de vigilância epidemiológica (campo interno) (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `indicador_dn_nova` | `STDNNOVA` | texto | Indicador de formulário novo da DN (campo interno) (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `data_recebimento_original` | `DTRECORIGA` | data | Campo Criado no Tratamento para Data do recebimento original. | — | — |
| `codigo_uf_naturalidade_mae` | `CODUFNATU` | texto | Código da UF de naturalidade da mãe (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `codigo_escolaridade_mae_2010` | `ESCMAE2010` | texto | Escolaridade 2010. Nível da última série concluída pela mãe. | — | — |
| `tipo_assistencia_nascimento` | `TPNASCASSI` | texto | Nascimento assistido por (médico, enfermeira/obstetriz, parteira ou outro). | — | — |
| `tipo_funcao_responsavel` | `TPFUNCRESP` | texto | Função do responsável pelo preenchimento (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `tipo_documento_responsavel` | `TPDOCRESP` | texto | Tipo de documento do responsável pelo preenchimento (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `data_declaracao` | `DTDECLARAC` | data | Data da declaração de nascido vivo. | — | — |
| `codigo_escolaridade_mae_agregada` | `ESCMAEAGR1` | texto | Escolaridade da mãe agregada (ormulário a partir de 2010). | — | — |
| `codigo_paridade` | `PARIDADE` | texto | Indica se a mãe teve gestações anteriores (0 nulípara; 1 multípara). | — | — |
| `indice_kotelchuck` | `KOTELCHUCK` | texto | Índice de Kotelchuck de adequação do pré-natal (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `codigo_municipio_cartorio` | `CODMUNCART` | texto | Código IBGE do município do cartório de registro civil (6 dígitos). | — | — |
| `indicador_conferencia_peso` | `CONFPESO` | texto | Indicador de conferência do peso ao nascer (vazio nas versões conferidas). | — | — |
| `endereco_residencia_mae` | `ENDRES` | texto | Endereço de residência da mãe (vazio nas versões conferidas). | — | — |
| `indicador_registro_novo` | `NOVO` | texto | Indicador de registro novo no leiaute histórico (código da fonte). | — | — |
| `codigo_raca_cor_rn_legado` | `RACACOR_RN` | texto | Raça/cor do recém-nascido em versão intermediária do leiaute (código da fonte). | — | — |
| `codigo_raca_cor_rn_intermediario` | `RACACORN` | texto | Raça/cor do recém-nascido em versão intermediária do leiaute (código da fonte). | — | — |
| `sigla_uf_arquivo` | `sigla_uf_arquivo` | texto | UF do arquivo de origem no FTP (sigla em minúsculas, ou br para arquivos nacionais), gravada pelo conversor. | — | — |

## No lake

- **Dataset no lake:** `datasus/sinasc-dn`, particionado por `ano` (diretórios `chave=valor`). A UF do arquivo de origem vai na coluna `sigla_uf_arquivo` (as linhas do período saem ordenadas por ela) e o nome do arquivo bruto, na coluna `_origem`; os arquivos de uma mesma partição compartilham um Parquet.
- **Chave:** sem chave natural declarada. Nenhuma combinação de colunas foi conferida como única nas amostras; para tirar duplicatas, defina a chave por consulta (ver Cuidados de uso).
- **Tipos nas amostras** (número de colunas): data: 7, inteiro: 2, texto: 89.
- **Transformações do conversor** (`datasus-fetcher` 0.19.0, `wrangle_datasus` e `LakeConverter`): nomes de coluna em minúsculas; textos aparados (espaços das pontas saem); valores de preenchimento (texto vazio, `NA`, `null`, `None` e códigos como `999999` e `00000000`, conforme a lista `SENTINEL_NULLS` do pacote) viram nulo; colunas de código (CID, CNES, município, procedimento, CEP, número de AIH e semelhantes) ficam como texto, preservando zeros à esquerda; colunas de data no formato `AAAAMMDD` viram data (valores inválidos interrompem a conversão em vez de virarem nulo); valores monetários com casas decimais ficam como decimal exato; registros marcados como excluídos no DBF são descartados; arquivos DBC sem nenhuma linha passam pela mesma limpeza dos demais (desde a 0.25.2; até a 0.25.1 saíam sem a limpeza).
- **Esquema de referência:** `sinasc-dn.schema.json`, gerado por conversão local de amostras. Tipos listados com mais de um valor variam entre partições.

## Cuidados de uso

<!-- gerado:epocas -->
- **Rótulo por época:** nestas colunas o código muda de sentido com o tempo, e a tabela de cada período está em [`dominio-epocas`](dominio-epocas.md). Fora dos períodos abaixo a linha fica sem rótulo, de propósito.
  - `codigo_semanas_gestacao_faixa`: de 2001 em diante (`dominio-sinasc/semanas`). Sem rótulo no dado em 1994 a 2000.
  - `codigo_tipo_parto_legado`: 1994 a 1995 (`dominio-sinasc/parto`).
  - `codigo_pre_natal_legado`: 1994 a 1995 (`dominio-sinasc/prenatal`).
  - `codigo_escolaridade_mae_legado`: 1994 a 1995 (`dominio-sinasc/instruc`).
  - `codigo_estabelecimento`: de 2006 em diante (`dominio-comum/cnes26`). Sem rótulo no dado em 2000 a 2005.
  - `codigo_escolaridade_mae`: de 2004 em diante (`dominio-sinasc/instruc`). Sem rótulo no dado em 1996 a 2003.
<!-- /gerado:epocas -->
- **Contagem em dobro:** a fonte publica um arquivo nacional e também os estaduais, e o lake guarda os dois. A partir de 1996 (2026 só com arquivos preliminares) as linhas `br` somam o mesmo que as das 27 UFs, então somar tudo dobra o total. Em 1994 e 1995 só há arquivos estaduais. Para contar cada registro uma vez em toda a série, use só as UFs: `dados.filter(pl.col("sigla_uf_arquivo") != "br")`. O arquivo preliminar só entra no lake enquanto não há o definitivo; num lake convertido por versão anterior do pacote, 2025 tem os dois e o total quadruplica: exclua ali também as linhas de 2025 com `_origem` terminado em `_preliminar`.
- **Colunas que não existem em todo o período:** 85 colunas aparecem só em parte das amostras (a coluna `Período` do dicionário dá o intervalo amostrado); consultas sobre vários períodos devem tolerar colunas ausentes (ex.: `pl.scan_parquet(..., missing_columns="insert")` ou `diagonal_relaxed`). Evidência: conversão local de amostras em 2026-11-16, `datasus-fetcher` 0.19.0.
- **Dado pessoal:** as colunas listadas em `dados_pessoais` no cabeçalho são o inventário por nome de coluna; atributos demográficos e territoriais (sexo, raça/cor, idade, município de residência) não entram na lista, mas combinados podem identificar uma pessoa.

## Exemplos

### Consulta sobre o lake (polars)

Quantas linhas há por período e por UF do arquivo de origem? (confere a cobertura do lake antes de qualquer análise)

```python
from pathlib import Path

import polars as pl

arquivos = sorted(Path("lake/datasus/sinasc-dn").glob("**/*.parquet"))
dados = pl.concat(  # períodos diferentes têm colunas e tipos diferentes
    [pl.scan_parquet(a, hive_partitioning=True) for a in arquivos],
    how="diagonal_relaxed",
)

(dados.group_by("ano", "sigla_uf_arquivo").agg(pl.len().alias("linhas")).sort("ano", "sigla_uf_arquivo").collect())
```

O caminho `lake/` é a raiz do lake (a pasta que contém `datasus/`). A consulta foi executada sobre a conversão local de amostras de 2026-11-16.

### Pela linha de comando (`datasus-fetcher`)

```bash
# o que o FTP publica para o dataset (arquivos e tamanho)
datasus-fetcher list sinasc-dn

# baixa um recorte, com a documentação oficial e as tabelas auxiliares (`--dry-run` só lista)
datasus-fetcher sync sinasc-dn -o ./data --start 2020 --end 2024 --docs --aux

# converte o que foi baixado para o lake (Parquet particionado)
datasus-fetcher convert -i ./data -o ./lake --dataset sinasc-dn
```

## Referências

- **Servidor FTP do DATASUS**: `ftp://ftp.datasus.gov.br/dissemin/publicos/SINASC/1994_1995/Dados/DNRES`
- **Portal de Transferência de Arquivos do DATASUS**: https://datasus.saude.gov.br/transferencia-de-arquivos/
- **TabNet DATASUS**: https://datasus.saude.gov.br/informacoes-de-saude-tabnet/
- **Ministério da Saúde / SVSA — Sistema de Informações sobre Nascidos Vivos (SINASC)**: https://www.gov.br/saude/pt-br/composicao/svsa/sistemas-de-informacao/sinasc
- **Documentação no FTP (`DOCS`)**: `Estrutura_SINASC_para_CD.pdf`, `NASC98.HLP` (layout até 1995), `Legislacao_PDF.pdf` e `Portaria.pdf`.
- **Manual de Instruções para o Preenchimento da Declaração de Nascido Vivo** (Ministério da Saúde/SVS).
- **PCDaS / Fiocruz** — plataforma de dados com séries do SINASC: https://pcdas.icict.fiocruz.br/
- **Wiki Saúde** (DATASUS): https://wiki.saude.gov.br/
