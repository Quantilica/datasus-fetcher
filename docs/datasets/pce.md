---
dataset:
  id: pce
  fonte: datasus
  titulo: Programa de Controle da Esquistossomose
  resumo: 'Programa de Controle da Esquistossomose do DATASUS: a produção de uma localidade
    em uma competência (contagens de exames e atividades do programa).'
  orgao: Ministério da Saúde — Secretaria de Vigilância em Saúde e Ambiente (SVSA),
    Programa de Controle da Esquistossomose
  pagina_oficial: ftp://ftp.datasus.gov.br/dissemin/publicos/PCE/
  licenca: 'Sem licença declarada; dados públicos pela Lei 12.527/2011 (LAI) e Decreto
    8.777/2016 (declaração do próprio fetcher, `FetcherInfo.licenca`); os informes
    técnicos do DATASUS citam o art. 8º da LAI (transparência ativa): https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2011/lei/l12527.htm'
  periodicidade: anual (um arquivo por UF ou nacional, por ano)
  cobertura:
    inicio: '1995'
    fim: em-curso
  unidade: a produção de uma localidade em uma competência (contagens de exames e
    atividades do programa)
  granularidade:
    espacial: localidade e município; um arquivo por UF
    temporal: competência (mês) da atividade; arquivo anual
  formato_bruto: DBC (DBF comprimido com PKWARE DCL), codificação latin1, um arquivo
    por UF e ano
  lake:
    estado: convertido
    particoes:
    - ano
    chave: []
    colunas: 40
  unidades_de_medida:
    quantidade_populacao_trabalhada: quantidade
    quantidade_predios_visitados: quantidade
    quantidade_examinados: quantidade
    quantidade_nao_recolhidos: quantidade
    quantidade_ovos_1_a_4: quantidade
    quantidade_ovos_5_a_16: quantidade
    quantidade_ovos_17_ou_mais: quantidade
    quantidade_positivos_schistosoma: quantidade
    quantidade_a_tratar: quantidade
    quantidade_tratados: quantidade
    quantidade_contraindicacao: quantidade
    quantidade_recusa: quantidade
    quantidade_ausencia: quantidade
    quantidade_ascaris: quantidade
    quantidade_ancilostomo: quantidade
    quantidade_taenia: quantidade
    quantidade_trichocephalus: quantidade
    quantidade_enterobius: quantidade
    quantidade_strongyloides: quantidade
    quantidade_hymenolepis: quantidade
    quantidade_outras_verminoses: quantidade
    quantidade_caramujos_capturados: quantidade
    quantidade_estacoes_pesquisadas: quantidade
    quantidade_biomphalaria_glabrata: quantidade
    quantidade_biomphalaria_straminea: quantidade
    quantidade_biomphalaria_tenagophila: quantidade
    quantidade_outros_caramujos: quantidade
    quantidade_positivos_glabrata: quantidade
    quantidade_positivos_tenagophila: quantidade
    quantidade_positivos_straminea: quantidade
    quantidade_positivos_outros_caramujos: quantidade
    numero_fase: 'número inteiro: contagem ou código numérico (ver Descrição)'
  dados_pessoais: nenhum
  eras: []
  revisado_em: '2026-11-16'
  versao_fetcher: 0.19.0
---

# Programa de Controle da Esquistossomose (`pce`)

## Resumo

O `pce` contém os registros de **atividades de controle da esquistossomose** realizadas pelo Programa de Controle da Esquistossomose (PCE) do Ministério da Saúde. Cada registro (linha) representa a produção de uma **localidade** (distrito, localidade ou área de atuação) em uma **competência** (mês/ano), agregando contagens de exames realizados, positivos, tratamentos, internações, formas clínicas e ações de controle (moluscocidas, atividades educativas etc.). É a base histórica do PCE, que evoluiu posteriormente para o sistema SISPCE.

## Ficha técnica

<!-- gerado:ficha -->

## Origem e coleta

- **Arquivos preliminares:** Não
- **Documentação oficial no FTP:** `/dissemin/publicos/PCE/DOCS` (`DIC_DADOS_SISPCE_PCE-DG.txt`)
- **Tabelas auxiliares no FTP:** `/dissemin/publicos/PCE/AUXILIAR` (`tab_pce.zip`)

### Diretórios e Padrões de Arquivos (`meta.py`)

