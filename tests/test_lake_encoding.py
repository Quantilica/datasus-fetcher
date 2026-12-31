"""O texto acentuado chega certo ao lake: caminho em memória, em fluxo e a revisão."""

import json
import struct
from pathlib import Path

import pytest

pl = pytest.importorskip("polars")
pytest.importorskip("fastdbf")
pytest.importorskip("dbfread")
pytest.importorskip("quantilica.analytics.lake")
pytest.importorskip("duckdb")
pq = pytest.importorskip("pyarrow.parquet")

from quantilica.analytics.lake import check_dataset, scan_dataset  # noqa: E402

import datasus_fetcher.lake as lake_module  # noqa: E402
from datasus_fetcher import _decode_pool, lake_bases, lake_contratos  # noqa: E402
from datasus_fetcher.idade import _IDADE_TRUNCADA  # noqa: E402
from datasus_fetcher.lake import (  # noqa: E402
    DATASETS_REVISAO_1,
    REVISAO_DO_CONVERSOR,
    SOURCE_ID,
    converter,
)


@pytest.fixture(autouse=True)
def _sem_contrato(monkeypatch: pytest.MonkeyPatch) -> None:
    """Estes testes usam fixtures genéricos/DOAC1996 em nomes de vários datasets."""
    monkeypatch.setattr(lake_module, "contrato", lambda _dataset_id: None)
    monkeypatch.setattr(lake_bases, "contrato", lambda _dataset_id: None)
    monkeypatch.setattr(lake_contratos, "contrato", lambda _dataset_id: None)


def _member(path: Path, rows: list[bytes], language: int) -> Path:
    """.dbf com ``AUD_JUST`` C(24) e ``VAL_TOT`` N(5), deslocamentos zerados."""
    fields = [(b"AUD_JUST", b"C", 24), (b"VAL_TOT", b"N", 5)]
    descriptors = b"".join(
        n.ljust(11, b"\0") + k + b"\0" * 4 + bytes([ln, 0]) + b"\0" * 14
        for n, k, ln in fields
    )
    header_len = 32 + len(descriptors) + 1
    record_len = 1 + sum(f[2] for f in fields)
    head = struct.pack("<BBBBIHH", 3, 24, 1, 1, len(rows), header_len, record_len)
    head += b"\0" * 17 + bytes([language]) + b"\0\0"
    records = b"".join(b" " + t.ljust(24) + b"1".rjust(5) for t in rows)
    path.write_bytes(head + descriptors + b"\r" + records + b"\x1a")
    return path


# Depois da linha 50 (a checagem das primeiras linhas contra o dbfread não chega lá).
ROWS = (
    [f"sem acento {i}".encode() for i in range(80)]
    + [b"INFORMA\x80AO", b"T\x82CNICA", b"INTERNA\x87aO", b"J\xa0", b"Paran\xa0"]
    + [b"fim"] * 20
)
ESPERADO = {
    0x02: ["INFORMAÇAO", "TéCNICA", "INTERNAçaO", "Já", "Paraná"],
    # em latin1 o 0xA0 é o espaço inseparável e o ``wrangle_datasus`` apara o texto
    0x00: ["INFORMA\x80AO", "T\x82CNICA", "INTERNA\x87aO", "J", "Paran"],
}


@pytest.mark.parametrize("language", [0x02, 0x00])
def test_o_acento_depois_da_linha_50_chega_ao_parquet_em_memoria_e_em_fluxo(
    tmp_path: Path, language
):
    path = _member(tmp_path / "x.dbf", ROWS, language)
    frame = _decode_pool.decode_frame(path, "sih-rd")
    assert frame["aud_just"][80:85].to_list() == ESPERADO[language]
    assert not any("�" in v for v in frame["aud_just"])

    em_memoria = tmp_path / "memoria.parquet"
    em_fluxo = tmp_path / "fluxo.parquet"
    _decode_pool.write_member_parquet(frame, em_memoria)
    assert _decode_pool.stream_member_parquet(path, "sih-rd", em_fluxo)
    assert pl.read_parquet(em_fluxo).equals(pl.read_parquet(em_memoria))
    assert pl.read_parquet(em_fluxo)["aud_just"][80:85].to_list() == ESPERADO[language]


def test_o_pool_decodifica_em_processo_filho_com_a_pagina_do_byte_29(tmp_path: Path):
    path = _member(tmp_path / "x.dbf", ROWS, 0x02)
    out = tmp_path / "filho.parquet"
    _decode_pool.write_member(path, "sih-rd", out)
    assert pl.read_parquet(out)["aud_just"][80:85].to_list() == ESPERADO[0x02]


