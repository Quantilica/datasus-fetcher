"""Idade derivada dos campos codificados do DATASUS.

Cada sistema guarda a idade de um jeito: um campo de três dígitos com a unidade no
primeiro (SIM), um de quatro (SINAN, ou letra mais três dígitos no SINAN antigo), dois
campos (unidade e quantidade: SIH, SIA, CIH, CIHA) ou só os anos (SIA-PA, PO).
:func:`derivar_idade` lê o que o arquivo traz e acrescenta ao quadro, antes do
contrato, as colunas (nomes da fonte em maiúsculas, o ``wrangle_datasus`` as passa
para minúsculas junto com as demais):

- ``IDADE_UNIDADE``: ``minutos``, ``horas``, ``dias``, ``meses`` ou ``anos``;
- ``IDADE_QUANTIDADE``: a quantidade nessa unidade (``int32``). "100 anos ou mais"
  (prefixo ``5``) já vem somado: unidade ``anos``, quantidade ``100 + valor``;
- ``IDADE_ANOS``: anos completos (``int32``): a quantidade quando a unidade é
  ``anos``, ``0`` para unidades menores.

Idade ignorada ou impossível vira nulo nas três: campo vazio, ``000``, ``999``,
unidade que a regra do sistema não conhece e quantidade fora do que a unidade admite
(minutos até 59, horas até 23, dias até 30, meses até 11, anos de 1 a 99, no SINAN
até 130, e, com o
prefixo ``5``, até 130 anos no total, o teto do ``IDADEDET.CNV`` do TabWin). O valor
implausível é marcado como inválido, nunca corrigido. O original fica nas colunas
próprias de cada contrato.

A regra segue o dado e o ``.cnv`` oficial de cada sistema (``IDADE.CNV`` do SIM,
``IDADEDET.CNV`` do SIH e do SIA), não o PDF ``Estrutura_do_SIM_2025``, que descreve
``1`` como minuto e ``2`` como hora e não bate com os arquivos.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import polars as pl

UNIDADE = "IDADE_UNIDADE"
QUANTIDADE = "IDADE_QUANTIDADE"
ANOS = "IDADE_ANOS"
#: Colunas que :func:`derivar_idade` acrescenta, por família.
COLUNAS_COMPLETAS = (UNIDADE, QUANTIDADE, ANOS)

_NOMES = {0: "minutos", 1: "horas", 2: "dias", 3: "meses", 4: "anos", 5: "anos"}
#: Quantidade mínima e máxima admitida por unidade (prefixo ``5`` = 100 + valor).
_FAIXAS = {0: (1, 59), 1: (0, 23), 2: (0, 30), 3: (0, 11), 4: (1, 99), 5: (0, 30)}
#: Meses: o ``IDADEDET.CNV`` (SIH, SIA, CIH, CIHA) admite ``312`` (12 meses, lido como
#: 11 meses); o ``IDADE.CNV`` do SIM e o SINAN param em 11.
_MESES_MAXIMO_DETALHADO = 12
#: Idade máxima em anos, a do ``.cnv`` oficial.
ANOS_MAXIMO = 130

# Letra do SINAN antigo (``A020``, ``M003``, ``D010``) para o código de unidade.
_LETRAS = {"A": 4, "M": 3, "D": 2, "H": 1}

#: Datasets com unidade e quantidade em campos separados: (campo da unidade, campo da
#: quantidade), conforme o ``.def`` e o informe técnico de cada sistema.
_DOIS_CAMPOS = (
    (re.compile(r"^(sih-rd|sih-rj|cih-cr|ciha)$"), ("COD_IDADE", "IDADE")),
    (
        re.compile(r"^sia-(ab|abo|acf|ad|am|an|aq|ar|atd)$"),
        ("AP_COIDADE", "AP_NUIDADE"),
    ),
    (re.compile(r"^sia-(ps|sad)$"), ("TPIDADEPAC", "IDADEPAC")),
)
#: Datasets em que o campo guarda só os anos (``999`` e ``998`` ignorada), com o campo.
_SO_ANOS = (
    (re.compile(r"^sia-pa$"), "PA_IDADE"),
    (re.compile(r"^po$"), "IDADE"),
)

#: CIH e CIHA: ``IDADE`` tem dois dígitos e perde o último da idade de três. Na unidade
#: 5 sobra só a dezena (``10`` = 100 a 109 anos, ``11`` = 110 a 119; 615 mil linhas
#: conferidas com nascimento e atendimento, nenhuma fora) e em dias e meses vem ``00``.
_IDADE_TRUNCADA = frozenset({"cih-cr", "ciha"})

#: SIA-PA, janeiro a julho de 2008 (``PA_MVM``): ``000`` é "idade não informada", que a
#: fonte passou a escrever ``999`` em agosto (de 2,1 milhões de zeros por mês para 138
#: mil). O registro individualizado (``PA_DOCORIG`` = ``I``) não tem o defeito.
_PA_ZERO_IGNORADO = tuple(f"2008{mes:02d}" for mes in range(1, 8))

#: SINAN sem campo de idade (o contrato não tem as colunas derivadas).
SINAN_SEM_IDADE = frozenset({"sinan-espo", "sinan-ntra", "sinan-sdta"})
#: Quais colunas derivadas cada família grava (o resto do contrato é declarado igual).
DERIVADAS_SO_ANOS = (ANOS,)


def familia(dataset: str | None) -> str | None:
    """``sim``, ``sinan``, ``dois_campos``, ``so_anos`` ou ``None`` (sem idade)."""
    if dataset is None:
        return None
    if dataset.startswith("sim-"):
        return "sim"
    if dataset.startswith("sinan-"):
        return None if dataset in SINAN_SEM_IDADE else "sinan"
    if any(rx.match(dataset) for rx, _ in _DOIS_CAMPOS):
        return "dois_campos"
    if any(rx.match(dataset) for rx, _ in _SO_ANOS):
        return "so_anos"
    return None


def colunas_derivadas(dataset: str | None) -> tuple[str, ...]:
    """Nomes (maiúsculos) das colunas que ``derivar_idade`` acrescenta a ``dataset``."""
    fam = familia(dataset)
    if fam is None:
        return ()
    if fam == "so_anos":
        return DERIVADAS_SO_ANOS
    return COLUNAS_COMPLETAS


def _texto(expr: pl.Expr) -> pl.Expr:
    import polars as pl

    return expr.cast(pl.String).str.strip_chars()


def decodificar(
    unidade: pl.Expr,
    quantidade: pl.Expr,
    *,
    minutos: bool,
    cem: bool,
    meses_ate: int = 11,
    menor_de_um_ano: bool = False,
) -> tuple[pl.Expr, pl.Expr, pl.Expr]:
    """``(IDADE_UNIDADE, IDADE_QUANTIDADE, IDADE_ANOS)`` de um código e uma quantidade.

    ``unidade`` é o código da unidade (inteiro, nulo se desconhecido) e ``quantidade``
    o valor lido, ainda sem somar o século. ``minutos`` aceita a unidade ``0`` (só o
    SIM; nos demais sistemas ``0`` é idade não informada) e ``cem`` aceita a ``5``
    (100 anos ou mais; o SINAN não a tem e escreve os centenários como ``4100`` a
    ``4130``). ``meses_ate`` é o maior número de meses válido. ``menor_de_um_ano``
    trata ``400`` ("menor de 1 ano, unidade ignorada", SIM e SINAN) como zero anos,
    com unidade e quantidade nulas.
    """
    import polars as pl

    valida = pl.lit(False)
    for codigo, (minimo, maximo) in _FAIXAS.items():
        if (codigo == 0 and not minutos) or (codigo == 5 and not cem):
            continue
        if codigo == 3:
            maximo = meses_ate
        if codigo == 4 and not cem:
            maximo = ANOS_MAXIMO
        valida = valida | ((unidade == codigo) & quantidade.is_between(minimo, maximo))
    valida = valida.fill_null(False)
    nome = pl.when(valida).then(unidade.replace_strict(_NOMES, default=None))
    soma = pl.when(unidade == 5).then(quantidade + 100).otherwise(quantidade)
    total = pl.when(valida).then(soma).cast(pl.Int32)
    anos = (
        pl.when(~valida)
        .then(None)
        .when(unidade >= 4)
        .then(soma)
        .otherwise(0)
        .cast(pl.Int32)
    )
    # Teto de idade: 5 (100 + 30) já respeita, mas o contrato nunca vê mais que isso.
    anos = pl.when(anos <= ANOS_MAXIMO).then(anos)
    if menor_de_um_ano:
        zero = ((unidade == 4) & (quantidade == 0)).fill_null(False)
        anos = pl.when(zero).then(pl.lit(0, dtype=pl.Int32)).otherwise(anos)
    return nome.cast(pl.String), total, anos


def _tres_digitos(campo: pl.Expr) -> tuple[pl.Expr, pl.Expr]:
    """SIM: um dígito de unidade e dois de quantidade (``487`` = 87 anos)."""
    import polars as pl

    texto = _texto(campo)
    ok = texto.str.contains(r"^[0-9]{3}$")
    unidade = pl.when(ok).then(texto.str.slice(0, 1).cast(pl.Int64, strict=False))
    quantidade = pl.when(ok).then(texto.str.slice(1, 2).cast(pl.Int64, strict=False))
    return unidade, quantidade


def _quatro_posicoes(campo: pl.Expr) -> tuple[pl.Expr, pl.Expr]:
    """SINAN: ``4037`` (37 anos) ou, no antigo, a letra e três dígitos (``A037``)."""
    import polars as pl

    texto = _texto(campo)
    numerico = texto.str.contains(r"^[0-9]{4}$")
    letra = texto.str.to_uppercase().str.contains(r"^[AMDH][0-9]{3}$")
    primeiro = texto.str.slice(0, 1).str.to_uppercase()
    unidade = (
        pl.when(numerico)
        .then(primeiro.cast(pl.Int64, strict=False))
        .when(letra)
        .then(primeiro.replace_strict(_LETRAS, default=None, return_dtype=pl.Int64))
    )
    quantidade = pl.when(numerico | letra).then(
        texto.str.slice(1, 3).cast(pl.Int64, strict=False)
    )
    return unidade, quantidade


def _dois_campos(codigo: pl.Expr, valor: pl.Expr) -> tuple[pl.Expr, pl.Expr]:
    """SIH, SIA, CIH e CIHA: o código da unidade num campo e a quantidade em outro."""
    import polars as pl

    texto = _texto(codigo)
    unidade = pl.when(texto.str.contains(r"^[0-9]$")).then(
        texto.cast(pl.Int64, strict=False)
    )
    return unidade, _texto(valor).cast(pl.Int64, strict=False)


def _so_anos(campo: pl.Expr) -> pl.Expr:
    """SIA-PA e PO: três dígitos de idade em anos; ``999`` e ``998`` são ignorada."""
    import polars as pl

    texto = _texto(campo)
    valor = pl.when(texto.str.contains(r"^[0-9]{3}$")).then(
        texto.cast(pl.Int64, strict=False)
    )
    return pl.when(valor <= ANOS_MAXIMO).then(valor).cast(pl.Int32)


def _sem_quantidade_truncada(
    unidade: pl.Expr, nome: pl.Expr, total: pl.Expr, anos: pl.Expr
) -> tuple[pl.Expr, pl.Expr, pl.Expr]:
    """CIH e CIHA: anula o que ``IDADE`` truncado não diz (ver ``_IDADE_TRUNCADA``).

    A unidade fica. Dias e meses perdem a quantidade (os anos continuam 0); 100 anos ou
    mais perde a quantidade e os anos.
    """
    import polars as pl

    total = pl.when(unidade == 4).then(total)
    anos = pl.when((unidade == 5).fill_null(False)).then(None).otherwise(anos)
    return nome, total, anos.cast(pl.Int32)


def _pa_zero_ignorado(
    idade: pl.Expr, movimento: pl.Expr | None, instrumento: pl.Expr | None
) -> pl.Expr:
    """SIA-PA: ``000`` vira nulo onde é "não informada" (``_PA_ZERO_IGNORADO``)."""
    import polars as pl

    if movimento is None:
        return idade
    ignorado = (idade == 0) & _texto(movimento).is_in(_PA_ZERO_IGNORADO)
    if instrumento is not None:
        ignorado = ignorado & (_texto(instrumento).fill_null("") != "I")
    return pl.when(ignorado.fill_null(False)).then(None).otherwise(idade)


def _derivar_so_anos(
    frame: pl.DataFrame, dataset: str, col: Callable[[str], pl.Expr | None]
) -> pl.DataFrame:
    """``derivar_idade`` do SIA-PA e do PO, que só têm os anos."""
    campo = next(c for rx, c in _SO_ANOS if rx.match(dataset))
    if (expr := col(campo)) is None:
        return frame
    idade = _so_anos(expr)
    if dataset == "sia-pa":
        idade = _pa_zero_ignorado(idade, col("PA_MVM"), col("PA_DOCORIG"))
    return frame.with_columns(idade.alias(ANOS))


def derivar_idade(frame: pl.DataFrame, dataset: str | None) -> pl.DataFrame:
    """``frame`` com as colunas de idade derivadas do campo bruto de ``dataset``.

    Sem família de idade (dataset que não codifica idade) devolve ``frame`` como está.
    Se o arquivo não tem o campo (anos em que a fonte não o trazia) nada é acrescentado:
    as colunas derivadas ausentes entram como nulas pelo contrato, como qualquer
    coluna que um arquivo não traz.
    """
    import polars as pl

    fam = familia(dataset)
    if fam is None or dataset is None:
        return frame
    nomes = {c.upper(): c for c in frame.columns}

    def col(nome: str) -> pl.Expr | None:
        real = nomes.get(nome)
        return pl.col(real) if real is not None else None

    if fam == "so_anos":
        return _derivar_so_anos(frame, dataset, col)

    partes: list[tuple[pl.Expr, pl.Expr, bool]] = []  # (unidade, quantidade, cem)
    detalhado = fam == "dois_campos"
    minutos = fam == "sim"
    if fam == "sim":
        if (expr := col("IDADE")) is not None:
            partes.append((*_tres_digitos(expr), True))
    elif fam == "sinan":
        # NU_IDADE_N (4 dígitos) nos arquivos novos, NU_IDADE (letra) nos antigos.
        for campo, leitor in (
            ("NU_IDADE_N", _quatro_posicoes),
            ("NU_IDADE", _quatro_posicoes),
        ):
            if (expr := col(campo)) is not None:
                partes.append((*leitor(expr), False))
    else:
        campos = next(c for rx, c in _DOIS_CAMPOS if rx.match(dataset))
        if (cod := col(campos[0])) is not None and (val := col(campos[1])) is not None:
            partes.append((*_dois_campos(cod, val), True))
    if not partes:
        return frame

    # Primeira fonte com idade válida (``IDADE_ANOS`` não nulo, que inclui o "menor de
    # um ano, unidade ignorada"); a seguinte só vale onde a anterior é ignorada. As três
    # colunas saem da mesma fonte.
    nome = total = anos = None
    for unidade, quantidade, cem in partes:
        n, t, a = decodificar(
            unidade,
            quantidade,
            minutos=minutos,
            cem=cem,
            meses_ate=_MESES_MAXIMO_DETALHADO if detalhado else 11,
            menor_de_um_ano=not detalhado,
        )
        if dataset in _IDADE_TRUNCADA:
            n, t, a = _sem_quantidade_truncada(unidade, n, t, a)
        if nome is None or total is None or anos is None:
            nome, total, anos = n, t, a
        else:
            usa_anterior = anos.is_not_null()
            nome = pl.when(usa_anterior).then(nome).otherwise(n)
            total = pl.when(usa_anterior).then(total).otherwise(t)
            anos = pl.when(usa_anterior).then(anos).otherwise(a)
    assert nome is not None and total is not None and anos is not None
    novas = {UNIDADE: nome, QUANTIDADE: total, ANOS: anos}
    return frame.with_columns([novas[c].alias(c) for c in colunas_derivadas(dataset)])
