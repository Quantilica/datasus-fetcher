---
dataset:
  id: sisprenatal-pn
  fonte: datasus
  titulo: Pré-Natal
  resumo: 'Pré-Natal do DATASUS: um registro de acompanhamento de gestante.'
  orgao: Ministério da Saúde — DATASUS
  pagina_oficial: ftp://ftp.datasus.gov.br/dissemin/publicos/SISPRENATAL/
  licenca: 'Sem licença declarada; dados públicos pela Lei 12.527/2011 (LAI) e Decreto
    8.777/2016 (declaração do próprio fetcher, `FetcherInfo.licenca`); os informes
    técnicos do DATASUS citam o art. 8º da LAI (transparência ativa): https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2011/lei/l12527.htm'
  periodicidade: mensal (um arquivo por UF e competência)
  cobertura:
    inicio: 2012-01
    fim: 2014-12
  unidade: um registro de acompanhamento de gestante
  granularidade:
    espacial: município de residência da gestante e da unidade de saúde; um arquivo
      por UF
    temporal: competência (mês)
  formato_bruto: DBC (DBF comprimido com PKWARE DCL), codificação latin1, um arquivo
    por UF e competência mensal
  lake:
    estado: convertido
    particoes:
    - ano
    - mes
    chave: []
    colunas: 38
  unidades_de_medida:
    quantidade_consultas_num: consultas
    idade_gestante: anos
    quantidade_consultas: consultas
  dados_pessoais:
  - coluna: nu_cns
    categoria: Cartão Nacional de Saúde (CNS)
  eras: []
  revisado_em: '2026-11-16'
  versao_fetcher: 0.19.0
---

# Pré-Natal (`sisprenatal-pn`)

## Resumo

Microdados do SISPRENATAL (Sistema de Monitoramento e Avaliação do Pré-Natal, Parto, Puerpério e Criança) do Ministério da Saúde, com registros de acompanhamento de gestantes no SUS entre 2012 e 2014. A unidade de registro é o acompanhamento da gestante, por UF e mês.

## Ficha técnica

<!-- gerado:ficha -->

## Origem e coleta

- **Arquivos preliminares:** Não
- **Documentação oficial no FTP:** Não aplicável (o catálogo `meta.docs` não define diretório de documentação para este sistema)
- **Tabelas auxiliares no FTP:** `/dissemin/publicos/SISPRENATAL/201201_/Auxiliar`

### Diretórios e Padrões de Arquivos (`meta.py`)

| Diretório FTP (`dir`) | Prefixo (`filename_prefix`) | Padrão (`filename_pattern`) | Extensão | Preliminar |
|---|---|---|---|---|
| `/dissemin/publicos/SISPRENATAL/201201_/Dados` | `PN` | `uf_year2_month_pattern` — UF (2 letras) + ano (2 dígitos) + mês (2 dígitos) | `dbc` | Não |

### Nomenclatura e Armazenamento Local

- **No servidor FTP (`ftp.datasus.gov.br`)**: `PNSP1201.dbc` — `PN` (pré-natal) + `SP` (UF) + `12` (ano 2012) + `01` (mês).
- **No armazenamento local do `datasus-fetcher`**: `data/sisprenatal-pn/<AAAAMM>/sisprenatal-pn_<AAAAMM>-<uf>@<AAAAMMDD>.dbc`, por exemplo `data/sisprenatal-pn/202401/sisprenatal-pn_202401-sp@20261016.dbc` (o sufixo `@AAAAMMDD` é a data do arquivo no FTP; arquivos preliminares levam `-preliminar` no nome do dataset).
- **Documentação e Tabelas Auxiliares associadas**:
  - Documentação: nenhum arquivo catalogado em `documentation/sisprenatal.json` (não há `meta.docs` para `sisprenatal`); o dicionário de variáveis está dentro do pacote de tabulação listado abaixo.
  - Tabelas auxiliares (`datasus-metadata/metadata/auxiliary/sisprenatal.json`):
    - `/dissemin/publicos/SISPRENATAL/201201_/Auxiliar/TAB_SISPRENATAL.zip` (3.8 MB)

## Conteúdo

