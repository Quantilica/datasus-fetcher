---
dataset:
  id: resp
  fonte: datasus
  titulo: Notificações de casos suspeitos de SCZ
  resumo: 'Notificações de casos suspeitos de SCZ do DATASUS: uma notificação individual
    de caso suspeito de Síndrome Congênita associada ao vírus Zika.'
  orgao: Ministério da Saúde — Secretaria de Vigilância em Saúde e Ambiente (SVSA)
  pagina_oficial: ftp://ftp.datasus.gov.br/dissemin/publicos/RESP/
  licenca: 'Sem licença declarada; dados públicos pela Lei 12.527/2011 (LAI) e Decreto
    8.777/2016 (declaração do próprio fetcher, `FetcherInfo.licenca`); os informes
    técnicos do DATASUS citam o art. 8º da LAI (transparência ativa): https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2011/lei/l12527.htm'
  periodicidade: anual (um arquivo por UF ou nacional, por ano)
  cobertura:
    inicio: '2015'
    fim: '2024'
  unidade: uma notificação individual de caso suspeito de Síndrome Congênita associada
    ao vírus Zika
  granularidade:
    espacial: município de residência da mãe e de notificação; um arquivo por UF
    temporal: data da notificação; arquivo anual
  formato_bruto: DBC (DBF comprimido com PKWARE DCL), codificação latin1, um arquivo
    por UF e ano
  lake:
    estado: convertido
    particoes:
    - ano
    chave: []
    colunas: 81
  dados_pessoais:
  - coluna: dt_nasc
    categoria: data de nascimento
  - coluna: ano_nasc
    categoria: ano de nascimento
  eras: []
  revisado_em: '2026-11-16'
  versao_fetcher: 0.19.0
  unidades_de_medida:
    idade_gestante: anos
    peso_nascer: g
    comprimento_nascer: cm
    perimetro_cefalico: cm
    diametro_cefalico: cm
    semanas_gestacao_diagnostico: semanas
---

# Notificações de casos suspeitos de SCZ (`resp`)

## Resumo

O `resp` contém as **notificações de casos suspeitos de Síndrome Congênita associada à infecção pelo vírus Zika (SCZ)**, incluindo microcefalia e outras alterações do sistema nervoso central, registradas no sistema **RESP (Registro de Eventos em Saúde Pública)**. Cada registro (linha) é uma **notificação individual** de um caso suspeito, com dados de notificação, residência, dados clínicos e de investigação laboratorial. É a base usada pelo Ministério da Saúde no monitoramento da emergência de saúde pública de 2015-2016 e nas análises de desfechos congênitos associados ao Zika.

## Ficha técnica

<!-- gerado:ficha -->

## Origem e coleta

- **Arquivos preliminares:** Não
- **Documentação oficial no FTP:** `/dissemin/publicos/RESP/DOCS` (`DIC_DADOS_RESP.txt`)
- **Tabelas auxiliares no FTP:** `/dissemin/publicos/RESP/AUXILIAR` (`tabresp.zip`)

### Diretórios e Padrões de Arquivos (`meta.py`)

| Diretório FTP (`dir`) | Prefixo (`filename_prefix`) | Padrão (`filename_pattern`) | Extensão | Preliminar |
|---|---|---|---|---|
| `/dissemin/publicos/RESP/DADOS` | `RESP` | UF + AA (ex.: `AC15`, `SP16`) | `dbc` | Não |

### Nomenclatura e Armazenamento Local

- **No servidor FTP (`ftp.datasus.gov.br`)**: exemplo real `RESPAC15.dbc` — `RESP` é o prefixo, `AC` a UF e `15` o ano (2015). Há um `.dbc` por UF e ano, de 2015 a 2024.
- **No armazenamento local do `datasus-fetcher`**: `data/resp/<AAAA>/resp_<AAAA>-<uf>@<AAAAMMDD>.dbc`, por exemplo `data/resp/2024/resp_2024-br@20261016.dbc` (o sufixo `@AAAAMMDD` é a data do arquivo no FTP; arquivos preliminares levam `-preliminar` no nome do dataset).
- **Documentação e Tabelas Auxiliares associadas**: em `RESP/DOCS` está `DIC_DADOS_RESP.txt` (dicionário de dados, com as variáveis e seus domínios); em `RESP/AUXILIAR` está `tabresp.zip`, com o arquivo `RESP.def` (definições) e tabelas de conversão `.cnv` usadas pelo TabWin.

