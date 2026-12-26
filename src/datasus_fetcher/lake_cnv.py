"""Leitor dos arquivos de conversão (``.cnv``) do TabWin.

Generaliza ``lake_bases.read_cnv``/``expand_codes`` (que seguem servindo à
``base-territorial-conversao``) para as tabelas de domínio dos sistemas do DATASUS.
O formato (manual do TabWin, pp. 86-92 e 130-131, e medição nos 7.411 arquivos dos
pacotes ``TAB_*``) é de largura fixa:

- **cabeçalho** ``N W [L|F|s]`` (categorias, largura do código, marcador), com letra
  ``N`` na frente nos mapas de layout largo; pode vir depois de comentários ou de
  texto livre, e (nos regionais) trazer o primeiro código na coluna dos códigos;
- **linha de categoria**: indicador de subtotal e número de sequência até a coluna 9,
  descrição a partir da coluna 10 e lista de códigos a partir da coluna 61 (layout
  padrão) ou 113 (layout ``N``);
- **códigos** separados por vírgula (a vírgula final é comum), faixas ``a-b``,
  códigos alfanuméricos, token em branco (código só de espaços), continuação de
  categoria repetindo a sequência, comentário ``;`` e Ctrl-Z (``0x1A``) no fim.

Regras de resolução (medidas na Fase 0):

- **Hierarquia: uma linha por nível** (decisão do dono, 26/12). Em mapa em níveis
  (macrorregião → município, grupo → subgrupo de CID; o indicador de subtotal aponta a
  mãe, ou a descrição vem recuada em pontos), o código ganha UMA LINHA POR NÍVEL em que
  aparece, com a descrição da categoria daquele nível: ``nivel`` 0 é o grupo mais
  amplo e o último é a folha. A chave de unicidade é ``(tabela, código, nível)``. Sem
  níveis tudo é nível 0, com uma linha por código.
- Dentro de um mesmo nível, um código vale para a categoria **mais específica**: a
  do token menor (literal antes
  de faixa, faixa estreita antes de larga), depois a categoria menor (o folha antes do
  grupo, nos mapas hierárquicos) e, por último, a que vem primeiro no arquivo (a regra
  do manual para duplicatas); a precedência só decide entre categorias do MESMO nível.
  Só o empate de token **e** de categoria entre categorias
  diferentes é sobreposição irresolúvel: conta como aviso, não como erro.
- A linha "pega-tudo" (``0-9``, ``00-99``, ``000-999``) cede a todas as outras. Acima de
  três dígitos ela não é expandida (um milhão de linhas por tabela não tem uso) e fica
  contada em ``pega_tudo_omitido``.
- Os códigos são sempre texto. A faixa só é expandida entre extremos de mesmo tamanho
  cujas posições são todas dígito-dígito ou letra-letra (``A00-B99`` vira ``A00``,
  ``A01``..., ``B99``). Extremos de tamanhos diferentes (``A00 -A009``: o código curto
  e o último que ele abre) não são faixa: entram só as duas pontas, para não inventar
  ``A002``..``A008``.
"""

from __future__ import annotations

import re
import unicodedata
from collections import Counter
from dataclasses import dataclass, field

__all__ = [
    "AVISOS_INFORMATIVOS",
    "CnvBinario",
    "CnvCategoria",
    "CnvLida",
    "decodificar",
    "expandir_faixa",
    "ler_cnv",
    "marca_ignorado",
]

#: Maior faixa expandida (mesmo limite de ``lake_bases``).
MAX_FAIXA = 100_000
#: Pega-tudo só é expandido até esta quantidade de dígitos.
MAX_DIGITOS_PEGA_TUDO = 3
#: Coluna (índice) dos códigos no layout padrão e no layout ``N``.
COLUNA_PADRAO = 60
COLUNA_N = 112
#: A sequência é o último número que começa antes desta coluna (a descrição, em 9).
LIMITE_SEQUENCIA = 9
#: Avisos que apenas informam (a regra de precedência resolveu); os demais indicam
#: dado da fonte que o leitor não aproveitou ou não conseguiu resolver.
AVISOS_INFORMATIVOS = frozenset(
    {
        "resolvido_por_hierarquia",
        "marcador_regional",
        "codigo_repetido",
        "codigo_de_grupo_repetido",
        "marcador_de_grupo",
    }
)