O SISPRENATAL foi criado pelo Ministério da Saúde para acompanhar a implementação do Programa de Humanização no Pré-Natal e Nascimento (PHPN, Portaria GM/MS nº 569/2000) e, depois, da Rede Cegonha (2011), registrando o cadastro da gestante, as consultas, os exames e a imunização do pré-natal, além de dados do parto e do puerpério. Sua gestão cabe à área técnica de saúde da mulher (SAPS/MS), com o DATASUS como desenvolvedor.

O instrumento de coleta é a ficha de cadastramento da gestante e as fichas de acompanhamento do pré-natal, digitadas pelas unidades de saúde no sistema. A unidade de análise é a gestante acompanhada (ou o evento de acompanhamento, conforme o arquivo mensal), o que implica atenção a duplicidades entre meses.

A versão disponibilizada no FTP cobre janeiro/2012 a dezembro/2014 (36 competências, 27 UF, ~232 MB), a fase final do sistema legado antes da migração para os sistemas de informação da atenção básica (e-SUS AB/SISAB) e para a estratégia de pré-natal via cadastros ambulatoriais. A cobertura é parcial: municípios que não digitavam no SISPRENATAL ficam fora ou subrepresentados.

Aplicações: proporção de gestantes com 6 ou mais consultas (adequação do pré-natal), início precoce do pré-natal (1º trimestre), realização de exames de rotina (sífilis, HIV), imunização antitetânica e realização de consulta puerperal; análises de qualidade do pré-natal comparadas aos dados do SINASC (`sinasc-dn`).

### Cobertura observada

- Índice do FTP (2026-10): 944 arquivos, de 2012-01 a 2014-12, 27 UF(s) com arquivos, última atualização em 2015-01-06.
- Conversão local de amostras (3 arquivo(s) Parquet, de 2012-02 a 2014-03), feita em 2026-11-16 com o `datasus-fetcher` 0.19.0: serve de base ao esquema de referência. Períodos fora das amostras podem ter colunas que não aparecem aqui.

### Variáveis de uso mais frequente (resumo da versão anterior desta página)

Nomes verificados contra o arquivo real `PNSP1408.dbc` (36 colunas). Não há municípios de residência da gestante, apenas o da UBS.

