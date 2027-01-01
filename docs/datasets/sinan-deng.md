---
dataset:
  id: sinan-deng
  fonte: datasus
  titulo: Dengue
  resumo: 'Dengue do DATASUS: uma ficha de notificação/investigação de dengue.'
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
  unidade: uma ficha de notificação/investigação de dengue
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
    colunas: 199
  unidades_de_medida: null
  dados_pessoais:
  - coluna: ano_nasc
    categoria: ano de nascimento
  eras:
  - desde: 2007-01
    mudanca: SINAN Net substitui o SINAN-Windows (2000 a 2006 vêm do SINAN-Windows)
  - desde: 2014-01
    mudanca: Sinan Online passa a alimentar a mesma base, além do SINAN Net
  - desde: 2016-01
    mudanca: ficha de investigação unificada para dengue e chikungunya; `ID_AGRAVO`
      distingue os dois agravos
  revisado_em: '2026-11-16'
  versao_fetcher: 0.19.0
---

# Dengue (`sinan-deng`)

## Resumo

O `sinan-deng` contém os microdados das notificações e investigações epidemiológicas de casos de Dengue (CID-10 A90) registrados no Sistema de Informação de Agravos de Notificação (SINAN) do Ministério da Saúde. Cada registro (linha) representa a ficha individual de notificação/investigação de um caso suspeito ou confirmado de dengue, preenchida pelas unidades de saúde de todo o país e digitada no SINAN Net/Sinan Online. É uma das maiores bases de dados de morbidade do sistema de saúde brasileiro e centraliza o monitoramento das arboviroses urbanas transmitidas pelo *Aedes aegypti*.

## Ficha técnica

<!-- gerado:ficha -->

## Origem e coleta

- **Arquivos preliminares:** Sim (diretório `PRELIM`)
- **Documentação oficial no FTP:** `/dissemin/publicos/SINAN/DOCS`
- **Tabelas auxiliares no FTP:** `/dissemin/publicos/SINAN/AUXILIAR`

### Diretórios e Padrões de Arquivos (`meta.py`)

| Diretório FTP (`dir`) | Prefixo (`filename_prefix`) | Padrão (`filename_pattern`) | Extensão | Preliminar |
|---|---|---|---|---|
| `/dissemin/publicos/SINAN/DADOS/FINAIS` | `DENG` | UF + AA (2 dígitos; na prática consolidações `BR` anuais) | `dbc` | Não |
| `/dissemin/publicos/SINAN/DADOS/PRELIM` | `DENG` | UF + AA (2 dígitos) | `dbc` | Sim |

### Nomenclatura e Armazenamento Local

- **No servidor FTP (`ftp.datasus.gov.br`)**: exemplo real `DENGBR25.dbc` — `DENG` é o prefixo do agravo, `BR` indica a consolidação nacional de todo o país e `25` é o ano de notificação (2025). Em anos recentes apenas o arquivo nacional `BR` é publicado; o equivalente preliminar do ano corrente aparece em `PRELIM` (ex.: `DENGBR26.dbc`).
- **No armazenamento local do `datasus-fetcher`**: `data/sinan-deng/<AAAA>/sinan-deng_<AAAA>-<uf>@<AAAAMMDD>.dbc`, por exemplo `data/sinan-deng/2024/sinan-deng_2024-br@20261016.dbc` (o sufixo `@AAAAMMDD` é a data do arquivo no FTP; arquivos preliminares levam `-preliminar` no nome do dataset).
- **Documentação e Tabelas Auxiliares associadas**: no diretório `SINAN/DOCS` estão `Docs_TAB_SINAN.zip` (pacote de documentação/tabulações do SINAN) e as instruções de acesso e conversão (`POP_I_Acesso_a_Microdados_5.pdf`, `POP_II_Descompactacao_expansao_conversao_3.pdf`, `POP_III_Instalacao_do_tabulador_TabWin_3.pdf`); em `SINAN/AUXILIAR` estão `TAB_SINANNET.zip`, `TAB_SINANONLINE.zip` (dicionários/tabulações do Sinan Net e Online) e `POPT_Estimativa_TCU_2019_Sinan.zip` (denominadores populacionais).

## Conteúdo

A dengue é a arbovirose de maior impacto no Brasil e o SINAN que a monitora é gerido pela Secretaria de Vigilância em Saúde e Ambiente (SVSA/MS), por meio da respectiva área da vigilância de arboviroses e do GT-SINAN. A doença integra a Lista Nacional de Doenças e Agravos de Notificação Compulsória (hoje consolidada na Portaria GM/MS nº 204/2016, atualizada por normas posteriores, como a Portaria GM/MS nº 10.175/2026). A base alimenta o diagnóstico dinâmico da situação epidemiológica municipal, estadual e nacional, orienta a mobilização de planos de contingência durante epidemias sazonais e dimensiona a carga de doença anual — o Brasil é um dos países com maior número de casos de dengue do mundo.

O evento gerador deste dataset é a **Ficha de Notificação/Investigação de Dengue** do SINAN. Cada notificação individual nasce no momento da suspeição (febre de 2 a 7 dias acompanhada de, pelo menos, mais dois sintomas definidores (náuseas/vômitos, exantema, mialgias, cefaléia, dor retroorbital, petéquias ou leucopenia)) e é completada ao longo da investigação com dados clínicos, laboratoriais, de internação e de conclusão (classificação final, critério de confirmação, evolução e desfecho). A unidade de análise é o caso suspeito/confirmado notificado, não o óbito nem a internação (que ficam no SIM e no SIH/SIA).

