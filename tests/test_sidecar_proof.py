"""O manifesto lateral como prova de "já baixado" quando o arquivo saiu do disco.

A coleta envia os arquivos para um acervo remoto e apaga a cópia local: sobra só
``<arquivo>.manifest.json``. Com o mesmo tamanho (e caminho remoto) da listagem
do FTP, o manifesto basta, sem abrir conexão.
"""

import datetime as dt
import json
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

pytest.importorskip("typer")

from quantilica.cli.sdk import CheckPlan  # noqa: E402
from typer.testing import CliRunner  # noqa: E402

import datasus_fetcher.plugin as plugin  # noqa: E402
from datasus_fetcher import fetcher as fetcher_module  # noqa: E402
from datasus_fetcher.fetcher import download_data  # noqa: E402
from datasus_fetcher.storage import (  # noqa: E402
    DataPartition,
    RemoteFile,
    get_data_filepath,
    get_manifest_path,
    is_cached_download,
    sidecar_proves_download,
)

runner = CliRunner()
DATASET = "sih-rd"
SIZE = 91967
REMOTE_PATH = "/dissemin/publicos/SIHSUS/200801_/Dados/RDAC2001.dbc"


def _remote(
    filename: str = "RDAC2001.dbc",
    size: int = SIZE,
    when: dt.datetime = dt.datetime(2020, 2, 1, 10, 30),
    month: int = 1,
) -> RemoteFile:
    return RemoteFile(
        filename=filename,
        full_path=f"/dissemin/publicos/SIHSUS/200801_/Dados/{filename}",
        datetime=when,
        extension="dbc",
        size=size,
        dataset=DATASET,
        partition=DataPartition(uf="ac", year=2020, month=month),
    )


def _manifest(rf: RemoteFile, **over) -> dict:
    """Manifesto como o da coleta real (versão 2, ``metadata`` vazio)."""
    payload = {
        "dataset_id": "2020",
        "fetched_at": "2026-10-13T04:01:14Z",
        "manifest_version": 2,
        "metadata": {},
        "producer": "datasus-fetcher",
        "sha256": "23e7e7d4ffe8925bee678d6e0ca9e183c96fc966255e22fcc289af08ac83dd23",
        "size_bytes": rf.size,
        "source_id": "datasus",
        "url": f"ftp://ftp.datasus.gov.br/{rf.full_path}",
    }
    payload.update(over)
    return payload


def _so_manifesto(destdir: Path, rf: RemoteFile, **over) -> Path:
    """Grava só o manifesto lateral (o arquivo de dados não existe)."""
    target = get_data_filepath(destdir, rf)
    target.parent.mkdir(parents=True, exist_ok=True)
    get_manifest_path(target).write_text(
        json.dumps(_manifest(rf, **over)), encoding="utf-8"
    )
    assert not target.exists()
    return target


# --- storage -----------------------------------------------------------------


def test_manifesto_com_mesmo_tamanho_prova(tmp_path):
    rf = _remote()
    target = _so_manifesto(tmp_path, rf)
    assert sidecar_proves_download(
        target, rf.size, remote_datetime=rf.datetime, remote_path=rf.full_path
    )
    assert is_cached_download(
        target, rf.size, remote_datetime=rf.datetime, remote_path=rf.full_path
    )
    # Sem os argumentos opcionais (chamada antiga de dois argumentos) também vale.
    assert is_cached_download(target, rf.size)


def test_sem_manifesto_nao_prova(tmp_path):
    rf = _remote()
    target = get_data_filepath(tmp_path, rf)
    assert not is_cached_download(target, rf.size, remote_path=rf.full_path)


def test_tamanho_diferente_nao_prova(tmp_path):
    rf = _remote()
    target = _so_manifesto(tmp_path, rf)
    assert not is_cached_download(target, rf.size + 1, remote_path=rf.full_path)
    assert not is_cached_download(target, rf.size - 1, remote_path=rf.full_path)


