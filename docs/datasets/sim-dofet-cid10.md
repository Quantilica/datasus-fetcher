---
dataset:
  id: sim-dofet-cid10
  fonte: datasus
  titulo: Declarações de Óbito Fetais CID-10
  resumo: 'Declarações de Óbito Fetais CID-10 do DATASUS: um óbito fetal, a partir
    de 1996 (CID-10).'
  orgao: Ministério da Saúde — Secretaria de Vigilância em Saúde e Ambiente (SVSA),
    Coordenação-Geral de Informações e Análise Epidemiológicas (CGIAE)
  pagina_oficial: ftp://ftp.datasus.gov.br/dissemin/publicos/SIM/
  licenca: 'Sem licença declarada; dados públicos pela Lei 12.527/2011 (LAI) e Decreto
    8.777/2016 (declaração do próprio fetcher, `FetcherInfo.licenca`); os informes
    técnicos do DATASUS citam o art. 8º da LAI (transparência ativa): https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2011/lei/l12527.htm'
  periodicidade: anual (um arquivo por UF ou nacional, por ano)
  cobertura:
    inicio: '1996'
    fim: em-curso
  unidade: um óbito fetal, a partir de 1996 (CID-10)
  granularidade:
    espacial: município de residência e de ocorrência do óbito
    temporal: dia do óbito; arquivo anual
  formato_bruto: DBC (DBF comprimido com PKWARE DCL), codificação latin1, um arquivo
    por ano (por UF de residência no dataset `do`; nacional nos recortes)
  lake:
    estado: convertido
    particoes:
    - ano
    chave: []
    colunas: 132
  dados_pessoais:
  - coluna: dtnasc
    categoria: data de nascimento
  - coluna: baires
    categoria: bairro (código) de residência ou ocorrência
  - coluna: codbaires
    categoria: bairro (código) de residência ou ocorrência
  - coluna: crm
    categoria: número de registro profissional (CRM) do médico que atestou
  eras: []
  revisado_em: '2026-11-16'
  versao_fetcher: 0.19.0
  unidades_de_medida:
    diferenca_dias_obito_recebimento: dias
    dias_obito_conclusao: dias
    dias_obito_inicio_investigacao: dias
    dias_investigacao_infantil: dias
---

# Declarações de Óbito Fetais CID-10 (`sim-dofet-cid10`)

## Resumo

Microdados nacionais do SIM/SVSA-MS com as Declarações de Óbito fetais de 1996 a 2025 (CID-10). Cada linha é um óbito fetal registrado, com dados do feto, da mãe e da gestação.

## Ficha técnica

<!-- gerado:ficha -->

## Origem e coleta

- **Arquivos preliminares:** Não
- **Documentação oficial no FTP:** `/dissemin/publicos/SIM/CID9/DOCS`, `/dissemin/publicos/SIM/CID10/DOCS`
- **Tabelas auxiliares no FTP:** `/dissemin/publicos/SIM/CID9/TAB`, `/dissemin/publicos/SIM/CID10/TAB`

### Diretórios e Padrões de Arquivos (`meta.py`)

| Diretório FTP (`dir`) | Prefixo (`filename_prefix`) | Padrão (`filename_pattern`) | Extensão | Preliminar |
|---|---|---|---|---|
| `/dissemin/publicos/SIM/CID10/DOFET` | `DOFET` | `year2_pattern` — ano com 2 dígitos (arquivo nacional, sem UF) | `dbc` | Não |

### Nomenclatura e Armazenamento Local

- **No servidor FTP (`ftp.datasus.gov.br`)**: `DOFET23.dbc` — `DOFET` (óbitos fetais) + `23` (ano com 2 dígitos, 2023); arquivo nacional, sem sufixo de UF.
- **No armazenamento local do `datasus-fetcher`**: `data/sim-dofet-cid10/<AAAA>/sim-dofet-cid10_<AAAA>@<AAAAMMDD>.dbc`, por exemplo `data/sim-dofet-cid10/2024/sim-dofet-cid10_2024@20261016.dbc` (o sufixo `@AAAAMMDD` é a data do arquivo no FTP; arquivos preliminares levam `-preliminar` no nome do dataset).
- **Documentação e Tabelas Auxiliares associadas**:
  - Documentação (`datasus-metadata/metadata/documentation/sim.json`):
    - `/dissemin/publicos/SIM/CID9/DOCS/Docs-Tabs-CID9.zip` (0.7 MB)
    - `/dissemin/publicos/SIM/CID9/DOCS/INTRO.pdf` (0.0 MB)
    - `/dissemin/publicos/SIM/CID9/DOCS/MORT98.HLP` (0.1 MB)
    - `/dissemin/publicos/SIM/CID9/DOCS/MTAB16M.pdf` (2.3 MB)
    - `/dissemin/publicos/SIM/CID10/DOCS/Docs_Tabs_CID10.zip` (2.3 MB)
    - `/dissemin/publicos/SIM/CID10/DOCS/Estrutura_do_SIM_2025.pdf` (0.6 MB)
    - `/dissemin/publicos/SIM/CID10/DOCS/Estrutura_SIM_Anterior.pdf` (0.1 MB)
    - `/dissemin/publicos/SIM/CID10/DOCS/Estrutura_SIM_para_CD.pdf` (0.4 MB)
    - `/dissemin/publicos/SIM/CID10/DOCS/Legislacao_PDF.pdf` (0.9 MB)
    - `/dissemin/publicos/SIM/CID10/DOCS/Portaria.pdf` (0.0 MB)
  - Tabelas auxiliares (`datasus-metadata/metadata/auxiliary/sim.json`):
    - `/dissemin/publicos/SIM/CID9/TAB/OBITOS_CID9_TAB.zip` (0.4 MB)
    - `/dissemin/publicos/SIM/CID10/TAB/CNVS_CID10_v2019.rar` (1.1 MB)
    - `/dissemin/publicos/SIM/CID10/TAB/OBITOS_CID10_TAB.zip` (10.3 MB)

