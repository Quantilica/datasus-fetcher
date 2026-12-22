---
dataset:
  id: cnes-dc
  fonte: datasus
  titulo: Dados Complementares
  resumo: 'Dados Complementares do DATASUS: um estabelecimento de saúde (dados complementares),
    em uma competência.'
  orgao: Ministério da Saúde — Secretaria de Atenção Especializada à Saúde (SAES)
    e DATASUS
  pagina_oficial: ftp://ftp.datasus.gov.br/dissemin/publicos/CNES/
  licenca: 'Sem licença declarada; dados públicos pela Lei 12.527/2011 (LAI) e Decreto
    8.777/2016 (declaração do próprio fetcher, `FetcherInfo.licenca`); os informes
    técnicos do DATASUS citam o art. 8º da LAI (transparência ativa): https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2011/lei/l12527.htm'
  periodicidade: mensal (um arquivo por UF e competência)
  cobertura:
    inicio: 2005-08
    fim: em-curso
  unidade: um estabelecimento de saúde (dados complementares), em uma competência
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
    colunas: 173
  unidades_de_medida: null
  dados_pessoais:
  - coluna: cpf_cnpj
    categoria: CPF ou CNPJ (do estabelecimento ou do prestador; pode ser CPF de pessoa
      física)
  - coluna: cns_oped
    categoria: Cartão Nacional de Saúde (CNS)
  eras: []
  revisado_em: '2026-11-16'
  versao_fetcher: 0.19.0
---

# Dados Complementares (`cnes-dc`)

## Resumo

O `cnes-dc` contém os microdados do arquivo de **Dados Complementares** do Cadastro Nacional de Estabelecimentos de Saúde (CNES). Cada registro (linha) representa um estabelecimento de saúde em uma competência mensal, com os atributos cadastrais complementares ao arquivo de Estabelecimentos (`ST`) — gestão, natureza jurídica e, sobretudo, a infraestrutura especializada declarada (hemoterapia, diálise, radioterapia, quimioterapia e perfusionistas) e os tipos de atendimento/conveniados prestados (`AP*CV*`). É a tabela que detalha a capacidade de alta complexidade e o perfil de atendimento do estabelecimento.

## Ficha técnica

<!-- gerado:ficha -->

## Origem e coleta

- **Arquivos preliminares:** Não
- **Documentação oficial no FTP:** `/dissemin/publicos/CNES/200508_/doc` (`IT_CNES_1706.pdf`)
- **Tabelas auxiliares no FTP:** `/dissemin/publicos/CNES/200508_/Auxiliar` (`TAB_CNES.zip`)

### Diretórios e Padrões de Arquivos (`meta.py`)

| Diretório FTP (`dir`) | Prefixo (`filename_prefix`) | Padrão (`filename_pattern`) | Extensão | Preliminar |
|---|---|---|---|---|
| `/dissemin/publicos/CNES/200508_/Dados/DC` | `DC` | UF + AA + MM (ex.: `SP2401`) | `dbc` | Não |

### Nomenclatura e Armazenamento Local

- **No servidor FTP (`ftp.datasus.gov.br`)**: exemplo real `DCSP2401.dbc` — `DC` é o prefixo de Dados Complementares, `SP` a UF, `24` o ano e `01` o mês de competência. Existem também arquivos `DCBR<AA><MM>.dbc`.
- **No armazenamento local do `datasus-fetcher`**: `data/cnes-dc/<AAAAMM>/cnes-dc_<AAAAMM>-<uf>@<AAAAMMDD>.dbc`, por exemplo `data/cnes-dc/202401/cnes-dc_202401-sp@20261016.dbc` (o sufixo `@AAAAMMDD` é a data do arquivo no FTP; arquivos preliminares levam `-preliminar` no nome do dataset).
- **Documentação e Tabelas Auxiliares associadas**: `IT_CNES_1706.pdf` (seção "Layout dos arquivos de Dados Complementares — DC*.dbf") e o pacote de domínios `TAB_CNES.zip`.

## Conteúdo

O arquivo `DC` é parte do mesmo sistema CNES (ver `cnes-st`), gerido pelo Ministério da Saúde via Secretaria Executiva/DATASUS e mantido pelos gestores estaduais e municipais. O CNES foi criado pela Portaria SAS/MS nº 403/2000, teve a FCES aprovada pela Portaria SAS/MS nº 511/2000 e foi reinstituído pela Portaria GM/MS nº 1.646/2015. Enquanto o `ST` traz a identidade, localização e classificação geral do estabelecimento, o `DC` aprofunda os requisitos de habilitação sanitária para procedimentos de alta complexidade e a caracterização dos atendimentos.

