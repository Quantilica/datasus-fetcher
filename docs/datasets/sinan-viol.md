---
dataset:
  id: sinan-viol
  fonte: datasus
  titulo: Violência doméstica, sexual e/ou outras violências
  resumo: 'Violência doméstica, sexual e/ou outras violências do DATASUS: uma ficha
    de notificação/investigação de violência doméstica, sexual e/ou outras violências.'
  orgao: Ministério da Saúde — Secretaria de Vigilância em Saúde e Ambiente (SVSA),
    GT-SINAN
  pagina_oficial: ftp://ftp.datasus.gov.br/dissemin/publicos/SINAN/
  licenca: 'Sem licença declarada; dados públicos pela Lei 12.527/2011 (LAI) e Decreto
    8.777/2016 (declaração do próprio fetcher, `FetcherInfo.licenca`); os informes
    técnicos do DATASUS citam o art. 8º da LAI (transparência ativa): https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2011/lei/l12527.htm'
  periodicidade: anual (um arquivo por UF ou nacional, por ano)
  cobertura:
    inicio: '2009'
    fim: em-curso
  unidade: uma ficha de notificação/investigação de violência doméstica, sexual e/ou
    outras violências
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
    colunas: 163
  unidades_de_medida: null
  dados_pessoais:
  - coluna: ano_nasc
    categoria: ano de nascimento
  eras: []
  revisado_em: '2026-11-16'
  versao_fetcher: 0.19.0
---

# Violência doméstica, sexual e/ou outras violências (`sinan-viol`)

## Resumo

Notificações de violência interpessoal e autoprovocada (incluindo tentativas de suicídio), de notificação compulsória no SINAN. Cada linha representa uma ficha de notificação/investigação de um caso de violência doméstica, sexual, física, psicológica ou outras formas, atendido em serviços de saúde.

## Ficha técnica

<!-- gerado:ficha -->

## Origem e coleta

- **Arquivos preliminares:** Sim (diretório PRELIM, 2025; Finais até 2024)
- **Documentação oficial no FTP:** `/dissemin/publicos/SINAN/DOCS`
- **Tabelas auxiliares no FTP:** `/dissemin/publicos/SINAN/AUXILIAR`

### Diretórios e Padrões de Arquivos (`meta.py`)

| Diretório FTP (`dir`) | Prefixo (`filename_prefix`) | Padrão (`filename_pattern`) | Extensão | Preliminar |
|---|---|---|---|---|
| `/dissemin/publicos/SINAN/DADOS/FINAIS` | `VIOL` | UF + AA (`uf_year2_pattern`) | `dbc` | Não |
| `/dissemin/publicos/SINAN/DADOS/PRELIM` | `VIOL` | UF + AA (`uf_year2_pattern`) | `dbc` | Sim |

### Nomenclatura e Armazenamento Local

- **No servidor FTP (`ftp.datasus.gov.br`)**: exemplo `VIOLBR24.dbc`, em que `VIOL` é o prefixo do agravo, `BR` indica a base nacional (arquivo único por ano para o Brasil) e `24` é o ano com 2 dígitos (2024). O arquivo preliminar mais recente é `VIOLBR25.dbc`.
- **No armazenamento local do `datasus-fetcher`**: `data/sinan-viol/<AAAA>/sinan-viol_<AAAA>-<uf>@<AAAAMMDD>.dbc`, por exemplo `data/sinan-viol/2024/sinan-viol_2024-br@20261016.dbc` (o sufixo `@AAAAMMDD` é a data do arquivo no FTP; arquivos preliminares levam `-preliminar` no nome do dataset).
- **Documentação e tabelas auxiliares associadas** (grupo `sinan`, compartilhadas por todos os agravos):
  - Documentação (`/SINAN/DOCS`): `Docs_TAB_SINAN.zip` (~65 MB), `POP_I_Acesso_a_Microdados_5.pdf`, `POP_II_Descompactacao_expansao_conversao_3.pdf`, `POP_III_Instalacao_do_tabulador_TabWin_3.pdf`.
  - Tabelas auxiliares (`/SINAN/AUXILIAR`): `TAB_SINANNET.zip` (~44 MB), `TAB_SINANONLINE.zip` (~240 KB), `POPT_Estimativa_TCU_2019_Sinan.zip`.
  - O dicionário desta base (`Violência Interpessoal/Autoprovocada`) é distribuído no Portal SINAN e no VIVA; não há PDF por agravo no FTP.

## Conteúdo

A notificação de violências é compulsória e imediata em todo o território nacional, conforme a Lista Nacional de Notificação Compulsória (Portaria de Consolidação nº 4/2017, Anexo V, atualizada pela Portaria GM/MS nº 217/2023). A vigilância é coordenada pela Secretaria de Vigilância em Saúde e Ambiente (SVSA/MS), em articulação com a área de Vigilância de Violências e Acidentes (VIVA). A notificação de violência contra crianças, adolescentes, mulheres e pessoas idosas decorre de marcos legais como o ECA (Lei nº 8.069/1990), a Lei Maria da Penha (Lei nº 11.340/2006) e o Estatuto da Pessoa Idosa (Lei nº 10.741/2003).

O evento gerador é qualquer caso suspeito ou confirmado de violência interpessoal (doméstica/intrafamiliar, comunitária) ou autoprovocada, incluindo a violência física, psicológica/moral, sexual, tortura, tráfico de seres humanos, violência financeira/econômica, trabalho infantil, intervenção legal e negligência/abandono. O CID-10 utilizado abrange o Capítulo XX (V01–Y98), com destaque para agressões (X85–Y09) e lesões autoprovocadas (X60–X84). A unidade de análise é o caso notificado (um registro por ficha).

