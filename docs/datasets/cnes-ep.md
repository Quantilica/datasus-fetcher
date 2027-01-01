---
dataset:
  id: cnes-ep
  fonte: datasus
  titulo: Equipes
  resumo: 'Equipes do DATASUS: uma equipe de saúde vinculada a um estabelecimento,
    em uma competência.'
  orgao: Ministério da Saúde — Secretaria de Atenção Especializada à Saúde (SAES)
    e DATASUS
  pagina_oficial: ftp://ftp.datasus.gov.br/dissemin/publicos/CNES/
  licenca: 'Sem licença declarada; dados públicos pela Lei 12.527/2011 (LAI) e Decreto
    8.777/2016 (declaração do próprio fetcher, `FetcherInfo.licenca`); os informes
    técnicos do DATASUS citam o art. 8º da LAI (transparência ativa): https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2011/lei/l12527.htm'
  periodicidade: mensal (um arquivo por UF e competência)
  cobertura:
    inicio: 2007-04
    fim: em-curso
  unidade: uma equipe de saúde vinculada a um estabelecimento, em uma competência
  granularidade:
    espacial: estabelecimento de saúde (CNES) e município; um arquivo por UF
    temporal: competência (mês)
  formato_bruto: DBC (DBF comprimido com PKWARE DCL), codificação latin1, um arquivo
    por UF e competência mensal
  lake:
    estado: convertido
    particoes:
    - ano
    - mes
    chave: []
    colunas: 110
  dados_pessoais:
  - coluna: cod_cep
    categoria: CEP
  - coluna: cpf_cnpj
    categoria: CPF ou CNPJ (do estabelecimento ou do prestador; pode ser CPF de pessoa
      física)
  eras: []
  revisado_em: '2026-11-16'
  versao_fetcher: 0.19.0
  unidades_de_medida: null
---

# Equipes (`cnes-ep`)

## Resumo

O `cnes-ep` contém os microdados do arquivo de **Equipes** do Cadastro Nacional de Estabelecimentos de Saúde (CNES), que registra as equipes de atenção básica e outras equipes vinculadas aos estabelecimentos. Cada registro (linha) representa uma **equipe** (`ID_EQUIPE`) de um estabelecimento, em uma competência mensal, com o tipo de equipe, área de atuação, segmento populacional atendido e datas de ativação/desativação. É a base oficial para monitorar a Estratégia Saúde da Família (ESF) e a cobertura da atenção primária.

## Ficha técnica

<!-- gerado:ficha -->

## Origem e coleta

- **Arquivos preliminares:** Não
- **Documentação oficial no FTP:** `/dissemin/publicos/CNES/200508_/doc` (`IT_CNES_1706.pdf`)
- **Tabelas auxiliares no FTP:** `/dissemin/publicos/CNES/200508_/Auxiliar` (`TAB_CNES.zip`)

### Diretórios e Padrões de Arquivos (`meta.py`)

| Diretório FTP (`dir`) | Prefixo (`filename_prefix`) | Padrão (`filename_pattern`) | Extensão | Preliminar |
|---|---|---|---|---|
| `/dissemin/publicos/CNES/200508_/Dados/EP` | `EP` | UF + AA + MM (ex.: `SP2401`) | `dbc` | Não |

### Nomenclatura e Armazenamento Local

- **No servidor FTP (`ftp.datasus.gov.br`)**: exemplo real `EPSP2401.dbc` — `EP` (Equipes), `SP` (UF), `24` (ano), `01` (mês). Há também `EPBR<AA><MM>.dbc`.
- **No armazenamento local do `datasus-fetcher`**: `data/cnes-ep/<AAAAMM>/cnes-ep_<AAAAMM>-<uf>@<AAAAMMDD>.dbc`, por exemplo `data/cnes-ep/202401/cnes-ep_202401-sp@20261016.dbc` (o sufixo `@AAAAMMDD` é a data do arquivo no FTP; arquivos preliminares levam `-preliminar` no nome do dataset).
- **Documentação e Tabelas Auxiliares associadas**: `IT_CNES_1706.pdf` (seção "Layout dos arquivos de Equipes — EP*.dbf") e `TAB_CNES.zip` (domínios de tipo de equipe, área, motivo de desativação).

