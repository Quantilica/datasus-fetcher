---
dataset:
  id: sinan-mala
  fonte: datasus
  titulo: Malária
  resumo: 'Malária do DATASUS: uma ficha de notificação/investigação de malária.'
  orgao: Ministério da Saúde — Secretaria de Vigilância em Saúde e Ambiente (SVSA),
    GT-SINAN
  pagina_oficial: ftp://ftp.datasus.gov.br/dissemin/publicos/SINAN/
  licenca: 'Sem licença declarada; dados públicos pela Lei 12.527/2011 (LAI) e Decreto
    8.777/2016 (declaração do próprio fetcher, `FetcherInfo.licenca`); os informes
    técnicos do DATASUS citam o art. 8º da LAI (transparência ativa): https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2011/lei/l12527.htm'
  periodicidade: anual (um arquivo por UF ou nacional, por ano)
  cobertura:
    inicio: '2004'
    fim: em-curso
  unidade: uma ficha de notificação/investigação de malária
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
    colunas: 106
  unidades_de_medida: null
  dados_pessoais:
  - coluna: ano_nasc
    categoria: ano de nascimento
  eras: []
  revisado_em: '2026-11-16'
  versao_fetcher: 0.19.0
---

# Malária (`sinan-mala`)

## Resumo

O `sinan-mala` contém os microdados das notificações e investigações de casos de Malária (CID-10 B50-B54) registrados no Sistema de Informação de Agravos de Notificação (SINAN). Cada registro representa a ficha individual de notificação/investigação de um caso suspeito ou confirmado de malária digitado no SINAN Net/Sinan Online. Importante: a base SINAN cobre primordialmente a malária extra-amazônica, pois os casos das unidades federadas da Amazônia Legal são registrados no SIVEP-Malária — o SINAN observa o padrão de vigilância fora dessa região.

## Ficha técnica

<!-- gerado:ficha -->

## Origem e coleta

- **Arquivos preliminares:** Sim (diretório `PRELIM`)
- **Documentação oficial no FTP:** `/dissemin/publicos/SINAN/DOCS`
- **Tabelas auxiliares no FTP:** `/dissemin/publicos/SINAN/AUXILIAR`

### Diretórios e Padrões de Arquivos (`meta.py`)

| Diretório FTP (`dir`) | Prefixo (`filename_prefix`) | Padrão (`filename_pattern`) | Extensão | Preliminar |
|---|---|---|---|---|
| `/dissemin/publicos/SINAN/DADOS/FINAIS` | `MALA` | UF + AA (2 dígitos; na prática consolidações `BR` anuais) | `dbc` | Não |
| `/dissemin/publicos/SINAN/DADOS/PRELIM` | `MALA` | UF + AA (2 dígitos) | `dbc` | Sim |

### Nomenclatura e Armazenamento Local

- **No servidor FTP (`ftp.datasus.gov.br`)**: exemplo real `MALABR04.dbc` — prefixo `MALA`, `BR` (consolidação nacional) e `04` (ano 2004, primeiro ano da série do SINAN no FTP); a série de arquivos finais vai até `MALABR23.dbc` (2023), com os anos recentes em `PRELIM` (ex.: `MALABR26.dbc`).
- **No armazenamento local do `datasus-fetcher`**: `data/sinan-mala/<AAAA>/sinan-mala_<AAAA>-<uf>@<AAAAMMDD>.dbc`, por exemplo `data/sinan-mala/2024/sinan-mala_2024-br@20261016.dbc` (o sufixo `@AAAAMMDD` é a data do arquivo no FTP; arquivos preliminares levam `-preliminar` no nome do dataset).
- **Documentação e Tabelas Auxiliares associadas**: em `SINAN/DOCS`: `Docs_TAB_SINAN.zip` e os PDFs de acesso/descompactação/tabulação (`POP_I`, `POP_II`, `POP_III`); em `SINAN/AUXILIAR`: `TAB_SINANNET.zip`, `TAB_SINANONLINE.zip` e `POPT_Estimativa_TCU_2019_Sinan.zip`.

