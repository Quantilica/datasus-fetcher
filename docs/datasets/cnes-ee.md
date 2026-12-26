---
dataset:
  id: cnes-ee
  fonte: datasus
  titulo: Estabelecimento de Ensino
  resumo: 'Estabelecimento de Ensino do DATASUS: um registro de ensino/pesquisa de
    um estabelecimento, em uma competência.'
  orgao: Ministério da Saúde — Secretaria de Atenção Especializada à Saúde (SAES)
    e DATASUS
  pagina_oficial: ftp://ftp.datasus.gov.br/dissemin/publicos/CNES/
  licenca: 'Sem licença declarada; dados públicos pela Lei 12.527/2011 (LAI) e Decreto
    8.777/2016 (declaração do próprio fetcher, `FetcherInfo.licenca`); os informes
    técnicos do DATASUS citam o art. 8º da LAI (transparência ativa): https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2011/lei/l12527.htm'
  periodicidade: mensal (um arquivo por UF e competência)
  cobertura:
    inicio: 2007-03
    fim: 2021-07
  unidade: um registro de ensino/pesquisa de um estabelecimento, em uma competência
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
    colunas: 34
  dados_pessoais:
  - coluna: cpf_cnpj
    categoria: CPF ou CNPJ (do estabelecimento ou do prestador; pode ser CPF de pessoa
      física)
  - coluna: cod_cep
    categoria: CEP
  eras: []
  revisado_em: '2026-11-16'
  versao_fetcher: 0.19.0
  unidades_de_medida: null
---

# Estabelecimento de Ensino (`cnes-ee`)

## Resumo

O `cnes-ee` contém os microdados do arquivo de **Estabelecimento de Ensino** do Cadastro Nacional de Estabelecimentos de Saúde (CNES), que registra a condição de ensino/pesquisa dos estabelecimentos de saúde. Cada registro (linha) representa um **registro de ensino** (`SGRUPHAB`) de um estabelecimento, em uma competência, com vigência e portaria. Identifica estabelecimentos que desenvolvem atividades de ensino e pesquisa e que, por isso, recebem tratamento específico na certificação e no custeio.

## Ficha técnica

<!-- gerado:ficha -->

## Origem e coleta

- **Arquivos preliminares:** Não
- **Documentação oficial no FTP:** `/dissemin/publicos/CNES/200508_/doc` (`IT_CNES_1706.pdf`)
- **Tabelas auxiliares no FTP:** `/dissemin/publicos/CNES/200508_/Auxiliar` (`TAB_CNES.zip`)

### Diretórios e Padrões de Arquivos (`meta.py`)

| Diretório FTP (`dir`) | Prefixo (`filename_prefix`) | Padrão (`filename_pattern`) | Extensão | Preliminar |
|---|---|---|---|---|
| `/dissemin/publicos/CNES/200508_/Dados/EE` | `EE` | UF + AA + MM (ex.: `SP2401`) | `dbc` | Não |

### Nomenclatura e Armazenamento Local

- **No servidor FTP (`ftp.datasus.gov.br`)**: exemplo real `EESP2101.dbc` — `EE` (Estabelecimento de Ensino), `SP` (UF), `21` (ano), `01` (mês).
- **No armazenamento local do `datasus-fetcher`**: `data/cnes-ee/<AAAAMM>/cnes-ee_<AAAAMM>-<uf>@<AAAAMMDD>.dbc`, por exemplo `data/cnes-ee/202401/cnes-ee_202401-sp@20261016.dbc` (o sufixo `@AAAAMMDD` é a data do arquivo no FTP; arquivos preliminares levam `-preliminar` no nome do dataset).
- **Documentação e Tabelas Auxiliares associadas**: `IT_CNES_1706.pdf` (seção "Layout dos arquivos de Estabelecimento de Ensino — EE*.dbf") e `TAB_CNES.zip`.

## Conteúdo

O arquivo `EE` integra o CNES (Portarias SAS/MS nº 403/2000 e nº 511/2000; Portaria GM/MS nº 1.646/2015), mantido pelo Ministério da Saúde/DATASUS. A condição de "estabelecimento de ensino" é relevante para as políticas de formação e de residência em saúde e para a certificação de hospitais de ensino, além de influenciar o custeio de determinados serviços. O cadastro de ensino é alimentado no SCNES e refletido nos arquivos mensais.