@pytest.mark.parametrize("conteudo", ["{quebrado", "[]", '"texto"', "", "null"])
def test_manifesto_ilegivel_nao_prova(tmp_path, conteudo):
    rf = _remote()
    target = _so_manifesto(tmp_path, rf)
    get_manifest_path(target).write_text(conteudo, encoding="utf-8")
    assert not is_cached_download(target, rf.size, remote_path=rf.full_path)


@pytest.mark.parametrize(
    "campo,valor",
    [
        ("sha256", None),
        ("sha256", "zz"),
        ("sha256", 12),
        ("size_bytes", None),
        ("size_bytes", True),
        ("size_bytes", str(SIZE)),
        ("url", None),
        ("url", "ftp://ftp.datasus.gov.br//dissemin/outro/RDAC2001.dbc"),
    ],
)
def test_campo_ausente_ou_invalido_nao_prova(tmp_path, campo, valor):
    rf = _remote()
    target = _so_manifesto(tmp_path, rf)
    payload = _manifest(rf)
    if valor is None:
        payload.pop(campo)
    else:
        payload[campo] = valor
    get_manifest_path(target).write_text(json.dumps(payload), encoding="utf-8")
    assert not is_cached_download(
        target, rf.size, remote_datetime=rf.datetime, remote_path=rf.full_path
    )


def test_tamanho_zero_da_listagem_e_duvida(tmp_path):
    # A listagem devolve 0 quando não consegue ler o tamanho.
    rf = _remote(size=0)
    target = _so_manifesto(tmp_path, rf, size_bytes=0)
    assert not is_cached_download(target, 0, remote_path=rf.full_path)


def test_data_remota_mais_nova_que_a_registrada_nao_prova(tmp_path):
    rf = _remote(when=dt.datetime(2020, 2, 1, 10, 30))
    target = _so_manifesto(
        tmp_path, rf, metadata={"remote_datetime": "2020-02-01T08:00:00"}
    )
    assert not is_cached_download(
        target, rf.size, remote_datetime=rf.datetime, remote_path=rf.full_path
    )


def test_data_remota_registrada_igual_ou_mais_nova_prova(tmp_path):
    rf = _remote(when=dt.datetime(2020, 2, 1, 10, 30))
    target = _so_manifesto(
        tmp_path, rf, metadata={"remote_datetime": "2020-02-01T10:30:00"}
    )
    assert is_cached_download(
        target, rf.size, remote_datetime=rf.datetime, remote_path=rf.full_path
    )


@pytest.mark.parametrize(
    "registrada", ["2020-02-01T13:30:00+00:00", "2020-02-01T13:30:00Z"]
)
def test_data_registrada_com_fuso_nao_e_comparavel_e_baixa(tmp_path, registrada):
    # LIST dá hora local sem fuso; um valor em UTC (MDTM) não se compara.
    rf = _remote(when=dt.datetime(2020, 2, 1, 10, 30))
    target = _so_manifesto(tmp_path, rf, metadata={"remote_datetime": registrada})
    assert not is_cached_download(
        target, rf.size, remote_datetime=rf.datetime, remote_path=rf.full_path
    )


def test_data_da_listagem_com_fuso_baixa(tmp_path):
    rf = _remote()
    target = _so_manifesto(
        tmp_path, rf, metadata={"remote_datetime": "2020-02-01T10:30:00"}
    )
    aware = dt.datetime(2020, 2, 1, 10, 30, tzinfo=dt.UTC)
    assert not is_cached_download(
        target, rf.size, remote_datetime=aware, remote_path=rf.full_path
    )


def test_listagem_posterior_ao_fetched_at_nao_prova(tmp_path):
    # fetched_at 04:01:14Z = 01:01:14 no fuso do servidor (UTC-3).
    kw = {"fetched_at": "2026-10-13T04:01:14Z"}
    anterior = _remote(when=dt.datetime(2026, 10, 13, 0, 30))
    igual = _remote(when=dt.datetime(2026, 10, 13, 1, 1, 14))
    posterior = _remote(when=dt.datetime(2026, 10, 13, 1, 30))
    # Sem o deslocamento (comparando como UTC) o "posterior" passaria.
    for rf, esperado in ((anterior, True), (igual, True), (posterior, False)):
        target = _so_manifesto(tmp_path, rf, **kw)
        assert (
            is_cached_download(
                target, rf.size, remote_datetime=rf.datetime, remote_path=rf.full_path
            )
            is esperado
        ), rf.datetime
        # Sem a data da listagem não há o que comparar.
        assert is_cached_download(target, rf.size, remote_path=rf.full_path)