A série histórica registra três fases do sistema de informação, conforme notas técnicas oficiais: de **2000 a 2006** os dados provêm do SINAN-Windows; de **2007 a 2013**, do SINAN Net; e **de 2014 em diante**, do SINAN Net e do **Sinan Online** (notificação em tempo real, mesma base disseminada). Houve também mudanças relevantes do instrumento de coleta: a ficha revisada de dengue incorporou a nova classificação da OMS (separando "Dengue", "Dengue com sinais de alarme" e "Dengue grave" no lugar de "Febre Hemorrágica do Dengue"/"Síndrome do Choque do Dengue") e, a partir de 2016, a ficha de investigação tornou-se unificada para Dengue e Febre de Chikungunya (`Ficha_DENGCHIK`, SVS 14/03/2016), com o campo `ID_AGRAVO` distinguindo os dois agravos na mesma estrutura.

Aplicações analíticas típicas: incidência anual de casos confirmados (por 100 mil habitantes, contra a estimativa populacional TCU), distribuição por faixa etária, sexo, raça/cor e gestação, incidência específica de dengue com sinais de alarme e dengue grave, taxa de letalidade (óbitos por casos confirmados), curvas epidémicas por semana de início dos sintomas (`DT_SIN_PRI`/`SEM_PRI`), desempenho da vigilância (proporção de usados com critério laboratorial, oportunidade de encerramento) e mapeamento de municípios prioritários para controle vetorial.

### Cobertura observada

- Índice do FTP (2026-10): 27 arquivos, de 2000 a 2026, 1 UF(s) com arquivos, última atualização em 2026-11-10.
- Conversão local de amostras (4 arquivo(s) Parquet, de 2000 a 2026), feita em 2026-11-16 com o `datasus-fetcher` 0.19.0: serve de base ao esquema de referência. Períodos fora das amostras podem ter colunas que não aparecem aqui.

### Eras

- **2007-01**: SINAN Net substitui o SINAN-Windows (2000 a 2006 vêm do SINAN-Windows)
- **2014-01**: Sinan Online passa a alimentar a mesma base, além do SINAN Net
- **2016-01**: ficha de investigação unificada para dengue e chikungunya; `ID_AGRAVO` distingue os dois agravos

### Variáveis de uso mais frequente (resumo da versão anterior desta página)

