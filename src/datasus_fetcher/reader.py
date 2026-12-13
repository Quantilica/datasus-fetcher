"""Low-level reader and conversion functions for DATASUS microdata."""

from __future__ import annotations

import datetime
import logging
import shutil
import struct
import tempfile
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal

from .constants import (
    CODE_COLUMNS,
    DATE_COLUMNS,
    FLOAT_COLUMNS,
    INTEGER_COLUMNS,
    SENTINEL_NULLS,
    SINAN_DENG_RENAMES,
    SINAN_RENAMES,
)

if TYPE_CHECKING:
    import polars as pl

logger = logging.getLogger(__name__)

# fastdbf materializa o arquivo inteiro em ``to_arrow()`` e o pico de memória fica em
# cerca de 12x o tamanho do .dbf (medido em 2026-10-13: 529 MiB de .dbf -> 6,4 GB).
# Acima de ``2 * DBF_CHUNK_BYTES`` o arquivo é lido em pedaços desse tamanho.
DBF_CHUNK_BYTES = 32 * 2**20

# Algoritmos que o ``write_parquet`` do Polars aceita; o parâmetro do
# ``write_parquet`` daqui segue o mesmo conjunto.
ParquetCompression = Literal["zstd", "snappy", "lz4", "gzip", "brotli", "uncompressed"]

DBF_FIELD_TERMINATOR = 0x0D


@dataclass(frozen=True)
class DbfField:
    """One field descriptor of a dBASE header."""

    name: str
    type: str
    length: int
    decimals: int


def _dbf_fields(header: bytes) -> list[DbfField]:
    """Parse the field descriptors (32 bytes each, from byte 32 up to ``0x0D``)."""
    header_len = struct.unpack("<H", header[8:10])[0]
    fields = []
    pos = 32
    # Só descritores inteiros: há arquivos sem o 0x0D (ver _fix_field_displacements).
    while pos + 32 < header_len and header[pos] != DBF_FIELD_TERMINATOR:
        desc = header[pos : pos + 32]
        name = desc[:11].split(b"\0", 1)[0].decode("ascii").strip().upper()
        fields.append(DbfField(name, chr(desc[11]), desc[16], desc[17]))
        pos += 32
    return fields


def _with_field_offsets(header: bytes) -> bytes:
    """Return the header with each field's offset (bytes 12-15) filled in.

    The DATASUS .dbf files leave every field offset as zero. fastdbf reads each
    field from that offset, so every field came out read from the start of the
    record (``DT_INTER=' 1200002'``, ``VAL_TOT`` of 1.2 trillion, ``SEXO``
    empty). The offsets are the running sum of the field lengths after the
    one-byte deletion flag.

    Raises:
        ValueError: If the field lengths do not add up to the record length.
    """
    header_len, record_len = struct.unpack("<HH", header[8:12])
    fixed = bytearray(header)
    offset = 1  # byte de deleção
    pos = 32
    while pos < header_len and fixed[pos] != DBF_FIELD_TERMINATOR:
        fixed[pos + 12 : pos + 16] = struct.pack("<I", offset)
        offset += fixed[pos + 16]
        pos += 32
    if offset != record_len:
        raise ValueError(
            f"Campos somam {offset} bytes por registro, cabeçalho declara {record_len}"
        )
    return bytes(fixed)


# Registros comparados com o dbfread em cada pedaço lido pelo fastdbf.
DBF_SANITY_ROWS = 50


def _fix_field_displacements(header: bytes) -> bytes:
    """Grava nos descritores de campo o deslocamento de cada campo no registro.

    Os bytes 12-15 de cada descritor de 32 bytes são "reservados" no dBASE III, mas o
    FoxPro os usa como deslocamento do campo dentro do registro, e o fastdbf (0.5.2)
    confia neles. Os arquivos do DATASUS deixam esses bytes zerados, então o fastdbf
    lia todos os campos a partir do byte 0 do registro (o byte de deleção) e devolvia
    valores deslocados em silêncio (``DTOBITO=" 1207052"`` em vez de ``"07052022"``).
    Aqui o deslocamento é recalculado como ``1 + soma dos tamanhos anteriores`` (o
    byte 0 é o marcador de deleção), o que não altera a leitura pelo dbfread.

    Alguns arquivos (CNES-ST desde 2019-12) trazem ``0x00`` no lugar do terminador
    ``0x0D`` dos descritores, no último byte do cabeçalho; sem ele, o dbfread lê o
    início dos registros como mais um campo. O terminador é reposto.

    Args:
        header: Cabeçalho completo do .dbf (``header_len`` bytes).

    Returns:
        Cópia do cabeçalho com os deslocamentos corrigidos.
    """
    fixed = bytearray(header)
    pos = 1
    off = 32
    while off + 32 <= len(fixed) and fixed[off] != DBF_FIELD_TERMINATOR:
        fixed[off + 12 : off + 16] = struct.pack("<I", pos)
        pos += fixed[off + 16]
        off += 32
    if off == len(fixed) - 1 and fixed[off] == 0:
        fixed[off] = DBF_FIELD_TERMINATOR
    return bytes(fixed)


def _has_wrong_displacements(dbf_path: Path) -> bool:
    """Indica se os deslocamentos gravados no cabeçalho divergem do layout real."""
    with open(dbf_path, "rb") as src:
        header = src.read(32)
        if len(header) < 32:
            return False
        header_len = struct.unpack("<H", header[8:10])[0]
        src.seek(0)
        full_header = src.read(header_len)
    return _fix_field_displacements(full_header) != full_header