O instrumento é a *Ficha de Notificação/Investigação Individual — Violência Interpessoal/Autoprovocada*, que registra dados da pessoa atendida, local de ocorrência, lesões e partes do corpo atingidas, meios de agressão, formas de violência, dados do autor provável da agressão e grau de parentesco. A série no FTP inicia em 2009 (implantação do Sinan Net para violência) e o ano de 2025 está em PRELIM, sujeito a revisão.

Principais usos: dimensionamento e caracterização da violência no país, monitoramento de casos por faixa etária e sexo, vigilância de violência sexual e de violência contra grupos vulneráveis, apoio à rede de proteção e à formulação de políticas públicas de prevenção.

### Cobertura observada

- Índice do FTP (2026-10): 17 arquivos, de 2009 a 2025, 1 UF(s) com arquivos, última atualização em 2026-10-19.
- Conversão local de amostras (4 arquivo(s) Parquet, de 2009 a 2025), feita em 2026-11-16 com o `datasus-fetcher` 0.19.0: serve de base ao esquema de referência. Períodos fora das amostras podem ter colunas que não aparecem aqui.

### Variáveis de uso mais frequente (resumo da versão anterior desta página)

Os nomes de coluna abaixo foram verificados diretamente no cabeçalho do arquivo `VIOLBR09.dbc` (leiaute do SINAN Net; fichas e leiautes podem variar entre anos, por isso a lista reflete esse arquivo). Os arquivos públicos não trazem identificadores individuais como número da notificação (`NU_NOTIFIC`) nem data de nascimento completa. Por padrão, `wrangle_datasus` converte os nomes de coluna para minúsculas.