| Coluna (DBF) | Tipo / Formato | Descrição |
|---|---|---|
| `NU_ANO_GES` | String (4) | Ano da gestação. |
| `DT_ATEND` | String `AAAAMM` | Competência do atendimento. |
| `CO_UF_IBGE` | String (2) | UF (código IBGE). |
| `CO_MUN_UBS` | String (IBGE, 6) | Município da unidade básica de saúde. |
| `CO_PAIS` | String (3) | País da gestante. |
| `NU_GESTA` / `CO_GESTANT` | String | Número da gestação e identificador da gestante no sistema. |
| `NU_CNS` / `NU_NIS` / `NU_NIS_REP` | String (15) | Cartão Nacional de Saúde e NIS da gestante e do responsável (dados pessoais: tratar conforme a LGPD). |
| `NU_IDADE` | String (15) | Idade da gestante. |
| `DS_ZONA` | String (50) | Zona de residência (descrição). |
| `CO_ESC_GP` / `CO_RAC_GP` / `CO_ETN_GP` / `CO_STF_GP` | String | Escolaridade, raça, etnia e situação familiar da gestante. |
| `DT_DUM` / `DT_DPP` | String `AAAAMMDD` | Data da última menstruação e data provável do parto. |
| `DT_INC` | String `AAAAMMDD` | Data de inclusão do registro. |
| `CO_TPO_GRA` | String (10) | Tipo de gravidez. |
| `ST_GRA_ANT` / `ST_GRA_PLA` / `ST_AUX_DSL` / `ST_GESTAC` | String (1) | Indicadores: gravidez anterior, planejada, auxílio e situação da gestação. |
| `QT_AB_ECT` / `QT_AB_GER` / `QT_AB_MOL` | String (3) | Histórico de abortamentos: ectópicos, gerais e molares. |
| `QT_MOR_APS` / `QT_MOR_PS` / `QT_NSC_MOR` / `QT_NSC_VIV` | String (3) | Mortes (antes e após o primeiro semestre de vida), nascidos mortos e nascidos vivos anteriores. |
| `QT_PRT_CIR` / `QT_PRT_FOR` / `QT_PRT_VAG` | String (3) | Partos anteriores: cesáreos, fórceps e vaginais. |
| `QT_CONS` / `QT_CONSULT` | Inteiro / String (3) | Número de consultas de pré-natal (mesma informação em duas colunas). |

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
| `ano_gestacao` | `NU_ANO_GES` | inteiro | Ano da gestação (quatro dígitos). | — | — |
| `data_atendimento` | `DT_ATEND` | data | Data ou competência do atendimento de pré-natal. | — | — |
| `codigo_uf` | `CO_UF_IBGE` | texto | Código IBGE da unidade da federação do atendimento. | — | — |
| `codigo_gestacao` | `NU_GESTA` | texto | Identificador numérico da gestação no sistema (preservado como texto). | — | — |
| `codigo_gestante` | `CO_GESTANT` | texto | Código da gestante no sistema (zerado nos arquivos conferidos). | — | — |
| `codigo_pais` | `CO_PAIS` | texto | Código do país de nascimento da gestante. | — | — |
| `cns_gestante` | `NU_CNS` | texto | Cartão Nacional de Saúde codificado da gestante. | — | — |
| `idade_gestante` | `NU_IDADE` | inteiro | Idade da gestante em anos. | anos | — |
| `nis_gestante` | `NU_NIS` | texto | Número de Identificação Social (NIS) da gestante. | — | — |
| `nis_responsavel` | `NU_NIS_REP` | texto | Número de Identificação Social (NIS) do responsável. | — | — |
| `zona_residencia` | `DS_ZONA` | texto | Zona de residência da gestante (URBANA, RURAL, PERIURBANA ou IGNORADO). | — | — |
| `quantidade_abortos_ectopica` | `QT_AB_ECT` | inteiro | Quantidade de abortos por gravidez ectópica. | — | — |
| `quantidade_abortos_geral` | `QT_AB_GER` | inteiro | Quantidade de abortos em geral. | — | — |
| `quantidade_abortos_molar` | `QT_AB_MOL` | inteiro | Quantidade de abortos por gravidez molar. | — | — |
| `quantidade_mortos_apos_parto` | `QT_MOR_APS` | inteiro | Quantidade de filhos mortos após o parto. | — | — |
| `quantidade_mortos_antes_parto` | `QT_MOR_PS` | inteiro | Quantidade de filhos mortos antes do parto. | — | — |
| `quantidade_nascidos_mortos` | `QT_NSC_MOR` | inteiro | Quantidade de nascidos mortos. | — | — |
| `quantidade_nascidos_vivos` | `QT_NSC_VIV` | inteiro | Quantidade de nascidos vivos. | — | — |
| `quantidade_partos_cesareos` | `QT_PRT_CIR` | inteiro | Quantidade de partos cirúrgicos (cesáreas). | — | — |
| `quantidade_partos_forceps` | `QT_PRT_FOR` | inteiro | Quantidade de partos com fórceps. | — | — |
| `quantidade_partos_vaginais` | `QT_PRT_VAG` | inteiro | Quantidade de partos vaginais. | — | — |
| `auxilio_deslocamento` | `ST_AUX_DSL` | lógico | Indicador de auxílio deslocamento (S ou N; sem definição oficial consultada). | — | — |
| `gravidez_anterior` | `ST_GRA_ANT` | lógico | Indicador de gravidez anterior (S ou N; sem definição oficial consultada). | — | — |
| `gravidez_planejada` | `ST_GRA_PLA` | lógico | Indicador de gravidez planejada (S ou N; sem definição oficial consultada). | — | — |
| `data_ultima_menstruacao` | `DT_DUM` | data | Data da última menstruação. | — | — |
| `data_provavel_parto` | `DT_DPP` | data | Data provável do parto. | — | — |
| `codigo_tipo_gravidez` | `CO_TPO_GRA` | texto | Código do tipo de gravidez. | — | — |
| `codigo_escolaridade` | `CO_ESC_GP` | texto | Código de escolaridade da gestante. | — | — |
| `codigo_raca_cor` | `CO_RAC_GP` | texto | Código de raça/cor da gestante. | — | — |
| `codigo_etnia` | `CO_ETN_GP` | texto | Código de etnia indígena da gestante. | — | — |
| `codigo_situacao_familiar` | `CO_STF_GP` | texto | Código de situação familiar da gestante. | — | — |
| `codigo_municipio_ubs` | `CO_MUN_UBS` | texto | Código IBGE do município da unidade básica de saúde (6 dígitos). | — | — |
| `quantidade_consultas_num` | `QT_CONS` | inteiro | Quantidade de consultas de pré-natal (campo numérico na fonte). | consultas | — |
| `quantidade_consultas` | `QT_CONSULT` | inteiro | Quantidade de consultas de pré-natal (campo textual na fonte). | consultas | — |
| `situacao_gestacao` | `ST_GESTAC` | texto | Situação da gestação (A aberta, F finalizada). | — | — |
| `data_inclusao` | `DT_INC` | data | Data de inclusão do registro no sistema. | — | — |
| `sigla_uf_arquivo` | `sigla_uf_arquivo` | texto | UF do arquivo de origem no FTP (sigla em minúsculas, ou br para arquivos nacionais), gravada pelo conversor. | — | — |