@pytest.mark.parametrize("fetched", [None, "ontem", 20261013, "2026-10-13T04:01:14"])
def test_fetched_at_ausente_ou_ilegivel_baixa(tmp_path, fetched):
    rf = _remote()
    target = _so_manifesto(tmp_path, rf)
    payload = _manifest(rf)
    if fetched is None:
        payload.pop("fetched_at")
    else:
        payload["fetched_at"] = fetched
    get_manifest_path(target).write_text(json.dumps(payload), encoding="utf-8")
    assert not is_cached_download(
        target, rf.size, remote_datetime=rf.datetime, remote_path=rf.full_path
    )


def test_data_remota_registrada_ilegivel_nao_prova(tmp_path):
    rf = _remote()
    target = _so_manifesto(tmp_path, rf, metadata={"remote_datetime": "ontem"})
    assert not is_cached_download(
        target, rf.size, remote_datetime=rf.datetime, remote_path=rf.full_path
    )


def test_arquivo_presente_segue_a_regra_de_hoje(tmp_path):
    rf = _remote()
    target = _so_manifesto(tmp_path, rf)
    # Presente e sem o conteúdo que o manifesto descreve (tamanho e SHA): baixa.
    target.write_bytes(b"dado")
    assert not is_cached_download(target, rf.size, remote_path=rf.full_path)
    # Presente, manifesto coerente com o arquivo e com a listagem: cached.
    import hashlib

    manifest = _manifest(
        rf,
        size_bytes=len(b"dado"),
        sha256=hashlib.sha256(b"dado").hexdigest(),
    )
    get_manifest_path(target).write_text(json.dumps(manifest), encoding="utf-8")
    assert is_cached_download(target, 4, remote_path=rf.full_path)
    # Presente, sem manifesto: baixa de novo (como hoje).
    get_manifest_path(target).unlink()
    assert not is_cached_download(target, 4, remote_path=rf.full_path)


def test_data_do_servidor_mudou_muda_o_caminho_e_baixa(tmp_path):
    antigo = _remote(when=dt.datetime(2020, 2, 1))
    novo = _remote(when=dt.datetime(2020, 3, 5))
    alvo_antigo = _so_manifesto(tmp_path, antigo)
    alvo_novo = get_data_filepath(tmp_path, novo)
    assert alvo_antigo.name.endswith("@20200201.dbc")
    assert alvo_novo.name.endswith("@20200305.dbc")
    assert alvo_antigo != alvo_novo
    # O manifesto do caminho novo não existe: baixa, mesmo com o mesmo tamanho.
    assert not is_cached_download(
        alvo_novo, novo.size, remote_datetime=novo.datetime, remote_path=novo.full_path
    )


# --- download_data (sync direto do fetcher) ----------------------------------


def _roda_download_data(destdir: Path, listed: list[RemoteFile]):
    client = MagicMock()
    with (
        patch("datasus_fetcher.fetcher.connect") as connect_mock,
        patch("datasus_fetcher.fetcher.FtpClient", return_value=client) as client_cls,
        patch("datasus_fetcher.fetcher.list_dataset_files", return_value=listed),
    ):
        connect_mock.return_value = MagicMock()
        download_data([DATASET], destdir, threads=1)
    return client_cls, client


def test_download_data_manifesto_confere_nao_baixa_nem_conecta(tmp_path):
    rf = _remote()
    _so_manifesto(tmp_path, rf)
    client_cls, client = _roda_download_data(tmp_path, [rf])
    client_cls.assert_not_called()
    client.download_with_manifest.assert_not_called()


