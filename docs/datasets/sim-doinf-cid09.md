---
dataset:
  id: sim-doinf-cid09
  fonte: datasus
  titulo: Declarações de Óbito Infantis CID-9
  resumo: 'Declarações de Óbito Infantis CID-9 do DATASUS: um óbito de menor de 1
    ano, de 1979 a 1995 (CID-9).'
  orgao: Ministério da Saúde — Secretaria de Vigilância em Saúde e Ambiente (SVSA),
    Coordenação-Geral de Informações e Análise Epidemiológicas (CGIAE)
  pagina_oficial: ftp://ftp.datasus.gov.br/dissemin/publicos/SIM/
  licenca: 'Sem licença declarada; dados públicos pela Lei 12.527/2011 (LAI) e Decreto
    8.777/2016 (declaração do próprio fetcher, `FetcherInfo.licenca`); os informes
    técnicos do DATASUS citam o art. 8º da LAI (transparência ativa): https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2011/lei/l12527.htm'
  periodicidade: anual (um arquivo por UF ou nacional, por ano)
  cobertura:
    inicio: '1979'
    fim: '1995'
  unidade: um óbito de menor de 1 ano, de 1979 a 1995 (CID-9)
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
    colunas: 57
  dados_pessoais:
  - coluna: datanasc
    categoria: data de nascimento
  - coluna: baires
    categoria: bairro (código) de residência ou ocorrência
  eras: []
  revisado_em: '2026-11-16'
  versao_fetcher: 0.19.0
  unidades_de_medida: null
---

# Declarações de Óbito Infantis CID-9 (`sim-doinf-cid09`)

## Resumo

Microdados nacionais do SIM/SVSA-MS com as Declarações de Óbito de menores de 1 ano de 1979 a 1995, codificadas pela CID-9. Cada linha é um óbito infantil.

## Ficha técnica

<!-- gerado:ficha -->

## Origem e coleta

- **Arquivos preliminares:** Não
- **Documentação oficial no FTP:** `/dissemin/publicos/SIM/CID9/DOCS`, `/dissemin/publicos/SIM/CID10/DOCS`
- **Tabelas auxiliares no FTP:** `/dissemin/publicos/SIM/CID9/TAB`, `/dissemin/publicos/SIM/CID10/TAB`

### Diretórios e Padrões de Arquivos (`meta.py`)

| Diretório FTP (`dir`) | Prefixo (`filename_prefix`) | Padrão (`filename_pattern`) | Extensão | Preliminar |
|---|---|---|---|---|
| `/dissemin/publicos/SIM/CID9/DOFET` | `DOINF` | `year2_pattern` — ano com 2 dígitos (arquivo nacional, sem UF) | `dbc` | Não |

### Nomenclatura e Armazenamento Local

- **No servidor FTP (`ftp.datasus.gov.br`)**: `DOINF95.dbc` — `DOINF` (óbitos infantis, CID-9) + `95` (ano com 2 dígitos, 1995); arquivo nacional, sem sufixo de UF.
- **No armazenamento local do `datasus-fetcher`**: `data/sim-doinf-cid09/<AAAA>/sim-doinf-cid09_<AAAA>@<AAAAMMDD>.dbc`, por exemplo `data/sim-doinf-cid09/2024/sim-doinf-cid09_2024@20261016.dbc` (o sufixo `@AAAAMMDD` é a data do arquivo no FTP; arquivos preliminares levam `-preliminar` no nome do dataset).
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

Série histórica pré-1996 de óbitos de menores de 1 ano, na CID-9. Permite reconstruir a queda da mortalidade infantil brasileira nas décadas de 1980 e 1990, ressalvada a elevada subnotificação de óbitos e nascimentos nas regiões Norte e Nordeste.