_HEADER = re.compile(
    r"^\s*(?P<pre>[A-Za-z]\s+)?(?P<n>\d+)\s+(?P<w>\d+)"
    r"(?:\s*(?P<suf>[A-Za-z]))?(?=\s|$)"
)
_MARCADOR = re.compile(r"^\d+[Xx]\d+$")
_PSEUDO = re.compile(r"-+|[Xx]+")
_DIGITOS_SEQ = re.compile(r"\s*(\d+)")
_ACENTUADA = re.compile(r"(?<=[A-Za-z])[áàâãéêíóôõúüç](?=[A-Za-z])")
_ALFA_MIN = "abcdefghijklmnopqrstuvwxyz"
_ALFA_MAI = _ALFA_MIN.upper()


class CnvBinario(ValueError):
    """O arquivo não é texto (``MICOR.CNV`` do SINASC)."""


@dataclass
class CnvCategoria:
    """Uma categoria do ``.cnv``: sequência, descrição e códigos já expandidos."""

    sequencia: int
    descricao: str
    nivel: int
    tokens: list[tuple[str, int]] = field(default_factory=list)
    """``(token, tamanho)``: tamanho é quantos códigos o token cobre."""
    pares: list[tuple[str, int]] = field(default_factory=list)
    """``(codigo, tamanho do token que o trouxe)``, na ordem do arquivo."""
    pega_tudo: bool = False
    pega_tudo_digitos: int = 0
    ignorado: bool = False
    pai: int | None = None
    """Sequência da categoria-mãe (número antes da sequência, nos mapas em níveis)."""
    pai_de_alguem: bool = False

    @property
    def tamanho(self) -> int:
        """Quantos códigos a categoria declara (antes da resolução)."""
        return sum(tam for _, tam in self.tokens)

    @property
    def n_codigos(self) -> int:
        """Como :attr:`tamanho`, sem o código em branco (que não é um valor de dado)."""
        return sum(tam for token, tam in self.tokens if token != "")


@dataclass
class CnvLida:
    """Resultado da leitura de um ``.cnv``.

    ``linhas`` traz um item por código resolvido, na ordem do arquivo:
    ``(codigo, sequencia, descricao, nivel, ignorado)``; ``codigo`` é ``None`` para a
    categoria do token em branco.
    """

    tabela: str
    codificacao: str
    variante: str
    largura: int | None
    categorias_declaradas: int | None
    categorias: list[CnvCategoria]
    linhas: list[tuple[str | None, int, str, int, bool]]
    avisos: Counter[str]
    hierarquica: bool

    @property
    def avisos_relevantes(self) -> dict[str, int]:
        """Avisos que indicam perda ou ambiguidade (sem os meramente informativos)."""
        return {
            k: v for k, v in self.avisos.items() if k not in AVISOS_INFORMATIVOS and v
        }


