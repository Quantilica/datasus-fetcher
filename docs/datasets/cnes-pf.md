---
dataset:
  id: cnes-pf
  fonte: datasus
  titulo: Profissional
  resumo: 'Profissional do DATASUS: um vínculo profissional–estabelecimento–ocupação
    (CBO), em uma competência.'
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
  unidade: um vínculo profissional–estabelecimento–ocupação (CBO), em uma competência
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
    colunas: 43
  unidades_de_medida: null
  dados_pessoais:
  - coluna: cpf_cnpj
    categoria: CPF ou CNPJ (do estabelecimento ou do prestador; pode ser CPF de pessoa
      física)
  - coluna: cpf_prof
    categoria: CPF
  - coluna: nomeprof
    categoria: nome do profissional de saúde
  - coluna: cns_prof
    categoria: Cartão Nacional de Saúde (CNS)
  - coluna: cpfunico
    categoria: CPF
  eras: []
  revisado_em: '2026-11-16'
  versao_fetcher: 0.19.0
---

# Profissional (`cnes-pf`)

## Resumo

O `cnes-pf` contém os microdados do arquivo de **Profissionais** do Cadastro Nacional de Estabelecimentos de Saúde (CNES), que registra os vínculos dos profissionais de saúde com os estabelecimentos cadastrados. Cada registro (linha) representa um **vínculo profissional–estabelecimento–ocupação (CBO)** em uma competência mensal, descrevendo a ocupação exercida, o vínculo empregatício com o SUS, a carga horária e o conselho de classe. É a maior base do CNES em volume e a principal fonte para dimensionar a força de trabalho em saúde no Brasil.

## Ficha técnica

<!-- gerado:ficha -->

## Origem e coleta

- **Arquivos preliminares:** Não
- **Documentação oficial no FTP:** `/dissemin/publicos/CNES/200508_/doc` (`IT_CNES_1706.pdf`)
- **Tabelas auxiliares no FTP:** `/dissemin/publicos/CNES/200508_/Auxiliar` (`TAB_CNES.zip`)

### Diretórios e Padrões de Arquivos (`meta.py`)

| Diretório FTP (`dir`) | Prefixo (`filename_prefix`) | Padrão (`filename_pattern`) | Extensão | Preliminar |
|---|---|---|---|---|
| `/dissemin/publicos/CNES/200508_/Dados/PF` | `PF` | UF + AA + MM (ex.: `SP2401`) | `dbc` | Não |

### Nomenclatura e Armazenamento Local

- **No servidor FTP (`ftp.datasus.gov.br`)**: exemplo real `PFSP2401.dbc` — `PF` (Profissionais), `SP` (UF), `24` (ano), `01` (mês). Há também `PFBR<AA><MM>.dbc`.
- **No armazenamento local do `datasus-fetcher`**: `data/cnes-pf/<AAAAMM>/cnes-pf_<AAAAMM>-<uf>@<AAAAMMDD>.dbc`, por exemplo `data/cnes-pf/202401/cnes-pf_202401-sp@20261016.dbc` (o sufixo `@AAAAMMDD` é a data do arquivo no FTP; arquivos preliminares levam `-preliminar` no nome do dataset).
- **Documentação e Tabelas Auxiliares associadas**: `IT_CNES_1706.pdf` (seção "Layout dos arquivos de Profissionais — PF*.dbf") e o pacote de domínios `TAB_CNES.zip` (que inclui a tabela de CBO e de conselhos).

## Conteúdo

O arquivo `PF` integra o CNES, sistema oficial mantido pelo Ministério da Saúde (Secretaria Executiva/DATASUS) e alimentado continuamente pelos estabelecimentos de saúde por meio do SCNES, sob responsabilidade dos gestores estaduais e municipais (Portarias SAS/MS nº 403/2000 e nº 511/2000; Portaria GM/MS nº 1.646/2015). Ele materializa a dimensão "trabalhadores" do cadastro e é a base para políticas de gestão do trabalho e da educação na saúde, para a vinculação de produção assistencial (SIH/SIA) e para a identificação de profissionais habilitados.