## Conteúdo

O arquivo `EP` integra o CNES (Portarias SAS/MS nº 403/2000 e nº 511/2000; Portaria GM/MS nº 1.646/2015), mantido pelo Ministério da Saúde/DATASUS e alimentado pelos gestores municipais/estaduais no SCNES. As equipes cadastradas (Equipe de Saúde da Família, Equipe de Atenção Primária, equipes de saúde bucal, NASF/eMulti, equipes ribeirinhas, fluviais, entre outras) são o elemento operacional da Política Nacional de Atenção Básica (PNAB), e seu cadastro no CNES é condição para o repasse de recursos federais de custeio da atenção primária.

O **evento gerador** é a declaração das equipes na FCES/SCNES a cada competência. A **unidade de análise é a equipe de um estabelecimento na competência** (`CNES` + `ID_EQUIPE` + `COMPETEN`), identificada por município + código de área + sequencial. O campo `TIPO_EQP` classifica o tipo de equipe, `AREA_EQP`/`NOMEAREA` identificam a área de atuação, `TIPOSEGM` distingue segmento urbano/rural e as flags `QUILOMBO`, `ASSENTAD`, `POPGERAL`, `ESCOLA`, `INDIGENA` e `PRONASCI` indicam as populações assistidas. `DT_ATIVA` e `DT_DESAT` registram a ativação e a desativação da equipe, e `MOTDESAT`/`TP_DESAT` o motivo e o tipo de desativação.

A série histórica no FTP começa em abril de 2007, período de consolidação do cadastro de equipes após a implantação do CNES. Não há diretório preliminar.

Aplicações analíticas típicas: cobertura populacional estimada da atenção básica, número de equipes de saúde da família e de saúde bucal por município, evolução das equipes ativas ao longo do tempo, identificação de equipes desativadas e motivos, distribuição de equipes por segmento (urbano/rural, quilombola, indígena) e apoio ao cálculo de indicadores de financiamento da atenção primária.

### Cobertura observada

- Índice do FTP (2026-10): 6318 arquivos, de 2007-04 a 2026-09, 27 UF(s) com arquivos, última atualização em 2026-10-15.
- Conversão local de amostras (5 arquivo(s) Parquet, de 2007-07 a 2026-02), feita em 2026-11-16 com o `datasus-fetcher` 0.19.0: serve de base ao esquema de referência. Períodos fora das amostras podem ter colunas que não aparecem aqui.

### Variáveis de uso mais frequente (resumo da versão anterior desta página)

