# datasus-fetcher: Download de microdados do DATASUS

![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg?style=flat-square) ![Python](https://img.shields.io/badge/python-3.12+-blue.svg?style=flat-square)

**datasus-fetcher** é um pacote Python e ferramenta de linha de comando de alta performance para baixar em massa microdados do [DATASUS](https://datasus.saude.gov.br) (`ftp.datasus.gov.br`), descompactar arquivos `.dbc` nativamente em Rust e converter microdados para formato colunar Parquet otimizado para análise.

Para a documentação completa, consulte **[https://docs.quantilica.com](https://docs.quantilica.com)**.

## Por que usar datasus-fetcher?

- **Descompactação nativa em Rust** — rotinas de alta performance compiladas in-tree com Maturin e PyO3 (`_datasus_dbc`), liberando a GIL e sem dependência de runtime externo
- **Tratamento e conversão para Parquet** — extra opcional `analysis` (`polars`, `pyarrow`, `fastdbf`, `dbfread`, `quantilica-analytics`) com saneamento de sentinelas nulos (`""`, `"NA"`, `"999999"`, `"00000000"`), preservação de zeros à esquerda em códigos (município, CID-10, CBO, CNES, procedimento) e parsing de datas
- **133 datasets** cobrindo todos os principais sistemas de informação de saúde do Brasil, todos com contratos tipados de colunas (`src/datasus_fetcher/contratos/`)
- **320+ GB** de microdados históricos, com séries que remontam a 1979
- **Downloads multi-thread** — conexões paralelas configuráveis para maior velocidade
- **Filtros precisos** — recorte por intervalo de datas e/ou UF antes de baixar
- **Verificação de integridade** — pula arquivos já baixados comparando tamanhos
- **Retentativas automáticas** — até 3 tentativas em erros de FTP
- **Versionamento de arquivos** — preserva cada versão baixada lado a lado com nome datado (`@AAAAMMDD`); versões antigas podem ser movidas para outro diretório com o subcomando `archive`
- **Documentação e tabelas auxiliares** — baixe dicionários de dados e tabelas de referência junto com os microdados

## Instalação

Pela CLI unificada (recomendado):

```bash
quantilica install datasus
# com o extra de análise (comandos convert e pipeline):
quantilica install datasus --extra analysis
```

Como biblioteca num projeto, a partir do índice próprio (este pacote não é publicado no PyPI):

```bash
uv add datasus-fetcher --index https://index.quantilica.com/simple/
# com o extra de análise:
uv add 'datasus-fetcher[analysis]' --index https://index.quantilica.com/simple/
```

A extensão Rust vem pronta nos wheels do índice, sem compilar: Linux (x86_64 e aarch64, `manylinux2014`), macOS (Intel e Apple Silicon) e Windows x64, para Python 3.12 ou superior (wheel `cp312-abi3`). Em outra combinação (Alpine/musl, Python com free-threading) o instalador usa o código-fonte, que exige a toolchain Rust e o `maturin`.

O download e a descompactação nativa DBC → DBF não exigem dependências analíticas. O extra `analysis` traz Polars, `fastdbf` e `dbfread` para a leitura direta, a limpeza e a conversão para Parquet.

## Uso Rápido

Baixar SIH-RD (Internações Hospitalares) para São Paulo, Rio de Janeiro e Minas Gerais, de 2020 a 2023:

```sh
datasus-fetcher sync sih-rd -o /caminho/para/dados \
    --start 2020-01 \
    --end 2023-12 \
    --regions sp --regions rj --regions mg
```

Baixar todos os datasets (atenção: 320+ GB no total):

```sh
datasus-fetcher sync -o /caminho/para/dados
```

## CLI

O `datasus-fetcher` expõe sete subcomandos:

```
datasus-fetcher <subcommand> [options]

Subcommands:
  sync        Baixa arquivos de microdados
  check       Verifica o estado local contra o FTP e gera plano JSON para o sync
  list        Inspeciona datasets disponíveis no FTP
  archive     Move versões antigas para um diretório de arquivo
  decompress  Descompacta arquivo ou diretório .dbc em .dbf nativamente em Rust
  convert     Converte arquivos brutos (.dbc/.dbf e bases .zip) para o Lake Hive Parquet
  pipeline    Executa download e conversão para o Lake Hive Parquet em lote
```

---

### `sync` — Baixar microdados

```sh
datasus-fetcher sync [DATASETS...] [OPTIONS]
```

| Argumento | Descrição |
|---|---|
| `DATASETS` | Um ou mais códigos de dataset (ex: `sih-rd cnes-st`). Omita para baixar todos. |
| `-s, --system SYSTEM` | Sistema(s) a sincronizar (ex: `sim`, `sih`). Aceita vírgulas e múltiplas ocorrências. |
| `-o, --output DIR` | Diretório local onde os arquivos serão armazenados (padrão: `/data/datasus`). |
| `--start PERIOD` | Início do filtro de datas. Formato: `YYYY` ou `YYYY-MM`. |
| `--end PERIOD` | Fim do filtro de datas. Formato: `YYYY` ou `YYYY-MM`. |
| `--regions UF` | Código de UF em minúsculas (ex: `sp`, `rj`, `br`). Repita a opção para múltiplas UFs. |
| `-t, --threads N` | Número de downloads simultâneos (padrão: `2`). |
| `--from-plan PATH` | Baixa somente entradas com ação `download` de um plano gerado por `check`. |
| `--force` | Ignora a checagem de frescor local (arquivo/sidecar) e baixa todas as entradas selecionadas. |
| `--docs` | Também baixa a documentação oficial dos datasets. |
| `--aux` | Também baixa as tabelas de referência auxiliares. |
| `--dry-run` | Lista os arquivos que seriam baixados (com tamanhos e totais) sem baixar. |
| `--verbose` | Ativa logs detalhados. |

**Exemplos:**

```sh
# Notificações de Dengue (SINAN) — todos os anos, todos os estados
datasus-fetcher sync -o ./data sinan-deng

# Estabelecimentos CNES para o Nordeste inteiro, a partir de 2015
datasus-fetcher sync -o ./data cnes-st \
    --start 2015-01 \
    --regions al --regions ba --regions ce --regions ma --regions pb --regions pe --regions pi --regions rn --regions se

# Declarações de óbito SIM (CID-10) de 2000 a 2023
datasus-fetcher sync -o ./data sim-do-cid10 \
    --start 2000 --end 2023

# Accelerar downloads com mais threads paralelas
datasus-fetcher sync -o ./data sih-rd --threads 4

# Múltiplos datasets em uma chamada
datasus-fetcher sync -o ./data \
    sinasc-dn sim-do-cid10 sih-rd \
    --start 2010-01 --end 2023-12

# HIV: adultos, crianças e gestantes — histórico completo
datasus-fetcher sync -o ./data \
    sinan-hiva sinan-hivc sinan-hivg sinan-hive

# Mortalidade materna e infantil — ambas versões CID
datasus-fetcher sync -o ./data \
    sim-domat-cid10 sim-doinf-cid09 sim-doinf-cid10

# CNES completo para São Paulo, anos recentes
datasus-fetcher sync -o ./data \
    cnes-st cnes-pf cnes-lt cnes-eq cnes-ep \
    --start 2020-01 \
    --regions sp

# Tríade da sífilis: adquirida, congênita e em gestante
datasus-fetcher sync -o ./data \
    sinan-sifa sinan-sifc sinan-sifg \
    --start 2010 --end 2023

# AIH Reduzida (SIH-RD) para o Sul — últimos 5 anos
datasus-fetcher sync -o ./data sih-rd \
    --start 2019-01 --end 2023-12 \
    --regions pr --regions rs --regions sc

# Produção ambulatorial (SIA-PA) para um estado — alto volume, usar mais threads
datasus-fetcher sync -o ./data sia-pa \
    --start 2010-01 --end 2023-12 \
    --regions sp \
    --threads 6

# Oncologia: painel + quimioterapia + radioterapia (APACs)
datasus-fetcher sync -o ./data \
    po sia-aq sia-ar \
    --start 2013 --end 2023

# Tuberculose e hanseníase — nacional, histórico completo
datasus-fetcher sync -o ./data \
    sinan-tube sinan-hans

# Arboviroses: Dengue, Zika e Chikungunya — apenas Nordeste
datasus-fetcher sync -o ./data \
    sinan-deng sinan-zika sinan-chik \
    --regions al --regions ba --regions ce --regions ma --regions pb --regions pe --regions pi --regions rn --regions se

# Nascidos vivos e mortalidade infantil lado a lado — todos os estados
datasus-fetcher sync -o ./data \
    sinasc-dn sim-doinf-cid10 \
    --start 2010 --end 2023
```

---

### `list` — Inspecionar datasets disponíveis

Conecta ao FTP do DATASUS e exibe contagem de arquivos e tamanho total de dados por dataset (permite filtrar por nome de dataset ou `-s/--system`):

```sh
datasus-fetcher list

# Inspecionar datasets específicos
datasus-fetcher list sih-rd sia-pa cnes-pf

# Inspecionar todos os datasets de um sistema
datasus-fetcher list --system sim
```

Exemplo de saída:

```text
  Dataset      Arquivos (Data)   Tamanho (Data)
 ───────────────────────────────────────────────
  cnes-pf                 6318       38238.1 MB
  sia-pa                 10193      163258.4 MB
  sih-rd                 10673       22639.1 MB
Total: 27184 arquivos, 218.9 GB
```

---

### `check` — Verificar atualizações e gerar plano

Compara os arquivos remotos no FTP com o diretório local (incluindo manifestos laterais) e pode gravar um plano JSON para execução posterior via `sync --from-plan`:

```sh
datasus-fetcher check sih-rd -o ./data --out plano.json
datasus-fetcher sync --from-plan plano.json -o ./data
```

---

### Documentação e tabelas auxiliares

A documentação oficial (dicionários de dados, manuais) e as tabelas de
referência (CID, municípios, procedimentos, CBO, etc.) são baixadas pelo
próprio `sync` através das flags `--docs` e `--aux`:

```sh
# Microdados + documentação + tabelas auxiliares
datasus-fetcher sync -o ./data sim-do-cid10 --docs --aux

# Apenas microdados, sem extras
datasus-fetcher sync -o ./data sim-do-cid10
```

---

### `archive` — Arquivar versões antigas

O DATASUS atualiza seus arquivos periodicamente. O datasus-fetcher armazena cada versão com nome datado. Use `archive` para mover versões não mais recentes para um diretório separado:

```sh
datasus-fetcher archive \
    -o ./data \
    --archive-data-dir ./data-archive
```

---

### `decompress` — Descompactar DBC nativamente (Rust)

Descompacta um arquivo `.dbc` (no pacote base) ou todos os `.dbc` de um diretório (requer o extra `analysis`) para `.dbf` utilizando o motor compilado em Rust:

```sh
# Descompactar um arquivo único
datasus-fetcher decompress -i entrada.dbc -o saida.dbf

# Descompactar todos os .dbc de um diretório em paralelo
datasus-fetcher decompress -i ./dados/dbc -o ./dados/dbf --workers 4
```

---

### `convert` — Converter para o Lake Hive Parquet

Converte arquivos brutos (`.dbc`, `.dbf` e bases auxiliares `.zip`) de um diretório de entrada para o **Lake Hive Parquet** (`<lake>/datasus/<dataset>/...`), em sequência, higienizando sentinelas nulos, preservando zeros à esquerda em identificadores e tipando datas. Requer a instalação com o extra `analysis`:

```sh
# Converter arquivos brutos locais para o Lake Hive
datasus-fetcher convert -i ./dados/brutos --lake ./lake

# Converter apenas um dataset específico
datasus-fetcher convert -i ./dados/brutos --lake ./lake --dataset sim-do-cid10
```

| Opção | Descrição |
|---|---|
| `-i, --input DIR` | Diretório de origem com arquivos brutos (padrão: `/data/datasus`). |
| `--lake, -o, --output DIR` | Raiz do lake de destino (padrão: `$QUANTILICA_LAKE_DIR` ou `~/.local/share/quantilica/lake`). |
| `--dataset TEXT` | Filtrar dataset específico a converter. |
| `--force` | Forçar reconversão mesmo se o `sha256` coincidir no lake. |
| `--verbose` | Ativar logs detalhados. |

Para converter um único arquivo `.dbc`/`.dbf` ou um diretório diretamente para Parquet avulso (sem layout Hive, com paralelismo via `workers`), utilize a API Python (`datasus_fetcher.wrangling.convert_file` e `convert_directory`).

---

### `pipeline` — Pipeline integrado de ponta a ponta

Executa o fluxo completo em lote: baixa os arquivos brutos via FTP e converte para o Lake Hive Parquet em uma única execução (aceita seleção por grupos/datasets):

```sh
datasus-fetcher pipeline sih-rd \
    -o ./data/raw \
    --lake ./data/lake \
    --workers 4
```

Opções principais: `[GROUPS]...`, `-o/--output` (diretório bruto), `--lake` (ou alias `--parquet-dir`, raiz do lake), `--workers` (downloads paralelos, padrão: `4`), `--dry-run`, `--summary-json` e `--verbose`.

---

## Estrutura de Armazenamento

Os arquivos baixados são organizados em uma árvore de diretórios estruturada:

```text
data/
└── sih-rd/
    ├── 199201/                                 ← partição YYYYMM
    │   └── sih-rd_199201-sp@20250218.dbc       ← {dataset}_{YYYYMM}-{uf}@{YYYYMMDD}.{ext}
    ├── 202001/
    │   ├── sih-rd_202001-sp@20250218.dbc
    │   └── sih-rd_202001-rj@20250218.dbc
    └── 202312/
        └── sih-rd_202312-mg@20250218.dbc
```

Para datasets anuais (ex: SIM, SINASC):

```text
data/
└── sim-do-cid10/
    └── 2023/
        ├── sim-do-cid10_2023-sp@20250218.dbc   ← {dataset}_{YYYY}-{uf}@{YYYYMMDD}.{ext}
        └── sim-do-cid10_2023-rj@20250218.dbc
```

Cada nome de arquivo codifica: `{dataset}_{partição}@{YYYYMMDD}.{ext}` (**dataset** + **período** + **UF** quando houver + **data do arquivo/download**).

## Logging

Na CLI, os subcomandos usam logging estruturado no console e aceitam a flag `--verbose` para exibir logs detalhados. Quando utilizado como biblioteca Python, o pacote expõe o logger padrão `logging.getLogger("datasus_fetcher")`, configurável via módulo `logging` do Python.

## Códigos de UF

Use códigos de duas letras em minúsculas com `--regions`. Use `br` para arquivos de abrangência nacional, quando disponíveis.

| Código | Estado | Código | Estado |
|--------|--------|--------|--------|
| `ac` | Acre | `pb` | Paraíba |
| `al` | Alagoas | `pe` | Pernambuco |
| `am` | Amazonas | `pi` | Piauí |
| `ap` | Amapá | `pr` | Paraná |
| `ba` | Bahia | `rj` | Rio de Janeiro |
| `ce` | Ceará | `rn` | Rio Grande do Norte |
| `df` | Distrito Federal | `ro` | Rondônia |
| `es` | Espírito Santo | `rr` | Roraima |
| `go` | Goiás | `rs` | Rio Grande do Sul |
| `ma` | Maranhão | `sc` | Santa Catarina |
| `mg` | Minas Gerais | `se` | Sergipe |
| `ms` | Mato Grosso do Sul | `sp` | São Paulo |
| `mt` | Mato Grosso | `to` | Tocantins |
| `pa` | Pará | `br` | Brasil (arquivos nacionais) |

## Datasets Disponíveis

Para a documentação detalhada de cada dataset — ficha técnica, contexto institucional, variáveis, regras de saneamento e exemplos de uso — consulte o **[índice geral da documentação dos datasets](docs/README.md)**. Todos os códigos abaixo são links diretos para a respectiva página individual em `docs/datasets/`.

Estatísticas geradas em **18 de fevereiro de 2025**.

| Dataset | Nº arquivos | Tamanho total | Período |
| --- | ---: | ---: | --- |
| [`base-populacional-ibge-pop`](docs/datasets/base-populacional-ibge-pop.md) | 33 | 150,4 MB | de 1980 a 2012 |
| [`base-populacional-ibge-pops`](docs/datasets/base-populacional-ibge-pops.md) | 25 | 81,3 MB | de 2000 a 2024 |
| [`base-populacional-ibge-popt`](docs/datasets/base-populacional-ibge-popt.md) | 32 | 2,4 MB | de 1992 a 2024 |
| [`base-territorial`](docs/README.md#base-territorial) | 14 | 20,9 MB | — |
| [`base-territorial-conversao`](docs/datasets/base-territorial-conversao.md) | 28 | 35,7 MB | — |
| [`base-territorial-mapas`](docs/datasets/base-territorial-mapas.md) | 83 | 122,2 MB | de 1991 a 2013 |
| [`cih-cr`](docs/datasets/cih-cr.md) | 868 | 157,5 MB | de 2008-01 a 2011-04 |
| [`ciha`](docs/datasets/ciha.md) | 4201 | 4354,5 MB | de 2011-01 a 2024-09 |
| [`cnes-dc`](docs/datasets/cnes-dc.md) | 6318 | 115,4 MB | de 2005-08 a 2025-01 |
| [`cnes-ee`](docs/datasets/cnes-ee.md) | 3201 | 4,3 MB | de 2007-03 a 2021-07 |
| [`cnes-ef`](docs/datasets/cnes-ef.md) | 5374 | 10,0 MB | de 2007-03 a 2025-01 |
| [`cnes-ep`](docs/datasets/cnes-ep.md) | 5778 | 498,8 MB | de 2007-04 a 2025-01 |
| [`cnes-eq`](docs/datasets/cnes-eq.md) | 6317 | 1329,2 MB | de 2005-08 a 2025-01 |
| [`cnes-gm`](docs/datasets/cnes-gm.md) | 5459 | 11,9 MB | de 2007-03 a 2025-01 |
| [`cnes-hb`](docs/datasets/cnes-hb.md) | 5805 | 122,2 MB | de 2007-03 a 2025-01 |
| [`cnes-in`](docs/datasets/cnes-in.md) | 5520 | 36,4 MB | de 2007-10 a 2025-01 |
| [`cnes-lt`](docs/datasets/cnes-lt.md) | 6264 | 131,3 MB | de 2005-10 a 2025-01 |
| [`cnes-pf`](docs/datasets/cnes-pf.md) | 6318 | 38238,1 MB | de 2005-08 a 2025-01 |
| [`cnes-rc`](docs/datasets/cnes-rc.md) | 5744 | 67,2 MB | de 2007-03 a 2025-01 |
| [`cnes-sr`](docs/datasets/cnes-sr.md) | 6316 | 1389,8 MB | de 2005-08 a 2025-01 |
| [`cnes-st`](docs/datasets/cnes-st.md) | 6310 | 2805,5 MB | de 2005-08 a 2025-01 |
| [`pce`](docs/datasets/pce.md) | 409 | 14,1 MB | de 1995 a 2021 |
| [`po`](docs/datasets/po.md) | 12 | 129,5 MB | de 2013 a 2024 |
| [`resp`](docs/datasets/resp.md) | 280 | 3,4 MB | de 2015 a 2024 |
| [`sia-ab`](docs/datasets/sia-ab.md) | 544 | 13,9 MB | de 2008-01 a 2017-04 |
| [`sia-abo`](docs/datasets/sia-abo.md) | 1352 | 32,2 MB | de 2014-01 a 2024-12 |
| [`sia-acf`](docs/datasets/sia-acf.md) | 3263 | 26,7 MB | de 2014-08 a 2024-12 |
| [`sia-ad`](docs/datasets/sia-ad.md) | 5506 | 2683,1 MB | de 2008-01 a 2024-12 |
| [`sia-am`](docs/datasets/sia-am.md) | 5447 | 14762,8 MB | de 2008-01 a 2024-12 |
| [`sia-an`](docs/datasets/sia-an.md) | 2145 | 437,6 MB | de 2008-01 a 2014-10 |
| [`sia-aq`](docs/datasets/sia-aq.md) | 5466 | 4202,1 MB | de 2008-01 a 2024-12 |
| [`sia-ar`](docs/datasets/sia-ar.md) | 4982 | 318,9 MB | de 2008-01 a 2024-12 |
| [`sia-atd`](docs/datasets/sia-atd.md) | 3371 | 855,0 MB | de 2014-08 a 2024-12 |
| [`sia-pa`](docs/datasets/sia-pa.md) | 10193 | 163258,4 MB | de 1994-07 a 2024-12 |
| [`sia-ps`](docs/datasets/sia-ps.md) | 3881 | 2543,1 MB | de 2012-11 a 2024-12 |
| [`sia-sad`](docs/datasets/sia-sad.md) | 1088 | 51,0 MB | de 2012-04 a 2018-10 |
| [`sih-er`](docs/datasets/sih-er.md) | 4419 | 270,4 MB | de 2011-01 a 2024-12 |
| [`sih-rd`](docs/datasets/sih-rd.md) | 10673 | 22639,1 MB | de 1992-01 a 2024-12 |
| [`sih-rj`](docs/datasets/sih-rj.md) | 5348 | 815,8 MB | de 2008-01 a 2024-12 |
| [`sih-sp`](docs/datasets/sih-sp.md) | 8928 | 48377,4 MB | de 1997-06 a 2024-12 |
| [`sim-do-cid09`](docs/datasets/sim-do-cid09.md) | 466 | 722,2 MB | de 1979 a 1995 |
| [`sim-do-cid10`](docs/datasets/sim-do-cid10.md) | 784 | 4307,5 MB | de 1996 a 2023 |
| [`sim-doext-cid09`](docs/datasets/sim-doext-cid09.md) | 17 | 42,0 MB | de 1979 a 1995 |
| [`sim-doext-cid10`](docs/datasets/sim-doext-cid10.md) | 28 | 260,2 MB | de 1996 a 2023 |
| [`sim-dofet-cid09`](docs/datasets/sim-dofet-cid09.md) | 17 | 23,0 MB | de 1979 a 1995 |
| [`sim-dofet-cid10`](docs/datasets/sim-dofet-cid10.md) | 28 | 60,9 MB | de 1996 a 2023 |
| [`sim-doinf-cid09`](docs/datasets/sim-doinf-cid09.md) | 17 | 58,0 MB | de 1979 a 1995 |
| [`sim-doinf-cid10`](docs/datasets/sim-doinf-cid10.md) | 28 | 92,0 MB | de 1996 a 2023 |
| [`sim-domat-cid10`](docs/datasets/sim-domat-cid10.md) | 28 | 4,1 MB | de 1996 a 2023 |
| [`sim-dorext-cid10`](docs/datasets/sim-dorext-cid10.md) | 11 | 0,4 MB | de 2013 a 2023 |
| [`sinan-acbi`](docs/datasets/sinan-acbi.md) | 19 | 44,2 MB | de 2006 a 2024 |
| [`sinan-acgr`](docs/datasets/sinan-acgr.md) | 19 | 112,4 MB | de 2006 a 2024 |
| [`sinan-aida`](docs/datasets/sinan-aida.md) | 17 | 17,1 MB | de 2007 a 2023 |
| [`sinan-aidc`](docs/datasets/sinan-aidc.md) | 17 | 0,3 MB | de 2007 a 2023 |
| [`sinan-anim`](docs/datasets/sinan-anim.md) | 17 | 127,5 MB | de 2007 a 2023 |
| [`sinan-antr`](docs/datasets/sinan-antr.md) | 19 | 432,7 MB | de 2006 a 2024 |
| [`sinan-botu`](docs/datasets/sinan-botu.md) | 18 | 0,1 MB | de 2007 a 2024 |
| [`sinan-canc`](docs/datasets/sinan-canc.md) | 18 | 0,3 MB | de 2007 a 2024 |
| [`sinan-chag`](docs/datasets/sinan-chag.md) | 24 | 4,0 MB | de 2000 a 2023 |
| [`sinan-chik`](docs/datasets/sinan-chik.md) | 11 | 70,7 MB | de 2015 a 2025 |
| [`sinan-cole`](docs/datasets/sinan-cole.md) | 18 | 0,0 MB | de 2007 a 2024 |
| [`sinan-coqu`](docs/datasets/sinan-coqu.md) | 19 | 9,1 MB | de 2007 a 2025 |
| [`sinan-deng`](docs/datasets/sinan-deng.md) | 26 | 1229,0 MB | de 2000 a 2025 |
| [`sinan-derm`](docs/datasets/sinan-derm.md) | 19 | 0,5 MB | de 2006 a 2024 |
| [`sinan-dift`](docs/datasets/sinan-dift.md) | 16 | 0,1 MB | de 2007 a 2022 |
| [`sinan-espo`](docs/datasets/sinan-espo.md) | 10 | 0,4 MB | de 2013 a 2022 |
| [`sinan-esqu`](docs/datasets/sinan-esqu.md) | 17 | 7,6 MB | de 2007 a 2023 |
| [`sinan-exan`](docs/datasets/sinan-exan.md) | 18 | 14,0 MB | de 2007 a 2024 |
| [`sinan-fmac`](docs/datasets/sinan-fmac.md) | 17 | 3,9 MB | de 2007 a 2023 |
| [`sinan-ftif`](docs/datasets/sinan-ftif.md) | 18 | 0,8 MB | de 2007 a 2024 |
| [`sinan-hans`](docs/datasets/sinan-hans.md) | 24 | 53,6 MB | de 2001 a 2024 |
| [`sinan-hant`](docs/datasets/sinan-hant.md) | 25 | 2,1 MB | de 1999 a 2023 |
| [`sinan-hepa`](docs/datasets/sinan-hepa.md) | 17 | 28,1 MB | de 2007 a 2023 |
| [`sinan-hiva`](docs/datasets/sinan-hiva.md) | 17 | 15,3 MB | de 2007 a 2023 |
| [`sinan-hivc`](docs/datasets/sinan-hivc.md) | 17 | 0,1 MB | de 2007 a 2023 |
| [`sinan-hive`](docs/datasets/sinan-hive.md) | 9 | 1,0 MB | de 2015 a 2023 |
| [`sinan-hivg`](docs/datasets/sinan-hivg.md) | 17 | 3,4 MB | de 2007 a 2023 |
| [`sinan-iexo`](docs/datasets/sinan-iexo.md) | 19 | 150,3 MB | de 2006 a 2024 |
| [`sinan-leiv`](docs/datasets/sinan-leiv.md) | 25 | 12,1 MB | de 2000 a 2024 |
| [`sinan-lept`](docs/datasets/sinan-lept.md) | 18 | 21,5 MB | de 2007 a 2024 |
| [`sinan-lerd`](docs/datasets/sinan-lerd.md) | 19 | 6,5 MB | de 2006 a 2024 |
| [`sinan-ltan`](docs/datasets/sinan-ltan.md) | 25 | 36,2 MB | de 2000 a 2024 |
| [`sinan-mala`](docs/datasets/sinan-mala.md) | 20 | 2,5 MB | de 2004 a 2023 |
| [`sinan-meni`](docs/datasets/sinan-meni.md) | 18 | 40,9 MB | de 2007 a 2024 |
| [`sinan-ment`](docs/datasets/sinan-ment.md) | 19 | 1,2 MB | de 2006 a 2024 |
| [`sinan-ntra`](docs/datasets/sinan-ntra.md) | 13 | 0,6 MB | de 2010 a 2022 |
| [`sinan-pair`](docs/datasets/sinan-pair.md) | 19 | 0,5 MB | de 2006 a 2024 |
| [`sinan-pest`](docs/datasets/sinan-pest.md) | 14 | 0,0 MB | de 2007 a 2020 |
| [`sinan-pfan`](docs/datasets/sinan-pfan.md) | 10 | 0,5 MB | de 2012 a 2021 |
| [`sinan-pneu`](docs/datasets/sinan-pneu.md) | 19 | 0,3 MB | de 2006 a 2024 |
| [`sinan-raiv`](docs/datasets/sinan-raiv.md) | 15 | 0,1 MB | de 2007 a 2021 |
| [`sinan-rota`](docs/datasets/sinan-rota.md) | 16 | 1,2 MB | de 2009 a 2024 |
| [`sinan-sdta`](docs/datasets/sinan-sdta.md) | 14 | 0,8 MB | de 2007 a 2021 |
| [`sinan-sifa`](docs/datasets/sinan-sifa.md) | 15 | 28,3 MB | de 2010 a 2024 |
| [`sinan-sifc`](docs/datasets/sinan-sifc.md) | 18 | 13,3 MB | de 2007 a 2024 |
| [`sinan-sifg`](docs/datasets/sinan-sifg.md) | 17 | 16,7 MB | de 2007 a 2023 |
| [`sinan-src`](docs/datasets/sinan-src.md) | 16 | 0,2 MB | de 2007 a 2022 |
| [`sinan-teta`](docs/datasets/sinan-teta.md) | 16 | 0,6 MB | de 2007 a 2022 |
| [`sinan-tetn`](docs/datasets/sinan-tetn.md) | 8 | 0,0 MB | de 2014 a 2021 |
| [`sinan-toxc`](docs/datasets/sinan-toxc.md) | 6 | 0,8 MB | de 2019 a 2024 |
| [`sinan-toxg`](docs/datasets/sinan-toxg.md) | 6 | 2,3 MB | de 2019 a 2024 |
| [`sinan-trac`](docs/datasets/sinan-trac.md) | 14 | 1,6 MB | de 2009 a 2022 |
| [`sinan-tube`](docs/datasets/sinan-tube.md) | 23 | 97,8 MB | de 2001 a 2023 |
| [`sinan-varc`](docs/datasets/sinan-varc.md) | 17 | 33,2 MB | de 2007 a 2023 |
| [`sinan-viol`](docs/datasets/sinan-viol.md) | 15 | 242,4 MB | de 2009 a 2023 |
| [`sinan-zika`](docs/datasets/sinan-zika.md) | 10 | 8,9 MB | de 2016 a 2025 |
| [`sinasc-dn`](docs/datasets/sinasc-dn.md) | 838 | 6114,7 MB | de 1994 a 2023 |
| [`sinasc-dnex`](docs/datasets/sinasc-dnex.md) | 10 | 0,5 MB | de 2014 a 2023 |
| [`siscolo-cc`](docs/datasets/siscolo-cc.md) | 2858 | 2380,9 MB | de 2006-01 a 2015-10 |
| [`siscolo-hc`](docs/datasets/siscolo-hc.md) | 2858 | 38,9 MB | de 2006-01 a 2015-10 |
| [`sismama-cm`](docs/datasets/sismama-cm.md) | 1675 | 4,8 MB | de 2009-01 a 2015-07 |
| [`sismama-hm`](docs/datasets/sismama-hm.md) | 1674 | 5,7 MB | de 2009-01 a 2015-07 |
| [`sisprenatal-pn`](docs/datasets/sisprenatal-pn.md) | 944 | 221,6 MB | de 2012-01 a 2014-12 |

**Total: 320,7 GB em 170.543 arquivos**

### Datasets por sistema

- **Base Populacional - IBGE** — Estimativas populacionais do Censo e TCU
  - [`base-populacional-ibge-pop`](docs/datasets/base-populacional-ibge-pop.md): Censo e Estimativas
  - [`base-populacional-ibge-pops`](docs/datasets/base-populacional-ibge-pops.md): Estimativas por Sexo e Idade
  - [`base-populacional-ibge-popt`](docs/datasets/base-populacional-ibge-popt.md): Estimativas TCU

- **Base Territorial** — Limites geográficos e tabelas de conversão
  - [`base-territorial`](docs/README.md#base-territorial): Base Territoriais
  - [`base-territorial-mapas`](docs/datasets/base-territorial-mapas.md): Mapas
  - [`base-territorial-conversao`](docs/datasets/base-territorial-conversao.md): Conversões

- **CIH** — Sistema de Comunicação de Informação Hospitalar
  - [`cih-cr`](docs/datasets/cih-cr.md): Comunicação de Internação Hospitalar

- **CIHA** — Sistema de Comunicação de Informação Hospitalar e Ambulatorial
  - [`ciha`](docs/datasets/ciha.md): Sistema de Comunicação de Informação Hospitalar e Ambulatorial

- **CNES** — Cadastro Nacional de Estabelecimentos de Saúde
  - [`cnes-lt`](docs/datasets/cnes-lt.md): Leitos
  - [`cnes-st`](docs/datasets/cnes-st.md): Estabelecimentos
  - [`cnes-dc`](docs/datasets/cnes-dc.md): Dados Complementares
  - [`cnes-eq`](docs/datasets/cnes-eq.md): Equipamentos
  - [`cnes-sr`](docs/datasets/cnes-sr.md): Serviço Especializado
  - [`cnes-hb`](docs/datasets/cnes-hb.md): Habilitação
  - [`cnes-pf`](docs/datasets/cnes-pf.md): Profissional
  - [`cnes-ep`](docs/datasets/cnes-ep.md): Equipes
  - [`cnes-rc`](docs/datasets/cnes-rc.md): Regra Contratual
  - [`cnes-in`](docs/datasets/cnes-in.md): Incentivos
  - [`cnes-ee`](docs/datasets/cnes-ee.md): Estabelecimento de Ensino
  - [`cnes-ef`](docs/datasets/cnes-ef.md): Estabelecimento Filantrópico
  - [`cnes-gm`](docs/datasets/cnes-gm.md): Gestão e Metas

- **PCE** — Programa de Controle da Esquistossomose
  - [`pce`](docs/datasets/pce.md): Programa de Controle da Esquistossomose

- **PO** — Painel de Oncologia
  - [`po`](docs/datasets/po.md): Painel de Oncologia

- **RESP** — Notificações de casos suspeitos de SCZ
  - [`resp`](docs/datasets/resp.md): Notificações de casos suspeitos de SCZ

- **SIA** — Sistema de Informações Ambulatoriais
  - [`sia-ab`](docs/datasets/sia-ab.md): APAC de Acompanhamento a Cirurgia Bariátrica
  - [`sia-abo`](docs/datasets/sia-abo.md): APAC Acompanhamento Pós Cirurgia Bariátrica
  - [`sia-acf`](docs/datasets/sia-acf.md): APAC Confecção de Fístula Arteriovenosa
  - [`sia-ad`](docs/datasets/sia-ad.md): APAC de Laudos Diversos
  - [`sia-am`](docs/datasets/sia-am.md): APAC de Medicamentos
  - [`sia-an`](docs/datasets/sia-an.md): APAC de Nefrologia
  - [`sia-aq`](docs/datasets/sia-aq.md): APAC de Quimioterapia
  - [`sia-ar`](docs/datasets/sia-ar.md): APAC de Radioterapia
  - [`sia-atd`](docs/datasets/sia-atd.md): APAC de Tratamento Dialítico
  - [`sia-pa`](docs/datasets/sia-pa.md): Produção Ambulatorial
  - [`sia-ps`](docs/datasets/sia-ps.md): Psicossocial
  - [`sia-sad`](docs/datasets/sia-sad.md): Atenção Domiciliar

- **SIH** — Sistema de Informação Hospitalar
  - [`sih-rd`](docs/datasets/sih-rd.md): AIH Reduzida
  - [`sih-rj`](docs/datasets/sih-rj.md): AIH Rejeitadas
  - [`sih-sp`](docs/datasets/sih-sp.md): Serviços Profissionais
  - [`sih-er`](docs/datasets/sih-er.md): AIH Rejeitadas com código de erro

- **SIM** — Sistema de Informação de Mortalidade
  - [`sim-do-cid09`](docs/datasets/sim-do-cid09.md): Declarações de Óbito (CID-9, 1979–1995)
  - [`sim-do-cid10`](docs/datasets/sim-do-cid10.md): Declarações de Óbito (CID-10, 1996–presente)
  - [`sim-doext-cid09`](docs/datasets/sim-doext-cid09.md): Declarações de Óbitos por causas externas (CID-9)
  - [`sim-doext-cid10`](docs/datasets/sim-doext-cid10.md): Declarações de Óbitos por causas externas (CID-10)
  - [`sim-dofet-cid09`](docs/datasets/sim-dofet-cid09.md): Declarações de Óbitos fetais (CID-9)
  - [`sim-dofet-cid10`](docs/datasets/sim-dofet-cid10.md): Declarações de Óbitos fetais (CID-10)
  - [`sim-doinf-cid09`](docs/datasets/sim-doinf-cid09.md): Declarações de Óbitos infantis (CID-9)
  - [`sim-doinf-cid10`](docs/datasets/sim-doinf-cid10.md): Declarações de Óbitos infantis (CID-10)
  - [`sim-domat-cid10`](docs/datasets/sim-domat-cid10.md): Declarações de Óbitos maternos (CID-10)
  - [`sim-dorext-cid10`](docs/datasets/sim-dorext-cid10.md): Mortalidade de residentes no exterior (CID-10)

- **SINAN** — Sistema de agravos de notificação compulsória
  - [`sinan-acbi`](docs/datasets/sinan-acbi.md): Acidente de trabalho com material biológico
  - [`sinan-acgr`](docs/datasets/sinan-acgr.md): Acidente de trabalho
  - [`sinan-aida`](docs/datasets/sinan-aida.md): AIDS em adultos
  - [`sinan-aidc`](docs/datasets/sinan-aidc.md): AIDS em crianças
  - [`sinan-anim`](docs/datasets/sinan-anim.md): Acidente por Animais Peçonhentos
  - [`sinan-antr`](docs/datasets/sinan-antr.md): Atendimento Antirrábico
  - [`sinan-botu`](docs/datasets/sinan-botu.md): Botulismo
  - [`sinan-canc`](docs/datasets/sinan-canc.md): Câncer relacionado ao trabalho
  - [`sinan-chag`](docs/datasets/sinan-chag.md): Doença de Chagas Aguda
  - [`sinan-chik`](docs/datasets/sinan-chik.md): Febre de Chikungunya
  - [`sinan-cole`](docs/datasets/sinan-cole.md): Cólera
  - [`sinan-coqu`](docs/datasets/sinan-coqu.md): Coqueluche
  - [`sinan-deng`](docs/datasets/sinan-deng.md): Dengue
  - [`sinan-derm`](docs/datasets/sinan-derm.md): Dermatoses ocupacionais
  - [`sinan-dift`](docs/datasets/sinan-dift.md): Difteria
  - [`sinan-espo`](docs/datasets/sinan-espo.md): Esporotricose (Epizootia)
  - [`sinan-esqu`](docs/datasets/sinan-esqu.md): Esquistossomose
  - [`sinan-exan`](docs/datasets/sinan-exan.md): Doenças exantemáticas
  - [`sinan-fmac`](docs/datasets/sinan-fmac.md): Febre Maculosa
  - [`sinan-ftif`](docs/datasets/sinan-ftif.md): Febre Tifóide
  - [`sinan-hans`](docs/datasets/sinan-hans.md): Hanseníase
  - [`sinan-hant`](docs/datasets/sinan-hant.md): Hantavirose
  - [`sinan-hepa`](docs/datasets/sinan-hepa.md): Hepatites Virais
  - [`sinan-hiva`](docs/datasets/sinan-hiva.md): HIV em adultos
  - [`sinan-hivc`](docs/datasets/sinan-hivc.md): HIV em crianças
  - [`sinan-hive`](docs/datasets/sinan-hive.md): HIV em crianças expostas
  - [`sinan-hivg`](docs/datasets/sinan-hivg.md): HIV em gestante
  - [`sinan-iexo`](docs/datasets/sinan-iexo.md): Intoxicação Exógena
  - [`sinan-leiv`](docs/datasets/sinan-leiv.md): Leishmaniose Visceral
  - [`sinan-lept`](docs/datasets/sinan-lept.md): Leptospirose
  - [`sinan-lerd`](docs/datasets/sinan-lerd.md): LER/DORT
  - [`sinan-ltan`](docs/datasets/sinan-ltan.md): Leishmaniose Tegumentar Americana
  - [`sinan-mala`](docs/datasets/sinan-mala.md): Malária
  - [`sinan-meni`](docs/datasets/sinan-meni.md): Meningite
  - [`sinan-ment`](docs/datasets/sinan-ment.md): Transtornos mentais relacionados ao trabalho
  - [`sinan-ntra`](docs/datasets/sinan-ntra.md): Notificação de Tracoma
  - [`sinan-pair`](docs/datasets/sinan-pair.md): Perda auditiva por ruído relacionado ao trabalho
  - [`sinan-pest`](docs/datasets/sinan-pest.md): Peste
  - [`sinan-pfan`](docs/datasets/sinan-pfan.md): Paralisia Flácida Aguda
  - [`sinan-pneu`](docs/datasets/sinan-pneu.md): Pneumoconioses relacionadas ao trabalho
  - [`sinan-raiv`](docs/datasets/sinan-raiv.md): Raiva
  - [`sinan-rota`](docs/datasets/sinan-rota.md): Rotavírus
  - [`sinan-sdta`](docs/datasets/sinan-sdta.md): Surto de Doenças Transmitidas por Alimentos
  - [`sinan-sifa`](docs/datasets/sinan-sifa.md): Sífilis Adquirida
  - [`sinan-sifc`](docs/datasets/sinan-sifc.md): Sífilis Congênita
  - [`sinan-sifg`](docs/datasets/sinan-sifg.md): Sífilis em Gestante
  - [`sinan-src`](docs/datasets/sinan-src.md): Síndrome da Rubéola Congênita
  - [`sinan-teta`](docs/datasets/sinan-teta.md): Tétano Acidental
  - [`sinan-tetn`](docs/datasets/sinan-tetn.md): Tétano Neonatal
  - [`sinan-toxc`](docs/datasets/sinan-toxc.md): Toxoplasmose Congênita
  - [`sinan-toxg`](docs/datasets/sinan-toxg.md): Toxoplasmose Gestacional
  - [`sinan-trac`](docs/datasets/sinan-trac.md): Inquérito de Tracoma
  - [`sinan-tube`](docs/datasets/sinan-tube.md): Tuberculose
  - [`sinan-varc`](docs/datasets/sinan-varc.md): Varicela
  - [`sinan-viol`](docs/datasets/sinan-viol.md): Violência doméstica, sexual e/ou outras violências
  - [`sinan-zika`](docs/datasets/sinan-zika.md): Zika Vírus

- **SINASC** — Sistema de Informação de Nascidos Vivos
  - [`sinasc-dn`](docs/datasets/sinasc-dn.md): Declarações de nascidos vivos
  - [`sinasc-dnex`](docs/datasets/sinasc-dnex.md): Declarações de nascidos vivos no exterior

- **SISCOLO** — Sistema de Informações de Cânceres de Colo de Útero
  - [`siscolo-cc`](docs/datasets/siscolo-cc.md): Citopatológico de Colo de Útero
  - [`siscolo-hc`](docs/datasets/siscolo-hc.md): Histopatológico de Colo de Útero

- **SISMAMA** — Sistema de Informações de Cânceres de Mama
  - [`sismama-cm`](docs/datasets/sismama-cm.md): Citopatológico de Mama
  - [`sismama-hm`](docs/datasets/sismama-hm.md): Histopatológico de Mama

- **SISPRENATAL** — Sistema de Monitoramento e Avaliação do Pré-Natal, Parto, Puerpério e Criança
  - [`sisprenatal-pn`](docs/datasets/sisprenatal-pn.md): Pré-Natal

- **Domínios** — tabelas que dão o rótulo dos códigos (ver [Domínios](#domínios-rótulos-dos-códigos))
  - [`dominio-cih`](docs/datasets/dominio-cih.md)
  - [`dominio-ciha`](docs/datasets/dominio-ciha.md)
  - [`dominio-cmd`](docs/datasets/dominio-cmd.md)
  - [`dominio-cnes`](docs/datasets/dominio-cnes.md)
  - [`dominio-colunas`](docs/datasets/dominio-colunas.md)
  - [`dominio-epocas`](docs/datasets/dominio-epocas.md)
  - [`dominio-comum`](docs/datasets/dominio-comum.md)
  - [`dominio-pce`](docs/datasets/dominio-pce.md)
  - [`dominio-po`](docs/datasets/dominio-po.md)
  - [`dominio-resp`](docs/datasets/dominio-resp.md)
  - [`dominio-sia`](docs/datasets/dominio-sia.md)
  - [`dominio-sih`](docs/datasets/dominio-sih.md)
  - [`dominio-sim`](docs/datasets/dominio-sim.md)
  - [`dominio-sinan`](docs/datasets/dominio-sinan.md)
  - [`dominio-sinasc`](docs/datasets/dominio-sinasc.md)
  - [`dominio-siscolo`](docs/datasets/dominio-siscolo.md)
  - [`dominio-sismama`](docs/datasets/dominio-sismama.md)
  - [`dominio-sisprenatal`](docs/datasets/dominio-sisprenatal.md)

## Datas

O leitor não converte datas: entrega o texto do DBF (ou o `Date` nativo, quando o DBF
o traz) e o contrato do dataset (`contratos/*.columns.toml`) faz a conversão, numa
camada só. Os critérios:

- **Formato por era.** Cada coluna declara `formato` (um ou uma lista, tentados em
  ordem; o que não é data válida passa ao próximo): `ymd`, `ddmmaaaa`, `dmmaaaa` (dia
  sem o zero), `aammdd`, `aaaamm`, `aamm`, `dmy`, `dmy2`. Anos de dois dígitos usam
  `pivo_ano` (abaixo do pivô, 20aa; senão, 19aa; nascimento do SIH-RD usa pivô 1).
- **Faixa.** `data_minima` é `1850-01-01` para nascimento, `1900-01-01` para eventos da
  vida do paciente anteriores ao sistema (doses de vacina, início de tratamento ou
  cirurgia anterior, primeira diálise, diagnóstico, primeiros sintomas, emissão de
  alvará, portaria e publicação) e `1975-01-01` para os eventos do próprio sistema.
  `data_maxima = "geracao"` é a data do carimbo `@AAAAMMDD` do arquivo bruto (o
  conversor chama `com_geracao`). Atenção: esse carimbo é a data em que o arquivo foi
  publicado no FTP, não a data de geração do dado; um arquivo antigo republicado
  recentemente (os de SIH, SIA e SIM de 1990 a 2000 foram republicados em 2013 a 2020)
  fica, na prática, sem limite superior. Colunas de fim, vencimento, validade e previsão
  não têm máximo. Data fora da faixa vira nula; nada é "corrigido" (ano `02`, `01` ou
  `00` não é recuperado).
- **Ano de dois dígitos.** `pivo_ano` manda o ano abaixo dele para 20aa e os demais para
  19aa. Eventos usam 50. O nascimento do SIH-RD (`AAMMDD` nos arquivos de 1992 a 1997)
  não cabe num pivô, que não consegue mandar o ano `00` para 1900: o leitor antepõe
  `19` ao valor de seis dígitos e o contrato lê `AAAAMMDD`.
- **Sentinelas por coluna** (`sentinelas`), medidas no bruto: valores como `99999999`
  ou `00000000` só são nulos nas colunas em que o bruto os usa como "ignorado". Vazio e
  branco são nulos em toda parte.
- **Nunca recusar o arquivo.** `max_invalid_frac = 1.0` em todos os contratos: o que não
  converte vira nulo e é contado em `cast_nulls`.
- **Exceções que ficam texto.** Datas parciais do SIM e do SINASC (`texto_data_*`, com
  a coluna derivada `data_*` ao lado), o `DATAREG` do SIM CID-09 (AAMMDD ou AAMM), a
  competência de desativação e a data e a competência de portaria do CNES (`900001` e
  ano 9000 querem dizer "não desativado" ou "sem portaria": o texto fica, a derivada é nula), `data_motivo_saida` do SIA-PS e SIA-SAD (texto
  `texto_data_motivo_saida` mais a data derivada, que aceita 8 e 6 dígitos) e as doses
  `DT_DOSE_*` do `sinan-antr`.

## Idade

A idade é derivada pelo leitor (`idade.py`), uma função só, antes do contrato, seguindo
os dados e os `.cnv` oficiais. As colunas originais continuam. Saem três colunas
`derivada = true`: `idade_unidade` (`minutos`, `horas`, `dias`, `meses`, `anos`),
`idade_quantidade` (quantidade na unidade, int32) e `idade_anos` (anos completos, int32;
0 para menores de um ano). O `sia-pa` e o `po` só têm `idade_anos`.

- **SIM:** três dígitos; prefixo 0 minutos (1 a 59), 1 horas (0 a 23), 2 dias (0 a 30),
  3 meses (0 a 11), 4 anos (1 a 99), 5 cem anos mais o valor (0 a 30).
- **SINAN:** `NU_IDADE_N` (quatro dígitos, unidade 1 a 4; os centenários são `4100` a
  `4130`, o SINAN não tem o prefixo 5) tem prioridade; `NU_IDADE`
  (letra A, M, D ou H mais três dígitos) preenche onde a primeira não vale.
- **SIH-RD/RJ, SIA APAC e SIA-PS/SAD:** código de unidade mais valor; unidade
  0, 9 ou nula é ignorada. A unidade 5 soma cem (`COD_IDADE` 5 e `IDADE` 5 são 105 anos); 12 meses vale
  (`IDADEDET.CNV`, `312`). O `IDADE` bruto do SIH fica em `idade_valor`.
- **CIH-CR e CIHA:** `IDADE` tem dois dígitos e perde informação. Em dias e meses a fonte não diz
  quantos: `idade_quantidade` nula, `idade_anos = 0`. Na unidade 5 sobra só a dezena (`10` = 100 a
  109 anos): `idade_quantidade` e `idade_anos` nulas; a idade exata sai de `data_nascimento` e da
  data do atendimento.
- **SIA-PA, janeiro a julho de 2008:** `000` é "não informada" (a fonte passou a usar `999` em
  agosto) e dá `idade_anos` nula, salvo no registro individualizado
  (`codigo_instrumento_registro = I`). Parte dos menores de um ano desses meses fica nula junto;
  o original está em `idade_paciente_texto`.
- `400` (SIM) e `4000` (SINAN), "menor de 1 ano, unidade ignorada": `idade_anos = 0`, unidade e
  quantidade nulas.
- Código inválido (`000`, `999`, valor fora da faixa, total acima de 130 anos)
  dá nulo; nunca se corrige.

## Domínios (rótulos dos códigos)

As colunas de código ficam como a fonte as publica. Os rótulos são dado do lake: os
conjuntos `dominio-comum` e `dominio-<sistema>`, convertidos das tabelas do TabWin
(`.cnv` e `.dbf` dos pacotes que `sync --aux` baixa), e `dominio-colunas`, que diz qual
tabela vale para cada coluna de cada conjunto. Onde o código muda de sentido com o tempo, a
tabela de cada período está em `dominio-epocas`, e a linha de um ano sem tabela conferida
fica sem rótulo. As tabelas com prefixo `quantilica_` são nossas, não do DATASUS. Para
juntar os rótulos:

```bash
quantilica lake rotular datasus sim-do-cid10 -p ano=2022 -c sexo,cid_causa_basica -o do.csv
```

O mapa vive nos contratos, nas chaves `dominio`, `dominio_posicao`, `dominio_tamanho` e
`dominios_agrupamento`, que não entram na assinatura do contrato. Uma ligação só é
declarada quando o `.def` do conjunto aponta a tabela e os valores do lake a confirmam.
Como o `rotular` usa por padrão a vigência corrente, a ligação também sai quando essa
vigência daria rótulo errado a anos antigos do dado ou quando a tabela é de outro
agravo: rótulo errado é pior que coluna sem rótulo.
As demais colunas de texto estão em
[`scripts/mapa_dominios/sem_dominio.tsv`](scripts/mapa_dominios/sem_dominio.tsv), cada
uma com o motivo:

| Motivo | Quer dizer |
|---|---|
| `sem_def` | nenhum `.def` do conjunto traz o campo (a coluna `sugestao` aponta o candidato, quando há) |
| `duvidosa_cobertura_baixa`, `duvidosa_cobertura_parcial` | o `.def` aponta uma tabela que deixa códigos demais sem rótulo |
| `duvidosa_so_agrupa` | a tabela do `.def` só agrupa (muitos códigos por rótulo) |
| `tabela_ausente` | o `.def` aponta tabela que os pacotes não trazem |
| `codificacao_por_epoca` | o mesmo código muda de sentido entre épocas do dado; a `sugestao` diz o que falta para rotular |
| `tabela_de_outro_agravo` | a linha do `.def` é de outro agravo do SINAN e não há linha própria |
| `tabela_nao_confere` | a tabela apontada não descreve o que o dado traz |
| `tabela_de_referencia` | o conjunto é ele mesmo uma tabela de referência (`base-territorial-*`) |
| `outra_fonte` | o domínio está em outro conjunto (território, em `base-territorial-*`) |
| `componente_de_codigo` | a tabela decodifica o código junto com a coluna vizinha |
| `multivalor` | a coluna traz uma lista de códigos |
| `identificador`, `texto_livre`, `quantidade`, `data_em_texto`, `do_nome_do_arquivo` | não é código |
| `coluna_vazia` | a coluna está vazia em todo o lake |

As ligações declaradas em que menos de 99% dos registros preenchidos têm rótulo (valor
zerado sem rótulo, codificação diferente nos anos antigos, códigos que a tabela não
traz) estão em [`ressalvas.tsv`](scripts/mapa_dominios/ressalvas.tsv), com a fração
medida e os valores sem rótulo mais frequentes.

Ao atualizar os pacotes ou os contratos:

```bash
# proposta do mapa a partir dos .def (não altera contrato)
python scripts/propor_mapa_dominios.py <pasta _auxiliar>
# retrato dos .def que o teste usa para conferir os contratos
python scripts/propor_mapa_dominios.py <pasta _auxiliar> --formato campos > tests/fixtures/dominios/def_campos.tsv
# cobertura por coluna num lake
python scripts/cobertura_dominios.py <lake>
# categorias dos dicionários do SINAN (só quando o dicionário mudar)
uv run --with pdfplumber python scripts/extrair_categorias_sinan.py <Docs_TAB_SINAN.zip>
# rótulo errado: cada ligação contra as demais tabelas dos pacotes, sobre o dado
python scripts/conferir_dominios.py <pasta _auxiliar> <lake dos dominio-*> <contagens>
```

Cobertura de código não prova que o rótulo está certo. O último comando compara cada
ligação com as tabelas que outra época, outro agravo ou outro `.def` dão ao mesmo campo
e olha a distribuição dos códigos ano a ano. O que ele aponta e foi lido e aceito fica
em [`conflitos_aceitos.tsv`](scripts/mapa_dominios/conflitos_aceitos.tsv), com o motivo;
os testes falham para ligação ainda não conferida e para divergência sem aceite. Os
aceites marcados como "resíduo" ou "não verificado" são o que sabidamente resta.

Comparar tabelas não acusa a tabela que já nasce errada. Por isso o mesmo comando lista
em `rotulos_genericos.tsv` o código frequente que sai como "Ign/Branco", "Ignorado" ou
"não se aplica" sem que o dicionário oficial do SINAN o confirme, e os testes exigem o
motivo de cada um em
[`genericos_aceitos.tsv`](scripts/mapa_dominios/genericos_aceitos.tsv). Essa conferência
tem limites: só o SINAN tem os dicionários lidos (e não para todos os campos), e rótulo
errado que não é genérico (duas categorias trocadas, por exemplo) não aparece nela.

O recorte (`dominio_posicao`/`dominio_tamanho`) pode comer o código, como `06` lido como
`0`. `recortes.tsv` traz toda ligação em que ele descarta parte do valor, com os valores
brutos ao lado do rótulo; os testes exigem o motivo de cada uma em
[`recortes_aceitos.tsv`](scripts/mapa_dominios/recortes_aceitos.tsv) e reprovam, sem
aceite possível, a que transforma um código diferente de zero em zeros.

A `<pasta _auxiliar>` precisa ter os pacotes de todos os sistemas: sem eles não há tabela
candidata, e o script para.

## Fontes de Dados

- Consultas online (TabNet): https://datasus.saude.gov.br/informacoes-de-saude-tabnet/
- Transferência de microdados (FTP): https://datasus.saude.gov.br/transferencia-de-arquivos/

## Descompactação e Processamento em Python

O `datasus-fetcher` possui rotinas nativas compiladas em Rust (`_datasus_dbc`) para descompactação direta de arquivos `.dbc`, sem necessidade de bibliotecas C legadas externas.

### 1. Descompactação nativa (Rust)

Disponível diretamente no pacote base, com zero dependências analíticas externas:

```python
import datasus_fetcher as df

# Descompacta DBC para DBF (libera a GIL internamente, seguro para multithreading)
df.decompress_dbc("DOSP2023.dbc", "DOSP2023.dbf")
```

### 2. Leitura e conversão analítica para Parquet

Requer o extra opcional: `quantilica install datasus --extra analysis` (CLI) ou `uv add 'datasus-fetcher[analysis]' --index https://index.quantilica.com/simple/` (biblioteca).

```python
import datasus_fetcher as df

# Lê DBC diretamente para um DataFrame Polars já higienizado:
df_obitos = df.read_dbc("DOSP2023.dbc")

# Ou lê um DBF já descompactado:
df_obitos = df.read_dbf("DOSP2023.dbf")

# Higienização customizada de um DataFrame bruto:
df_limpo = df.wrangle_datasus(df_obitos)

# Gravação atômica em Parquet comprimido com ZSTD:
df.write_parquet(df_limpo, "DOSP2023.parquet")

# Conversão direta de arquivos ou diretórios:
from datasus_fetcher.wrangling import convert_directory, convert_file

convert_file("DOSP2023.dbc", "DOSP2023.parquet")
convert_directory(
    input_dir="./dados/dbc",
    output_dir="./dados/parquet",
    workers=4,
)
```

### Regras de Tratamento e Saneamento dos Dados

Ao utilizar o extra `analysis`, o pipeline aplica regras canônicas de qualidade:
- **Sentinelas Nulos:** Converte sequências como `""`, `"NA"`, `"999999"`, `"99999999"`, `"00000000"` em valores nulos reais (`null`).
- **Preservação de Códigos:** Colunas de códigos estruturados (ex: `MUNIC_RES`, `CO_MUN_RES`, `CAUSABAS`, `CID10`, `CBO`, `CNES`, `PROC_REA`) e códigos categóricos (`SEXO`, `RACA_COR`, `ESTCIV`...) são preservadas como string, com os zeros à esquerda.
- **Tipagem de Datas:** Colunas `AAAAMMDD` (`DT_INTER`, `DT_SAIDA`, `DT_NOTIF`...) viram `pl.Date`. As datas do SIM (`DTOBITO`, `DTNASC`...; `DDMMAAAA`) ficam como texto: de 1996 a 2005 há valores parciais (só o ano, ou mês e ano).
- **Valores monetários exatos:** campos numéricos do .dbf com casas decimais (`VAL_TOT`, `PA_VALAPR`...) saem como `Decimal` com a escala do cabeçalho, sem erro de ponto flutuante.
- **Conversão estrita:** valor que não é sentinela e não converte (data, contagem, valor em texto) levanta `ValueError` com a coluna e exemplos, em vez de virar nulo.
- **Registros Deletados:** Filtra marcadores de exclusão lógica nativos do formato dBASE (`_deleted`) e remove a coluna auxiliar.

## Desenvolvimento

```bash
# Sincronizar ambiente de desenvolvimento uv (compila extensão Rust automaticamente)
uv sync --all-packages

# Executar a suíte de testes
uv run --package datasus-fetcher pytest datasus-fetcher/tests/

# Lint e formatação
uv run ruff check datasus-fetcher/
uv run ruff format datasus-fetcher/
```

## Licença

MIT — veja [LICENSE](LICENSE).