O **evento gerador** é a declaração mensal dos profissionais vinculados ao estabelecimento na FCES/SCNES. A **unidade de análise é o vínculo** identificado pela terna `CNES` + `CPF_PROF` (ou `CNS_PROF`) + `CBO` + `VINCULAC`, em cada competência. Um mesmo profissional pode ter vários vínculos (em um ou vários estabelecimentos), com diferentes ocupações (CBO) e cargas horárias. O arquivo traz o nome (`NOMEPROF`), o CBO, o CNS, o conselho de classe (`CONSELHO`/`REGISTRO`), os indicadores de vínculo com o SUS (`VINCUL_C`, `VINCUL_A`, `VINCUL_N`) e a carga horária decomposta (hospitalar, ambulatorial e outras).

A nomenclatura histórica reflete sucessivas ampliações: a padronização de CNS e CPF, a introdução de `CPF_UNICO`/`CBO_UNICO` (contadores de unicidade) e o campo `UFMUNRES` (município de residência do profissional). Não há diretório preliminar. O volume é muito alto porque inclui todas as ocupações de nível superior, técnico e médio vinculadas a cada estabelecimento, mês a mês.

Aplicações analíticas típicas: número de médicos, enfermeiros, técnicos e demais profissionais por município/UF, razão profissional por habitante, carga horária média, identificação de profissionais SUS vs. não SUS, planejamento de recursos humanos, estudos de fixação/rotatividade e vinculação de registros de produção (por exemplo, CBO do executante em SIA/SIH).

### Cobertura observada

- Índice do FTP (2026-10): 6858 arquivos, de 2005-08 a 2026-09, 27 UF(s) com arquivos, última atualização em 2026-10-15.
- Conversão local de amostras (5 arquivo(s) Parquet, de 2005-08 a 2026-02), feita em 2026-11-16 com o `datasus-fetcher` 0.19.0: serve de base ao esquema de referência. Períodos fora das amostras podem ter colunas que não aparecem aqui.

### Variáveis de uso mais frequente (resumo da versão anterior desta página)