## Conteúdo

Em resposta à **emergência de saúde pública** deflagrada a partir de 2015, quando se observou o aumento de casos de microcefalia e alterações do sistema nervoso central possivelmente associados à infecção pelo vírus Zika durante a gestação, o Ministério da Saúde implantou um **registro específico de notificação** — o sistema **RESP** — para captar os casos suspeitos de **Síndrome Congênita associada ao Zika (SCZ)**. O sistema complementa os instrumentos do SINAN para essa condição.

O **evento gerador** é a **notificação de um caso suspeito de SCZ/microcefalia** por uma unidade de saúde. A **unidade de análise é a notificação individual**, com os campos típicos de notificação (`TP_NOT`, `ID_AGRAVO`, `DT_NOTIFIC`, `SEM_NOT`, `NU_ANO`, `SG_UF_NOT`, `ID_MUNICIP`, `ID_REGIONA`, `ID_UNIDADE`), dados da mãe e da gestação (`CS_GESTANT`, `NU_IDADE_N`, `CS_SEXO`, `CS_RACA`, `CS_ESCOL_N`), residência (`SG_UF`, `ID_MN_RESI`, `ID_RG_RESI`), dados clínicos e de investigação (classificação final, critério de confirmação/descarte, resultados de exames e evolução), além de datas como `DT_SIN_PRI` (primeiros sintomas) e `DT_INVEST` (investigação).

Os dados são organizados por UF e ano (prefixo `RESP` + UF + dois dígitos do ano, ex.: `RESPAC15.dbc`) e cobrem 2015 a 2024. Apenas UFs com notificações aparecem (28 UFs). Não há diretório preliminar.

Aplicações analíticas típicas: monitoramento temporal e espacial da SCZ, cálculo de prevalência/incidência de microcefalia, análise de desfechos gestacionais, avaliação da completude e da qualidade da notificação, investigação de associação com arboviroses e avaliação da resposta à emergência.

### Cobertura observada

- Índice do FTP (2026-10): 280 arquivos, de 2015 a 2024, 28 UF(s) com arquivos, última atualização em 2024-07-01.
- Conversão local de amostras (5 arquivo(s) Parquet, de 2015 a 2024), feita em 2026-11-16 com o `datasus-fetcher` 0.19.0: serve de base ao esquema de referência. Períodos fora das amostras podem ter colunas que não aparecem aqui.

### Variáveis de uso mais frequente (resumo da versão anterior desta página)

| Coluna (DBF) | Tipo / Formato | Descrição |
|---|---|---|
| `TP_NOT` | String | Tipo de notificação (individual/negativa etc.) |
| `ID_AGRAVO` | String | Código do agravo (SCZ/Zika) |
| `DT_NOTIFIC` | Data (`AAAAMMDD`) | Data da notificação |
| `SEM_NOT` | String (`AAAAWW`) | Semana epidemiológica da notificação |
| `NU_ANO` | Inteiro | Ano de notificação |
| `SG_UF_NOT` | String (2) | UF do município notificante |
| `ID_MUNICIP` | String | Código do município notificante |
| `ID_UNIDADE` | String | Código da unidade notificante (CNES) |
| `DT_SIN_PRI` | Data (`AAAAMMDD`) | Data dos primeiros sintomas |
| `NU_IDADE_N` | String | Código de idade (unidade + valor) |
| `CS_SEXO` | String | Sexo do paciente |
| `CS_GESTANT` | String | Situação/idade gestacional |
| `CS_RACA` / `CS_ESCOL_N` | String | Raça/cor e escolaridade |
| `SG_UF` / `ID_MN_RESI` / `ID_RG_RESI` | String | UF, município e região de residência |
| `CLASSI_FIN` / `CRITERIO` | String | Classificação final e critério de confirmação/descarte |
| `DT_INVEST` | Data (`AAAAMMDD`) | Data da investigação |