O **evento gerador** é a atualização da condição de ensino no SCNES a cada competência. A **unidade de análise é o registro de ensino de um estabelecimento na competência** (`CNES` + `SGRUPHAB` + `COMPETEN`), com vigência em `CMPT_INI`/`CMPT_FIM` e a portaria em `PORTARIA`/`DTPORTAR`/`MAPORTAR`. Compartilha o bloco de habilitação/portaria com os arquivos `HB`, `GM`, `RC`, `EF` e `IN`.

**Importante**: a série histórica de `EE` no FTP foi **descontinuada** — os últimos arquivos publicados são de julho de 2021 (a cobertura aparece com 23 UFs, refletindo publicação parcial em alguns anos), diferentemente dos demais arquivos do CNES, que seguem atualizados. Para competências posteriores, a informação de ensino passou a ser tratada em outros campos/arquivos do CNES. Não há diretório preliminar.

Aplicações analíticas típicas: identificação de hospitais e unidades de ensino, estudos sobre a inserção do ensino nos serviços de saúde e apoio a políticas de formação e residência médica; em séries longas, recomenda-se usar o `EE` apenas até 2021.

### Cobertura observada

- Índice do FTP (2026-10): 3201 arquivos, de 2007-03 a 2021-07, 23 UF(s) com arquivos, última atualização em 2021-08-18.
- Conversão local de amostras (4 arquivo(s) Parquet, de 2007-04 a 2016-06), feita em 2026-11-16 com o `datasus-fetcher` 0.19.0: serve de base ao esquema de referência. Períodos fora das amostras podem ter colunas que não aparecem aqui.

### Variáveis de uso mais frequente (resumo da versão anterior desta página)