| Diretório FTP (`dir`) | Prefixo (`filename_prefix`) | Padrão (`filename_pattern`) | Extensão | Preliminar |
|---|---|---|---|---|
| `/dissemin/publicos/PCE/DADOS` | `PCE` | UF + AA (ex.: `PESP00`, `PCEAL15`) | `dbc` | Não |

### Nomenclatura e Armazenamento Local

- **No servidor FTP (`ftp.datasus.gov.br`)**: exemplo real `PESP00.dbc` — `PCE` é o prefixo, `SP` a UF e `00` o ano (2000). Há variações de dois dígitos (`PCEP00`, `PCESP15`). O `.dbc` é a versão compactada do DBF (`DBC`/DATASUS).
- **No armazenamento local do `datasus-fetcher`**: `data/pce/<AAAA>/pce_<AAAA>-<uf>@<AAAAMMDD>.dbc`, por exemplo `data/pce/2024/pce_2024-br@20261016.dbc` (o sufixo `@AAAAMMDD` é a data do arquivo no FTP; arquivos preliminares levam `-preliminar` no nome do dataset).
- **Documentação e Tabelas Auxiliares associadas**: em `PCE/DOCS` está `DIC_DADOS_SISPCE_PCE-DG.txt` (dicionário de dados, com a lista completa de `QT_*` e suas descrições); em `PCE/AUXILIAR` está `tab_pce.zip`, com o arquivo `pce.def` (definições) e tabelas de conversão `.cnv` (UF, município, localidade, região), usados pelo TabWin.

## Conteúdo

A esquistossomose mansônica é uma doença parasitária de veiculação hídrica, endêmica em diversas regiões do Brasil, historicamente nas áreas litorâneas do Nordeste e em partes do Sudeste. O **Programa de Controle da Esquistossomose (PCE)** foi implantado pelo Ministério da Saúde para reduzir a morbidade por meio de busca ativa de casos (exames coproscópicos), tratamento dos positivos, controle do molusco vetor (*Biomphalaria*) e ações de saneamento e educação em saúde.

O **evento gerador** é a **atividade de controle realizada na localidade** — um exame, um tratamento, uma aplicação de moluscocida — que é agregada por localidade e competência no registro do PCE. A **unidade de análise é o registro de produção por distrito/localidade e competência**, com os campos `ID_UF`, `SG_UF`, `ID_DISTR`, `ID_LOC`, `DT_COMP` e uma grande família de contadores `QT_*`: população trabalhada (`QT_POP`), exames realizados (`QT_EXAM`), positivos (`QT_POS`), quantidade por faixa de idade (`QT_1A4`, `QT_5A16`, `QT_17`), tratamentos (`QT_ATRAT`, `QT_TRAT`), formas clínicas (aguda/crônica/compensada/descompensada), internações, recusas, ausências, controle de caracóis (`QT_CI`, `QT_REC`) etc.

O sistema foi, ao longo do tempo, substituído/modernizado pelo **SISPCE**. Os dados no FTP cobrem de 1995 a 2026, com um arquivo `.dbc` por UF e ano (prefixo `PCE` + UF + dois dígitos do ano). Apenas 20 UFs possuem dados, refletindo a distribuição histórica da endemia. Não há diretório preliminar.

Aplicações analíticas típicas: séries históricas de positividade e exames por localidade, avaliação da cobertura do programa, distribuição espacial da esquistossomose, monitoramento de formas clínicas graves e internações, e avaliação de impacto de intervenções de controle.

### Cobertura observada

- Índice do FTP (2026-10): 460 arquivos, de 1995 a 2026, 20 UF(s) com arquivos, última atualização em 2026-07-06.
- Conversão local de amostras (5 arquivo(s) Parquet, de 1995 a 2026), feita em 2026-11-16 com o `datasus-fetcher` 0.19.0: serve de base ao esquema de referência. Períodos fora das amostras podem ter colunas que não aparecem aqui.

### Variáveis de uso mais frequente (resumo da versão anterior desta página)

