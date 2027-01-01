---
dataset:
  id: sinan-tetn
  fonte: datasus
  titulo: Tétano Neonatal
  resumo: 'Tétano Neonatal do DATASUS: uma ficha de notificação/investigação de tétano
    Neonatal.'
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
  unidade: uma ficha de notificação/investigação de tétano Neonatal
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
    colunas: 89
  unidades_de_medida: null
  dados_pessoais:
  - coluna: ano_nasc
    categoria: ano de nascimento
  - coluna: dt_nasc
    categoria: data de nascimento
  eras: []
  revisado_em: '2026-11-16'
  versao_fetcher: 0.19.0
---

# Tétano Neonatal (`sinan-tetn`)

## Resumo

Notificações de casos de tétano neonatal registradas no SINAN. Cada linha representa uma ficha de investigação de um caso suspeito ou confirmado de tétano em recém-nascido (até 28 dias de vida).

## Ficha técnica

<!-- gerado:ficha -->

## Origem e coleta

- **Arquivos preliminares:** Sim (diretório PRELIM)
- **Documentação oficial no FTP:** `/dissemin/publicos/SINAN/DOCS`
- **Tabelas auxiliares no FTP:** `/dissemin/publicos/SINAN/AUXILIAR`

### Diretórios e Padrões de Arquivos (`meta.py`)

| Diretório FTP (`dir`) | Prefixo (`filename_prefix`) | Padrão (`filename_pattern`) | Extensão | Preliminar |
|---|---|---|---|---|
| `/dissemin/publicos/SINAN/DADOS/FINAIS` | `TETN` | UF + AA (`uf_year2_pattern`) | `dbc` | Não |
| `/dissemin/publicos/SINAN/DADOS/PRELIM` | `TETN` | UF + AA (`uf_year2_pattern`) | `dbc` | Sim |

### Nomenclatura e Armazenamento Local

- **No servidor FTP (`ftp.datasus.gov.br`)**: exemplo `TETNBR26.dbc`, em que `TETN` é o prefixo do agravo, `BR` indica a base nacional (o SINAN publica um único arquivo por ano para o Brasil) e `26` é o ano com 2 dígitos (2026).
- **No armazenamento local do `datasus-fetcher`**: `data/sinan-tetn/<AAAA>/sinan-tetn_<AAAA>-<uf>@<AAAAMMDD>.dbc`, por exemplo `data/sinan-tetn/2024/sinan-tetn_2024-br@20261016.dbc` (o sufixo `@AAAAMMDD` é a data do arquivo no FTP; arquivos preliminares levam `-preliminar` no nome do dataset).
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
  - O dicionário de dados desta base (`Ficha de Investigação Tétano Neonatal`) está contido em `Docs_TAB_SINAN.zip`; os dicionários por agravo não são publicados como arquivos separados.

## Conteúdo

O tétano neonatal é de notificação compulsória e imediata, e acompanhado pela SVSA/MS (Coordenação-Geral de Vigilância das Doenças Imunopreveníveis). O Brasil eliminou o tétano neonatal como problema de saúde pública (menos de 1 caso por 1.000 nascidos vivos por município), e cada caso é tratado como evento sentinela de falha na vacinação da gestante ou no cuidado do parto e do coto umbilical.

O evento gerador é o adoecimento de recém-nascido com sinais compatíveis (incapacidade de sucção, rigidez, espasmos) nos primeiros 28 dias de vida. A ficha investiga história vacinal da mãe, local e condições do parto, manejo do coto umbilical, evolução e classificação final. A unidade de análise é o caso notificado.

O FTP traz 13 arquivos nacionais anuais, de 2014 a 2026, de volume mínimo (cerca de 35 KB no total), pois os casos confirmados são muito raros. O número de registros é dominado por suspeitas que foram descartadas.

Usos: monitoramento da manutenção da eliminação, investigação de falhas na vacinação antitetânica (dT/dTpa) em gestantes, na assistência ao parto e na atenção ao recém-nascido.

