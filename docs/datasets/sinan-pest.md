---
dataset:
  id: sinan-pest
  fonte: datasus
  titulo: Peste
  resumo: 'Peste do DATASUS: uma ficha de notificação/investigação de peste.'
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
  unidade: uma ficha de notificação/investigação de peste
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
    colunas: 65
  unidades_de_medida: null
  dados_pessoais: nenhum
  eras: []
  revisado_em: '2026-11-16'
  versao_fetcher: 0.19.0
---

# Peste (`sinan-pest`)

## Resumo

O `sinan-pest` contém os microdados das notificações e investigações de casos de Peste (CID-10 A20) registrados no Sistema de Informação de Agravos de Notificação (SINAN). Cada registro representa a ficha individual de notificação/investigação de um caso suspeito ou confirmado de peste humana (formas bubônica, pulmonar ou septicêmica), digitado no SINAN Net/Sinan Online. A peste é de notificação compulsória imediata e permanece na lista nacional por sua relevância histórica e pelo risco de reativação nos bolsões naturais de roedores silvestres — especialmente os focos do semiárido nordestino.

## Ficha técnica

<!-- gerado:ficha -->

## Origem e coleta

- **Arquivos preliminares:** Sim (diretório `PRELIM`)
- **Documentação oficial no FTP:** `/dissemin/publicos/SINAN/DOCS`
- **Tabelas auxiliares no FTP:** `/dissemin/publicos/SINAN/AUXILIAR`

### Diretórios e Padrões de Arquivos (`meta.py`)

| Diretório FTP (`dir`) | Prefixo (`filename_prefix`) | Padrão (`filename_pattern`) | Extensão | Preliminar |
|---|---|---|---|---|
| `/dissemin/publicos/SINAN/DADOS/FINAIS` | `PEST` | UF + AA (2 dígitos; na prática consolidações `BR` anuais) | `dbc` | Não |
| `/dissemin/publicos/SINAN/DADOS/PRELIM` | `PEST` | UF + AA (2 dígitos) | `dbc` | Sim |

### Nomenclatura e Armazenamento Local

- **No servidor FTP (`ftp.datasus.gov.br`)**: exemplo real `PESTBR07.dbc` — prefixo `PEST`, `BR` (consolidação nacional) e `07` (ano 2007), até `PESTBR24.dbc` (2024); o arquivo do ano corrente fica em `PRELIM` (ex.: `PESTBR25.dbc`). A série é minúscula: ~42 kB no total, refletindo poucas notificações.
- **No armazenamento local do `datasus-fetcher`**: `data/sinan-pest/<AAAA>/sinan-pest_<AAAA>-<uf>@<AAAAMMDD>.dbc`, por exemplo `data/sinan-pest/2024/sinan-pest_2024-br@20261016.dbc` (o sufixo `@AAAAMMDD` é a data do arquivo no FTP; arquivos preliminares levam `-preliminar` no nome do dataset).
- **Documentação e Tabelas Auxiliares associadas**: em `SINAN/DOCS`: `Docs_TAB_SINAN.zip` e os PDFs de acesso/conversão/tabulação (`POP_I`, `POP_II`, `POP_III`); em `SINAN/AUXILIAR`: `TAB_SINANNET.zip`, `TAB_SINANONLINE.zip` e `POPT_Estimativa_TCU_2019_Sinan.zip`.

## Conteúdo

A peste é uma zoonose infecciosa causada pela bactéria *Yersinia pestis*, transmitida ao homem por pulgas de roedores. No Brasil, persiste a vigilância da peste nos focos naturais consolidados pela literatura técnica: planalto da Borborema (Paraíba, Pernambuco e Alagoas), serra da Ibiapaba e Chapada do Araripe (Ceará), credo do Sudoeste da Bahia e planaltos do Piauí/Pernambuco. Nestes ecossistemas, roedores silvestres e comensais infectados e suas pulgas mantêm o potencial de reativação, ainda que casos humanos confirmados sejam raríssimos nas últimas décadas. A vigilância é da SVSA/MS, com o agravo constando da lista de notificação compulsória imediata da Portaria SVS/MS nº 5/2006 e da consolidação vigente (Portaria GM/MS nº 204/2016).

O evento gerador é a **Ficha de Investigação da Peste** do SINAN (ficha `Peste_v5`), preenchida diante do caso suspeito — pessoa com febre aguda acompanhada de linfadenopatia dolorosa (bubão), pneumonia grave com insuficiência respiratória rápida ou septicemia, com vínculo epidemiológico com área de foco — e concluída com exames laboratoriais (coloração de esfregaço/bisnaga, cultivo, serologia anti-F1 e PCR conforme disponibilidade) e o desfecho. A unidade de análise é o caso suspeito/confirmado individual, em número muito pequeno no Brasil (a base publica poucas notificações por ano).