## Conteúdo

A malária é uma doença parasitária causada por plasmódios (*Plasmodium falciparum*, *P. vivax*, *P. malariae* e, mais recentemente, *P. knowlesi*), transmitida pela picada do mosquito *Anopheles* e considerada doença prioritária do cenário de eliminação nacional. A vigilância é híbrida: a Portaria SVS/MS nº 104/2011 (hoje consubstanciada na Portaria de Consolidação GM/MS nº 204/2016) determinou que os casos de malária na Região da Amazônia Legal (Acre, Amapá, Amazonas, Maranhão, Mato Grosso, Pará, Rondônia, Roraima e Tocantins) sejam registrados no **SIVEP-Malária**, enquanto a malária **extra-amazônica** deve ser notificada no **SINAN**. O FTP do DATASUS, no entanto, divulga a consolidação nacional `BR` da base SINAN, que concentra sobretudo a malária registrada fora da Amazônia Legal, além de remanescentes de notificação polinomiais da série histórica.

O evento gerador neste dataset é a **Ficha de Notificação/Investigação de Malária do SINAN** (ficha `Malaria_v5`). A unidade de análise é o caso suspeito/confirmado notificado individualmente, com confirmação por exame do tipo de plasmódio (gota espessa/lâmina delgada ou teste rápido TDR) registrada na investigação. A notificação é compulsória em todo o território nacional mediante confirmação, com o caso classificado por espécie infectante.

Aplicações analíticas: coeficiente parasitário anual (casos confirmados por 10 mil habitantes) especialmente em territórios extra-amazônicos, distribuição por espécie infectante, vigilância de casos importados/viajantes e de reintroduções em áreas de fronteira, letalidade da *P. falciparum*, e análises de integração com a base do SIVEP-Malária.

### Cobertura observada

- Índice do FTP (2026-10): 23 arquivos, de 2004 a 2026, 1 UF(s) com arquivos, última atualização em 2026-08-31.
- Conversão local de amostras (5 arquivo(s) Parquet, de 2004 a 2026), feita em 2026-11-16 com o `datasus-fetcher` 0.19.0: serve de base ao esquema de referência. Períodos fora das amostras podem ter colunas que não aparecem aqui.

### Variáveis de uso mais frequente (resumo da versão anterior desta página)

