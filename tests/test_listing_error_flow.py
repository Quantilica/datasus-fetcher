"""Falha de listagem (550): `check` grava o plano, `sync --from-plan` a conta."""

import ftplib
import json

import pytest

pytest.importorskip("typer")

from typer.testing import CliRunner  # noqa: E402

import datasus_fetcher.plugin as plugin  # noqa: E402
from datasus_fetcher import fetcher as fetcher_module  # noqa: E402
from tests.test_sync_from_plan import DATASET, ftp_falso  # noqa: E402,F401

runner = CliRunner()
OUTRO = "sih-sp"
DOC_DS = "resp"  # dataset que também tem documentação (meta.docs)


def _falha_em(monkeypatch, datasets, *, doc=()):
    original = fetcher_module.list_dataset_files

    def _lista(ftp, dataset):
        if dataset in datasets:
            raise fetcher_module.ListingError(
                f"/dissemin/publicos/{dataset}", "550 not found", dataset=dataset
            )
        return original(ftp, dataset)

    monkeypatch.setattr(fetcher_module, "list_dataset_files", _lista)

    def _docs(ftp, dataset):
        if dataset in doc:
            raise fetcher_module.ListingError(
                f"/dissemin/publicos/{dataset}/doc", "550 not found", dataset=dataset
            )
        return []

    monkeypatch.setattr(fetcher_module, "list_documentation_files", _docs)


@pytest.fixture
def arquivos(request):
    return request.getfixturevalue("ftp_falso")


def _download(monkeypatch, downloaded, total):
    recebidas: list = []

    def _fake(entries, output, workers=2, **kw):
        recebidas.extend(entries)
        return (downloaded, total, [])

    monkeypatch.setattr(plugin.fetcher_app, "download_datasets", _fake)
    return recebidas


def _dados_no_doc_ds(monkeypatch, arquivos):
    """O dataset com documentação também tem dados (a listagem de doc é que cai)."""
    monkeypatch.setattr(
        fetcher_module, "list_dataset_files", lambda ftp, dataset: list(arquivos)
    )


@pytest.mark.usefixtures("ftp_falso")
def test_check_com_550_em_um_dataset_sai_zero_e_grava_o_plano(tmp_path, monkeypatch):
    _falha_em(monkeypatch, {OUTRO})
    plano = tmp_path / "plano.json"
    r = runner.invoke(
        plugin.app,
        ["check", DATASET, OUTRO, "-o", str(tmp_path / "o"), "--out", str(plano)],
    )
    assert r.exit_code == 0, r.output
    itens = json.loads(plano.read_text(encoding="utf-8"))["items"]
    ok = [i for i in itens if i["dataset"] == DATASET]
    erro = [i for i in itens if i["dataset"] == OUTRO]
    assert len(ok) == 2 and {i["action"] for i in ok} == {"download"}
    assert len(erro) == 1
    assert erro[0]["action"] == "skip-unavailable"
    assert erro[0]["reason"] == "listing-error"
    assert "/dissemin/publicos/sih-sp" in erro[0]["entry"]["error"]
    # a tolerância vale só dentro do check
    assert plugin._TOLERANT_LISTING is False


@pytest.mark.usefixtures("ftp_falso")
def test_check_so_com_dataset_em_550_ainda_grava_plano_e_sai_zero(
    tmp_path, monkeypatch
):
    _falha_em(monkeypatch, {DATASET})
    plano = tmp_path / "plano.json"
    r = runner.invoke(
        plugin.app, ["check", DATASET, "--output", str(tmp_path), "--out", str(plano)]
    )
    assert r.exit_code == 0, r.output
    itens = json.loads(plano.read_text(encoding="utf-8"))["items"]
    assert [i["reason"] for i in itens] == ["listing-error"]