def test_download_data_tamanho_diferente_baixa(tmp_path):
    rf = _remote()
    _so_manifesto(tmp_path, rf, size_bytes=rf.size + 10)
    client_cls, client = _roda_download_data(tmp_path, [rf])
    client_cls.assert_called_once()
    client.download_with_manifest.assert_called_once()


def test_download_data_manifesto_ilegivel_baixa(tmp_path):
    rf = _remote()
    target = _so_manifesto(tmp_path, rf)
    get_manifest_path(target).write_text("{quebrado", encoding="utf-8")
    client_cls, client = _roda_download_data(tmp_path, [rf])
    client.download_with_manifest.assert_called_once()
    assert client.download_with_manifest.call_args.kwargs["target_path"] == target


def test_download_data_so_o_que_falta_vai_para_o_ftp(tmp_path):
    ok = _remote("RDAC2001.dbc", month=1)
    falta = _remote("RDAC2002.dbc", month=2)
    _so_manifesto(tmp_path, ok)
    client_cls, client = _roda_download_data(tmp_path, [ok, falta])
    client.download_with_manifest.assert_called_once()
    assert client.download_with_manifest.call_args.kwargs["url"] == falta.full_path


def test_download_data_arquivo_presente_como_hoje(tmp_path):
    rf = _remote()
    target = get_data_filepath(tmp_path, rf)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(b"dado")
    # Presente, sem manifesto: baixa (proveniência), como hoje.
    rf.size = 4
    client_cls, client = _roda_download_data(tmp_path, [rf])
    client.download_with_manifest.assert_called_once()


# --- plugin: check, sync e sync --from-plan ---------------------------------


class _FakeFtp:
    def close(self) -> None:
        pass


@pytest.fixture
def listagem(monkeypatch):
    """Dois arquivos de dados listados para sih-rd, sem rede."""
    arquivos = [_remote("RDAC2001.dbc", month=1), _remote("RDAC2002.dbc", month=2)]
    monkeypatch.setattr(plugin, "_FTP_CONN", _FakeFtp())
    monkeypatch.setattr(plugin, "_get_ftp", lambda: plugin._FTP_CONN)
    monkeypatch.setattr(
        fetcher_module,
        "list_dataset_files",
        lambda ftp, dataset: list(arquivos) if dataset == DATASET else [],
    )
    monkeypatch.setattr(
        fetcher_module, "list_documentation_files", lambda ftp, dataset: []
    )
    monkeypatch.setattr(
        fetcher_module, "list_auxiliary_tables_files", lambda ftp, dataset: []
    )
    return arquivos


@pytest.fixture
def sem_download(monkeypatch):
    chamadas: list = []

    def _fake(entries, output, workers=2, *, force=False):
        chamadas.append((list(entries), Path(output), force))
        return (len(entries), len(entries), [])

    monkeypatch.setattr(plugin.fetcher_app, "download_datasets", _fake)
    return chamadas


def _entrada(listagem, i):
    return plugin.datasus_list_datasets(DATASET)[i]


def test_check_manifesto_confere_vira_skip_up_to_date(tmp_path, listagem):
    _so_manifesto(tmp_path, listagem[0])
    itens = [
        plugin._datasus_check_entry(e, tmp_path)
        for e in plugin.datasus_list_datasets(DATASET)
    ]
    por_id = {i.id: i for i in itens}
    assert por_id["RDAC2001.dbc"].action == "skip-up-to-date"
    assert por_id["RDAC2001.dbc"].reason == "manifest-fresh"
    assert por_id["RDAC2001.dbc"].local_exists is True
    assert por_id["RDAC2002.dbc"].action == "download"
    assert por_id["RDAC2002.dbc"].reason == "not-present"


def test_check_tamanho_diferente_ou_ilegivel_baixa(tmp_path, listagem):
    _so_manifesto(tmp_path, listagem[0], size_bytes=SIZE + 1)
    alvo = _so_manifesto(tmp_path, listagem[1])
    get_manifest_path(alvo).write_text("{quebrado", encoding="utf-8")
    itens = [
        plugin._datasus_check_entry(e, tmp_path)
        for e in plugin.datasus_list_datasets(DATASET)
    ]
    assert [i.action for i in itens] == ["download", "download"]