| Coluna (DBF) | Tipo / Formato | Descrição |
|---|---|---|
| `TP_NOT` | String / Inteiro | Tipo de notificação (2 - Individual) |
| `ID_AGRAVO` | String | Agravo notificado (Malária — CID-10 B50-B54) |
| `DT_NOTIF` | Data (`AAAAMMDD`) | Data da notificação (campo-chave) |
| `SEM_NOT` | Inteiro (`AAAASS`) | Semana epidemiológica da notificação |
| `NU_ANO` | Inteiro | Ano de notificação |
| `SG_UF_NOT` | String (2) | UF do município de notificação |
| `ID_MUNICIP` | String (6/7) | Código IBGE do município de notificação |
| `ID_UNIDADE` | String (7) | CNES da unidade notificadora |
| `DT_SIN_PRI` | Data (`AAAAMMDD`) | Data de início dos sintomas (8-30 dias antes do exame) |
| `SEM_PRI` | Inteiro (`AAAASS`) | Semana epidemiológica de início dos sintomas |
| `CS_SEXO` | String (1) | Sexo (M/F/I) |
| `NU_IDADE_N` | Inteiro composto | Idade com dígito de unidade na primeira posição |
| `CS_RACA` | Inteiro | Raça/cor (1-Branca, 2-Preta, 3-Amarela, 4-Parda, 5-Indígena, 9-Ignorado) |
| `ID_OCUPA_C` | String (6) | Ocupação do paciente, código CBO (relevante para exposição ocupacional em áreas florestais e rurais) |
| `ID_MN_RESI` | String (6/7) | Município de residência (IBGE) |
| `DT_INVEST` | Data (`AAAAMMDD`) | Data da investigação do caso |
| `CLASSI_FIN` | Inteiro | Classificação final: 1 - Confirmado (quando o resultado do exame ≠ negativo), 2 - Descartado (exame negativo), 8 - Inconclusivo |
| `CRITERIO` | Inteiro | Critério de confirmação (1 - Laboratorial) |
| `EVOLUCAO` | Inteiro | Evolução (1 - Cura, 2 - Abandono, 3 - Óbito pelo agravo, 4 - Óbito por outras causas, 9 - Ignorado) |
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
| `codigo_uf_residencia` | `SG_UF` | texto | UF. Sigla da Unidade Federada de residência do paciente por ocasião da notificação. A sigla é uma variável que está associada ao código na tabela. | — | — |
| `codigo_pais_residencia` | `ID_PAIS` | texto | País (se residente fora do Brasil). | — | — |
| `id_dg_not` | `ID_DG_NOT` | texto | Código (tipo, identificação ou classificação) registrado na ficha de Malária (`ID_DG_NOT`); o dicionário consultado não define o campo isoladamente. | — | — |
| `id_ev_not` | `ID_EV_NOT` | texto | Código (tipo, identificação ou classificação) registrado na ficha de Malária (`ID_EV_NOT`); o dicionário consultado não define o campo isoladamente. | — | — |
| `data_investigacao_anterior` | `ANT_DT_INV` | data | Data da investigação. | — | — |
| `ocupacao` | `OCUPACAO` | texto | Ocupação do paciente (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `transfu` | `TRANSFU` | texto | Antecedente de transfusão (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `dttransfu` | `DTTRANSFU` | texto | Data da transfusão (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `utransfu` | `UTRANSFU` | texto | UF da transfusão (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `uftransfu` | `UFTRANSFU` | texto | UF da transfusão (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `ptransfu` | `PTRANSFU` | texto | País da transfusão (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `mtransfu` | `MTRANSFU` | texto | Município da transfusão (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `pusuario` | `PUSUARIO` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `pmalaria` | `PMALARIA` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `amalaria` | `AMALARIA` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `assintom` | `ASSINTOM` | texto | Paciente assintomático (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `febre` | `FEBRE` | texto | Sinais e sintomas FEBRE PERSISTENTE. | — | — |
| `calafrio` | `CALAFRIO` | texto | Sintoma: calafrio (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `sudorese` | `SUDORESE` | texto | Sintoma: sudorese (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `cli_outro` | `CLI_OUTRO` | texto | Manifestação clínica registrada na ficha de Malária (`CLI_OUTRO`); o dicionário consultado não define o campo isoladamente. | — | — |
| `codigo_outro` | `CD_OUTRO` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `gestante` | `GESTANTE` | texto | Indica se a paciente está gestante (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `hospital` | `HOSPITAL` | texto | Nome Do Hospital. VARCHAR (8). | — | — |
| `dinterna` | `DINTERNA` | texto | Data de internação (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `ufinterna` | `UFINTERNA` | texto | UF da internação (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `minterna` | `MINTERNA` | texto | Município da internação (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `dexame` | `DEXAME` | texto | Data do exame. Data em que foi realizado o exame. Permite avaliar se o exame está sendo realizado no prazo previsto. | — | — |
| `pmm` | `PMM` | texto | Parasitos por mm³. Densidade parasitária por plasmódio em mm3. Permite avaliar o nível de gravidade da doença e atraso no tratamento. | — | — |
| `pcruz` | `PCRUZ` | texto | Parasitemia em cruzes. Densidade parasitária por plasmódio em cruzes. Permite avaliar o nível de gravidade da doença e atraso no tratamento. | — | — |
| `result` | `RESULT` | texto | Resultado do exame. Resultado do exame identificando as espécies e formas parasitárias. Orienta o tratamento e permite a avaliação das espécies parasitárias existentes. | — | — |
| `cloroq` | `CLOROQ` | texto | Tratamento com cloroquina (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `primaq` | `PRIMAQ` | texto | Tratamento com primaquina (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `tetrac` | `TETRAC` | texto | Tratamento com tetraciclina (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `mefloq` | `MEFLOQ` | texto | Tratamento com mefloquina (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `artesu` | `ARTESU` | texto | Tratamento com artesunato (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `quinino` | `QUININO` | texto | Tratamento com quinina (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `artem` | `ARTEM` | texto | Tratamento com arteméter (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `clind` | `CLIND` | texto | Tratamento com clindamicina (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `cloroqi` | `CLOROQI` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `quininoi` | `QUININOI` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `artei` | `ARTEI` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `artemi` | `ARTEMI` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `clindi` | `CLINDI` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `doxoci` | `DOXOCI` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `soutros` | `SOUTROS` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `dtrata` | `DTRATA` | texto | Data do inicio do tratamento. Data em que iniciou o tratamento. Permite avaliar se o tratamento está sendo realizado imediatamente após o diagnóstico. | — | — |
| `con_classi` | `CON_CLASSI` | texto | Classificação da forma clínica. | — | — |
| `con_confir` | `CON_CONFIR` | texto | Dado de conclusão do caso na ficha de Malária (`CON_CONFIR`): classificação, critério de confirmação, local provável de infecção ou evolução. | — | — |
| `con_inf_mu` | `CON_INF_MU` | texto | Dado de conclusão do caso na ficha de Malária (`CON_INF_MU`): classificação, critério de confirmação, local provável de infecção ou evolução. | — | — |
| `con_inf_uf` | `CON_INF_UF` | texto | Dado de conclusão do caso na ficha de Malária (`CON_INF_UF`): classificação, critério de confirmação, local provável de infecção ou evolução. | — | — |
| `con_inf_pa` | `CON_INF_PA` | texto | Dado de conclusão do caso na ficha de Malária (`CON_INF_PA`): classificação, critério de confirmação, local provável de infecção ou evolução. | — | — |
| `con_doenca` | `CON_DOENCA` | texto | Dado de conclusão do caso na ficha de Malária (`CON_DOENCA`): classificação, critério de confirmação, local provável de infecção ou evolução. | — | — |
| `con_evoluc` | `CON_EVOLUC` | texto | Dado de conclusão do caso na ficha de Malária (`CON_EVOLUC`): classificação, critério de confirmação, local provável de infecção ou evolução. | — | — |
| `data_obito_conclusao` | `CON_DT_OBI` | data | Dado de conclusão do caso na ficha de Malária (`CON_DT_OBI`): classificação, critério de confirmação, local provável de infecção ou evolução. | — | — |
| `data_encerramento_conclusao` | `CON_DT_ENC` | data | Dado de conclusão do caso na ficha de Malária (`CON_DT_ENC`): classificação, critério de confirmação, local provável de infecção ou evolução. | — | — |
| `in_vincula` | `IN_VINCULA` | texto | Vinculação. 0 ou branco – Não Vinculado 1 – Vinculado. | — | — |
| `nduplic` | `NDUPLIC` | texto | Indicador de duplicidade do registro (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `tipo_notificacao` | `TP_NOT` | texto | Tipo de Notificação. Identifica o tipo da notificação. | — | — |
| `codigo_agravo` | `ID_AGRAVO` | texto | Agravo. Tabela de agravos do sistema com códigos (classificação internacional de doenças –CID 10) e nomes dos agravos classificados como notificação compulsória ( nacional, estadual ou municipal) e as síndromes ( febre hemorragia aguda;respiratória aguda; diarréia aguda; sanguinolenta;. | — | — |
| `ano_nascimento` | `ANO_NASC` | inteiro | Ano de nascimento do paciente (campo do SINAN-Windows) (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `codigo_idade` | `NU_IDADE_N` | texto | Idade. A composição da variável obedece o seguinte critério: 1o. | — | — |
| `idade_unidade` | `IDADE_UNIDADE` | texto | Unidade da idade (`minutos`, `horas`, `dias`, `meses` ou `anos`), derivada de `NU_IDADE_N` (ou `NU_IDADE`, nos arquivos antigos); nula se a idade é ignorada ou impossível. | — | — |
| `idade_quantidade` | `IDADE_QUANTIDADE` | inteiro | Quantidade da idade na unidade de `idade_unidade`, derivada de `NU_IDADE_N` (ou `NU_IDADE`, nos arquivos antigos); com o prefixo de 100 anos ou mais já vem somada (unidade `anos`). Nula se a idade é ignorada ou impossível. | — | — |
| `idade_anos` | `IDADE_ANOS` | inteiro | Anos completos, derivados de `NU_IDADE_N` (ou `NU_IDADE`, nos arquivos antigos): a quantidade quando a unidade é `anos`, 0 para unidades menores. Nulo se a idade é ignorada ou impossível. | anos | — |
| `codigo_gestante` | `CS_GESTANT` | texto | Gestante. Gestante 1. 1º Trimestre 2. 2º Trimestre 3. 3º Trimestre 4. Idade gestacional ignorada 5. Não 6. Não se aplica 9. Ignorado. | — | — |
| `codigo_escolaridade` | `CS_ESCOL_N` | texto | Escolaridade. 43 Analfabeto 1. 1ª a 4ª série incompleta do EF 2. 4ª série completa do EF ( antigo 1° grau) 3. 5ª à 8ª série incompleta do EF (antigo ginásio ou 1° grau) 4. Ensino fundamental completo (antigo ginásio ou 1° grau) 5. Ensino médio incompleto (antigo colegial ou 2° grau) 6. Ensino médio completo (antigo colegial ou 2° grau) 7. Educação superior incompleta 8. Educação superior completa 9. Ignorado 10. N... | — | — |
| `codigo_regional_residencia` | `ID_RG_RESI` | texto | (campo interno). Regional de saúde onde está localizado o município de residência do paciente por ocasião da notificação. | — | — |
| `data_investigacao` | `DT_INVEST` | data | Data da investigação. Informe a data do início da investigação. | — | — |
| `codigo_ocupacao` | `ID_OCUPA_N` | texto | Ocupação/ Ramo de Atividade Econômica. Informar a atividade exercida pelo paciente no setor formal, informal ou autônomo ou sua última atividade exercida quando paciente for desempregado. O ramo de atividade econômica do paciente refere-se as atividades econômicas. | — | — |
| `codigo_classificacao_final` | `CLASSI_FIN` | texto | Classificação final. | — | — |
| `at_ativida` | `AT_ATIVIDA` | texto | Principal atividade nos últimos 15 dias. e. | — | — |
| `at_lamina` | `AT_LAMINA` | texto | Tipo de lâmina. Identificar se é um caso novo (BA/BP) ou uma recaída/recrudescência (LVC). | — | — |
| `at_sintoma` | `AT_SINTOMA` | texto | Sintomas. Identificar se o paciente está com ou sem sintomas característicos da malária. Permite avaliar a existência de assintomáticos interferindo na transmissão da doença. | — | — |
| `codigo_autoctone` | `TPAUTOCTO` | texto | O caso é Autóctone de residência?. | — | — |
| `codigo_uf_infeccao` | `COUFINF` | texto | UF (provável da fonte de infecção). | — | — |
| `codigo_pais_infeccao` | `COPAISINF` | texto | País (provável da fonte de infecção). País onde o paciente foi provavelmente infectado. | — | — |
| `codigo_municipio_infeccao` | `COMUNINF` | texto | Município (provável da fonte de infecção). | — | — |
| `loc_inf` | `LOC_INF` | texto | Localidade provável de infecção. | — | — |
| `tra_esquem` | `TRA_ESQUEM` | texto | Esquema de tratamento utilizado. | — | — |
| `dstraesque` | `DSTRAESQUE` | texto | Esquema de tratamento utilizado - Outro. ento_outro. | — | — |
| `numero_lote_i` | `NU_LOTE_I` | texto | Transferência vertical da investigação. Descrever aqui a estrutura da composição do número do lote. | — | — |
| `data_encerramento` | `DT_ENCERRA` | data | Data de Encerramento. Data do encerramento da investigação. | — | — |
| `data_digitacao` | `DT_DIGITA` | data | Data de digitação. Data de Digitação da primeira inclusão da notificação no sistema. | — | — |
| `data_transferencia_unidade` | `DT_TRANSUS` | data | Data de transferência da unidade de saúde. Data de Transferência do registro da Unidade de Saúde para do nível superior do sistema. | — | — |
| `data_transferencia_distrito_municipal` | `DT_TRANSDM` | data | Data de transferência do distrito municipal. Data de Transferência do registro do Distrito Municipal para do nível superior do sistema. | — | — |
| `data_transferencia_secretaria_municipal` | `DT_TRANSSM` | data | Data de transferência da secretaria municipal de saúde. Data de Transferência do registro da secretaria municipal para do nível superior do sistema. | — | — |
| `data_transferencia_regional_municipal` | `DT_TRANSRM` | data | Data de transferência da regional municipal. Data de Transferência do registro da Regional Municipal para do nível superior do sistema. | — | — |
| `data_transferencia_regional_saude` | `DT_TRANSRS` | data | Data de transferência da regional de saúde. Data de Transferência do registro da Regional de Saúde para do nível superior do sistema. | — | — |
| `data_transferencia_secretaria_estadual` | `DT_TRANSSE` | data | Data de transferência da secretaria estadual de saúde. Data de Transferência do registro da Secretaria Estadual para do nível superior do sistema. | — | — |
| `numero_lote_vertical` | `NU_LOTE_V` | texto | Número do lote vertical. Descrever aqui a estrutura da composição do número do lote. | — | — |
| `numero_lote_horizontal` | `NU_LOTE_H` | texto | Número do lote horizontal. | — | — |
| `sigla_uf_arquivo` | `sigla_uf_arquivo` | texto | UF do arquivo de origem no FTP (sigla em minúsculas, ou br para arquivos nacionais), gravada pelo conversor. | — | — |

## No lake

- **Dataset no lake:** `datasus/sinan-mala`, particionado por `ano` (diretórios `chave=valor`). A UF do arquivo de origem vai na coluna `sigla_uf_arquivo` (as linhas do período saem ordenadas por ela) e o nome do arquivo bruto, na coluna `_origem`; os arquivos de uma mesma partição compartilham um Parquet.
- **Chave:** sem chave natural declarada. Nenhuma combinação de colunas foi conferida como única nas amostras; para tirar duplicatas, defina a chave por consulta (ver Cuidados de uso).
- **Tipos nas amostras** (número de colunas): data: 4, inteiro: 2, texto: 97.
- **Transformações do conversor** (`datasus-fetcher` 0.19.0, `wrangle_datasus` e `LakeConverter`): nomes de coluna em minúsculas; textos aparados (espaços das pontas saem); valores de preenchimento (texto vazio, `NA`, `null`, `None` e códigos como `999999` e `00000000`, conforme a lista `SENTINEL_NULLS` do pacote) viram nulo; colunas de código (CID, CNES, município, procedimento, CEP, número de AIH e semelhantes) ficam como texto, preservando zeros à esquerda; colunas de data no formato `AAAAMMDD` viram data (valores inválidos interrompem a conversão em vez de virarem nulo); valores monetários com casas decimais ficam como decimal exato; registros marcados como excluídos no DBF são descartados; arquivos DBC sem nenhuma linha passam pela mesma limpeza dos demais (desde a 0.25.2; até a 0.25.1 saíam sem a limpeza).
- **Colunas renomeadas por colidir com partição** (SINAN): `UF` vira `uf_hospital`.
- **Esquema de referência:** `sinan-mala.schema.json`, gerado por conversão local de amostras. Tipos listados com mais de um valor variam entre partições.

## Cuidados de uso

<!-- gerado:epocas -->
- **Rótulo por época:** nestas colunas o código muda de sentido com o tempo, e a tabela de cada período está em [`dominio-epocas`](dominio-epocas.md). Fora dos períodos abaixo a linha fica sem rótulo, de propósito.
  - `codigo_pais_residencia`: de 2007 em diante (`dominio-sinan/paisnet`). Sem rótulo no dado em 2004 a 2006.
<!-- /gerado:epocas -->
- **Autóctone (`codigo_autoctone`):** rotulado. "Não" comparáveis: 8.975, 4,9% com infecção na residência; "Sim" ou "Não" com municípios diferentes: 8.585, 99,4% deles "Não". Os "Não" com infecção na residência contradizem o rótulo. Para decidir autoctonia, compare `codigo_municipio_infeccao` com `codigo_municipio_residencia`.
- como os registros estão em arquivos consolidados `BR` anuais, o volume é pequeno (23 arquivos, ~2,9 MB), pois a malária da Amazônia Legal está majoritariamente registrada no SIVEP-Malária em vez do SINAN — a base SINAN subestima a carga total nacional de malária, devendo ser combinada com o SIVEP para séries completas; os arquivos dos anos recentes em `PRELIM` ainda são sujeitos a revisão. (texto da versão anterior desta página; não reconferido nesta revisão.)
- **Tipo que varia entre períodos:** `pmm` aparecem com mais de um tipo nas amostras (por exemplo, inteiro em alguns períodos e texto em outros); leia a coluna `Tipo` do dicionário e converta explicitamente antes de empilhar períodos. Evidência: conversão local de amostras em 2026-11-16, `datasus-fetcher` 0.19.0.
- **Colunas que não existem em todo o período:** 83 colunas aparecem só em parte das amostras (a coluna `Período` do dicionário dá o intervalo amostrado); consultas sobre vários períodos devem tolerar colunas ausentes (ex.: `pl.scan_parquet(..., missing_columns="insert")` ou `diagonal_relaxed`). Evidência: conversão local de amostras em 2026-11-16, `datasus-fetcher` 0.19.0.
- **Dado pessoal:** as colunas listadas em `dados_pessoais` no cabeçalho são o inventário por nome de coluna; atributos demográficos e territoriais (sexo, raça/cor, idade, município de residência) não entram na lista, mas combinados podem identificar uma pessoa.

## Exemplos

### Consulta sobre o lake (polars)

Quantas fichas foram notificadas por ano e UF de notificação?

```python
from pathlib import Path

import polars as pl

arquivos = sorted(Path("lake/datasus/sinan-mala").glob("**/*.parquet"))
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
datasus-fetcher list sinan-mala

# baixa um recorte, com a documentação oficial e as tabelas auxiliares (`--dry-run` só lista)
datasus-fetcher sync sinan-mala -o ./data --start 2020 --end 2024 --regions br --docs --aux

# converte o que foi baixado para o lake (Parquet particionado)
datasus-fetcher convert -i ./data -o ./lake --dataset sinan-mala
```

## Referências

- **Servidor FTP do DATASUS**: `ftp://ftp.datasus.gov.br/dissemin/publicos/SINAN/DADOS/FINAIS` e `.../SINAN/DADOS/PRELIM`
- **Portal de Transferência de Arquivos do DATASUS**: https://datasus.saude.gov.br/transferencia-de-arquivos/
- **TabNet DATASUS**: https://datasus.saude.gov.br/informacoes-de-saude-tabnet/
- **Portal SINAN — Malária (ficha/procedimentos)**: https://portalsinan.saude.gov.br/malaria
- **Ficha de Investigação Malária SINAN NET**: http://portalsinan.saude.gov.br/images/documentos/Agravos/Malaria/Malaria_v5.pdf
- **SIVEP-Malária (Amazônia Legal)**: https://www.gov.br/saude/pt-br/assuntos/saude-de-a-a-z/m/sivep-malaria
- **Portaria SVS/MS nº 104/2011** e **Portaria GM/MS nº 204/2016** (notificação compulsória)
- **PCDaS/Fiocruz — SINAN**: https://pcdas.icict.fiocruz.br/conteudo/tecnico/sinan