| Coluna (DBF) | Tipo / Formato | Descrição |
|---|---|---|
| `CNES` | String (7) | Número nacional do estabelecimento de saúde |
| `CODUFMUN` | String (6) | Código do município do estabelecimento (UF + MUNIC, sem dígito) |
| `COMPETEN` | String (`AAAAMM`) | Ano e mês de competência da informação |
| `CPF_PROF` | String (11) | CPF do profissional (ou `99999999999` se não informado) |
| `CNS_PROF` | String (15) | Cartão Nacional de Saúde do profissional |
| `NOMEPROF` | String (60) | Nome do profissional |
| `CBO` | String (6) | Código da ocupação/especialidade (CBO) |
| `CONSELHO` | String (2) | Código do conselho de classe |
| `REGISTRO` | String (13) | Número do registro no conselho de classe |
| `VINCULAC` | String (6) | Vínculo empregatício (código composto) |
| `VINCUL_C` / `VINCUL_A` / `VINCUL_N` | String (1) | Vínculo: contratado SUS / autônomo SUS / não identificado |
| `PROF_SUS` / `PROFNSUS` | String (1) | Caracterização do profissional que realiza atendimento SUS / não SUS |
| `HORA_AMB` / `HORAHOSP` / `HORAOUTR` | String (3) | Carga horária ambulatorial / hospitalar / outras |
| `UFMUNRES` | String (8) | UF + município de residência do profissional |
| `NAT_JUR` | String (4) | Natureza jurídica do estabelecimento |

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
| `cpf_cnpj_estabelecimento` | `CPF_CNPJ` | texto | CPF do Estabelecimento, caso pessoa física ou CNPJ, caso pessoa jurídica. | — | — |
| `codigo_grau_dependencia` | `NIV_DEP` | texto | Grau de dependência, onde: 1-Individual 3-Mantida. | — | — |
| `cnpj_mantenedora` | `CNPJ_MAN` | texto | CNPJ da mantenedora do estabelecimento. | — | — |
| `codigo_esfera_administrativa` | `ESFERA_A` | texto | Código da esfera administrativa. | — | — |
| `codigo_atividade_ensino` | `ATIVIDAD` | texto | Código da atividade de ensino. | — | — |
| `codigo_retencao_tributos` | `RETENCAO` | texto | Código de retenção de tributos. | — | — |
| `codigo_natureza_organizacao` | `NATUREZA` | texto | Código da natureza da organização. | — | — |
| `codigo_fluxo_clientela` | `CLIENTEL` | texto | Código de fluxo da clientela. | — | — |
| `tipo_unidade` | `TP_UNID` | texto | Tipo de unidade (estabelecimento). | — | — |
| `codigo_turno_atendimento` | `TURNO_AT` | texto | Código de turno de atendimento. | — | — |
| `codigo_nivel_hierarquia` | `NIV_HIER` | texto | Código do nível de hierarquia. | — | — |
| `codigo_estabelecimento_terceiro` | `TERCEIRO` | texto | O estabelecimento é terceiro: 1-Sim 0-Não 2-não. | — | — |
| `cpf_profissional` | `CPF_PROF` | texto | CPF do Profissional ou caso “99999999999” caso não seja preenchido. Contador de CPF ÚNICO do Profissional. | — | — |
| `codigo_cbo` | `CBO` | texto | deve ser “1”. Código da especialidade do profissional. | — | — |
| `codigo_cbo_unico` | `CBOUNICO` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `nome_profissional` | `NOMEPROF` | texto | Nome do profissional. | — | — |
| `cns_profissional` | `CNS_PROF` | texto | CNS do profissional ou “999999999999999” caso não seja preenchido. | — | — |
| `codigo_conselho_classe` | `CONSELHO` | texto | Código do conselho de classe. | — | — |
| `numero_registro_conselho` | `REGISTRO` | texto | Número do registro no conselho de classe. | — | — |
| `codigo_vinculacao_estabelecimento` | `VINCULAC` | texto | Vínculo empregatício com o estabelecimento:. | — | — |
| `indicador_vinculo_contratado_sus` | `VINCUL_C` | texto | Vínculo empregatício com o estabelecimento: Contratado SUS. | — | — |
| `indicador_vinculo_autonomo_sus` | `VINCUL_A` | texto | Vínculo empregatício com o estabelecimento: Autônomo SUS. | — | — |
| `indicador_vinculo_nao_identificado` | `VINCUL_N` | texto | Vínculo empregatício com o estabelecimento: Vínculo não identificado (registros de profissionais não SUS e outras situações anômalas). | — | — |
| `carga_horaria_outras` | `HORAOUTR` | inteiro | Carga horária não ambulatorial, nem hospitalar. | — | — |
| `carga_horaria_hospitalar` | `HORAHOSP` | inteiro | Carga horária HOSPITALAR. | — | — |
| `carga_horaria_ambulatorial` | `HORA_AMB` | inteiro | Carga horária AMBULATORIAL. | — | — |
| `competencia` | `COMPETEN` | data | Ano e Mês de competência da informação (AAAAMM). | — | — |
| `codigo_profissional_sus` | `PROF_SUS` | texto | Caracterização do PROFISSIONAL que realiza ATENDIMENTO SUS. | — | — |
| `codigo_profissional_nao_sus` | `PROFNSUS` | texto | Caracterização do PROFISSIONAL que realiza ATENDIMENTO NÃO SUS. | — | — |
| `indicador_cpf_unico` | `CPFUNICO` | texto | Sem descrição na documentação oficial consultada; o nome é o do campo no arquivo de origem. | — | — |
| `codigo_municipio_residencia_profissional` | `UFMUNRES` | texto | Código da UF + município de residência do profissional (sem dígito). | — | — |
| `codigo_natureza_juridica` | `NAT_JUR` | texto | Natureza Jurídica de Leitos - Nomenclatura (LT*.dbf). | — | — |
| `codigo_cpf_unico` | `CPF_UNICO` | texto | Indicador ou CPF único do profissional no leiaute histórico. | — | — |
| `sigla_uf_arquivo` | `sigla_uf_arquivo` | texto | UF do arquivo de origem no FTP (sigla em minúsculas, ou br para arquivos nacionais), gravada pelo conversor. | — | — |

## No lake