| Coluna (DBF) | Tipo / Formato | Descrição |
|---|---|---|
| `CNES` | String (7) | Número nacional do estabelecimento de saúde |
| `CODUFMUN` | String (7) | Código do município do estabelecimento (UF + MUNIC, sem dígito) |
| `COMPETEN` | String (`AAAAMM`) | Ano e mês de competência da informação |
| `ID_EQUIPE` | String (18) | Código do município + código da área + sequencial da equipe |
| `TIPO_EQP` | String (2) | Tipo de equipe |
| `NOME_EQP` | String (60) | Nome da equipe |
| `AREA_EQP` | String (10) | Código da área da equipe |
| `NOMEAREA` | String (60) | Nome da área |
| `TIPOSEGM` | String (1) | Tipo do segmento: 1 - Urbano, 2 - Rural |
| `DT_ATIVA` / `DT_DESAT` | String (`AAAAMM`) | Competência de ativação / desativação da equipe |
| `QUILOMBO` / `ASSENTAD` | String (1) | Atende população quilombola / assentada: 1 - Sim, 0 - Não |
| `POPGERAL` / `ESCOLA` / `INDIGENA` / `PRONASCI` | String (1) | Populações assistidas: geral / escolares / indígena / PRONASCI |
| `MOTDESAT` | String (2) | Código do motivo de desativação da equipe |
| `TP_DESAT` | String (1) | Tipo de desativação: 1 - Temporário, 2 - Definitivo |
| `NAT_JUR` | String (4) | Natureza jurídica |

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
| `codigo_cnes` | `CNES` | texto | Número nacional do estabelecimento de saúde. | — | — |
| `codigo_municipio_estabelecimento` | `CODUFMUN` | texto | Código do município do estabelecimento: UF + MUNIC (sem dígito). | — | — |
| `cep` | `COD_CEP` | texto | Código do CEP do estabelecimento. | — | — |
| `cpf_cnpj_estabelecimento` | `CPF_CNPJ` | texto | CPF do estabelecimento, caso pessoa física ou CNPJ, caso pessoa jurídica. | — | — |
| `codigo_pessoa_fisica_juridica` | `PF_PJ` | texto | Indicador de pessoa: 1-Física 3-Jurídica. | — | — |
| `codigo_grau_dependencia` | `NIV_DEP` | texto | Grau de dependência, onde: 1-Individual 3-Mantida. | — | — |
| `cnpj_mantenedora` | `CNPJ_MAN` | texto | CNPJ da mantenedora do estabelecimento. | — | — |
| `codigo_retencao_tributos_mantenedora` | `COD_IR` | texto | Indica o tipo de retenção de tributos da mantenedora. | — | — |
| `codigo_regiao_saude` | `REGSAUDE` | texto | Código da região de saúde NOAS. | — | — |
| `codigo_microrregiao_saude` | `MICR_REG` | texto | Código da micro-região de saúde NOAS. | — | — |
| `codigo_distrito_sanitario` | `DISTRSAN` | texto | Código do distrito sanitário. | — | — |
| `codigo_distrito_administrativo` | `DISTRADM` | texto | Inicialmente chamado Distrito Administrativo, atualmente Código do Módulo Assistencial conforme tabela local, em conformidade com o Plano Diretor de Regionalização do Estado/Município. | — | — |
| `codigo_vinculo_sus` | `VINC_SUS` | texto | Vínculo com SUS: 1-Sim 0-Não. | — | — |
| `tipo_gestao` | `TPGESTAO` | texto | Gestão de saúde. | — | — |
| `codigo_esfera_administrativa` | `ESFERA_A` | texto | Código da esfera administrativa. | — | — |
| `codigo_retencao_tributos` | `RETENCAO` | texto | Código de retenção de tributos. | — | — |
| `codigo_atividade_ensino` | `ATIVIDAD` | texto | Código da atividade de ensino/pesquisa. | — | — |
| `codigo_natureza_organizacao` | `NATUREZA` | texto | Código da natureza da organização. | — | — |
| `codigo_fluxo_clientela` | `CLIENTEL` | texto | Código de FLUXO da clientela. | — | — |
| `tipo_unidade` | `TP_UNID` | texto | Tipo de unidade (estabelecimento). | — | — |
| `codigo_turno_atendimento` | `TURNO_AT` | texto | Código de turno de atendimento. | — | — |
| `codigo_nivel_hierarquia` | `NIV_HIER` | texto | Código do nível de hierarquia. | — | — |
| `codigo_estabelecimento_terceiro` | `TERCEIRO` | texto | O estabelecimento é terceiro: 1-Sim 0-Não. | — | — |
| `tipo_prestador` | `TP_PREST` | texto | Tipo de Prestador. | — | — |
| `indicador_gestao_programa_1_estadual` | `GESPRG1E` | texto | Indicador se a gestão da atividade ATENÇÃO BÁSICA do Nível de Atenção AMBULATORIAL é ESTADUAL, onde: 1-sim 0-não. | — | — |
| `indicador_gestao_programa_1_municipal` | `GESPRG1M` | texto | Indicador se a gestão da atividade ATENÇÃO BÁSICA do Nível de Atenção AMBULATORIAL é MUNICIPAL, onde: 1-sim 0-não. | — | — |
| `indicador_gestao_programa_2_estadual` | `GESPRG2E` | texto | Indicador se a gestão da atividade MÉDIA COMPLEXIDADE do Nível de Atenção AMBULATORIAL é ESTADUAL, onde: 1-sim 0-não. | — | — |
| `indicador_gestao_programa_2_municipal` | `GESPRG2M` | texto | Indicador se a gestão da atividade MÉDIA COMPLEXIDADE do Nível de Atenção AMBULATORIAL é MUNICIPAL, onde: 1-sim 0-não. | — | — |
| `indicador_gestao_programa_4_estadual` | `GESPRG4E` | texto | Indicador se a gestão da atividade ALTA COMPLEXIDADE do Nível de Atenção AMBULATORIAL é ESTADUAL, onde: 1-sim 0-não. | — | — |
| `indicador_gestao_programa_4_municipal` | `GESPRG4M` | texto | Indicador se a gestão da atividade ALTA COMPLEXIDADE do Nível de Atenção AMBULATORIAL é MUNICIPAL, onde: 1-sim 0-não. | — | — |
| `indicador_nivel_atencao_ambulatorial` | `NIVATE_A` | texto | Indica a existência de Nível de Atenção AMBULATORIAL, de gestão Municipal/Estadual, para este CNES, onde: 1-sim 0-não. | — | — |
| `indicador_gestao_programa_3_estadual` | `GESPRG3E` | texto | Indicador se a gestão do programa é ESTADUAL, onde: 1-sim 0-não. | — | — |
| `indicador_gestao_programa_3_municipal` | `GESPRG3M` | texto | Indicador se a gestão do programa é MUNICIPAL, onde: 1-sim 0-não. | — | — |
| `indicador_gestao_programa_5_estadual` | `GESPRG5E` | texto | Indicador se a gestão da atividade MÉDIA COMPLEXIDADE do Nível de Atenção HOSPITALAR é ESTADUAL, onde: 1-sim 0-não. | — | — |
| `indicador_gestao_programa_5_municipal` | `GESPRG5M` | texto | Indicador se a gestão da atividade MÉDIA COMPLEXIDADE do Nível de Atenção HOSPITALAR é MUNICIPAL, onde: 1-sim 0-não. | — | — |
| `indicador_gestao_programa_6_estadual` | `GESPRG6E` | texto | Indicador se a gestão da atividade ALTA COMPLEXIDADE do Nível de Atenção HOSPITALAR é ESTADUAL, onde: 1-sim 0-não. | — | — |
| `indicador_gestao_programa_6_municipal` | `GESPRG6M` | texto | Indicador se a gestão da atividade ALTA COMPLEXIDADE do Nível de Atenção HOSPITALAR é MUNICIPAL, onde: 1-sim 0-não. | — | — |
| `indicador_nivel_atencao_hospitalar` | `NIVATE_H` | texto | Indica a existência de Nível de Atenção HOSPITALAR, de gestão Municipal/Estadual, para este CNES, onde: 1-sim 0-não. | — | — |
| `indicador_atendimento_01_convenio_01` | `AP01CV01` | texto | Atendimento prestado INTERNAÇÃO/ Convenio SUS, onde: 1-sim 0-não. | — | — |
| `indicador_atendimento_01_convenio_02` | `AP01CV02` | texto | Atendimento prestado INTERNAÇÃO/Convenio PARTICULAR, onde: 1-sim 0-não. | — | — |
| `indicador_atendimento_01_convenio_05` | `AP01CV05` | texto | Atendimento prestado INTERNAÇÃO/Convenio PLANO de SAUDE PUBLICO, onde: 1-sim 0-não. | — | — |
| `indicador_atendimento_01_convenio_06` | `AP01CV06` | texto | Atendimento prestado INTERNAÇÃO/Convenio PLANO de SAUDE PRIVADO, onde: 1-sim 0-não. | — | — |
| `indicador_atendimento_01_convenio_03` | `AP01CV03` | texto | Atendimento prestado INTERNAÇÃO/Convenio PLANO-SEGURO PROPRIO, onde: 1-sim 0-não. | — | — |
| `indicador_atendimento_01_convenio_04` | `AP01CV04` | texto | Atendimento prestado INTERNAÇÃO/Convenio PLANO-SEGURO TERCEIRO, onde: 1-sim 0-não. | — | — |
| `indicador_atendimento_02_convenio_01` | `AP02CV01` | texto | Atendimento prestado ATENDIMENTO AMBULATORIAL/Convenio SUS, onde: 1-sim 0-não. | — | — |
| `indicador_atendimento_02_convenio_02` | `AP02CV02` | texto | Atendimento prestado ATENDIMENTO AMBULATORIAL/Convenio PARTICULAR, onde: 1-sim 0-não. | — | — |
| `indicador_atendimento_02_convenio_05` | `AP02CV05` | texto | Atendimento prestado ATENDIMENTO AMBULATORIAL/Convenio PLANO de SAUDE PUBLICO, onde: 1-sim 0-não. | — | — |
| `indicador_atendimento_02_convenio_06` | `AP02CV06` | texto | Atendimento prestado ATENDIMENTO AMBULATORIAL/Convenio PLANO de SAUDE PRIVADO, onde: 1-sim 0-não. | — | — |
| `indicador_atendimento_02_convenio_03` | `AP02CV03` | texto | Atendimento prestado ATENDIMENTO AMBULATORIAL/Convenio PLANO- SEGURO PROPRIO, onde: 1-sim 0-não. | — | — |
| `indicador_atendimento_02_convenio_04` | `AP02CV04` | texto | Atendimento prestado ATENDIMENTO AMBULATORIAL/Convenio PLANO- SEGURO TERCEIRO, onde: 1-sim 0-não. | — | — |
| `indicador_atendimento_03_convenio_01` | `AP03CV01` | texto | Atendimento prestado SADT/Convenio SUS, onde: 1-sim 0-não. | — | — |
| `indicador_atendimento_03_convenio_02` | `AP03CV02` | texto | Atendimento prestado SADT/Convenio PARTICULAR, onde: 1-sim 0-não. | — | — |
| `indicador_atendimento_03_convenio_05` | `AP03CV05` | texto | Atendimento prestado SADT/Convenio PLANO de SAUDE PUBLICO, onde: 1-sim 0-não. | — | — |
| `indicador_atendimento_03_convenio_06` | `AP03CV06` | texto | Atendimento prestado SADT/Convenio PLANO de SAUDE PRIVADO, onde: 1-sim 0-não. | — | — |
| `indicador_atendimento_03_convenio_03` | `AP03CV03` | texto | Atendimento prestado SADT/Convenio PLANO-SEGURO PROPRIO, onde: 1-sim 0-não. | — | — |
| `indicador_atendimento_03_convenio_04` | `AP03CV04` | texto | Atendimento prestado SADT/Convenio PLANO-SEGURO TERCEIRO, onde: 1-sim 0-não. | — | — |
| `indicador_atendimento_04_convenio_01` | `AP04CV01` | texto | Atendimento prestado URGENCIA/Convenio SUS, onde: 1-sim 0-não. | — | — |
| `indicador_atendimento_04_convenio_02` | `AP04CV02` | texto | Atendimento prestado URGENCIA/Convenio PARTICULAR, onde: 1-sim 0-não. | — | — |
| `indicador_atendimento_04_convenio_05` | `AP04CV05` | texto | Atendimento prestado URGENCIA/Convenio PLANO de SAUDE PUBLICO, onde: 1-sim 0-não. | — | — |
| `indicador_atendimento_04_convenio_06` | `AP04CV06` | texto | Atendimento prestado URGENCIA/Convenio PLANO de SAUDE PRIVADO, onde: 1-sim 0-não. | — | — |
| `indicador_atendimento_04_convenio_03` | `AP04CV03` | texto | Atendimento prestado URGENCIA/Convenio PLANO-SEGURO PROPRIO, onde: 1-sim 0-não. | — | — |
| `indicador_atendimento_04_convenio_04` | `AP04CV04` | texto | Atendimento prestado URGENCIA/Convenio PLANO-SEGURO TERCEIRO, onde: 1-sim 0-não. | — | — |
| `indicador_atendimento_05_convenio_01` | `AP05CV01` | texto | Atendimento prestado OUTROS/Convenio SUS,onde: 1-sim 0-não. | — | — |
| `indicador_atendimento_05_convenio_02` | `AP05CV02` | texto | Atendimento prestado OUTROS/Convenio PARTICULAR, onde: 1-sim 0-não. | — | — |
| `indicador_atendimento_05_convenio_05` | `AP05CV05` | texto | Atendimento prestado OUTROS/Convenio PLANO de SAUDE PUBLICO, onde: 1-sim 0-não. | — | — |
| `indicador_atendimento_05_convenio_06` | `AP05CV06` | texto | Atendimento prestado OUTROS/Convenio PLANO de SAUDE PRIVADO, onde: 1-sim 0-não. | — | — |
| `indicador_atendimento_05_convenio_03` | `AP05CV03` | texto | Atendimento prestado OUTROS/Convenio PLANO-SEGURO PROPRIO, onde: 1-sim 0-não. | — | — |
| `indicador_atendimento_05_convenio_04` | `AP05CV04` | texto | Atendimento prestado OUTROS/Convenio PLANO-SEGURO TERCEIRO, onde: 1-sim 0-não. | — | — |
| `indicador_atendimento_06_convenio_01` | `AP06CV01` | texto | Atendimento prestado VIGILANCIA EM SAUDE/Convenio SUS, onde: 1-sim 0-não. | — | — |
| `indicador_atendimento_06_convenio_02` | `AP06CV02` | texto | Atendimento prestado VIGILANCIA EM SAUDE/Convenio PARTICULAR, onde: 1-sim 0-não. | — | — |
| `indicador_atendimento_06_convenio_05` | `AP06CV05` | texto | Atendimento prestado VIGILANCIA EM SAUDE/Convenio PLANO de SAUDE PUBLICO, onde: 1-sim 0-não. | — | — |
| `indicador_atendimento_06_convenio_06` | `AP06CV06` | texto | Atendimento prestado VIGILANCIA EM SAUDE/Convenio PLANO de SAUDE PRIVADO, onde: 1-sim 0-não. | — | — |
| `indicador_atendimento_06_convenio_03` | `AP06CV03` | texto | Atendimento prestado VIGILANCIA EM SAUDE/ Convenio PLANO-SEGURO PROPRIO, onde: 1-sim 0-não. | — | — |
| `indicador_atendimento_06_convenio_04` | `AP06CV04` | texto | Atendimento prestado VIGILANCIA EM SAUDE/ Convenio PLANO-SEGURO TERCEIRO, onde: 1-sim 0-não. | — | — |
| `indicador_atendimento_07_convenio_01` | `AP07CV01` | texto | Atendimento prestado REGULACAO/Convenio SUS, onde: 1-sim 0-não. | — | — |
| `indicador_atendimento_07_convenio_02` | `AP07CV02` | texto | Atendimento prestado REGULACAO/Convenio PARTICULAR, onde: 1-sim 0-não. | — | — |
| `indicador_atendimento_07_convenio_05` | `AP07CV05` | texto | Atendimento prestado REGULACAO/Convenio PLANO de SAUDE PUBLICO, onde: 1-sim 0-não. | — | — |
| `indicador_atendimento_07_convenio_06` | `AP07CV06` | texto | Atendimento prestado REGULACAO/Convenio PLANO de SAUDE PRIVADO, onde: 1-sim 0-não. | — | — |
| `indicador_atendimento_07_convenio_03` | `AP07CV03` | texto | Atendimento prestado REGULACAO/Convenio PLANO-SEGURO PROPRIO, onde: 1-sim 0-não. | — | — |
| `indicador_atendimento_07_convenio_04` | `AP07CV04` | texto | Atendimento prestado REGULACAO/Convenio PLANO-SEGURO TERCEIRO, onde: 1-sim 0-não. | — | — |
| `indicador_atendimento_prestado` | `ATEND_PR` | texto | Indica a existência de algum atendimento prestado para este CNES, onde: 1-sim / 0-não. | — | — |
| `codigo_equipe` | `IDEQUIPE` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `tipo_equipe` | `TIPO_EQP` | texto | Tipo de Equipe. | — | — |
| `nome_equipe` | `NOME_EQP` | texto | Nome da Equipe. | — | — |
| `codigo_area` | `ID_AREA` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `nome_area` | `NOMEAREA` | texto | Nome da Área. | — | — |
| `codigo_segmento` | `ID_SEGM` | texto | Código do Segmento. | — | — |
| `descricao_segmento` | `DESCSEGM` | texto | Descrição do Segmento. | — | — |
| `tipo_segmento` | `TIPOSEGM` | texto | Tipo do Segmento: 1–Urbano 2–Rural. | — | — |
| `competencia_ativacao` | `DT_ATIVA` | data | Ano e Mês da Data de ATIVAÇÃO da Equipe. | — | — |
| `texto_competencia_desativacao` | `DT_DESAT` | texto | Ano e mês da data de desativação da equipe, como veio (AAAAMM). `900001` quer dizer equipe não desativada; a competência válida está em `competencia_desativacao`. | — | — |
| `competencia_desativacao` | `DT_DESAT_DATA` | data | Ano e mês da data de desativação da equipe, derivada de `texto_competencia_desativacao` (AAAAMM): nula quando a equipe não foi desativada (`900001`). | — | — |
| `indicador_atende_quilombolas` | `QUILOMBO` | texto | Atende População Assistida Quilombolas: 1-Sim 0-Não. | — | — |
| `indicador_atende_assentados` | `ASSENTAD` | texto | Atende População Assistida Assentados: 1– Sim 0-Não. | — | — |
| `indicador_atende_populacao_geral` | `POPGERAL` | texto | Atende População Assistida Geral: 1-Sim 0-Não. | — | — |
| `indicador_atende_escolares` | `ESCOLA` | texto | Atende População Assistida Escolares: 1-Sim 0-Não. | — | — |
| `indicador_atende_indigenas` | `INDIGENA` | texto | Atende População Assistida PRONASCI: 1-Sim 0-Não. | — | — |
| `indicador_atende_pronasci` | `PRONASCI` | texto | Atende População Assistida Geral: 1-Sim 0-Não. | — | — |
| `codigo_motivo_desativacao` | `MOTDESAT` | texto | Código do Motivo de Desativação da Equipe Código do Tipo de Desativação da Equipe. | — | — |
| `tipo_desativacao_equipe` | `TP_DESAT` | texto | Código do Tipo de Desativação da Equipe. | — | — |
| `competencia` | `COMPETEN` | data | 1 – Temporário 2 - Definitivo Ano e Mês de competência da informação (AAAAMM). | — | — |
| `codigo_natureza_juridica` | `NAT_JUR` | texto | Natureza Jurídica de Habilitações - Nomenclatura (HB*.dbf ). | — | — |
| `indicador_atendimento_01_convenio_07` | `AP01CV07` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `indicador_atendimento_02_convenio_07` | `AP02CV07` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `indicador_atendimento_03_convenio_07` | `AP03CV07` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `indicador_atendimento_04_convenio_07` | `AP04CV07` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `indicador_atendimento_05_convenio_07` | `AP05CV07` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `indicador_atendimento_06_convenio_07` | `AP06CV07` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `indicador_atendimento_07_convenio_07` | `AP07CV07` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `sigla_uf_arquivo` | `sigla_uf_arquivo` | texto | UF do arquivo de origem no FTP (sigla em minúsculas, ou br para arquivos nacionais), gravada pelo conversor. | — | — |

