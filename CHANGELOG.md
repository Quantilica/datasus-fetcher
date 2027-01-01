# Changelog

Todas as mudanças notáveis deste projeto serão documentadas neste arquivo.

O formato segue [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/),
e este projeto adere ao [Semantic Versioning](https://semver.org/lang/pt-BR/).

## [Não lançado]

### Adicionado

- `dominio-epocas`: para as colunas cujo código muda de sentido com o tempo, a tabela de domínio de cada período, gerado da chave `dominios_por_epoca` dos contratos (fora da assinatura do contrato). São 118 colunas em 25 conjuntos (escolaridade, raça/cor, semanas de gestação e estabelecimento no SIM e no SINASC; colunas da CID-9; especialidade, cobrança, caráter e marca de UTI no SIH; instrumento, tipo de atendimento e gestão no SIA-PA; país de residência no SINAN; número de filhos no SIM CID-10). Período sem entrada fica sem rótulo. Pede `quantilica-cli` com suporte a `dominio-epocas` (um anterior deixa essas colunas sem rótulo) e `quantilica-analytics>=0.31.0`, o novo piso do extra `analysis` (a 0.30.0 recusa os contratos com `dominios_por_epoca`; a 0.31.0 ainda não está publicada no índice).
- `quantilica_ocupacao` no `dominio-sim`: ocupação dos óbitos da CID-9, de 1984 a 1995, ligada a dez colunas (pai e mãe nos quatro conjuntos; o próprio falecido em `sim-do-cid09` e `sim-doext-cid09`). É tabela nossa, só com nomes do `OCUPACAO.CNV` e da `TABOCUP.DBF`, com a origem linha a linha (`scripts/gerar_ocupacao_cid9.py`); os códigos que o dado desmente (`001`, `540`, `634`, `703`, `971`) ficam sem rótulo, e 1979-1983 também, porque os códigos agropecuários tinham outro sentido.
- Tabelas próprias, com prefixo `quantilica_` e a fonte do rótulo em `arquivo_origem` (`dominios/proprias.toml`): `quantilica_numfilh` e `quantilica_momento_obito` no `dominio-sim`, `quantilica_gestao` no `dominio-sia` (revisão 4 do conversor dos `dominio-*`). Ligam número de filhos, momento do óbito e gestor do SIA, que não tinham tabela oficial correta. Momento do óbito fica de fora no óbito fetal e infantil, o número de filhos do SIM CID-10 só tem rótulo a partir de 1997, menos em 1998 (em 1996 e, em MG, em 1998 o `00` serve de ignorado), e o gestor do SIA-PA só tem rótulo a partir de 2008 (antes a gestão estadual vinha como `UF9999`).
- Avisos nas páginas: nacionalidade `055` no `sih-rd`, `indicador_do_nova` de 2011 e 2014 no SIM, filhos mortos de 1999 a 2010 no óbito fetal, semanas de gestação na CID-9, tipo de atendimento e origem no SIA, óbito nos códigos de cobrança do SIH até 2007.
- Ficam sem rótulo, porque o dado desmente a tabela ou não a confirma: `codigo_autoctone` dos agravos do SINAN que não cumprem a regra de `scripts/mapa_dominios/autoctone.tsv` (no máximo 30% dos "Não" com infecção na residência, ao menos 90% de "Não" quando os municípios diferem e 100 ou mais "Não" comparáveis), e o do `sinan-exan` até 2017; na CID-9 do SIM, a escolaridade do falecido e do pai em 1994, os filhos vivos em 1990-1991 e o tipo de parto em 1980-1991; o número de filhos do SIM CID-10 em 1998; o tipo de atendimento do `sia-pa` antes de 1998.
- As páginas dos conjuntos com coluna por época trazem o período de cada tabela, gerado dos contratos (`scripts/remissao_epocas.py`).
- `scripts/conferir_dominios.py --dados`: acusa o salto da participação de um código por ano e por UF e o par de códigos que se compensam (aceites em `saltos_aceitos.tsv`, item a item por código, UF, ano e sentido; os identificadores de cadastro, em bloco), cruza o rótulo com outra variável da mesma linha (número de APAC, óbito, indicador de alta, mantenedora, município) e reprova o período que alcança um mês desmentido.
- `dominios/defs.toml`: os `.def` do TabWin que valem para cada dataset, por prioridade. Antes a proposta do mapa usava o `.def` que mais campos cobria, o que dava tabelas de outro agravo ou de mortalidade materna.
- Mapa coluna → domínio aplicado nos contratos: 2.875 colunas com `dominio` (e `dominio_posicao`, `dominio_tamanho`, `dominios_agrupamento` quando cabem), das quais o `dominio-colunas` é gerado. As chaves não entram na assinatura do contrato, que não muda. As demais colunas de texto têm o motivo em `scripts/mapa_dominios/sem_dominio.tsv`, inclusive as que ficaram sem ligação porque o código muda de sentido entre épocas; as ligações com cobertura menor que 99%, em `ressalvas.tsv`.
- `scripts/cobertura_dominios.py`: fração dos registros com rótulo, por coluna, num lake.
- `scripts/conferir_dominios.py`: procura rótulo errado comparando cada ligação com as tabelas de outra época, de outro agravo ou de outro `.def` sobre os valores do dado, e ano a ano. O que foi aceito fica em `scripts/mapa_dominios/conflitos_aceitos.tsv`, e os testes falham para divergência sem aceite ou ligação não conferida. O mesmo script lista o código frequente que sai com rótulo genérico ("Ign/Branco" e afins) sem o dicionário oficial o confirmar (`scripts/extrair_categorias_sinan.py` lê os do SINAN); o aceito fica em `genericos_aceitos.tsv`. Lista também o recorte que descarta parte do valor, com o valor bruto (`recortes_aceitos.tsv`), e reprova o que transforma código em zeros.

### Alterado

- Piso `quantilica-analytics>=0.30.0` no extra `analysis`: os contratos usam as chaves de domínio, de coluna derivada e de faixa de data dessa versão.

### Corrigido

- Tabela de domínio com acento ou espaço no nome do arquivo ganha nome ASCII (`Raça.cnv` vira `raca`): o nome com acento não era aceito como `dominio` no contrato.
- `dominio-comum` perde a tabela `versao`, que é diferente no SIM e no SINASC; cada um passa a tê-la no seu `dominio-<sistema>` (revisão 2 do conversor dos `dominio-*`).
- No `s_cid` do SIA, o "CID NÇO IDENTIFICADO" sai dos códigos em formato de CID que a tabela não nomeia (C61, N18.5, C56 e outros) e do "0" que o SIA-PA grava onde não há CID, que ficam sem rótulo (revisão 3 do conversor dos `dominio-*`).
- `sync --aux` e `sync --docs` voltam a trazer as tabelas auxiliares e a documentação dos sistemas (`sia`, `sih`, `sim`, `sinasc`, `cnes`, `sinan`...): elas são publicadas por sistema, e desde a validação dos ids de dataset só `ciha`, `pce`, `po` e `resp` (sistema com o nome do dataset) eram listados. `sync sih-rd --aux` passa a baixar também o `TAB_SIH.zip`.
- A leitura de `.dbf` pelo dbfread funciona no Python 3.15, que deixou de normalizar o nome do codec: dava `unknown encoding: dbf-auto-latin1`.

## [0.27.0] - 2026-12-28

### Removido

- `sync`: as opções `--convert` e `--parquet-dir` (conversão para Parquet avulso logo após o download; `--parquet-dir` já estava depreciada). Para converter o que foi baixado, use `datasus-fetcher convert` (Lake Hive Parquet) ou `datasus-fetcher pipeline` (download e conversão em lote). A função `convert_directory` e o comando `decompress` de pasta não mudam.

### Adicionado

- `idade.py`: derivação única da idade (SIM, SINAN, SIH-RD/RJ, CIH-CR, CIHA, SIA APAC, SIA-PS/SAD, SIA-PA e PO) em `idade_unidade`, `idade_quantidade` e `idade_anos` (`derivada = true`; `sia-pa` e `po` só `idade_anos`). Código inválido vira nulo.
- Contratos: `data_minima`/`data_maxima` (`1850-01-01` para nascimento, `1975-01-01` para eventos; máximo `"geracao"`, a data do `@AAAAMMDD` do bruto, via `contrato_do_arquivo`), `sentinelas` por coluna e `max_invalid_frac = 1.0` nos 133 contratos. Exige o `quantilica-analytics` que traz essas chaves (ainda não lançado; o piso da dependência não foi alterado aqui).
- Colunas de data derivadas nas datas parciais do SIM e do SINASC e em `data_motivo_saida` do SIA-PS/SAD.
- `scripts/paridade_conversao.py` e `scripts/paridade_diferencas.json`: paridade da conversão contra `origin/main`.
- README: seções "Datas" e "Idade".
- `scripts/coerencia_idade.py`: confere a idade de um lake convertido contra nascimento e evento, e a fração de idade zero por mês do `sia-pa`; a paridade repete a regra do leitor e não via esses erros.
- `dominio-colunas` declara no rodapé que foi gerado dos contratos (`quantilica.generated_from`), o que a auditoria do lake exige de um Parquet sem arquivo bruto.

### Corrigido

- O arquivo preliminar não entra mais no lake quando há o definitivo do mesmo período e UF, e sai do Parquet em que os dois já estavam (`sinasc-dn`, `sim-do-cid10`, `sinan-hant` e `sinan-botu` de 2025 e `sinan-tetn` de 2022 contavam em dobro). Se o definitivo não abre, o preliminar fica.
- Páginas de `sinasc-dn`, `sim-do-cid10`, `sim-do-cid09`, `pce` e `resp`: aviso de contagem em dobro (arquivo nacional junto com os estaduais) e o filtro que a evita.
- Leitor de `.cnv` (`dominio-*`): a sequência repetida com outra descrição é outra categoria (antes o código levava o rótulo da primeira, como escolaridade 3 em "Fundamental II"); a coluna dos códigos não se desloca com espaços na lista (`1 ,01, 1`), o que esvaziava `pais` e cortava `encerra` e `imgvp`; CP850 e Windows-1252 decididos linha a linha, também em maiúsculas e nos rótulos de `.dbf`; tabela com categorias e nenhuma linha vira aviso (`sem_linhas`); fim do custo quadrático em categorias de muitos códigos.
- `dominio-comum`: o início de vigência é o menor entre os sistemas que trazem a tabela (`[inicio]` de `comum.toml`).
- `dominio-*` declaram revisão do conversor (`REVISAO_DOS_DOMINIOS`): sem ela, mudar o leitor ou as listas não regravava nada.

### Alterado

- Camada única de conversão: `wrangle_datasus` deixa de converter datas, decimais e inteiros (`DATE_COLUMNS`, `FLOAT_COLUMNS`, `INTEGER_COLUMNS`) e de anular a lista global `SENTINEL_NULLS`; quem converte é o contrato.
- Colunas `texto_*` de data rebaixadas por sujeira voltam a `date` e perdem o prefixo (470 colunas renomeadas; lista em `scripts/paridade_diferencas.json`, campo `renomeadas`). `sih-rd` e `sih-rj` mantêm o `IDADE` bruto em `idade_valor` e ganham `idade_quantidade` como coluna derivada nova (igual aos demais sistemas: `COD_IDADE` 5 e `IDADE` 5 dão 105).
- Formatos por era corrigidos (`data_cadastro`, nascimento e autorização do gestor do SIH-RD, datas do SIM CID-09, encerramento e transferências do SINAN, competências do `sia-pa`).
- `sinan-*`: idades de 100 a 130 anos (`4100` a `4130`) valem; `400` (SIM) e `4000` (SINAN) dão `idade_anos = 0`.
- `sih-rd`: o nascimento de seis dígitos (arquivos de 1992 a 1997) é lido como 19AA; se cair depois da saída, como 18AA quando a idade informada confirma e nulo quando não confirma. O texto original fica em `texto_data_nascimento` e `data_nascimento` passa a ser derivada dele (as datas parciais de 1998, como `19770900`, não se perdem).
- `cih-cr` e `ciha`: `idade_quantidade` nula em dias, meses e a partir de 100 anos, e `idade_anos` nula a partir de 100 anos, porque a fonte trunca o campo. Revisão 1 do conversor nos dois, para o build regravar o que já estava no lake.
- `sia-pa`, janeiro a julho de 2008: idade `000` é "não informada" e dá `idade_anos` nula, salvo no registro individualizado (`I`). Revisão 3 do conversor só nesses sete períodos.
- `data_minima = 1900-01-01` nas datas de vida do paciente anteriores ao sistema (vacina, tratamento e cirurgia anteriores, diálise, diagnóstico, primeiros sintomas, alvará, portaria e publicação).
- `cnes-*`: `competencia_desativacao` (`cnes-ep`), `data_portaria` e `competencia_portaria` ficam texto (`texto_*`) e ganham a derivada com o nome anterior, nula para `900001` e ano 9000. `sim-*-cid09`: `data_registro_legado` idem (`texto_data_registro_legado`).
- `faixa_consultas_pre_natal` (`sinasc-dn`, `sinasc-dnex`): `int32` para `string`.
- Sentinelas como `999999` ou `99999999` deixam de ser nulas onde o bruto as usa como código (por exemplo CEP e `sia-pa`).

## [0.26.3] - 2026-12-23

### Alterado

- Republicação após remover macOS da etapa de smoke (os wheels macOS x86_64 e arm64 continuam incluídos).

## [0.26.2] - 2026-12-22

### Alterado

- Republicação após troca do runner macOS do workflow de empacotamento para `macos-latest`.

## [0.26.1] - 2026-12-22

### Alterado

- Republicação para incluir todos os artefatos multiplataforma.

### Adicionado

- `lake`: contratos de colunas tipadas em `src/datasus_fetcher/contratos/` para todos os 133 datasets (`base-*`, `cih-cr`, `ciha`, `pce`, `po`, `resp`, `sisprenatal-pn`, `sinasc`, `sismama`, `siscolo`, `sih`, `sim`, `sia`, `cnes` e `sinan`), com nomes padronizados em português, tipos explícitos, sentinelas medidas no bruto e validação automática (`check_definition`, `verificar_nome` e `tipos_logicos_esperados`).
- `renomeacoes`: registro das regras de renomeação de arquivos brutos preliminares (`_preliminar`) via entry point `quantilica.renomeacoes`.
- `docs`: esquemas JSON e tabelas de variáveis das 133 páginas de dados atualizados a partir dos contratos.

### Corrigido

- `lake`: coluna de membro com a UF do arquivo de origem padronizada como `sigla_uf_arquivo` nos datasets tipados.
- `_decode_pool`: verificação de `SubprocessRunner` passa a usar o atributo `supports_contract` em vez de `isinstance` sobre o símbolo do módulo.

### Alterado

- `lake_contratos`: `contrato(dataset_id)` passa a levantar `FileNotFoundError` quando o arquivo `.columns.toml` não existe.

## [0.25.3] - 2026-12-19

### Corrigido

- `lake`: sete datasets passam à revisão 2 do conversor (`REVISAO_DO_CONVERSOR`, em `datasus_fetcher.lake`): `sinan-cole`, `sinan-pest`, `sinan-tetn`, `cnes-ee`, `siscolo-hc`, `sismama-cm` e `sismama-hm`. A 0.25.2 corrigiu o leitor para a UF sem registros, mas os períodos já publicados em que ela deixou colunas em maiúsculas e a coluna `_deleted` só são regravados se a revisão do dataset subir. O build seguinte, sem `--force`, reconverte esses sete datasets por inteiro (de 13 s a 28 min por dataset) e regrava esses períodos. Na regravação, em `sinan-tetn`, as colunas de data inteiramente nulas de três períodos (2011, 2023 e 2024) passam do tipo nulo para `date32`; é efeito do leitor atual, sem mudar valores. `sih-sp`, `sia-pa` e `siscolo-cc` ficam de fora por custo: reconverter o dataset inteiro leva de 2 h a 34 h para consertar poucos períodos. Nesses três, só os períodos publicados com o defeito são regravados, pela revisão por período (próximo item).
- `lake`: `REVISAO_POR_PERIODO` (em `datasus_fetcher.lake`) dá a revisão do conversor a períodos avulsos de um dataset, sem reabrir o dataset inteiro. O período marcado vale a maior entre a revisão do dataset e a marcada (`revisao_do_periodo`): o build seguinte, sem `--force`, regrava o que foi gravado com revisão menor (sem revisão vale 0), grava a revisão em cada UF do período e no rodapé do Parquet, e a rodada seguinte o pula; os demais períodos do dataset não mudam. O período marcado tem o próprio escritor do lake, na mesma pasta, e os escritores de um dataset abrem a conexão do DuckDB um de cada vez (duas abertas dobrariam a memória, e o `sih-sp` de 2009/09 tem 8 milhões de linhas). Sem marcas, o conversor faz o mesmo que antes. Entram 15 períodos publicados com a UF sem registros (todos com a coluna `_deleted` e, em `sih-sp` 2009/09, também com colunas em maiúsculas), nos três datasets que ficaram fora da revisão 2: `sih-sp` 2007/10 e 2009/09, `sia-pa` 2004/09 e 12 períodos de `siscolo-cc` (2007/03, 2007/05, 2007/06, 2008/01, 2008/03, 2008/04, 2008/11, 2014/08, 2014/12, 2015/01, 2015/02 e 2015/04). Regravar os 15 leva de 6 a 15 minutos, conforme a máquina, em vez de reconverter `siscolo-cc` (2,1 h), `sih-sp` (11 h) e `sia-pa` (34 h) por inteiro. O que muda nos dados: nos 15 períodos sai a coluna `_deleted`; em `sih-sp` 2009/09 as 36 colunas em maiúsculas passam a minúsculas e um valor de `sp_nf` deixa de ter o caractere de substituição `U+FFFD` (passa a `¿`). As linhas, os tipos e os demais valores ficam iguais.

## [0.25.2] - 2026-12-18

### Corrigido

- `reader`: `wrangle_datasus` devolvia o quadro sem registros como veio do cabeçalho do `.dbf`, com os nomes em maiúsculas (`UF_ZI`, `CO_SEQ`), a coluna `_deleted` e sem a limpeza de tipos. O DATASUS publica UFs sem registro dentro de períodos de várias UFs (SIH-RJ de 2009-09 no Acre; o `resp` do Amapá, Roraima e outras UFs de 2015 em diante), e o Parquet gravado dessa UF não tinha as colunas das outras (`UF_ZI` ao lado de `uf_zi`, mais o `_deleted`): o escritor do lake recusava o período inteiro, também depois de declarar a união dos tipos ("união dos tipos dos membros perde informação, o período não foi gravado"). O quadro vazio passa pela mesma limpeza do quadro com linhas (nomes em minúsculas, tipos de código, data, contagem e valor, `_deleted` descartada), então a UF vazia tem as colunas e os tipos das outras e o período é gravado. Afeta `read_dbf` (com `transform`) e `read_dbc` (com `clean`) sobre um arquivo sem registros. Quadro sem colunas continua sendo devolvido como veio. Ao regravar um período cujo Parquet anterior vem de um conversor mais antigo (nomes em maiúsculas, `_deleted`, sem revisão), a união dos tipos declarada no lake só considera o arquivo existente quando alguma linha dele é mantida (membro vigente ou fora desta rodada); se todos os membros são regravados, só valem os membros novos. Antes o arquivo antigo entrava na união e o Parquet saía com as colunas em maiúsculas (nulas), os dados em `<nome>_1`, `_deleted` mantida e datas como texto.

## [0.25.1] - 2026-12-15

### Corrigido

- `lake`: a revisão do conversor (`quantilica.converter_revision`) passa a ser por dataset, não mais uma constante global. `REVISAO_DO_CONVERSOR` (em `datasus_fetcher.lake`) dá a revisão 1 só aos datasets que a correção de acentos da 0.25.0 muda: `cnes-sr`, `cnes-st`, `sih-rd`, `sih-rj`, `sia-ab`, `sia-aq`, `sia-atd`, `sinasc-dn`, `sim-do-cid09`, `sim-do-cid10`, `sim-doinf-cid10`, `sim-dofet-cid10`, `sim-doext-cid10`, `resp` e todos os `sinan-*`. Os demais não declaram revisão e o build nunca os reabre por causa disso. Os writers dos datasets e os das bases auxiliares pedem sempre `if_converter_older`: um Parquet gravado antes da correção (sem revisão no rodapé, que vale 0) é reconvertido no `convert` seguinte, sem `--force` nem `QUANTILICA_IF_CONVERTER_OLDER`, e só os datasets listados; a rodada seguinte não reabre nada. Antes, a revisão 1 valia para todos os datasets, e só o `--if-converter-older` do build a aplicava. `CONVERTER_REVISION` deixa de existir.

## [0.25.0] - 2026-12-15

### Corrigido

- Pisos: `polars>=1.37.0` e `pyarrow>=18.0.0` (`>=22.0.0` no Python 3.14) no extra `analysis`, e `quantilica-cli>=0.35.0` no grupo `dev`. Com os pisos antigos a decodificação em fluxo e a escrita do Parquet temporário dependiam de recursos que as versões mínimas não tinham, e a suíte quebrava na resolução mínima.

### Adicionado

- `lake`: o conversor grava `converter_revision` (constante `CONVERTER_REVISION`, hoje 1) em cada Parquet, nos writers dos datasets e nos das bases auxiliares. Ela sobe quando a saída muda para o mesmo bruto; `quantilica lake build --if-converter-older` (ou `QUANTILICA_IF_CONVERTER_OLDER=1`) reconverte então só os membros gravados com revisão menor (tudo o que já está no lake vale 0). O piso de `quantilica-analytics` do extra `analysis` sobe para 0.18.0, que introduziu o parâmetro.

### Corrigido

- `reader`: o texto acentuado de um `.dbf` saía corrompido, sem aviso. O `fastdbf` decodifica o texto pelo byte 29 (página de código) do cabeçalho: com `0x00` ou `0x35` cada byte >= 0x80 virava `U+FFFD`, com `0x02` ou `0x25` virava cirílico (`0xE9` saía `щ`), e se lia `AVCB N� 824829` no lugar de `AVCB Nº 824829`; a checagem contra o dbfread olhava só as 50 primeiras linhas de cada pedaço, então o acento depois da linha 50 passava. O contrato mudou: o alvo é o texto português correto, não a paridade com o dbfread latin1. `read_dbf`, `read_dbc`, `iter_dbf_frames` e `iter_dbc_frames` aceitam `encoding="auto"`, que passa a ser o padrão: o texto sai na página de código do byte 29 (`DBF_CODEPAGES`), e `"latin1"` usa latin1 como página, sem olhar o byte 29 (nos dois, o valor que é UTF-8 válido, abaixo, fica UTF-8). Hoje a tabela tem uma entrada, medida no bruto: `0x02` (SIH-RD e SIH-RJ) é cp850, o texto é DOS (`INFORMA\x80AO` é `INFORMAÇAO`, `T\x82CNICA` é `TéCNICA`, `J\xa0` é `Já`); todos os outros valores (`0x00`, `0x25`, `0x35` e os cp1252 `0x03`, `0x57`, `0x58`, `0x59`) ficam em latin1, pois o texto legível dos arquivos cp1252 é idêntico nas duas páginas e os bytes 0x80-0x9F, que as separam, só trazem CNS e CPF pseudonimizados. O `fastdbf` lê sempre como cp1252, numa cópia com o byte 29 em `0x58` (o bruto não se altera), e o texto é convertido por tabela, a mesma conversão byte a byte do dbfread; o fallback para o dbfread e a checagem das 50 linhas leem na mesma página. O texto do pedaço inteiro é conferido contra caractere que o cp1252 não produz (se aparecer, o pedaço vai para o dbfread com aviso). Quem passa outro `encoding` continua lendo como antes.
- `reader`: texto em UTF-8 no meio do latin1. Parte do SINAN (byte 29 igual a `0x00`) traz valores em UTF-8 na mesma coluna que valores em latin1 ou cp850, e o `fastdbf` antigo, que lia esses arquivos como UTF-8 com perda, acertava o UTF-8 por acaso (`suicídio`) e estragava o resto; ler tudo como latin1 trocaria um erro pelo outro (`suicÃ­dio`). Agora, em qualquer byte 29, cada valor distinto de uma coluna com caractere fora do ASCII cujos bytes formam UTF-8 válido e cujos caracteres não ASCII estão todos em `UTF8_TEXT_CHARS` (as letras acentuadas do latin1, sem o × e o ÷, os ordinais `ª` e `º`, o grau, o parágrafo, `¿` e `¡`, `²` e `³` e o euro, o que se vê em texto em português) é lido como UTF-8; os outros ficam na página do byte 29. Também valem como UTF-8 os caracteres de DOS que não são letra (`UTF8_DOS_CHARS`: desenho de caixa, símbolos e letras gregas de cp437 e cp850), pois o SINAN traz texto de DOS regravado em UTF-8 (`HIPERTENS├O`, a `Ã` do latin1 vista como `├`), que o código antigo lia assim e a página do byte 29 estragaria. UTF-8 válido com outro caractere (`NǨO`, que é `NÇ¨O` de um texto DOS) e dupla codificação ficam como estão. Um latin1 genuíno só passa por UTF-8 se cada byte alto vier no padrão `Ã`/`Â` + símbolo ou controle, o que palavra em português não tem (`NÃO`, `AÇÃO`, `CORAÇÃO` terminam em ASCII ou em outra maiúscula); não houve nenhum caso nas ~60 mil células de texto legível medidas fora do SINAN com UTF-8. Uma regex exata no Polars escolhe os candidatos (bytes aleatórios de CNS pseudonimizado não casam) e o Python só decodifica os distintos que sobram: custo de até 0,1 s por pedaço de 32 MB. O dbfread, no fallback e na checagem das 50 linhas, usa o mesmo critério por um codec `dbf-auto-*`.
- `reader`: o `fastdbf` apara do fim de cada campo o espaço inseparável (o `0xA0` do cp1252), e em cp850 o `0xA0` é o `á` de `Já` e `Paraná`, que sumia. A cópia de leitura troca o `0xA0` por um byte que não ocorre no pedaço (reversível) e a conversão do texto o desfaz. Se todos os candidatos ocorrem no pedaço (bytes aleatórios), o pedaço vai para o dbfread, com aviso, em qualquer página: sem a troca, `N\xc3\xa0` sairia `NÃ` num pedaço e `Nà` noutro. Nos dados do DATASUS medidos nenhum pedaço caiu nesse caso.
- `reader`: some `_reread_as_latin1`, que a leitura única dispensa, e com ele `_null_like_dbfread`. As colunas de data ou numéricas sem nenhum valor dos pedaços que passavam pela releitura (CNS e CPF do SIA e do CNES-PF, bytes 0x80-0x9F nas 50 primeiras linhas) saíam com tipo `Null` e agora saem com o tipo do campo, como nos demais membros do mesmo dataset. O Parquet de um membro sem bytes >= 0x80 nos campos de texto não muda (sha256 igual a 34d6b3f); nos demais mudam os caracteres antes corrompidos (e, em alguns membros do SINAN, o tipo de colunas inteiramente em branco).

### Alterado

- `lake`: o membro de pedaços com tipos diferentes deixa de ser decodificado inteiro em memória quando a diferença é só `Null` contra tipado. Um pedaço lido pelo dbfread em que uma coluna não tem valor nenhum (`D` só de `********`, `N` em branco) sai com o tipo `Null`, e o mesmo campo num pedaço lido pelo `fastdbf` sai tipado; o fluxo (`stream_member_parquet`) tratava isso como divergência e refazia o membro inteiro com `decode_frame` (SINAN-DENG 2019 com o primeiro pedaço lido pelo dbfread: pico de 4,7 GB, contra 2,2 GB agora; SINAN-VIOL 2024: 3,1 contra 1,9 GB), de um modo que o pool, que cobrava o pico de um pedaço, subestimava. Agora o pedaço `Null` é convertido ao tipo do esquema; se é o primeiro pedaço que traz a coluna `Null`, o esquema usa o tipo que o cabeçalho do `.dbc`/`.dbf` dá ao campo (a linha toda nula passada por `wrangle_datasus`, de modo que as regras do dataset valem), e a coluna que chega ao fim sem nenhum valor volta a `Null`, como no caminho em memória (onde `pl.concat(..., how="diagonal_relaxed")` só tipa a coluna se algum pedaço a tipar). O Parquet é o mesmo, byte a byte, do caminho em memória (conferido por sha256 em SINAN-VIOL, SINAN-IEXO preliminar, SINAN-DENG e SIM-DO, lendo pedaços escolhidos pelo dbfread, e no SINAN-IEXO com todos os pedaços pelo dbfread, em que as colunas em branco do arquivo inteiro seguem `Null`).
- `lake`: só a divergência real (tipos concretos diferentes entre pedaços) segue para o caminho em memória, e agora o pool a cobra: o processo-filho pára ao ver a divergência, devolve o membro à fila com o custo do quadro inteiro (`Job.in_memory`: `BASE_BYTES + max(9 x .dbf, 35 bytes x células)`, medido em seis membros de 1,1 a 4,4 GB) e o refaz quando couber, sozinho se passar do teto. Antes o custo continuava o do pedaço (1,2 a 2,4 GB) para um membro que chegava a 8-16 GB.
- `lake`: o período que o escritor recusa por esquema (colunas ou tipos diferentes entre os membros) não decodifica mais cada membro inteiro em memória para o `LakeWriter.write_member`, que coleta o quadro (SIA-PA SP-A e SINAN-DENG 2024, de 8 a 16 GB, e o `write_member` ainda o convertia em Arrow). O conversor decodifica de novo os membros pelo fluxo, para Parquet temporário em disco (em paralelo, com o pool), calcula pelos rodapés a união dos tipos que o DuckDB dá a `UNION ALL BY NAME` (o arquivo do período, se houver, e depois cada membro, na ordem em que o `write_member` os juntava) e a declara em `schema=` numa segunda chamada de `write_group`, que lê os arquivos temporários e grava o período uma vez, sem coletar nada. Medido em dois membros de 400 MB de `.dbf` do SIA-PA, com a recusa forçada: de 6,2 GB para 4,3 GB de pico (os 4,1 GB do próprio `write_group` sem recusa nenhuma, que ordena e grava com o DuckDB) e de 172 para 85 s, com o mesmo conteúdo no lake; o pico deixa de crescer com o membro. `ConvertResult.fallbacks` segue contando esses períodos. Um período que o escritor recusa também com o esquema declarado (a união perde informação, ou outro erro) é erro do período, sem tentar de novo; antes o caminho antigo o gravava, e a `schema` do `write_group` confere cada conversão por ida e volta.
- `lake`: o membro que só cabe em memória, quando volta à fila e o pool está vazio, espera a folga de memória (cgroup e `MemAvailable`) cobrir o menor entre o pico estimado dele e o teto, por até 30 min (`IN_MEMORY_WAIT_SECONDS`); passado o prazo roda mesmo assim, com aviso no log. Os outros membros não esperam por ele. O processo-filho que recebe esse pedido vai direto ao `decode_frame`, sem ler o membro mais uma vez pelo fluxo; o fallback por esquema não decodifica de novo os membros que já falharam e saíram do período.
- `lake`: o período recusado também com a união declarada porque a união perde informação (por exemplo `DECIMAL(38,3)` junto de `DECIMAL(38,1)`, que o DuckDB une em `DECIMAL(38,1)`) é relatado como erro do período que diz isso, com a conversão que perde e as colunas e os tipos que os membros trazem (`peso: DECIMAL(38,3) x DECIMAL(38,1)`).

## [0.24.0] - 2026-12-13

### Adicionado

- `lake`: `convert` decodifica em paralelo os brutos de um período (um `.dbc`/`.dbf` por UF), que antes entravam um de cada vez. A concorrência vem de `DATASUS_DECODE_WORKERS` (padrão: metade dos núcleos, no máximo 4; `1` mantém o comportamento serial). A decodificação roda em processos-filho, não em threads, porque a leitura do DBF pelo `fastdbf` segura o GIL; cada processo grava o mesmo Parquet temporário que o caminho serial gravava, e o escritor do lake recebe os membros na mesma ordem. O resultado gravado é o mesmo.
- `lake`: a soma das estimativas de pico de memória dos membros em andamento tem teto: `DATASUS_DECODE_MEMORY_MB` ou, sem ele, o pico estimado do maior membro do período mais 1,5 GB (o pico de um membro é de cerca de 4,5 vezes o tamanho do `.dbf`, que o cabeçalho do `.dbc` informa). Um membro maior que o teto roda sozinho. Períodos pequenos (menos de 64 MB de `.dbf` no total) continuam sendo decodificados no próprio processo, sem subir processos-filho.
- `lake`: o processo-filho que decodificou um membro grande (pico estimado acima de 1 GB) sai ao terminar e outro nasce no lugar: um processo guarda a memória que o alocador não devolveu (cerca de 38% do pico, medido) e, sem a reciclagem, vários filhos ociosos somariam esse resíduo. O pedido só conta como concluído, para o orçamento de memória, depois de o processo antigo sair. Os filhos usam 2 threads do Polars (`POLARS_MAX_THREADS`, se não definido) e herdam `TMPDIR`.
- `lake`: antes de juntar mais um membro aos que já decodificam, o pool lê a folga de memória real (o menor entre o limite do cgroup, sem o cache de arquivos, e `MemAvailable`, em que os outros processos de conversão também gastam) e só admite o membro se ela cobrir o pico estimado dele, uma margem (`DATASUS_DECODE_MARGIN_MB`, padrão 3072; negativo desliga) e metade do que os membros em andamento ainda vão crescer; senão espera e lê de novo. O primeiro membro entra sempre, de modo que com a folga baixa a decodificação cai para um processo.
- `lake`: se um processo-filho morrer, ou responder algo que não seja o protocolo, (por exemplo, morto por falta de memória), os membros que ele não decodificou são decodificados no processo principal, como antes; o erro de um membro continua isolado e relatado com a mesma mensagem do caminho serial.

### Corrigido

- `lake`: a decodificação de um membro não guarda mais o arquivo inteiro na memória. O Parquet temporário é gravado em fluxo (um pedaço de 32 MB de `.dbf` por vez, `sink_parquet`), com os mesmos bytes de antes (conferido por sha256 em membros de SIA-PA, SIH-RD, CNES-PF, SINAN e outros). O pico antes era de cerca de 20 bytes por célula (registros x campos) do arquivo todo: 8 GB para 1,9 GB de `.dbf` do SIA-PA e 16 GB para o SINAN-DENG 2024 (6,6 milhões de registros por 122 campos), que matou uma conversão por falta de memória; agora é de 1,2 GB e 2,3 GB, e não cresce com o tamanho do arquivo. Se os pedaços de um membro não tiverem todos os mesmos tipos (a união só se conhece depois de ler todos) ou o membro não tiver registros, vale o caminho em memória de antes.
- `lake`: o pool estima o pico de cada membro pelas células do maior pedaço lido de uma vez (`BASE + 170 bytes x células`), e não por 4,5 vezes o tamanho do `.dbf`, que superestimava os arquivos longos (9 GB para um que pica em 1,2 GB) e subestimava os de muitas colunas curtas.
- `reader`: o texto com bytes 0x80-0x9F (CNS e CPF pseudonimizados do SIA e do CNES-PF) fazia a checagem contra o dbfread divergir (cp1252 do fastdbf contra latin1) e mandava cada pedaço inteiro para o dbfread, cerca de 30 vezes mais lento. Agora o pedaço é relido pelo fastdbf em cp1252 e convertido para o latin1 do dbfread, e a checagem roda de novo; se ainda divergir, vale o dbfread. O resultado é o mesmo (CNES-PF de 2026-10: 470 s para 260 s no total, 174 s para 63 s em SP).

### Alterado

- `reader`: `read_dbf` junta os pedaços sem copiar o resultado (`rechunk=False`) e compacta cada pedaço; o pico de quem usa o quadro inteiro cai cerca de 20%. `iter_dbf_frames` e `iter_dbc_frames` entregam os pedaços um a um.
- `reader`: a checagem estrita do `wrangle_datasus` limpa só as colunas convertidas, e as sentinelas nulas saem com `replace`, cerca de 2x mais rápido que `when/is_in`, com o mesmo resultado.
- `lake`: os processos-filho de decodificação limitam o rayon do `fastdbf` a 2 threads (`RAYON_NUM_THREADS`, se não definido): com todos os núcleos, um membro de 840 MB de `.dbf` gastava 40 s de CPU para 20 s de relógio, contra 28 s de CPU para 25 s com uma thread.

## [0.23.1] - 2026-12-12

### Corrigido

- `lake`: `convert` varre a pasta do bruto em tempo linear. A seleção dos brutos vigentes buscava cada arquivo numa lista (`p not in tabular`), O(n²) em pastas com centenas de milhares de arquivos: cada chamada gastava de 50 a 80 minutos antes de converter qualquer coisa, mesmo para uma tabela de poucos KB, e uma reconstrução completa (uma chamada por dataset) levava dias. Agora a chamada de uma tabela pequena leva cerca de 10 s.

## [0.23.0] - 2026-12-09

### Alterado

- `lake`: `converter.datasets()` passa a declarar as 22 tabelas da base territorial que o conversor já gravava (`base-territorial-tb-uf`, `base-territorial-tb-municip`, `base-territorial-rl-municip-regsaud` e as demais, a lista fixa `lake_bases.TERRITORIAL_TABLES`), no lugar de `base-territorial`, que nunca foi gravado com esse nome, e deixa de declarar `base-territorial-mapas`, que só existe no bruto. A coleta não muda: `base-territorial` e `base-territorial-mapas` continuam em `meta.datasets` e são baixados para as mesmas pastas, e `sync` e `check` os listam como antes.
- `lake`: `convert --dataset <tabela>` (por exemplo `base-territorial-tb-uf`) escolhe o ZIP mais recente da base territorial e grava só a tabela pedida; antes só o id da pasta do bruto (`base-territorial`) selecionava o ZIP. `--dataset base-territorial` e a conversão sem filtro seguem gravando as 22 tabelas. O pulo de "já em dia" vale para as tabelas pedidas.
- `lake`: uma tabela do ZIP da base territorial fora da lista de 22 passa a ser erro de conversão (variante não prevista), e nenhuma tabela do ZIP é gravada naquela rodada, em vez de virar um dataset novo sem página.

### Adicionado

- Uma página por tabela da base territorial (22 páginas `base-territorial-<tabela>`, todas `convertido`, com `colecao: base-territorial`), e a seção "Base territorial" no `docs/README.md` no lugar da página única de `base-territorial`, que sai. A página de `base-territorial-mapas` segue `so-bruto`, e o teste de documentação a declara à parte.
- As páginas registram, com evidência do ZIP de 2026-06, o que o dado tem de inesperado: em `tb_uf` três colunas levam nomes que não correspondem ao conteúdo, em `tb_municip` `co_tipo` repete `co_status` e `macrorregi` é a macrorregião de saúde, os vínculos `rl_municip_micibge` e `rl_municip_regmetr` citam códigos que a tabela de domínio não tem, e os acentos de alguns nomes (`tb_regsaud`, `tb_macsaud`, `tb_micibge`, `tb_mis`) chegam trocados porque o DBF não declara a página de códigos.

## [Unreleased]

## [0.26.0] - 2026-12-22

### Adicionado

- Teste do catálogo (`meta.datasets`, `SYSTEM_DATASETS`, `get_system_datasets` e `expand_systems`), sem rede.

## [0.22.2] - 2026-12-01

### Alterado

- `lake`: a conversão abre uma só conexão DuckDB por dataset (`LakeWriter.session()`, do `quantilica-analytics` 0.16.0) para todos os períodos dele, em vez de uma conexão por período; as bases auxiliares (população, conversão e base territorial) também dividem uma conexão por dataset. O resultado gravado é o mesmo. A sessão de cada dataset se fecha antes de o próximo começar. O mínimo do `quantilica-analytics` passa a 0.16.0.

## [0.22.1] - 2026-11-28

### Corrigido

- Manifesto lateral como prova de "já baixado": quando os arquivos baixados são enviados para um acervo remoto e a cópia local é apagada, sobra só `<arquivo>.manifest.json`, e o `sync` completo tratava todas as entradas como pendentes (e o core, ao reter só o sidecar, faria uma conexão por arquivo para conferir `SIZE` e `MDTM`). Com o arquivo de dados ausente, o fetcher passa a aceitar o manifesto como prova, comparando-o com o que a listagem do FTP já trouxe, sem conexão extra: manifesto legível, com SHA-256 e `size_bytes` iguais ao tamanho listado, `url` apontando para o mesmo arquivo remoto e, se o manifesto registra `metadata.remote_datetime`, data remota não mais nova que a registrada (o `LIST` do FTP dá a hora local do servidor e o `MDTM`, UTC: só se comparam duas horas sem fuso vindas do `LIST`; valor com fuso, de outra origem, não é comparável e baixa). Na dúvida (manifesto ilegível ou sem campo, tamanho diferente, `url` de outro arquivo, data mais nova, tamanho listado zero), baixa. Nova função `storage.sidecar_proves_download`; `is_cached_download` a usa quando o arquivo não está no disco (aceita `remote_datetime` e `remote_path`, opcionais). Vale para `download_data`, para a documentação e as tabelas auxiliares e para o `sync` do plugin (direto e `--from-plan`, exceto com `--force`), que retira da fila as entradas provadas antes de chamar o host e registra quantas foram, em vez de uma conexão por arquivo. Arquivo presente segue a regra de antes.
- A data remota do arquivo está no nome gravado (`<nome>@AAAAMMDD.<ext>`, a data da listagem na época do download). Se a data do arquivo no servidor muda, o caminho de destino muda, o manifesto do caminho novo não existe e o arquivo é baixado de qualquer forma. A data tem granularidade de dia, como para o arquivo presente: edição no mesmo dia com o mesmo tamanho não é vista.
- Brecha do mesmo dia: o `@AAAAMMDD` do nome só tem o dia, então o manifesto também não vale quando a hora da listagem é posterior ao `fetched_at` do manifesto (UTC) levado para a hora local do servidor (UTC-3, constante `storage.SERVER_UTC_OFFSET`): o arquivo mudou depois do download. `fetched_at` ausente, ilegível ou sem fuso é dúvida e baixa.
- `sync --from-plan` sem `--force`: o item `download` cujo motivo vem do reclassificador do banco (`reason` começando com `pg-`) segue para o download mesmo com manifesto que confere, para a execução manual não passar por cima da decisão do banco.
- `check`: a entrada sem o arquivo local mas com manifesto que confere vira `skip-up-to-date` com motivo `manifest-fresh` (o do próprio host para este caso) e `local_exists` verdadeiro, em vez de `download`/`not-present`. O `sync --from-plan` também descarta o item `download` de um plano antigo cujo manifesto passou a conferir.

## [0.22.0] - 2026-11-28

### Corrigido

- `list_files`: um diretório do FTP que o servidor recusa (`550`: renomeado, movido ou removido) deixa de virar lista vazia. Passa a levantar `fetcher.ListingError` (subclasse de `FetchError`, com `directory`, `dataset` e `reason`), registrada em ERROR com o dataset e o diretório. Um diretório que existe e está vazio continua listando `[]`. Como é exceção, a falha não entra mais no `lru_cache`: a próxima chamada consulta o servidor de novo. Vale também para a documentação e as tabelas auxiliares.
- `sync`: o dataset cuja descoberta falhou entra nos erros do resumo ("N erro(s)") e define o código de saída (3 se algo foi baixado, 1 se nada), em vez de terminar em "Concluído 0/0" com saída 0. Os demais datasets seguem normalmente. Com `--dry-run`, a falha de descoberta sai com 1.
- `check`: a falha de listagem de um dataset não derruba mais o comando (que, sem plano, faria a coleta cair num `sync` completo). O `check` registra o erro (ERROR), grava o plano dos demais datasets e sai 0; o dataset que falhou entra no plano como item `skip-unavailable` com motivo `listing-error` (a reclassificação por banco mantém esses itens) e `sync --from-plan` o conta nos erros do resumo (saída 3 ou 1). A tolerância vale só dentro do `check`: `list` e o `sync` direto continuam falhando, e `datasus list` mostra a mensagem e sai 1 em vez de um traceback.
- `check`: o mesmo vale para as demais falhas de descoberta de um dataset: `FetchError` (como `500`, `501`, `530`), erros transitórios do FTP já esgotados (EOF, tempo esgotado, conexão perdida) e a conexão que não abre. Cada uma vira item `skip-unavailable`/`listing-error`, com a classe do erro e a mensagem na entrada (e `sync --from-plan` mostra a classe). Se a conexão não abre, todos os datasets viram itens de erro (a conexão que falhou não é repetida por dataset): o `check` sai 0 com o plano e o `sync --from-plan` sai 1, sem baixar nada.
- Só a resposta `550` do FTP é falha de descoberta (`ListingError`); `530`, `500` e `501` levantam `FetchError`, como erro de sessão, sem se passar por diretório ausente.
- Falha de listagem de documentação ou tabelas auxiliares que não foram pedidas (`sync` sem `--docs`/`--aux`) vira WARNING e os dados do dataset seguem; quando pedidas (ou no `check`, cujo plano as inclui), é erro do dataset.
- Snapshot de metadados: um arquivo recente com lista vazia deixa de valer como verdade (o coletor pode ter falhado ao listar o dataset); registra um aviso e cai na listagem do FTP.

## [0.21.0] - 2026-11-25

### Alterado

- `lake`: o Parquet de um período (todas as UFs de um mês, `<dataset>_<AAAAMM>.parquet`) passa a ser escrito numa única passada, um bruto por vez, em vez de montar o período em memória. Antes, cada DBC era decodificado, copiado para o DuckDB por Arrow e o arquivo acumulado do mês era lido, ordenado e reescrito a cada UF (31 vezes no `sia-pa`). Agora cada bruto é decodificado, gravado num Parquet temporário e solto antes do próximo, e `LakeWriter.write_group` funde os temporários uma vez, com spill em disco, ordenando por UF e `_origem` como antes. O layout do lake não muda (mesmas partições `ano=/mes=`, mesmo nome de arquivo, mesmas colunas e tipos, mesma contagem de linhas e mesmos blocos por UF; o rodapé guarda os mesmos membros). Medido no `sia-pa` de 2024-01 (31 DBC, 52,8 milhões de linhas por 62 colunas), com teto de 14 GB de memória: 20 min 43 s, pico de RSS de 9,7 GB; o método anterior passou de 17 GB de memória anônima e não terminou em 26 min.
- Só o que mudou de arquivo é decodificado, como antes: o período em dia é pulado e um membro novo não reabre os que já estão no arquivo. Os membros que já estão no Parquet e não estão mais no bruto continuam nele (`prune=False`).
- Duas versões do mesmo bruto na pasta (`X@20260906.dbc` e `X@20261016.dbc`) valem uma só: a mais nova é convertida e a antiga nem é decodificada (`quantilica.core.lake.select_current`, antes de agrupar). Sem isso as duas viravam o mesmo membro e o período inteiro dava erro.
- `lake`: as bases auxiliares em ZIP também valem pela versão vigente. A população do IBGE e a conversão do TabWin (`X@20261001.zip` ao lado de `X@20261015.zip`) convertem só a mais nova de cada arquivo (`select_current`); a antiga nem é aberta, em vez de virar o mesmo membro duas vezes. A base territorial segue valendo pelo ZIP de carimbo mais recente (o nome muda a cada edição), agora comparando também a hora do carimbo. O `inventory()` marca como `superado` as versões anteriores de DBC/DBF e dos ZIPs de população e de conversão (antes só as da base territorial).
- As versões superadas (DBC/DBF anteriores, ZIPs de população e conversão anteriores, edições antigas da base territorial) contam em `skipped` do `convert`, como nos outros fetchers; só as dos datasets pedidos (`datasets=`).
- Os Parquets temporários dos brutos ficam no diretório de trabalho do lake (`QUANTILICA_LAKE_SCRATCH`, ou o temporário do sistema se não houver) e cada um é apagado assim que o escritor o copia. Cada bruto é decodificado uma vez: os ilegíveis são separados antes de o escritor começar, em vez de reiniciar o período.
- `ConvertResult.fallbacks` conta os períodos regravados membro a membro (ver abaixo).

### Corrigido

- `lake`: um bruto ilegível (DBC corrompido) é relatado em `errors` e deixado de fora; os outros arquivos do período são gravados, sem perder as linhas que o Parquet já tinha. Um período que o escritor recusa por esquema (colunas ou tipos diferentes entre as UFs) é regravado membro a membro, pelo caminho antigo, com aviso no log e contado em `fallbacks`. Qualquer outra recusa (linhas que não fecham, arquivo que não é o do período) é erro do período, sem regravar.

## [0.20.1] - 2026-11-19

### Alterado

- Piso de `quantilica-analytics` do extra `analysis` sobe para 0.15.0 (`origin_outputs`, `LakeWriter.origin_outputs`).
- CI e infraestrutura alinhados ao template (fetcher-template v0.2.1).

### Corrigido

- `lake` (`base-territorial`): o build sem mudança não abre mais o ZIP mais recente. As tabelas só são conhecidas com o ZIP aberto, então cada Parquet passa a declarar (`origin_outputs`) a lista de todas as tabelas do ZIP e a decisão vem dos rodapés do lake: o ZIP está em dia quando todas as tabelas declaradas existem com o sha256 atual (do sidecar, sem ler o arquivo). Uma conversão interrompida ou com falha numa tabela deixa o ZIP "não em dia" e ele é reaberto na rodada seguinte, como antes. Lake gravado sem a declaração reconverte uma vez e depois pula. As contagens (um `skipped` por tabela), `force`, o ZIP novo e o ZIP alterado seguem como antes.

## [0.20.0] - 2026-11-16
### Adicionado
- Documentação dos dados conforme a norma: `docs/README.md` (página da fonte), uma página por dataset em `docs/datasets/<id>.md` (113 datasets, cabeçalho verificado, dicionário de todas as variáveis, ficha técnica gerada) e o esquema de referência do lake em `docs/datasets/<id>.schema.json` (gerado por conversão local de amostras). O índice geral antigo (`docs/datasets/README.md`) sai e seu conteúdo passa para `docs/README.md`.
- Testes: identidade do registro conferida; `tests/test_docs.py` verifica a documentação dos dados (`quantilica-core[docs]` no grupo `dev`).

### Corrigido
- CI: o pyproject declara o PyPI antes do índice Quantilica (`[[tool.uv.index]]`), e o workflow perde `--index` e `--index-strategy`. Com a estratégia padrão `first-index`, o `uv sync` só consulta o índice para o que não está no PyPI (`quantilica-analytics`) e deixa de receber o 503 intermitente que o GitHub Pages devolve a caminhos inexistentes.

## [0.19.0] - 2026-11-14

### Alterado
- `FetcherInfo.licenca` passa a declarar a licença da fonte: Sem licença declarada; dados públicos pela Lei 12.527/2011 (LAI) e Decreto 8.777/2016.

## [0.18.0] - 2026-11-11

### Adicionado
- O fetcher declara os fatos da fonte (`FetcherInfo`: id canônico, apelidos, órgão, licença, página e cadência) para o registro de fetchers da Quantilica.

### Alterado
- Requer `quantilica-core>=0.19.0` (e `quantilica-cli>=0.17.0` como host).

### Corrigido
- `sync` não sai mais com código 0 quando algum arquivo falha, e passa a listar os erros ("N erro(s)") e o resumo "Concluído: X/Y arquivo(s) baixado(s)". Sai com `3` se parte dos arquivos baixou e parte falhou, com `1` se nada baixou e com `0` sem erros, o mesmo contrato do `sync` dos demais fetchers. Com `--convert`, a conversão roda com o que baixou antes de sair com o código.

## [0.17.4] - 2026-11-04

### Corrigido
- Sem o extra `analysis`, o comando `convert` termina com código 1 e a instrução de instalação (`quantilica install datasus --extra analysis`), sem traceback.

## [0.17.3] - 2026-11-04

### Corrigido
- Política de frescor volta a F1 (`HEAD_OR_MANIFEST`): `REMOTE_ONLY` (F3, para fontes sem validadores) causava re-download diário de fontes com Last-Modified/ETag, porque descartava o Last-Modified e o nome do arquivo caía em `@hoje`.

### Alterado
- Exige `quantilica-core>=0.16.0`.

## [0.17.2] - 2026-10-30

### Adicionado
- O conversor do lake passa a expor `inventory(input_dir)`: para cada arquivo bruto,
  o dataset que o recebe ou o motivo de ficar de fora (`nao_tabular` para mapas,
  conversões e documentação; `superado` para os ZIPs antigos da base territorial).
  Usa o mesmo roteamento de `convert` e só olha os nomes dos arquivos.

## [0.17.0] - 2026-10-30

### Alterado
- Exige `quantilica-core>=0.14.1` (chave dos DBCs sem a data de publicação).
- O lake guarda um Parquet por período em vez de um por arquivo bruto: as UFs de um
  mês (ou ano) dividem `<dataset>_<período>.parquet`, com a UF na coluna `uf` (as linhas
  são ordenadas por ela) e o bruto de cada linha em `_origem`. `uf` deixa de ser
  partição (`ano=`/`mes=` continuam). Consultas que filtram por `uf` não mudam; o número
  de arquivos cai de dezenas de vezes e a leitura fica de 3 a 36 vezes mais rápida.
- Extra `analysis` exige `quantilica-analytics>=0.7.0`.

## [0.16.0] - 2026-10-29

### Adicionado
- O conversor do lake passa a cobrir as bases auxiliares distribuídas em ZIP: população
  do IBGE (`base-populacional-ibge-pop`, `-pops`, `-popt`, por `uf`/`ano`), as tabelas
  de referência da base territorial (cada uma como `base-territorial-<tabela>`, do ZIP
  mais recente) e os arquivos de conversão do TabWin (`base-territorial-conversao`, uma
  linha por código, por `uf`). Os mapas (`.MAP`) não são tabelas e ficam fora.

### Alterado
- `convert` pula o arquivo já presente no lake com o mesmo `sha256` antes de decodificar
  o DBC; uma nova passada sobre o mesmo bruto deixa de decodificar tudo de novo.
- Extra `analysis` exige `quantilica-analytics>=0.6.0`.

### Corrigido
- Mais desvios de formato dos DBCs deixam de rejeitar o arquivo: `DT_NASC` em
  `DD/MM/AAAA` (SIA-PO) vira `Date`; datas digitadas com barras e cortadas no campo `D`
  (SINAN de 2007-2008, como `03/03/20`), datas com ano negativo (`-0010101`) ou zero
  (`DT_DIGITA` = 0), inteiros sem nenhum dígito (`ANO` = `EA` ou
  `..` no SINAN-DENG) e campos numéricos só com letras (`AGENTE_ET1` do SINAN-SDTA)
  viram nulos; números com aspas, `$` ou espaço não separável antes (`"14.35`,
  `$ 2.55`, SIA-PA de 2000) são lidos sem eles.
- Colunas do SINAN com o nome de uma partição do lake deixam de ser descartadas na
  conversão: `UF` (UF onde o paciente foi hospitalizado, em dengue, chikungunya, febre
  tifoide e raiva) passa a `uf_hospital`, e `ANO` da dengue de 2000-2006 (ano da dengue
  anterior) passa a `ano_dengue_anterior`, com o ano de 2 dígitos (`01`, `99`) lido
  como 2001 e 1999. Valores fora de 1981 (reintrodução da dengue no Brasil) até o ano da
  notificação (`NU_ANO`) são erros de digitação e viram nulo.
- Datas do SINAN-SDTA de 2016 gravadas como número de série do Excel (`42664`) viram a
  data correspondente.
- A base populacional de 2025 (`base-populacional-ibge-popt`), cujo ZIP traz o `.dbc` em
  vez do `.dbf`, é convertida.
- Datas em formatos além de `AAAAMMDD` viram `Date` em vez de rejeitar o arquivo:
  competência `AAAAMM` (SIA-PS, SIA-SAD, SISPRENATAL) como o dia 1º do mês, `AAMMDD`
  do SIH antigo com século 19xx e `DDMMAAAA` no RESP. O conversor do lake passa o
  dataset ao leitor, que antes aplicava as regras genéricas.
- Campos `D` só com `*`, espaço ou zero (SINAN, `********`) viram nulo; antes o arquivo
  inteiro falhava com `invalid date`.
- Valor numérico que cabe no campo mas não na precisão declarada (`PESO` do SINAN-SRC,
  "3415.0" num `N(6,3)`) passa a `Decimal(38, escala)` em vez de falhar.
- `read_dbf` lê arquivos cujo cabeçalho traz `0x00` no lugar do terminador `0x0D` dos
  campos (CNES-ST desde 2019-12), que antes falhavam com `index out of range`.
- `read_dbf` devolve zero linhas com as colunas e os tipos do cabeçalho quando o arquivo
  não tem registros (o DATASUS publica meses vazios); antes vinha um DataFrame sem
  colunas, e a conversão para o lake falhava com "No payload columns".

## [0.15.0] - 2026-10-27

### Adicionado
- Módulo `datasus_fetcher.lake` e entry point `quantilica.lake`: conversão direta de microdados DATASUS (.dbc/.dbf) para o lake Parquet particionado no formato Hive (`uf=/ano=/mes=` para subsistemas mensais, `uf=/ano=` para anuais).
- Comandos CLI `convert` e `pipeline` integrados via SDK do `FetcherApp`, com suporte padronizado a `--lake`, `--dataset` e `--force`.
- Dependência de base `quantilica-core` atualizada para `>=0.13.0`.
- Extra `analysis`: `quantilica-analytics>=0.5.0`, primeira versão com o escritor do lake.

## [0.14.1] - 2026-10-20

### Corrigido
- **Datas do SINAN rejeitadas pela conversão estrita.** Os campos de data do
  SINAN (`DT_SIN_PRI`, `DT_OBITO`, `DT_INVEST`, `DT_DIGITA`...) são do tipo
  `D` no .dbf e o leitor já os entrega como `pl.Date`; `wrangle_datasus` os
  passava para texto (`"2024-03-02"`) e tentava ler `AAAAMMDD`, o que na
  0.14.0 levantava "Valores fora do formato esperado" em `read_dbf`/`read_dbc`
  + `wrangle_datasus` de qualquer arquivo do SINAN (ex. `DENGBR24`). Colunas
  de `DATE_COLUMNS` que já chegam como data são mantidas e as `Datetime` são
  truncadas para data; texto continua lido como `AAAAMMDD` estrito, e valores
  inválidos continuam levantando `ValueError`. SIM, SINASC e SIH não têm
  campos `D` (datas em texto) e não mudam.

### Adicionado
- `tests/test_sinan_dates.py` com fixtures reais do SINAN:
  `tests/fixtures/dbf/DENGBR24_head.dbf` (recorte com o cabeçalho original) e
  `tests/fixtures/BOTUBR22.dbc` (arquivo completo do FTP, 38 registros).

## [0.14.0] - 2026-10-20

### Corrigido
- **Leitura corrompida pelo fastdbf.** Os .dbf do DATASUS trazem zerado o
  deslocamento de cada campo no cabeçalho (bytes 12-15 do descritor), e o
  fastdbf lia todos os campos a partir do início do registro: no SIH,
  `DT_INTER=' 1200002'` e `VAL_TOT` de 1,2 trilhão; no SIM, `SEXO` vazio. O
  SIA-PA só saía certo porque o lixo fazia o fastdbf falhar e cair no
  dbfread. O cabeçalho agora é corrigido (soma dos tamanhos a partir do byte
  de deleção) na cópia lida pelo fastdbf; o arquivo de origem não é alterado.
  Um cabeçalho cujos campos não somam o tamanho do registro levanta
  `ValueError`. Com os deslocamentos certos, o fastdbf coincide com o dbfread
  em todas as colunas da fixture e não cai mais no fallback nesses arquivos.
- Checagem de sanidade em cada pedaço lido pelo `fastdbf`: as primeiras
  `DBF_SANITY_ROWS` (50) linhas são comparadas com o `dbfread`; se divergirem,
  o pedaço é relido com o `dbfread` e um aviso (`logging.WARNING`) é
  registrado. Um defeito parecido no futuro não volta a corromper os dados em
  silêncio.
- Parquets e DataFrames gerados com versões anteriores a partir de
  `.dbc`/`.dbf` do DATASUS devem ser regenerados.
- **Conversões estritas em `wrangle_datasus`.** Data `AAAAMMDD`, valor
  monetário em texto ou contagem que não é sentinela e não converte levanta
  `ValueError` com a coluna e exemplos; antes virava nulo sem aviso.
- **Códigos categóricos como texto.** `SEXO`, `RACA_COR`/`RACACOR`, `MORTE`,
  `OBITO`, `PARTO`, `GRAVIDEZ`, `GESTACAO`, `ESTCIV`, `ESC`, `ESCOL` saem de
  `INTEGER_COLUMNS` para `CODE_COLUMNS`: como inteiro, "01" virava 1 e, com o
  cast tolerante, códigos com letra (SEXO "M"/"F" do SINAN) viravam nulo.
  `IDADE` fica no tipo de origem: texto codificado no SIM ("487" = 87 anos),
  número no SIH. `QTDFILVIVO` e `QTDFILMORT` (SIM, SINASC) saem de
  `INTEGER_COLUMNS` e ficam texto: "99" é "ignorado", não 99 filhos, e há
  valores não numéricos na origem ("XX" no SIM 1996 GO, "9." no SIM 2002 SP).
- `parse_filename_metadata` reconhece os nomes gravados pelo próprio fetcher
  (`sih-rd_202201-ac@20230206.dbc`, `sim-do-cid10_2022-ac_20231221.dbc`) e
  devolve `dataset`, `ano`, `mes` e `uf`; antes devolvia `{}`, e `uf`/`ano`/`mes`
  não eram injetados na conversão.

### Alterado
- **Incompatível:** campos numéricos do .dbf com casas decimais (`VAL_*` do
  SIH, `PA_VAL*` do SIA) saem como `Decimal(tamanho, decimais)` exatos, em vez
  de `Float64`; a conversão passa pelo texto mais curto do float, que é o
  valor escrito no arquivo.
- As datas do SIM (`DTOBITO`, `DTNASC`...; `DDMMAAAA`) continuam texto, agora
  documentado: de 1996 a 2005 centenas de valores por ano são parciais (só o
  ano ou mês e ano) e alguns não são datas.


### Adicionado
- `tests/test_dbf_displacement.py` e `tests/fixtures/dbf/*_head.dbf`: os 25
  primeiros registros de arquivos reais (SIM, SINASC, SIH-RD e SINAN) com o
  cabeçalho original, comparados com o `dbfread` com e sem leitura em pedaços.
  Esses testes falham com o leitor anterior.

## [0.13.0] - 2026-10-20

### Adicionado
- Listagem `metadata-first` no plugin via snapshot JSON do `datasus-metadata` com fallback automático ao `LIST` FTP quando indisponível ou expirado (`DATASUS_METADATA_DIR` e `DATASUS_METADATA_MAX_AGE_HOURS`).
- Injeção de metadados canônicos de proveniência (`quantilica.*`) no esquema Parquet em `write_parquet`.
- Documentação canônica completa dos 113 datasets do DATASUS e índice geral.

### Alterado
- Dependências atualizadas: `quantilica-core>=0.12.0` e `quantilica-analytics>=0.4.0`.

### Corrigido
- Testes unitários do snapshot desacoplados do `typer` para execução em ambientes mínimos sem extra `cli`.
- Normalização de caminhos de arquivos para suporte multiplataforma (Windows/POSIX).

## [0.12.1] - 2026-10-14

### Alterado
- A extensão Rust (`_datasus_dbc`) passa a ser compilada como `abi3-py312`: um único wheel por plataforma serve do Python 3.12 em diante, em vez de um wheel por versão do Python. Saída conferida byte a byte contra a extensão anterior (`DOAC1996.dbc`, 662.109 bytes, mesmo `sha256`) em Python 3.12 e 3.13.
- `publish.yml` deixa de rodar `uv build` num só runner e passa a chamar o workflow reutilizável `wheels.yml`: wheels `manylinux2014` para Linux x86_64 e aarch64, macOS x86_64 e arm64 e Windows x64, mais o sdist. O Release só é criado, e o `quantilica-index` só é avisado, depois de todos os jobs passarem. Antes, o único wheel era `cp312-cp312-linux_x86_64` (sem tag `manylinux`), e qualquer outra combinação compilava o sdist.
- `pyproject.toml`: o classificador `Operating System :: OS Independent` dá lugar a Linux, macOS e Windows; acrescentado `Implementation :: CPython` (o `abi3` é só CPython).
- `Cargo.toml`: versão alinhada à do `pyproject.toml` (estava em 0.11.0).

### Adicionado
- `.github/workflows/wheels.yml`: constrói os wheels e o sdist, e instala o wheel recém-compilado num ambiente limpo (Python 3.12 e 3.13, Linux x86_64, macOS arm64 e Windows x64) para descomprimir uma fixture e conferir o `sha256`. Também roda por `workflow_dispatch` e em PRs que tocam a extensão, sem publicar.
- `tests/smoke_extension.py`: a verificação acima, fora da coleta do pytest.

### Corrigido
- `README.md` ainda citava o extra `analytics`, removido na 0.12.0; o nome correto é `analysis`.

## [0.12.0] - 2026-10-14

### Alterado
- `README.md`: a seção de instalação deixa de mandar `pip install` (fetchers do Fluxo B não estão no PyPI) e passa a mostrar `quantilica install datasus` (com `--extra analysis`) e `uv add --index` para uso como biblioteca.
- Helpers de resolução de sistemas/datasets (`_systems_to_datasets`, `resolve_dataset_targets`, `parse_systems`, `resolve_targets`) movidos de `cli.py` para o módulo novo `datasus_fetcher.targets`; `plugin.py` e `cli.py` importam de lá (`cli.py` mantém re-exports para compatibilidade; `plugin.py` não importa mais `cli.py`).
- `cli.py` padronizado no bloco top-level dos demais fetchers (importe de `app` com guarda de host, `--version`, delegação via `app(argv)`, `KeyboardInterrupt` → exit 130 e `SystemExit` preservados).
- `.gitignore`: removida a entrada `logging.ini` (arquivo versionado e documentado no README como template de customização de logging).
- Consolidação de `cli.py` em thin wrapper canônico delegando para o plugin Typer/Rich (redução de 691 para 70 LOC), eliminando código duplicado de parsing de sistemas/datasets.
- Remoção do extra opcional duplicado `analytics` (idêntico a `analysis`); a referência canônica passa a ser `datasus-fetcher[analysis]` (README, mensagens de erro e testes atualizados).

### Corrigido
- `read_dbf` e `read_dbc` usavam memória desproporcional em arquivos grandes: um `.dbc` de 166 MB do SIA-PA (4,7 milhões de linhas, 62 colunas) chegou a 18,8 GB de RAM. Havia duas causas. (1) O `fastdbf` monta a tabela Arrow inteira de uma vez e fica em cerca de 12 vezes o tamanho do `.dbf` (529 MiB de `.dbf` levaram 6,4 GB). (2) Arquivos SIA têm campos numéricos com lixo (`invalid numeric payload: "2165198310000EP3170"`) que o `fastdbf` recusa, e o fallback do `dbfread` lia o arquivo inteiro em listas Python. Agora o `.dbf` acima de 64 MiB é lido em pedaços de 32 MiB (`DBF_CHUNK_BYTES`, parâmetro `chunk_bytes`), o fallback para o `dbfread` vale só para o pedaço que falha, e `read_dbc`/`convert_file` tipam cada pedaço (`transform=`) antes de juntá-los. Medido: SINASC de 69 MB, de 6.442 para 1.503 MiB de pico; SIA-PA de 166 MB, de 18,8 GB para 4,7 GB. O DataFrame é idêntico (mesmo hash de linhas). O `dbfread` passa a devolver nomes em maiúsculas e a coluna `_deleted`, como o `fastdbf`, para que pedaços de backends diferentes se juntem.
- `plugin.py`: a dica de instalação do extra `analysis` mandava `pip install datasus-fetcher[analysis]`, que não funciona para fetchers do Fluxo B (fora do PyPI), e o Rich ainda engolia o `[analysis]` por tratá-lo como marcação, deixando só `pip install datasus-fetcher`. Agora a mensagem é `quantilica install datasus --extra analysis`. No guard de `reader.py`, que atende quem importa o pacote, a mensagem é `uv add 'datasus-fetcher[analysis]' --index https://index.quantilica.com/simple/`.
- `sync` e `list` com dataset inexistente (por exemplo `sim`, que é um sistema, não um dataset) imprimiam "não reconhecido" e terminavam com código 0, o que em scripts e agendadores parecia sucesso. Agora validam os IDs antes de conectar ao FTP e falham com erro de uso (código 2), indicando `quantilica datasus list` e `--system` para sistemas inteiros.
- Comando `sync` custom passa a aceitar `--from-plan` (paridade com o `sync` do SDK: lê o plano JSON gerado por `check --json` via `CheckPlan.from_json` e baixa somente as entradas com ação `download`, ignorando a seleção de datasets/sistemas).
- Veredito `check --json` agora funciona de ponta a ponta com o FTP do DATASUS: probe `check_entry` próprio (heurística local honesta `local-exists`/`not-present`, pois `FtpClient` não implementa HTTP `HEAD`) e entradas do plano serializadas para JSON (`RemoteFile`/`DataPartition`/`datetime` reidratados no `sync --from-plan`).
- Deteção de analytics em `__init__.py`: validação de backend de leitura DBF (`fastdbf` ou `dbfread`) junto ao `polars` para evitar que `_HAS_ANALYTICS` retorne `True` indevidamente quando apenas `polars` estiver no ambiente compartilhado.
- Testes de conversão DBF/Parquet passam a verificar `_HAS_ANALYTICS` e pular graciosamente caso os backends de DBF não estejam instalados.
- Inclusão de `dbfread` e `fastdbf` no grupo `dev` de `pyproject.toml`.

## [0.11.3] - 2026-10-02
### Alterado
- Migração do check incremental (`is_cached_download`) para a política canônica `IncrementalSyncStrategy(policy="strict_manifest")` de `quantilica-core` 0.8.0: a decisão de skip (artefato presente + sidecar `*.manifest.json` válido com `sha256`/`size_bytes` consistentes) agora é delegada inteiramente ao core, mantendo a verificação de tamanho remoto (`is_complete_file`) na borda.
- `is_manifest_valid` passa a ser reexportada de `quantilica.core.sync` (compatibilidade preservada com testes e código existente).
- Dependência atualizada para `quantilica-core>=0.8.0`.

## [0.11.2] - 2026-10-02
### Corrigido
- Padronizado o extra analítico para `[project.optional-dependencies].analysis` conforme normas do ecossistema (`docs/docs/normas/pyproject.md`), mantendo `analytics` como alias retrocompatível.
- Adicionado `--extra analysis` ao passo de instalação do CI (`.github/workflows/test.yml`), garantindo que dependências analíticas (`polars`, `pyarrow`, `fastdbf`, `dbfread`) sejam provisionadas durante a execução dos testes.
- Inclusão da fixture de teste `DOAC1996.dbc` em `tests/fixtures/`, garantindo isolamento total do repositório em CI sem referenciar diretórios externos ao repositório.

## [0.11.1] - 2026-10-02
### Corrigido
- Adicionado `pytest.importorskip("typer")` em `tests/test_plugin_systems.py` para permitir que os testes unitários da biblioteca rodem sem falha em ambientes de CI isolados onde `typer` não está instalado.

## [0.11.0] - 2026-10-02
### Adicionado
- Opção `--system` / `-s` (suporte a múltiplos sistemas, lista separada por vírgula, case-insensitive) nos comandos `list`, `sync` e `pipeline` em `plugin.py` e `cli.py`.
- Mapeamento dinâmico de 16 subsistemas de saúde em `meta.py` (`SYSTEM_DATASETS`, `get_system_datasets`, `expand_systems`), incluindo `SIM`, `SINASC`, `SIH`, `CNES`, `SIA` e `SINAN`.
- Modo de sincronização incremental inteligente em `storage.py` e `fetcher.py` (`is_cached_download`): validação prévia de tamanho e manifesto SHA-256 (`.manifest.json`), evitando re-downloads redundantes.
- Abertura diferida de conexão FTP (evita conexão de rede quando todos os arquivos solicitados já estão em cache).
- Extensão nativa in-tree em Rust (`_datasus_dbc`) compilada com Maturin e PyO3 para descompactação direta de arquivos `.dbc` em alta performance sem dependências externas em tempo de execução, liberando a GIL do Python (`py.allow_threads`).
- Função `decompress_dbc(input_path, output_path)` exposta incondicionalmente na raiz do pacote.
- Subcomando CLI `decompress` para descompactação direta de arquivos `.dbc` para `.dbf`.
- Extra opcional `analytics` (`datasus-fetcher[analytics]`) integrando `polars`, `pyarrow`, `fastdbf` e `dbfread`.
- Módulos `reader` e `wrangling` com funções analíticas `read_dbc`, `read_dbf`, `wrangle_datasus`, `write_parquet`, `convert_file` e `convert_directory`.
- Subcomando CLI `convert` para conversão de arquivos individuais ou diretórios completos para Parquet tratado com compressão ZSTD.
- Subcomando CLI `pipeline` e flags `--convert`/`--parquet-dir` integradas ao comando `sync`.
- Regras de higienização de dados: saneamento de sentinelas nulos (`\N`, `999999`, etc.), preservação de zeros à esquerda em códigos estruturados (municípios IBGE, CID-10, CBO, CNES, procedimentos SUS), conversão para tipo de data nativo (`pl.Date`) e descarte automático de registros excluídos no padrão dBASE (`_deleted`).

### Corrigido
- Restauração de `download_data` na API pública e saneamento de sentinelas nulos em fallbacks.
- Normalização de hifens de datas e suporte a filtro de ano para arquivos mensais no `Slicer`.

### Alterado
- Build backend migrado de `hatchling` para `maturin` (`[build-system] requires = ["maturin>=1.5,<2.0"]`).

## [0.10.2] - 2026-08-31
### Corrigido
- Quitação de dívida de lint (E501/docstrings longas) herdada dos sweeps de
  documentação de 2026-08-14; nenhum comportamento alterado.

## [0.10.1] - 2026-08-10
### Corrigido
- Atualizada dependência `quantilica-core` para `>=0.5.0` devido às novas assinaturas requeridas pelo CLI.

## [0.10.0] - 2026-08-10
### Alterado
- Migração completa da CLI para utilização da SDK unificada (`FetcherApp`).
- Remoção do gerenciamento manual de cliente FTP (`ftplib`) em favor do `FtpClient` provido pelo `quantilica-core`.

## [0.9.0] - 2026-08-07
### Alterado
- Refatoração arquitetural: Remoção de dependências (`quantilica-cli` e `quantilica-catalog`) e limpeza de imports. Os fetchers agora são pacotes de extração puros, dependendo estritamente do `quantilica-core`.

## [0.8.2] - 2026-08-07

### Corrigido

- Corrigido o download do dataset `base-territorial`, onde arquivos submetidos no mesmo dia colidiam de nome local e eram rebaixados repetidamente a cada sincronização. A "versão" da partição (nome original) agora é extraída e preservada no nome do arquivo local.

## [0.7.0] - 2026-07-17

Primeiro release publicado no PyPI desde a migração para `quantilica-core`
(as versões 0.5.0 e 0.6.0 foram apenas internas — dependiam de `quantilica-core`
via `git+https`, o que impedia o upload ao índice).

### Corrigido

- Dependência de `quantilica-core` trocada de `git+https://...` para
  `quantilica-core>=0.3.1` (versão publicada no PyPI), removendo o bloqueador de
  upload ao índice. `typer`/`rich` (usados pelo `plugin.py`) são fornecidos pelo host
  `quantilica-cli`, não declarados pelo fetcher — a CLI standalone (`cli.py`) usa
  `argparse` e não precisa deles.

### Adicionado

- `py.typed` (marcador de pacote tipado) + classifier `Typing :: Typed`
- Metadados PEP 639 de licença (`license = "MIT"` + `license-files`)
- Configuração de `ruff` (`line-length=88`, regras `E/F/I/UP/B`) e `pytest`
- Workflow de publicação no PyPI via Trusted Publishing (OIDC) e workflow de teste
  padronizado com `uv` + `ruff` + `pytest`