A principal ruptura histórica é a mudança de classificação: a CID-9 vigorou até 1995 e a CID-10 passou a ser usada a partir de 1996, o que torna as séries de causa de morte não diretamente comparáveis sem compatibilização (por exemplo, por agrupamentos de causas). O FTP organiza os arquivos em dois blocos (`SIM/CID9` e `SIM/CID10`), cada um com seu layout, sua pasta de documentação (`DOCS`) e seus arquivos de tabulação (`TAB`). Portarias que regulam a vigilância de óbitos específicos (maternos, Portaria GM/MS nº 1.119/2008; infantis e fetais, Portaria GM/MS nº 72/2010) e o fluxo de coleta de dados do SIM e do SINASC (Portaria SVS/MS nº 116/2009) ampliaram a investigação e melhoraram a captação. Os dados dos anos mais recentes são divulgados primeiro como preliminares e depois consolidados.

Cobertura no FTP: 1979 a 1995, em um único arquivo nacional por ano. Uso: séries históricas de mortalidade infantil, combinadas com nascidos vivos do SINASC (a partir de 1994 no FTP) ou estimativas demográficas indiretas para o período anterior.

### Cobertura observada

- Índice do FTP (2026-10): 17 arquivos, de 1979 a 1995, 1 UF(s) com arquivos, última atualização em 2020-01-31.
- Conversão local de amostras (5 arquivo(s) Parquet, de 1979 a 1995), feita em 2026-11-16 com o `datasus-fetcher` 0.19.0: serve de base ao esquema de referência. Períodos fora das amostras podem ter colunas que não aparecem aqui.

### Variáveis de uso mais frequente (resumo da versão anterior desta página)

Layout CID-9: **confirme por ano** a presença de cada coluna em `Docs-Tabs-CID9.zip`.

| Coluna (DBF) | Tipo / Formato | Descrição |
|---|---|---|
| `DTOBITO` | String `DDMMAAAA` | Data do óbito. |
| `DTNASC` | String `DDMMAAAA` | Data de nascimento da criança. |
| `IDADE` | Inteiro (código composto) | Idade ao morrer: valores `0xx`/`1xx` (minutos/horas), `2xx` (dias), `3xx` (meses); sempre menor que 1 ano. |
| `SEXO` | Inteiro | Sexo: `1`, `2`, `0`/`9` ignorado. |
| `RACACOR` | String | Raça/cor da criança. |
| `PESO` | String / Inteiro (g) | Peso ao nascer em gramas. |
| `GESTACAO / SEMAGESTAC` | Inteiro | Duração da gestação (faixa e semanas). |
| `GRAVIDEZ / PARTO` | Inteiro | Tipo de gravidez e de parto. |
| `IDADEMAE` | String / Inteiro | Idade da mãe em anos. |
| `ESCMAE` | String | Escolaridade da mãe. |
| `QTDFILVIVO / QTDFILMORT` | Inteiro | Filhos nascidos vivos e perdas fetais anteriores. |
| `CODMUNRES` | String (IBGE, 6) | Município de residência da mãe/criança. |
| `CODMUNOCOR` | String (IBGE, 6) | Município de ocorrência. |
| `LOCOCOR` | String | Local de ocorrência do óbito. |
| `CAUSABAS` | String (CID) | Causa básica do óbito (CID-10 ou CID-9 conforme o dataset). |
| `ASSISTMED / NECROPSIA` | String | Assistência médica e necropsia. |

## Variáveis

<!-- gerado:legenda-variaveis -->

Cada linha é uma coluna do Parquet do lake, na ordem do arquivo.

- **Coluna no lake**: o nome gravado no arquivo, já padronizado. **Na fonte**: o cabeçalho com que a fonte publica a coluna.
- **Tipo**: o tipo declarado no contrato de colunas. O valor é convertido na carga e gravado já com esse tipo (`texto`, `inteiro`, `decimal`, `número`, `data`, `data e hora`, `hora` ou `lógico`); `decimal` guarda o valor exato, sem arredondamento de ponto flutuante.
- **Nulos**: o campo vazio e os marcadores de ausência que o contrato declara (as sentinelas) viram nulo. O valor que não converte ao tipo também vira nulo e é contado no rodapé do Parquet; se passa do limite do contrato, a carga falha em vez de gravar dado ruim.
- **Período**: o primeiro e o último período, nas partições do lake, em que a coluna aparece; `—` quando o dataset não tem partição de período.