def _footer_revision(lake: Path, dataset: str | None = None) -> set[int]:
    revs = set()
    root = lake / SOURCE_ID / dataset if dataset else lake / SOURCE_ID
    for parquet in root.rglob("*.parquet"):
        meta = pq.read_metadata(parquet).metadata or {}
        members = meta.get(b"quantilica.members")
        if members:
            revs |= {
                int(m.get("converter_revision", 0))
                for m in json.loads(members).values()
            }
        else:
            revs.add(int(meta.get(b"quantilica.converter_revision", 0)))
    return revs


def _parquets(lake: Path, dataset: str) -> dict[str, int]:
    """``{caminho relativo: mtime_ns}`` dos Parquets de um dataset."""
    root = lake / SOURCE_ID / dataset
    return {
        str(p.relative_to(root)): p.stat().st_mtime_ns for p in root.rglob("*.parquet")
    }


def _colunas(lake: Path, dataset: str) -> set[str]:
    """Os nomes de coluna dos Parquets de um dataset."""
    root = lake / SOURCE_ID / dataset
    return {c for p in root.rglob("*.parquet") for c in pq.read_schema(p).names}


def _membros(lake: Path, dataset: str) -> set[str]:
    """As chaves dos brutos que o rodapé dos Parquets de um dataset lista."""
    root = lake / SOURCE_ID / dataset
    membros: set[str] = set()
    for p in root.rglob("*.parquet"):
        rodape = pq.read_metadata(p).metadata or {}
        membros |= set(json.loads(rodape[b"quantilica.members"]))
    return membros


FIXTURES = Path(__file__).parent / "fixtures"
#: Um bruto de um dataset afetado e um de um não afetado.
AFETADO = ("DOAC1996.dbc", "sim-do-cid10")
NAO_AFETADO = ("PNAL1201.dbc", "sisprenatal-pn")


def _raw(tmp_path: Path) -> Path:
    raw = tmp_path / "raw"
    raw.mkdir()
    for nome, dataset in (AFETADO, NAO_AFETADO):
        (raw / dataset).mkdir()
        (raw / dataset / nome).write_bytes((FIXTURES / nome).read_bytes())
    return raw


#: Os ids fixos da revisão 1 (acentos); os ``sinan-*`` entram todos, pelo prefixo.
REVISAO_1_FIXOS = {
    "cnes-sr", "cnes-st", "sih-rd", "sih-rj", "sia-ab", "sia-aq", "sia-atd",
    "sinasc-dn", "sim-do-cid09", "sim-do-cid10", "sim-doinf-cid10",
    "sim-dofet-cid10", "sim-doext-cid10", "resp",
}  # fmt: skip
#: Os da revisão 1 da idade truncada pela fonte.
REVISAO_1_IDADE = {"cih-cr", "ciha"}
#: Os da revisão 2 (UF sem registros): três ``sinan-*`` que já estavam na 1 e quatro
#: que não declaravam revisão.
SETE_DA_REVISAO_2 = {
    "sinan-cole", "sinan-pest", "sinan-tetn",
    "cnes-ee", "siscolo-hc", "sismama-cm", "sismama-hm",
}  # fmt: skip
#: Fora do mapa por dataset de propósito: reconverter o dataset inteiro leva horas. Os
#: períodos deles com o defeito vão em ``REVISAO_POR_PERIODO``, que
#: ``test_lake_revisao_periodo.py`` cobre.
FORA_DO_MAPA = ("sih-sp", "sia-pa", "siscolo-cc")


def _sinan() -> set[str]:
    return {d for d in lake_module.meta.datasets if d.startswith("sinan-")}


def test_o_mapa_de_revisao_cobre_so_os_datasets_afetados():
    afetados = {d for d in REVISAO_DO_CONVERSOR if not d.startswith("dominio-")}
    assert afetados == (
        DATASETS_REVISAO_1
        | lake_module.DATASETS_REVISAO_2
        | lake_module.DATASETS_REVISAO_IDADE
    )
    # a revisão dos dominio-* é outra contagem (REVISAO_DOS_DOMINIOS)
    assert {REVISAO_DO_CONVERSOR[d] for d in afetados} == {1, 2}
    # todo id do mapa existe, e o mapa traz todos os ``sinan-*``
    assert afetados <= set(lake_module.meta.datasets)
    assert _sinan() <= afetados
    assert REVISAO_1_FIXOS <= afetados
    # fora do mapa: os que as correções não atingem ou que custam demais para
    # reabrir, para o build nunca os reabrir
    for dataset in ("sia-ps", "cnes-pf", "sisprenatal-pn", *FORA_DO_MAPA):
        assert dataset not in afetados