| Coluna (DBF) | Tipo / Formato | Descrição |
|---|---|---|
| `ID_UF` | String (2) | Código da unidade da federação |
| `SG_UF` | String (2) | Sigla da UF |
| `ID_DISTR` | String | Código do distrito sanitário/localidade |
| `ID_LOC` | String | Código da localidade de atuação |
| `DT_COMP` | String (`AAAAMM`) | Competência (mês/ano) da produção |
| `QT_POP` | Inteiro | População trabalhada na localidade |
| `QT_EXAM` | Inteiro | Exames coproscópicos realizados |
| `QT_POS` | Inteiro | Exames positivos |
| `QT_1A4` / `QT_5A16` / `QT_17` | Inteiro | Exames por faixa de idade (1-4, 5-16, 17+) |
| `QT_ATRAT` / `QT_TRAT` | Inteiro | Tratamentos iniciados/concluídos |
| `QT_NRECOL` | Inteiro | Amostras não recolhidas |
| `QT_CI` / `QT_REC` | Inteiro | Controle de caracóis / recusas |
| `QT_AUS` / `QT_ASC` / `QT_ANC` | Inteiro | Ausências e classificações clínicas |
| `QT_TT` / `QT_EV` / `QT_SE` / `QT_HN` / `QT_OUT` / `QT_CAP` / `QT_PESQ` | Inteiro | Outros contadores de atividades/desfechos |

> A lista completa de colunas `QT_*` e suas descrições está no dicionário `DIC_DADOS_SISPCE_PCE-DG.txt` (documentação oficial no FTP).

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
| `codigo_uf` | `ID_UF` | texto | Código IBGE da unidade da federação onde foi executada a atividade. | — | — |
| `sigla_uf` | `SG_UF` | texto | Sigla da unidade da federação (presente nos arquivos de 1995 a 2017). | — | — |
| `codigo_distrito_saude` | `ID_DISTR` | texto | Código do distrito ou regional de saúde no sistema SISLOC. | — | — |
| `codigo_localidade` | `ID_LOC` | texto | Código da localidade (bairro, vila, povoado) no sistema SISLOC. | — | — |
| `competencia` | `DT_COMP` | data | Competência (mês e ano) de execução da atividade, como primeiro dia do mês. | — | — |
| `codigo_fase` | `CS_FASE` | texto | Código de fase do programa (presente a partir de 2026; sem definição na documentação oficial). | — | — |
| `numero_fase` | `NU_FASE` | inteiro | Número de fase do programa (presente a partir de 2026; sem definição na documentação oficial). | — | — |
| `codigo_drs` | `ID_DRS` | texto | Código do departamento regional de saúde (presente a partir de 2026; sem definição na documentação oficial). | — | — |
| `quantidade_populacao_trabalhada` | `QT_POP` | inteiro | Número de pessoas que receberam recipiente para coleta de material para exame. | — | — |
| `quantidade_predios_visitados` | `QT_PRED` | inteiro | Número de domicílios ou prédios visitados. | — | — |
| `quantidade_examinados` | `QT_EXAM` | inteiro | Número de pessoas examinadas por coproscopia. | — | — |
| `quantidade_nao_recolhidos` | `QT_NRECOL` | inteiro | Número de recipientes não recolhidos (admite valores negativos de ajuste na fonte). | — | — |
| `quantidade_ovos_1_a_4` | `QT_1A4` | inteiro | Número de pessoas com exame identificando de 1 a 4 ovos. | — | — |
| `quantidade_ovos_5_a_16` | `QT_5A16` | inteiro | Número de pessoas com exame identificando de 5 a 16 ovos. | — | — |
| `quantidade_ovos_17_ou_mais` | `QT_17` | inteiro | Número de pessoas com exame identificando 17 ovos ou mais. | — | — |
| `quantidade_positivos_schistosoma` | `QT_POS` | inteiro | Número de pessoas positivas para ovos de Schistosoma mansoni. | — | — |
| `quantidade_a_tratar` | `QT_ATRAT` | inteiro | Número de pessoas previstas para medicação contra esquistossomose. | — | — |
| `quantidade_tratados` | `QT_TRAT` | inteiro | Número de pessoas tratadas contra esquistossomose. | — | — |
| `quantidade_contraindicacao` | `QT_CI` | inteiro | Número de pessoas não tratadas por contraindicação. | — | — |
| `quantidade_recusa` | `QT_REC` | inteiro | Número de pessoas não tratadas por recusa. | — | — |
| `quantidade_ausencia` | `QT_AUS` | inteiro | Número de pessoas não tratadas por ausência. | — | — |
| `quantidade_ascaris` | `QT_ASC` | inteiro | Número de pessoas positivas para Ascaris lumbricoides. | — | — |
| `quantidade_ancilostomo` | `QT_ANC` | inteiro | Número de pessoas positivas para Ancilostomo duodenale. | — | — |
| `quantidade_taenia` | `QT_TAE` | inteiro | Número de pessoas positivas para Taenia. | — | — |
| `quantidade_trichocephalus` | `QT_TT` | inteiro | Número de pessoas positivas para Trichocephalus trichiura. | — | — |
| `quantidade_enterobius` | `QT_EV` | inteiro | Número de pessoas positivas para Enterobius vermicularis. | — | — |
| `quantidade_strongyloides` | `QT_SE` | inteiro | Número de pessoas positivas para Strongyloides stercoralis. | — | — |
| `quantidade_hymenolepis` | `QT_HN` | inteiro | Número de pessoas positivas para Hymenolepis nana. | — | — |
| `quantidade_outras_verminoses` | `QT_OUT` | inteiro | Número de pessoas positivas para outras verminoses. | — | — |
| `quantidade_caramujos_capturados` | `QT_CAP` | inteiro | Número de caramujos capturados na atividade de malacologia. | — | — |
| `quantidade_estacoes_pesquisadas` | `QT_PESQ` | inteiro | Número de estações pesquisadas. | — | — |
| `quantidade_biomphalaria_glabrata` | `QT_BGLA` | inteiro | Quantidade de caramujos capturados da espécie Biomphalaria glabrata. | — | — |
| `quantidade_biomphalaria_straminea` | `QT_BSTR` | inteiro | Quantidade de caramujos capturados da espécie Biomphalaria straminea. | — | — |
| `quantidade_biomphalaria_tenagophila` | `QT_BTEN` | inteiro | Quantidade de caramujos capturados da espécie Biomphalaria tenagophila. | — | — |
| `quantidade_outros_caramujos` | `QT_OUT1` | inteiro | Quantidade de caramujos capturados de outras espécies. | — | — |
| `quantidade_positivos_glabrata` | `QT_POSBGLA` | inteiro | Quantidade de caramujos positivos da espécie Biomphalaria glabrata. | — | — |
| `quantidade_positivos_tenagophila` | `QT_POSBTEN` | inteiro | Quantidade de caramujos positivos da espécie Biomphalaria tenagophila. | — | — |
| `quantidade_positivos_straminea` | `QT_POSBSTR` | inteiro | Quantidade de caramujos positivos da espécie Biomphalaria straminea. | — | — |
| `quantidade_positivos_outros_caramujos` | `QT_POSOUT` | inteiro | Quantidade de caramujos positivos de outras espécies. | — | — |
| `sigla_uf_arquivo` | `sigla_uf_arquivo` | texto | UF do arquivo de origem no FTP (sigla em minúsculas, ou br para arquivos nacionais), gravada pelo conversor. | — | — |