## No lake

- **Dataset no lake:** `datasus/cnes-ep`, particionado por `ano`, `mes` (diretórios `chave=valor`). A UF do arquivo de origem vai na coluna `sigla_uf_arquivo` (as linhas do período saem ordenadas por ela) e o nome do arquivo bruto, na coluna `_origem`; os arquivos de uma mesma partição compartilham um Parquet.
- **Chave:** sem chave natural declarada. Nenhuma combinação de colunas foi conferida como única nas amostras; para tirar duplicatas, defina a chave por consulta (ver Cuidados de uso).
- **Tipos nas amostras** (número de colunas): data: 1, texto: 108.
- **Transformações do conversor** (`datasus-fetcher` 0.19.0, `wrangle_datasus` e `LakeConverter`): nomes de coluna em minúsculas; textos aparados (espaços das pontas saem); valores de preenchimento (texto vazio, `NA`, `null`, `None` e códigos como `999999` e `00000000`, conforme a lista `SENTINEL_NULLS` do pacote) viram nulo; colunas de código (CID, CNES, município, procedimento, CEP, número de AIH e semelhantes) ficam como texto, preservando zeros à esquerda; colunas de data no formato `AAAAMMDD` viram data (valores inválidos interrompem a conversão em vez de virarem nulo); valores monetários com casas decimais ficam como decimal exato; registros marcados como excluídos no DBF são descartados; arquivos DBC sem nenhuma linha passam pela mesma limpeza dos demais (desde a 0.25.2; até a 0.25.1 saíam sem a limpeza).
- **Esquema de referência:** `cnes-ep.schema.json`, gerado por conversão local de amostras. Tipos listados com mais de um valor variam entre partições.