def test_check_arquivo_presente_como_hoje(tmp_path, listagem):
    alvo = get_data_filepath(tmp_path, listagem[0])
    alvo.parent.mkdir(parents=True, exist_ok=True)
    alvo.touch()
    item = plugin._datasus_check_entry(_entrada(listagem, 0), tmp_path)
    assert (item.action, item.reason) == ("skip-up-to-date", "local-exists")


def test_check_documentacao_so_com_manifesto(tmp_path):
    quando = dt.datetime(2021, 5, 6, 7, 8, 9)
    entrada = {
        "id": "manual.pdf",
        "url": "/dissemin/publicos/SIHSUS/doc/manual.pdf",
        "group": DATASET,
        "dataset": DATASET,
        "type": "doc",
        "datetime": quando,
        "size": 500,
    }
    local = plugin.datasus_path_builder(tmp_path, entrada, None)
    assert local.name == "manual@20210506.pdf"
    local.parent.mkdir(parents=True)
    get_manifest_path(local).write_text(
        json.dumps(
            {
                "sha256": "a" * 64,
                "size_bytes": 500,
                "fetched_at": "2026-10-13T04:01:14Z",
                "url": "ftp://ftp.datasus.gov.br//dissemin/publicos/SIHSUS/doc/manual.pdf",
            }
        ),
        encoding="utf-8",
    )
    item = plugin._datasus_check_entry(entrada, tmp_path)
    assert (item.action, item.reason) == ("skip-up-to-date", "manifest-fresh")
    # Mesmo manifesto, mas a data da listagem mudou: outro caminho, baixa.
    entrada["datetime"] = dt.datetime(2021, 6, 1)
    assert plugin._datasus_check_entry(entrada, tmp_path).action == "download"


def test_sync_direto_nao_envia_ao_host_o_que_o_manifesto_prova(
    tmp_path, listagem, sem_download
):
    _so_manifesto(tmp_path, listagem[0])
    resultado = runner.invoke(plugin.app, ["sync", DATASET, "-o", str(tmp_path)])
    assert resultado.exit_code == 0, resultado.output
    baixadas, destino, force = sem_download[0]
    assert [e["id"] for e in baixadas] == ["RDAC2002.dbc"]
    assert destino == tmp_path
    assert force is False


def test_sync_direto_tudo_provado_nao_baixa_nada(tmp_path, listagem, sem_download):
    for rf in listagem:
        _so_manifesto(tmp_path, rf)
    resultado = runner.invoke(plugin.app, ["sync", DATASET, "-o", str(tmp_path)])
    assert resultado.exit_code == 0, resultado.output
    assert sem_download[0][0] == []


def test_sync_direto_tamanho_diferente_e_ilegivel_baixam(
    tmp_path, listagem, sem_download
):
    _so_manifesto(tmp_path, listagem[0], size_bytes=SIZE + 5)
    alvo = _so_manifesto(tmp_path, listagem[1])
    get_manifest_path(alvo).write_text("{quebrado", encoding="utf-8")
    resultado = runner.invoke(plugin.app, ["sync", DATASET, "-o", str(tmp_path)])
    assert resultado.exit_code == 0, resultado.output
    assert [e["id"] for e in sem_download[0][0]] == ["RDAC2001.dbc", "RDAC2002.dbc"]


def test_sync_force_ignora_o_manifesto(tmp_path, listagem, sem_download):
    for rf in listagem:
        _so_manifesto(tmp_path, rf)
    resultado = runner.invoke(
        plugin.app, ["sync", DATASET, "-o", str(tmp_path), "--force"]
    )
    assert resultado.exit_code == 0, resultado.output
    baixadas, _destino, force = sem_download[0]
    assert force is True
    assert len(baixadas) == 2