O **evento gerador** é o preenchimento/atualização da FCES no SCNES, na qual o estabelecimento declara se possui os requisitos físicos e de recursos humanos exigidos para determinadas políticas (por exemplo, diálise e hemoterapia, com campos como `DIALISE`, `HEMOTERA`, `QUIMRADI` e as quantidades de salas). A **unidade de análise é o estabelecimento na competência** (`CNES` + `COMPETEN`). Os campos `AP01CV*` a `AP07CV*` indicam, para sete grandes grupos de atendimento (internação, ambulatorial, SADT, urgência, outros, vigilância em saúde e regulação), se o estabelecimento atende aos convênios SUS, particular, plano de saúde público, plano de saúde privado, plano-seguro próprio e plano-seguro de terceiros.

Historicamente o arquivo `DC` acumulou colunas de diferentes ciclos do CNES — do cadastro de salas de hemodiálise, hemoterapia e dos requisitos de oncologia (radioterapia/quimioterapia) — e inclui os CNS dos responsáveis técnicos dessas áreas. Não há diretório preliminar; as bases são publicadas consolidadas por competência.

Aplicações analíticas típicas: identificação de serviços habilitados em alta complexidade (diálise, hemoterapia, oncologia), análise da oferta de atendimento por tipo de convênio (SUS vs. saúde suplementar), cálculo de capacidade de salas de procedimentos e apoio à regulação assistencial e à programação de políticas de alta complexidade.

### Cobertura observada

- Índice do FTP (2026-10): 6858 arquivos, de 2005-08 a 2026-09, 27 UF(s) com arquivos, última atualização em 2026-10-15.
- Conversão local de amostras (5 arquivo(s) Parquet, de 2005-10 a 2026-07), feita em 2026-11-16 com o `datasus-fetcher` 0.19.0: serve de base ao esquema de referência. Períodos fora das amostras podem ter colunas que não aparecem aqui.

### Variáveis de uso mais frequente (resumo da versão anterior desta página)