## No lake

- **Dataset no lake:** `datasus/pce`, particionado por `ano` (diretórios `chave=valor`). A UF do arquivo de origem vai na coluna `sigla_uf_arquivo` (as linhas do período saem ordenadas por ela) e o nome do arquivo bruto, na coluna `_origem`; os arquivos de uma mesma partição compartilham um Parquet.
- **Chave:** sem chave natural declarada. Nenhuma combinação de colunas foi conferida como única nas amostras; para tirar duplicatas, defina a chave por consulta (ver Cuidados de uso).
- **Tipos nas amostras** (número de colunas): data: 1, inteiro: 32, texto: 8.
- **Transformações do conversor** (`datasus-fetcher` 0.19.0, `wrangle_datasus` e `LakeConverter`): nomes de coluna em minúsculas; textos aparados (espaços das pontas saem); valores de preenchimento (texto vazio, `NA`, `null`, `None` e códigos como `999999` e `00000000`, conforme a lista `SENTINEL_NULLS` do pacote) viram nulo; colunas de código (CID, CNES, município, procedimento, CEP, número de AIH e semelhantes) ficam como texto, preservando zeros à esquerda; colunas de data no formato `AAAAMMDD` viram data (valores inválidos interrompem a conversão em vez de virarem nulo); valores monetários com casas decimais ficam como decimal exato; registros marcados como excluídos no DBF são descartados; arquivos DBC sem nenhuma linha passam pela mesma limpeza dos demais (desde a 0.25.2; até a 0.25.1 saíam sem a limpeza).
- **Esquema de referência:** `pce.schema.json`, gerado por conversão local de amostras. Tipos listados com mais de um valor variam entre partições.

## Cuidados de uso