## No lake

- **Dataset no lake:** `datasus/sisprenatal-pn`, particionado por `ano`, `mes` (diretórios `chave=valor`). A UF do arquivo de origem vai na coluna `sigla_uf_arquivo` (as linhas do período saem ordenadas por ela) e o nome do arquivo bruto, na coluna `_origem`; os arquivos de uma mesma partição compartilham um Parquet.
- **Chave:** sem chave natural declarada. Nenhuma combinação de colunas foi conferida como única nas amostras; para tirar duplicatas, defina a chave por consulta (ver Cuidados de uso).
- **Tipos nas amostras** (número de colunas): data: 4, inteiro: 14, lógico: 3, texto: 17.
- **Transformações do conversor** (`datasus-fetcher` 0.19.0, `wrangle_datasus` e `LakeConverter`): nomes de coluna em minúsculas; textos aparados (espaços das pontas saem); valores de preenchimento (texto vazio, `NA`, `null`, `None` e códigos como `999999` e `00000000`, conforme a lista `SENTINEL_NULLS` do pacote) viram nulo; colunas de código (CID, CNES, município, procedimento, CEP, número de AIH e semelhantes) ficam como texto, preservando zeros à esquerda; colunas de data no formato `AAAAMMDD` viram data (valores inválidos interrompem a conversão em vez de virarem nulo); valores monetários com casas decimais ficam como decimal exato; registros marcados como excluídos no DBF são descartados; arquivos DBC sem nenhuma linha passam pela mesma limpeza dos demais (desde a 0.25.2; até a 0.25.1 saíam sem a limpeza).
- **Esquema de referência:** `sisprenatal-pn.schema.json`, gerado por conversão local de amostras. Tipos listados com mais de um valor variam entre partições.

## Cuidados de uso

- **Dado pessoal:** as colunas listadas em `dados_pessoais` no cabeçalho são o inventário por nome de coluna; atributos demográficos e territoriais (sexo, raça/cor, idade, município de residência) não entram na lista, mas combinados podem identificar uma pessoa.

## Exemplos

### Consulta sobre o lake (polars)

Quantas linhas há por período e por UF do arquivo de origem? (confere a cobertura do lake antes de qualquer análise)

```python
from pathlib import Path

import polars as pl

arquivos = sorted(Path("lake/datasus/sisprenatal-pn").glob("**/*.parquet"))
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
datasus-fetcher list sisprenatal-pn

# baixa um recorte, com a documentação oficial e as tabelas auxiliares (`--dry-run` só lista)
datasus-fetcher sync sisprenatal-pn -o ./data --start 2024-01 --end 2024-12 --docs --aux

# converte o que foi baixado para o lake (Parquet particionado)
datasus-fetcher convert -i ./data -o ./lake --dataset sisprenatal-pn
```

## Referências

- **Servidor FTP do DATASUS**: `ftp://ftp.datasus.gov.br/dissemin/publicos/SISPRENATAL/201201_/Dados`
- **Portal de Transferência de Arquivos do DATASUS**: https://datasus.saude.gov.br/transferencia-de-arquivos/
- **TabNet DATASUS**: https://datasus.saude.gov.br/informacoes-de-saude-tabnet/
- **Ministério da Saúde — Programa de Humanização no Pré-Natal e Nascimento (PHPN)**, Portaria GM/MS nº 569/2000, e Rede Cegonha (Portaria GM/MS nº 1.459/2011).
- **Pacote de tabulação no FTP**: `TAB_SISPRENATAL.zip` (inclui o dicionário de variáveis e arquivos de conversão).
- **PCDaS / Fiocruz**: https://pcdas.icict.fiocruz.br/
- **Wiki Saúde** (DATASUS): https://wiki.saude.gov.br/