| Coluna (DBF) | Tipo / Formato | Descrição |
|---|---|---|
| `CNES` | String (7) | Número nacional do estabelecimento de saúde |
| `CODUFMUN` | String (7) | Código do município do estabelecimento: UF + MUNIC (sem dígito) |
| `COMPETEN` | String (`AAAAMM`) | Ano e mês de competência da informação |
| `PF_PJ` | String (1) | Indicador de pessoa: 1 - Física, 3 - Jurídica |
| `NIV_DEP` | String (1) | Grau de dependência: 1 - Individual, 3 - Mantida |
| `TP_UNID` | String (2) | Tipo de unidade (estabelecimento) |
| `NAT_JUR` | String (4) | Natureza jurídica |
| `DIALISE` | String (1) | Indica requisito de diálise para o CNES: 1 - Sim, 0 - Não |
| `HEMOTERA` | String (1) | Indica requisito de hemoterapia: 1 - Sim, 0 - Não |
| `QUIMRADI` | String (1) | Indica requisito de quimio/radioterapia: 1 - Sim, 0 - Não |
| `CNS_NEFR` | String (15) | CNS do médico nefrologista responsável |
| `S_HBSAGP` / `S_DPI` | Inteiro | Quantidade de salas HBsAG+ / de diálise peritoneal (DPI) |
| `AP01CV01` .. `AP07CV04` | String (1) | Tipos de atendimento prestado por grupo e convênio (1 - Sim, 0 - Não) |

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
| `codigo_cnes` | `CNES` | texto | de Dados Complementares - Nomenclatura (DC*.dbf) DESCRIÇÃO Número nacional do estabelecimento de saúde. | — | — |
| `codigo_municipio_estabelecimento` | `CODUFMUN` | texto | Código do município do estabelecimento: UF + MUNIC (sem dígito). | — | — |
| `cpf_cnpj_estabelecimento` | `CPF_CNPJ` | texto | CPF do estabelecimento, caso pessoa física ou CNPJ, caso pessoa jurídica. | — | — |
| `codigo_pessoa_fisica_juridica` | `PF_PJ` | texto | Indicador de pessoa: 1-Física 3-Jurídica. | — | — |
| `codigo_grau_dependencia` | `NIV_DEP` | texto | Grau de dependência, onde: 1-Individual 3-Mantida. | — | — |
| `cnpj_mantenedora` | `CNPJ_MAN` | texto | CNPJ da mantenedora do estabelecimento. | — | — |
| `codigo_retencao_tributos_mantenedora` | `COD_IR` | texto | Indica o tipo de retenção de tributos da mantenedora. | — | — |
| `codigo_regiao_saude` | `REGSAUDE` | texto | Código da região de saúde NOAS. | — | — |
| `codigo_microrregiao_saude` | `MICR_REG` | texto | Código da micro-região de saúde NOAS. | — | — |
| `codigo_distrito_sanitario` | `DISTRSAN` | texto | Código do distrito sanitário. | — | — |
| `codigo_vinculo_sus` | `VINC_SUS` | texto | Vínculo com SUS: 1-Sim 0-Não. | — | — |
| `codigo_distrito_administrativo` | `DISTRADM` | texto | Inicialmente chamado Distrito Administrativo, atualmente Código do Módulo Assistencial conforme tabela local, em conformidade com o Plano Diretor de Regionalização do Estado/Município. | — | — |
| `tipo_gestao` | `TPGESTAO` | texto | Gestão de saúde. | — | — |
| `codigo_esfera_administrativa` | `ESFERA_A` | texto | Código da esfera administrativa. | — | — |
| `codigo_retencao_tributos` | `RETENCAO` | texto | Código de retenção de tributos. | — | — |
| `codigo_atividade_ensino` | `ATIVIDAD` | texto | Código da atividade de ensino/pesquisa. | — | — |
| `codigo_natureza_organizacao` | `NATUREZA` | texto | Código da natureza da organização. | — | — |
| `codigo_fluxo_clientela` | `CLIENTEL` | texto | Código de FLUXO da clientela. | — | — |
| `tipo_unidade` | `TP_UNID` | texto | Tipo de unidade (estabelecimento). | — | — |
| `codigo_turno_atendimento` | `TURNO_AT` | texto | Código de turno de atendimento. | — | — |
| `codigo_nivel_hierarquia` | `NIV_HIER` | texto | Código do nível de hierarquia. | — | — |
| `tipo_prestador` | `TP_PREST` | texto | Tipo de Prestador. | — | — |
| `salas_hbsag_positivo` | `S_HBSAGP` | inteiro | Quantidade de salas HBsAg+ (de hemodiálise). | — | — |
| `salas_hbsag_negativo` | `S_HBSAGN` | inteiro | Quantidade de salas HBsAG-. | — | — |
| `salas_dpi` | `S_DPI` | inteiro | Quantidade de salas DPI. | — | — |
| `salas_dpac` | `S_DPAC` | inteiro | Quantidade de salas DPAC. | — | — |
| `salas_reuso_hbsag_positivo` | `S_REAGP` | inteiro | Quantidade de salas de reuso de HBsAG+. | — | — |
| `salas_reuso_hbsag_negativo` | `S_REAGN` | inteiro | Quantidade de salas de reuso de HBsAG- Quantidade de Salas de reuso de HCV+. | — | — |
| `salas_reuso_hcv` | `S_REHCV` | inteiro | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `quantidade_maquinas_proporcao` | `MAQ_PROP` | inteiro | Quantidade de máquinas de proporção. | — | — |
| `quantidade_outras_maquinas` | `MAQ_OUTR` | inteiro | Quantidade de outras máquinas. | — | — |
| `indicador_filtro_areia` | `F_AREIA` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `indicador_filtro_carvao` | `F_CARVAO` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `indicador_abrandador` | `ABRANDAD` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `indicador_deionizador` | `DEIONIZA` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `indicador_osmose_reversa` | `OSMOSE_R` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `indicador_outro_tratamento_agua` | `OUT_TRAT` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `cns_nefrologista` | `CNS_NEFR` | texto | CNS do MÉDICO NEFROLOGISTA RESPONSÀVEL. | — | — |
| `indicador_requisito_dialise` | `DIALISE` | texto | Indica a existência de algum REQUISITO DE DIÁLISE para este CNES, onde: 1-Sim 0-Não. | — | — |
| `quantidade_simuladores_radio` | `SIMUL_RD` | inteiro | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `quantidade_planejamento_radio` | `PLANJ_RD` | inteiro | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `salas_armazenamento_fontes` | `ARMAZ_FT` | inteiro | Número de salas de armazenamento de fontes - (Radioterapia). | — | — |
| `salas_confeccao_mascara` | `CONF_MAS` | inteiro | Número de salas confecção masc. - (Radioterapia). | — | — |
| `salas_molde` | `SALA_MOL` | inteiro | Número de salas de salas de molde - (Radioterapia). | — | — |
| `salas_bloco_personalizado` | `BLOCOPER` | inteiro | Número de salas de bloco personalizado - (Radioterapia). | — | — |
| `salas_armazenagem` | `S_ARMAZE` | inteiro | Número de salas de armazenagem. | — | — |
| `salas_preparo` | `S_PREPAR` | inteiro | Número de salas de preparo. | — | — |
| `salas_quimio_curta_duracao` | `S_QCDURA` | inteiro | Salas/Equipamentos de Quimio Curta duração. | — | — |
| `salas_quimio_longa_duracao` | `S_QLDURA` | inteiro | Salas/Equipamentos de Quimio de Longa Duração. | — | — |
| `salas_capela_fluxo_laminar` | `S_CPFLUX` | inteiro | Salas/Equipamentos de Capela Fluxo Laminar. | — | — |
| `quantidade_simuladores` | `S_SIMULA` | inteiro | Quantidade de Simuladores. | — | — |
| `quantidade_acelerador_linear_6mev` | `S_ACELL6` | inteiro | Quantidade de Acelerador Linear até 6 MeV. | — | — |
| `quantidade_acelerador_linear_maior_6mev_sem_eletrons` | `S_ALSEME` | inteiro | Quantidade de Acelerador Linear maior 6 MeV sem elétrons. | — | — |
| `quantidade_acelerador_linear_maior_6mev_eletrons` | `S_ALCOME` | inteiro | Quantidade de acelerador linear maior 6 MeV com elétrons. | — | — |
| `quantidade_ortovoltagem_10_50kv` | `ORTV1050` | inteiro | Quantidade de Equipamentos de Ortovoltagem 10-50 KV. | — | — |
| `quantidade_ortovoltagem_50_150kv` | `ORV50150` | inteiro | Quantidade de Equipamentos de Ortovoltagem 50-150 KV. | — | — |
| `quantidade_ortovoltagem_150_500kv` | `OV150500` | inteiro | Quantidade de Equipamentos de Ortovoltagem 150-500 KV. | — | — |
| `quantidade_unidade_cobalto` | `UN_COBAL` | inteiro | Quantidade de Unidade de Cobalto. | — | — |
| `quantidade_braquiterapia_baixa` | `EQBRBAIX` | inteiro | Quantidade de Equipamentos de Braquiterapia Baixa. | — | — |
| `quantidade_braquiterapia_media` | `EQBRMEDI` | inteiro | Quantidade de Equipamentos de Braquiterapia Média. | — | — |
| `quantidade_braquiterapia_alta` | `EQBRALTA` | inteiro | Quantidade de Equipamentos de Braquiterapia Alta. | — | — |
| `quantidade_monitor_area` | `EQ_MAREA` | inteiro | Quantidade de Monitor de Área. | — | — |
| `quantidade_monitor_individual` | `EQ_MINDI` | inteiro | Quantidade de Monitor Individual. | — | — |
| `quantidade_sistema_planejamento` | `EQSISPLN` | inteiro | Quantidade de sistema de Computação para Planejamento. | — | — |
| `quantidade_dosimetro_clinico` | `EQDOSCLI` | inteiro | Quantidade de dosímetro clínico. | — | — |
| `quantidade_fontes_seladas` | `EQFONSEL` | inteiro | Quantidade de fontes seladas. | — | — |
| `cns_administrador` | `CNS_ADM` | texto | CNS do médico responsável – ADMINISTRADOR OU RESPONSÁVEL TÉCNICO. | — | — |
| `cns_oncologista_pediatrico` | `CNS_OPED` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `cns_cirurgia_oncologica` | `CNS_CONC` | texto | CNS do médico responsável - por CIRURGIA ONCOLÓGICA. | — | — |
| `cns_oncologista_clinico` | `CNS_OCLIN` | texto | CNS do médico responsável - ONCOLOGISTA CLÍNICO. | — | — |
| `cns_radioterapeuta` | `CNS_MRAD` | texto | CNS do médico responsável - RADIOTERAPEUTA. | — | — |
| `cns_fisico_nuclear` | `CNS_FNUC` | texto | CNS do médico responsável - FÍSICO NUCLEAR Indica a existência de algum REQUISITO DE QUÍMIO/RÁDIO para este CNES, onde:. | — | — |
| `indicador_quimio_radio` | `QUIMRADI` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `salas_recepcao` | `S_RECEPC` | inteiro | 1-Sim 0-Não Número de salas de recepção. | — | — |
| `salas_triagem_hematologica` | `S_TRIHMT` | inteiro | Número de salas de triagem hematológica. | — | — |
| `salas_triagem_clinica` | `S_TRICLI` | inteiro | Número de salas de triagem clínica. | — | — |
| `salas_coleta` | `S_COLETA` | inteiro | Número de salas de coleta. | — | — |
| `salas_aferese` | `S_AFERES` | inteiro | Número de salas de aférese. | — | — |
| `salas_pre_estoque` | `S_PREEST` | inteiro | Número de salas de pré-estoque. | — | — |
| `salas_processamento` | `S_PROCES` | inteiro | Número de salas de processamento. | — | — |
| `salas_estoque` | `S_ESTOQU` | inteiro | Número de salas de estoque. | — | — |
| `salas_distribuicao` | `S_DISTRI` | inteiro | Número de salas de distribuição. | — | — |
| `salas_sorologia` | `S_SOROLO` | inteiro | Número de salas de sorologia. | — | — |
| `salas_imunohematologia` | `S_IMUNOH` | inteiro | Número de salas de imunohematologia. | — | — |
| `salas_pre_transfusionais` | `S_PRETRA` | inteiro | Número de salas pré-transfusionais. | — | — |
| `salas_hemostasia` | `S_HEMOST` | inteiro | Número de salas hemostasia. | — | — |
| `salas_controle_qualidade` | `S_CONTRQ` | inteiro | Número de salas de controle de qualidade. | — | — |
| `salas_biologia_molecular` | `S_BIOMOL` | inteiro | Número de salas de biologia molecular. | — | — |
| `salas_imunofenotipagem` | `S_IMUNFE` | inteiro | Número de salas de imunofenotipágem. | — | — |
| `salas_transfusao` | `S_TRANSF` | inteiro | Número de salas de transfusão. | — | — |
| `salas_seguimento_doador` | `S_SGDOAD` | inteiro | Número de salas seguimento doador. | — | — |
| `quantidade_cadeiras_reclinaveis` | `QT_CADRE` | inteiro | Quantidade de cadeiras reclináveis. | — | — |
| `quantidade_centrifugas_refrigeradas` | `QT_CENRE` | inteiro | Quantidade de centrífugas refrigeradas. | — | — |
| `quantidade_refrigeradores_sangue` | `QT_REFSA` | inteiro | Quantidade de refrigeradores para guarda de sangue. | — | — |
| `quantidade_congeladores_rapidos` | `QT_CONRA` | inteiro | Quantidade de congeladores rápidos. | — | — |
| `quantidade_extratores_plasma` | `QT_EXTPL` | inteiro | Quantidade de extratores automáticos de plasma. | — | — |
| `quantidade_freezers_18c` | `QT_FRE18` | inteiro | Quantidade de freezers –18ºC. | — | — |
| `quantidade_freezers_30c` | `QT_FRE30` | inteiro | Quantidade de freezers -30ºC. | — | — |
| `quantidade_agitadores_plaquetas` | `QT_AGIPL` | inteiro | Quantidade de agitadores de plaquetas. | — | — |
| `quantidade_seladoras` | `QT_SELAD` | inteiro | Quantidade de seladoras. | — | — |
| `quantidade_irradiadores_hemocomponentes` | `QT_IRRHE` | inteiro | Quantidade de irradiadores de hemocomponentes. | — | — |
| `quantidade_aglutinoscopios` | `QT_AGLTN` | inteiro | Quantidade de aglutinoscópio. | — | — |
| `quantidade_maquinas_aferese` | `QT_MAQAF` | inteiro | Quantidade de máquinas de aférese. | — | — |
| `quantidade_refrigeradores_reagentes` | `QT_REFRE` | inteiro | Quantidade de refrigeradores para guarda de reagentes. | — | — |
| `quantidade_refrigeradores_ass` | `QT_REFAS` | inteiro | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `quantidade_capelas_fluxo` | `QT_CAPFL` | inteiro | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `cns_hemoterapeuta` | `CNS_HMTR` | texto | CNS do médico responsável - HEMOTERAPEUTA. | — | — |
| `cns_hematologista` | `CNS_HMTL` | texto | CNS do médico responsável - HEMATOLOGISTA. | — | — |
| `cns_capacitado_responsavel` | `CNS_CRES` | texto | CNS do médico capacitado RESPONSÀVEL. | — | — |
| `cns_responsavel_tecnico` | `CNS_RTEC` | texto | CNS do responsável TÉCNICO / SOROLOGIA. | — | — |
| `indicador_requisito_hemoterapia` | `HEMOTERA` | texto | Indica a existência de algum REQUISITO DE HEMOTERAPIA para este CNES, onde: 1-Sim 0-Não. | — | — |
| `indicador_atendimento_01_convenio_01` | `AP01CV01` | texto | Atendimento prestado INTERNAÇÃO/Convenio SUS, onde: 1-Sim 0-Não. | — | — |
| `indicador_atendimento_01_convenio_02` | `AP01CV02` | texto | Atendimento prestado INTERNAÇÃO/Convenio PARTICULAR, onde: 1-Sim 0-Não. | — | — |
| `indicador_atendimento_01_convenio_05` | `AP01CV05` | texto | Atendimento prestado INTERNAÇÃO/Convenio PLANO de SAUDE PUBLICO, onde: 1-Sim 0-Não. | — | — |
| `indicador_atendimento_01_convenio_06` | `AP01CV06` | texto | Atendimento prestado INTERNAÇÃO/Convenio PLANO de SAUDE PRIVADO, onde: 1-Sim 0-Não. | — | — |
| `indicador_atendimento_01_convenio_03` | `AP01CV03` | texto | Atendimento prestado INTERNAÇÃO/Convenio PLANO-SEGURO PROPRIO, onde: 1-Sim 0-Não. | — | — |
| `indicador_atendimento_01_convenio_04` | `AP01CV04` | texto | Atendimento prestado INTERNAÇÃO/Convenio PLANO-SEGURO TERCEIRO, onde: 1-Sim 0-Não. | — | — |
| `indicador_atendimento_02_convenio_01` | `AP02CV01` | texto | Atendimento prestado ATENDIMENTO AMBULATORIAL/Convenio SUS, onde: 1-Sim 0-Não. | — | — |
| `indicador_atendimento_02_convenio_02` | `AP02CV02` | texto | Atendimento prestado ATENDIMENTO AMBULATORIAL/Convenio PARTICULAR, onde: 1-Sim 0-Não. | — | — |
| `indicador_atendimento_02_convenio_05` | `AP02CV05` | texto | Atendimento prestado ATENDIMENTO AMBULATORIAL/Convenio PLANO de SAUDE PUBLICO, onde: 1-Sim 0-Não. | — | — |
| `indicador_atendimento_02_convenio_06` | `AP02CV06` | texto | Atendimento prestado ATENDIMENTO AMBULATORIAL/Convenio PLANO de SAUDE PRIVADO, onde: 1-Sim 0-Não. | — | — |
| `indicador_atendimento_02_convenio_03` | `AP02CV03` | texto | Atendimento prestado ATENDIMENTO AMBULATORIAL/Convenio PLANO- SEGURO PROPRIO, onde: 1-Sim 0-Não. | — | — |
| `indicador_atendimento_02_convenio_04` | `AP02CV04` | texto | Atendimento prestado ATENDIMENTO AMBULATORIAL/Convenio PLANO- SEGURO TERCEIRO, onde: 1-Sim 0-Não. | — | — |
| `indicador_atendimento_03_convenio_01` | `AP03CV01` | texto | Atendimento prestado SADT/Convenio SUS, onde: 1-Sim 0-Não. | — | — |
| `indicador_atendimento_03_convenio_02` | `AP03CV02` | texto | Atendimento prestado SADT/Convenio PARTICULAR, onde: 1-Sim 0-Não. | — | — |
| `indicador_atendimento_03_convenio_05` | `AP03CV05` | texto | Atendimento prestado SADT/Convenio PLANO de SAUDE PUBLICO, onde: 1-Sim 0-Não. | — | — |
| `indicador_atendimento_03_convenio_06` | `AP03CV06` | texto | Atendimento prestado SADT/Convenio PLANO de SAUDE PRIVADO, onde: 1-Sim 0-Não. | — | — |
| `indicador_atendimento_03_convenio_03` | `AP03CV03` | texto | Atendimento prestado SADT/Convenio PLANO-SEGURO PROPRIO, onde: 1-Sim 0-Não. | — | — |
| `indicador_atendimento_03_convenio_04` | `AP03CV04` | texto | Atendimento prestado SADT/Convenio PLANO-SEGURO TERCEIRO, onde: 1-Sim 0-Não. | — | — |
| `indicador_atendimento_04_convenio_01` | `AP04CV01` | texto | Atendimento prestado URGENCIA/Convenio SUS, onde: 1-Sim 0-Não. | — | — |
| `indicador_atendimento_04_convenio_02` | `AP04CV02` | texto | Atendimento prestado URGENCIA/Convenio PARTICULAR, onde: 1-Sim 0-Não. | — | — |
| `indicador_atendimento_04_convenio_05` | `AP04CV05` | texto | Atendimento prestado URGENCIA/Convenio PLANO de SAUDE PUBLICO, onde: 1-Sim 0-Não. | — | — |
| `indicador_atendimento_04_convenio_06` | `AP04CV06` | texto | Atendimento prestado URGENCIA/Convenio PLANO de SAUDE PRIVADO, onde: 1-Sim 0-Não. | — | — |
| `indicador_atendimento_04_convenio_03` | `AP04CV03` | texto | Atendimento prestado URGENCIA/Convenio PLANO-SEGURO PROPRIO, onde: 1-Sim 0-Não. | — | — |
| `indicador_atendimento_04_convenio_04` | `AP04CV04` | texto | Atendimento prestado URGENCIA/Convenio PLANO-SEGURO TERCEIRO, onde: 1-Sim 0-Não. | — | — |
| `indicador_atendimento_05_convenio_01` | `AP05CV01` | texto | Atendimento prestado OUTROS/Convenio SUS, onde: 1-Sim 0-Não. | — | — |
| `indicador_atendimento_05_convenio_02` | `AP05CV02` | texto | Atendimento prestado OUTROS/Convenio PARTICULAR, onde: 1-Sim 0-Não. | — | — |
| `indicador_atendimento_05_convenio_05` | `AP05CV05` | texto | Atendimento prestado OUTROS/Convenio PLANO de SAUDE PUBLICO, onde: 1-Sim 0-Não. | — | — |
| `indicador_atendimento_05_convenio_06` | `AP05CV06` | texto | Atendimento prestado OUTROS/Convenio PLANO de SAUDE PRIVADO, onde: 1-Sim 0-Não. | — | — |
| `indicador_atendimento_05_convenio_03` | `AP05CV03` | texto | Atendimento prestado OUTROS/Convenio PLANO-SEGURO PROPRIO, onde: 1-Sim 0-Não. | — | — |
| `indicador_atendimento_05_convenio_04` | `AP05CV04` | texto | Atendimento prestado OUTROS/Convenio PLANO-SEGURO TERCEIRO, onde: 1-Sim 0-Não. | — | — |
| `indicador_atendimento_06_convenio_01` | `AP06CV01` | texto | Atendimento prestado VIGILANCIA EM SAUDE/Convenio SUS, onde: 1-Sim 0-Não. | — | — |
| `indicador_atendimento_06_convenio_02` | `AP06CV02` | texto | Atendimento prestado VIGILANCIA EM SAUDE/Convenio PARTICULAR, onde: 1-Sim 0-Não. | — | — |
| `indicador_atendimento_06_convenio_05` | `AP06CV05` | texto | Atendimento prestado VIGILANCIA EM SAUDE/Convenio PLANO de SAUDE PUBLICO, onde: 1-Sim 0-Não. | — | — |
| `indicador_atendimento_06_convenio_06` | `AP06CV06` | texto | Atendimento prestado VIGILANCIA EM SAUDE/Convenio PLANO de SAUDE PRIVADO, onde: 1-Sim 0-Não. | — | — |
| `indicador_atendimento_06_convenio_03` | `AP06CV03` | texto | Atendimento prestado VIGILANCIA EM SAUDE/Convenio PLANO-SEGURO PROPRIO, onde: 1-Sim 0-Não. | — | — |
| `indicador_atendimento_06_convenio_04` | `AP06CV04` | texto | Atendimento prestado VIGILANCIA EM SAUDE/Convenio PLANO-SEGURO TERCEIRO, onde: 1-Sim 0-Não. | — | — |
| `indicador_atendimento_07_convenio_01` | `AP07CV01` | texto | Atendimento prestado REGULACAO/Convenio SUS, onde: 1-Sim 0-Não. | — | — |
| `indicador_atendimento_07_convenio_02` | `AP07CV02` | texto | Atendimento prestado REGULACAO/Convenio PARTICULAR, onde: 1-Sim 0-Não. | — | — |
| `indicador_atendimento_07_convenio_05` | `AP07CV05` | texto | Atendimento prestado REGULACAO/Convenio PLANO de SAUDE PUBLICO, onde: 1-Sim 0-Não. | — | — |
| `indicador_atendimento_07_convenio_06` | `AP07CV06` | texto | Atendimento prestado REGULACAO/Convenio PLANO de SAUDE PRIVADO, onde: 1-Sim 0-Não. | — | — |
| `indicador_atendimento_07_convenio_03` | `AP07CV03` | texto | Atendimento prestado REGULACAO/Convenio PLANO-SEGURO PROPRIO, onde: 1-Sim 0-Não. | — | — |
| `indicador_atendimento_07_convenio_04` | `AP07CV04` | texto | Atendimento prestado REGULACAO/Convenio PLANO-SEGURO TERCEIRO, onde: 1-Sim 0-Não. | — | — |
| `indicador_atendimento_prestado` | `ATEND_PR` | texto | Indica a existência de algum atendimento prestado para este CNES, onde: 1-sim / 0-não. | — | — |
| `indicador_gestao_programa_3_estadual` | `GESPRG3E` | texto | Indicador se a gestão do programa é ESTADUAL, onde: 1-sim 0-não. | — | — |
| `indicador_gestao_programa_3_municipal` | `GESPRG3M` | texto | Indicador se a gestão do programa é MUNICIPAL, onde: 1-sim 0-não. | — | — |
| `indicador_gestao_programa_4_estadual` | `GESPRG4E` | texto | Indicador se a gestão da atividade ALTA COMPLEXIDADE do Nível de Atenção AMBULATORIAL é ESTADUAL, onde: 1-Sim 0-Não. | — | — |
| `indicador_gestao_programa_4_municipal` | `GESPRG4M` | texto | Indicador se a gestão da atividade ALTA COMPLEXIDADE do Nível de Atenção AMBULATORIAL é MUNICIPAL, onde: 1-Sim 0-Não. | — | — |
| `indicador_gestao_programa_6_estadual` | `GESPRG6E` | texto | Indicador se a gestão da atividade ALTA COMPLEXIDADE do Nível de Atenção HOSPITALAR é ESTADUAL, onde: 1-sim 0-não. | — | — |
| `indicador_gestao_programa_6_municipal` | `GESPRG6M` | texto | Indicador se a gestão da atividade ALTA COMPLEXIDADE do Nível de Atenção HOSPITALAR é MUNICIPAL, onde: 1-Sim 0-Não. | — | — |
| `indicador_nivel_atencao_ambulatorial` | `NIVATE_A` | texto | Indica a existência de Nível de Atenção AMBULATORIAL, de gestão Municipal/Estadual, para este CNES, onde: 1-sim 0-não. | — | — |
| `indicador_nivel_atencao_hospitalar` | `NIVATE_H` | texto | Indica a existência de Nível de Atenção HOSPITALAR, de gestão Municipal/Estadual, para este CNES, onde: 1-sim 0-não. | — | — |
| `competencia` | `COMPETEN` | data | Ano e Mês de competência da informação (AAAAMM). | — | — |
| `codigo_natureza_juridica` | `NAT_JUR` | texto | Natureza Jurídica de Profissionais - Nomenclatura (PF*.dbf). | — | — |
| `indicador_atendimento_01_convenio_07` | `AP01CV07` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `indicador_atendimento_02_convenio_07` | `AP02CV07` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `indicador_atendimento_03_convenio_07` | `AP03CV07` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `indicador_atendimento_04_convenio_07` | `AP04CV07` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `indicador_atendimento_05_convenio_07` | `AP05CV07` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `indicador_atendimento_06_convenio_07` | `AP06CV07` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `indicador_atendimento_07_convenio_07` | `AP07CV07` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `sigla_uf_arquivo` | `sigla_uf_arquivo` | texto | UF do arquivo de origem no FTP (sigla em minúsculas, ou br para arquivos nacionais), gravada pelo conversor. | — | — |