def test_sync_arquivo_presente_segue_para_o_host_como_hoje(
    tmp_path, listagem, sem_download
):
    alvo = get_data_filepath(tmp_path, listagem[0])
    alvo.parent.mkdir(parents=True, exist_ok=True)
    alvo.write_bytes(b"dado")
    resultado = runner.invoke(plugin.app, ["sync", DATASET, "-o", str(tmp_path)])
    assert resultado.exit_code == 0, resultado.output
    assert [e["id"] for e in sem_download[0][0]] == ["RDAC2001.dbc", "RDAC2002.dbc"]


def test_check_e_from_plan_coerentes(tmp_path, listagem, sem_download):
    _so_manifesto(tmp_path, listagem[0])
    resultado = runner.invoke(
        plugin.app, ["check", DATASET, "-o", str(tmp_path), "--json"]
    )
    assert resultado.exit_code == 0, resultado.output
    texto = resultado.stdout
    plano_dict = json.loads(texto[texto.index("{") : texto.rindex("}") + 1])
    plano = CheckPlan.from_dict(plano_dict)
    acoes = {i.id: (i.action, i.reason) for i in plano.items}
    assert acoes == {
        "RDAC2001.dbc": ("skip-up-to-date", "manifest-fresh"),
        "RDAC2002.dbc": ("download", "not-present"),
    }
    plano_json = tmp_path / "plano.json"
    plano_json.write_text(json.dumps(plano_dict), encoding="utf-8")
    resultado = runner.invoke(
        plugin.app, ["sync", "--from-plan", str(plano_json), "-o", str(tmp_path)]
    )
    assert resultado.exit_code == 0, resultado.output
    assert [e["id"] for e in sem_download[0][0]] == ["RDAC2002.dbc"]


def test_from_plan_antigo_com_item_download_ja_provado_nao_baixa(
    tmp_path, listagem, sem_download
):
    """Plano feito antes do manifesto existir (ou por versão anterior)."""
    itens = [
        plugin._datasus_check_entry(e, tmp_path / "vazio")
        for e in plugin.datasus_list_datasets(DATASET)
    ]
    assert {i.action for i in itens} == {"download"}
    plano = CheckPlan(
        fetcher="datasus-fetcher",
        output_dir=str(tmp_path),
        generated_at="2026-01-01T00:00:00+00:00",
        items=itens,
    )
    plano_json = tmp_path / "plano.json"
    plano_json.write_text(plano.to_json(), encoding="utf-8")
    _so_manifesto(tmp_path, listagem[0])
    resultado = runner.invoke(
        plugin.app, ["sync", "--from-plan", str(plano_json), "-o", str(tmp_path)]
    )
    assert resultado.exit_code == 0, resultado.output
    assert [e["id"] for e in sem_download[0][0]] == ["RDAC2002.dbc"]


def test_from_plan_nao_descarta_item_decidido_pelo_banco(
    tmp_path, listagem, sem_download
):
    """`reason` ``pg-...`` é decisão do reclassificador: o manifesto não anula."""
    import dataclasses

    itens = [
        plugin._datasus_check_entry(e, tmp_path / "vazio")
        for e in plugin.datasus_list_datasets(DATASET)
    ]
    itens[0] = dataclasses.replace(itens[0], reason="pg-nao-ingerido")
    plano = CheckPlan(
        fetcher="datasus-fetcher",
        output_dir=str(tmp_path),
        generated_at="2026-01-01T00:00:00+00:00",
        items=itens,
    )
    plano_json = tmp_path / "plano.json"
    plano_json.write_text(plano.to_json(), encoding="utf-8")
    for rf in listagem:
        _so_manifesto(tmp_path, rf)
    resultado = runner.invoke(
        plugin.app, ["sync", "--from-plan", str(plano_json), "-o", str(tmp_path)]
    )
    assert resultado.exit_code == 0, resultado.output
    # O primeiro (pg-) segue para o host; o segundo (not-present) é descartado.
    assert [e["id"] for e in sem_download[0][0]] == ["RDAC2001.dbc"]