> A lista completa de variáveis (inclusive as laboratoriais e de desfecho) está no dicionário `DIC_DADOS_RESP.txt` (documentação oficial no FTP).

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
| `codigo_sequencial` | `CO_SEQ` | texto | Código sequencial de identificação do registro na base. | — | — |
| `data_notificacao` | `DT_NOTIFIC` | data | Data de preenchimento do formulário de notificação. | — | — |
| `ano_notificacao` | `ANO_NOT` | inteiro | Ano da notificação (quatro dígitos). | — | — |
| `tipo_notificacao` | `TP_NOTIFIC` | texto | Tipo de notificação (1 a 6 conforme classificação do RESP). | — | — |
| `data_nascimento_mae` | `DT_NASCMAE` | data | Data de nascimento da gestante ou mãe. | — | — |
| `idade_gestante` | `IDADEGES` | inteiro | Idade da gestante ou mãe em anos. | anos | — |
| `codigo_raca_cor` | `RACACOR` | texto | Código de cor ou raça declarada (1 branca, 2 negra, 3 amarela, 4 parda, 5 indígena, 9 ignorado). | — | — |
| `codigo_regiao_residencia` | `REGIAORES` | texto | Código IBGE da macrorregião de residência (ou N quando não informado). | — | — |
| `codigo_uf_residencia` | `UFRES` | texto | Código IBGE da UF de residência da gestante ou mãe (ou NÃ quando não informado). | — | — |
| `codigo_municipio_residencia` | `CODMUNRES` | texto | Código IBGE do município de residência da gestante ou mãe (ou NÃO INFO). | — | — |
| `codigo_municipio_residencia_alt` | `ID_MN_RESI` | texto | Código IBGE do município de residência presente em parte dos arquivos (ou NÃO IN). | — | — |
| `sexo` | `SEXO` | texto | Sexo da criança, recém-nascido, feto ou natimorto (1 masculino, 2 feminino, 9 ignorado). | — | — |
| `data_nascimento` | `DT_NASC` | data | Data de nascimento da criança, recém-nascido ou feto. | — | — |
| `ano_nascimento` | `ANO_NASC` | inteiro | Ano de nascimento da criança, recém-nascido ou feto. | — | — |
| `peso_nascer` | `PESO` | inteiro | Peso ao nascer ou do natimorto em gramas. | g | — |
| `comprimento_nascer` | `COMPRIMENT` | inteiro | Comprimento ao nascer ou do natimorto em centímetros. | cm | — |
| `perimetro_cefalico` | `PERIMCEFAL` | número | Perímetro cefálico ao nascer ou do natimorto em centímetros. | cm | — |
| `diametro_cefalico` | `DIAMCEFAL` | número | Circunferência craniana intrauterina em centímetros. | cm | — |
| `codigo_microcefalia` | `MICROCEFAL` | texto | Tipo de alteração congênita detectada (1 a 4 ou 9). | — | — |
| `deficiencia_neurologica` | `DEF_NEURO` | lógico | Indica se foi informada deficiência neurológica. | — | — |
| `deficiencia_auditiva` | `DEF_AUDIT` | lógico | Indica se foi informada deficiência auditiva. | — | — |
| `deficiencia_visual` | `DEF_VISUAL` | lógico | Indica se foi informada deficiência visual. | — | — |
| `codigo_tipo_deteccao` | `TPDETECCAO` | texto | Momento em que foi identificada a alteração congênita (1 intrauterino, 2 pós-parto, 3 não detectada, 9 ignorado). | — | — |
| `semanas_gestacao_diagnostico` | `GEST_DIAG` | inteiro | Idade gestacional em semanas na detecção da alteração congênita. | semanas | — |
| `codigo_gravidez` | `GRAVIDEZ` | texto | Tipo de gravidez (1 única, 2 dupla, 3 tripla ou mais, 9 ignorado). | — | — |
| `codigo_classificacao_feto` | `CLASS_FETO` | texto | Classificação quanto ao período gestacional no parto (1 pré-termo, 2 a termo, 3 pós-termo). | — | — |
| `data_sintoma` | `DT_SINTOMA` | data | Data provável de início dos sintomas da gestante ou mãe. | — | — |
| `codigo_febre_gestacao` | `FEBRE_GES` | texto | Ocorrência de febre na gestação (1 sim, 2 não, 9 ignorado). | — | — |
| `codigo_exantema_gestacao` | `EXANT_GES` | texto | Ocorrência de exantema na gestação (1 a 3 trimestre, 4 não lembra, 5 não apresentou, 9 não sabe). | — | — |
| `prurido` | `PRURIDO` | lógico | Indica se foi informado prurido durante a gestação. | — | — |
| `conjuntivite` | `CONJUNTIV` | lógico | Indica se foi informada hiperemia conjuntival durante a gestação. | — | — |
| `dor_articular` | `DOR_ARTIC` | lógico | Indica se foi informada dor articular durante a gestação. | — | — |
| `dor_muscular` | `DOR_MUSC` | lógico | Indica se foi informada dor muscular durante a gestação. | — | — |
| `edema` | `EDEMA` | lógico | Indica se foi informado edema articular durante a gestação. | — | — |
| `cefaleia` | `CEFALEIA` | lógico | Indica se foi informada cefaleia durante a gestação. | — | — |
| `hipertrofia_ganglionar` | `HIPERT_GAN` | lógico | Indica se foi informada hipertrofia ganglionar durante a gestação. | — | — |
| `acometimento_neurologico` | `NEUROLOG` | lógico | Indica se foi informado acometimento neurológico durante a gestação. | — | — |
| `codigo_exame_storch` | `EXA_TORSCH` | texto | Diagnóstico laboratorial materno para STORCH (1 sim, 2 não, 9 ignorado). | — | — |
| `codigo_resultado_sifilis` | `RESUL_S` | texto | Resultado materno para sífilis (1 reagente, 2 não reagente, 3 indetectável, 4 não realizado, 9 ignorado). | — | — |
| `codigo_resultado_toxoplasmose` | `RESUL_TO` | texto | Resultado materno para toxoplasmose. | — | — |
| `codigo_resultado_citomegalovirus` | `RESUL_C` | texto | Resultado materno para citomegalovírus. | — | — |
| `codigo_resultado_herpes` | `RESUL_H` | texto | Resultado materno para herpes vírus. | — | — |
| `exame_zika_mae` | `RESUL_Z` | lógico | Indica diagnóstico laboratorial materno para vírus Zika. | — | — |
| `codigo_sorologia_igg_zika` | `SO_IGG_Z` | texto | Resultado materno de sorologia IgG para vírus Zika. | — | — |
| `codigo_sorologia_igm_zika` | `SO_IGM_Z` | texto | Resultado materno de sorologia IgM para vírus Zika. | — | — |
| `codigo_teste_rapido_igg_zika` | `TR_IGG_Z` | texto | Resultado materno de teste rápido IgG para vírus Zika. | — | — |
| `codigo_teste_rapido_igm_zika` | `TR_IGM_Z` | texto | Resultado materno de teste rápido IgM para vírus Zika. | — | — |
| `codigo_pcr_zika` | `PCR_Z` | texto | Resultado materno de PCR para vírus Zika. | — | — |
| `codigo_historico_arbovirose` | `HIST_ARBOV` | texto | Histórico de infecção recente por outros arbovírus (1 dengue, 2 chikungunya, 3 ambos, 4 sem histórico, 9 ignorado). | — | — |
| `codigo_historico_malformacao` | `HIST_MALFO` | texto | Histórico familiar de malformação congênita (1 sim, 2 não, 9 ignorado). | — | — |
| `codigo_exame_storch_rn` | `RNEXA_TORS` | texto | Diagnóstico laboratorial do recém-nascido para STORCH (1 sim, 2 não, 9 ignorado). | — | — |
| `codigo_resultado_sifilis_rn` | `RNRESUL_S` | texto | Resultado do recém-nascido para sífilis. | — | — |
| `codigo_resultado_toxoplasmose_rn` | `RNRESUL_TO` | texto | Resultado do recém-nascido para toxoplasmose. | — | — |
| `codigo_resultado_citomegalovirus_rn` | `RNRESUL_C` | texto | Resultado do recém-nascido para citomegalovírus. | — | — |
| `codigo_resultado_herpes_rn` | `RNRESUL_H` | texto | Resultado do recém-nascido para herpes vírus. | — | — |
| `exame_zika_rn` | `RNRESUL_Z` | lógico | Indica diagnóstico laboratorial do recém-nascido para vírus Zika. | — | — |
| `codigo_sorologia_igg_zika_rn` | `RNSO_IGG_Z` | texto | Resultado do recém-nascido de sorologia IgG para vírus Zika. | — | — |
| `codigo_sorologia_igm_zika_rn` | `RNSO_IGM_Z` | texto | Resultado do recém-nascido de sorologia IgM para vírus Zika. | — | — |
| `codigo_teste_rapido_igg_zika_rn` | `RNTR_IGG_Z` | texto | Resultado do recém-nascido de teste rápido IgG para vírus Zika. | — | — |
| `codigo_teste_rapido_igm_zika_rn` | `RNTR_IGM_Z` | texto | Resultado do recém-nascido de teste rápido IgM para vírus Zika. | — | — |
| `codigo_pcr_zika_rn` | `RNPCR_Z` | texto | Resultado do recém-nascido de PCR para vírus Zika. | — | — |
| `codigo_exame_ultrassom` | `EXAME_USS` | texto | Resultado da ultrassonografia na gestação. | — | — |
| `data_ultrassom` | `DT_USS` | data | Data da ultrassonografia realizada na gestação. | — | — |
| `codigo_exame_transfontanela` | `EXA_TRANSF` | texto | Resultado da ultrassonografia transfontanela. | — | — |
| `data_transfontanela` | `DT_TRANSF` | data | Data da ultrassonografia transfontanela. | — | — |
| `codigo_exame_tomografia` | `EXAME_TC` | texto | Resultado da tomografia computadorizada. | — | — |
| `data_tomografia` | `DT_TC` | data | Data da tomografia computadorizada. | — | — |
| `codigo_exame_ressonancia` | `EXAME_RS` | texto | Resultado da ressonância magnética. | — | — |
| `data_ressonancia` | `DT_RS` | data | Data da ressonância magnética. | — | — |
| `codigo_regiao_notificacao` | `REGIAONOT` | texto | Código IBGE da macrorregião do local de notificação (1 a 5). | — | — |
| `codigo_uf_notificacao` | `UFNOT` | texto | Código IBGE da UF do local de notificação. | — | — |
| `codigo_municipio_notificacao` | `CODMUNNOT` | texto | Código IBGE do município do local de notificação. | — | — |
| `codigo_obito` | `ST_OBITO` | texto | Evolução para óbito (1 sim, 2 não, 9 ignorado). | — | — |
| `data_obito` | `DT_OBITO` | data | Data do óbito. | — | — |
| `codigo_classificacao_final` | `CLASSIFIN` | texto | Classificação final do caso (1 confirmado a 6 excluído). | — | — |
| `codigo_etiologia` | `ETIOLOGIA` | texto | Etiologia identificada (1 Zika, 2 STORCH, 3 coinfecção, 4 desconhecida, 9 ignorado). | — | — |
| `criterio_classificacao` | `CRITERIO` | texto | Vetor de indicadores (S/N) dos critérios utilizados na classificação final. | — | — |
| `codigo_situacao_notificacao` | `STATUS_NOT` | texto | Situação do registro (1 ativo, 2 reativado, 3 inativo). | — | — |
| `data_ultima_alteracao` | `DT_ULT_ALT` | data | Data da última atualização do registro. | — | — |
| `frequencia` | `FREQUENCIA` | inteiro | Contagem auxiliar igual a 1 presente em parte dos arquivos. | — | — |
| `sigla_uf_arquivo` | `sigla_uf_arquivo` | texto | UF do arquivo de origem no FTP (sigla em minúsculas, ou br para arquivos nacionais), gravada pelo conversor. | — | — |