| Coluna (DBF) | Tipo / Formato | Descrição |
|---|---|---|
| `TP_NOT` | String / Inteiro | Tipo de notificação (1 - Negativa, 2 - Individual, 3 - Surto e outros) |
| `ID_AGRAVO` | String | Código do agravo conforme CID-10 (A90 - Dengue; distinguindo Chikungunya na ficha unificada) |
| `DT_NOTIF` | Data (`AAAAMMDD`) | Data de preenchimento da ficha de notificação (campo-chave) |
| `SEM_NOT` | Inteiro (`AAAASS`) | Semana epidemiológica da notificação, derivada de `DT_NOTIF` |
| `NU_ANO` | Inteiro | Ano da notificação |
| `SG_UF_NOT` | String (2) | UF do município de notificação |
| `ID_MUNICIP` | String (6/7) | Código IBGE do município de notificação |
| `ID_UNIDADE` | String (7) | Código CNES da unidade de saúde (ou fonte) notificadora |
| `DT_SIN_PRI` | Data (`AAAAMMDD`) | Data dos primeiros sintomas da doença (usada nas curvas epidémicas) |
| `SEM_PRI` | Inteiro (`AAAASS`) | Semana epidemiológica de início dos sintomas |
| `NU_NOTIFIC` | String (7) | Número da notificação (identificador do registro no terminal digitador) |
| `CS_SEXO` | String (1) | Sexo do paciente (M/F/I - Ignorado) |
| `NU_IDADE_N` | Inteiro composto | Idade (o primeiro dígito indica a unidade: dia/mês/ano; ex.: `4` + idade em anos) |
| `CS_GESTANTE` | Inteiro | Estado gestacional (1 a 4 conforme grupo gestacional; 9 - Ignorado) |
| `ID_MN_RESI` | String (6/7) | Código IBGE do município de residência (vs. município de notificação) |
| `DT_INVEST` | Data (`AAAAMMDD`) | Data da investigação do caso |
| `ANT_VAC` | Inteiro | Antecedente de vacinação contra dengue (ficha unificada recente) |
| `CLASSI_FIN` | Inteiro | Classificação final: 5 - Descartado, 10 - Dengue, 11 - Dengue com sinais de alarme, 12 - Dengue grave, 13 - Chikungunya (ficha unificada) |
| `CRITERIO` | Inteiro | Critério de confirmação/descarte (1 - Laboratório, 2 - Clínico Epidemiológico, 3 - Em investigação) |
| `EVOLUCAO` | Inteiro | Evolução do caso (1 - Cura, 2 - Óbito por dengue, 3 - Óbito por outras causas, 4 - Óbito em investigação, 9 - Ignorado) |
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
| `numero_idade` | `NU_IDADE` | texto | Idade do paciente (formato do SINAN-Windows) (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `sexo` | `CS_SEXO` | texto | Sexo. M- Masculino F- Feminino I- Ignorado. | — | — |
| `codigo_municipio_residencia` | `ID_MN_RESI` | texto | Município de residência. | — | — |
| `codigo_regional_residencia` | `ID_RG_RESI` | texto | (campo interno). Regional de saúde onde está localizado o município de residência do paciente por ocasião da notificação. | — | — |
| `codigo_uf_residencia` | `SG_UF` | texto | UF. Sigla da Unidade Federada de residência do paciente por ocasião da notificação. A sigla é uma variável que está associada ao código na tabela. | — | — |
| `codigo_pais_residencia` | `ID_PAIS` | texto | País (se residente fora do Brasil). | — | — |
| `id_dg_not` | `ID_DG_NOT` | texto | Código (tipo, identificação ou classificação) registrado na ficha de Dengue (`ID_DG_NOT`); o dicionário consultado não define o campo isoladamente. | — | — |
| `id_ev_not` | `ID_EV_NOT` | texto | Código (tipo, identificação ou classificação) registrado na ficha de Dengue (`ID_EV_NOT`); o dicionário consultado não define o campo isoladamente. | — | — |
| `data_investigacao_anterior` | `ANT_DT_INV` | data | Data da investigação. | — | — |
| `ocupacao` | `OCUPACAO` | texto | Ocupação do paciente (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `dengue` | `DENGUE` | texto | Indica caso de dengue (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `ano_dengue_anterior` | `ANO_DENGUE_ANTERIOR` | inteiro | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `vacinado` | `VACINADO` | texto | Vacinado contra Febre Amarela. re_amarela. | — | — |
| `data_dose` | `DT_DOSE` | data | Registro de vacinação (`DT_DOSE`). | — | — |
| `febre` | `FEBRE` | texto | Sinais clínicos (Febre). Informar qual sinal clínico ou achados laboratoriais inespecíficos. | — | — |
| `data_febre` | `DT_FEBRE` | data | Data do inicio da febre. Data do início da febre. | — | — |
| `duracao` | `DURACAO` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `laco` | `LACO` | texto | Sinais clínicos (Prova do laço). Informar qual sinal clínico ou achados laboratoriais inespecíficos. | — | — |
| `cefaleia` | `CEFALEIA` | texto | Sinais clínicos (Cefaleia). Informar qual sinal clínico ou achados laboratoriais inespecíficos. | — | — |
| `exantema` | `EXANTEMA` | texto | Sinais clínicos (Exantema). Informar qual sinal clínico ou achados laboratoriais inespecíficos. | — | — |
| `dor` | `DOR` | texto | Sinais e sintomas Dor abdominal. | — | — |
| `prostacao` | `PROSTACAO` | texto | Sinais e Sintomas Prostração. Informar se o paciente teve sinais/sintomas de Prostração. | — | — |
| `mialgia` | `MIALGIA` | texto | Sinais clínicos (Mialgia). Informar qual sinal clínico ou achados laboratoriais inespecíficos. | — | — |
| `nauseas` | `NAUSEAS` | texto | Sinais e sintomas Náuseas. a. | — | — |
| `artralgia` | `ARTRALGIA` | texto | Sinais clínicos (Artralgia intensa). Informar qual sinal clínico ou achados laboratoriais inespecíficos. | — | — |
| `diarreia` | `DIARREIA` | texto | Sinais e sintomas. O paciente teve diarreia. | — | — |
| `outros` | `OUTROS` | texto | Outros. Anotar o CÓDIGO 3 se outro exame não foi realizado e 1 ou 2 , respectivamente, conforme o resultado tenha sido positivo ou. | — | — |
| `sin_out` | `SIN_OUT` | texto | Manifestação clínica registrada na ficha de Dengue (`SIN_OUT`); o dicionário consultado não define o campo isoladamente. | — | — |
| `epistaxe` | `EPISTAXE` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `petequias` | `PETEQUIAS` | texto | Sinais e Sintomas Petéquias. Informar se o paciente teve sinais/sintomas de Petéquias. | — | — |
| `gengivo` | `GENGIVO` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `metro` | `METRO` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `hematura` | `HEMATURA` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `sangram` | `SANGRAM` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `outros_m` | `OUTROS_M` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `outros_m_d` | `OUTROS_M_D` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `ascite` | `ASCITE` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `pleural` | `PLEURAL` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `pericardi` | `PERICARDI` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `abdominal` | `ABDOMINAL` | texto | Sinais e Sintomas Dor Abdominal. Informar se o paciente teve sinais/sintomas de Dor Abdominal. | — | — |
| `hepato` | `HEPATO` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `miocardi` | `MIOCARDI` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `hipotensao` | `HIPOTENSAO` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `choque` | `CHOQUE` | texto | Sinais e Sintomas Choque/Hipotensão. Informar se o paciente teve sinais/sintomas de Choque/Hipotensão. | — | — |
| `manifesta` | `MANIFESTA` | texto | Manifestação clínica registrada na ficha de Dengue (`MANIFESTA`); o dicionário consultado não define o campo isoladamente. | — | — |
| `insuficien` | `INSUFICIEN` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `outro_s_2` | `OUTRO_S` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `outro_s_d` | `OUTRO_S_D` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `data_choque` | `DT_CHOQUE` | data | Data registrada na ficha de Dengue (`DT_CHOQUE`); o dicionário consultado não define o campo isoladamente. | — | — |
| `hospitaliz` | `HOSPITALIZ` | texto | Ocorreu Hospitalização?. | — | — |
| `data_interna` | `DT_INTERNA` | data | Data Da Internação. Informar a data de internação do paciente. | — | — |
| `codigo_uf_hospital` | `UF_HOSPITAL` | texto | UF do hospital de internação (coluna `UF` da fonte, renomeada pelo conversor porque `uf` é coluna do lake). | — | — |
| `campo_municipio` | `MUNICIPIO` | texto | Municipio Do Hospital. VARCHAR (6). | — | — |
| `data_col_hem` | `DT_COL_HEM` | data | Dado de exame laboratorial registrado na ficha de Dengue (`DT_COL_HEM`); o dicionário consultado não define o campo isoladamente. | — | — |
| `hema_maior` | `HEMA_MAIOR` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `data_col_plq` | `DT_COL_PLQ` | data | Dado de exame laboratorial registrado na ficha de Dengue (`DT_COL_PLQ`); o dicionário consultado não define o campo isoladamente. | — | — |
| `palq_maior` | `PALQ_MAIOR` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `data_col_he2` | `DT_COL_HE2` | data | Dado de exame laboratorial registrado na ficha de Dengue (`DT_COL_HE2`); o dicionário consultado não define o campo isoladamente. | — | — |
| `hema_menor` | `HEMA_MENOR` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `data_col_pl2` | `DT_COL_PL2` | data | Dado de exame laboratorial registrado na ficha de Dengue (`DT_COL_PL2`); o dicionário consultado não define o campo isoladamente. | — | — |
| `plaq_menor` | `PLAQ_MENOR` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `data_soro1` | `DT_SORO1` | data | Dado de exame laboratorial registrado na ficha de Dengue (`DT_SORO1`); o dicionário consultado não define o campo isoladamente. | — | — |
| `data_soro2` | `DT_SORO2` | data | Dado de exame laboratorial registrado na ficha de Dengue (`DT_SORO2`); o dicionário consultado não define o campo isoladamente. | — | — |
| `data_soror1` | `DT_SOROR1` | data | Dado de exame laboratorial registrado na ficha de Dengue (`DT_SOROR1`); o dicionário consultado não define o campo isoladamente. | — | — |
| `data_soror2` | `DT_SOROR2` | data | Dado de exame laboratorial registrado na ficha de Dengue (`DT_SOROR2`); o dicionário consultado não define o campo isoladamente. | — | — |
| `s1_igm` | `S1_IGM` | texto | Exame sorológico: Resultado 1ª amostra. sultado_1. | — | — |
| `s1_igg` | `S1_IGG` | texto | Resultado dos Exames Sorológicos IgG – S1. Resultado da 3ª sorologia - IgG - S1. | — | — |
| `s2_igm` | `S2_IGM` | texto | Exame sorológico: Resultado 2ª amostra. sultado_2. | — | — |
| `s2_igg` | `S2_IGG` | texto | Resultado dos Exames Sorológicos IgG – S2. Resultado da 3ª sorologia - IgG - S2. | — | — |
| `s1_tit1` | `S1_TIT1` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `s2_tit1` | `S2_TIT1` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `material` | `MATERIAL` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `soro1` | `SORO1` | texto | Dado de exame laboratorial registrado na ficha de Dengue (`SORO1`); o dicionário consultado não define o campo isoladamente. | — | — |
| `soro2` | `SORO2` | texto | Dado de exame laboratorial registrado na ficha de Dengue (`SORO2`); o dicionário consultado não define o campo isoladamente. | — | — |
| `tecidos` | `TECIDOS` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `resul_vira` | `RESUL_VIRA` | texto | Dado de exame laboratorial registrado na ficha de Dengue (`RESUL_VIRA`); o dicionário consultado não define o campo isoladamente. | — | — |
| `histopa` | `HISTOPA` | texto | Histopatologia - Resultado. | — | — |
| `imunoh` | `IMUNOH` | texto | Imunohistoquímica - Resultado. | — | — |
| `amos_pcr` | `AMOS_PCR` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `resul_pcr` | `RESUL_PCR` | texto | Dado de exame laboratorial registrado na ficha de Dengue (`RESUL_PCR`); o dicionário consultado não define o campo isoladamente. | — | — |
| `amos_out` | `AMOS_OUT` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `tecnica` | `TECNICA` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `resul_out` | `RESUL_OUT` | texto | Dado de exame laboratorial registrado na ficha de Dengue (`RESUL_OUT`); o dicionário consultado não define o campo isoladamente. | — | — |
| `con_classi` | `CON_CLASSI` | texto | Classificação da forma clínica. | — | — |
| `con_criter` | `CON_CRITER` | texto | Dado de conclusão do caso na ficha de Dengue (`CON_CRITER`): classificação, critério de confirmação, local provável de infecção ou evolução. | — | — |
| `con_fhd` | `CON_FHD` | texto | Dado de conclusão do caso na ficha de Dengue (`CON_FHD`): classificação, critério de confirmação, local provável de infecção ou evolução. | — | — |
| `con_inf_mu` | `CON_INF_MU` | texto | Dado de conclusão do caso na ficha de Dengue (`CON_INF_MU`): classificação, critério de confirmação, local provável de infecção ou evolução. | — | — |
| `con_inf_uf` | `CON_INF_UF` | texto | Dado de conclusão do caso na ficha de Dengue (`CON_INF_UF`): classificação, critério de confirmação, local provável de infecção ou evolução. | — | — |
| `con_inf_pa` | `CON_INF_PA` | texto | Dado de conclusão do caso na ficha de Dengue (`CON_INF_PA`): classificação, critério de confirmação, local provável de infecção ou evolução. | — | — |
| `con_doenca` | `CON_DOENCA` | texto | Dado de conclusão do caso na ficha de Dengue (`CON_DOENCA`): classificação, critério de confirmação, local provável de infecção ou evolução. | — | — |
| `con_evoluc` | `CON_EVOLUC` | texto | Dado de conclusão do caso na ficha de Dengue (`CON_EVOLUC`): classificação, critério de confirmação, local provável de infecção ou evolução. | — | — |
| `data_obito_conclusao` | `CON_DT_OBI` | data | Dado de conclusão do caso na ficha de Dengue (`CON_DT_OBI`): classificação, critério de confirmação, local provável de infecção ou evolução. | — | — |
| `data_encerramento_conclusao` | `CON_DT_ENC` | data | Dado de conclusão do caso na ficha de Dengue (`CON_DT_ENC`): classificação, critério de confirmação, local provável de infecção ou evolução. | — | — |
| `in_vincula` | `IN_VINCULA` | texto | Vinculação. 0 ou branco – Não Vinculado 1 – Vinculado. | — | — |
| `nduplic` | `NDUPLIC` | texto | Indicador de duplicidade do registro (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `in_aids` | `IN_AIDS` | texto | Código (tipo, identificação ou classificação) registrado na ficha de Dengue (`IN_AIDS`); o dicionário consultado não define o campo isoladamente. | — | — |
| `tipo_notificacao` | `TP_NOT` | texto | Tipo de Notificação. Identifica o tipo da notificação. | — | — |
| `codigo_agravo` | `ID_AGRAVO` | texto | Agravo/doença. Especifica a suspeição do agravo. | — | — |
| `ano_nascimento` | `ANO_NASC` | inteiro | Ano de nascimento do paciente (campo do SINAN-Windows) (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `codigo_idade` | `NU_IDADE_N` | texto | Idade. A composição da variável obedece o seguinte critério: 1o. | — | — |
| `idade_unidade` | `IDADE_UNIDADE` | texto | Unidade da idade (`minutos`, `horas`, `dias`, `meses` ou `anos`), derivada de `NU_IDADE_N` (ou `NU_IDADE`, nos arquivos antigos); nula se a idade é ignorada ou impossível. | — | — |
| `idade_quantidade` | `IDADE_QUANTIDADE` | inteiro | Quantidade da idade na unidade de `idade_unidade`, derivada de `NU_IDADE_N` (ou `NU_IDADE`, nos arquivos antigos); com o prefixo de 100 anos ou mais já vem somada (unidade `anos`). Nula se a idade é ignorada ou impossível. | — | — |
| `idade_anos` | `IDADE_ANOS` | inteiro | Anos completos, derivados de `NU_IDADE_N` (ou `NU_IDADE`, nos arquivos antigos): a quantidade quando a unidade é `anos`, 0 para unidades menores. Nulo se a idade é ignorada ou impossível. | anos | — |
| `codigo_gestante` | `CS_GESTANT` | texto | Gestante. Gestante 1. 1º Trimestre 2. 2º Trimestre 3. 3º Trimestre 4. Idade gestacional ignorada 5. Não 6. Não se aplica 9. Ignorado. | — | — |
| `codigo_escolaridade` | `CS_ESCOL_N` | texto | Escolaridade. 43 Analfabeto 1. 1ª a 4ª série incompleta do EF 2. 4ª série completa do EF ( antigo 1° grau) 3. 5ª à 8ª série incompleta do EF (antigo ginásio ou 1° grau) 4. Ensino fundamental completo (antigo ginásio ou 1° grau) 5. Ensino médio incompleto (antigo colegial ou 2° grau) 6. Ensino médio completo (antigo colegial ou 2° grau) 7. Educação superior incompleta 8. Educação superior completa 9. Ignorado 10. N... | — | — |
| `data_investigacao` | `DT_INVEST` | data | Data da Investigação. Informar a data da investigação. | — | — |
| `codigo_ocupacao` | `ID_OCUPA_N` | texto | Ocupação/ramo de atividade econômica. Informar a atividade exercida pelo paciente no setor formal, informal ou autônomo ou sua última atividade exercida quando paciente for desempregado. O ramo de atividade econômica do paciente refere-se as atividades econômicas desenvolvidas nos processos de produção do setor primário (agricultura e extrativismo); secundário (indústria) ou terciário (serviços e comércio). | — | — |
| `vomito` | `VOMITO` | texto | Sinais clínicos (Vômito). Informar qual sinal clínico ou achados laboratoriais inespecíficos. | — | — |
| `nausea` | `NAUSEA` | texto | Sinais clínicos (Náusea). Informar qual sinal clínico ou achados laboratoriais inespecíficos. | — | — |
| `dor_costas` | `DOR_COSTAS` | texto | Sinais clínicos (Dor nas costas). Informar qual sinal clínico ou achados laboratoriais inespecíficos. | — | — |
| `conjuntvit` | `CONJUNTVIT` | texto | Sinais clínicos (Conjuntivite). Informar qual sinal clínico ou achados laboratoriais inespecíficos. | — | — |
| `artrite` | `ARTRITE` | texto | Sinais clínicos (Artrite). Informar qual sinal clínico ou achados laboratoriais inespecíficos. | — | — |
| `petequia_n` | `PETEQUIA_N` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `leucopenia` | `LEUCOPENIA` | texto | Sinais clínicos (Leucopenia). Informar qual sinal clínico ou achados laboratoriais inespecíficos. | — | — |
| `dor_retro` | `DOR_RETRO` | texto | Sinais clínicos (Dor retroorbital). Informar qual sinal clínico ou achados laboratoriais inespecíficos. | — | — |
| `diabetes` | `DIABETES` | texto | Doenças pré- existentes (Diabetes). Informar qual sinal clínico ou achados laboratoriais inespecíficos. | — | — |
| `hematolog` | `HEMATOLOG` | texto | Doenças pré- existentes (Doenças hematológicas). Informar qual sinal clínico ou achados laboratoriais inespecíficos. | — | — |
| `hepatopat` | `HEPATOPAT` | texto | Doenças pré- existentes (Hepatopatias). Informar qual sinal clínico ou achados laboratoriais inespecíficos. | — | — |
| `renal` | `RENAL` | texto | Doenças pré- existentes (Doença renal crônica). Informar qual sinal clínico ou achados laboratoriais inespecíficos. | — | — |
| `hipertensa` | `HIPERTENSA` | texto | Doenças pré- existentes (Hipertensão arterial). Informar qual sinal clínico ou achados laboratoriais inespecíficos. | — | — |
| `acido_pept` | `ACIDO_PEPT` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `auto_imune` | `AUTO_IMUNE` | texto | Doenças pré- existentes (Doenças auto-imunes). Informar qual sinal clínico ou achados laboratoriais inespecíficos. | — | — |
| `data_chik_s1` | `DT_CHIK_S1` | data | Exame sorológico (IgM) Chikungunya Soro 1 Data da Coleta. Data da Coleta Exame Sorológico (IgM) Chikungunya soro 1. | — | — |
| `data_chik_s2` | `DT_CHIK_S2` | data | Exame sorológico (IgM) Chikungunya Soro 2 Data da Coleta. Data da Coleta Exame Sorológico (IgM) Chikungunya soro 2. | — | — |
| `data_prnt` | `DT_PRNT` | data | Exame PRNT Data da Coleta. Data da Coleta Exame PRNT. | — | — |
| `res_chiks1` | `RES_CHIKS1` | texto | Exame sorológico (IgM) Chikungunya Soro 1 Resultado. Resultado do Exame Sorológico (IgM) soro 1 para Chikunugnya. | — | — |
| `res_chiks2` | `RES_CHIKS2` | texto | Exame sorológico (IgM) Chikungunya Soro 2 Resultado. Resultado do Exame Sorológico (IgM) soro 2 para Chikunugnya. | — | — |
| `resul_prnt` | `RESUL_PRNT` | texto | Exame PRNT Resultado. Resultado do Exame Sorológico (IgM) PRNT. | — | — |
| `data_soro` | `DT_SORO` | data | Exame sorológico (IgM) Dengue Data da Coleta. Data da Coleta Exame Sorológico (IgM) Dengue. | — | — |
| `resul_soro` | `RESUL_SORO` | texto | Exame sorológico (IgM) Dengue Resultado. Resultado do Exame Sorológico (IgM) Dengue. | — | — |
| `data_ns1` | `DT_NS1` | data | Exame NS1 Data da Coleta. dt_coleta_NS1. | — | — |
| `resul_ns1` | `RESUL_NS1` | texto | Exame NS1 Resultado. Tp_result_NS1. | — | — |
| `data_viral` | `DT_VIRAL` | data | Isolamento Viral Data da Coleta. Data da Coleta Isolamento Viral. | — | — |
| `resul_vi_n` | `RESUL_VI_N` | texto | Isolamento Viral Resultado. Resultado Exame de Isolamento Viral. | — | — |
| `data_pcr` | `DT_PCR` | data | RT-PCR Data da Coleta. Data de Coleta do Exame de RT-PCR. | — | — |
| `resul_pcr_2` | `RESUL_PCR_` | texto | RT-PCR Resultado. Resultado do Exame de RT-PCR. | — | — |
| `sorotipo` | `SOROTIPO` | texto | Sorotipo. | — | — |
| `histopa_n` | `HISTOPA_N` | texto | Histopatologia Resultado. | — | — |
| `imunoh_n` | `IMUNOH_N` | texto | Imunohistoquímica Resultado. | — | — |
| `codigo_autoctone` | `TPAUTOCTO` | texto | O caso é Autóctone de residência?. | — | — |
| `codigo_uf_infeccao` | `COUFINF` | texto | UF (provável da fonte de infecção). Sigla da unidade federada onde o paciente foi provavelmente infectado. | — | — |
| `codigo_pais_infeccao` | `COPAISINF` | texto | País (provável da fonte de infecção). País onde o paciente foi provavelmente infectado. | — | — |
| `codigo_municipio_infeccao` | `COMUNINF` | texto | Município (provável da fonte de infecção). o. | — | — |
| `codigo_classificacao_final` | `CLASSI_FIN` | texto | Classificação. VARCHAR (1). | — | — |
| `codigo_criterio_confirmacao` | `CRITERIO` | texto | Critério De Confirmação/Descarte. o. | — | — |
| `codigo_doenca_trabalho` | `DOENCA_TRA` | texto | Doença relacionada ao trabalho. | — | — |
| `clinc_chik` | `CLINC_CHIK` | texto | Manifestação clínica registrada na ficha de Dengue (`CLINC_CHIK`); o dicionário consultado não define o campo isoladamente. | — | — |
| `codigo_evolucao` | `EVOLUCAO` | texto | Evolução Do Caso. VARCHAR (1). | — | — |
| `data_obito` | `DT_OBITO` | data | Data do Óbito. Informar a data do óbito. | — | — |
| `data_encerramento` | `DT_ENCERRA` | data | Data Do Encerramento. Informar a data do encerramento do caso. | — | — |
| `alrm_hipot` | `ALRM_HIPOT` | texto | Dengue com sinais de alarme (Hipotensão). Informar qual sinal de alarme foi encontrado. | — | — |
| `alrm_plaq` | `ALRM_PLAQ` | texto | Dengue com sinais de alarme (Queda abrupta de plaquetas). Informar qual sinal de alarme foi encontrado. | — | — |
| `alrm_vom` | `ALRM_VOM` | texto | Dengue com sinais de alarme (Vômitos persistentes). Informar qual sinal de alarme foi encontrado. | — | — |
| `alrm_sang` | `ALRM_SANG` | texto | Dengue com sinais de alarme (Sangramento de mucosa/outras hemorragias). Informar qual sinal de alarme foi encontrado. | — | — |
| `alrm_hemat` | `ALRM_HEMAT` | texto | Dengue com sinais de alarme (Aumento hematócrito). Informar qual sinal de alarme foi encontrado. | — | — |
| `alrm_abdom` | `ALRM_ABDOM` | texto | Dengue com sinais de alarme. Informar qual sinal de alarme foi encontrado. | — | — |
| `alrm_letar` | `ALRM_LETAR` | texto | Dengue com sinais de alarme (Letargia ou irritabilidade). Informar qual sinal de alarme foi encontrado. | — | — |
| `alrm_hepat` | `ALRM_HEPAT` | texto | Dengue com sinais de alarme (Hepatomegalia). Informar qual sinal de alarme foi encontrado. | — | — |
| `alrm_liq` | `ALRM_LIQ` | texto | Dengue com sinais de alarme (Acúmulo de líquidos). Informar qual sinal de alarme foi encontrado. | — | — |
| `data_alrm` | `DT_ALRM` | data | Dengue com sinais de alarme Data de início dos sintomas. Informar data de início dos sinais de alarme. Considerar a data do primeiro sinal de alarme manifestado. | — | — |
| `grav_pulso` | `GRAV_PULSO` | texto | Dengue grave (Pulso débil ou indectável). Informar qual sinal de gravidade foi encontrado. | — | — |
| `grav_conv` | `GRAV_CONV` | texto | Dengue grave (PA convergente). Informar qual sinal de gravidade foi encontrado. | — | — |
| `grav_ench` | `GRAV_ENCH` | texto | Dengue grave (Tempo de enchimento capilar). Informar qual sinal de gravidade foi encontrado. | — | — |
| `grav_insuf` | `GRAV_INSUF` | texto | Dengue grave (Acúmulo de líquidos com insuficiência respiratória). Informar qual sinal de gravidade foi encontrado. | — | — |
| `grav_taqui` | `GRAV_TAQUI` | texto | Dengue grave (Taquicardia). Informar qual sinal de gravidade foi encontrado. | — | — |
| `grav_extre` | `GRAV_EXTRE` | texto | Dengue grave (Extremidade frias). Informar qual sinal de gravidade foi encontrado. | — | — |
| `grav_hipot` | `GRAV_HIPOT` | texto | Dengue grave (Hipotensão arterial em fase tardia). Informar qual sinal de gravidade foi encontrado. | — | — |
| `grav_hemat` | `GRAV_HEMAT` | texto | Dengue grave (Hematêmese). Informar qual sinal de gravidade foi encontrado. | — | — |
| `grav_melen` | `GRAV_MELEN` | texto | Dengue grave (Melena). Informar qual sinal de gravidade foi encontrado. | — | — |
| `grav_metro` | `GRAV_METRO` | texto | Dengue grave (Metrorragia volumosa). Informar qual sinal de gravidade foi encontrado. | — | — |
| `grav_sang` | `GRAV_SANG` | texto | Dengue grave (Sangramento do SNC). Informar qual sinal de gravidade foi encontrado. | — | — |
| `grav_ast` | `GRAV_AST` | texto | Dengue grave (AST/ALT >1.000). Informar qual sinal de gravidade foi encontrado. | — | — |
| `grav_mioc` | `GRAV_MIOC` | texto | Dengue grave (Miocardite). Informar qual sinal de gravidade foi encontrado. | — | — |
| `grav_consc` | `GRAV_CONSC` | texto | Dengue grave (Alteração da consciência). Informar qual sinal de gravidade foi encontrado. | — | — |
| `grav_orgao` | `GRAV_ORGAO` | texto | Dengue grave (Outros órgãos). Informar qual sinal de gravidade foi encontrado. | — | — |
| `data_grav` | `DT_GRAV` | data | Dengue grave Data de início dos sintomas. Informar data de início dos sinais de alarme. Considerar a data do primeiro sinal de alarme manifestado. | — | — |
| `mani_hemor` | `MANI_HEMOR` | texto | Manifestação clínica registrada na ficha de Dengue (`MANI_HEMOR`); o dicionário consultado não define o campo isoladamente. | — | — |
| `laco_n` | `LACO_N` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `plasmatico` | `PLASMATICO` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `evidencia` | `EVIDENCIA` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `complica` | `COMPLICA` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `tipo_sistema` | `TP_SISTEMA` | texto | Sistema de origem do registro (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `codigo_duplicidade` | `NDUPLIC_N` | texto | Não Listar/ Não Contar. 0 ou branco – Não identificado 1 – Não é duplicidade (não listar) 2 – Duplicidade (não contar). | — | — |
| `data_digitacao` | `DT_DIGITA` | data | Data de digitação. Data de Digitação da primeira inclusão da notificação no sistema. | — | — |
| `codigo_flxret` | `CS_FLXRET` | texto | Fluxo de retorno. Identifica se o registro está habilitado ou foi enviado pelo fluxo de retorno para o município de residência. | — | — |
| `flxrecebi` | `FLXRECEBI` | texto | Recebida por fluxo de retorno (campo interno). Colocar a estrutura do nº atribuído pelo sistema. | — | — |
| `migrado_w` | `MIGRADO_W` | texto | Identifica migração (campo interno). Identifica se o registro é oriundo da rotina de migração da base Windows. | — | — |
| `sigla_uf_arquivo` | `sigla_uf_arquivo` | texto | UF do arquivo de origem no FTP (sigla em minúsculas, ou br para arquivos nacionais), gravada pelo conversor. | — | — |

## No lake

- **Dataset no lake:** `datasus/sinan-deng`, particionado por `ano` (diretórios `chave=valor`). A UF do arquivo de origem vai na coluna `sigla_uf_arquivo` (as linhas do período saem ordenadas por ela) e o nome do arquivo bruto, na coluna `_origem`; os arquivos de uma mesma partição compartilham um Parquet.
- **Chave:** sem chave natural declarada. Nenhuma combinação de colunas foi conferida como única nas amostras; para tirar duplicatas, defina a chave por consulta (ver Cuidados de uso).
- **Tipos nas amostras** (número de colunas): data: 5, inteiro: 3, texto: 188.
- **Transformações do conversor** (`datasus-fetcher` 0.19.0, `wrangle_datasus` e `LakeConverter`): nomes de coluna em minúsculas; textos aparados (espaços das pontas saem); valores de preenchimento (texto vazio, `NA`, `null`, `None` e códigos como `999999` e `00000000`, conforme a lista `SENTINEL_NULLS` do pacote) viram nulo; colunas de código (CID, CNES, município, procedimento, CEP, número de AIH e semelhantes) ficam como texto, preservando zeros à esquerda; colunas de data no formato `AAAAMMDD` viram data (valores inválidos interrompem a conversão em vez de virarem nulo); valores monetários com casas decimais ficam como decimal exato; registros marcados como excluídos no DBF são descartados; arquivos DBC sem nenhuma linha passam pela mesma limpeza dos demais (desde a 0.25.2; até a 0.25.1 saíam sem a limpeza).
- **Colunas renomeadas por colidir com partição** (SINAN): `UF` vira `uf_hospital`; no dengue, `ANO` vira `ano_dengue_anterior`.
- **Esquema de referência:** `sinan-deng.schema.json`, gerado por conversão local de amostras. Tipos listados com mais de um valor variam entre partições.

## Cuidados de uso

<!-- gerado:epocas -->
- **Rótulo por época:** nestas colunas o código muda de sentido com o tempo, e a tabela de cada período está em [`dominio-epocas`](dominio-epocas.md). Fora dos períodos abaixo a linha fica sem rótulo, de propósito.
  - `codigo_pais_residencia`: de 2007 em diante (`dominio-sinan/paisnet`). Sem rótulo no dado em 2000 a 2006.
<!-- /gerado:epocas -->
- **Autóctone (`codigo_autoctone`) sem rótulo:** "Não" comparáveis: 251.877, 32,5% com infecção na residência; "Sim" ou "Não" com municípios diferentes: 536.523, 31,7% deles "Não". O `rotular` só liga a coluna com as três condições: no máximo 30% dos "Não" comparáveis (municípios de residência e de infecção preenchidos) com infecção na residência; pelo menos 90% de "Não" quando os municípios diferem; e 100 ou mais "Não" comparáveis. Os códigos seguem no dado. Para decidir autoctonia, compare `codigo_municipio_infeccao` com `codigo_municipio_residencia`.
- os arquivos do FTP são consolidações nacionais anuais `BR` (`:n_files` pequeno, ~27), a última série de cada ciclo ainda pode estar em `PRELIM` e sujeita a revisão; a ficha unificada Dengue/Chikungunya (desde 2016) exige filtrar por `ID_AGRAVO`/`CLASSI_FIN` para recortar apenas dengue; `CLASSI_FIN` teve categorias históricas distintas (1 - Dengue clássico, 2 - Dengue com complicações, 3 - FHD, 4 - SCD) antes de 2010, o que exige mapeamentos diferentes por período; a idade em `NU_IDADE_N` requer decomposição do primeiro dígito (unidade) antes de comparações; e duplicidades de notificação devem ser verificadas por `NU_NOTIFIC` + município + paciente antes de cálculo de incidência. (texto da versão anterior desta página; não reconferido nesta revisão.)
- **Colunas que não existem em todo o período:** 162 colunas aparecem só em parte das amostras (a coluna `Período` do dicionário dá o intervalo amostrado); consultas sobre vários períodos devem tolerar colunas ausentes (ex.: `pl.scan_parquet(..., missing_columns="insert")` ou `diagonal_relaxed`). Evidência: conversão local de amostras em 2026-11-16, `datasus-fetcher` 0.19.0.
- **Dado pessoal:** as colunas listadas em `dados_pessoais` no cabeçalho são o inventário por nome de coluna; atributos demográficos e territoriais (sexo, raça/cor, idade, município de residência) não entram na lista, mas combinados podem identificar uma pessoa.

## Exemplos

### Consulta sobre o lake (polars)

Quantas fichas foram notificadas por ano e UF de notificação?

```python
from pathlib import Path

import polars as pl

arquivos = sorted(Path("lake/datasus/sinan-deng").glob("**/*.parquet"))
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
datasus-fetcher list sinan-deng

# baixa um recorte, com a documentação oficial e as tabelas auxiliares (`--dry-run` só lista)
datasus-fetcher sync sinan-deng -o ./data --start 2020 --end 2024 --regions br --docs --aux

# converte o que foi baixado para o lake (Parquet particionado)
datasus-fetcher convert -i ./data -o ./lake --dataset sinan-deng
```

## Referências

- **Servidor FTP do DATASUS**: `ftp://ftp.datasus.gov.br/dissemin/publicos/SINAN/DADOS/FINAIS` e `.../SINAN/DADOS/PRELIM`
- **Portal de Transferência de Arquivos do DATASUS**: https://datasus.saude.gov.br/transferencia-de-arquivos/
- **TabNet DATASUS**: https://datasus.saude.gov.br/informacoes-de-saude-tabnet/
- **Portal SINAN — Dengue/Chikungunya (fichas, dicionários e preenchimento)**: https://portalsinan.saude.gov.br/sinan-dengue-chikungunya e https://portalsinan.saude.gov.br/images/documentos/Agravos/Dengue/DIC_DADOS_ONLINE.pdf
- **Portaria GM/MS nº 204/2016** (consolidação da notificação compulsória do SUS) e Portaria GM/MS nº 10.175/2026 (atualização da Lista Nacional)
- **PCDaS/Fiocruz — SINAN**: https://pcdas.icict.fiocruz.br/conteudo/tecnico/sinan
- **Guia de Vigilância em Saúde (SVSA/MS, Ed. atual)** — capítulos de dengue e de arboviroses