def _iter_dbf_chunks(
    dbf_path: Path,
    chunk_bytes: int,
    tmp_dir: Path,
    language: int | None = None,
) -> Iterator[Path]:
    """Divide um .dbf em .dbf menores (mesmo cabeçalho, menos registros).

    O formato dBASE tem cabeçalho de tamanho fixo (bytes 8-9), registros de tamanho fixo
    (bytes 10-11) e a contagem de registros nos bytes 4-7. Cada pedaço copia o cabeçalho
    com a contagem ajustada (e os deslocamentos de campo corrigidos, ver
    :func:`_fix_field_displacements`), uma fatia contígua de registros e o terminador
    ``0x1A``. Os arquivos são gravados em ``tmp_dir`` e removidos assim que o chamador
    avança.

    Args:
        dbf_path: Arquivo .dbf de origem.
        chunk_bytes: Tamanho alvo, em bytes de registros, de cada pedaço.
        tmp_dir: Pasta temporária para os pedaços.
        language: Se dado, valor gravado no byte 29 (página de código) do cabeçalho
            de cada pedaço; ``None`` mantém o do arquivo de origem.

    Yields:
        Caminho de cada pedaço, em ordem.
    """
    with open(dbf_path, "rb") as src:
        header = src.read(32)
        n_records = struct.unpack("<I", header[4:8])[0]
        header_len, record_len = struct.unpack("<HH", header[8:12])
        src.seek(0)
        full_header = _fix_field_displacements(src.read(header_len))
        if language is not None:
            full_header = _with_language(full_header, language)
        per_chunk = max(1, chunk_bytes // max(record_len, 1))
        done = 0
        index = 0
        while done < n_records:
            count = min(per_chunk, n_records - done)
            piece = tmp_dir / f"{dbf_path.stem}.{index:05d}.dbf"
            with open(piece, "wb") as out:
                out.write(full_header[:4] + struct.pack("<I", count) + full_header[8:])
                src.seek(header_len + done * record_len)
                remaining = count * record_len
                while remaining:
                    block = src.read(min(remaining, 8 * 2**20))
                    if not block:
                        raise ValueError(
                            f"{dbf_path} termina antes dos {n_records} registros"
                        )
                    out.write(block)
                    remaining -= len(block)
                out.write(b"\x1a")
            yield piece
            piece.unlink(missing_ok=True)
            done += count
            index += 1


def _read_dbf_fastdbf(dbf_path: Path) -> pl.DataFrame:
    import fastdbf
    import polars as pl

    with fastdbf.Table(str(dbf_path)).open("r") as table:
        return _normalize_frame(pl.from_arrow(table.to_arrow()))


# Byte do cabeçalho do dBASE que marca a página de código ("language driver"); 0x58 é o
# Windows ANSI Latin I (cp1252).
DBF_LANGUAGE_BYTE = 29
DBF_LANGUAGE_ANSI = 0x58

# O fastdbf decodifica o texto pela página de código do cabeçalho (byte 29): cp1252 com
# 0x58; UTF-8 com perda (``U+FFFD`` em todo byte >= 0x80) com 0x00 ou 0x35; cirílico
# (cp866/cp855: 0xE9 vira ``щ``) com 0x02 ou 0x25. Os arquivos do DATASUS trazem 0x00,
# 0x02 ou 0x58 conforme o sistema, e o texto deles é latin1. Só o cp1252 do cabeçalho
# 0x58 serve de ponte: ele difere do latin1 apenas nos bytes 0x80-0x9F, em que o cp1252
# mapeia 27 caracteres (``€``, ``‚``, ``ƒ``...) e o latin1 os controles C1 de mesmo
# código (``_latin1_text`` desfaz isso). Conferido byte a byte: os 256 valores saem
# iguais aos do dbfread em latin1 (tests/test_dbf_encoding.py).
_CP1252_TO_LATIN1: dict[str, str] = {}
for _byte in range(0x80, 0xA0):
    try:
        _char = bytes([_byte]).decode("cp1252")
    except (
        UnicodeDecodeError
    ):  # 0x81, 0x8D, 0x8F, 0x90, 0x9D: o fastdbf os deixa como C1
        continue
    _CP1252_TO_LATIN1[_char] = chr(_byte)
_CP1252_CLASS = "[" + "".join(_CP1252_TO_LATIN1) + "]"
_LATIN1_LABELS = frozenset({"latin1", "latin-1", "iso-8859-1", "iso8859-1", "l1"})
# Caractere fora do latin1: no texto lido como latin1 nunca ocorre; é a assinatura do
# U+FFFD e do cirílico de uma página de código errada.
_NOT_LATIN1 = "[^\\x00-\\xff]"


def _is_latin1(encoding: str) -> bool:
    return encoding.lower() in _LATIN1_LABELS


def _with_language(header: bytes, language: int) -> bytes:
    """Cópia do cabeçalho com o byte 29 (página de código) trocado."""
    fixed = bytearray(header)
    fixed[DBF_LANGUAGE_BYTE] = language
    return bytes(fixed)


def _read_dbf_fastdbf_ansi(dbf_path: Path) -> pl.DataFrame:
    """Lê com o fastdbf forçando a página de código cp1252 (byte 29 do cabeçalho).

    O arquivo é copiado antes, a menos que o cabeçalho já traga 0x58 (os pedaços de
    :func:`_iter_dbf_chunks` já saem assim): o original pode ser o bruto, que não se
    altera.
    """
    with open(dbf_path, "rb") as src:
        language = src.read(32)[DBF_LANGUAGE_BYTE]
    if language == DBF_LANGUAGE_ANSI:
        return _read_dbf_fastdbf(dbf_path)
    with tempfile.TemporaryDirectory(prefix="dbf-ansi-") as tmp:
        patched = Path(tmp) / dbf_path.name
        shutil.copyfile(dbf_path, patched)
        with open(patched, "r+b") as out:
            out.seek(DBF_LANGUAGE_BYTE)
            out.write(bytes([DBF_LANGUAGE_ANSI]))
        return _read_dbf_fastdbf(patched)


def _latin1_text(frame: pl.DataFrame) -> pl.DataFrame:
    """Texto lido como cp1252 passa a ser o que a leitura latin1 do dbfread daria."""
    import polars as pl

    texts = [c for c, t in frame.schema.items() if t == pl.String]
    if not texts:
        return frame
    found = frame.select(pl.col(texts).str.contains(_CP1252_CLASS).any())
    fix = [c for c in texts if found[c][0]]
    if not fix:
        return frame
    keys = list(_CP1252_TO_LATIN1)
    values = list(_CP1252_TO_LATIN1.values())
    return frame.with_columns(pl.col(fix).str.replace_many(keys, values))


def _null_like_dbfread(frame: pl.DataFrame) -> pl.DataFrame:
    """Coluna não textual sem nenhum valor vira ``Null``, como no dbfread.

    O dbfread entrega ``None`` para campo numérico, data ou lógico em branco, e o
    Polars infere ``Null`` de uma coluna só de ``None``; o fastdbf dá o tipo do campo.
    """
    import polars as pl

    empty = [
        c
        for c, t in frame.schema.items()
        if t not in (pl.String, pl.Null)
        and frame.height
        and frame[c].null_count() == frame.height
    ]
    if not empty:
        return frame
    return frame.with_columns(pl.col(empty).cast(pl.Null))


def _read_dbf_latin1(dbf_path: Path) -> pl.DataFrame:
    """Lê com o fastdbf e entrega o texto como o dbfread o entregaria em latin1.

    O texto do DATASUS é latin1, mas o byte 29 do cabeçalho não diz isso (0x00, 0x02
    ou 0x58 conforme o sistema) e o fastdbf decodifica por ele: com 0x00 todo byte
    >= 0x80 vira ``U+FFFD`` e com 0x02 vira cirílico, sem erro nem aviso. Por isso o
    arquivo é sempre lido como cp1252 (0x58) e os 27 caracteres que o cp1252 põe nos
    bytes 0x80-0x9F voltam aos controles C1 do latin1.
    """
    return _latin1_text(_read_dbf_fastdbf_ansi(dbf_path))


def _non_latin1_mismatch(frame: pl.DataFrame) -> str | None:
    """Acusa texto com caractere fora do latin1, em todas as linhas do pedaço.

    Lido como latin1, nenhum campo tem ``U+FFFD`` nem cirílico: se aparece, a
    decodificação do fastdbf não foi a esperada. Cobre o pedaço inteiro, não só as
    linhas que a checagem contra o dbfread compara.

    Returns:
        Descrição da primeira coluna afetada, ou ``None``.
    """
    import polars as pl

    texts = [c for c, t in frame.schema.items() if t == pl.String]
    if not texts:
        return None
    found = frame.select(pl.col(texts).str.contains(_NOT_LATIN1).any())
    for column in texts:
        if found[column][0]:
            return f"{column} tem caractere fora do latin1"
    return None


_EXCEL_EPOCH = datetime.date(1899, 12, 30)


def _datasus_field_parser(dbfread: Any) -> type:
    """``FieldParser`` do dbfread para os desvios de formato do DATASUS.

    - Campo ``D`` só de ``*``, espaço ou ``0``: o SINAN grava ``********`` (ou
      ``      **``) quando não há data. Vira nulo.
    - Campo ``D`` com barras (``03/03/20``, ``12/1/200``): data digitada como texto
      e cortada nos 8 bytes do campo (SINAN de 2007-2008); o ano se perdeu. Vira nulo.
    - Campo ``D`` com ano negativo (``-0010101``, SINAN-SDTA preliminar): data
      mínima usada como "sem data". Vira nulo.
    - Campo ``D`` com 5 dígitos (``42664   ``, SINAN-SDTA 2016): número de série de
      data do Excel (dias desde 30/12/1899), convertido para a data.
    - Campo ``N``/``F`` com aspas, ``$`` ou espaço não separável antes do número
      (``"14.35``, ``$ 2.55``, SIA-PA de 2000): o número é lido sem eles.
    - Campo ``N``/``F`` só com letras (``E`` no ``AGENTE_ET1`` do SINAN-SDTA): vira
      nulo.

    O dbfread e o fastdbf recusam o arquivo inteiro nesses casos. Outros valores
    inválidos seguem erro.
    """

    class _DatasusFieldParser(dbfread.FieldParser):
        def parseD(self, field, data):  # noqa: N802 - nome do dbfread
            try:
                return super().parseD(field, data)
            except ValueError:
                stripped = data.strip()
                if not data.strip(b" *0") or b"/" in data or stripped[:1] == b"-":
                    return None
                if len(stripped) == 5 and stripped.isdigit():
                    return _EXCEL_EPOCH + datetime.timedelta(days=int(stripped))
                raise

        def parseN(self, field, data):  # noqa: N802 - nome do dbfread
            try:
                return super().parseN(field, data)
            except ValueError:
                cleaned = data.translate(None, b'"$\xa0').strip()
                if cleaned.isalpha():
                    return None
                if cleaned == data.strip():
                    raise
                return super().parseN(field, cleaned)

        parseF = parseN  # noqa: N815 - nome do dbfread

    return _DatasusFieldParser


def _read_dbf_dbfread(dbf_path: Path, encoding: str) -> pl.DataFrame:
    """Lê um .dbf com dbfread (Python puro): lento e pesado, mas tolerante."""
    import polars as pl

    try:
        import dbfread
    except ImportError as err:
        raise ImportError(
            "Leitura de arquivos DBF requer extras de análise: "
            "uv add 'datasus-fetcher[analysis]' "
            "--index https://index.quantilica.com/simple/"
        ) from err

    table = dbfread.DBF(
        str(dbf_path),
        encoding=encoding,
        ignore_missing_memofile=True,
        char_decode_errors="replace",
        parserclass=_datasus_field_parser(dbfread),
    )
    # Mesmo formato do fastdbf: nomes em maiúsculas e coluna ``_deleted``. O dbfread já
    # descarta os registros deletados, então a coluna é sempre falsa.
    cols: dict[str, list] = {field.name: [] for field in table.fields}
    for rec in table:
        for k, v in rec.items():
            cols[k].append(v)
    if not cols or all(len(v) == 0 for v in cols.values()):
        return pl.DataFrame()
    frame = pl.DataFrame(
        {name.upper(): values for name, values in cols.items()},
        infer_schema_length=None,
    )
    return frame.with_columns(pl.lit(False).alias("_deleted"))


def _same_value(a: Any, b: Any) -> bool:
    """Compara um valor do fastdbf com o do dbfread, tolerando tipo e espaços."""
    import datetime as dt
    from decimal import Decimal

    if a is None or b is None:
        return (a is None or a == "") and (b is None or b == "")
    if isinstance(a, int | float | Decimal) and isinstance(b, int | float | Decimal):
        return float(a) == float(b)
    if isinstance(a, dt.date) or isinstance(b, dt.date):
        return a == b
    return str(a).strip() == str(b).strip()


def _fastdbf_mismatch(
    frame: pl.DataFrame, piece: Path, encoding: str, rows: int
) -> str | None:
    """Confere as primeiras ``rows`` linhas do fastdbf contra o dbfread.

    Barato (o dbfread lê os registros sob demanda) e pega deslocamento de colunas,
    que não levanta exceção. Registros deletados são ignorados nos dois lados.

    Returns:
        Descrição da primeira divergência, ou ``None`` se tudo bate.
    """
    from itertools import islice

    try:
        import dbfread
    except ImportError:
        return None

    table = dbfread.DBF(
        str(piece),
        encoding=encoding,
        ignore_missing_memofile=True,
        char_decode_errors="replace",
    )
    try:
        reference = list(islice(iter(table), rows))
    except Exception as exc:  # o dbfread também não lê: nada a comparar
        logger.debug("dbfread falhou na checagem de %s (%s)", piece.name, exc)
        return None
    sample = frame
    if "_deleted" in frame.columns:
        sample = frame.filter(~frame["_deleted"].fill_null(False))
    sample = sample.head(len(reference))
    if sample.height != len(reference):
        return f"{sample.height} linhas no fastdbf, {len(reference)} no dbfread"
    for field in table.field_names:
        name = field.upper()
        if name not in sample.columns:
            return f"coluna {name} ausente no fastdbf"
        values = sample[name].to_list()
        for i, (got, rec) in enumerate(zip(values, reference, strict=True)):
            if not _same_value(got, rec[field]):
                return f"{name}[{i}]: fastdbf={got!r} dbfread={rec[field]!r}"
    return None


def _exact_decimals(frame: pl.DataFrame, fields: list[DbfField]) -> pl.DataFrame:
    """Turn numeric fields with decimal places into exact ``Decimal`` columns.

    Both backends parse ``N``/``F`` fields with decimals into ``Float64``. The
    shortest text of each float is the decimal written in the file (fields
    have at most 20 characters), so it is cast to ``Decimal(length, decimals)``
    through that text, never through the binary value.

    Raises:
        ValueError: If a value does not fit the declared field size.
    """
    import polars as pl

    for field in fields:
        if field.type not in "NF" or not field.decimals or field.name not in frame:
            continue
        text = pl.col(field.name).cast(pl.Float64).round(field.decimals).cast(pl.String)
        dtype = pl.Decimal(precision=min(field.length, 38), scale=field.decimals)
        try:
            frame = frame.with_columns(text.cast(dtype, strict=True).alias(field.name))
        except pl.exceptions.InvalidOperationError:
            # O texto cabe no campo, mas não na precisão declarada: "3415.0" num
            # N(6,3) (PESO do SINAN). A escala é mantida; só a precisão cresce.
            wide = pl.Decimal(precision=38, scale=field.decimals)
            try:
                frame = frame.with_columns(
                    text.cast(wide, strict=True).alias(field.name)
                )
            except pl.exceptions.InvalidOperationError as exc:
                raise ValueError(
                    f"Valor fora do tamanho declarado no cabeçalho: {exc}"
                ) from exc
    return frame


def _read_dbf_piece(
    piece: Path, encoding: str, sanity_rows: int = DBF_SANITY_ROWS
) -> pl.DataFrame:
    """Lê um .dbf (ou um pedaço dele) com fastdbf e, se falhar, com dbfread.

    Um campo numérico com lixo (por exemplo ``"2165198310000EP3170"`` num SIA-PA)
    faz o fastdbf levantar ``DbfFormatError``. Como o fallback vale só para o
    pedaço que falhou, o custo do dbfread fica limitado a ele. Erros silenciosos
    também caem no dbfread: o texto do pedaço inteiro é conferido contra a
    codificação (em latin1, caractere fora do latin1 é decodificação errada) e as
    primeiras ``sanity_rows`` linhas do fastdbf são comparadas com as do dbfread; se
    divergirem, o pedaço é relido com o dbfread e um aviso é registrado.

    Com ``encoding`` latin1 o fastdbf lê sempre como cp1252, ver
    :func:`_read_dbf_latin1`: a página de código do cabeçalho não é confiável.
    """
    latin1 = _is_latin1(encoding)
    with open(piece, "rb") as src:
        head = src.read(32)
        header_len = struct.unpack("<H", head[8:10])[0]
        fields = _dbf_fields(head + src.read(header_len - 32))
    try:
        frame = _read_dbf_latin1(piece) if latin1 else _read_dbf_fastdbf(piece)
    except Exception as exc:
        logger.debug("fastdbf falhou em %s (%s), usando dbfread", piece.name, exc)
        frame = _read_dbf_dbfread(piece, encoding)
    else:
        mismatch = _non_latin1_mismatch(frame) if latin1 else None
        if mismatch is None and sanity_rows > 0:
            mismatch = _fastdbf_mismatch(frame, piece, encoding, sanity_rows)
        if mismatch is not None:
            del frame  # libera a primeira leitura antes da segunda
            logger.warning(
                "fastdbf divergiu do dbfread em %s (%s); usando dbfread",
                piece.name,
                mismatch,
            )
            frame = _read_dbf_dbfread(piece, encoding)
    return _exact_decimals(frame, fields)


def _dbf_frames(
    src: Path, encoding: str, chunk_bytes: int | None
) -> Iterator[pl.DataFrame]:
    """Gera os DataFrames brutos de um .dbf (um só, ou um por pedaço).

    Arquivos pequenos com deslocamentos de campo zerados no cabeçalho (o caso do
    DATASUS) passam por uma cópia temporária única com o cabeçalho corrigido, pois o
    fastdbf lê os campos nas posições gravadas ali.
    """
    size = src.stat().st_size
    if chunk_bytes is None or size <= 2 * chunk_bytes:
        if not _has_wrong_displacements(src):
            yield _read_dbf_piece(src, encoding)
            return
        chunk_bytes = max(size, 1)
    with tempfile.TemporaryDirectory(prefix="dbf-chunks-") as tmp:
        # Os pedaços são cópias nossas: o byte 29 já sai 0x58 e a leitura não recopia.
        language = DBF_LANGUAGE_ANSI if _is_latin1(encoding) else None
        for piece in _iter_dbf_chunks(src, chunk_bytes, Path(tmp), language):
            yield _read_dbf_piece(piece, encoding)


def _normalize_frame(result: pl.DataFrame | pl.Series) -> pl.DataFrame:
    """Normalizar o retorno de backends Arrow para DataFrame.

    Versões novas do fastdbf devolvem ``StructArray`` em ``to_arrow()``, e
    ``pl.from_arrow`` converte para ``Series`` de structs (uma linha lógica
    por registro, sem ``.columns``) em vez de ``DataFrame``. Sem isso,
    ``wrangle_datasus`` explode com ``'Series' object has no attribute
    'columns'`` só no ambiente com deps latest (CI conjunto), nunca no
    workspace pinnado.

    Args:
        result: Saída de ``pl.from_arrow`` (DataFrame ou Series).

    Returns:
        DataFrame com uma coluna por campo (unnest no caso struct).
    """
    import polars as pl

    if isinstance(result, pl.DataFrame):
        return result
    frame = result.to_frame()
    if result.dtype == pl.Struct:
        frame = frame.unnest(result.name)
    return frame


def decompress_dbc(dbc_path: Path | str, dbf_path: Path | str | None = None) -> Path:
    """Decompress a .dbc file (PKWARE DCL implode) to a .dbf file.

    Uses the native Rust extension (_datasus_dbc), running at native CPU speed
    and releasing the Python GIL during decompression.

    Args:
        dbc_path: Path to the input .dbc file.
        dbf_path: Path for the output .dbf file. If None, uses the same path
            with a '.dbf' extension.

    Returns:
        Path to the decompressed .dbf file.
    """
    from . import _datasus_dbc

    src = Path(dbc_path)
    if not src.exists():
        raise FileNotFoundError(f"Arquivo .dbc não encontrado: {src}")

    if dbf_path is None:
        dest = src.with_suffix(".dbf")
    else:
        dest = Path(dbf_path)

    dest.parent.mkdir(parents=True, exist_ok=True)
    logger.debug("Descompactando %s -> %s via Rust nativo", src, dest)
    _datasus_dbc.decompress(str(src), str(dest))
    return dest


def iter_dbf_frames(
    dbf_path: Path | str,
    encoding: str = "latin1",
    chunk_bytes: int | None = DBF_CHUNK_BYTES,
    transform: Callable[[pl.DataFrame], pl.DataFrame] | None = None,
) -> Iterator[pl.DataFrame]:
    """Os pedaços de um .dbf, um DataFrame por vez, já com ``transform`` aplicado.

    É o que :func:`read_dbf` junta: cada pedaço (``chunk_bytes`` de registros) sai
    como um DataFrame compacto, e os sem colunas (``transform`` devolveu vazio) ficam
    de fora. Quem só precisa gravar o arquivo (o lake) consome um pedaço de cada vez
    e o pico de memória não cresce com o tamanho do .dbf.
    """
    src = Path(dbf_path)
    if not src.exists():
        raise FileNotFoundError(f"Arquivo .dbf não encontrado: {src}")
    for raw in _dbf_frames(src, encoding, chunk_bytes):
        frame = transform(raw) if transform is not None else raw
        if frame.width:
            # Compacta os buffers de texto do pedaço (as visões do Polars guardam os
            # buffers das etapas anteriores): o pico cai cerca de um quinto.
            yield frame.rechunk()


def iter_dbc_frames(
    dbc_path: Path | str,
    encoding: str = "latin1",
    dataset: str | None = None,
    lowercase: bool = True,
    extra_columns: dict[str, Any] | None = None,
) -> Iterator[pl.DataFrame]:
    """Os pedaços de um .dbc descomprimido e limpo (``wrangle_datasus``).

    O .dbf intermediário fica num temporário que some quando o gerador termina ou é
    fechado.
    """
    src = Path(dbc_path)

    def wrangle(frame: pl.DataFrame) -> pl.DataFrame:
        return wrangle_datasus(
            frame,
            dataset=dataset,
            lowercase=lowercase,
            extra_columns=extra_columns,
        )

    with tempfile.NamedTemporaryFile(suffix=".dbf", delete=False) as tmp:
        tmp_path = Path(tmp.name)
    try:
        decompress_dbc(src, tmp_path)
        yield from iter_dbf_frames(tmp_path, encoding, DBF_CHUNK_BYTES, wrangle)
    finally:
        tmp_path.unlink(missing_ok=True)


def read_dbf(
    dbf_path: Path | str,
    encoding: str = "latin1",
    chunk_bytes: int | None = DBF_CHUNK_BYTES,
    transform: Callable[[pl.DataFrame], pl.DataFrame] | None = None,
) -> pl.DataFrame:
    """Read a .dbf file into a Polars DataFrame.

    Tries fastdbf (Rust + Apache Arrow) first, falling back to dbfread (pure
    Python) for maximum portability. fastdbf reads each field at the displacement
    stored in its descriptor, which DATASUS files leave zeroed; the header is
    rewritten with the real displacements in a temporary copy before fastdbf sees
    it, and the first rows of every piece are checked against dbfread (a mismatch
    logs a warning and rereads the piece with dbfread). fastdbf builds the whole
    Arrow table at once and peaks at roughly 12x the .dbf size in memory, so files
    larger than ``2 * chunk_bytes`` are read in pieces of about ``chunk_bytes`` and
    concatenated; the peak then follows the chunk plus the final DataFrame. The
    fallback is per piece: one malformed record only sends its own piece to dbfread.

    Args:
        dbf_path: Path to the .dbf file.
        encoding: Character encoding for text fields (defaults to 'latin1').
        chunk_bytes: Piece size, in bytes of records, for the fastdbf path.
            ``None`` reads the whole file at once.
        transform: Optional function applied to each raw piece before the pieces
            are concatenated (for example ``wrangle_datasus``). Typing each piece
            early keeps the peak well below an all-string frame of the whole file.

    Returns:
        polars.DataFrame containing the raw records.

    Raises:
        ImportError: If analytics dependencies are not installed.
        FileNotFoundError: If the .dbf file does not exist.
    """
    import polars as pl

    src = Path(dbf_path)
    if not src.exists():
        raise FileNotFoundError(f"Arquivo .dbf não encontrado: {src}")

    frames = list(iter_dbf_frames(src, encoding, chunk_bytes, transform))
    if not frames:
        # Arquivo sem registros (o DATASUS publica meses vazios): zero linhas, mas
        # com as colunas do cabeçalho e os tipos que os leitores dariam a elas.
        empty = _empty_frame(src)
        return transform(empty) if transform is not None else empty
    if len(frames) == 1:
        return frames[0]
    # Sem ``rechunk``: juntar copiaria o arquivo inteiro, e o Parquet gravado de um
    # quadro em vários pedaços tem os mesmos bytes.
    return pl.concat(frames, how="diagonal_relaxed", rechunk=False)


def _empty_frame(dbf_path: Path) -> pl.DataFrame:
    """DataFrame sem linhas com os campos declarados no cabeçalho do .dbf.

    Os tipos seguem o que o fastdbf e o :func:`_exact_decimals` produzem para um
    arquivo com registros: ``C`` texto, ``N`` sem casas ``Int64``, ``N``/``F`` com
    casas ``Decimal``, ``F`` sem casas ``Float64``, ``D`` data e ``L`` booleano,
    mais a coluna ``_deleted``.
    """
    import polars as pl

    with open(dbf_path, "rb") as src:
        head = src.read(32)
        header_len = struct.unpack("<H", head[8:10])[0]
        fields = _dbf_fields(head + src.read(header_len - 32))
    schema = {}
    for field in fields:
        if field.type in "NF" and field.decimals:
            dtype = pl.Decimal(precision=min(field.length, 38), scale=field.decimals)
        elif field.type == "N":
            dtype = pl.Int64
        elif field.type == "F":
            dtype = pl.Float64
        elif field.type == "D":
            dtype = pl.Date
        elif field.type == "L":
            dtype = pl.Boolean
        else:
            dtype = pl.String
        schema[field.name] = dtype
    schema["_deleted"] = pl.Boolean  # como o fastdbf (e _read_dbf_dbfread) entregam
    return pl.DataFrame(schema=schema)


# Datasets cujas datas de 8 dígitos são DDMMAAAA (as do SIM ficam texto, ver constants).
DDMMYYYY_DATASETS = frozenset({"resp"})


def _parse_date(expr: pl.Expr, dataset: str | None) -> pl.Expr:
    """Data de um campo texto, pelo formato que o DATASUS usa em cada caso.

    - 8 dígitos: ``AAAAMMDD`` (``DDMMAAAA`` nos ``DDMMYYYY_DATASETS``);
    - 6 dígitos no SIH (até meados dos anos 1990): ``AAMMDD``;
    - 6 dígitos nos demais (competência do SIA-PS, SIA-SAD, SISPRENATAL): ``AAAAMM``,
      lido como o dia 1º do mês;
    - 10 caracteres com barras: ``DD/MM/AAAA`` (``DT_NASC`` do SIA-PO).

    O que não casar vira nulo aqui, e a checagem estrita de ``wrangle_datasus``
    transforma isso em erro.
    """
    import polars as pl

    text = expr.cast(pl.String)
    size = text.str.len_chars()
    eight = "%d%m%Y" if dataset in DDMMYYYY_DATASETS else "%Y%m%d"
    if dataset is not None and dataset.startswith("sih"):
        six = text.str.to_date("%y%m%d", strict=False)
    else:
        six = (text + "01").str.to_date("%Y%m%d", strict=False)
    return (
        pl.when(size == 8)
        .then(text.str.to_date(eight, strict=False))
        .when(size == 6)
        .then(six)
        .when(size == 10)
        .then(text.str.to_date("%d/%m/%Y", strict=False))
        .otherwise(None)
    )


# Dengue reintroduzida no Brasil em 1981-1982 (Boa Vista): antes disso não há
# dengue anterior a registrar.
_FIRST_DENGUE_YEAR = 1981


def _plausible_previous_dengue(frame: pl.DataFrame) -> pl.DataFrame:
    """Anula o ano da dengue anterior fora de 1981 até o ano da notificação.

    São erros de digitação sem leitura possível (``11`` virando 2011 num arquivo
    de 2002, ``1``, ``200``). O teto é ``NU_ANO`` (ano da notificação) ou, sem ele,
    o ano de ``DT_NOTIFIC``.
    """
    import polars as pl

    names = {c.upper(): c for c in frame.columns}
    target = names.get("ANO_DENGUE_ANTERIOR")
    if target is None:
        return frame
    caps = []
    if "NU_ANO" in names:
        caps.append(pl.col(names["NU_ANO"]).cast(pl.Int64, strict=False))
    if "DT_NOTIFIC" in names and frame.schema[names["DT_NOTIFIC"]] == pl.Date:
        caps.append(pl.col(names["DT_NOTIFIC"]).dt.year().cast(pl.Int64))
    value = pl.col(target)
    ok = value >= _FIRST_DENGUE_YEAR
    if caps:
        ok = ok & (value <= pl.coalesce(caps).fill_null(value))
    return frame.with_columns(pl.when(ok).then(value).otherwise(None).alias(target))


def _column_renames(dataset: str | None) -> dict[str, str]:
    """Colunas renomeadas por terem o nome de uma partição (ver constants)."""
    if dataset is None or not dataset.startswith("sinan"):
        return {}
    if dataset.startswith("sinan-deng"):
        return {**SINAN_RENAMES, **SINAN_DENG_RENAMES}
    return dict(SINAN_RENAMES)


def wrangle_datasus(
    df: pl.DataFrame,
    dataset: str | None = None,
    lowercase: bool = True,
    extra_columns: dict[str, Any] | None = None,
) -> pl.DataFrame:
    """Apply canonical wrangling rules to raw DATASUS DataFrames.

    - Trims whitespace from string columns.
    - Converts legacy sentinel values ("", "NA", "999999", etc.) to null.
    - Preserves administrative/diagnostic and categorical code columns as
      clean strings with leading zeros.
    - Parses YYYYMMDD date columns (``DATE_COLUMNS``) to pl.Date. Columns
      that already arrive as dates (``D`` fields of the .dbf, as in the SINAN)
      are kept; datetimes are truncated to the date. The SIM DDMMYYYY date
      fields stay as text: some are partial (see constants).
    - Keeps exact ``Decimal`` monetary columns (numeric DBF fields with
      decimals, see ``read_dbf``); text monetary columns become pl.Float64.
    - Converts counts to pl.Int64 (letters-only values, typing garbage, become null).
    - Renames SINAN columns named like a lake partition (``UF`` becomes
      ``UF_HOSPITAL``; in dengue, ``ANO`` becomes ``ANO_DENGUE_ANTERIOR``).
    - Lowercases column names for modern analytical querying.
    - Appends optional partition metadata columns (e.g. uf, ano, mes).

    Conversions are strict: a value that is not a sentinel and does not parse
    raises ``ValueError`` (naming the column and showing examples) instead of
    becoming null.

    Args:
        df: Input raw Polars DataFrame.
        dataset: Dataset identifier (e.g. 'sih-rd', 'sim-do') for specialized
            schema logic.
        lowercase: Whether to convert all column names to lowercase.
        extra_columns: Optional dictionary of literal columns to add
            (e.g. partition keys).

    Returns:
        Cleaned and strictly typed Polars DataFrame.

    Raises:
        ValueError: If a date, monetary or count value does not parse.
    """
    import polars as pl

    if df.is_empty():
        return df

    renames = _column_renames(dataset)
    if renames:
        df = df.rename(
            {c: renames[c.upper()] for c in df.columns if c.upper() in renames}
        )

    exprs: list[pl.Expr] = []
    cleaned: dict[str, pl.Expr] = {}  # coluna de entrada -> valor já limpo
    converted: dict[str, str] = {}  # coluna de saída -> coluna de entrada
    sentinels = list(SENTINEL_NULLS)

    for col in df.columns:
        u_col = col.upper()
        expr = pl.col(col)
        dtype = df[col].dtype

        # Sanitizar strings e sentinelas
        if dtype == pl.String:
            expr = expr.str.strip_chars()
            # replace é cerca de 2x mais rápido que when/is_in para o mesmo resultado.
            expr = expr.replace(sentinels, None)
        cleaned[col] = expr
        target_name = col.lower() if lowercase else col

        if u_col in CODE_COLUMNS:
            # Preservar estritamente como string UTF-8 limpa
            expr = expr.cast(pl.String)
        elif u_col in DATE_COLUMNS:
            if dtype == pl.Date or dtype == pl.Null:
                # Campo tipo D do .dbf (SINAN): o leitor já entrega data.
                expr = expr.cast(pl.Date)
            elif isinstance(dtype, pl.Datetime):
                expr = expr.dt.date()
            else:
                # Zero numa coluna de data numérica (DT_DIGITA do SINAN-SDTA
                # preliminar) é "sem data".
                expr = (
                    pl.when(expr.cast(pl.String).str.contains(r"^0+$"))
                    .then(None)
                    .otherwise(expr)
                )
                cleaned[col] = expr
                expr = _parse_date(expr, dataset)
                converted[target_name] = col
        elif u_col in FLOAT_COLUMNS:
            if isinstance(dtype, pl.Decimal):
                pass  # já exato (read_dbf)
            elif dtype == pl.String:
                expr = expr.str.replace(",", ".").cast(pl.Float64, strict=False)
                converted[target_name] = col
            else:
                expr = expr.cast(pl.Float64)
        elif u_col in INTEGER_COLUMNS:
            if dtype == pl.String:
                # Sem nenhum dígito ("EA", ".." no ANO do SINAN-DENG) é lixo de
                # digitação, não um número em outro formato: vira nulo. O ponto
                # final solto ("4.") sai.
                expr = (
                    pl.when(~expr.str.contains(r"\d"))
                    .then(None)
                    .otherwise(expr.str.strip_suffix("."))
                )
                cleaned[col] = expr
            digits = expr.cast(pl.String).str.strip_chars().str.len_chars()
            expr = expr.cast(pl.Int64, strict=False)
            if u_col == "ANO_DENGUE_ANTERIOR":
                # O SINAN Windows grava esse ano às vezes com 2 dígitos ("01",
                # "99"): até 50 é 20xx, acima, 19xx. O que cair fora de 1981 até
                # o ano da notificação é anulado depois (_plausible_previous_dengue).
                two = digits == 2
                expr = (
                    pl.when(two & (expr <= 50))
                    .then(expr + 2000)
                    .when(two)
                    .then(expr + 1900)
                    .otherwise(expr)
                )
            converted[target_name] = col

        exprs.append(expr.alias(target_name))

    result = df.select(exprs)

    # Conversão estrita: o que não era nulo (nem sentinela) e virou nulo é erro.
    if converted:
        # Só as colunas convertidas: limpar as demais de novo não serve à checagem.
        sources = list(dict.fromkeys(converted.values()))
        before = df.select([cleaned[source].alias(source) for source in sources])
        problems = []
        for target, source in converted.items():
            lost = before[source].is_not_null() & result[target].is_null()
            if lost.any():
                examples = before.filter(lost)[source].unique().head(5).to_list()
                problems.append(
                    f"{source}: {int(lost.sum())} valor(es), ex. {examples}"
                )
        if problems:
            raise ValueError("Valores fora do formato esperado: " + "; ".join(problems))

    result = _plausible_previous_dengue(result)

    # Descartar registros marcados como deletados no formato dBase
    del_cols = [c for c in result.columns if c.lower() == "_deleted"]
    if del_cols:
        del_c = del_cols[0]
        if result[del_c].dtype == pl.Boolean:
            result = result.filter(~pl.col(del_c))
        result = result.drop(del_c)

    if extra_columns:
        extra_exprs = [
            pl.lit(val).alias(k.lower() if lowercase else k)
            for k, val in extra_columns.items()
            if (k.lower() if lowercase else k) not in result.columns
        ]
        if extra_exprs:
            result = result.with_columns(extra_exprs)

    return result


def read_dbc(
    dbc_path: Path | str,
    keep_dbf: bool = False,
    encoding: str = "latin1",
    clean: bool = True,
    dataset: str | None = None,
    lowercase: bool = True,
    extra_columns: dict[str, Any] | None = None,
) -> pl.DataFrame:
    """Decompress, read, and optionally wrangle a .dbc file directly into a DataFrame.

    Args:
        dbc_path: Path to the .dbc file.
        keep_dbf: If True, keeps the intermediate decompressed .dbf file.
        encoding: Character encoding for text fields.
        clean: If True, applies canonical wrangle_datasus transformations.
        dataset: Dataset identifier for specialized rules.
        lowercase: Whether to lowercase column names.
        extra_columns: Optional literal columns to append (e.g. partition keys).

    Returns:
        Loaded (and wrangled) Polars DataFrame.
    """
    src = Path(dbc_path)

    def wrangle(frame: pl.DataFrame) -> pl.DataFrame:
        return wrangle_datasus(
            frame,
            dataset=dataset,
            lowercase=lowercase,
            extra_columns=extra_columns,
        )

    transform = wrangle if clean else None
    if keep_dbf:
        dbf_path = decompress_dbc(src)
        return read_dbf(dbf_path, encoding=encoding, transform=transform)

    with tempfile.NamedTemporaryFile(suffix=".dbf", delete=False) as tmp:
        tmp_path = Path(tmp.name)
    try:
        decompress_dbc(src, tmp_path)
        return read_dbf(tmp_path, encoding=encoding, transform=transform)
    finally:
        if tmp_path.exists():
            tmp_path.unlink()


def write_parquet(
    df: pl.DataFrame,
    dest_path: Path | str,
    compression: ParquetCompression = "zstd",
    source_path: Path | str | None = None,
) -> Path:
    """Save a Polars DataFrame to a Parquet file atomically with metadata.

    When ``source_path`` is given (or a ``.manifest.json`` sidecar exists next
    to the raw file), the ``quantilica.*`` provenance keys are injected into
    the Parquet file-level metadata.

    Args:
        df: Polars DataFrame to save.
        dest_path: Destination path for the Parquet file.
        compression: Compression algorithm ('zstd', 'snappy', 'lz4', 'uncompressed').
        source_path: Raw .dbc/.dbf whose ``.manifest.json`` sidecar provides
            the provenance. Defaults to None (no provenance recorded).

    Returns:
        Path to the saved Parquet file.
    """
    dest = Path(dest_path)
    dest.parent.mkdir(parents=True, exist_ok=True)
    metadata: dict[str, str] = {}
    if source_path is not None:
        try:
            from quantilica.analytics.writer import manifest_to_metadata
            from quantilica.core.manifests import read_manifest_sidecar
        except ImportError:  # quantilica-analytics ausente: sem proveniência
            logger.debug("quantilica-analytics ausente; sem metadados quantilica.*")
        else:
            metadata.update(manifest_to_metadata(read_manifest_sidecar(source_path)))
    df.write_parquet(
        dest,
        compression=compression,
        statistics=True,
        metadata=metadata or None,
    )
    logger.debug("Parquet salvo em %s (%d linhas)", dest, len(df))
    return dest