def test_o_mapa_final_e_o_anterior_mais_os_sete_em_revisao_2():
    anterior = dict.fromkeys(REVISAO_1_FIXOS | REVISAO_1_IDADE | _sinan(), 1)
    sem_dominios = {
        d: r for d, r in REVISAO_DO_CONVERSOR.items() if not d.startswith("dominio-")
    }
    assert sem_dominios == {**anterior, **dict.fromkeys(SETE_DA_REVISAO_2, 2)}
    # os de valor 2 são exatamente os sete; todos os outros valem 1
    em_2 = {d for d, revisao in sem_dominios.items() if revisao == 2}
    assert em_2 == SETE_DA_REVISAO_2 == lake_module.DATASETS_REVISAO_2
    assert {r for d, r in sem_dominios.items() if d not in em_2} == {1}
    # os demais ``sinan-*`` seguem na 1, e ``resp`` e ``sih-rj`` também
    demais_sinan = _sinan() - SETE_DA_REVISAO_2
    assert demais_sinan
    assert {REVISAO_DO_CONVERSOR[d] for d in demais_sinan} == {1}
    assert REVISAO_DO_CONVERSOR["resp"] == REVISAO_DO_CONVERSOR["sih-rj"] == 1
    # os três de reconversão cara seguem fora do mapa
    assert not set(FORA_DO_MAPA) & set(REVISAO_DO_CONVERSOR)


def test_a_idade_truncada_declara_revisao():
    """Sem revisão, o build dá por em dia o Parquet gravado com a idade errada."""
    assert lake_module.DATASETS_REVISAO_IDADE == REVISAO_1_IDADE == _IDADE_TRUNCADA
    for dataset in REVISAO_1_IDADE:
        assert lake_module.revisao_do_periodo(dataset, f"{dataset}_201101") == 1


def test_os_datasets_da_revisao_2_existem_no_catalogo():
    """Um erro de digitação no id deixaria o dataset sem a revisão, sem erro algum."""
    catalogo = set(lake_module.meta.datasets)
    assert lake_module.DATASETS_REVISAO_2 <= catalogo
    # os ids que os testes citam também existem (senão a ausência não prova nada)
    assert SETE_DA_REVISAO_2 | {"resp", "sih-rj", *FORA_DO_MAPA} <= catalogo


def test_o_lake_grava_a_revisao_so_nos_datasets_afetados(tmp_path: Path):
    raw, lake = _raw(tmp_path), tmp_path / "lake"
    assert not converter.convert(raw, lake).errors
    assert _footer_revision(lake, AFETADO[1]) == {1}
    assert _footer_revision(lake, NAO_AFETADO[1]) == {0}