## No lake

- **Dataset no lake:** `datasus/cnes-dc`, particionado por `ano`, `mes` (diretórios `chave=valor`). A UF do arquivo de origem vai na coluna `sigla_uf_arquivo` (as linhas do período saem ordenadas por ela) e o nome do arquivo bruto, na coluna `_origem`; os arquivos de uma mesma partição compartilham um Parquet.
- **Chave:** sem chave natural declarada. Nenhuma combinação de colunas foi conferida como única nas amostras; para tirar duplicatas, defina a chave por consulta (ver Cuidados de uso).
- **Tipos nas amostras** (número de colunas): data: 1, inteiro: 69, texto: 102.
- **Transformações do conversor** (`datasus-fetcher` 0.19.0, `wrangle_datasus` e `LakeConverter`): nomes de coluna em minúsculas; textos aparados (espaços das pontas saem); valores de preenchimento (texto vazio, `NA`, `null`, `None` e códigos como `999999` e `00000000`, conforme a lista `SENTINEL_NULLS` do pacote) viram nulo; colunas de código (CID, CNES, município, procedimento, CEP, número de AIH e semelhantes) ficam como texto, preservando zeros à esquerda; colunas de data no formato `AAAAMMDD` viram data (valores inválidos interrompem a conversão em vez de virarem nulo); valores monetários com casas decimais ficam como decimal exato; registros marcados como excluídos no DBF são descartados; arquivos DBC sem nenhuma linha passam pela mesma limpeza dos demais (desde a 0.25.2; até a 0.25.1 saíam sem a limpeza).
- **Esquema de referência:** `cnes-dc.schema.json`, gerado por conversão local de amostras. Tipos listados com mais de um valor variam entre partições.

