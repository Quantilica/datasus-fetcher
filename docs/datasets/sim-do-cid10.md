---
dataset:
  id: sim-do-cid10
  fonte: datasus
  titulo: Declarações de Óbito CID-10
  resumo: 'Declarações de Óbito CID-10 do DATASUS: uma Declaração de Óbito (um óbito,
    fetal ou não) a partir de 1996, codificada pela CID-10.'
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
  unidade: uma Declaração de Óbito (um óbito, fetal ou não) a partir de 1996, codificada
    pela CID-10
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
    colunas: 105
  dados_pessoais:
  - coluna: dtnasc
    categoria: data de nascimento
  - coluna: codbaires
    categoria: bairro (código) de residência ou ocorrência
  - coluna: crm
    categoria: número de registro profissional (CRM) do médico que atestou
  eras:
  - desde: 1996-01
    mudanca: CID-10 substitui a CID-9; séries de causa de morte não são diretamente
      comparáveis sem compatibilização
  revisado_em: '2026-11-16'
  versao_fetcher: 0.19.0
  unidades_de_medida:
    diferenca_dias_obito_recebimento: dias
    dias_obito_conclusao: dias
    dias_obito_inicio_investigacao: dias
    dias_investigacao_infantil: dias
---

# Declarações de Óbito CID-10 (`sim-do-cid10`)

## Resumo

Microdados do Sistema de Informação sobre Mortalidade (SIM/SVSA-MS) com todos os óbitos (fetais e não fetais) ocorridos a partir de 1996, codificados na CID-10 e agrupados por UF de residência. Cada linha representa uma Declaração de Óbito.

## Ficha técnica

<!-- gerado:ficha -->

## Origem e coleta

- **Arquivos preliminares:** Sim (diretório PRELIM)
- **Documentação oficial no FTP:** `/dissemin/publicos/SIM/CID9/DOCS`, `/dissemin/publicos/SIM/CID10/DOCS`
- **Tabelas auxiliares no FTP:** `/dissemin/publicos/SIM/CID9/TAB`, `/dissemin/publicos/SIM/CID10/TAB`

### Diretórios e Padrões de Arquivos (`meta.py`)

| Diretório FTP (`dir`) | Prefixo (`filename_prefix`) | Padrão (`filename_pattern`) | Extensão | Preliminar |
|---|---|---|---|---|
| `/dissemin/publicos/SIM/CID10/DORES` | `DO` | `uf_year_pattern` — UF (2 letras) + ano com 4 dígitos | `dbc` | Não |
| `/dissemin/publicos/SIM/PRELIM/DORES` | `DO` | `uf_year_pattern` — UF (2 letras) + ano com 4 dígitos (dados preliminares) | `dbc` | Sim |

### Nomenclatura e Armazenamento Local

- **No servidor FTP (`ftp.datasus.gov.br`)**: `DOSP2023.dbc` — `DO` (declaração de óbito) + `SP` (UF de residência) + `2023` (ano do óbito). Os preliminares ficam em `SIM/PRELIM/DORES` com o mesmo padrão.
- **No armazenamento local do `datasus-fetcher`**: `data/sim-do-cid10/<AAAA>/sim-do-cid10_<AAAA>-<uf>@<AAAAMMDD>.dbc`, por exemplo `data/sim-do-cid10/2024/sim-do-cid10_2024-br@20261016.dbc` (o sufixo `@AAAAMMDD` é a data do arquivo no FTP; arquivos preliminares levam `-preliminar` no nome do dataset).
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

É o dataset principal do SIM: base de referência nacional para mortalidade geral, por causa, idade, sexo, raça/cor, escolaridade e território. A unidade de análise é o óbito; o arquivo `DO<UF><AAAA>` reúne os óbitos de residentes naquela UF. Os arquivos com óbitos fetais (`TIPOBITO = 1`) estão incluídos no mesmo layout, e cortes específicos (fetal, infantil, materno, causas externas) são também publicados em datasets separados `sim-dofet-*`, `sim-doinf-*`, `sim-domat-*` e `sim-doext-*`.