## Conteúdo

O Sistema de Informação sobre Mortalidade (SIM) foi criado pelo Ministério da Saúde em 1975 e hoje é gerido pela Secretaria de Vigilância em Saúde e Ambiente (SVSA/MS), por meio da Coordenação-Geral de Informações e Análises Epidemiológicas (CGIAE), com descentralização para as secretarias municipais e estaduais de saúde. Sua finalidade é prover estatísticas vitais de mortalidade para vigilância epidemiológica, planejamento e avaliação de políticas, com cobertura nacional e identificação do local de residência e de ocorrência. O evento gerador é o óbito, registrado na Declaração de Óbito (DO), documento padronizado em todo o país e de preenchimento obrigatório pelo médico (ou, na ausência, por duas testemunhas em cartório). A DO é organizada em nove blocos (identificação, residência, ocorrência, fetal/menor de 1 ano, condições da mãe, causas do óbito, médico, causas externas, cartório e localidade sem médico) e é alimentada nos municípios, com consolidação estadual e federal.

O recorte fetal reúne as Declarações de Óbito com `TIPOBITO = 1`, isto é, mortes ocorridas antes da expulsão ou extração completa do produto da concepção, independentemente da duração da gestação, com 22 semanas ou mais de gestação ou peso a partir de 500 g conforme as definições adotadas pela vigilância. O bloco IV da DO (óbito fetal ou menor de 1 ano) e as informações sobre a mãe (idade, escolaridade, filhos anteriores) e a gestação (semanas, tipo de gravidez e de parto) são o foco desta base.

A principal ruptura histórica é a mudança de classificação: a CID-9 vigorou até 1995 e a CID-10 passou a ser usada a partir de 1996, o que torna as séries de causa de morte não diretamente comparáveis sem compatibilização (por exemplo, por agrupamentos de causas). O FTP organiza os arquivos em dois blocos (`SIM/CID9` e `SIM/CID10`), cada um com seu layout, sua pasta de documentação (`DOCS`) e seus arquivos de tabulação (`TAB`). Portarias que regulam a vigilância de óbitos específicos (maternos, Portaria GM/MS nº 1.119/2008; infantis e fetais, Portaria GM/MS nº 72/2010) e o fluxo de coleta de dados do SIM e do SINASC (Portaria SVS/MS nº 116/2009) ampliaram a investigação e melhoraram a captação. Os dados dos anos mais recentes são divulgados primeiro como preliminares e depois consolidados.

Cobertura no FTP: 1996 a 2025, em um único arquivo nacional por ano. Indicadores: taxa de mortalidade fetal, mortalidade perinatal (em conjunto com óbitos neonatais precoces do SIM e nascidos vivos do SINASC), óbito fetal por peso e por idade gestacional, e análise de evitabilidade.

### Cobertura observada

- Índice do FTP (2026-10): 30 arquivos, de 1996 a 2025, 1 UF(s) com arquivos, última atualização em 2026-08-28.
- Conversão local de amostras (5 arquivo(s) Parquet, de 1996 a 2025), feita em 2026-11-16 com o `datasus-fetcher` 0.19.0: serve de base ao esquema de referência. Períodos fora das amostras podem ter colunas que não aparecem aqui.

### Variáveis de uso mais frequente (resumo da versão anterior desta página)

Layout CID-10 nacional publicado em `SIM/CID10/DOFET`; os nomes abaixo seguem o layout da DO. Confirme a presença de cada coluna por ano em `Estrutura_do_SIM_2025.pdf` (colunas novas, como `SEMAGESTAC`, existem só em anos recentes).

