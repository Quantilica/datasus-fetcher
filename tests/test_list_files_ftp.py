"""``list_files``: 550 é falha de descoberta; diretório vazio é lista vazia."""

import ftplib
import logging

import pytest

from datasus_fetcher import fetcher


class _FtpFalso:
    """FTP simulado: ``dirs`` mapeia diretório -> linhas do LIST."""

    def __init__(self, dirs):
        self.dirs = dirs
        self._cwd = None
        self.cwd_calls = 0

    def cwd(self, directory):
        self.cwd_calls += 1
        if directory not in self.dirs:
            raise ftplib.error_perm("550 The system cannot find the file specified.")
        self._cwd = directory

    def retrlines(self, cmd, callback):
        for line in self.dirs[self._cwd]:
            callback(line)


@pytest.fixture(autouse=True)
def _sem_cache():
    fetcher.list_files.cache_clear()
    yield
    fetcher.list_files.cache_clear()


def test_diretorio_existente_e_vazio_devolve_lista_vazia():
    assert fetcher.list_files(_FtpFalso({"/vazio": []}), "/vazio") == []


def test_diretorio_inexistente_levanta_listing_error():
    ftp = _FtpFalso({})
    with pytest.raises(fetcher.ListingError) as info:
        fetcher.list_files(ftp, "/dissemin/sumiu")
    assert info.value.directory == "/dissemin/sumiu"
    assert "550" in info.value.reason
    assert isinstance(info.value, fetcher.FetchError)


def test_falha_nao_fica_no_cache():
    ftp = _FtpFalso({})
    with pytest.raises(fetcher.ListingError):
        fetcher.list_files(ftp, "/d")
    # o diretório passa a existir: a segunda chamada tem de consultar de novo
    ftp.dirs["/d"] = ["01-02-24 10:00AM 12 a.dbc"]
    assert [f["filename"] for f in fetcher.list_files(ftp, "/d")] == ["a.dbc"]
    assert ftp.cwd_calls == 2


def test_subdiretorio_inexistente_propaga():
    ftp = _FtpFalso({"/raiz": ["01-02-24 10:00AM <DIR> sub"]})
    with pytest.raises(fetcher.ListingError) as info:
        fetcher.list_files(ftp, "/raiz")
    assert info.value.directory == "/raiz/sub"


def test_list_dataset_files_nomeia_dataset_e_diretorio_em_error(caplog):
    ftp = _FtpFalso({})
    with caplog.at_level(logging.ERROR):
        with pytest.raises(fetcher.ListingError) as info:
            fetcher.list_dataset_files(ftp, "sih-rd")
    assert info.value.dataset == "sih-rd"
    erros = [r for r in caplog.records if r.levelno == logging.ERROR]
    assert erros, "esperava uma linha ERROR"
    msg = erros[0].getMessage()
    assert "sih-rd" in msg and info.value.directory in msg


def test_documentacao_nomeia_dataset():
    from datasus_fetcher import meta

    dataset = next(iter(meta.docs))
    with pytest.raises(fetcher.ListingError) as info:
        fetcher.list_documentation_files(_FtpFalso({}), dataset)
    assert info.value.dataset == dataset
