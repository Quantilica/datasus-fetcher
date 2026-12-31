"""Revisão do conversor por período: regravar só os períodos publicados com o defeito.

``sih-sp``, ``sia-pa`` e ``siscolo-cc`` ficam fora de ``REVISAO_DO_CONVERSOR``
(reconverter o dataset inteiro leva de 2 h a 34 h), mas têm períodos publicados com a
UF sem registros: colunas em maiúsculas e a coluna ``_deleted``, sem revisão no rodapé.
``REVISAO_POR_PERIODO`` dá a esses períodos uma revisão própria, e o build seguinte
regrava só eles.
"""

from __future__ import annotations

import contextlib
import json
import re
import struct
import zipfile
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest

pl = pytest.importorskip("polars")
pytest.importorskip("fastdbf")
pytest.importorskip("dbfread")
pytest.importorskip("quantilica.analytics.lake")
pytest.importorskip("duckdb")
pq = pytest.importorskip("pyarrow.parquet")

from quantilica.analytics.lake import LakeWriter, check_dataset  # noqa: E402

import datasus_fetcher.lake as lake_module  # noqa: E402
from datasus_fetcher import lake_bases, lake_contratos  # noqa: E402
from datasus_fetcher.lake import SOURCE_ID, converter  # noqa: E402


@pytest.fixture(autouse=True)
def _sem_contrato(monkeypatch: pytest.MonkeyPatch) -> None:
    """Usa DOAC1996.dbc como fixture genérico em sih-sp/sia-pa/siscolo-cc."""
    monkeypatch.setattr(lake_module, "contrato", lambda _dataset_id: None)
    monkeypatch.setattr(lake_bases, "contrato", lambda _dataset_id: None)
    monkeypatch.setattr(lake_contratos, "contrato", lambda _dataset_id: None)


FIXTURE_DBC = Path(__file__).parent / "fixtures" / "DOAC1996.dbc"
FIXTURE_DBF = Path(__file__).parent / "fixtures" / "dbf" / "DOAC2022_head.dbf"
LINHAS_DO_FIXTURE = 2263
# Fim de fluxo do PKWARE implode (sem nenhum literal), como o DATASUS grava o .dbc de
# um arquivo sem registros.
FIM_DE_FLUXO = bytes.fromhex("000601ff")

#: Os 15 períodos que a revisão por período marca, escritos aqui por extenso e à parte
#: do mapa: um erro de digitação no mapa deixa o período sem a revisão, sem erro algum.
MARCADOS: dict[str, list[str]] = {
    "sih-sp": ["200710", "200909"],
    "sia-pa": [
        "200409", "200801", "200802", "200803", "200804", "200805", "200806",
        "200807",
    ],
    "siscolo-cc": [
        "200703", "200705", "200706", "200801", "200803", "200804",
        "200811", "201408", "201412", "201501", "201502", "201504",
    ],
}  # fmt: skip
#: Um período de cada dataset que a revisão por período deixa em paz.
VIZINHOS: dict[str, list[str]] = {
    "sih-sp": ["200711"],
    "sia-pa": ["200410"],
    "siscolo-cc": ["200704"],
}
#: Membros de cada período do fixture: ``ac`` com linhas e ``ro`` sem registros.
MEMBROS = ("ac", "ro")
FORA_DO_MAPA_POR_DATASET = {"sih-sp", "sia-pa", "siscolo-cc"}


def _escrever_dbc_vazio(destino: Path) -> None:
    """O fixture com zero registros: mesmo cabeçalho, nenhum dado."""
    dados = FIXTURE_DBC.read_bytes()
    tamanho_cabecalho = struct.unpack("<H", dados[8:10])[0]
    destino.write_bytes(
        dados[:4]
        + struct.pack("<I", 0)
        + dados[8:tamanho_cabecalho]
        + dados[tamanho_cabecalho : tamanho_cabecalho + 4]
        + FIM_DE_FLUXO
    )


def _bruto(raw: Path, periodos: dict[str, list[str]]) -> None:
    """Os brutos de cada período, no nome e na pasta em que a coleta os grava."""
    for dataset, meses in periodos.items():
        for aaaamm in meses:
            pasta = raw / dataset / aaaamm
            pasta.mkdir(parents=True)
            for uf in MEMBROS:
                destino = pasta / f"{dataset}_{aaaamm}-{uf}@20131031.dbc"
                if uf == "ac":
                    destino.write_bytes(FIXTURE_DBC.read_bytes())
                else:
                    _escrever_dbc_vazio(destino)