- **Dataset no lake:** `datasus/cnes-pf`, particionado por `ano`, `mes` (diretórios `chave=valor`). A UF do arquivo de origem vai na coluna `sigla_uf_arquivo` (as linhas do período saem ordenadas por ela) e o nome do arquivo bruto, na coluna `_origem`; os arquivos de uma mesma partição compartilham um Parquet.
- **Chave:** sem chave natural declarada. Nenhuma combinação de colunas foi conferida como única nas amostras; para tirar duplicatas, defina a chave por consulta (ver Cuidados de uso).
- **Tipos nas amostras** (número de colunas): data: 1, inteiro: 3, texto: 38.
- **Transformações do conversor** (`datasus-fetcher` 0.19.0, `wrangle_datasus` e `LakeConverter`): nomes de coluna em minúsculas; textos aparados (espaços das pontas saem); valores de preenchimento (texto vazio, `NA`, `null`, `None` e códigos como `999999` e `00000000`, conforme a lista `SENTINEL_NULLS` do pacote) viram nulo; colunas de código (CID, CNES, município, procedimento, CEP, número de AIH e semelhantes) ficam como texto, preservando zeros à esquerda; colunas de data no formato `AAAAMMDD` viram data (valores inválidos interrompem a conversão em vez de virarem nulo); valores monetários com casas decimais ficam como decimal exato; registros marcados como excluídos no DBF são descartados; arquivos DBC sem nenhuma linha passam pela mesma limpeza dos demais (desde a 0.25.2; até a 0.25.1 saíam sem a limpeza).
- **Esquema de referência:** `cnes-pf.schema.json`, gerado por conversão local de amostras. Tipos listados com mais de um valor variam entre partições.

## Cuidados de uso

- como um profissional pode ter múltiplos vínculos e CBOs, contagens de "profissionais" exigem deduplicação por `CPF_PROF`/`CNS_PROF`; cargas horárias são texto e podem ultrapassar limites plausíveis (validação recomendada); os campos `CPF_UNICO`/`CBO_UNICO` ajudam a detectar duplicidades; e por ser a maior tabela do CNES (~43,5 GB), o processamento deve ser particionado por UF/competência e convertido a Parquet para análises. (texto da versão anterior desta página; não reconferido nesta revisão.)
- **Colunas que não existem em todo o período:** 1 colunas aparecem só em parte das amostras (a coluna `Período` do dicionário dá o intervalo amostrado); consultas sobre vários períodos devem tolerar colunas ausentes (ex.: `pl.scan_parquet(..., missing_columns="insert")` ou `diagonal_relaxed`). Evidência: conversão local de amostras em 2026-11-16, `datasus-fetcher` 0.19.0.
- **Dado pessoal:** as colunas listadas em `dados_pessoais` no cabeçalho são o inventário por nome de coluna; atributos demográficos e territoriais (sexo, raça/cor, idade, município de residência) não entram na lista, mas combinados podem identificar uma pessoa.

## Exemplos

### Consulta sobre o lake (polars)

Quantas linhas há por período e por UF do arquivo de origem? (confere a cobertura do lake antes de qualquer análise)

```python
from pathlib import Path

import polars as pl

arquivos = sorted(Path("lake/datasus/cnes-pf").glob("**/*.parquet"))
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
datasus-fetcher list cnes-pf

# baixa um recorte, com a documentação oficial e as tabelas auxiliares (`--dry-run` só lista)
datasus-fetcher sync cnes-pf -o ./data --start 2024-01 --end 2024-12 --regions sp rj --docs --aux

# converte o que foi baixado para o lake (Parquet particionado)
datasus-fetcher convert -i ./data -o ./lake --dataset cnes-pf
```

## Referências

- **Servidor FTP do DATASUS**: `ftp://ftp.datasus.gov.br/dissemin/publicos/CNES/200508_/Dados/PF`
- **Portal de Transferência de Arquivos do DATASUS**: https://datasus.saude.gov.br/transferencia-de-arquivos/
- **TabNet DATASUS**: https://datasus.saude.gov.br/informacoes-de-saude-tabnet/
- **CNES — site oficial e Wiki CNES**: https://cnes.datasus.gov.br/ e https://wiki.saude.gov.br/cnes/
- **Nota Técnica `IT_CNES_1706.pdf`** (layout PF) e `TAB_CNES.zip` (tabela CBO e conselhos)
- **Portaria GM/MS nº 1.646/2015** (institui o CNES)
- **PCDaS/Fiocruz — CNES**: https://pcdas.icict.fiocruz.br/conteudo/tecnico/cnes