## Cuidados de uso

- o leiaute do `DC` mudou bastante ao longo dos anos (blocos de salas de radioterapia, hemoterapia e diálise foram acrescentados em competências distintas), de modo que nem todas as colunas existem em todas as competências — a leitura deve tolerar schema variável; os muitos campos `AP*CV*` exigem dicionário para decodificar grupo de atendimento + convênio; e o `DC` só cobre estabelecimentos que declaram essas características, devendo ser sempre lido em conjunto com o `ST`. (texto da versão anterior desta página; não reconferido nesta revisão.)
- **Colunas que não existem em todo o período:** 8 colunas aparecem só em parte das amostras (a coluna `Período` do dicionário dá o intervalo amostrado); consultas sobre vários períodos devem tolerar colunas ausentes (ex.: `pl.scan_parquet(..., missing_columns="insert")` ou `diagonal_relaxed`). Evidência: conversão local de amostras em 2026-11-16, `datasus-fetcher` 0.19.0.
- **Dado pessoal:** as colunas listadas em `dados_pessoais` no cabeçalho são o inventário por nome de coluna; atributos demográficos e territoriais (sexo, raça/cor, idade, município de residência) não entram na lista, mas combinados podem identificar uma pessoa.

## Exemplos

### Consulta sobre o lake (polars)