@pytest.mark.usefixtures("ftp_falso")
def test_plano_reclassificado_leva_a_falha_ate_o_sync_from_plan(tmp_path, monkeypatch):
    _falha_em(monkeypatch, {OUTRO})
    plano = tmp_path / "plano.json"
    runner.invoke(
        plugin.app,
        ["check", DATASET, OUTRO, "-o", str(tmp_path / "o"), "--out", str(plano)],
    )
    # reclassificação do plano contra o banco: troca ação/motivo dos itens, mas mantém
    # ``skip-unavailable`` (regra do reclassificador do plano)
    dados = json.loads(plano.read_text(encoding="utf-8"))
    for item in dados["items"]:
        if item["action"] != "skip-unavailable":
            item["action"], item["reason"] = "download", "pg-novo"
    plano.write_text(json.dumps(dados), encoding="utf-8")

    _download(monkeypatch, 2, 2)
    r = runner.invoke(
        plugin.app, ["sync", "--from-plan", str(plano), "--force", "-o", str(tmp_path)]
    )
    assert r.exit_code == 3, r.output  # baixou 2 e um dataset falhou
    assert OUTRO in r.output and "550 not found" in r.output

    _download(monkeypatch, 0, 0)
    for item in dados["items"]:
        if item["action"] == "download":
            item["action"] = "skip-up-to-date"
    plano.write_text(json.dumps(dados), encoding="utf-8")
    r = runner.invoke(
        plugin.app, ["sync", "--from-plan", str(plano), "--force", "-o", str(tmp_path)]
    )
    assert r.exit_code == 1, r.output


@pytest.mark.usefixtures("ftp_falso")
def test_doc_com_550_nao_pedido_vira_warning_e_os_dados_seguem(
    tmp_path, monkeypatch, arquivos
):
    from datasus_fetcher import meta

    assert DOC_DS in meta.docs and DOC_DS in meta.datasets
    _falha_em(monkeypatch, set(), doc={DOC_DS})
    _dados_no_doc_ds(monkeypatch, arquivos)
    recebidas = _download(monkeypatch, 2, 2)
    avisos: list[str] = []
    # o CLI reconfigura o logging (caplog perde o handler): intercepta o logger
    monkeypatch.setattr(
        plugin.logger, "warning", lambda msg, *a, **k: avisos.append(msg % a)
    )
    r = runner.invoke(plugin.app, ["sync", DOC_DS, "-o", str(tmp_path)])
    assert r.exit_code == 0, r.output
    assert len(recebidas) == 2  # os dados seguiram
    assert any(DOC_DS in a and "not requested" in a for a in avisos)


@pytest.mark.usefixtures("ftp_falso")
def test_doc_com_550_pedido_e_erro(tmp_path, monkeypatch, arquivos):
    _falha_em(monkeypatch, set(), doc={DOC_DS})
    _dados_no_doc_ds(monkeypatch, arquivos)
    _download(monkeypatch, 0, 0)
    r = runner.invoke(plugin.app, ["sync", DOC_DS, "--docs", "-o", str(tmp_path)])
    assert r.exit_code == 1, r.output
    assert "cannot list FTP directory" in r.output


@pytest.mark.usefixtures("ftp_falso")
def test_check_com_doc_550_registra_o_erro_do_doc_e_mantem_os_dados(
    tmp_path, monkeypatch, arquivos
):
    _falha_em(monkeypatch, set(), doc={DOC_DS})
    _dados_no_doc_ds(monkeypatch, arquivos)
    plano = tmp_path / "plano.json"
    r = runner.invoke(
        plugin.app, ["check", DOC_DS, "--output", str(tmp_path), "--out", str(plano)]
    )
    assert r.exit_code == 0, r.output
    itens = json.loads(plano.read_text(encoding="utf-8"))["items"]
    assert sorted(i["reason"] for i in itens) == [
        "listing-error",
        "not-present",
        "not-present",
    ]


@pytest.mark.usefixtures("ftp_falso")
def test_list_com_550_mostra_mensagem_e_sai_com_um(tmp_path, monkeypatch):
    _falha_em(monkeypatch, {OUTRO})
    r = runner.invoke(plugin.app, ["list", DATASET, OUTRO])
    assert r.exit_code == 1, r.output
    assert "sem listagem" in r.output and OUTRO in r.output
    assert "Traceback" not in r.output
    assert DATASET in r.output  # o outro dataset aparece na tabela


class _FtpFalso:
    def __init__(self, resposta):
        self.resposta = resposta

    def cwd(self, directory):
        raise ftplib.error_perm(self.resposta)

    def retrlines(self, cmd, callback):  # pragma: no cover
        pass