Marcos do sistema: a ficha v5 data do período SINAN Net (2005-2006) e a vigilância integra o monitoramento de roedores e pulgas nos focos, além da notificação negativa anual dos municípios dos bolsões. Como o volume de casos humanos é mínimo, a base praticamente registra investigações de casos suspeitos, mantidas para assegurar a continuidade do estado de vigilância da peste no país.

Aplicações analíticas: monitoramento da endemicidade e da reativação nos bolsões naturais, descrição de casos confirmados (formas clínicas, letalidade), e verificação da operacionalidade da notificação negativa nos municípios sob vigilância.

### Cobertura observada

- Índice do FTP (2026-10): 19 arquivos, de 2007 a 2025, 1 UF(s) com arquivos, última atualização em 2026-02-12.
- Conversão local de amostras (3 arquivo(s) Parquet, de 2007 a 2016), feita em 2026-11-16 com o `datasus-fetcher` 0.19.0: serve de base ao esquema de referência. Períodos fora das amostras podem ter colunas que não aparecem aqui.

### Variáveis de uso mais frequente (resumo da versão anterior desta página)

| Coluna (DBF) | Tipo / Formato | Descrição |
|---|---|---|
| `TP_NOT` | String / Inteiro | Tipo de notificação (2 - Individual) |
| `ID_AGRAVO` | String | Agravo notificado (Peste — CID-10 A20) |
| `DT_NOTIF` | Data (`AAAAMMDD`) | Data da notificação (campo-chave; compulsória imediata) |
| `SEM_NOT` | Inteiro (`AAAASS`) | Semana epidemiológica da notificação |
| `NU_ANO` | Inteiro | Ano de notificação |
| `SG_UF_NOT` | String (2) | UF do município de notificação |
| `ID_MUNICIP` | String (6/7) | Código IBGE do município de notificação |
| `ID_UNIDADE` | String (7) | CNES da unidade notificadora |
| `DT_SIN_PRI` | Data (`AAAAMMDD`) | Data de início dos sintomas |
| `SEM_PRI` | Inteiro (`AAAASS`) | Semana epidemiológica de início dos sintomas |
| `CS_SEXO` | String (1) | Sexo (M/F/I) |
| `NU_IDADE_N` | Inteiro composto | Idade com dígito de unidade na primeira posição |
| `ID_MN_RESI` | String (6/7) | Município de residência (IBGE) |
| `DT_INVEST` | Data (`AAAAMMDD`) | Data da investigação |
| `CLASSI_FIN` | Inteiro | Classificação final (1 - Confirmado, 5 - Descartado; dicionário específico do agravo) |
| `CRITERIO` | Inteiro | Critério de confirmação (1 - Laboratorial, 2 - Clínico-epidemiológico, 3 - Em investigação) |
| `EVOLUCAO` | Inteiro | Evolução (1 - Cura, 2 - Óbito pelo agravo, 3 - Óbito por outras causas, 9 - Ignorado) |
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
| `data_investigacao` | `DT_INVEST` | data | Data da Investigação. Data em que ocorreu a investigação – informar a data da 1ª visita ao paciente. | — | — |
| `codigo_ocupacao` | `ID_OCUPA_N` | texto | Ocupação/Ramo de atividade econômica. Informar a atividade exercida pelo paciente no setor formal, informal ou autônomo ou sua última atividade exercida quando paciente for desempregado. O ramo de atividade econômica do. | — | — |
| `codigo_risco` | `CO_RISCO` | texto | A ocorrência cumpre condições básicas de risco ?. | — | — |
| `epi_peste` | `EPI_PESTE` | texto | O caso está associado a eventos positivos de importância epidemiológica para Peste ?. | — | — |
| `com_pest` | `COM_PEST` | texto | Os sinais e sintomas são compatíveis com a definição de caso ?. | — | — |
| `sin_gang` | `SIN_GANG` | texto | Sintomatologia específica ganglionar. | — | — |
| `sin_pulm` | `SIN_PULM` | texto | Manifestação clínica registrada na ficha de Peste (`SIN_PULM`); o dicionário consultado não define o campo isoladamente. | — | — |
| `tratado` | `TRATADO` | texto | Caso Tratado. | — | — |
| `codigo_criterio_confirmacao` | `CRITERIO` | texto | Critério de confirmação/descarte. | — | — |
| `codigo_classificacao_final` | `CLASSI_FIN` | texto | Classificação Final. | — | — |
| `con_gravid` | `CON_GRAVID` | texto | Gravidade. | — | — |
| `codigo_uf_infeccao` | `COUFINF` | texto | UF (provável da fonte de infecção). Sigla da unidade federada onde o paciente foi provavelmente infectado. | — | — |
| `codigo_pais_infeccao` | `COPAISINF` | texto | País (provável da fonte de infecção). País onde o paciente foi provavelmente infectado. | — | — |
| `codigo_municipio_infeccao` | `COMUNINF` | texto | Município (provável da fonte de infecção). Código do município onde o paciente foi provavelmente infectado. O nome está associado. | — | — |
| `codigo_doenca_trabalho` | `DOENCA_TRA` | texto | Doença relacionada ao trabalho. Se o paciente adquiriu a doença em decorrência das condições/situação do trabalho. | — | — |
| `codigo_evolucao` | `EVOLUCAO` | texto | Evolução do caso. | — | — |
| `data_encerramento` | `DT_ENCERRA` | data | Data do Encerramento. Data do encerramento do processo de investigação do caso. | — | — |
| `data_digitacao` | `DT_DIGITA` | data | Data de digitação. Data de Digitação da primeira inclusão da notificação no sistema. | — | — |
| `data_obito` | `DT_OBITO` | data | Data de óbito. | — | — |
| `con_classi` | `CON_CLASSI` | texto | Classificação da forma clínica. | — | — |
| `lab_esfr` | `LAB_ESFR` | texto | Exame Bacteriológico Esfregaço. | — | — |
| `data_s1` | `DT_S1` | data | Data da Coleta S1. | — | — |
| `lab_hemo` | `LAB_HEMO` | texto | Exame Bacteriológico Hemocultura. | — | — |
| `data_s2` | `DT_S2` | data | Data da Coleta S2. | — | — |
| `elisa1` | `ELISA1` | texto | Resultado da Sorologia para ELISA – S1. | — | — |
| `elisa2` | `ELISA2` | texto | Resultado da Sorologia para ELISA – S2. | — | — |
| `hemo_igm` | `HEMO_IGM` | texto | Resultado da Hemoaglutinação - IgM. | — | — |
| `hemo_igg` | `HEMO_IGG` | texto | Resultado da Hemoaglutinação - IgG. | — | — |
| `igm_t1` | `IGM_T1` | texto | Resultado da Hemoaglutinação – IgM Título. | — | — |
| `igg_t2` | `IGG_T2` | texto | Resultado da Hemoaglutinação – IgG Título. | — | — |
| `codigo_focal` | `CO_FOCAL` | texto | Instituído controle focal?. | — | — |
| `codigo_autoctone` | `TPAUTOCTO` | texto | O caso é Autóctone de residência?. Indica se o caso é autóctone do município de residência. | — | — |
| `ano_nascimento` | `ANO_NASC` | inteiro | Campo ANO_NASC do dataset sinan-pest. | — | — |
| `data_transferencia_distrito_municipal` | `DT_TRANSDM` | data | Campo DT_TRANSDM do dataset sinan-pest. | — | — |
| `data_transferencia_regional_municipal` | `DT_TRANSRM` | data | Campo DT_TRANSRM do dataset sinan-pest. | — | — |
| `data_transferencia_regional_saude` | `DT_TRANSRS` | data | Campo DT_TRANSRS do dataset sinan-pest. | — | — |
| `data_transferencia_secretaria_estadual` | `DT_TRANSSE` | data | Campo DT_TRANSSE do dataset sinan-pest. | — | — |
| `data_transferencia_secretaria_municipal` | `DT_TRANSSM` | data | Campo DT_TRANSSM do dataset sinan-pest. | — | — |
| `data_transferencia_unidade` | `DT_TRANSUS` | data | Campo DT_TRANSUS do dataset sinan-pest. | — | — |
| `numero_lote_horizontal` | `NU_LOTE_H` | texto | Campo NU_LOTE_H do dataset sinan-pest. | — | — |
| `numero_lote_vertical` | `NU_LOTE_V` | texto | Campo NU_LOTE_V do dataset sinan-pest. | — | — |
| `sigla_uf_arquivo` | `sigla_uf_arquivo` | texto | UF do arquivo de origem no FTP (sigla em minúsculas, ou br para arquivos nacionais), gravada pelo conversor. | — | — |