def test_lake_publicado_sem_revisao_reconverte_so_o_afetado_sem_force(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    raw, lake = _raw(tmp_path), tmp_path / "lake"
    # o lake como foi publicado: sem revisão nenhuma nos rodapés
    with monkeypatch.context() as m:
        m.setattr(lake_module, "REVISAO_DO_CONVERSOR", {})
        res = converter.convert(raw, lake)
        assert (res.converted, res.skipped, res.errors) == (2, 0, [])
        assert converter.convert(raw, lake).skipped == 2
    assert _footer_revision(lake) == {0}
    afetado = _parquets(lake, AFETADO[1])
    nao_afetado = _parquets(lake, NAO_AFETADO[1])
    assert afetado and nao_afetado

    # sem ``--force`` e sem variável de ambiente: o afetado é regravado, o outro não
    res = converter.convert(raw, lake)
    assert (res.converted, res.skipped, res.errors) == (1, 1, [])
    assert _footer_revision(lake, AFETADO[1]) == {1}
    assert _footer_revision(lake, NAO_AFETADO[1]) == {0}
    novo = _parquets(lake, AFETADO[1])
    assert novo.keys() == afetado.keys()
    assert all(novo[k] != afetado[k] for k in afetado)  # todas as partições
    assert _parquets(lake, NAO_AFETADO[1]) == nao_afetado  # nenhuma

    # a segunda rodada não reabre nada
    res = converter.convert(raw, lake)
    assert (res.converted, res.skipped, res.errors) == (0, 2, [])
    assert _parquets(lake, AFETADO[1]) == novo
    assert _parquets(lake, NAO_AFETADO[1]) == nao_afetado


def test_a_revisao_maior_de_um_dataset_reconverte_so_ele(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    raw, lake = _raw(tmp_path), tmp_path / "lake"
    assert converter.convert(raw, lake).converted == 2
    mapa = {**REVISAO_DO_CONVERSOR, AFETADO[1]: 2}
    monkeypatch.setattr(lake_module, "REVISAO_DO_CONVERSOR", mapa)
    res = converter.convert(raw, lake)
    assert (res.converted, res.skipped) == (1, 1)
    assert _footer_revision(lake, AFETADO[1]) == {2}
    assert converter.convert(raw, lake).skipped == 2


# Fim de fluxo do PKWARE implode (sem nenhum literal), como o DATASUS grava o .dbc de
# um arquivo sem registros.
FIM_DE_FLUXO = bytes.fromhex("000601ff")


def _dbc_sem_registros(destino: Path) -> None:
    """O fixture com zero registros: mesmo cabeçalho, nenhum dado."""
    dados = (FIXTURES / "DOAC1996.dbc").read_bytes()
    tamanho_cabecalho = struct.unpack("<H", dados[8:10])[0]
    destino.write_bytes(
        dados[:4]
        + struct.pack("<I", 0)
        + dados[8:tamanho_cabecalho]
        + dados[tamanho_cabecalho : tamanho_cabecalho + 4]
        + FIM_DE_FLUXO
    )


@pytest.mark.parametrize("revisao_gravada", [1, 0], ids=["gravada-na-1", "sem-revisao"])
@pytest.mark.parametrize("dataset", sorted(SETE_DA_REVISAO_2))
def test_lake_com_o_defeito_da_uf_vazia_e_regravado_limpo_na_revisao_2(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    dataset: str,
    revisao_gravada: int,
):
    """Período com UF sem registros, gravado antes da correção: regravado limpo.

    O Parquet antigo tem as colunas em maiúsculas e a ``_deleted``, com a revisão de
    então (1, ou nenhuma); o build seguinte, sem ``--force``, o regrava na revisão 2.
    """
    raw, lake = tmp_path / "raw", tmp_path / "lake"
    (raw / dataset).mkdir(parents=True)
    (raw / dataset / "DOAC1996.dbc").write_bytes(
        (FIXTURES / "DOAC1996.dbc").read_bytes()
    )
    _dbc_sem_registros(raw / dataset / "DORO1996.dbc")
    real = lake_module._write_member

    def formato_antigo(path: Path, dataset_id: str, out: Path) -> None:
        real(path, dataset_id, out)
        frame = pl.read_parquet(out)
        frame = frame.rename({c: c.upper() for c in frame.columns})
        frame.with_columns(pl.lit(False).alias("_deleted")).write_parquet(
            out, compression="lz4"
        )

    # o lake como o conversor antigo o deixou: com o defeito e a revisão de então
    mapa_antigo = {dataset: revisao_gravada} if revisao_gravada else {}
    with monkeypatch.context() as m:
        m.setattr(lake_module, "_write_member", formato_antigo)
        m.setattr(lake_module, "REVISAO_DO_CONVERSOR", mapa_antigo)
        res = converter.convert(raw, lake)
    assert (res.converted, res.skipped, res.errors) == (2, 0, [])
    assert _footer_revision(lake, dataset) == {revisao_gravada}
    colunas = _colunas(lake, dataset)
    assert "_deleted" in colunas
    assert [c for c in colunas if c != c.lower()]
    antigo = _parquets(lake, dataset)

    # sem ``--force``: a revisão 2 é maior que a gravada, o período é regravado limpo
    res = converter.convert(raw, lake)
    assert (res.converted, res.skipped, res.errors) == (2, 0, [])
    assert _footer_revision(lake, dataset) == {2}
    assert _membros(lake, dataset) == {"DOAC1996", "DORO1996"}
    colunas = _colunas(lake, dataset)
    assert "_deleted" not in colunas
    assert [c for c in colunas if c != c.lower()] == []
    pasta = lake / SOURCE_ID / dataset
    assert check_dataset(pasta) == []
    df = scan_dataset(pasta).collect()
    assert df.height == 2263
    assert df["uf"].unique().to_list() == ["ac"]
    novo = _parquets(lake, dataset)
    assert novo.keys() == antigo.keys()
    assert all(novo[k] != antigo[k] for k in antigo)

    # gravado com a 2, o período está em dia: a rodada seguinte o pula
    res = converter.convert(raw, lake)
    assert (res.converted, res.skipped, res.errors) == (0, 2, [])
    assert _parquets(lake, dataset) == novo