def _todos(*mapas: dict[str, list[str]]) -> dict[str, list[str]]:
    juntos: dict[str, list[str]] = {}
    for mapa in mapas:
        for dataset, meses in mapa.items():
            juntos.setdefault(dataset, []).extend(meses)
    return juntos


def _publicar_no_formato_antigo(
    raw: Path, lake: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """O lake como o conversor da 0.25.1 o deixou: com o defeito e sem revisão.

    Todos os períodos saem com as colunas em maiúsculas e a ``_deleted``, sem revisão
    no rodapé: nem o mapa por dataset nem o por período valem nesta gravação.
    """
    real = lake_module._write_member

    def formato_antigo(path: Path, dataset_id: str, out: Path) -> None:
        real(path, dataset_id, out)
        quadro = pl.read_parquet(out)
        quadro = quadro.rename({c: c.upper() for c in quadro.columns})
        quadro.with_columns(pl.lit(False).alias("_deleted")).write_parquet(
            out, compression="lz4"
        )

    with monkeypatch.context() as m:
        m.setattr(lake_module, "_write_member", formato_antigo)
        m.setattr(lake_module, "REVISAO_DO_CONVERSOR", {})
        m.setattr(lake_module, "REVISAO_POR_PERIODO", {}, raising=False)
        res = converter.convert(raw, lake)
    assert not res.errors, res.errors
    assert res.skipped == 0


def _parquet(lake: Path, dataset: str, aaaamm: str) -> Path:
    return (
        lake
        / SOURCE_ID
        / dataset
        / f"ano={aaaamm[:4]}"
        / f"mes={aaaamm[4:]}"
        / f"{dataset}_{aaaamm}.parquet"
    )


def _estado(lake: Path, dataset: str) -> dict[str, tuple[int, int]]:
    """``{caminho relativo: (mtime_ns, tamanho)}`` dos Parquets de um dataset."""
    raiz = lake / SOURCE_ID / dataset
    return {
        str(p.relative_to(raiz)): (p.stat().st_mtime_ns, p.stat().st_size)
        for p in raiz.rglob("*.parquet")
    }


def _rodape(parquet: Path) -> dict[str, str]:
    metadados = pq.read_metadata(parquet).metadata or {}
    return {k.decode(): v.decode() for k, v in metadados.items()}


def _revisoes_dos_membros(parquet: Path) -> set[int]:
    """As revisões gravadas nas entradas do rodapé (sem o campo vale 0)."""
    membros = json.loads(_rodape(parquet)["quantilica.members"])
    return {int(m.get("converter_revision", 0)) for m in membros.values()}


def _tem_o_defeito(parquet: Path) -> bool:
    nomes = pq.read_schema(parquet).names
    return "_deleted" in nomes or any(n != n.lower() for n in nomes)


def test_so_os_periodos_marcados_sao_regravados_limpos_e_carimbados(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    raw, lake = tmp_path / "raw", tmp_path / "lake"
    _bruto(raw, _todos(MARCADOS, VIZINHOS))
    _publicar_no_formato_antigo(raw, lake, monkeypatch)
    for dataset in MARCADOS:
        for aaaamm in [*MARCADOS[dataset], *VIZINHOS[dataset]]:
            antigo = _parquet(lake, dataset, aaaamm)
            assert _tem_o_defeito(antigo), antigo
            assert _revisoes_dos_membros(antigo) == {0}
            assert "quantilica.converter_revision" not in _rodape(antigo)
    antes = {dataset: _estado(lake, dataset) for dataset in MARCADOS}

    # sem ``--force`` e com o mapa real: regrava os marcados, e só eles. Cada período
    # tem dois membros: o ``sih-sp`` regrava 2 períodos (4) e pula o vizinho (2), o
    # ``sia-pa`` 8 (16) e 1 (2), o ``siscolo-cc`` 12 (24) e 1 (2).
    esperado = {"sih-sp": (4, 2), "sia-pa": (16, 2), "siscolo-cc": (24, 2)}
    for dataset, (convertidos, pulados) in esperado.items():
        res = converter.convert(raw, lake, datasets=[dataset])
        assert (res.converted, res.skipped, res.errors) == (convertidos, pulados, [])

    for dataset in MARCADOS:
        pasta = lake / SOURCE_ID / dataset
        depois = _estado(lake, dataset)
        assert depois.keys() == antes[dataset].keys()
        for aaaamm in MARCADOS[dataset]:
            novo = _parquet(lake, dataset, aaaamm)
            relativo = str(novo.relative_to(pasta))
            assert depois[relativo] != antes[dataset][relativo], novo
            assert not _tem_o_defeito(novo), pq.read_schema(novo).names
            revisao = lake_module.REVISAO_POR_PERIODO[dataset][f"{dataset}_{aaaamm}"]
            assert _revisoes_dos_membros(novo) == {revisao}
            assert _rodape(novo)["quantilica.converter_revision"] == str(revisao)
            membros = json.loads(_rodape(novo)["quantilica.members"])
            assert sorted(membros) == [f"{dataset}_{aaaamm}-{uf}" for uf in MEMBROS]
            tabela = pq.read_table(novo)
            assert tabela.num_rows == LINHAS_DO_FIXTURE
            assert set(tabela["uf"].to_pylist()) == {"ac"}
        for aaaamm in VIZINHOS[dataset]:
            vizinho = _parquet(lake, dataset, aaaamm)
            relativo = str(vizinho.relative_to(pasta))
            # nem mtime nem tamanho mudam, e a revisão segue ausente
            assert depois[relativo] == antes[dataset][relativo], vizinho
            assert _tem_o_defeito(vizinho)
            assert _revisoes_dos_membros(vizinho) == {0}
        assert check_dataset(pasta) == []

    # gravados com a revisão, os marcados estão em dia: a rodada seguinte não grava nada
    antes = {dataset: _estado(lake, dataset) for dataset in MARCADOS}
    for dataset, (convertidos, pulados) in esperado.items():
        res = converter.convert(raw, lake, datasets=[dataset])
        assert (res.converted, res.skipped, res.errors) == (
            0,
            convertidos + pulados,
            [],
        )
        assert _estado(lake, dataset) == antes[dataset]


def test_conjunto_vazio_nao_muda_nada(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Sem marcas o conversor é o de antes: o lake publicado com o defeito fica."""
    raw, lake = tmp_path / "raw", tmp_path / "lake"
    _bruto(raw, _todos({d: m[:1] for d, m in MARCADOS.items()}, VIZINHOS))
    _publicar_no_formato_antigo(raw, lake, monkeypatch)
    antes = {dataset: _estado(lake, dataset) for dataset in MARCADOS}

    monkeypatch.setattr(lake_module, "REVISAO_POR_PERIODO", {})
    res = converter.convert(raw, lake)

    # os 6 períodos (3 que seriam marcados e 3 vizinhos), de 2 membros, estão em dia
    assert (res.converted, res.skipped, res.errors) == (0, 12, [])
    assert {dataset: _estado(lake, dataset) for dataset in MARCADOS} == antes


def test_o_periodo_marcado_que_ainda_nao_existe_no_lake_nasce_carimbado(
    tmp_path: Path,
) -> None:
    raw, lake = tmp_path / "raw", tmp_path / "lake"
    _bruto(raw, {"sih-sp": ["200909", "200711"]})

    res = converter.convert(raw, lake)

    assert (res.converted, res.skipped, res.errors) == (4, 0, [])
    marcado = _parquet(lake, "sih-sp", "200909")
    assert _revisoes_dos_membros(marcado) == {2}
    assert _rodape(marcado)["quantilica.converter_revision"] == "2"
    vizinho = _parquet(lake, "sih-sp", "200711")
    assert _revisoes_dos_membros(vizinho) == {0}
    assert "quantilica.converter_revision" not in _rodape(vizinho)
    assert check_dataset(lake / SOURCE_ID / "sih-sp") == []
    # e a rodada seguinte não regrava nenhum dos dois
    assert converter.convert(raw, lake).converted == 0


def test_revisao_do_periodo_e_a_maior_entre_a_do_dataset_e_a_marcada(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(lake_module, "REVISAO_DO_CONVERSOR", {"a": 1, "b": 3, "c": 2})
    monkeypatch.setattr(
        lake_module,
        "REVISAO_POR_PERIODO",
        {
            "a": {"a_200001": 2},
            "b": {"b_200001": 2},
            "c": {"c_200001": 2},
            "sem-revisao": {"sem-revisao_200001": 2},
        },
    )
    revisao = lake_module.revisao_do_periodo
    # a marcada maior que a do dataset vale
    assert revisao("a", "a_200001") == 2
    # a do dataset maior que a marcada vale (a marca fica sem efeito)
    assert revisao("b", "b_200001") == 3
    assert revisao("c", "c_200001") == 2
    # dataset que não declara revisão: vale a marcada
    assert revisao("sem-revisao", "sem-revisao_200001") == 2
    # período sem marca: a revisão do dataset, ou nenhuma
    assert revisao("a", "a_200002") == 1
    assert revisao("b", "b_200002") == 3
    assert revisao("sem-revisao", "sem-revisao_200002") is None
    assert revisao("fora-do-mapa", "fora-do-mapa_200001") is None
    # a marca é do dataset: a mesma chave em outro dataset não vale
    assert revisao("a", "b_200001") == 1


def test_a_revisao_do_dataset_depois_da_marcada_nao_regrava_de_novo_o_marcado(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    raw, lake = tmp_path / "raw", tmp_path / "lake"
    _bruto(raw, {"sih-sp": ["200710", "200909", "200711"]})
    _publicar_no_formato_antigo(raw, lake, monkeypatch)
    res = converter.convert(raw, lake)
    assert (res.converted, res.skipped, res.errors) == (4, 2, [])
    marcados = (_parquet(lake, "sih-sp", p) for p in ("200710", "200909"))
    vizinho = _parquet(lake, "sih-sp", "200711")
    assert [_revisoes_dos_membros(p) for p in marcados] == [{2}, {2}]
    assert _revisoes_dos_membros(vizinho) == {0}

    # o dataset chega à revisão 2: só o vizinho, que está abaixo dela, é regravado
    mapa = {**lake_module.REVISAO_DO_CONVERSOR, "sih-sp": 2}
    monkeypatch.setattr(lake_module, "REVISAO_DO_CONVERSOR", mapa)
    antes = _estado(lake, "sih-sp")
    res = converter.convert(raw, lake)
    assert (res.converted, res.skipped, res.errors) == (2, 4, [])
    depois = _estado(lake, "sih-sp")
    mudaram = {k for k in antes if antes[k] != depois[k]}
    assert mudaram == {str(vizinho.relative_to(lake / SOURCE_ID / "sih-sp"))}
    assert _revisoes_dos_membros(vizinho) == {2}
    assert converter.convert(raw, lake).converted == 0

    # o dataset passa da marcada: o marcado não é exceção, tudo é regravado na 3
    mapa = {**lake_module.REVISAO_DO_CONVERSOR, "sih-sp": 3}
    monkeypatch.setattr(lake_module, "REVISAO_DO_CONVERSOR", mapa)
    res = converter.convert(raw, lake)
    assert (res.converted, res.skipped, res.errors) == (6, 0, [])
    for aaaamm in ("200710", "200909", "200711"):
        parquet = _parquet(lake, "sih-sp", aaaamm)
        assert _revisoes_dos_membros(parquet) == {3}
        assert _rodape(parquet)["quantilica.converter_revision"] == "3"


def test_force_regrava_tambem_o_periodo_marcado(tmp_path: Path) -> None:
    raw, lake = tmp_path / "raw", tmp_path / "lake"
    _bruto(raw, {"sih-sp": ["200909", "200711"]})
    assert converter.convert(raw, lake).converted == 4
    antes = _estado(lake, "sih-sp")

    res = converter.convert(raw, lake, force=True)

    assert (res.converted, res.skipped, res.errors) == (4, 0, [])
    depois = _estado(lake, "sih-sp")
    assert depois.keys() == antes.keys()
    assert all(depois[k] != antes[k] for k in antes)
    # cada período sai com a revisão dele, também com ``--force``
    assert _revisoes_dos_membros(_parquet(lake, "sih-sp", "200909")) == {2}
    assert _revisoes_dos_membros(_parquet(lake, "sih-sp", "200711")) == {0}


def test_o_mapa_por_periodo_e_coerente() -> None:
    mapa = lake_module.REVISAO_POR_PERIODO
    # o conjunto é exato: os 15 períodos, um erro de digitação aparece aqui
    assert {d: sorted(p) for d, p in mapa.items()} == {
        dataset: [f"{dataset}_{aaaamm}" for aaaamm in sorted(meses)]
        for dataset, meses in MARCADOS.items()
    }
    assert sum(len(periodos) for periodos in mapa.values()) == 22

    catalogo = set(lake_module.meta.datasets)
    chave = re.compile(r"^(?P<dataset>[a-z0-9-]+)_(?P<ano>\d{4})(?P<mes>\d{2})$")
    for dataset, periodos in mapa.items():
        assert dataset in catalogo
        for grupo, revisao in periodos.items():
            achado = chave.match(grupo)
            assert achado is not None, grupo
            assert achado["dataset"] == dataset
            assert "01" <= achado["mes"] <= "12", grupo
            # a mesma chave que o conversor dá ao período (``quantilica.file_key``)
            ano, mes = achado["ano"], achado["mes"]
            do_conversor = lake_bases.group_partitions(
                dataset, ["uf", "ano", "mes"], {"uf": "ac", "ano": ano, "mes": mes}
            )[3]
            assert do_conversor == grupo
            # um número inteiro (não ``True``) acima do que o dataset já declara: a
            # marca que o dataset alcançou não faz mais nada e sai daqui
            assert type(revisao) is int
            assert revisao > lake_module.REVISAO_DO_CONVERSOR.get(dataset, 0), grupo

    # os datasets das marcas ficam fora do mapa por dataset, que reconverte tudo
    assert set(mapa) == FORA_DO_MAPA_POR_DATASET
    assert not set(mapa) & set(lake_module.REVISAO_DO_CONVERSOR)
    assert not set(mapa) & set(lake_module.DATASETS_REVISAO_1)
    assert not set(mapa) & set(lake_module.DATASETS_REVISAO_2)


@pytest.mark.parametrize(
    ("marcas", "sessoes"),
    [(True, 2), (False, 1)],
    ids=["com-marcas", "sem-marcas"],
)
def test_uma_sessao_duckdb_de_cada_vez(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, marcas: bool, sessoes: int
) -> None:
    """Cada escritor grava os grupos dele na sessão dele, e nunca há duas abertas.

    Duas conexões DuckDB vivas no mesmo processo dobram o buffer pool, e o período de
    2009/09 do ``sih-sp`` (8 milhões de linhas) já estourou a memória.
    """
    raw, lake = tmp_path / "raw", tmp_path / "lake"
    _bruto(raw, {"sih-sp": ["200710", "200909", "200711"]})
    if not marcas:
        monkeypatch.setattr(lake_module, "REVISAO_POR_PERIODO", {})

    abertas: list[LakeWriter] = []
    simultaneas = 0
    total = 0
    gravados_na_propria_sessao: list[bool] = []
    session = LakeWriter.session
    write_group = LakeWriter.write_group

    @contextlib.contextmanager
    def contada(self: LakeWriter) -> Iterator[LakeWriter]:
        nonlocal simultaneas, total
        abertas.append(self)
        total += 1
        simultaneas = max(simultaneas, len(abertas))
        try:
            with session(self):
                yield self
        finally:
            abertas.remove(self)

    def gravando(self: LakeWriter, *args: Any, **kwargs: Any) -> Any:
        gravados_na_propria_sessao.append(abertas == [self])
        return write_group(self, *args, **kwargs)

    monkeypatch.setattr(LakeWriter, "session", contada)
    monkeypatch.setattr(LakeWriter, "write_group", gravando)

    res = converter.convert(raw, lake)

    assert (res.converted, res.skipped, res.errors) == (6, 0, [])
    assert simultaneas == 1
    assert total == sessoes
    # os três períodos foram gravados, cada um dentro da sessão do escritor dele
    assert gravados_na_propria_sessao == [True] * 3


def test_as_bases_auxiliares_seguem_com_a_revisao_do_dataset(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """O escritor das bases auxiliares não passa pela revisão por período."""
    dataset = "base-populacional-ibge-pop"
    zip_da_base = (
        tmp_path / "raw" / dataset / "2022" / f"{dataset}_2022-br@20240101.zip"
    )
    zip_da_base.parent.mkdir(parents=True)
    with zipfile.ZipFile(zip_da_base, "w") as arquivo:
        arquivo.writestr("POPBR22.DBF", FIXTURE_DBF.read_bytes())
    raw, lake = tmp_path / "raw", tmp_path / "lake"
    pasta = lake / SOURCE_ID / dataset

    # sem revisão declarada para a base: nenhuma é gravada
    res = converter.convert(raw, lake, datasets=[dataset])
    assert (res.converted, res.skipped, res.errors) == (1, 0, [])
    assert [_revisoes_dos_membros(p) for p in pasta.rglob("*.parquet")] == [{0}]

    # a revisão do dataset, quando existe, vale para a base e a regrava
    for revisao in (1, 2):
        monkeypatch.setattr(lake_module, "REVISAO_DO_CONVERSOR", {dataset: revisao})
        res = converter.convert(raw, lake, datasets=[dataset])
        assert (res.converted, res.skipped, res.errors) == (1, 0, [])
        gravados = [_revisoes_dos_membros(p) for p in pasta.rglob("*.parquet")]
        assert gravados == [{revisao}]
        assert converter.convert(raw, lake, datasets=[dataset]).converted == 0