## No lake

- **Dataset no lake:** `datasus/sinan-pest`, particionado por `ano` (diretórios `chave=valor`). A UF do arquivo de origem vai na coluna `sigla_uf_arquivo` (as linhas do período saem ordenadas por ela) e o nome do arquivo bruto, na coluna `_origem`; os arquivos de uma mesma partição compartilham um Parquet.
- **Chave:** sem chave natural declarada. Nenhuma combinação de colunas foi conferida como única nas amostras; para tirar duplicatas, defina a chave por consulta (ver Cuidados de uso).
- **Tipos nas amostras** (número de colunas): data: 5, inteiro: 2, texto: 55.
- **Transformações do conversor** (`datasus-fetcher` 0.19.0, `wrangle_datasus` e `LakeConverter`): nomes de coluna em minúsculas; textos aparados (espaços das pontas saem); valores de preenchimento (texto vazio, `NA`, `null`, `None` e códigos como `999999` e `00000000`, conforme a lista `SENTINEL_NULLS` do pacote) viram nulo; colunas de código (CID, CNES, município, procedimento, CEP, número de AIH e semelhantes) ficam como texto, preservando zeros à esquerda; colunas de data no formato `AAAAMMDD` viram data (valores inválidos interrompem a conversão em vez de virarem nulo); valores monetários com casas decimais ficam como decimal exato; registros marcados como excluídos no DBF são descartados; arquivos DBC sem nenhuma linha passam pela mesma limpeza dos demais (desde a 0.25.2; até a 0.25.1 saíam sem a limpeza).
- **Colunas renomeadas por colidir com partição** (SINAN): `UF` vira `uf_hospital`.
- **Esquema de referência:** `sinan-pest.schema.json`, gerado por conversão local de amostras. Tipos listados com mais de um valor variam entre partições.