| Coluna (DBF) | Tipo / Formato | Descrição |
|---|---|---|
| `CNES` | String (7) | Número nacional do estabelecimento de saúde |
| `CODUFMUN` | String (6) | Código do município do estabelecimento (UF + MUNIC, sem dígito) |
| `COMPETEN` | String (`AAAAMM`) | Ano e mês de competência da informação |
| `SGRUPHAB` | String (4) | Código do grupo de habilitação/ensino |
| `CMPT_INI` / `CMPT_FIM` | String (`AAAAMM`) | Competência inicial / final de vigência |
| `DTPORTAR` | String (10) | Data da portaria |
| `PORTARIA` | String (50) | Identificação da portaria |
| `MAPORTAR` | String (`AAAAMM`) | Data da portaria formatada como competência |
| `TP_PREST` | String (2) | Tipo de prestador |
| `VINC_SUS` | String (2) | Vínculo com o SUS: 1 - Sim, 0 - Não |
| `NAT_JUR` | String (4) | Natureza jurídica |
| `TP_UNID` | String (2) | Tipo de unidade (estabelecimento) |
| `TPGESTAO` | String (1) | Tipo de gestão de saúde |
| `ATIVIDAD` | String (2) | Código da atividade de ensino/pesquisa |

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
| `codigo_municipio_estabelecimento` | `CODUFMUN` | texto | Código do município do estabelecimento UF+ MUNIC (sem dígito). | — | — |
| `codigo_regiao_saude` | `REGSAUDE` | texto | Código da região de saúde. | — | — |
| `codigo_microrregiao_saude` | `MICR_REG` | texto | Código da micro-região de saúde. | — | — |
| `codigo_distrito_sanitario` | `DISTRSAN` | texto | Código do distrito sanitário. | — | — |
| `codigo_distrito_administrativo` | `DISTRADM` | texto | Código do distrito administrativo. | — | — |
| `tipo_gestao` | `TPGESTAO` | texto | Gestão de saúde. | — | — |
| `codigo_pessoa_fisica_juridica` | `PF_PJ` | texto | Indicador de pessoa: 1-Física 3-Jurídica. | — | — |
| `cpf_cnpj_estabelecimento` | `CPF_CNPJ` | texto | CPF do Estabelecimento, caso pessoa física OU CNPJ, caso pessoa jurídica. | — | — |
| `codigo_grau_dependencia` | `NIV_DEP` | texto | Grau de dependência: 1-Individual 3-Mantida. | — | — |
| `cnpj_mantenedora` | `CNPJ_MAN` | texto | CNPJ da mantenedora do Estabelecimento. | — | — |
| `codigo_esfera_administrativa` | `ESFERA_A` | texto | Código da esfera administrativa. | — | — |
| `codigo_retencao_tributos` | `RETENCAO` | texto | Código de retenção de tributos. | — | — |
| `codigo_atividade_ensino` | `ATIVIDAD` | texto | Código da atividade de ensino. | — | — |
| `codigo_natureza_organizacao` | `NATUREZA` | texto | Código da natureza da organização. | — | — |
| `codigo_fluxo_clientela` | `CLIENTEL` | texto | Código de fluxo da clientela. | — | — |
| `tipo_unidade` | `TP_UNID` | texto | Tipo de unidade (Estabelecimento). | — | — |
| `codigo_turno_atendimento` | `TURNO_AT` | texto | Código de turno de atendimento. | — | — |
| `codigo_nivel_hierarquia` | `NIV_HIER` | texto | Código do nível de hierarquia. | — | — |
| `codigo_estabelecimento_terceiro` | `TERCEIRO` | texto | O estabelecimento é terceiro: 1-Sim 0-Não 2-não. | — | — |
| `cep` | `COD_CEP` | texto | CEP do estabelecimento. | — | — |
| `codigo_vinculo_sus` | `VINC_SUS` | texto | Vínculo com SUS: 1-Sim 0-Não. | — | — |
| `tipo_prestador` | `TP_PREST` | texto | Tipo de Prestador. | — | — |
| `codigo_habilitacao` | `SGRUPHAB` | texto | Código da habilitação. | — | — |
| `competencia_inicial` | `CMPT_INI` | data | Competência inicial. | — | — |
| `competencia_final` | `CMPT_FIM` | data | Competência final. | — | — |
| `texto_data_portaria` | `DTPORTAR` | texto | Data da portaria, como veio (DD/MM/AAAA). O ano 9000 (`01/01/9000`) é código de "sem portaria"; a data válida está em `data_portaria`. | — | — |
| `data_portaria` | `DTPORTAR_DATA` | data | Data da portaria, derivada de `texto_data_portaria` (DD/MM/AAAA): nula quando o texto é o código de ano 9000 ou não é data. | — | — |
| `texto_portaria` | `PORTARIA` | texto | Portaria. | — | — |
| `texto_competencia_portaria` | `MAPORTAR` | texto | Campo DT_PORTARIA formatado como AAAAMM, como veio. `900001` é código de "sem portaria"; a competência válida está em `competencia_portaria`. | — | — |
| `competencia_portaria` | `MAPORTAR_DATA` | data | Competência da portaria, derivada de `texto_competencia_portaria` (AAAAMM): nula quando o texto é o código `900001` ou não é data. | — | — |
| `competencia` | `COMPETEN` | data | Ano e Mês de competência da informação (AAAAMM). | — | — |
| `codigo_natureza_juridica` | `NAT_JUR` | texto | Natureza Jurídica de Estabelecimento Filantrópico - Nomenclatura. | — | — |
| `sigla_uf_arquivo` | `sigla_uf_arquivo` | texto | UF do arquivo de origem no FTP (sigla em minúsculas, ou br para arquivos nacionais), gravada pelo conversor. | — | — |

## No lake