<!-- /gerado:legenda-variaveis -->

Descrições tiradas do informe técnico ou do dicionário de dados do DATASUS quando o campo consta do documento; textos marcados "inferido do nome do campo" não têm definição oficial; "Sem descrição na documentação oficial consultada" é lacuna a preencher. `Tipo` e `Período` vêm do esquema de referência (conversão local de amostras): `Período` é o intervalo de partições amostradas em que a coluna existe, e `todos` significa todas as amostras. `Na fonte` é o nome do campo no DBF.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `numero_sequencial_registro` | `CONTADOR` | texto | Contador: número sequencial do registro no arquivo (campo interno) (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `codigo_cartorio` | `CARTORIO` | texto | Cartório de registro civil onde o óbito foi registrado (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `numero_registro_legado` | `REGISTRO` | texto | Número do registro do óbito (leiaute antigo) (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `texto_data_registro_legado` | `DATAREG` | texto | Data do registro do óbito como veio: AAMMDD (leiaute antigo) ou AAMM (4 dígitos, parcial) (inferido do nome do campo; sem definição na documentação oficial consultada). A data completa está em `data_registro_legado`. | — | — |
| `data_registro_legado` | `DATAREG_DATA` | data | Data do registro do óbito, derivada de `texto_data_registro_legado` (AAMMDD): nula quando o texto é parcial (AAMM) ou não é data. | — | — |
| `codigo_tipo_obito` | `TIPOBITO` | texto | Tipo do óbito Óbito fetal: morte antes da expulsão ou da extração completa do corpo da Mãe, independentemente da duração da gravidez. Indica o óbito o fato de o feto, depois da expulsão do corpo materno, não respirar nem apresentar nenhum outro sinal de vida, como batimentos do coração, pulsações do cordão umbilical ou movimentos efetivos dos músculos de contração voluntária. | — | — |
| `texto_data_obito_legado` | `DATAOBITO` | texto | Data do óbito (AAMMDD, leiaute antigo). Texto original (AAMMDD): pode ser parcial (dia ou mês zerado, só o ano ou mês e ano); a data completa está em `data_obito_legado`. | — | — |
| `data_obito_legado` | `DATAOBITO_DATA` | data | Data derivada de `texto_data_obito_legado`: nula quando o texto é parcial (dia ou mês zerado, só o ano) ou não é uma data válida. | — | — |
| `codigo_estado_civil_legado` | `ESTCIVIL` | texto | Estado civil do falecido (leiaute antigo; equivale a `ESTCIV`). | — | — |
| `sexo` | `SEXO` | texto | Sexo do falecido. “Ignorado” selecionada em casos especiais como cadáveres mutilados, em estado avançado de decomposição, genitália indefinida ou hermafroditismo. | — | — |
| `texto_data_nascimento_legado` | `DATANASC` | texto | Data de nascimento do falecido (AAAAMMDD, leiaute antigo). Texto original (AAAAMMDD): pode ser parcial (dia ou mês zerado, só o ano ou mês e ano); a data completa está em `data_nascimento_legado`. | — | — |
| `data_nascimento_legado` | `DATANASC_DATA` | data | Data derivada de `texto_data_nascimento_legado`: nula quando o texto é parcial (dia ou mês zerado, só o ano) ou não é uma data válida. | — | — |
| `codigo_idade` | `IDADE` | texto | Idade do falecido em minutos, horas, dias, meses ou anos. | — | — |
| `idade_unidade` | `IDADE_UNIDADE` | texto | Unidade da idade (`minutos`, `horas`, `dias`, `meses` ou `anos`), derivada de IDADE; nula se a idade é ignorada ou impossível. | — | — |
| `idade_quantidade` | `IDADE_QUANTIDADE` | inteiro | Quantidade da idade na unidade de `idade_unidade`, derivada de IDADE; com o prefixo de 100 anos ou mais já vem somada (unidade `anos`). Nula se a idade é ignorada ou impossível. | — | — |
| `idade_anos` | `IDADE_ANOS` | inteiro | Anos completos, derivados de IDADE: a quantidade quando a unidade é `anos`, 0 para unidades menores. Nulo se a idade é ignorada ou impossível. | anos | — |
| `codigo_local_ocorrencia` | `LOCOCOR` | texto | Local de ocorrência do óbito. | — | — |
| `codigo_registro_legado` | `CODIGO` | texto | Código do leiaute antigo do SIM sem definição na documentação consultada. | — | — |
| `codigo_municipio_ocorrencia_legado` | `MUNIOCOR` | texto | Município de ocorrência do óbito (leiaute antigo; equivale a `CODMUNOCOR`). | — | — |
| `codigo_municipio_residencia_legado` | `MUNIRES` | texto | Município de residência do falecido (leiaute antigo; equivale a `CODMUNRES`). | — | — |
| `codigo_bairro_residencia_legado` | `BAIRES` | texto | Bairro de residência do falecido (código) (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `codigo_area_residencia_legado` | `AREARES` | texto | Área de residência do falecido (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `codigo_ocupacao_legado` | `OCUPACAO` | texto | Ocupação do falecido (leiaute antigo; equivale a `OCUP`). | — | — |
| `codigo_naturalidade` | `NATURAL` | texto | Município e Unidade da Federação onde o falecido nasceu. Se estrangeiro informar País. | — | — |
| `codigo_escolaridade_legado` | `INSTRUCAO` | texto | Escolaridade do falecido (leiaute antigo; equivale a `ESC`). | — | — |
| `codigo_ocupacao_pai_legado` | `OCUPPAI` | texto | Ocupação do pai (leiaute antigo). | — | — |
| `codigo_escolaridade_pai_legado` | `INSTRPAI` | texto | Escolaridade do pai (leiaute antigo). | — | — |
| `codigo_ocupacao_mae` | `OCUPMAE` | texto | Ocupação da mãe (leiaute antigo, códigos de 3 dígitos da CID-9). | — | — |
| `idade_mae_anos` | `IDADEMAE` | texto | Idade da mãe. | — | — |
| `codigo_escolaridade_mae_legado` | `INSTRMAE` | texto | Escolaridade da mãe (leiaute antigo; equivale a `ESCMAE`). | — | — |
| `filhos_vivos_legado` | `FILHVIVOS` | texto | Número de filhos tidos vivos pela mãe (leiaute antigo; equivale a `QTDFILVIVO`). | — | — |
| `filhos_mortos_legado` | `FILHMORT` | texto | Número de filhos tidos mortos pela mãe (leiaute antigo; equivale a `QTDFILMORT`). | — | — |
| `semanas_gestacao_legado` | `SEMANGEST` | texto | Semanas de gestação (leiaute antigo; equivale a `GESTACAO`). | — | — |
| `codigo_tipo_gravidez_legado` | `TIPOGRAV` | texto | Tipo de gravidez (leiaute antigo; equivale a `GRAVIDEZ`). | — | — |
| `codigo_tipo_parto_legado` | `TIPOPARTO` | texto | Tipo de parto (leiaute antigo; equivale a `PARTO`). | — | — |
| `peso_nascer_codigo_legado` | `PESONASC` | texto | Peso ao nascer em gramas (leiaute antigo; equivale a `PESO`). | — | — |
| `codigo_assistencia_medica` | `ASSISTMED` | texto | Se refere ao atendimento médico continuado que o paciente recebeu, ou não, durante a enfermidade que ocasionou o óbito. | — | — |
| `codigo_atestante` | `ATESTANTE` | texto | Condição do médico atestante. | — | — |
| `codigo_exame` | `EXAME` | texto | Realização de exame. | — | — |
| `codigo_cirurgia` | `CIRURGIA` | texto | Realização de cirurgia. | — | — |
| `codigo_necropsia` | `NECROPSIA` | texto | Refere-se a execução ou não de necropsia para confirmação do diagnóstico. | — | — |
| `codigo_obito_fetal_1_legado` | `OBITOFE1` | texto | Campo do óbito fetal do leiaute antigo (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `codigo_obito_fetal_2_legado` | `OBITOFE2` | texto | Campo do óbito fetal do leiaute antigo (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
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
| `codigo_uf_informante` | `UFINFORM` | texto | UF que informou o registro (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `codigo_raca_cor` | `RACACOR` | texto | Cor informada pelo responsável pelas informações do falecido. | — | — |
| `codigo_etnia` | `ETNIA` | texto | Etnia do falecido, quando indígena (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `sigla_uf_arquivo` | `sigla_uf_arquivo` | texto | UF do arquivo de origem no FTP (sigla em minúsculas, ou br para arquivos nacionais), gravada pelo conversor. | — | — |

## No lake

- **Dataset no lake:** `datasus/sim-doinf-cid09`, particionado por `ano` (diretórios `chave=valor`). A UF do arquivo de origem vai na coluna `sigla_uf_arquivo` (as linhas do período saem ordenadas por ela) e o nome do arquivo bruto, na coluna `_origem`; os arquivos de uma mesma partição compartilham um Parquet.
- **Chave:** sem chave natural declarada. Nenhuma combinação de colunas foi conferida como única nas amostras; para tirar duplicatas, defina a chave por consulta (ver Cuidados de uso).
- **Tipos nas amostras** (número de colunas): texto: 51.
- **Transformações do conversor** (`datasus-fetcher` 0.19.0, `wrangle_datasus` e `LakeConverter`): nomes de coluna em minúsculas; textos aparados (espaços das pontas saem); valores de preenchimento (texto vazio, `NA`, `null`, `None` e códigos como `999999` e `00000000`, conforme a lista `SENTINEL_NULLS` do pacote) viram nulo; colunas de código (CID, CNES, município, procedimento, CEP, número de AIH e semelhantes) ficam como texto, preservando zeros à esquerda; colunas de data no formato `AAAAMMDD` viram data (valores inválidos interrompem a conversão em vez de virarem nulo); valores monetários com casas decimais ficam como decimal exato; registros marcados como excluídos no DBF são descartados; arquivos DBC sem nenhuma linha passam pela mesma limpeza dos demais (desde a 0.25.2; até a 0.25.1 saíam sem a limpeza).
- **Esquema de referência:** `sim-doinf-cid09.schema.json`, gerado por conversão local de amostras. Tipos listados com mais de um valor variam entre partições.

## Cuidados de uso

<!-- gerado:epocas -->
- **Rótulo por época:** nestas colunas o código muda de sentido com o tempo, e a tabela de cada período está em [`dominio-epocas`](dominio-epocas.md). Fora dos períodos abaixo a linha fica sem rótulo, de propósito.
  - `codigo_estado_civil_legado`: 1979 a 1995 (`dominio-sim/estciv`).
  - `codigo_local_ocorrencia`: 1979 a 1995 (`dominio-sim/lococor`).
  - `codigo_escolaridade_legado`: 1979 a 1993 (`dominio-sim/instruc`); 1995 (`dominio-sim/instruc`). Sem rótulo no dado em 1994.
  - `codigo_ocupacao_pai_legado`: 1984 a 1995 (`dominio-sim/quantilica_ocupacao`). Sem rótulo no dado em 1979 a 1983.
  - `codigo_escolaridade_pai_legado`: 1979 a 1993 (`dominio-sim/instruc`); 1995 (`dominio-sim/instruc`). Sem rótulo no dado em 1994.
  - `codigo_ocupacao_mae`: 1984 a 1995 (`dominio-sim/quantilica_ocupacao`). Sem rótulo no dado em 1979 a 1983.
  - `codigo_escolaridade_mae_legado`: 1979 a 1995 (`dominio-sim/instruc`).
  - `semanas_gestacao_legado`: 1979 a 1995 (`dominio-sim/semanas`).
  - `codigo_tipo_parto_legado`: 1979 (`dominio-sim/parto`); 1992 a 1995 (`dominio-sim/parto`). Sem rótulo no dado em 1980 a 1991.
  - `codigo_tipo_violencia_legado`: 1979 a 1995 (`dominio-sim/tipoviol`).
<!-- /gerado:epocas -->
- **Ocupação (`codigo_ocupacao_pai_legado`, `codigo_ocupacao_mae`): a tabela de rótulo é nossa, não é oficial, e só vale de 1984 a 1995.** `dominio-sim/quantilica_ocupacao` é montada pela Quantilica só com nomes que o DATASUS publica: os do `OCUPACAO.CNV` (pacote `OBITOS_CID9_TAB.zip`) e, nos códigos que esse arquivo junta em "Ignorado", um nome da `TABOCUP.DBF` (`Docs-Tabs-CID9.zip`), com " e afins" quando a TABOCUP dá mais de um nome ao código. `000` é "Ignorado".
  - **1979 a 1983 ficam sem rótulo:** os códigos agropecuários mudaram de sentido (o `664`, "aquicultura", é lavrador: 7% das ocupações do país em 1979 e perto de zero em 1984; `600`, `631`, `639`, `649` e `659` igual), o `540` recebia dona de casa, o `003` no RS de 1979-1980 parece ser aposentado e o `005` no RJ de 1980 são crianças.
  - **Códigos sem rótulo:** `001` ("procura primeiro emprego" em falecidos com idade mediana de 55 a 76 anos); `540` (empregada doméstica, ainda misturado com dona de casa depois de 1984: MS, MT, PI, BA, PB, onde chega a 59% das mães, CE, de 61% a 80% das mães em 1984-1995, e MA, de 46% a 87%); `634` (floricultura: só no RS, 1985-1989, até 1,3% dos falecidos); `703` (mestre de luz, água e gás: 112 idosos na BA só em 1993); `971` (estivador/carregador: no PA até 1986 recebe o braçal, `999`, que sobe quando ele cai).
  - **Leia com cuidado:** o `313` sai "Agente policia" (nome do `OCUPACAO.CNV`), mas a TABOCUP põe nele delegado, inspetor de polícia e perito criminal. O `612` ("Prod agropec espec") é onde a TABOCUP põe agricultor e criador; o lavrador é o `621`. Cada UF prefere uma das palavras (PE, CE, RN e AL usam mais o `612`; SP, MG e BA, o `621`), então para medir agricultura some os dois.
  - Códigos fora da TABOCUP ficam sem rótulo. A ocupação do próprio falecido (`codigo_ocupacao_legado`) não é ligada aqui: o falecido tem menos de um ano, 99,9% dos valores são `000` e há `005` em 1.749 bebês. A lista dos 33 códigos em que ela diverge da oficial, com o volume de linhas, está em [`sim-do-cid09`](sim-do-cid09.md).
- **Filhos vivos (`filhos_vivos_legado`) sem rótulo, em todos os anos:** em várias UFs o `01` parece preenchimento padrão. Entre mães de 35 a 45 anos nos óbitos infantis de 1980 a 1984, `01` é 40% a 54% dos informados em MG, RJ, AL, BA e SC, contra 5% a 8% em SP, PE, CE e ES. A estimativa é de 410 mil a 460 mil dos 633 mil registros com `01` do `sim-do-cid09` (estimativa, não contagem: o dado não diz qual `01` é verdadeiro).
- **Outros períodos sem rótulo:** escolaridade do falecido e do pai em 1994 (na BA o `4`, "Superior", aparece no lugar de "Nenhuma": 33% dos pais); tipo de parto de 1980 a 1991 (na PB o `1`, "Espontâneo", é preenchimento padrão: está em 78,6% dos óbitos infantis, contra 12% a 21% em CE, PE e RN, e a cesárea fica entre 0,1% e 3,3% dos informados, contra 10,1% em 1979 e 19,7% em 1992; em 1986 e 1988 há ainda fórceps em 6,6% no RJ e 14% na SC, contra menos de 2% nos outros anos).
- **Semanas de gestação (`semanas_gestacao_legado`):** o código 4 sai "Menos 22" e se sobrepõe ao 1 ("Menos 20"); o limite exato da faixa (menos de 21 ou de 22 semanas) não está confirmado.
- **Colunas que não existem em todo o período:** 2 colunas aparecem só em parte das amostras (a coluna `Período` do dicionário dá o intervalo amostrado); consultas sobre vários períodos devem tolerar colunas ausentes (ex.: `pl.scan_parquet(..., missing_columns="insert")` ou `diagonal_relaxed`). Evidência: conversão local de amostras em 2026-11-16, `datasus-fetcher` 0.19.0.
- **Dado pessoal:** as colunas listadas em `dados_pessoais` no cabeçalho são o inventário por nome de coluna; atributos demográficos e territoriais (sexo, raça/cor, idade, município de residência) não entram na lista, mas combinados podem identificar uma pessoa.

## Exemplos

### Consulta sobre o lake (polars)

Quantas linhas há por período? (confere a cobertura do lake antes de qualquer análise)

```python
from pathlib import Path

import polars as pl

arquivos = sorted(Path("lake/datasus/sim-doinf-cid09").glob("**/*.parquet"))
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
datasus-fetcher list sim-doinf-cid09

# baixa um recorte, com a documentação oficial e as tabelas auxiliares (`--dry-run` só lista)
datasus-fetcher sync sim-doinf-cid09 -o ./data --start 2020 --end 2024 --docs --aux

# converte o que foi baixado para o lake (Parquet particionado)
datasus-fetcher convert -i ./data -o ./lake --dataset sim-doinf-cid09
```

## Referências

- **Servidor FTP do DATASUS**: `ftp://ftp.datasus.gov.br/dissemin/publicos/SIM/CID9/DOFET`
- **Portal de Transferência de Arquivos do DATASUS**: https://datasus.saude.gov.br/transferencia-de-arquivos/
- **TabNet DATASUS**: https://datasus.saude.gov.br/informacoes-de-saude-tabnet/
- **Ministério da Saúde / SVSA — Sistema de Informação sobre Mortalidade (SIM)**: https://www.gov.br/saude/pt-br/composicao/svsa/sistemas-de-informacao/sim
- **Documentação no FTP (`DOCS`)**: `Estrutura_do_SIM_2025.pdf`, `Estrutura_SIM_para_CD.pdf`, `Docs_Tabs_CID10.zip` (CID-10) e `Docs-Tabs-CID9.zip` (CID-9).
- **Manual de Instruções para o Preenchimento da Declaração de Óbito** (Ministério da Saúde/SVS) e legislação em `Legislacao_PDF.pdf` e `Portaria.pdf` (FTP).
- **PCDaS / Fiocruz** — plataforma de dados com séries do SIM: https://pcdas.icict.fiocruz.br/
- **Wiki Saúde / Wiki SIM** (documentação comunitária do SIM e do DATASUS): https://wiki.saude.gov.br/