@pytest.mark.parametrize("resposta", ["530 Not logged in", "500 Syntax", "501 Bad"])
def test_so_550_vira_listing_error(resposta):
    fetcher_module.list_files.cache_clear()
    with pytest.raises(fetcher_module.FetchError) as info:
        fetcher_module.list_files(_FtpFalso(resposta), "/d")
    assert not isinstance(info.value, fetcher_module.ListingError)
    assert resposta in str(info.value)
    fetcher_module.list_files.cache_clear()


def test_550_vira_listing_error():
    fetcher_module.list_files.cache_clear()
    with pytest.raises(fetcher_module.ListingError):
        fetcher_module.list_files(_FtpFalso("550 No such file"), "/d")
    fetcher_module.list_files.cache_clear()


# -- outras falhas de descoberta no check: FetchError, transitório, conexão -----


def _check(tmp_path, *datasets):
    plano = tmp_path / "plano.json"
    r = runner.invoke(
        plugin.app,
        ["check", *datasets, "-o", str(tmp_path / "o"), "--out", str(plano)],
    )
    itens = (
        json.loads(plano.read_text(encoding="utf-8"))["items"] if plano.exists() else []
    )
    return r, itens, plano


def _levanta_em(monkeypatch, dataset, exc):
    original = fetcher_module.list_dataset_files

    def _lista(ftp, ds):
        if ds == dataset:
            raise exc
        return original(ftp, ds)

    monkeypatch.setattr(fetcher_module, "list_dataset_files", _lista)


@pytest.mark.usefixtures("ftp_falso")
@pytest.mark.parametrize(
    "exc",
    [
        fetcher_module.FetchError("FTP refused listing /x: 500 x"),
        EOFError(),
        TimeoutError("timed out"),
    ],
    ids=["FetchError", "EOFError", "TimeoutError"],
)
def test_check_com_outra_falha_em_um_dataset_sai_zero_e_grava_o_plano(
    tmp_path, monkeypatch, exc
):
    _levanta_em(monkeypatch, OUTRO, exc)
    r, itens, plano = _check(tmp_path, DATASET, OUTRO)
    assert r.exit_code == 0, r.output
    assert len([i for i in itens if i["dataset"] == DATASET]) == 2
    erro = [i for i in itens if i["dataset"] == OUTRO]
    assert len(erro) == 1
    assert erro[0]["action"] == "skip-unavailable"
    assert erro[0]["reason"] == "listing-error"
    assert erro[0]["entry"]["error_class"] == type(exc).__name__
    assert erro[0]["entry"]["error"]

    _download(monkeypatch, 2, 2)
    r = runner.invoke(
        plugin.app, ["sync", "--from-plan", str(plano), "--force", "-o", str(tmp_path)]
    )
    assert r.exit_code == 3, r.output
    assert OUTRO in r.output and type(exc).__name__ in r.output


@pytest.mark.usefixtures("ftp_falso")
def test_check_com_conexao_que_nao_abre_vira_itens_de_erro_e_o_sync_sai_um(
    tmp_path, monkeypatch
):
    chamadas = []

    def _sem_conexao():
        chamadas.append(1)
        raise fetcher_module.FetchError("Could not connect to ftp after 3 attempts")

    monkeypatch.setattr(plugin, "_get_ftp", _sem_conexao)
    r, itens, plano = _check(tmp_path, DATASET, OUTRO)
    assert r.exit_code == 0, r.output
    assert sorted(i["dataset"] for i in itens) == sorted([DATASET, OUTRO])
    assert {i["reason"] for i in itens} == {"listing-error"}
    assert len(chamadas) == 1  # a conexão que falhou não é repetida por dataset

    recebidas = _download(monkeypatch, 0, 0)
    r = runner.invoke(
        plugin.app, ["sync", "--from-plan", str(plano), "--force", "-o", str(tmp_path)]
    )
    assert r.exit_code == 1, r.output
    assert recebidas == []
    assert plugin._CONEXAO_FALHOU is None and plugin._TOLERANT_LISTING is False


@pytest.mark.usefixtures("ftp_falso")
def test_fora_do_check_a_falha_continua_subindo(tmp_path, monkeypatch):
    _levanta_em(monkeypatch, OUTRO, EOFError())
    with pytest.raises(EOFError):
        plugin.datasus_list_datasets(OUTRO)