def _normalizar(texto: str) -> str:
    base = unicodedata.normalize("NFKD", texto)
    sem_acento = "".join(c for c in base if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", sem_acento).strip().casefold()


def decodificar(raw: bytes) -> tuple[str, str]:
    """Texto de um ``.cnv`` e o nome da codificação reconhecida.

    ASCII e UTF-8 válido primeiro; o resto é Windows-1252 ou CP850 (DOS, nos pacotes
    antigos), escolhido por qual decodificação deixa mais letras acentuadas entre
    letras.

    Raises:
        CnvBinario: Há bytes nulos ou controle demais: não é texto.
    """
    amostra = raw[:4096]
    controles = sum(1 for b in amostra if b < 9 or 13 < b < 32 and b != 26)
    if b"\x00" in amostra or (amostra and controles / len(amostra) > 0.05):
        raise CnvBinario("arquivo binário")
    try:
        texto = raw.decode("utf-8")
    except UnicodeDecodeError:
        pass
    else:
        return texto, "ascii" if raw.isascii() else "utf-8"
    try:
        win = raw.decode("cp1252")
    except UnicodeDecodeError:
        win = raw.decode("latin-1")
    dos = raw.decode("cp850", errors="replace")
    if len(_ACENTUADA.findall(dos)) > len(_ACENTUADA.findall(win)):
        return dos, "cp850"
    return win, "cp1252"


def _alfabeto(a: str, b: str) -> str | None:
    """Alfabeto da posição de uma faixa (dígito, letras) ou ``None`` se não conta."""
    if a.isdigit() and b.isdigit():
        return "0123456789"
    if a.isalpha() and b.isalpha() and a.isupper() == b.isupper():
        return _ALFA_MAI if a.isupper() else _ALFA_MIN
    return None


def expandir_faixa(inicio: str, fim: str, limite: int = MAX_FAIXA) -> list[str] | None:
    """Códigos de ``inicio`` a ``fim``, ou ``None`` se a faixa não se expande.

    Extremos de mesmo tamanho; cada posição é dígito nos dois ou letra nos dois (com a
    mesma caixa) e a posição que não é nenhum dos dois tem de ser igual. A contagem é
    a de um contador de base mista, então ``A00-B99`` percorre ``A00``..``A99`` e
    ``B00``..``B99``.
    """
    if len(inicio) != len(fim) or not inicio:
        return None
    alfabetos: list[str | None] = []
    for a, b in zip(inicio, fim, strict=True):
        if a == b and not a.isalnum():
            alfabetos.append(None)
            continue
        alfabeto = _alfabeto(a, b)
        if alfabeto is None:
            return None
        alfabetos.append(alfabeto)
    lo = _valor(inicio, alfabetos)
    hi = _valor(fim, alfabetos)
    if hi < lo or hi - lo > limite:
        return None
    return [_texto(n, inicio, alfabetos) for n in range(lo, hi + 1)]


def _valor(codigo: str, alfabetos: list[str | None]) -> int:
    valor = 0
    for c, alfabeto in zip(codigo, alfabetos, strict=True):
        if alfabeto is not None:
            valor = valor * len(alfabeto) + alfabeto.index(c)
    return valor


def _texto(valor: int, modelo: str, alfabetos: list[str | None]) -> str:
    saida: list[str] = []
    for c, alfabeto in zip(reversed(modelo), reversed(alfabetos), strict=True):
        if alfabeto is None:
            saida.append(c)
        else:
            valor, resto = divmod(valor, len(alfabeto))
            saida.append(alfabeto[resto])
    return "".join(reversed(saida))


def _universal(inicio: str, fim: str) -> int:
    """Quantidade de dígitos se ``inicio-fim`` é ``0..0-9..9`` (pega-tudo), senão 0."""
    ok = (
        inicio.isdigit()
        and fim.isdigit()
        and len(inicio) == len(fim)
        and set(inicio) == {"0"}
        and set(fim) == {"9"}
    )
    return len(inicio) if ok else 0


def _classificar_token(token: str) -> tuple[str, list[str] | int | None]:
    """``(tipo, valor)`` de um token: ``literal``, ``faixa``, ``universal``, ``grande``.

    ``valor`` é a lista de códigos (literal e faixa), os dígitos (universal) ou o
    tamanho estimado (grande); ``None`` quando a faixa não se expande.
    """
    ini, sep, fim = token.partition("-")
    ini, fim = ini.strip(), fim.strip()
    if sep and ini and fim:
        digitos = _universal(ini, fim)
        if digitos:
            return "universal", digitos
        codigos = expandir_faixa(ini, fim)
        if codigos is None and len(fim) > len(ini) and fim.startswith(ini):
            # ``A00 -A009``: o código curto (preenchido com espaço) e o último código
            # que ele abre. Os do meio (``A002``..``A008``) podem nem existir: só as
            # duas pontas entram; os subcódigos reais vêm das categorias filhas.
            codigos = [ini, fim]
        if codigos is not None:
            return "faixa", codigos
        if ini.isdigit() and fim.isdigit() and len(ini) == len(fim):
            return "grande", abs(int(fim) - int(ini)) + 1
        # hífen que faz parte do código (``-9``, ``A-B``) ou faixa de letras sem sentido
        return "literal", [token]
    return "literal", [token]


def _cabecalho(linhas: list[str]) -> tuple[int, re.Match[str]] | None:
    """Índice e casamento da linha de cabeçalho (a primeira que tem a forma dele)."""
    for i, linha in enumerate(linhas):
        sem = linha.split(";", 1)[0].rstrip("\x1a\r")
        if not sem.strip():
            continue
        m = _HEADER.match(sem)
        if m is None:
            continue
        resto = sem[m.end() :]
        # nada além de espaços até a coluna dos códigos (corpo "1  110001 Alta" não é)
        if not resto.strip() or len(resto) - len(resto.lstrip()) >= 3:
            return i, m
    return None


def _coluna_codigos(corpo: list[str], padrao: int, minimo: int) -> int:
    """Coluna dos códigos: a do layout, salvo se o arquivo usa outra de forma clara."""
    inicios = Counter(
        m.start()
        for linha in corpo
        if (m := re.search(r"\S+\s*$", linha)) and m.start() >= minimo
    )
    total = sum(inicios.values())
    if not total:
        return padrao
    melhor, quantas = inicios.most_common(1)[0]
    if quantas / total >= 0.8 and (melhor < padrao or abs(melhor - padrao) > 4):
        return melhor
    return padrao


def _separar_sequencia(esquerda: str) -> tuple[int | None, int | None, str]:
    """Indicador, sequência (último número antes da coluna 9) e descrição."""
    pos = 0
    numeros: list[int] = []
    while (m := _DIGITOS_SEQ.match(esquerda, pos)) and m.start(1) < LIMITE_SEQUENCIA:
        numeros.append(int(m.group(1)))
        pos = m.end()
    if not numeros:
        return None, None, esquerda[pos:].strip()
    indicador = numeros[-2] if len(numeros) > 1 else None
    return indicador, numeros[-1], esquerda[pos:].strip()


def _campo_codigos(
    linha: str, coluna: int, largura: int, avisos: Counter[str]
) -> str | None:
    """Lista de códigos de uma linha, ou ``None`` se a linha não tem (título)."""
    if len(linha) > coluna:
        if linha[coluna - 1] in " \t":
            return linha[coluna:]
        # descrição colada nos códigos: vale a coluna se o primeiro token tem o
        # tamanho do código (ou de uma faixa)
        primeiro = linha[coluna:].split(",")[0].strip()
        if len(primeiro) in (largura, 2 * largura + 1):
            return linha[coluna:]
    achado = re.search(r"\S+\s*$", linha)
    if achado is None or achado.start() <= 40:
        return None
    avisos["linha_desalinhada"] += 1
    return achado.group()


def _corpo(
    linhas: list[str],
    indice: int,
    coluna: int,
    largura: int,
    avisos: Counter[str],
) -> list[tuple[int | None, int, str, str]]:
    """Linhas de categoria: ``(indicador, sequencia, descricao, codigos)``."""
    saida: list[tuple[int | None, int, str, str]] = []
    anterior = 0
    candidatos: list[str] = []
    cabecalho = linhas[indice].rstrip("\x1a\r")
    if len(cabecalho) > coluna:
        candidatos.append(cabecalho)
    campo_cabecalho = cabecalho[coluna:].split(";", 1)[0] if candidatos else ""
    for bruta in linhas[indice + 1 :]:
        linha = bruta.rstrip("\x1a\r")
        corte = linha.lstrip()
        if not corte or corte.startswith(";"):
            continue
        if ";" in linha[coluna:]:
            linha = linha[: coluna + linha[coluna:].index(";")]
        campo = _campo_codigos(linha, coluna, largura, avisos)
        esquerda = linha[:coluna]
        indicador, sequencia, descricao = _separar_sequencia(esquerda)
        if campo is None:
            avisos["linha_sem_codigo"] += 1
            continue
        if sequencia is None:
            avisos["linha_sem_sequencia"] += 1
            sequencia = anterior
        anterior = sequencia
        saida.append((indicador, sequencia, descricao, campo))
    if campo_cabecalho.strip() and saida:
        # o primeiro código da linha do cabeçalho é da primeira categoria
        saida.insert(0, (None, saida[0][1], "", campo_cabecalho))
    return saida


def _tokens(campo: str, avisos: Counter[str], regional: bool) -> list[str | None]:
    """Tokens de um campo de códigos; ``None`` marca o código em branco."""
    saida: list[str | None] = []
    for bruto in campo.split(","):
        if not bruto:
            continue
        token = bruto.strip()
        if not token:
            saida.append(None)
        elif regional and _MARCADOR.match(token):
            avisos["marcador_regional"] += 1
        else:
            saida.append(token)
    return saida


def _nivel(descricao: str) -> tuple[int, str]:
    limpa = descricao.lstrip(".")
    return (len(descricao) - len(limpa)) // 4, limpa.strip()


def _juntar(
    entradas: list[tuple[int | None, int, str, str]],
    regional: bool,
    avisos: Counter[str],
) -> dict[int, CnvCategoria]:
    """Categorias por sequência, com os tokens classificados e as faixas expandidas."""
    categorias: dict[int, CnvCategoria] = {}
    for indicador, sequencia, descricao, campo in entradas:
        cat = categorias.get(sequencia)
        if cat is None:
            nivel, texto = _nivel(descricao)
            cat = categorias[sequencia] = CnvCategoria(sequencia, texto, nivel)
            cat.pai = indicador
        elif descricao and not cat.descricao:
            cat.nivel, cat.descricao = _nivel(descricao)
        for token in _tokens(campo, avisos, regional):
            _acrescentar(cat, token, avisos)
    for cat in categorias.values():
        if cat.pai in categorias and cat.pai != cat.sequencia:
            categorias[cat.pai].pai_de_alguem = True
    for cat in categorias.values():
        cat.nivel = max(cat.nivel, _profundidade(cat, categorias))
    return categorias


def _profundidade(cat: CnvCategoria, categorias: dict[int, CnvCategoria]) -> int:
    """Quantas mães a categoria tem (0 na raiz); o ciclo ou o excesso param a conta."""
    fundo = 0
    atual = cat
    while atual.pai in categorias and atual.pai != atual.sequencia and fundo < 10:
        atual = categorias[atual.pai]  # type: ignore[index]
        fundo += 1
    return fundo


def _acrescentar(cat: CnvCategoria, token: str | None, avisos: Counter[str]) -> None:
    if token is None:
        cat.tokens.append(("", 1))
        cat.pares.append(("", 1))
        return
    tipo, valor = _classificar_token(token)
    if tipo == "universal":
        assert isinstance(valor, int)
        cat.pega_tudo = True
        cat.pega_tudo_digitos = valor
        cat.tokens.append((token, 10**valor))
    elif tipo == "grande":
        assert isinstance(valor, int)
        avisos["faixa_grande_omitida"] += 1
        cat.tokens.append((token, valor))
    else:
        assert isinstance(valor, list)
        cat.tokens.append((token, len(valor)))
        cat.pares.extend((c, len(valor)) for c in valor)


def _limiares(categorias: dict[int, CnvCategoria]) -> None:
    """Variante ``F``: os códigos são limites superiores de faixa (``PERM.CNV``).

    Cada categoria vale de um acima do limite da anterior até o seu próprio.
    """
    marcas = sorted(
        (int(c), cat)
        for cat in categorias.values()
        for c, _ in cat.pares
        if c.isdigit()
    )
    if not marcas:
        return
    largura = len(next(c for cat in categorias.values() for c, _ in cat.pares))
    for cat in categorias.values():
        cat.pares = []
    anterior = -1
    for limite, cat in marcas:
        if limite - anterior <= MAX_FAIXA:
            novos = [str(n).zfill(largura) for n in range(anterior + 1, limite + 1)]
            cat.pares.extend((c, len(novos)) for c in novos)
            cat.tokens = [(f"{anterior + 1}-{limite}", len(novos))]
        anterior = limite


def _resolver_por_nivel(
    categorias: dict[int, CnvCategoria], avisos: Counter[str]
) -> list[tuple[str, CnvCategoria]]:
    """``(código, categoria)`` com uma linha por nível em que o código aparece.

    Num mapa em níveis (grupo → subgrupo → folha) o código do município está na
    macrorregião (nível 0) e no município (nível 1): cada nível gera a sua linha,
    com a descrição da categoria daquele nível. O "mais específico vence" só decide
    entre categorias do MESMO nível. Sem níveis, tudo é nível 0 e há uma linha por
    código.
    """
    por_nivel: dict[int, dict[int, CnvCategoria]] = {}
    for seq, cat in categorias.items():
        por_nivel.setdefault(cat.nivel, {})[seq] = cat
    saida: list[tuple[str, CnvCategoria]] = []
    for nivel in sorted(por_nivel):
        resolvidos = _resolver(por_nivel[nivel], avisos)
        saida.extend((codigo, cat) for codigo, (cat, _) in resolvidos.items())
    return saida


def _resolver(
    categorias: dict[int, CnvCategoria], avisos: Counter[str]
) -> dict[str, tuple[CnvCategoria, int]]:
    """Código → categoria vencedora, pela precedência do mais específico."""
    melhor: dict[str, tuple[tuple[int, int, int, int], CnvCategoria]] = {}
    for ordem, cat in enumerate(categorias.values()):
        # só o token menor que contém o código conta; sem rastrear por token, usa o
        # tamanho do menor token da categoria como especificidade conservadora
        vistos: set[str] = set()
        for codigo, tam in cat.pares:
            if cat.pai_de_alguem and _PSEUDO.fullmatch(codigo):
                avisos["marcador_de_grupo"] += 1
                continue
            if codigo in vistos:
                avisos["codigo_repetido"] += 1
                continue
            vistos.add(codigo)
            chave = (int(cat.pai_de_alguem), tam, cat.tamanho, ordem)
            atual = melhor.get(codigo)
            if atual is None:
                melhor[codigo] = (chave, cat)
            elif chave[:3] == atual[0][:3] and atual[1] is not cat:
                # duas mães com o mesmo pseudo-código (``XX``) é só ruído de grupo
                avisos[
                    "codigo_de_grupo_repetido"
                    if cat.pai_de_alguem
                    else "sobreposicao_irresoluvel"
                ] += 1
            elif chave < atual[0]:
                if chave[:2] == atual[0][:2] and chave[2] != atual[0][2]:
                    avisos["resolvido_por_hierarquia"] += 1
                melhor[codigo] = (chave, cat)
    for ordem, cat in enumerate(categorias.values()):
        if cat.pega_tudo:
            _preencher_pega_tudo(cat, melhor, ordem, avisos)
    return {c: (v[1], v[0][1]) for c, v in melhor.items()}


def _preencher_pega_tudo(
    cat: CnvCategoria,
    melhor: dict[str, tuple[tuple[int, int, int, int], CnvCategoria]],
    ordem: int,
    avisos: Counter[str],
) -> None:
    if cat.pega_tudo_digitos > MAX_DIGITOS_PEGA_TUDO:
        avisos["pega_tudo_omitido"] += 1
        return
    largura = cat.pega_tudo_digitos
    for n in range(10**largura):
        codigo = str(n).zfill(largura)
        chave = (int(cat.pai_de_alguem), 10**largura, cat.tamanho, ordem)
        if codigo not in melhor or chave < melhor[codigo][0]:
            melhor[codigo] = (chave, cat)


def marca_ignorado(descricao: str) -> bool:
    """Se a descrição de uma categoria é de "ignorado", "não informado" ou "inválido".

    O critério é o começo da descrição (para não pegar "Rio Branco" nem os
    "não especificado" do meio de um nome de CID). As exceções por tabela e código
    ficam em ``dominios/excecoes.toml`` e são aplicadas por quem chama.
    """
    return _IGNORADO.match(_normalizar(descricao)) is not None


_IGNORADO = re.compile(
    r"^(?:\W*)(?:"
    r"ign\b|ign\.|ignorad|em branco|branco\b|nao informad|n/informad|ni\b|n\.i\b|"
    r"sem informac|informacao ignorada|nao consta|nao declarad|nao se sabe|"
    r"desconhecid|invalid[oa]s?\b|codigo invalido|nao classificad|nao especificad|"
    r"nao identificad|sem registro|nao preenchid|nao respondeu|nao sabe|"
    r"ignora|dado ignorado|sem dados"
    r")"
)


def _modelo_de_linhas(
    categorias: dict[int, CnvCategoria],
    resolvidos: list[tuple[str, CnvCategoria]],
    largura: int | None,
) -> list[tuple[str | None, int, str, int, bool]]:
    ordem = {seq: i for i, seq in enumerate(categorias)}
    itens = sorted(resolvidos, key=lambda cc: (ordem[cc[1].sequencia], cc[0]))
    return [
        (codigo or None, cat.sequencia, cat.descricao, cat.nivel, cat.ignorado)
        for codigo, cat in itens
    ]


def _variante(m: re.Match[str], regional: bool) -> str:
    prefixo = (m.group("pre") or "").strip().upper()
    sufixo = (m.group("suf") or "").upper()
    if regional:
        return "NXN" if prefixo == "N" else "regional"
    return (prefixo + sufixo) if prefixo or sufixo else ""


def ler_cnv(raw: bytes | str, tabela: str) -> CnvLida:
    """Lê um ``.cnv`` do TabWin.

    Args:
        raw: Os bytes do arquivo (a codificação é reconhecida) ou o texto já lido.
        tabela: Nome da tabela (``.cnv`` minúsculo, sem extensão).

    Returns:
        CnvLida: Categorias, códigos resolvidos e avisos contados. Um arquivo sem
        cabeçalho ou vazio volta sem linhas, com o aviso ``sem_cabecalho``.

    Raises:
        CnvBinario: O arquivo não é texto.
    """
    if isinstance(raw, bytes):
        texto, codificacao = decodificar(raw)
    else:
        texto, codificacao = raw, "str"
    avisos: Counter[str] = Counter()
    linhas = re.split(r"\r\n|\n|\r", texto)
    achado = _cabecalho(linhas)
    if achado is None:
        avisos["sem_cabecalho"] += 1
        return CnvLida(tabela, codificacao, "", None, None, [], [], avisos, False)
    indice, m = achado
    largo = (m.group("pre") or "").strip().upper() == "N"
    padrao = COLUNA_N if largo else COLUNA_PADRAO
    corpo = [ln.rstrip("\x1a\r") for ln in linhas[indice + 1 :]]
    coluna = _coluna_codigos(corpo, padrao, padrao - 10)
    cabecalho = linhas[indice].split(";", 1)[0]
    regional = any(
        _MARCADOR.match(t.strip()) for t in cabecalho[coluna:].split(",") if t.strip()
    )
    entradas = _corpo(linhas, indice, coluna, int(m.group("w")), avisos)
    categorias = _juntar(entradas, regional, avisos)
    if (m.group("suf") or "").upper() == "F":
        _limiares(categorias)
    resolvidos = _resolver_por_nivel(categorias, avisos)
    hierarquica = regional or any(
        c.nivel > 0 or c.pai_de_alguem for c in categorias.values()
    )
    largura = int(m.group("w"))
    declaradas = int(m.group("n"))
    if declaradas != len(categorias):
        avisos["categorias_diferentes_do_cabecalho"] += 1
    for cat in categorias.values():
        cat.ignorado = marca_ignorado(cat.descricao)
    return CnvLida(
        tabela=tabela,
        codificacao=codificacao,
        variante=_variante(m, regional),
        largura=largura,
        categorias_declaradas=declaradas,
        categorias=list(categorias.values()),
        linhas=_modelo_de_linhas(categorias, resolvidos, largura),
        avisos=avisos,
        hierarquica=hierarquica,
    )