| Coluna (DBF) | Tipo / Formato | Descrição |
|---|---|---|
| `TP_NOT` | String | Tipo de notificação (registro da ficha de notificação individual). |
| `ID_AGRAVO` | String | Código CID-10 do agravo notificado. |
| `DT_NOTIFIC` | Data (AAAAMMDD) | Data da notificação. |
| `SEM_NOT` | String | Semana epidemiológica da notificação (AAAASS). |
| `NU_ANO` | String | Ano da notificação. |
| `SG_UF_NOT` | String | UF de notificação (código IBGE de 2 dígitos). |
| `ID_MUNICIP` | String | Município de notificação (código IBGE). |
| `DT_OCOR` | Data (AAAAMMDD) | Data da ocorrência da violência. |
| `SEM_PRI` | String | Semana epidemiológica da ocorrência (AAAASS). |
| `ANO_NASC` | String | Ano de nascimento (o arquivo público não traz a data de nascimento completa). |
| `NU_IDADE_N` | Inteiro | Idade no formato `TNNN`: primeiro dígito = unidade (1 hora, 2 dia, 3 mês, 4 ano) e três dígitos = valor. |
| `CS_SEXO` | String | Sexo (M, F, I = ignorado). |
| `CS_RACA` | String | Raça/cor (1 branca, 2 preta, 3 amarela, 4 parda, 5 indígena, 9 ignorado). |
| `CS_ESCOL_N` | String | Escolaridade. |
| `SG_UF` | String | UF de residência (código IBGE de 2 dígitos). |
| `ID_MN_RESI` | String | Município de residência (código IBGE, 6 dígitos). |
| `NDUPLIC` | String | Indicador de duplicidade da ficha. |
| `DT_INVEST` | Data (AAAAMMDD) | Data da investigação. |
| `ID_OCUPA_N` | String | Ocupação do trabalhador (CBO 2002, 6 dígitos). |
| `SIT_CONJUG` | String | Situação conjugal. |
| `DEF_TRANS` | String | Pessoa com deficiência/transtorno (geral). |
| `DEF_FISICA` | String | Deficiência física. |
| `DEF_MENTAL` | String | Deficiência mental. |
| `DEF_VISUAL` | String | Deficiência visual. |
| `DEF_AUDITI` | String | Deficiência auditiva. |
| `TRAN_MENT` | String | Transtorno mental. |
| `TRAN_COMP` | String | Transtorno de comportamento. |
| `SG_UF_OCOR` | String | UF de ocorrência da violência. |
| `ID_MN_OCOR` | String | Município de ocorrência da violência (código IBGE). |
| `HORA_OCOR` | String | Hora da ocorrência. |
| `LOCAL_OCOR` | String | Local de ocorrência (descrição de outros em `LOCAL_ESPE`). |
| `OUT_VEZES` | String | A violência ocorreu outras vezes. |
| `LES_AUTOP` | String | Lesão autoprovocada (distingue violência autoprovocada). |
| `VIOL_FISIC` | String | Violência física. |
| `VIOL_PSICO` | String | Violência psicológica/moral. |
| `VIOL_TORT` | String | Tortura. |
| `VIOL_SEXU` | String | Violência sexual. |
| `VIOL_TRAF` | String | Tráfico de seres humanos. |
| `VIOL_FINAN` | String | Violência financeira/econômica. |
| `VIOL_NEGLI` | String | Negligência/abandono. |
| `VIOL_INFAN` | String | Trabalho infantil. |
| `VIOL_LEGAL` | String | Intervenção legal. |
| `VIOL_OUTR` | String | Outra violência (descrição em `VIOL_ESPEC`). |
| `AG_FORCA` | String | Meio de agressão: força corporal/espancamento. |
| `AG_ENFOR` | String | Meio de agressão: enforcamento. |
| `AG_OBJETO` | String | Meio de agressão: objeto contundente. |
| `AG_CORTE` | String | Meio de agressão: objeto perfurocortante. |
| `AG_QUENTE` | String | Meio de agressão: substância/objeto quente. |
| `AG_ENVEN` | String | Meio de agressão: envenenamento. |
| `AG_FOGO` | String | Meio de agressão: arma de fogo. |
| `AG_AMEACA` | String | Meio de agressão: ameaça. |
| `AG_OUTROS` | String | Outro meio de agressão (descrição em `AG_ESPEC`). |
| `SEX_ASSEDI` | String | Violência sexual: assédio sexual. |
| `SEX_ESTUPR` | String | Violência sexual: estupro. |
| `SEX_PUDOR` | String | Violência sexual: atentado violento ao pudor. |
| `SEX_PORNO` | String | Violência sexual: pornografia infantil. |
| `SEX_EXPLO` | String | Violência sexual: exploração sexual. |
| `SEX_OUTRO` | String | Violência sexual: outra (descrição em `SEX_ESPEC`). |
| `LESAO_NAT` | String | Natureza da lesão. |
| `LESAO_CORP` | String | Parte do corpo atingida. |
| `NUM_ENVOLV` | String | Número de envolvidos. |
| `REL_PAI` | String | Autor: pai. |
| `REL_MAE` | String | Autor: mãe. |
| `REL_PAD` | String | Autor: padrasto. |
| `REL_CONJ` | String | Autor: cônjuge. |
| `REL_EXCON` | String | Autor: ex-cônjuge. |
| `REL_NAMO` | String | Autor: namorado(a). |
| `REL_EXNAM` | String | Autor: ex-namorado(a). |
| `REL_FILHO` | String | Autor: filho(a). |
| `REL_DESCO` | String | Autor: desconhecido. |
| `REL_IRMAO` | String | Autor: irmão(ã). |
| `REL_CONHEC` | String | Autor: amigo/conhecido. |
| `REL_CUIDA` | String | Autor: cuidador(a). |
| `REL_PATRAO` | String | Autor: patrão/chefe. |
| `REL_INST` | String | Autor: pessoa com relação institucional. |
| `REL_POL` | String | Autor: policial/agente da lei. |
| `REL_PROPRI` | String | Autor: próprio. |
| `REL_OUTROS` | String | Autor: outro vínculo (descrição em `REL_ESPEC`). |
| `AUTOR_SEXO` | String | Sexo do provável autor. |
| `AUTOR_ALCO` | String | Suspeita de uso de álcool pelo provável autor. |
| `ENC_SAUDE` | String | Encaminhamento: rede de saúde. |
| `ENC_TUTELA` | String | Encaminhamento: conselho tutelar. |
| `ENC_DEAM` | String | Encaminhamento: delegacia da mulher (DEAM). |
| `ENC_DELEG` | String | Encaminhamento: delegacia. |
| `ENC_MPU` | String | Encaminhamento: Ministério Público. |
| `ENC_CREAS` | String | Encaminhamento: CREAS. |
| `ENC_IML` | String | Encaminhamento: IML. |
| `ENC_OUTR` | String | Encaminhamento: outros (descrição em `ENC_ESPEC`). |
| `REL_TRAB` | String | Violência relacionada ao trabalho. |
| `CIRC_LESAO` | String | Circunstância da lesão (CID-10, causa externa). |
| `CLASSI_FIN` | String | Classificação final do caso. |
| `EVOLUCAO` | String | Evolução do caso. |
| `DT_OBITO` | Data (AAAAMMDD) | Data do óbito, quando aplicável. |
| `REL_MAD` | String | Autor: madrasta. |
| `TPUNINOT` | String | Tipo de unidade notificadora. |
| `ORIENT_SEX` | String | Orientação sexual. |
| `IDENT_GEN` | String | Identidade de gênero. |
| `VIOL_MOTIV` | String | Motivação da violência. |
| `CICL_VID` | String | Ciclo de vida. |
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
| `codigo_agravo` | `ID_AGRAVO` | texto | Agravo. Tabela de agravos do sistema com códigos (classificação internacional de doenças –CID 10) e nomes dos agravos classificados como notificação compulsória ( nacional, estadual ou municipal) e as síndromes ( febre hemorragia aguda;respiratória aguda; diarréia aguda; sanguinolenta; neurológica aguda; insuficiência renal aguda; outras síndromes. | — | — |
| `data_notificacao` | `DT_NOTIFIC` | data | Data da Notificação. Data de preenchimento da ficha de notificação. | — | — |
| `semana_epidemiologica_notificacao` | `SEM_NOT` | texto | Semana epidemiológica da notificação (campo interno). | — | — |
| `ano_notificacao` | `NU_ANO` | inteiro | (campo interno). Ano da notificação. | — | — |
| `codigo_uf_notificacao` | `SG_UF_NOT` | texto | UF de Notificação. Sigla da Unidade Federativa onde está localizada a unidade de saúde (ou outra fonte notificadora) que realizou a notificação. A sigla é uma variável que está associada ao código na tabela. | — | — |
| `codigo_municipio_notificacao` | `ID_MUNICIP` | texto | Município de Notificação. | — | — |
| `data_ocor` | `DT_OCOR` | data | Data da ocorrência da violência. | — | — |
| `semana_epidemiologica_primeiros_sintomas` | `SEM_PRI` | texto | Semana epidemiológica dos primeiros sintomas/ diagnósticos. (campo interno). | — | — |
| `ano_nascimento` | `ANO_NASC` | inteiro | Ano de nascimento do paciente (campo do SINAN-Windows) (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `codigo_idade` | `NU_IDADE_N` | texto | Idade. A composição da variável obedece o seguinte critério: 1o dígito: 1. Hora 2. Dia 3. Mês 4. Ano Ex: 3009 – nove meses, 4018 – dezoito anos. | — | — |
| `idade_unidade` | `IDADE_UNIDADE` | texto | Unidade da idade (`minutos`, `horas`, `dias`, `meses` ou `anos`), derivada de `NU_IDADE_N`; nula se a idade é ignorada ou impossível. | — | — |
| `idade_quantidade` | `IDADE_QUANTIDADE` | inteiro | Quantidade da idade na unidade de `idade_unidade`, derivada de `NU_IDADE_N`; com o prefixo de 100 anos ou mais já vem somada (unidade `anos`). Nula se a idade é ignorada ou impossível. | — | — |
| `idade_anos` | `IDADE_ANOS` | inteiro | Anos completos, derivados de `NU_IDADE_N`: a quantidade quando a unidade é `anos`, 0 para unidades menores. Nulo se a idade é ignorada ou impossível. | anos | — |
| `sexo` | `CS_SEXO` | texto | Sexo. M- Masculino F- Feminino I- Ignorado. | — | — |
| `codigo_gestante` | `CS_GESTANT` | texto | Gestante. Gestante 1. 1º Trimestre 2. 2º Trimestre 3. 3º Trimestre 4. Idade gestacional ignorada 5. Não 6. Não se aplica 9. Ignorado. | — | — |
| `codigo_raca_cor` | `CS_RACA` | texto | Raça/Cor. Considera-se cor ou raça declarada pela pessoa. 1. branca 2. preta 3. amarela (pessoa que se declarou de raça amarela) 4. parda (pessoa que se declarou mulata, cabocla, cafuza, mameluca ou mestiça de preto com pessoa de outra cor ou raça) 5. indígena (pessoa que se declarou indígena ou índia). | — | — |
| `codigo_escolaridade` | `CS_ESCOL_N` | texto | Escolaridade. 43 Analfabeto 1. 1ª a 4ª série incompleta do EF 2. 4ª série completa do EF ( antigo 1° grau) 3. 5ª à 8ª série incompleta do EF (antigo ginásio ou 1° grau) 4. Ensino fundamental completo (antigo ginásio ou 1° grau) 5. Ensino médio incompleto (antigo colegial ou 2° grau) 6. Ensino médio completo (antigo colegial ou 2° grau) 7. Educação superior incompleta 8. Educação superior completa 9. Ignorado 10. N... | — | — |
| `codigo_uf_residencia` | `SG_UF` | texto | UF. Sigla da Unidade Federada de. | — | — |
| `codigo_municipio_residencia` | `ID_MN_RESI` | texto | Município de residência. | — | — |
| `codigo_pais_residencia` | `ID_PAIS` | texto | País (se residente fora do Brasil). a. | — | — |
| `nduplic` | `NDUPLIC` | texto | Indicador de duplicidade do registro (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `data_investigacao` | `DT_INVEST` | data | Data da investigação. data de início da investigação do caso. | — | — |
| `codigo_ocupacao` | `ID_OCUPA_N` | texto | Ocupação. Categorias da tabela (Indicar aqui qual a tabela que é utilizado no Sinan NET). | — | — |
| `sit_conjug` | `SIT_CONJUG` | texto | Situação conjugal. | — | — |
| `def_trans` | `DEF_TRANS` | texto | Possui algum tipo de deficiência/ transtorno. | — | — |
| `def_fisica` | `DEF_FISICA` | texto | Deficiência física. | — | — |
| `def_mental` | `DEF_MENTAL` | texto | Deficiência intelectual. | — | — |
| `def_visual` | `DEF_VISUAL` | texto | Deficiência visual. | — | — |
| `def_auditi` | `DEF_AUDITI` | texto | Deficiência auditiva. | — | — |
| `tran_ment` | `TRAN_MENT` | texto | Transtorno mental. | — | — |
| `tran_comp` | `TRAN_COMP` | texto | Transtorno de. Se o paciente possui algum tipo. | — | — |
| `def_out` | `DEF_OUT` | texto | Outras deficiências/ síndromes. | — | — |
| `def_espec` | `DEF_ESPEC` | texto | Outras deficiências/ síndromes (especificar). Especificar qual o tipo de outras deficiências/síndromes. | — | — |
| `sigla_uf_ocor` | `SG_UF_OCOR` | texto | UF de ocorrência. Sigla da Unidade Federada de ocorrência do evento por ocasião da notificação. | — | — |
| `id_mn_ocor` | `ID_MN_OCOR` | texto | Município de ocorrência. idência. | — | — |
| `texto_hora_ocor` | `HORA_OCOR` | texto | Hora de ocorrência. hora (hh:mm). | — | — |
| `local_ocor` | `LOCAL_OCOR` | texto | Local de ocorrência. | — | — |
| `local_espe` | `LOCAL_ESPE` | texto | Local de ocorrência - Outro (especificar). Ds_outro_tp_loca l_ocorrencia. | — | — |
| `out_vezes` | `OUT_VEZES` | texto | Ocorreu outras vezes?. | — | — |
| `les_autop` | `LES_AUTOP` | texto | A lesão foi autoprovocada?. | — | — |
| `viol_fisic` | `VIOL_FISIC` | texto | Tipo de Violência - Física. a. | — | — |
| `viol_psico` | `VIOL_PSICO` | texto | Tipo de Violência - psicológica/ moral. o_moral. | — | — |
| `viol_tort` | `VIOL_TORT` | texto | Tipo de Violência - Tortura. Informar se ocorreu tortura. | — | — |
| `viol_sexu` | `VIOL_SEXU` | texto | Tipo de Violência - Sexual. | — | — |
| `viol_traf` | `VIOL_TRAF` | texto | Tipo de Violência - Tráfico de seres humanos. | — | — |
| `viol_finan` | `VIOL_FINAN` | texto | Tipo de Violência -. Informar se ocorreu violência. | — | — |
| `viol_negli` | `VIOL_NEGLI` | texto | Tipo de Violência - Negligencia/ abandono. | — | — |
| `viol_infan` | `VIOL_INFAN` | texto | Tipo de Violência - Trabalho infantil. | — | — |
| `viol_legal` | `VIOL_LEGAL` | texto | Tipo de Violência - Intervenção legal. | — | — |
| `viol_outr` | `VIOL_OUTR` | texto | Tipo de Violência - Outros. | — | — |
| `viol_espec` | `VIOL_ESPEC` | texto | Outros tipos de violência (especificar). | — | — |
| `ag_forca` | `AG_FORCA` | texto | Meio de Agressão Força corporal/ espancamento. _espancamento. | — | — |
| `ag_enfor` | `AG_ENFOR` | texto | Meio de Agressão Enforcamento. Informar se o meio de agressão foi através de enforcamento. | — | — |
| `ag_objeto` | `AG_OBJETO` | texto | Meio de Agressão Objeto contundente. | — | — |
| `ag_corte` | `AG_CORTE` | texto | Meio de Agressão Objeto perfuro-cortante. _cortante. | — | — |
| `ag_quente` | `AG_QUENTE` | texto | Meio de Agressão Substancia/objeto. | — | — |
| `ag_enven` | `AG_ENVEN` | texto | Meio de Agressão Envenenamento, Intoxicação. o. | — | — |
| `ag_fogo` | `AG_FOGO` | texto | Meio de Agressão Arma de fogo. Informar se o meio de agressão foi através de arma de fogo. | — | — |
| `ag_ameaca` | `AG_AMEACA` | texto | Meio de Agressão Ameaça. Informar se o meio de agressão foi através de ameaça. | — | — |
| `ag_outros` | `AG_OUTROS` | texto | Meio de Agressão Outro. | — | — |
| `ag_espec` | `AG_ESPEC` | texto | Meio de Agressão Outro meio de agressão (especificar). | — | — |
| `sex_assedi` | `SEX_ASSEDI` | texto | Se ocorreu violência sexual, qual tipo? - Assedio sexual. cia_assedio. | — | — |
| `sex_estupr` | `SEX_ESTUPR` | texto | Se ocorreu violência sexual, qual tipo? - Estupro. cia_estupro. | — | — |
| `sex_pudor` | `SEX_PUDOR` | texto | Característica da violência sexual ou da lesão (`SEX_PUDOR`). | — | — |
| `sex_porno` | `SEX_PORNO` | texto | Se ocorreu violência sexual, qual tipo? - Pornografia infantil. cia_porno_inf. | — | — |
| `sex_explo` | `SEX_EXPLO` | texto | Se ocorreu violência sexual, qual tipo? - Exploração sexual. c_exp_sexual. | — | — |
| `sex_outro` | `SEX_OUTRO` | texto | Se ocorreu violência sexual, qual tipo? - Outro. _sexual_outro. | — | — |
| `sex_espec` | `SEX_ESPEC` | texto | Se ocorreu violência sexual, qual tipo? - Outro tipo de violência sexual (especificar). n_sexual_outro. | — | — |
| `pen_oral` | `PEN_ORAL` | texto | Característica da violência sexual ou da lesão (`PEN_ORAL`). | — | — |
| `pen_anal` | `PEN_ANAL` | texto | Característica da violência sexual ou da lesão (`PEN_ANAL`). | — | — |
| `pen_vagina` | `PEN_VAGINA` | texto | Característica da violência sexual ou da lesão (`PEN_VAGINA`). | — | — |
| `proc_dst` | `PROC_DST` | texto | Procedimento realizado – Profilaxia DST. _dst. | — | — |
| `proc_hiv` | `PROC_HIV` | texto | Procedimento realizado – Profilaxia HIV. _hiv. | — | — |
| `proc_hepb` | `PROC_HEPB` | texto | Procedimento realizado – Profilaxia Hepatite B. _hepatite_b. | — | — |
| `proc_sang` | `PROC_SANG` | texto | Procedimento realizado – Coleta de sangue. | — | — |
| `proc_semen` | `PROC_SEMEN` | texto | Procedimento realizado – Coleta de sêmen. | — | — |
| `proc_vagin` | `PROC_VAGIN` | texto | Característica da violência sexual ou da lesão (`PROC_VAGIN`). | — | — |
| `proc_contr` | `PROC_CONTR` | texto | Procedimento realizado – Contracepção de emergência. cao_emergenc. | — | — |
| `proc_abort` | `PROC_ABORT` | texto | Procedimento realizado - Aborto previsto em lei. evisto_lei. | — | — |
| `cons_abort` | `CONS_ABORT` | texto | Consequência identificada da violência (`CONS_ABORT`). | — | — |
| `cons_grav` | `CONS_GRAV` | texto | Consequência identificada da violência (`CONS_GRAV`). | — | — |
| `cons_dst` | `CONS_DST` | texto | Consequência identificada da violência (`CONS_DST`). | — | — |
| `cons_suic` | `CONS_SUIC` | texto | Consequência identificada da violência (`CONS_SUIC`). | — | — |
| `cons_ment` | `CONS_MENT` | texto | Consequência identificada da violência (`CONS_MENT`). | — | — |
| `cons_comp` | `CONS_COMP` | texto | Consequência identificada da violência (`CONS_COMP`). | — | — |
| `cons_estre` | `CONS_ESTRE` | texto | Consequência identificada da violência (`CONS_ESTRE`). | — | — |
| `cons_outr` | `CONS_OUTR` | texto | Consequência identificada da violência (`CONS_OUTR`). | — | — |
| `cons_espec` | `CONS_ESPEC` | texto | Consequência identificada da violência (`CONS_ESPEC`). | — | — |
| `lesao_nat` | `LESAO_NAT` | texto | Característica da violência sexual ou da lesão (`LESAO_NAT`). | — | — |
| `lesao_espe` | `LESAO_ESPE` | texto | Característica da violência sexual ou da lesão (`LESAO_ESPE`). | — | — |
| `lesao_corp` | `LESAO_CORP` | texto | Característica da violência sexual ou da lesão (`LESAO_CORP`). | — | — |
| `num_envolv` | `NUM_ENVOLV` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `rel_sexual` | `REL_SEXUAL` | texto | Relação da vítima com o provável autor da violência (`REL_SEXUAL`). | — | — |
| `rel_pai` | `REL_PAI` | texto | Relação com a pessoa atendida – Pai. _pai. | — | — |
| `rel_mae` | `REL_MAE` | texto | Relação com a pessoa atendida – Mãe. _mae. | — | — |
| `rel_pad` | `REL_PAD` | texto | Relação com a pessoa atendida – Padrasto. _padrasto. | — | — |
| `rel_conj` | `REL_CONJ` | texto | Relação com a pessoa atendida – Cônjuge. _conjuge. | — | — |
| `rel_excon` | `REL_EXCON` | texto | Relação com a pessoa atendida – Ex- cônjuge. _ex_conjuge. | — | — |
| `rel_namo` | `REL_NAMO` | texto | Relação com a pessoa atendida – Namorado(a). _namorado. | — | — |
| `rel_exnam` | `REL_EXNAM` | texto | Relação com a pessoa atendida – Ex- namorado(a). _ex_namorado. | — | — |
| `rel_filho` | `REL_FILHO` | texto | Relação com a pessoa atendida – Filho (a). _filho. | — | — |
| `rel_desco` | `REL_DESCO` | texto | Relação com a pessoa atendida – Desconhecido. _desconhecido. | — | — |
| `rel_irmao` | `REL_IRMAO` | texto | Relação da vítima com o provável autor da violência (`REL_IRMAO`). | — | — |
| `rel_conhec` | `REL_CONHEC` | texto | Relação com a pessoa atendida – Amigos/conhecidos. _amigo_conhecid o. | — | — |
| `rel_cuida` | `REL_CUIDA` | texto | Relação com a pessoa atendida – cuidador. _cuidador. | — | — |
| `rel_patrao` | `REL_PATRAO` | texto | Relação com a pessoa atendida – patrão/chefe. _patrao_chefe. | — | — |
| `rel_inst` | `REL_INST` | texto | Relação com a pessoa atendida – pessoa com relação institucional. _institucional. | — | — |
| `rel_pol` | `REL_POL` | texto | Relação com a pessoa atendida – policial/agente da lei. _agente. | — | — |
| `rel_propri` | `REL_PROPRI` | texto | Relação com a pessoa atendida – Própria pessoa. | — | — |
| `rel_outros` | `REL_OUTROS` | texto | Relação com a pessoa atendida – Outros. _outro. | — | — |
| `rel_espec` | `REL_ESPEC` | texto | Relação com a pessoa atendida – Outros (especificar). r_outro. | — | — |
| `autor_sexo` | `AUTOR_SEXO` | texto | Sexo do provável autor da violência. _autor. | — | — |
| `autor_alco` | `AUTOR_ALCO` | texto | Suspeita de uso de álcool. | — | — |
| `enc_saude` | `ENC_SAUDE` | texto | Encaminhamento - Rede da Saúde. Informar se houve encaminhamento no setor da rede da saúdel. | — | — |
| `enc_tutela` | `ENC_TUTELA` | texto | Encaminhamento realizado no atendimento da vítima (`ENC_TUTELA`). | — | — |
| `enc_vara` | `ENC_VARA` | texto | Encaminhamento realizado no atendimento da vítima (`ENC_VARA`). | — | — |
| `enc_abrigo` | `ENC_ABRIGO` | texto | Encaminhamento realizado no atendimento da vítima (`ENC_ABRIGO`). | — | — |
| `enc_sentin` | `ENC_SENTIN` | texto | Encaminhamento realizado no atendimento da vítima (`ENC_SENTIN`). | — | — |
| `enc_deam` | `ENC_DEAM` | texto | Encaminhamento realizado no atendimento da vítima (`ENC_DEAM`). | — | — |
| `enc_dpca` | `ENC_DPCA` | texto | Encaminhamento realizado no atendimento da vítima (`ENC_DPCA`). | — | — |
| `enc_deleg` | `ENC_DELEG` | texto | Encaminhamento realizado no atendimento da vítima (`ENC_DELEG`). | — | — |
| `enc_mpu` | `ENC_MPU` | texto | Encaminhamento realizado no atendimento da vítima (`ENC_MPU`). | — | — |
| `enc_mulher` | `ENC_MULHER` | texto | Encaminhamento realizado no atendimento da vítima (`ENC_MULHER`). | — | — |
| `enc_creas` | `ENC_CREAS` | texto | Encaminhamento realizado no atendimento da vítima (`ENC_CREAS`). | — | — |
| `enc_iml` | `ENC_IML` | texto | Encaminhamento realizado no atendimento da vítima (`ENC_IML`). | — | — |
| `enc_outr` | `ENC_OUTR` | texto | Encaminhamento realizado no atendimento da vítima (`ENC_OUTR`). | — | — |
| `enc_espec` | `ENC_ESPEC` | texto | Encaminhamento realizado no atendimento da vítima (`ENC_ESPEC`). | — | — |
| `rel_trab` | `REL_TRAB` | texto | Violência relacionada ao trabalho. | — | — |
| `rel_cat` | `REL_CAT` | texto | Se sim, foi emitida a comunicação de acidente de trabalho (CAT). Informar se foi emitida a CAT, caso a violência seja relacionada ao trabalho. | — | — |
| `circ_lesao` | `CIRC_LESAO` | texto | Circunstância da lesão. Tabela de agravos do sistema com códigos (classificação internacional de doenças - CID 10) e nomes dos agravos. | — | — |
| `codigo_classificacao_final` | `CLASSI_FIN` | texto | Classificação final. | — | — |
| `codigo_evolucao` | `EVOLUCAO` | texto | Evolução do caso. o. | — | — |
| `data_obito` | `DT_OBITO` | data | Data de óbito. | — | — |
| `data_digitacao` | `DT_DIGITA` | data | Data de digitação. Data de Digitação da primeira inclusão da notificação no sistema. | — | — |
| `data_transferencia_unidade` | `DT_TRANSUS` | data | Data de transferência da unidade de saúde. Data de Transferência do registro da Unidade de Saúde para do nível superior do sistema. | — | — |
| `data_transferencia_distrito_municipal` | `DT_TRANSDM` | data | Data de transferência do distrito municipal. Data de Transferência do registro do Distrito Municipal para do nível superior do sistema. | — | — |
| `data_transferencia_secretaria_municipal` | `DT_TRANSSM` | data | Data de transferência da secretaria municipal de saúde. Data de Transferência do registro da secretaria municipal para do nível superior do sistema. | — | — |
| `data_transferencia_regional_municipal` | `DT_TRANSRM` | data | Data de transferência da regional municipal. Data de Transferência do registro da Regional Municipal para do nível superior do sistema. | — | — |
| `data_transferencia_regional_saude` | `DT_TRANSRS` | data | Data de transferência da regional de saúde. Data de Transferência do registro da Regional de Saúde para do nível superior do sistema. | — | — |
| `data_transferencia_secretaria_estadual` | `DT_TRANSSE` | data | Data de transferência da secretaria estadual de saúde. Data de Transferência do registro da Secretaria Estadual para do nível superior do sistema. | — | — |
| `rel_mad` | `REL_MAD` | texto | Relação com a pessoa atendida – Madrasta. _madastra. | — | — |
| `tpuninot` | `TPUNINOT` | texto | Tipo da unidade notificadora (inferido do nome do campo; sem definição na documentação oficial consultada). | — | — |
| `orient_sex` | `ORIENT_SEX` | texto | Orientação sexual. tp_orientaçao_sex ual. | — | — |
| `ident_gen` | `IDENT_GEN` | texto | Identidade de Gênero. Identidade de gênero do paciente. | — | — |
| `viol_motiv` | `VIOL_MOTIV` | texto | Violência motivada por:. | — | — |
| `cicl_vid` | `CICL_VID` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `rede_sau` | `REDE_SAU` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `assist_soc` | `ASSIST_SOC` | texto | Encaminhamento - Rede da Assistencia Social. | — | — |
| `rede_educa` | `REDE_EDUCA` | texto | Encaminhamento - Rede de Educação. ção. | — | — |
| `atend_mulh` | `ATEND_MULH` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `cons_tutel` | `CONS_TUTEL` | texto | Encaminhamento - Conselho Tutelar. | — | — |
| `cons_ido` | `CONS_IDO` | texto | Encaminhamento - Conselho do Idoso. Informar se houve encaminhamento para o Conselho do Idoso. | — | — |
| `deleg_idos` | `DELEG_IDOS` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `dir_human` | `DIR_HUMAN` | texto | Encaminhamento - Centro de Referência dos Direitos Humanos. St_centro_ref_dir eitos_humanos. | — | — |
| `mpu` | `MPU` | texto | Encaminhamento -. Informar se houve. | — | — |
| `deleg_cria` | `DELEG_CRIA` | texto | Encaminhamento - Delegacia Especializada de Proteção à Criança e Adolescente. st_del_proteção_c riança_adolescent e. | — | — |
| `deleg_mulh` | `DELEG_MULH` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `deleg` | `DELEG` | texto | Encaminhamento - Outras delegacias. st_ _outra_delegacia. | — | — |
| `infan_juv` | `INFAN_JUV` | texto | Encaminhamento - Justiça da infância e da Juventude. st_justiça_infanci a_juventude. | — | — |
| `defen_publ` | `DEFEN_PUBL` | texto | Encaminhamento - Defensoria pública. | — | — |
| `data_encerramento` | `DT_ENCERRA` | data | Data de encerramento. data de encerramento do caso. | — | — |
| `sigla_uf_arquivo` | `sigla_uf_arquivo` | texto | UF do arquivo de origem no FTP (sigla em minúsculas, ou br para arquivos nacionais), gravada pelo conversor. | — | — |

## No lake

- **Dataset no lake:** `datasus/sinan-viol`, particionado por `ano` (diretórios `chave=valor`). A UF do arquivo de origem vai na coluna `sigla_uf_arquivo` (as linhas do período saem ordenadas por ela) e o nome do arquivo bruto, na coluna `_origem`; os arquivos de uma mesma partição compartilham um Parquet.
- **Chave:** sem chave natural declarada. Nenhuma combinação de colunas foi conferida como única nas amostras; para tirar duplicatas, defina a chave por consulta (ver Cuidados de uso).
- **Tipos nas amostras** (número de colunas): data: 4, inteiro: 2, texto: 154.
- **Transformações do conversor** (`datasus-fetcher` 0.19.0, `wrangle_datasus` e `LakeConverter`): nomes de coluna em minúsculas; textos aparados (espaços das pontas saem); valores de preenchimento (texto vazio, `NA`, `null`, `None` e códigos como `999999` e `00000000`, conforme a lista `SENTINEL_NULLS` do pacote) viram nulo; colunas de código (CID, CNES, município, procedimento, CEP, número de AIH e semelhantes) ficam como texto, preservando zeros à esquerda; colunas de data no formato `AAAAMMDD` viram data (valores inválidos interrompem a conversão em vez de virarem nulo); valores monetários com casas decimais ficam como decimal exato; registros marcados como excluídos no DBF são descartados; arquivos DBC sem nenhuma linha passam pela mesma limpeza dos demais (desde a 0.25.2; até a 0.25.1 saíam sem a limpeza).
- **Colunas renomeadas por colidir com partição** (SINAN): `UF` vira `uf_hospital`.
- **Esquema de referência:** `sinan-viol.schema.json`, gerado por conversão local de amostras. Tipos listados com mais de um valor variam entre partições.

## Cuidados de uso

<!-- gerado:epocas -->
- **Rótulo por época:** nestas colunas o código muda de sentido com o tempo, e a tabela de cada período está em [`dominio-epocas`](dominio-epocas.md). Fora dos períodos abaixo a linha fica sem rótulo, de propósito.
  - `codigo_pais_residencia`: de 2018 em diante (`dominio-sinan/paisnet`). Sem rótulo no dado em 2009 a 2017.
<!-- /gerado:epocas -->
- os campos de forma de violência são múltiplos (uma ficha pode ter mais de uma marcada) e devem ser tratados como flags independentes; a presença de `LES_AUTOP` distingue violência autoprovocada de interpessoal. A notificação depende de atendimento em serviço de saúde, o que implica subnotificação importante, especialmente em violência psicológica e em áreas sem rede de proteção estruturada. Os arquivos `BR` reúnem todas as UFs; use `SG_UF_NOT` (notificação) ou `ID_MN_RESI` (residência) conforme a pergunta. O arquivo de 2025 é preliminar; como `NU_NOTIFIC` não consta dos arquivos públicos, deduplique por combinação de campos (ex.: `ID_UNIDADE`, `DT_NOTIFIC`, `ID_MN_RESI`, `ANO_NASC`, `CS_SEXO`) ao combinar as fontes. (texto da versão anterior desta página; não reconferido nesta revisão.)
- **Dado pessoal:** as colunas listadas em `dados_pessoais` no cabeçalho são o inventário por nome de coluna; atributos demográficos e territoriais (sexo, raça/cor, idade, município de residência) não entram na lista, mas combinados podem identificar uma pessoa.

## Exemplos

### Consulta sobre o lake (polars)

Quantas fichas foram notificadas por ano e UF de notificação?

```python
from pathlib import Path

import polars as pl

arquivos = sorted(Path("lake/datasus/sinan-viol").glob("**/*.parquet"))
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
datasus-fetcher list sinan-viol

# baixa um recorte, com a documentação oficial e as tabelas auxiliares (`--dry-run` só lista)
datasus-fetcher sync sinan-viol -o ./data --start 2020 --end 2024 --regions br --docs --aux

# converte o que foi baixado para o lake (Parquet particionado)
datasus-fetcher convert -i ./data -o ./lake --dataset sinan-viol
```

## Referências

- **Servidor FTP do DATASUS**: `ftp://ftp.datasus.gov.br/dissemin/publicos/SINAN/DADOS/`
- **Portal de Transferência de Arquivos do DATASUS**: https://datasus.saude.gov.br/transferencia-de-arquivos/
- **TabNet DATASUS**: https://datasus.saude.gov.br/informacoes-de-saude-tabnet/
- **Portal SINAN (Ministério da Saúde)**: https://portalsinan.saude.gov.br/
- Ficha e dicionário do agravo (Violência Interpessoal/Autoprovocada): https://portalsinan.saude.gov.br/
- VIVA — Vigilância de Violências e Acidentes (SVSA/MS): https://www.gov.br/saude/pt-br/composicao/svsa/vigilancia-de-violencias-e-acidentes-viva
- Guia de Vigilância em Saúde (SVSA/MS), capítulo Violências: https://www.gov.br/saude/pt-br/centrais-de-conteudo/publicacoes/svsa/guia-de-vigilancia-em-saude
- Lista Nacional de Notificação Compulsória (Portaria de Consolidação nº 4/2017, Anexo V, atualizada pela Portaria GM/MS nº 217/2023 e pela Portaria GM/MS nº 5.201/2024): https://www.gov.br/saude/pt-br/composicao/svsa