### Cobertura observada

- Índice do FTP (2026-10): 20 arquivos, de 2007 a 2026, 1 UF(s) com arquivos, última atualização em 2026-11-12.
- Conversão local de amostras (4 arquivo(s) Parquet, de 2007 a 2026), feita em 2026-11-16 com o `datasus-fetcher` 0.19.0: serve de base ao esquema de referência. Períodos fora das amostras podem ter colunas que não aparecem aqui.

### Variáveis de uso mais frequente (resumo da versão anterior desta página)

Os nomes de coluna abaixo foram verificados diretamente no cabeçalho do arquivo real `TETNBR26.dbc` do FTP (campos da ficha do SINAN Net; o leiaute pode variar entre anos).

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
| `DT_SIN_PRI` | Data (AAAAMMDD) | Data dos primeiros sintomas. |
| `ANO_NASC` | String | Ano de nascimento. |
| `NU_IDADE_N` | Inteiro codificado | Idade no formato `TNNN`: primeiro dígito = unidade (1 hora, 2 dia, 3 mês, 4 ano) e três dígitos = valor. |
| `CS_SEXO` | String | Sexo (M, F, I = ignorado). |
| `CS_RACA` | String | Raça/cor (1 branca, 2 preta, 3 amarela, 4 parda, 5 indígena, 9 ignorado). |
| `SG_UF` | String | UF de residência. |
| `ID_MN_RESI` | String | Município de residência (código IBGE, 6 dígitos). |
| `DT_INVEST` | Data (AAAAMMDD) | Data da investigação. |
| `ID_OCUPA_N` | String | Ocupação (CBO, 6 dígitos). |
| `CS_VACTETA` | String | Situação de vacinação antitetânica. |
| `DT_1_DOSE` | Data (AAAAMMDD) | Data da 1ª dose da vacina. |
| `DT_REFORCO` | Data (AAAAMMDD) | Data do reforço. |
| `IDADE_MAE` | Inteiro | Idade da mãe (tétano neonatal). |
| `CS_TRISMO` | String | Sinal clínico: trismo. |
| `CS_CRISE` | String | Sinal clínico: crises. |
| `DT_TRISMO` | Data (AAAAMMDD) | Data do trismo. |
| `CS_ORIGEM` | String | Origem da infecção/porta de entrada. |
| `CS_HOSPITA` | String | Internação hospitalar. |
| `CLASSI_FIN` | String | Classificação final do caso. |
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
| `data_investigacao` | `DT_INVEST` | data | Data de Investigação. Data completa do início da investigação (data da primeira ação desenvolvida após o conhecimento do caso) dd/mm/aaaa. | — | — |
| `codigo_ocupacao` | `ID_OCUPA_N` | texto | Ocupação/ Ramo de Atividade Econômica. Informar a atividade exercida pela mãe do recém nascido no setor formal, informal ou autônomo ou sua última atividade exercida quando a mãe do recém. | — | — |
| `num_con_n` | `NUM_CON_N` | texto | Número de consultas de pré-natal. Informar número de consultas de pré-natal realizadas durante a última gestação. | — | — |
| `codigo_vacteta` | `CS_VACTETA` | texto | Antecedentes vacinais contra tétano (mãe). | — | — |
| `data_1_dose` | `DT_1_DOSE` | data | Data da 1ª dose. Data da 1ª dose de vacina contra tétano (DPT, DT, dT ou TT). | — | — |
| `data_2_dose` | `DT_2_DOSE` | data | Data da 2ª dose. Data da 2ª dose de vacina contra tétano (DPT, DT, dT ou TT). | — | — |
| `data_3_dose` | `DT_3_DOSE` | data | Data da 3ª dose. Data da 3ª dose de vacina contra tétano (DPT, DT, dT ou TT). | — | — |
| `data_reforco` | `DT_REFORCO` | data | Data do último reforço. Data do último reforço da vacina contra tétano (DPT, DT, dT ou TT). | — | — |
| `idade_mae` | `IDADE_MAE` | inteiro | Idade da mãe. Idade da mãe por ocasião do nascimento do último recém-nascido. | — | — |
| `numero_gesta` | `NU_GESTA` | texto | Número de gestações (incluindo a atual). Informar o número de gestações ocorridas inclusive aborto caso tenha ocorrido. | — | — |
| `escolmae_n` | `ESCOLMAE_N` | texto | Escolaridade da mãe do recém-nascido (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `codigo_nascido` | `CS_NASCIDO` | texto | Local de ocorrência do parto. | — | — |
| `nome_ouparto` | `NO_OUPARTO` | texto | Local de ocorrência do parto Se outro, especificar. | — | — |
| `codigo_atend_n` | `CS_ATEND_N` | texto | Parto atendido por. quem realizou o parto. | — | — |
| `nome_atenout` | `NO_ATENOUT` | texto | Parto atendido por Se Outro, especificar. | — | — |
| `codigo_sugou` | `CS_SUGOU` | texto | Sugou normalmente após o nascimento. se o recém nascido sugou (mamou) normalmente após o nascimento. | — | — |
| `codigo_mamar` | `CS_MAMAR` | texto | Sinais e sintomas Dificuldade de mamar. Se o recém-nascido apresentou dificuldade para mamar igual a um. | — | — |
| `codigo_trismo` | `CS_TRISMO` | texto | Sinais e sintomas Trismo. Se o recém-nascido apresentou dificuldade em abrir a boca. | — | — |
| `codigo_nuca` | `CS_NUCA` | texto | Sinais e sintomas Rigidez de nuca. Se o recém-nascido apresentou dificuldade em movimentar o pescoço. | — | — |
| `codigo_choro` | `CS_CHORO` | texto | Sinais e sintomas Choro excessivo. Se o recém-nascido apresentou choro imotivado além do normal. | — | — |
| `codigo_riso` | `CS_RISO` | texto | Sinais e sintomas Contratura labial. Se o recém-nascido apresentou contratura muscular labial. | — | — |
| `codigo_abdomen` | `CS_ABDOMEN` | texto | Sinais e sintomas Rigidez abdominal. Se o recém-nascido apresentou endurecimento da. | — | — |
| `codigo_inf_cot` | `CS_INF_COT` | texto | Sinais e sintomas Processo inflamatório no coto umbilical. Se a ferida umbilical apresentou anormalidade Presença de pus mal cheiro, vermelhidão ou outros sinais. | — | — |
| `codigo_opistot` | `CS_OPISTOT` | texto | Sinais e sintomas Opistótono. Se o recém-nascido apresentou contratura da musculatura dorsal em formato de um arco. | — | — |
| `codigo_membros` | `CS_MEMBROS` | texto | Sinais e sintomas Rigidez de membros. Se o recém-nascido apresentou contratura da musculatura das pernas e/ou braços. | — | — |
| `codigo_crise` | `CS_CRISE` | texto | Sinais e sintomas Crises de contraturas. Se o recém-nascido apresentou crises de contraturas musculares generalizadas inicialmente pelo simples toque, ou estímulos sonoros ou luminosos e, posteriormente espontaneamente. | — | — |
| `codigo_outros` | `CS_OUTROS` | texto | Sinais e sintomas outros. Se outros sinais e sintomas apresentados pelo recém-nascido, além dos mencionados acima. | — | — |
| `nome_out_sin` | `NM_OUT_SIN` | texto | Se outros, especificar. Se o recém-nascido apresentou outros sinais e sintomas além dos mencionados acima cite- os. | — | — |
| `data_trismo` | `DT_TRISMO` | data | Data do trismo. Data da ocorrência do início do trismo. | — | — |
| `codigo_origem` | `CS_ORIGEM` | texto | Origem do caso. Origem da fonte de identificação do caso. | — | — |
| `codigo_hospita` | `CS_HOSPITA` | texto | Ocorreu hospitalização?. | — | — |
| `codigo_cobertu` | `CS_COBERTU` | texto | Local de residência coberto pelo:. Se o local de residência da mãe está coberto pelo Programa da Atenção Básica. | — | — |
| `nome_coboutr` | `NO_COBOUTR` | texto | Local de residência coberto pelo: Se Outros especificar. Se o local de residência da mãe está coberto por Outro Programa de Atenção Básica, além dos mencionados anteriormente especificar. | — | — |
| `codigo_vacinac` | `CS_VACINAC` | texto | Medidas adotadas (Atualização do Esquema Vacinal da Mãe). o. | — | — |
| `codigo_cadastr` | `CS_CADASTR` | texto | Medidas adotadas (Cadastro e Capacitação de parteiras atuantes). Se foi realizado cadastro e capacitação de parteiras atuantes na área. | — | — |
| `codigo_divulga` | `CS_DIVULGA` | texto | Medidas adotadas. Se foi realizada a. | — | — |
| `codigo_buscaat` | `CS_BUSCAAT` | texto | Medidas adotadas (Busca ativa de outros casos de TNN). Se foi realizada busca ativa de outros casos de Tétano Neonatal (TNN) na comunidade, em unidades de internação, em registros de óbitos para avaliar subnotificação. | — | — |
| `codigo_orienta` | `CS_ORIENTA` | texto | Medidas adotadas (Orientação às parturientes quanto aos cuidados com o coto umbilical). Se a parturiente foi orientada como cuidar do coto umbilical. | — | — |
| `codigo_analise` | `CS_ANALISE` | texto | Medidas adotadas (Análise da Cobertura Vacinal (CV) da área e vacinação discriminada em Mulheres em Idade Fértil-(MIF) contra o tétano). Se foi realizada a análise da CV de MIF e vacinação discriminada em MIF contra o tétano. | — | — |
| `codigo_outras` | `CS_OUTRAS` | texto | Medidas adotadas (outras). Se foram adotadas outras medidas além das citadas. | — | — |
| `nome_outras` | `NO_OUTRAS` | texto | Medidas adotadas Se Outras, especificar. | — | — |
| `codigo_classificacao_final` | `CLASSI_FIN` | texto | Classificação final. Conclusão do caso. | — | — |
| `descricao_inf_loc` | `DS_INF_LOC` | texto | Local provável da fonte de infecção. Local onde provavelmente ocorreu a infecção. | — | — |
| `descricao_inf_out` | `DS_INF_OUT` | texto | Local provável da fonte de infecção Se Outros especificar. | — | — |
| `codigo_autoctone` | `TPAUTOCTO` | texto | O caso é Autóctone de residência?. | — | — |
| `codigo_uf_infeccao` | `COUFINF` | texto | UF (provável da. Sigla da unidade. | — | — |
| `codigo_pais_infeccao` | `COPAISINF` | texto | País (provável da fonte de infecção). País onde o paciente foi provavelmente infectado. | — | — |
| `codigo_municipio_infeccao` | `COMUNINF` | texto | Município (provável da fonte de infecção). o. | — | — |
| `counidinf` | `COUNIDINF` | texto | Unidade. Unidade de Saúde onde provalvel mente ocorreu a. | — | — |
| `codigo_evolucao` | `EVOLUCAO` | texto | Evolução do caso. | — | — |
| `data_obito` | `DT_OBITO` | data | Data do óbito. Data por ocasião do óbito. | — | — |
| `data_encerramento` | `DT_ENCERRA` | data | Data do encerramento. Data do encerramento da investigação. | — | — |
| `data_digitacao` | `DT_DIGITA` | data | Data de digitação. Data de Digitação da primeira inclusão da notificação no sistema. | — | — |
| `data_nascimento` | `DT_NASC` | data | Data de nascimento. Data de nascimento do paciente. | — | — |
| `data_transferencia_distrito_municipal` | `DT_TRANSDM` | data | Data de transferência do distrito municipal. Data de Transferência do registro do Distrito Municipal para do nível superior do sistema. | — | — |
| `data_transferencia_unidade` | `DT_TRANSUS` | data | Data de transferência da unidade de saúde. Data de Transferência do registro da Unidade de Saúde para do nível superior do sistema. | — | — |
| `data_transferencia_secretaria_municipal` | `DT_TRANSSM` | data | Data de transferência da secretaria municipal de saúde. Data de Transferência do registro da secretaria municipal para do nível superior do sistema. | — | — |
| `data_transferencia_regional_municipal` | `DT_TRANSRM` | data | Data de transferência da regional municipal. Data de Transferência do registro da Regional Municipal para do nível superior do sistema. | — | — |
| `data_transferencia_regional_saude` | `DT_TRANSRS` | data | Data de transferência da regional de saúde. Data de Transferência do registro da Regional de Saúde para do nível superior do sistema. | — | — |
| `data_transferencia_secretaria_estadual` | `DT_TRANSSE` | data | Data de transferência da secretaria estadual de saúde. Data de Transferência do registro da Secretaria Estadual para do nível superior do sistema. | — | — |
| `numero_lote_vertical` | `NU_LOTE_V` | texto | Número do lote vertical. Descrever aqui a estrutura da composição do número do lote. | — | — |
| `numero_lote_horizontal` | `NU_LOTE_H` | texto | Número do lote horizontal. | — | — |
| `numero_lote_i` | `NU_LOTE_I` | texto | Transferência vertical da investigação. Descrever aqui a estrutura da composição do número do lote. | — | — |
| `numero_notificacao` | `NU_NOTIFIC` | texto | Campo NU_NOTIFIC do dataset sinan-tetn. | — | — |
| `sigla_uf_arquivo` | `sigla_uf_arquivo` | texto | UF do arquivo de origem no FTP (sigla em minúsculas, ou br para arquivos nacionais), gravada pelo conversor. | — | — |

## No lake

- **Dataset no lake:** `datasus/sinan-tetn`, particionado por `ano` (diretórios `chave=valor`). A UF do arquivo de origem vai na coluna `sigla_uf_arquivo` (as linhas do período saem ordenadas por ela) e o nome do arquivo bruto, na coluna `_origem`; os arquivos de uma mesma partição compartilham um Parquet.
- **Chave:** sem chave natural declarada. Nenhuma combinação de colunas foi conferida como única nas amostras; para tirar duplicatas, defina a chave por consulta (ver Cuidados de uso).
- **Tipos nas amostras** (número de colunas): data: 6, inteiro: 3, texto: 77.
- **Transformações do conversor** (`datasus-fetcher` 0.19.0, `wrangle_datasus` e `LakeConverter`): nomes de coluna em minúsculas; textos aparados (espaços das pontas saem); valores de preenchimento (texto vazio, `NA`, `null`, `None` e códigos como `999999` e `00000000`, conforme a lista `SENTINEL_NULLS` do pacote) viram nulo; colunas de código (CID, CNES, município, procedimento, CEP, número de AIH e semelhantes) ficam como texto, preservando zeros à esquerda; colunas de data no formato `AAAAMMDD` viram data (valores inválidos interrompem a conversão em vez de virarem nulo); valores monetários com casas decimais ficam como decimal exato; registros marcados como excluídos no DBF são descartados; arquivos DBC sem nenhuma linha passam pela mesma limpeza dos demais (desde a 0.25.2; até a 0.25.1 saíam sem a limpeza).
- **Colunas renomeadas por colidir com partição** (SINAN): `UF` vira `uf_hospital`.
- **Esquema de referência:** `sinan-tetn.schema.json`, gerado por conversão local de amostras. Tipos listados com mais de um valor variam entre partições.

## Cuidados de uso

- **Autóctone (`codigo_autoctone`) sem rótulo:** "Não" comparáveis: 1, 0,0% com infecção na residência; "Sim" ou "Não" com municípios diferentes: 2, 50,0% deles "Não". O `rotular` só liga a coluna com as três condições: no máximo 30% dos "Não" comparáveis (municípios de residência e de infecção preenchidos) com infecção na residência; pelo menos 90% de "Não" quando os municípios diferem; e 100 ou mais "Não" comparáveis. Os códigos seguem no dado. Para decidir autoctonia, compare `codigo_municipio_infeccao` com `codigo_municipio_residencia`.
- Volumes ínfimos: cada linha tem alto valor epidemiológico, e a análise é em geral caso a caso. Filtrar por `CLASSI_FIN` para separar casos confirmados de descartados. Dados do ano corrente são preliminares. Os arquivos `BR` reúnem todas as UFs; use `SG_UF_NOT` (UF de notificação) ou `SG_UF`/`ID_MN_RESI` (residência) conforme a pergunta, pois os dois podem diferir. Arquivos do diretório PRELIM são preliminares e substituídos pelos finais; prefira sempre os arquivos finais quando o mesmo ano existir nas duas fontes, evitando somar PRELIM e FINAIS. (texto da versão anterior desta página; não reconferido nesta revisão.)
- **Colunas que não existem em todo o período:** 10 colunas aparecem só em parte das amostras (a coluna `Período` do dicionário dá o intervalo amostrado); consultas sobre vários períodos devem tolerar colunas ausentes (ex.: `pl.scan_parquet(..., missing_columns="insert")` ou `diagonal_relaxed`). Evidência: conversão local de amostras em 2026-11-16, `datasus-fetcher` 0.19.0.
- **Dado pessoal:** as colunas listadas em `dados_pessoais` no cabeçalho são o inventário por nome de coluna; atributos demográficos e territoriais (sexo, raça/cor, idade, município de residência) não entram na lista, mas combinados podem identificar uma pessoa.
- **Arquivos DBC vazios (corrigido):** até a 0.25.1, o conversor gravava o arquivo DBC sem nenhuma linha com os nomes originais das colunas em maiúsculas, mais `_deleted`, no Parquet daquele período (nas amostras, 1 arquivo estava assim). A 0.25.2 corrigiu o leitor, que passou a limpar o arquivo sem linhas como os demais, e a revisão 2 do conversor reconverte o dataset na conversão seguinte e regrava esses períodos. Evidência: conversão local de amostras em 2026-11-16, `datasus-fetcher` 0.19.0 (o defeito); CHANGELOG do `datasus-fetcher` (a correção do leitor na 0.25.2 e a revisão 2 do conversor).

## Exemplos

### Consulta sobre o lake (polars)

Quantas fichas foram notificadas por ano e UF de notificação?

```python
from pathlib import Path

import polars as pl

arquivos = sorted(Path("lake/datasus/sinan-tetn").glob("**/*.parquet"))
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
datasus-fetcher list sinan-tetn

# baixa um recorte, com a documentação oficial e as tabelas auxiliares (`--dry-run` só lista)
datasus-fetcher sync sinan-tetn -o ./data --start 2020 --end 2024 --regions br --docs --aux

# converte o que foi baixado para o lake (Parquet particionado)
datasus-fetcher convert -i ./data -o ./lake --dataset sinan-tetn
```

## Referências

- **Servidor FTP do DATASUS**: `ftp://ftp.datasus.gov.br/dissemin/publicos/SINAN/DADOS/`
- **Portal de Transferência de Arquivos do DATASUS**: https://datasus.saude.gov.br/transferencia-de-arquivos/
- **TabNet DATASUS**: https://datasus.saude.gov.br/informacoes-de-saude-tabnet/
- **Portal SINAN (Ministério da Saúde)**: https://portalsinan.saude.gov.br/
- Guia de Vigilância em Saúde (SVSA/MS), capítulo Tétano Neonatal: https://www.gov.br/saude/pt-br/centrais-de-conteudo/publicacoes/svsa/guia-de-vigilancia-em-saude
- Programa Nacional de Imunizações (SVSA/MS): https://www.gov.br/saude/pt-br/vacinacao