## No lake

- **Dataset no lake:** `datasus/resp`, particionado por `ano` (diretórios `chave=valor`). A UF do arquivo de origem vai na coluna `sigla_uf_arquivo` (as linhas do período saem ordenadas por ela) e o nome do arquivo bruto, na coluna `_origem`; os arquivos de uma mesma partição compartilham um Parquet.
- **Chave:** sem chave natural declarada. Nenhuma combinação de colunas foi conferida como única nas amostras; para tirar duplicatas, defina a chave por consulta (ver Cuidados de uso).
- **Tipos nas amostras** (número de colunas): data: 10, inteiro: 7, lógico: 13, número: 2, texto: 50.
- **Transformações do conversor** (`datasus-fetcher` 0.19.0, `wrangle_datasus` e `LakeConverter`): nomes de coluna em minúsculas; textos aparados (espaços das pontas saem); valores de preenchimento (texto vazio, `NA`, `null`, `None` e códigos como `999999` e `00000000`, conforme a lista `SENTINEL_NULLS` do pacote) viram nulo; colunas de código (CID, CNES, município, procedimento, CEP, número de AIH e semelhantes) ficam como texto, preservando zeros à esquerda; colunas de data no formato `AAAAMMDD` viram data (valores inválidos interrompem a conversão em vez de virarem nulo); valores monetários com casas decimais ficam como decimal exato; registros marcados como excluídos no DBF são descartados; arquivos DBC sem nenhuma linha passam pela mesma limpeza dos demais (desde a 0.25.2; até a 0.25.1 saíam sem a limpeza).
- **Esquema de referência:** `resp.schema.json`, gerado por conversão local de amostras. Tipos listados com mais de um valor variam entre partições.