## Cuidados de uso

- para medir "equipes ativas" em uma competência é preciso filtrar as equipes vigentes (considerando `DT_ATIVA` ≤ competência e `DT_DESAT` vazio/posterior); uma mesma equipe pode mudar de tipo ou área ao longo do tempo; a cobertura da atenção básica exige combinar o `EP` com estimativas populacionais (IBGE/TAB_POP) e com as regras de ponderação da PNAB; e o mesmo estabelecimento pode ter mais de uma equipe, exigindo deduplicação por `ID_EQUIPE`. (texto da versão anterior desta página; não reconferido nesta revisão.)
- **Colunas que não existem em todo o período:** 8 colunas aparecem só em parte das amostras (a coluna `Período` do dicionário dá o intervalo amostrado); consultas sobre vários períodos devem tolerar colunas ausentes (ex.: `pl.scan_parquet(..., missing_columns="insert")` ou `diagonal_relaxed`). Evidência: conversão local de amostras em 2026-11-16, `datasus-fetcher` 0.19.0.
- **Dado pessoal:** as colunas listadas em `dados_pessoais` no cabeçalho são o inventário por nome de coluna; atributos demográficos e territoriais (sexo, raça/cor, idade, município de residência) não entram na lista, mas combinados podem identificar uma pessoa.