A principal ruptura histórica é a mudança de classificação: a CID-9 vigorou até 1995 e a CID-10 passou a ser usada a partir de 1996, o que torna as séries de causa de morte não diretamente comparáveis sem compatibilização (por exemplo, por agrupamentos de causas). O FTP organiza os arquivos em dois blocos (`SIM/CID9` e `SIM/CID10`), cada um com seu layout, sua pasta de documentação (`DOCS`) e seus arquivos de tabulação (`TAB`). Portarias que regulam a vigilância de óbitos específicos (maternos, Portaria GM/MS nº 1.119/2008; infantis e fetais, Portaria GM/MS nº 72/2010) e o fluxo de coleta de dados do SIM e do SINASC (Portaria SVS/MS nº 116/2009) ampliaram a investigação e melhoraram a captação. Os dados dos anos mais recentes são divulgados primeiro como preliminares e depois consolidados.

Indicadores: taxa de mortalidade geral e específica por causa, proporção de óbitos por causas mal definidas (capítulo XVIII), mortalidade prematura (30–69 anos) por doenças crônicas não transmissíveis, mortalidade por causas externas, razão de mortalidade materna (em conjunto com SINASC), mortalidade infantil, e qualidade da informação (percentual de campos ignorados).

### Cobertura observada

- Índice do FTP (2026-10): 868 arquivos, de 1996 a 2026, 28 UF(s) com arquivos, última atualização em 2026-09-28.
- Conversão local de amostras (5 arquivo(s) Parquet, de 1996 a 2026), feita em 2026-11-16 com o `datasus-fetcher` 0.19.0: serve de base ao esquema de referência. Períodos fora das amostras podem ter colunas que não aparecem aqui.

### Eras

- **1996-01**: CID-10 substitui a CID-9; séries de causa de morte não são diretamente comparáveis sem compatibilização

### Variáveis de uso mais frequente (resumo da versão anterior desta página)