## Cuidados de uso

- **Contagem em dobro:** a fonte publica um arquivo nacional e também os estaduais, e o lake guarda os dois. De 2015 a 2023 as linhas `br` somam o mesmo que as das 27 UFs, e em 2024 a diferença é de uma linha (539 contra 538), então somar tudo dobra o total. Use só um dos lados, de preferência o nacional: `dados.filter(pl.col("sigla_uf_arquivo") == "br")`.
- a notificação é **individual**, mas sujeita a subnotificação e a alterações retroativas; o sistema surgiu em 2015 para a emergência do Zika, portanto a série começa abruptamente; `NU_IDADE_N` codifica unidade (hora/dia/mês/ano) e valor; a cobertura varia por UF; e a base é pequena em volume mas deve ser analisada com atenção às definições de caso vigentes em cada período. (texto da versão anterior desta página; não reconferido nesta revisão.)
- **Dado pessoal:** as colunas listadas em `dados_pessoais` no cabeçalho são o inventário por nome de coluna; atributos demográficos e territoriais (sexo, raça/cor, idade, município de residência) não entram na lista, mas combinados podem identificar uma pessoa.

## Exemplos

### Consulta sobre o lake (polars)

Quantas linhas há por período e por UF do arquivo de origem? (confere a cobertura do lake antes de qualquer análise)

```python
from pathlib import Path

import polars as pl

arquivos = sorted(Path("lake/datasus/resp").glob("**/*.parquet"))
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
datasus-fetcher list resp

# baixa um recorte, com a documentação oficial e as tabelas auxiliares (`--dry-run` só lista)
datasus-fetcher sync resp -o ./data --start 2020 --end 2024 --docs --aux

# converte o que foi baixado para o lake (Parquet particionado)
datasus-fetcher convert -i ./data -o ./lake --dataset resp
```

## Referências

- **Servidor FTP do DATASUS**: `ftp://ftp.datasus.gov.br/dissemin/publicos/RESP/DADOS`
- **Portal de Transferência de Arquivos do DATASUS**: https://datasus.saude.gov.br/transferencia-de-arquivos/
- **TabNet DATASUS**: https://datasus.saude.gov.br/informacoes-de-saude-tabnet/
- **Ministério da Saúde — Síndrome Congênita associada ao Zika e microcefalia**: https://www.gov.br/saude/pt-br
- **Boletins Epidemiológicos do MS (SCZ/Zika)**
- **Dicionário `DIC_DADOS_RESP.txt`** e pacote `tabresp.zip` no FTP DATASUS