## Cuidados de uso

- **Autóctone (`codigo_autoctone`) sem rótulo:** "Não" comparáveis: 0; "Sim" ou "Não" com municípios diferentes: 0. O `rotular` só liga a coluna com as três condições: no máximo 30% dos "Não" comparáveis (municípios de residência e de infecção preenchidos) com infecção na residência; pelo menos 90% de "Não" quando os municípios diferem; e 100 ou mais "Não" comparáveis. Os códigos seguem no dado. Para decidir autoctonia, compare `codigo_municipio_infeccao` com `codigo_municipio_residencia`.
- volume minúsculo (~42 kB em 19 consolidações) — quase todas as fichas correspondem a casos investigados nos bolsões; maior parte das fichas corresponde a casos descartados e poucos confirmados; atenção ao município provável de infecção ao usar as colunas de residência, pois a exposição de campo pode ocorrer em município diverso do de notificação. (texto da versão anterior desta página; não reconferido nesta revisão.)
- **Dado pessoal:** as colunas listadas em `dados_pessoais` no cabeçalho são o inventário por nome de coluna; atributos demográficos e territoriais (sexo, raça/cor, idade, município de residência) não entram na lista, mas combinados podem identificar uma pessoa.
- **Arquivos DBC vazios (corrigido):** até a 0.25.1, o conversor gravava o arquivo DBC sem nenhuma linha com os nomes originais das colunas em maiúsculas, mais `_deleted`, no Parquet daquele período (nas amostras, 2 arquivos estavam assim). A 0.25.2 corrigiu o leitor, que passou a limpar o arquivo sem linhas como os demais, e a revisão 2 do conversor reconverte o dataset na conversão seguinte e regrava esses períodos. Evidência: conversão local de amostras em 2026-11-16, `datasus-fetcher` 0.19.0 (o defeito); CHANGELOG do `datasus-fetcher` (a correção do leitor na 0.25.2 e a revisão 2 do conversor).

## Exemplos

### Consulta sobre o lake (polars)

Quantas fichas foram notificadas por ano e UF de notificação?

```python
from pathlib import Path

import polars as pl

arquivos = sorted(Path("lake/datasus/sinan-pest").glob("**/*.parquet"))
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
datasus-fetcher list sinan-pest

# baixa um recorte, com a documentação oficial e as tabelas auxiliares (`--dry-run` só lista)
datasus-fetcher sync sinan-pest -o ./data --start 2020 --end 2024 --regions br --docs --aux

# converte o que foi baixado para o lake (Parquet particionado)
datasus-fetcher convert -i ./data -o ./lake --dataset sinan-pest
```

## Referências

- **Servidor FTP do DATASUS**: `ftp://ftp.datasus.gov.br/dissemin/publicos/SINAN/DADOS/FINAIS` e `.../SINAN/DADOS/PRELIM`
- **Portal de Transferência de Arquivos do DATASUS**: https://datasus.saude.gov.br/transferencia-de-arquivos/
- **TabNet DATASUS**: https://datasus.saude.gov.br/informacoes-de-saude-tabnet/
- **Portal SINAN — Peste**: https://portalsinan.saude.gov.br/peste
- **Portaria GM/MS nº 204/2016** e **Guia de Vigilância em Saúde (SVSA/MS)** — capítulo Peste
- **PCDaS/Fiocruz — SINAN**: https://pcdas.icict.fiocruz.br/conteudo/tecnico/sinan