| Coluna (DBF) | Tipo / Formato | Descrição |
|---|---|---|
| `TIPOBITO` | String (1 dígito) | Tipo de óbito: `1` fetal, `2` não fetal. |
| `DTOBITO` | String `DDMMAAAA` | Data do óbito. |
| `HORAOBITO` | String `HHMM` | Hora do óbito. |
| `DTNASC` | String `DDMMAAAA` | Data de nascimento do falecido. |
| `IDADE` | Inteiro (código composto) | Idade codificada em 3 dígitos: 1º dígito é a unidade (`0` minutos, `1` horas, `2` dias, `3` meses, `4` anos, `5` anos acima de 99) e os demais, o valor. Ex.: `4025` = 25 anos. |
| `SEXO` | Inteiro | Sexo: `1` masculino, `2` feminino, `0`/`9` ignorado. |
| `RACACOR` | String | Raça/cor: `1` branca, `2` preta, `3` amarela, `4` parda, `5` indígena. |
| `ESTCIV` | Inteiro | Estado civil (`1` solteiro … `5` união estável, `9` ignorado). |
| `ESC` | String | Escolaridade em anos de estudo (faixas), conforme o dicionário. |
| `OCUP` | String (CBO, 6 dígitos) | Ocupação habitual do falecido (CBO-2002). |
| `CODMUNRES` | String (IBGE, 6 dígitos) | Município de residência do falecido. |
| `LOCOCOR` | String | Local de ocorrência: hospital, outros estabelecimentos de saúde, domicílio, via pública, outros. |
| `CODMUNOCOR` | String (IBGE, 6 dígitos) | Município de ocorrência do óbito. |
| `CAUSABAS` | String (CID-10) | Causa básica do óbito (selecionada/codificada segundo as regras da CID-10). |
| `LINHAA` | String (CID-10) | Causas da Parte I do atestado (linhas A–D: `LINHAA`, `LINHAB`, `LINHAC`, `LINHAD`) e Parte II (`LINHAII`). |
| `CIRCOBITO` | String | Circunstância do óbito externo: acidente, suicídio, homicídio, outros. |
| `ASSISTMED / NECROPSIA` | String | Indicam se houve assistência médica e se foi realizada necropsia. |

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
| `codigo_tipo_obito` | `TIPOBITO` | texto | Tipo do óbito Óbito fetal: morte antes da expulsão ou da extração completa do corpo da Mãe, independentemente da duração da gravidez. Indica o óbito o fato de o feto, depois da expulsão do corpo materno, não respirar nem apresentar nenhum outro sinal de vida, como batimentos do coração, pulsações do cordão umbilical ou movimentos efetivos dos músculos de contração voluntária. | — | — |
| `texto_data_obito` | `DTOBITO` | texto | Data em que occoreu o óbito. Texto original (DDMMAAAA): pode ser parcial (dia ou mês zerado, só o ano ou mês e ano); a data completa está em `data_obito`. | — | — |
| `data_obito` | `DTOBITO_DATA` | data | Data derivada de `texto_data_obito`: nula quando o texto é parcial (dia ou mês zerado, só o ano) ou não é uma data válida. | — | — |
| `codigo_naturalidade` | `NATURAL` | texto | Município e Unidade da Federação onde o falecido nasceu. Se estrangeiro informar País. | — | — |
| `texto_data_nascimento` | `DTNASC` | texto | Data do nascimento do falecido. Em caso de óbito fetal as datas de óbito e nascimento deverão ser iguais. Texto original (DDMMAAAA): pode ser parcial (dia ou mês zerado, só o ano ou mês e ano); a data completa está em `data_nascimento`. | — | — |
| `data_nascimento` | `DTNASC_DATA` | data | Data derivada de `texto_data_nascimento`: nula quando o texto é parcial (dia ou mês zerado, só o ano) ou não é uma data válida. | — | — |
| `codigo_idade` | `IDADE` | texto | Idade do falecido em minutos, horas, dias, meses ou anos. | — | — |
| `idade_unidade` | `IDADE_UNIDADE` | texto | Unidade da idade (`minutos`, `horas`, `dias`, `meses` ou `anos`), derivada de IDADE; nula se a idade é ignorada ou impossível. | — | — |
| `idade_quantidade` | `IDADE_QUANTIDADE` | inteiro | Quantidade da idade na unidade de `idade_unidade`, derivada de IDADE; com o prefixo de 100 anos ou mais já vem somada (unidade `anos`). Nula se a idade é ignorada ou impossível. | — | — |
| `idade_anos` | `IDADE_ANOS` | inteiro | Anos completos, derivados de IDADE: a quantidade quando a unidade é `anos`, 0 para unidades menores. Nulo se a idade é ignorada ou impossível. | anos | — |
| `sexo` | `SEXO` | texto | Sexo do falecido. “Ignorado” selecionada em casos especiais como cadáveres mutilados, em estado avançado de decomposição, genitália indefinida ou hermafroditismo. | — | — |
| `codigo_raca_cor` | `RACACOR` | texto | Cor informada pelo responsável pelas informações do falecido. | — | — |
| `codigo_estado_civil` | `ESTCIV` | texto | Situação conjugal do falecido informada pelos familiares. | — | — |
| `codigo_escolaridade` | `ESC` | texto | Escolaridade em anos. | — | — |
| `codigo_ocupacao` | `OCUP` | texto | Tipo de trabalho que o falecido desenvolveu na maior parte de sua vida produtiva. Preenchimento de acordo com Classificação Brasileira de Ocupações – CBO 2002. | — | — |
| `codigo_bairro_residencia` | `CODBAIRES` | texto | Código do bairro de residência do falecido (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `codigo_municipio_residencia` | `CODMUNRES` | texto | Código do município de residência. Em caso de óbito fetal, considerar o município de residência da mãe. | — | — |
| `codigo_local_ocorrencia` | `LOCOCOR` | texto | Local de ocorrência do óbito. | — | — |
| `codigo_municipio_ocorrencia` | `CODMUNOCOR` | texto | Código relativo ao município onde ocorreu o óbito. | — | — |
| `idade_mae_anos` | `IDADEMAE` | texto | Idade da mãe. | — | — |
| `codigo_escolaridade_mae` | `ESCMAE` | texto | Escolaridade da mãe em anos. | — | — |
| `codigo_ocupacao_mae` | `OCUPMAE` | texto | Tipo de trabalho exercido habitualmente pela Mãe, de acordo com Classificação Brasileira de Ocupações – CBO 2002. No caso da mãe do falecido(a) ser “aposentada”, preencher com a ocupação habitual anterior. | — | — |
| `filhos_vivos_codigo` | `QTDFILVIVO` | texto | Número de filhos vivos. | — | — |
| `filhos_mortos_codigo` | `QTDFILMORT` | texto | Número de filhos mortos. Não incluir a criança cujo óbito se notifica na respectiva DO. | — | — |
| `codigo_tipo_gravidez` | `GRAVIDEZ` | texto | Tipo de gravidez. | — | — |
| `codigo_semanas_gestacao_faixa` | `GESTACAO` | texto | Faixas de semanas de gestação. | — | — |
| `codigo_tipo_parto` | `PARTO` | texto | Tipo de parto. | — | — |
| `codigo_obito_parto` | `OBITOPARTO` | texto | Momento do óbito em relação ao parto. | — | — |
| `peso_nascer_texto` | `PESO` | texto | Peso ao nascer em gramas. | — | — |
| `codigo_obito_gravidez` | `OBITOGRAV` | texto | Óbito na gravidez. | — | — |
| `codigo_obito_puerperio` | `OBITOPUERP` | texto | Óbito no puerpério. | — | — |
| `codigo_assistencia_medica` | `ASSISTMED` | texto | Se refere ao atendimento médico continuado que o paciente recebeu, ou não, durante a enfermidade que ocasionou o óbito. | — | — |
| `codigo_exame` | `EXAME` | texto | Realização de exame. | — | — |
| `codigo_cirurgia` | `CIRURGIA` | texto | Realização de cirurgia. | — | — |
| `codigo_necropsia` | `NECROPSIA` | texto | Refere-se a execução ou não de necropsia para confirmação do diagnóstico. | — | — |
| `cid_causa_basica` | `CAUSABAS` | texto | Causa básica da DO. | — | — |
| `cid_linha_a` | `LINHAA` | texto | CIDs informados na Linha A da DO referente ao diagnóstico na Linha A da DO (causa terminal - doença ou estado mórbido que causou diretamente a morte). | — | — |
| `cid_linha_b` | `LINHAB` | texto | CIDs informados na Linha B da DO referente ao diagnóstico na Linha B da DO (causa antecedente ou conseqüencial - estado mórbido, se existir, que produziu a causa direta da morte registrada na linha A). | — | — |
| `cid_linha_c` | `LINHAC` | texto | CIDs informados na Linha C da DO referente ao diagnóstico na Linha C da DO (causa antecedente ou conseqüencial - estado mórbido, se existir, que produziu a causa. | — | — |
| `cid_linha_d` | `LINHAD` | texto | CIDs informados na Linha D da DO referente ao diagnóstico na Linha D da DO (causa básica – estado mórbido, se existir, que produziu a causa direta da morte registrada na linha A). | — | — |
| `cid_linha_ii` | `LINHAII` | texto | CIDs informados na Parte II da DO. | — | — |
| `codigo_circunstancia_obito` | `CIRCOBITO` | texto | Tipo de morte violenta ou circunstâncias em que se deu a morte não natural. | — | — |
| `codigo_acidente_trabalho` | `ACIDTRAB` | texto | Indica se o evento que desencadeou o óbito está relacionado ao processo de trabalho. | — | — |
| `codigo_fonte_informacao` | `FONTE` | texto | fonte de informação utilizada para o preenchimento dos campos 48 e 49. | — | — |
| `codigo_estabelecimento` | `CODESTAB` | texto | Código do estabelecimento de saúde constante do Cadastro Nacional de Estabelecimento de Saúde. | — | — |
| `codigo_atestante` | `ATESTANTE` | texto | Condição do médico atestante. | — | — |
| `codigo_uf_informante` | `UFINFORM` | texto | UF que informou o registro (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `codigo_origem_registro` | `ORIGEM` | texto | Origem do registro: 01 Oracle; 02 banco estadual disponibilizado via FTP; 03 banco SEADE; 9 ignorado. | — | — |
| `texto_hora_obito` | `HORAOBITO` | texto | Horário do óbito. | — | — |
| `codigo_municipio_svo_iml` | `COMUNSVOIM` | texto | Código do município do SVO ou do IML. | — | — |
| `data_atestado` | `DTATESTADO` | data | Data em que o atestado foi assinado. | — | — |
| `indicador_obito_investigado` | `TPPOS` | texto | Óbito investigado. | — | — |
| `data_investigacao` | `DTINVESTIG` | data | Data da investigação do óbito. | — | — |
| `cid_causa_basica_original` | `CAUSABAS_O` | texto | Causa básica informada antes da resseleção. | — | — |
| `data_cadastro` | `DTCADASTRO` | data | Data do cadastro do óbito (DDMMAAAA; o dia sem o zero à esquerda, `1092014`, também é lido). | — | — |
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
| `codigo_municipio_naturalidade` | `CODMUNNATU` | texto | Código do município de naturalidade do falecido. | — | — |
| `serie_escolaridade_falecido` | `SERIESCFAL` | texto | Última série escolar concluída pelo falecido. | — | — |
| `descricao_estabelecimento_ocorrencia` | `ESTABDESCR` | texto | Descrição do estabelecimento de ocorrência do óbito (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `serie_escolaridade_mae` | `SERIESCMAE` | texto | Última série escolar concluída pela mãe. | — | — |
| `semanas_gestacao_codigo` | `SEMAGESTAC` | texto | Semanas de gestação com dois algarismos. | — | — |
| `tipo_morte_ocorrencia` | `TPMORTEOCO` | texto | Situação gestacional ou pósgestacional em que ocorreu o óbito. | — | — |
| `cid_causa_basica_pre_investigacao` | `CB_PRE` | texto | Causa básica (CID-10) antes da investigação do óbito (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `numero_crm_medico` | `CRM` | texto | Número do CRM do médico que assinou a declaração de óbito. | — | — |
| `numero_lote` | `NUMEROLOTE` | texto | Número do lote. | — | — |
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
| `codigo_cartorio_registro` | `CODCART` | texto | Código do cartório de registro do óbito. | — | — |
| `codigo_municipio_cartorio` | `CODMUNCART` | texto | Código IBGE do município do cartório de registro. | — | — |
| `data_registro_cartorio` | `DTREGCART` | data | Data do registro do óbito no cartório (DDMMAAAA), preservada como texto por eventuais inconsistências históricas. | — | — |
| `indicador_diferenca_data_exportacao` | `EXPDIFDATA` | texto | Indicador de diferença de datas de exportação no leiaute histórico. | — | — |
| `numero_dn` | `NUMERODN` | texto | Número da Declaração de Nascido Vivo (DN) vinculada ao óbito. | — | — |
| `numero_registro_cartorio` | `NUMREGCART` | texto | Número do registro do óbito no cartório. | — | — |
| `tipo_assinatura` | `TPASSINA` | texto | Tipo de assinatura da Declaração de Óbito. | — | — |
| `sigla_uf_arquivo` | `sigla_uf_arquivo` | texto | UF do arquivo de origem no FTP (sigla em minúsculas, ou br para arquivos nacionais), gravada pelo conversor. | — | — |

## No lake

- **Dataset no lake:** `datasus/sim-do-cid10`, particionado por `ano` (diretórios `chave=valor`). A UF do arquivo de origem vai na coluna `sigla_uf_arquivo` (as linhas do período saem ordenadas por ela) e o nome do arquivo bruto, na coluna `_origem`; os arquivos de uma mesma partição compartilham um Parquet.
- **Chave:** sem chave natural declarada. Nenhuma combinação de colunas foi conferida como única nas amostras; para tirar duplicatas, defina a chave por consulta (ver Cuidados de uso).
- **Tipos nas amostras** (número de colunas): data: 9, inteiro: 4, texto: 87.
- **Transformações do conversor** (`datasus-fetcher` 0.19.0, `wrangle_datasus` e `LakeConverter`): nomes de coluna em minúsculas; textos aparados (espaços das pontas saem); valores de preenchimento (texto vazio, `NA`, `null`, `None` e códigos como `999999` e `00000000`, conforme a lista `SENTINEL_NULLS` do pacote) viram nulo; colunas de código (CID, CNES, município, procedimento, CEP, número de AIH e semelhantes) ficam como texto, preservando zeros à esquerda; colunas de data no formato `AAAAMMDD` viram data (valores inválidos interrompem a conversão em vez de virarem nulo); valores monetários com casas decimais ficam como decimal exato; registros marcados como excluídos no DBF são descartados; arquivos DBC sem nenhuma linha passam pela mesma limpeza dos demais (desde a 0.25.2; até a 0.25.1 saíam sem a limpeza).
- **Esquema de referência:** `sim-do-cid10.schema.json`, gerado por conversão local de amostras. Tipos listados com mais de um valor variam entre partições.

## Cuidados de uso

<!-- gerado:epocas -->
- **Rótulo por época:** nestas colunas o código muda de sentido com o tempo, e a tabela de cada período está em [`dominio-epocas`](dominio-epocas.md). Fora dos períodos abaixo a linha fica sem rótulo, de propósito.
  - `codigo_raca_cor`: de 2001 em diante (`dominio-sim/racacor`). Sem rótulo no dado em 1996 a 2000.
  - `codigo_escolaridade`: de 2002 em diante (`dominio-sim/instruc`). Sem rótulo no dado em 1996 a 2001.
  - `codigo_escolaridade_mae`: de 2002 em diante (`dominio-sim/instruc`). Sem rótulo no dado em 1996 a 2001.
  - `filhos_vivos_codigo`: 1997 (`dominio-sim/quantilica_numfilh`); de 1999 em diante (`dominio-sim/quantilica_numfilh`). Sem rótulo no dado em 1996, 1998.
  - `filhos_mortos_codigo`: 1997 (`dominio-sim/quantilica_numfilh`); de 1999 em diante (`dominio-sim/quantilica_numfilh`). Sem rótulo no dado em 1996, 1998.
  - `codigo_semanas_gestacao_faixa`: de 2000 em diante (`dominio-sim/semanas`). Sem rótulo no dado em 1996 a 1999.
  - `codigo_obito_puerperio`: de 2000 em diante (`dominio-sim/obitopue`). Sem rótulo no dado em 1996 a 1999.
  - `codigo_estabelecimento`: de 2006 em diante (`dominio-comum/cnes26`). Sem rótulo no dado em 2001 a 2005.
<!-- /gerado:epocas -->
- **Campos da mãe em adultos:** no CE em 2010 (escolaridade) e em 2010 no CE e na PB (filhos vivos) há campos da mãe preenchidos em óbitos de adultos; filtre pela idade antes de usar.
- **Número de filhos:** 1998 fica sem rótulo (em MG o `00`, "Nenhum filho", absorve os ignorados: dobra de um ano para o outro enquanto o `99` some). Nos demais anos o preenchimento varia por UF: há anos em que quase tudo vem `99` (SP 1997-1998 e 2002-2005; RJ, MG e RS em 2002) e, até 2006, UFs que contam o próprio falecido entre os filhos mortos. No CE em 1997, o `00` ("Nenhum filho") de filhos vivos aparece em 344 linhas, tantas quanto o `01`: trate esse ano com cautela. Em AL em 1997 há 989 linhas com `01` ("1 filho") para 86 com `02`, onde SP tem 2,5 vezes e PE 1,4: estimativa de cerca de 710 `01` em excesso.
- **`indicador_do_nova` em 2014 suspeito na fonte:** em 2014 cerca de 99% dos registros vêm com `0` (Não), contra cerca de 98% ou mais de `1` (Sim) em 2013 e 2015. O rótulo é o oficial, mas o valor daquele ano parece invertido na origem. Em 2011, 23% a 30% também vêm como `0`, contra 5% ou menos em 2012 e 2013: trate a série 2011-2014 com cautela.
- **Contagem em dobro:** a fonte publica um arquivo nacional e também os estaduais, e o lake guarda os dois. A partir de 1996 (2026 só com arquivos preliminares) as linhas `br` somam o mesmo que as das 27 UFs, então somar tudo dobra o total. Para contar cada registro uma vez em toda a série, use só as UFs: `dados.filter(pl.col("sigla_uf_arquivo") != "br")`. O arquivo preliminar só entra no lake enquanto não há o definitivo; num lake convertido por versão anterior do pacote, 2025 tem os dois e o total quadruplica: exclua ali também as linhas de 2025 com `_origem` terminado em `_preliminar`.
- **Colunas que não existem em todo o período:** 52 colunas aparecem só em parte das amostras (a coluna `Período` do dicionário dá o intervalo amostrado); consultas sobre vários períodos devem tolerar colunas ausentes (ex.: `pl.scan_parquet(..., missing_columns="insert")` ou `diagonal_relaxed`). Evidência: conversão local de amostras em 2026-11-16, `datasus-fetcher` 0.19.0.
- **Dado pessoal:** as colunas listadas em `dados_pessoais` no cabeçalho são o inventário por nome de coluna; atributos demográficos e territoriais (sexo, raça/cor, idade, município de residência) não entram na lista, mas combinados podem identificar uma pessoa.

## Exemplos

### Consulta sobre o lake (polars)

Quantas linhas há por período e por UF do arquivo de origem? (confere a cobertura do lake antes de qualquer análise)

```python
from pathlib import Path

import polars as pl

arquivos = sorted(Path("lake/datasus/sim-do-cid10").glob("**/*.parquet"))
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
datasus-fetcher list sim-do-cid10

# baixa um recorte, com a documentação oficial e as tabelas auxiliares (`--dry-run` só lista)
datasus-fetcher sync sim-do-cid10 -o ./data --start 2020 --end 2024 --docs --aux

# converte o que foi baixado para o lake (Parquet particionado)
datasus-fetcher convert -i ./data -o ./lake --dataset sim-do-cid10
```

## Referências

- **Servidor FTP do DATASUS**: `ftp://ftp.datasus.gov.br/dissemin/publicos/SIM/CID10/DORES`
- **Portal de Transferência de Arquivos do DATASUS**: https://datasus.saude.gov.br/transferencia-de-arquivos/
- **TabNet DATASUS**: https://datasus.saude.gov.br/informacoes-de-saude-tabnet/
- **Ministério da Saúde / SVSA — Sistema de Informação sobre Mortalidade (SIM)**: https://www.gov.br/saude/pt-br/composicao/svsa/sistemas-de-informacao/sim
- **Documentação no FTP (`DOCS`)**: `Estrutura_do_SIM_2025.pdf`, `Estrutura_SIM_para_CD.pdf`, `Docs_Tabs_CID10.zip` (CID-10) e `Docs-Tabs-CID9.zip` (CID-9).
- **Manual de Instruções para o Preenchimento da Declaração de Óbito** (Ministério da Saúde/SVS) e legislação em `Legislacao_PDF.pdf` e `Portaria.pdf` (FTP).
- **PCDaS / Fiocruz** — plataforma de dados com séries do SIM: https://pcdas.icict.fiocruz.br/
- **Wiki Saúde / Wiki SIM** (documentação comunitária do SIM e do DATASUS): https://wiki.saude.gov.br/