| Coluna (DBF) | Tipo / Formato | Descrição |
|---|---|---|
| `TIPOBITO` | String | Tipo de óbito (`1` = fetal). |
| `DTOBITO` | String `DDMMAAAA` | Data do óbito fetal. |
| `SEXO` | Inteiro | Sexo do feto: `1`, `2`, `0`/`9` ignorado. |
| `RACACOR` | String | Raça/cor do feto. |
| `PESO` | String / Inteiro (g) | Peso ao nascer em gramas. |
| `SEMAGESTAC` | String / Inteiro | Semanas de gestação. |
| `GESTACAO` | Inteiro | Faixa de duração da gestação (`1` <22 semanas … `6` 42 ou mais). |
| `GRAVIDEZ` | Inteiro | Tipo de gravidez: única, dupla, tripla ou mais. |
| `PARTO` | Inteiro | Tipo de parto: vaginal ou cesáreo. |
| `OBITOPARTO` | String | Momento do óbito em relação ao parto: antes, durante ou depois. |
| `IDADEMAE` | String / Inteiro | Idade da mãe em anos. |
| `ESCMAE` | String | Escolaridade da mãe. |
| `QTDFILVIVO / QTDFILMORT` | Inteiro | Número de filhos tidos nascidos vivos e perdas fetais anteriores. |
| `CODMUNRES` | String (IBGE, 6) | Município de residência da mãe. |
| `CODMUNOCOR` | String (IBGE, 6) | Município de ocorrência. |
| `CAUSABAS` | String (CID-10) | Causa básica do óbito fetal (CID-10, em geral capítulo XVI). |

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
| `texto_data_obito` | `DTOBITO` | texto | Data em que occoreu o óbito. Texto original (DDMMAAAA): pode ser parcial (dia ou mês zerado, só o ano ou mês e ano); a data completa está em `data_obito`. | — | — |
| `data_obito` | `DTOBITO_DATA` | data | Data derivada de `texto_data_obito`: nula quando o texto é parcial (dia ou mês zerado, só o ano) ou não é uma data válida. | — | — |
| `codigo_tipo_obito` | `TIPOBITO` | texto | Tipo do óbito Óbito fetal: morte antes da expulsão ou da extração completa do corpo da Mãe, independentemente da duração da gravidez. Indica o óbito o fato de o feto, depois da expulsão do corpo materno, não respirar nem apresentar nenhum outro sinal de vida, como batimentos do coração, pulsações do cordão umbilical ou movimentos efetivos dos músculos de contração voluntária. | — | — |
| `codigo_estado_civil` | `ESTCIV` | texto | Situação conjugal do falecido informada pelos familiares. | — | — |
| `codigo_escolaridade` | `ESC` | texto | Escolaridade em anos. | — | — |
| `sexo` | `SEXO` | texto | Sexo do falecido. “Ignorado” selecionada em casos especiais como cadáveres mutilados, em estado avançado de decomposição, genitália indefinida ou hermafroditismo. | — | — |
| `texto_data_nascimento` | `DTNASC` | texto | Data do nascimento do falecido. Em caso de óbito fetal as datas de óbito e nascimento deverão ser iguais. Texto original (DDMMAAAA): pode ser parcial (dia ou mês zerado, só o ano ou mês e ano); a data completa está em `data_nascimento`. | — | — |
| `data_nascimento` | `DTNASC_DATA` | data | Data derivada de `texto_data_nascimento`: nula quando o texto é parcial (dia ou mês zerado, só o ano) ou não é uma data válida. | — | — |
| `codigo_idade` | `IDADE` | texto | Idade do falecido em minutos, horas, dias, meses ou anos. | — | — |
| `idade_unidade` | `IDADE_UNIDADE` | texto | Unidade da idade (`minutos`, `horas`, `dias`, `meses` ou `anos`), derivada de IDADE; nula se a idade é ignorada ou impossível. | — | — |
| `idade_quantidade` | `IDADE_QUANTIDADE` | inteiro | Quantidade da idade na unidade de `idade_unidade`, derivada de IDADE; com o prefixo de 100 anos ou mais já vem somada (unidade `anos`). Nula se a idade é ignorada ou impossível. | — | — |
| `idade_anos` | `IDADE_ANOS` | inteiro | Anos completos, derivados de IDADE: a quantidade quando a unidade é `anos`, 0 para unidades menores. Nulo se a idade é ignorada ou impossível. | anos | — |
| `codigo_local_ocorrencia` | `LOCOCOR` | texto | Local de ocorrência do óbito. | — | — |
| `codigo_registro_legado` | `CODIGO` | texto | Código do leiaute antigo do SIM sem definição na documentação consultada. | — | — |
| `codigo_municipio_ocorrencia` | `CODMUNOCOR` | texto | Código relativo ao município onde ocorreu o óbito. | — | — |
| `codigo_municipio_residencia` | `CODMUNRES` | texto | Código do município de residência. Em caso de óbito fetal, considerar o município de residência da mãe. | — | — |
| `codigo_bairro_residencia_legado` | `BAIRES` | texto | Bairro de residência do falecido (código) (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `codigo_area_residencia_legado` | `AREARES` | texto | Área de residência do falecido (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `codigo_ocupacao_legado` | `OCUPACAO` | texto | Ocupação do falecido (leiaute antigo; equivale a `OCUP`). | — | — |
| `codigo_naturalidade` | `NATURAL` | texto | Município e Unidade da Federação onde o falecido nasceu. Se estrangeiro informar País. | — | — |
| `codigo_escolaridade_legado` | `INSTRUCAO` | texto | Escolaridade do falecido (leiaute antigo; equivale a `ESC`). | — | — |
| `codigo_ocupacao_pai_legado` | `OCUPPAI` | texto | Ocupação do pai (leiaute antigo). | — | — |
| `codigo_escolaridade_pai_legado` | `INSTRPAI` | texto | Escolaridade do pai (leiaute antigo). | — | — |
| `codigo_ocupacao_mae` | `OCUPMAE` | texto | Tipo de trabalho exercido habitualmente pela Mãe, de acordo com Classificação Brasileira de Ocupações – CBO 2002. No caso da mãe do falecido(a) ser “aposentada”, preencher com a ocupação habitual anterior. | — | — |
| `idade_mae_anos` | `IDADEMAE` | texto | Idade da mãe. | — | — |
| `codigo_escolaridade_mae` | `ESCMAE` | texto | Escolaridade da mãe em anos. | — | — |
| `codigo_escolaridade_mae_legado` | `INSTRMAE` | texto | Escolaridade da mãe (leiaute antigo; equivale a `ESCMAE`). | — | — |
| `filhos_vivos_legado` | `FILHVIVOS` | texto | Número de filhos tidos vivos pela mãe (leiaute antigo; equivale a `QTDFILVIVO`). | — | — |
| `filhos_vivos_codigo` | `QTDFILVIVO` | texto | Número de filhos vivos. | — | — |
| `filhos_mortos_codigo` | `QTDFILMORT` | texto | Número de filhos mortos. Não incluir a criança cujo óbito se notifica na respectiva DO. | — | — |
| `filhos_mortos_legado` | `FILHMORT` | texto | Número de filhos tidos mortos pela mãe (leiaute antigo; equivale a `QTDFILMORT`). | — | — |
| `semanas_gestacao_legado` | `SEMANGEST` | texto | Semanas de gestação (leiaute antigo; equivale a `GESTACAO`). | — | — |
| `codigo_semanas_gestacao_faixa` | `GESTACAO` | texto | Faixas de semanas de gestação. | — | — |
| `codigo_tipo_gravidez_legado` | `TIPOGRAV` | texto | Tipo de gravidez (leiaute antigo; equivale a `GRAVIDEZ`). | — | — |
| `codigo_tipo_gravidez` | `GRAVIDEZ` | texto | Tipo de gravidez. | — | — |
| `codigo_tipo_parto` | `PARTO` | texto | Tipo de parto. | — | — |
| `codigo_obito_parto` | `OBITOPARTO` | texto | Momento do óbito em relação ao parto. | — | — |
| `codigo_tipo_parto_legado` | `TIPOPARTO` | texto | Tipo de parto (leiaute antigo; equivale a `PARTO`). | — | — |
| `peso_nascer_texto` | `PESO` | texto | Peso ao nascer em gramas. | — | — |
| `peso_nascer_codigo_legado` | `PESONASC` | texto | Peso ao nascer em gramas (leiaute antigo; equivale a `PESO`). | — | — |
| `codigo_assistencia_medica` | `ASSISTMED` | texto | Se refere ao atendimento médico continuado que o paciente recebeu, ou não, durante a enfermidade que ocasionou o óbito. | — | — |
| `codigo_atestante` | `ATESTANTE` | texto | Condição do médico atestante. | — | — |
| `codigo_exame` | `EXAME` | texto | Realização de exame. | — | — |
| `codigo_cirurgia` | `CIRURGIA` | texto | Realização de cirurgia. | — | — |
| `codigo_necropsia` | `NECROPSIA` | texto | Refere-se a execução ou não de necropsia para confirmação do diagnóstico. | — | — |
| `codigo_obito_gravidez` | `OBITOGRAV` | texto | Óbito na gravidez. | — | — |
| `codigo_obito_puerperio` | `OBITOPUERP` | texto | Óbito no puerpério. | — | — |
| `cid_causa_basica` | `CAUSABAS` | texto | Causa básica da DO. | — | — |
| `codigo_tipo_violencia_legado` | `TIPOVIOL` | texto | Tipo de violência (leiaute antigo) (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `codigo_tipo_acidente_legado` | `TIPOACID` | texto | Tipo de acidente (leiaute antigo) (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `codigo_fonte_informacao_legado` | `FONTINFO` | texto | Fonte de informação sobre a circunstância do óbito por causa externa (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `codigo_acidente_trabalho` | `ACIDTRAB` | texto | Indica se o evento que desencadeou o óbito está relacionado ao processo de trabalho. | — | — |
| `codigo_local_acidente_legado` | `LOCACID` | texto | Local de ocorrência do acidente ou da violência (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `codigo_critica` | `CRITICA` | texto | Código da crítica aplicada ao registro (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `numero_exportacao` | `NUMEXPORT` | texto | Número de exportação do lote (campo interno) (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `codigo_coordenadoria_ocorrencia` | `CRSOCOR` | texto | Coordenadoria Regional de Saúde (CRS) do local de ocorrência (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `codigo_coordenadoria_residencia` | `CRSRES` | texto | Coordenadoria Regional de Saúde (CRS) do local de residência (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `codigo_raca_cor` | `RACACOR` | texto | Cor informada pelo responsável pelas informações do falecido. | — | — |
| `codigo_etnia` | `ETNIA` | texto | Etnia do falecido, quando indígena (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `codigo_uf_informante` | `UFINFORM` | texto | UF que informou o registro (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `codigo_bairro_residencia` | `CODBAIRES` | texto | Código do bairro de residência do falecido (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `codigo_ocupacao` | `OCUP` | texto | Tipo de trabalho que o falecido desenvolveu na maior parte de sua vida produtiva. Preenchimento de acordo com Classificação Brasileira de Ocupações – CBO 2002. | — | — |
| `codigo_estabelecimento` | `CODESTAB` | texto | Código do estabelecimento de saúde constante do Cadastro Nacional de Estabelecimento de Saúde. | — | — |
| `cid_linha_a` | `LINHAA` | texto | CIDs informados na Linha A da DO referente ao diagnóstico na Linha A da DO (causa terminal - doença ou estado mórbido que causou diretamente a morte). | — | — |
| `cid_linha_b` | `LINHAB` | texto | CIDs informados na Linha B da DO referente ao diagnóstico na Linha B da DO (causa antecedente ou conseqüencial - estado mórbido, se existir, que produziu a causa direta da morte registrada na linha A). | — | — |
| `cid_linha_c` | `LINHAC` | texto | CIDs informados na Linha C da DO referente ao diagnóstico na Linha C da DO (causa antecedente ou conseqüencial - estado mórbido, se existir, que produziu a causa. | — | — |
| `cid_linha_d` | `LINHAD` | texto | CIDs informados na Linha D da DO referente ao diagnóstico na Linha D da DO (causa básica – estado mórbido, se existir, que produziu a causa direta da morte registrada na linha A). | — | — |
| `cid_linha_ii` | `LINHAII` | texto | CIDs informados na Parte II da DO. | — | — |
| `codigo_circunstancia_obito` | `CIRCOBITO` | texto | Tipo de morte violenta ou circunstâncias em que se deu a morte não natural. | — | — |
| `codigo_fonte_informacao` | `FONTE` | texto | fonte de informação utilizada para o preenchimento dos campos 48 e 49. | — | — |
| `codigo_origem_registro` | `ORIGEM` | texto | Origem do registro: 01 Oracle; 02 banco estadual disponibilizado via FTP; 03 banco SEADE; 9 ignorado. | — | — |
| `texto_hora_obito` | `HORAOBITO` | texto | Horário do óbito. | — | — |
| `codigo_municipio_svo_iml` | `COMUNSVOIM` | texto | Código do município do SVO ou do IML. | — | — |
| `data_atestado` | `DTATESTADO` | data | Data em que o atestado foi assinado. | — | — |
| `indicador_obito_investigado` | `TPPOS` | texto | Óbito investigado. | — | — |
| `data_investigacao` | `DTINVESTIG` | data | Data da investigação do óbito. | — | — |
| `cid_causa_basica_original` | `CAUSABAS_O` | texto | Causa básica informada antes da resseleção. | — | — |
| `data_cadastro` | `DTCADASTRO` | data | Data do cadastro do óbito. | — | — |
| `codigo_fonte_investigacao` | `FONTEINV` | texto | Fonte de investigação. | — | — |
| `data_recebimento` | `DTRECEBIM` | data | Data do recebimento. | — | — |
| `data_recebimento_original_legado` | `DTRECORIG` | data | Data de recebimento original do registro (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `data_recebimento_original` | `DTRECORIGA` | data | Campo Criado no Tratamento para Data do recebimento original. | — | — |
| `cid_causa_materna` | `CAUSAMAT` | texto | CID da causa externa associada a uma causa materna. | — | — |
| `codigo_escolaridade_2010` | `ESC2010` | texto | Escolaridade 2010. Nível da última série concluída pelo falecido. | — | — |
| `codigo_escolaridade_mae_2010` | `ESCMAE2010` | texto | Escolaridade 2010. Nível da última série concluída pela mãe. | — | — |
| `indicador_do_epidemiologica` | `STDOEPIDEM` | texto | Status de DO Epidemiológica. | — | — |
| `indicador_do_nova` | `STDONOVA` | texto | Status de DO Nova. | — | — |
| `data_cadastro_investigacao` | `DTCADINV` | data | Data do cadastro de investigação. | — | — |
| `tipo_obito_ocorrencia` | `TPOBITOCOR` | texto | Momento do óbito em relação à gestação, parto ou puerpério (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `data_cadastro_investigacao_infantil` | `DTCADINF` | data | Quando preenchido indica se a investigação foi realizada. | — | — |
| `codigo_morte_parto` | `MORTEPARTO` | texto | Momento do óbito em relação ao parto após investigação. | — | — |
| `codigo_municipio_cartorio` | `CODMUNCART` | texto | Código do município do cartório de registro (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `numero_registro_cartorio` | `NUMREGCART` | texto | Número do registro do óbito no cartório (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `codigo_cartorio_registro` | `CODCART` | texto | Código do cartório de registro do óbito (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `data_registro_cartorio` | `DTREGCART` | data | Data do registro do óbito no cartório (DDMMAAAA) (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `codigo_municipio_naturalidade` | `CODMUNNATU` | texto | Código do município de naturalidade do falecido. | — | — |
| `serie_escolaridade_falecido` | `SERIESCFAL` | texto | Última série escolar concluída pelo falecido. | — | — |
| `descricao_estabelecimento_ocorrencia` | `ESTABDESCR` | texto | Descrição do estabelecimento de ocorrência do óbito (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `serie_escolaridade_mae` | `SERIESCMAE` | texto | Última série escolar concluída pela mãe. | — | — |
| `semanas_gestacao_codigo` | `SEMAGESTAC` | texto | Semanas de gestação com dois algarismos. | — | — |
| `tipo_morte_ocorrencia` | `TPMORTEOCO` | texto | Situação gestacional ou pósgestacional em que ocorreu o óbito. | — | — |
| `cid_causa_basica_pre_investigacao` | `CB_PRE` | texto | Causa básica (CID-10) antes da investigação do óbito (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `codigo_medico_atestante` | `MEDICO` | texto | Identificação do médico que atestou o óbito (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `numero_crm_medico` | `CRM` | texto | Número do CRM do médico que assinou a declaração de óbito. | — | — |
| `numero_lote` | `NUMEROLOTE` | texto | Número do lote. | — | — |
| `cid_linha_a_original` | `LINHAA_O` | texto | Linha A do atestado de óbito, conforme informada na origem (antes de qualquer correção) (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `cid_linha_b_original` | `LINHAB_O` | texto | Linha B do atestado de óbito, conforme informada na origem (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `cid_linha_c_original` | `LINHAC_O` | texto | Linha C do atestado de óbito, conforme informada na origem (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `cid_linha_d_original` | `LINHAD_O` | texto | Linha D do atestado de óbito, conforme informada na origem (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `cid_linha_ii_original` | `LINHAII_O` | texto | Parte II do atestado de óbito, conforme informada na origem (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `codigo_status_codificacao` | `STCODIFICA` | texto | Status de instalação. | — | — |
| `indicador_codificado` | `CODIFICADO` | texto | Informa se formulario foi codificado. | — | — |
| `versao_sistema` | `VERSAOSIST` | texto | Versão do sistema. | — | — |
| `versao_seletor_causa_basica` | `VERSAOSCB` | texto | Versão do seletor de causa básica. | — | — |
| `cid_atestado` | `ATESTADO` | texto | CIDs informados no atestado. | — | — |
| `codigo_escolaridade_mae_agregada` | `ESCMAEAGR1` | texto | Escolaridade da mãe agregada (ormulário a partir de 2010). | — | — |
| `codigo_escolaridade_falecido_agregada` | `ESCFALAGR1` | texto | Escolaridade do falecido agregada (formulário a partir de 2010). | — | — |
| `diferenca_dias_obito_recebimento` | `DIFDATA` | inteiro | Diferença entre a data de óbito e data do recebimento original da DO ([DTOBITO] – [DTRECORIG]). | dias | — |
| `dias_obito_conclusao` | `NUDIASOBCO` | inteiro | Diferença entre a data óbito e a data conclusão da investigação, em dias. | dias | — |
| `dias_obito_inicio_investigacao` | `NUDIASOBIN` | inteiro | Número de dias entre o óbito e o início da investigação. | dias | — |
| `data_conclusao_investigacao` | `DTCONINV` | data | Data da conclusão da investigação. | — | — |
| `codigo_fontes_investigacao` | `FONTES` | texto | Combinado de caracteres conforme o preenchimento dos campos de fontes (FONTENTREV, FONTEAMBUL, FONTEPRONT, FONTESVO, FONTEIML, FONTEPROF): se preenchido caractere “S”, se o campo estiver vazio caractere “X”. | — | — |
| `tipo_resgate_informacao` | `TPRESGINFO` | texto | Informa se a investigação permitiu o resgate de alguma causa de óbito não informado, ou a correção de alguma antes informada. | — | — |
| `tipo_nivel_investigador` | `TPNIVELINV` | texto | Tipo de nível investigador. | — | — |
| `dias_investigacao_infantil` | `NUDIASINF` | inteiro | Número de dias entre datas do processo de investigação do óbito (inferido do nome do campo; sem definição na documentação oficial consultada). | dias | — |
| `data_conclusao_caso` | `DTCONCASO` | data | Data de conclusão do caso. | — | — |
| `codigo_fontes_investigacao_infantil` | `FONTESINF` | texto | Fontes de informação usadas na investigação do óbito (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `codigo_alteracao_causa` | `ALTCAUSA` | texto | Indica se houve correção ou alteração da causa do óbito após investigação. | — | — |
| `codigo_bairro_ocorrencia` | `CODBAIOCOR` | texto | Código do bairro de ocorrência do óbito. | — | — |
| `tipo_assinatura` | `TPASSINA` | texto | Tipo de assinatura da Declaração de Óbito. | — | — |
| `sigla_uf_arquivo` | `sigla_uf_arquivo` | texto | UF do arquivo de origem no FTP (sigla em minúsculas, ou br para arquivos nacionais), gravada pelo conversor. | — | — |

## No lake

- **Dataset no lake:** `datasus/sim-dofet-cid10`, particionado por `ano` (diretórios `chave=valor`). A UF do arquivo de origem vai na coluna `sigla_uf_arquivo` (as linhas do período saem ordenadas por ela) e o nome do arquivo bruto, na coluna `_origem`; os arquivos de uma mesma partição compartilham um Parquet.
- **Chave:** sem chave natural declarada. Nenhuma combinação de colunas foi conferida como única nas amostras; para tirar duplicatas, defina a chave por consulta (ver Cuidados de uso).
- **Tipos nas amostras** (número de colunas): data: 9, inteiro: 4, texto: 114.
- **Transformações do conversor** (`datasus-fetcher` 0.19.0, `wrangle_datasus` e `LakeConverter`): nomes de coluna em minúsculas; textos aparados (espaços das pontas saem); valores de preenchimento (texto vazio, `NA`, `null`, `None` e códigos como `999999` e `00000000`, conforme a lista `SENTINEL_NULLS` do pacote) viram nulo; colunas de código (CID, CNES, município, procedimento, CEP, número de AIH e semelhantes) ficam como texto, preservando zeros à esquerda; colunas de data no formato `AAAAMMDD` viram data (valores inválidos interrompem a conversão em vez de virarem nulo); valores monetários com casas decimais ficam como decimal exato; registros marcados como excluídos no DBF são descartados; arquivos DBC sem nenhuma linha passam pela mesma limpeza dos demais (desde a 0.25.2; até a 0.25.1 saíam sem a limpeza).
- **Esquema de referência:** `sim-dofet-cid10.schema.json`, gerado por conversão local de amostras. Tipos listados com mais de um valor variam entre partições.

## Cuidados de uso

<!-- gerado:epocas -->
- **Rótulo por época:** nestas colunas o código muda de sentido com o tempo, e a tabela de cada período está em [`dominio-epocas`](dominio-epocas.md). Fora dos períodos abaixo a linha fica sem rótulo, de propósito.
  - `codigo_escolaridade`: de 2002 em diante (`dominio-sim/instruc`). Sem rótulo no dado em 1996 a 1997, 1999 a 2001.
  - `codigo_escolaridade_mae`: de 2002 em diante (`dominio-sim/instruc`). Sem rótulo no dado em 1996 a 2001.
  - `filhos_vivos_legado`: 1997 (`dominio-sim/quantilica_numfilh`); de 1999 em diante (`dominio-sim/quantilica_numfilh`). Sem rótulo no dado em 1996, 1998.
  - `filhos_vivos_codigo`: 1997 (`dominio-sim/quantilica_numfilh`); de 1999 em diante (`dominio-sim/quantilica_numfilh`). Sem rótulo no dado em 1996, 1998.
  - `filhos_mortos_codigo`: 1997 (`dominio-sim/quantilica_numfilh`); de 1999 em diante (`dominio-sim/quantilica_numfilh`). Sem rótulo no dado em 1996, 1998.
  - `filhos_mortos_legado`: 1997 (`dominio-sim/quantilica_numfilh`); de 1999 em diante (`dominio-sim/quantilica_numfilh`). Sem rótulo no dado em 1996, 1998.
  - `codigo_semanas_gestacao_faixa`: de 2000 em diante (`dominio-sim/semanas`). Sem rótulo no dado em 1996 a 1999.
  - `codigo_obito_puerperio`: de 2000 em diante (`dominio-sim/obitopue`). Sem rótulo no dado em 1998 a 1999.
  - `codigo_estabelecimento`: de 2006 em diante (`dominio-comum/cnes26`). Sem rótulo no dado em 1999 a 2005.
<!-- /gerado:epocas -->
- **Número de filhos:** 1998 fica sem rótulo (em MG o `00`, "Nenhum filho", absorve os ignorados: dobra de um ano para o outro enquanto o `99` some). Nos demais anos o preenchimento varia por UF: há anos em que quase tudo vem `99` (SP 1997-1998 e 2002-2005; RJ, MG e RS em 2002) e, até 2006, UFs que contam o próprio falecido entre os filhos mortos.
- **Filhos mortos de 1999 a cerca de 2010 (`filhos_mortos_codigo`):** a contagem parece incluir o próprio óbito fetal. De 1999 a 2005 quase nenhum registro traz zero e 85% a 90% trazem 1; de 2006 a 2010 a fração de zeros sobe de 30% a 44% e se estabiliza em torno de 55% depois.
- **`indicador_do_nova` em 2014 suspeito na fonte:** em 2014 cerca de 99% dos registros vêm com `0` (Não), contra cerca de 98% ou mais de `1` (Sim) em 2013 e 2015. O rótulo é o oficial, mas o valor daquele ano parece invertido na origem. Em 2011, 23% a 30% também vêm como `0`, contra 5% ou menos em 2012 e 2013: trate a série 2011-2014 com cautela.
- **Colunas que não existem em todo o período:** 92 colunas aparecem só em parte das amostras (a coluna `Período` do dicionário dá o intervalo amostrado); consultas sobre vários períodos devem tolerar colunas ausentes (ex.: `pl.scan_parquet(..., missing_columns="insert")` ou `diagonal_relaxed`). Evidência: conversão local de amostras em 2026-11-16, `datasus-fetcher` 0.19.0.
- **Dado pessoal:** as colunas listadas em `dados_pessoais` no cabeçalho são o inventário por nome de coluna; atributos demográficos e territoriais (sexo, raça/cor, idade, município de residência) não entram na lista, mas combinados podem identificar uma pessoa.

## Exemplos

### Consulta sobre o lake (polars)

Quantas linhas há por período? (confere a cobertura do lake antes de qualquer análise)

```python
from pathlib import Path

import polars as pl

arquivos = sorted(Path("lake/datasus/sim-dofet-cid10").glob("**/*.parquet"))
dados = pl.concat(  # períodos diferentes têm colunas e tipos diferentes
    [pl.scan_parquet(a, hive_partitioning=True) for a in arquivos],
    how="diagonal_relaxed",
)

(dados.group_by("ano").agg(pl.len().alias("linhas")).sort("ano").collect())
```

O caminho `lake/` é a raiz do lake (a pasta que contém `datasus/`). A consulta foi executada sobre a conversão local de amostras de 2026-11-16.

### Pela linha de comando (`datasus-fetcher`)

```bash
# o que o FTP publica para o dataset (arquivos e tamanho)
datasus-fetcher list sim-dofet-cid10

# baixa um recorte, com a documentação oficial e as tabelas auxiliares (`--dry-run` só lista)
datasus-fetcher sync sim-dofet-cid10 -o ./data --start 2020 --end 2024 --docs --aux

# converte o que foi baixado para o lake (Parquet particionado)
datasus-fetcher convert -i ./data -o ./lake --dataset sim-dofet-cid10
```

## Referências

- **Servidor FTP do DATASUS**: `ftp://ftp.datasus.gov.br/dissemin/publicos/SIM/CID10/DOFET`
- **Portal de Transferência de Arquivos do DATASUS**: https://datasus.saude.gov.br/transferencia-de-arquivos/
- **TabNet DATASUS**: https://datasus.saude.gov.br/informacoes-de-saude-tabnet/
- **Ministério da Saúde / SVSA — Sistema de Informação sobre Mortalidade (SIM)**: https://www.gov.br/saude/pt-br/composicao/svsa/sistemas-de-informacao/sim
- **Documentação no FTP (`DOCS`)**: `Estrutura_do_SIM_2025.pdf`, `Estrutura_SIM_para_CD.pdf`, `Docs_Tabs_CID10.zip` (CID-10) e `Docs-Tabs-CID9.zip` (CID-9).
- **Manual de Instruções para o Preenchimento da Declaração de Óbito** (Ministério da Saúde/SVS) e legislação em `Legislacao_PDF.pdf` e `Portaria.pdf` (FTP).
- **PCDaS / Fiocruz** — plataforma de dados com séries do SIM: https://pcdas.icict.fiocruz.br/
- **Wiki Saúde / Wiki SIM** (documentação comunitária do SIM e do DATASUS): https://wiki.saude.gov.br/