- **Contagem em dobro:** a fonte publica um arquivo nacional e também os estaduais, e o lake guarda os dois. As linhas `br` somam o mesmo que as das UFs em quase todos os anos, então somar tudo dobra o total. Prefira o arquivo nacional, `dados.filter(pl.col("sigla_uf_arquivo") == "br")`: em 2023 os estaduais estão incompletos (1.108 linhas, contra 9.452 do nacional); em 2024 a diferença é pequena (4.473 contra 4.468). Situação dos arquivos convertidos em 12/2026.
- os dados são **agregados** (não é base de pacientes individuais); a cobertura é restrita a 20 UFs (áreas endêmicas); há apenas `DOCS`/`AUXILIAR` em maiúsculas; o `.dbc` precisa ser descompactado (DBF) antes da leitura; a nomenclatura de anos usa 2 dígitos, exigindo o mapa de ano correto; e há sobreposição histórica com o SISPCE, recomendando atenção a mudanças de sistema no período. (texto da versão anterior desta página; não reconferido nesta revisão.)
- **Tipo que varia entre períodos:** `quantidade_populacao_trabalhada`, `quantidade_predios_visitados`, `quantidade_examinados`, `quantidade_nao_recolhidos`, `quantidade_ovos_1_a_4`, `quantidade_ovos_5_a_16`, `quantidade_ovos_17_ou_mais`, `quantidade_positivos_schistosoma`, `quantidade_a_tratar`, `quantidade_tratados`, `quantidade_contraindicacao`, `quantidade_recusa`, `quantidade_ausencia`, `quantidade_ascaris`, `quantidade_ancilostomo`, `quantidade_taenia`, `quantidade_trichocephalus`, `quantidade_enterobius`, `quantidade_strongyloides`, `quantidade_hymenolepis`, `quantidade_outras_verminoses`, `quantidade_caramujos_capturados`, `quantidade_estacoes_pesquisadas`, `quantidade_biomphalaria_glabrata`, `quantidade_biomphalaria_straminea` e outras aparecem com mais de um tipo nas amostras (por exemplo, inteiro em alguns períodos e texto em outros); leia a coluna `Tipo` do dicionário e converta explicitamente antes de empilhar períodos. Evidência: conversão local de amostras em 2026-11-16, `datasus-fetcher` 0.19.0.
- **Colunas que não existem em todo o período:** 4 colunas aparecem só em parte das amostras (a coluna `Período` do dicionário dá o intervalo amostrado); consultas sobre vários períodos devem tolerar colunas ausentes (ex.: `pl.scan_parquet(..., missing_columns="insert")` ou `diagonal_relaxed`). Evidência: conversão local de amostras em 2026-11-16, `datasus-fetcher` 0.19.0.
- **Dado pessoal:** as colunas listadas em `dados_pessoais` no cabeçalho são o inventário por nome de coluna; atributos demográficos e territoriais (sexo, raça/cor, idade, município de residência) não entram na lista, mas combinados podem identificar uma pessoa.

## Exemplos

### Consulta sobre o lake (polars)

Quantas linhas há por período e por UF do arquivo de origem? (confere a cobertura do lake antes de qualquer análise)

```python
from pathlib import Path

import polars as pl

arquivos = sorted(Path("lake/datasus/pce").glob("**/*.parquet"))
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
datasus-fetcher list pce

# baixa um recorte, com a documentação oficial e as tabelas auxiliares (`--dry-run` só lista)
datasus-fetcher sync pce -o ./data --start 2020 --end 2024 --docs --aux

# converte o que foi baixado para o lake (Parquet particionado)
datasus-fetcher convert -i ./data -o ./lake --dataset pce
```

## Referências

- **Servidor FTP do DATASUS**: `ftp://ftp.datasus.gov.br/dissemin/publicos/PCE/DADOS`
- **Portal de Transferência de Arquivos do DATASUS**: https://datasus.saude.gov.br/transferencia-de-arquivos/
- **TabNet DATASUS**: https://datasus.saude.gov.br/informacoes-de-saude-tabnet/
- **Ministério da Saúde — Vigilância da Esquistossomose e PCE/SISPCE**: https://www.gov.br/saude/pt-br
- **Dicionário de dados `DIC_DADOS_SISPCE_PCE-DG.txt`** e pacote `tab_pce.zip` no FTP DATASUS
- **Guia de Vigilância em Saúde (MS)** — capítulo de esquistossomose mansoni