## Exemplos

### Consulta sobre o lake (polars)

Quantas linhas há por período e por UF do arquivo de origem? (confere a cobertura do lake antes de qualquer análise)

```python
from pathlib import Path

import polars as pl

arquivos = sorted(Path("lake/datasus/cnes-ep").glob("**/*.parquet"))
dados = pl.concat(  # períodos diferentes têm colunas e tipos diferentes
    [pl.scan_parquet(a, hive_partitioning=True) for a in arquivos],
    how="diagonal_relaxed",
)

(
    dados.group_by("ano", "mes", "sigla_uf_arquivo")
    .agg(pl.len().alias("linhas"))
    .sort("ano", "mes", "sigla_uf_arquivo")
    .collect()
)
```

O caminho `lake/` é a raiz do lake (a pasta que contém `datasus/`). A consulta foi executada sobre a conversão local de amostras de 2026-11-16.

### Pela linha de comando (`datasus-fetcher`)

```bash
# o que o FTP publica para o dataset (arquivos e tamanho)
datasus-fetcher list cnes-ep

# baixa um recorte, com a documentação oficial e as tabelas auxiliares (`--dry-run` só lista)
datasus-fetcher sync cnes-ep -o ./data --start 2024-01 --end 2024-12 --regions sp rj --docs --aux

# converte o que foi baixado para o lake (Parquet particionado)
datasus-fetcher convert -i ./data -o ./lake --dataset cnes-ep
```

## Referências

- **Servidor FTP do DATASUS**: `ftp://ftp.datasus.gov.br/dissemin/publicos/CNES/200508_/Dados/EP`
- **Portal de Transferência de Arquivos do DATASUS**: https://datasus.saude.gov.br/transferencia-de-arquivos/
- **TabNet DATASUS**: https://datasus.saude.gov.br/informacoes-de-saude-tabnet/
- **CNES — site oficial e Wiki CNES**: https://cnes.datasus.gov.br/ e https://wiki.saude.gov.br/cnes/
- **Nota Técnica `IT_CNES_1706.pdf`** (layout EP) e `TAB_CNES.zip`
- **Política Nacional de Atenção Básica (PNAB)** e **Portaria GM/MS nº 1.646/2015** (institui o CNES)
- **PCDaS/Fiocruz — CNES**: https://pcdas.icict.fiocruz.br/conteudo/tecnico/cnes