- **Dataset no lake:** `datasus/cnes-ee`, particionado por `ano`, `mes` (diretórios `chave=valor`). A UF do arquivo de origem vai na coluna `sigla_uf_arquivo` (as linhas do período saem ordenadas por ela) e o nome do arquivo bruto, na coluna `_origem`; os arquivos de uma mesma partição compartilham um Parquet.
- **Chave:** sem chave natural declarada. Nenhuma combinação de colunas foi conferida como única nas amostras; para tirar duplicatas, defina a chave por consulta (ver Cuidados de uso).
- **Tipos nas amostras** (número de colunas): data: 3, texto: 29.
- **Transformações do conversor** (`datasus-fetcher` 0.19.0, `wrangle_datasus` e `LakeConverter`): nomes de coluna em minúsculas; textos aparados (espaços das pontas saem); valores de preenchimento (texto vazio, `NA`, `null`, `None` e códigos como `999999` e `00000000`, conforme a lista `SENTINEL_NULLS` do pacote) viram nulo; colunas de código (CID, CNES, município, procedimento, CEP, número de AIH e semelhantes) ficam como texto, preservando zeros à esquerda; colunas de data no formato `AAAAMMDD` viram data (valores inválidos interrompem a conversão em vez de virarem nulo); valores monetários com casas decimais ficam como decimal exato; registros marcados como excluídos no DBF são descartados; arquivos DBC sem nenhuma linha passam pela mesma limpeza dos demais (desde a 0.25.2; até a 0.25.1 saíam sem a limpeza).
- **Esquema de referência:** `cnes-ee.schema.json`, gerado por conversão local de amostras. Tipos listados com mais de um valor variam entre partições.

## Cuidados de uso

- série descontinuada em julho/2021 (não usar para datas posteriores); cobertura parcial em algumas UFs; leiaute quase idêntico a `HB`, `GM`, `RC`, `EF` e `IN`; e a vigência (`CMPT_INI`/`CMPT_FIM`) define os registros válidos na competência. (texto da versão anterior desta página; não reconferido nesta revisão.)
- **Colunas que não existem em todo o período:** 1 colunas aparecem só em parte das amostras (a coluna `Período` do dicionário dá o intervalo amostrado); consultas sobre vários períodos devem tolerar colunas ausentes (ex.: `pl.scan_parquet(..., missing_columns="insert")` ou `diagonal_relaxed`). Evidência: conversão local de amostras em 2026-11-16, `datasus-fetcher` 0.19.0.
- **Dado pessoal:** as colunas listadas em `dados_pessoais` no cabeçalho são o inventário por nome de coluna; atributos demográficos e territoriais (sexo, raça/cor, idade, município de residência) não entram na lista, mas combinados podem identificar uma pessoa.
- **Arquivos DBC vazios (corrigido):** até a 0.25.1, o conversor gravava o arquivo DBC sem nenhuma linha com os nomes originais das colunas em maiúsculas, mais `_deleted`, no Parquet daquele período (nas amostras, 1 arquivo estava assim). A 0.25.2 corrigiu o leitor, que passou a limpar o arquivo sem linhas como os demais, e a revisão 2 do conversor reconverte o dataset na conversão seguinte e regrava esses períodos. Evidência: conversão local de amostras em 2026-11-16, `datasus-fetcher` 0.19.0 (o defeito); CHANGELOG do `datasus-fetcher` (a correção do leitor na 0.25.2 e a revisão 2 do conversor).

## Exemplos

### Consulta sobre o lake (polars)

Quantas linhas há por período e por UF do arquivo de origem? (confere a cobertura do lake antes de qualquer análise)

```python
from pathlib import Path

import polars as pl

arquivos = sorted(Path("lake/datasus/cnes-ee").glob("**/*.parquet"))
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
datasus-fetcher list cnes-ee

# baixa um recorte, com a documentação oficial e as tabelas auxiliares (`--dry-run` só lista)
datasus-fetcher sync cnes-ee -o ./data --start 2024-01 --end 2024-12 --regions sp rj --docs --aux

# converte o que foi baixado para o lake (Parquet particionado)
datasus-fetcher convert -i ./data -o ./lake --dataset cnes-ee
```

## Referências

- **Servidor FTP do DATASUS**: `ftp://ftp.datasus.gov.br/dissemin/publicos/CNES/200508_/Dados/EE`
- **Portal de Transferência de Arquivos do DATASUS**: https://datasus.saude.gov.br/transferencia-de-arquivos/
- **TabNet DATASUS**: https://datasus.saude.gov.br/informacoes-de-saude-tabnet/
- **CNES — site oficial e Wiki CNES**: https://cnes.datasus.gov.br/ e https://wiki.saude.gov.br/cnes/
- **Nota Técnica `IT_CNES_1706.pdf`** (layout EE) e `TAB_CNES.zip`
- **Portaria GM/MS nº 1.646/2015** (institui o CNES)
- **PCDaS/Fiocruz — CNES**: https://pcdas.icict.fiocruz.br/conteudo/tecnico/cnes