Quantas linhas há por período e por UF do arquivo de origem? (confere a cobertura do lake antes de qualquer análise)

```python
from pathlib import Path

import polars as pl

arquivos = sorted(Path("lake/datasus/cnes-dc").glob("**/*.parquet"))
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
datasus-fetcher list cnes-dc

# baixa um recorte, com a documentação oficial e as tabelas auxiliares (`--dry-run` só lista)
datasus-fetcher sync cnes-dc -o ./data --start 2024-01 --end 2024-12 --regions sp rj --docs --aux

# converte o que foi baixado para o lake (Parquet particionado)
datasus-fetcher convert -i ./data -o ./lake --dataset cnes-dc
```

## Referências

- **Servidor FTP do DATASUS**: `ftp://ftp.datasus.gov.br/dissemin/publicos/CNES/200508_/Dados/DC`
- **Portal de Transferência de Arquivos do DATASUS**: https://datasus.saude.gov.br/transferencia-de-arquivos/
- **TabNet DATASUS**: https://datasus.saude.gov.br/informacoes-de-saude-tabnet/
- **CNES — site oficial e Wiki CNES**: https://cnes.datasus.gov.br/ e https://wiki.saude.gov.br/cnes/
- **Nota Técnica `IT_CNES_1706.pdf`** (layout DC) e `TAB_CNES.zip`
- **Portaria GM/MS nº 1.646/2015** (institui o CNES)
- **PCDaS/Fiocruz — CNES**: https://pcdas.icict.fiocruz.br/conteudo/tecnico/cnes
