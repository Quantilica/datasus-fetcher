"""``scripts/conferir_dominios.py``: ligações dos contratos já conferidas com o dado.

``ligacoes_conferidas.tsv`` e ``conflitos.tsv`` são a saída do script sobre o lake e os
pacotes inteiros, que não cabem no repositório; aqui se confere a saída guardada contra
os contratos e contra a lista do que foi aceito.
"""

import importlib.util
import sys
from fnmatch import fnmatchcase
from pathlib import Path

import pytest

from datasus_fetcher.meta import datasets as META_DATASETS

_RAIZ = Path(__file__).parents[1]
_SPEC = importlib.util.spec_from_file_location(
    "conferir_dominios", _RAIZ / "scripts" / "conferir_dominios.py"
)
assert _SPEC and _SPEC.loader
conferir = importlib.util.module_from_spec(_SPEC)
sys.modules[_SPEC.name] = conferir  # dataclass procura o módulo pelo nome
_SPEC.loader.exec_module(conferir)

_FIX = Path(__file__).parent / "fixtures" / "dominios"
_ACEITOS = _RAIZ / "scripts" / "mapa_dominios" / "conflitos_aceitos.tsv"
_CHAVE = ("dataset", "coluna", "dominio", "candidata")


def _tsv(caminho: Path) -> list[dict[str, str]]:
    linhas = [
        ln
        for ln in caminho.read_text("utf-8").split("\n")
        if ln and not ln.startswith("#")
    ]
    cabecalho = linhas[0].split("\t")
    return [dict(zip(cabecalho, ln.split("\t"), strict=True)) for ln in linhas[1:]]


def _ligacoes_dos_contratos() -> set[tuple[str, str, str, str, str]]:
    return {
        (lg.dataset, lg.coluna, lg.dominio, *map(_texto, (lg.posicao, lg.tamanho)))
        for dataset_id in META_DATASETS
        for lg, _ in conferir.ligacoes(dataset_id)
    }


def _texto(numero: int | None) -> str:
    return "" if numero is None else str(numero)


def test_toda_ligacao_dos_contratos_foi_conferida() -> None:
    conferidas = {
        tuple(x[c] for c in ("dataset", "coluna", "dominio", "posicao", "tamanho"))
        for x in _tsv(_FIX / "ligacoes_conferidas.tsv")
    }
    faltam = sorted(_ligacoes_dos_contratos() - conferidas)
    assert not faltam, f"rodar scripts/conferir_dominios.py: {faltam[:10]}"


def test_conflito_de_ligacao_existente_tem_aceite_e_nenhum_aceite_sobra() -> None:
    ligadas = {x[:3] for x in _ligacoes_dos_contratos()}
    aceitos = _tsv(_ACEITOS)
    assert all(a["motivo"] for a in aceitos)
    usados: set[int] = set()
    sem_aceite = []
    for conflito in _tsv(_FIX / "conflitos.tsv"):
        if tuple(conflito[c] for c in _CHAVE[:3]) not in ligadas:
            continue
        for i, aceito in enumerate(aceitos):
            if all(fnmatchcase(conflito[c], aceito[c]) for c in _CHAVE):
                usados.add(i)
                break
        else:
            sem_aceite.append(tuple(conflito[c] for c in _CHAVE))
    assert not sem_aceite, f"rótulo que pode estar errado: {sem_aceite[:10]}"
    sobram = [
        tuple(a[c] for c in _CHAVE) for i, a in enumerate(aceitos) if i not in usados
    ]
    assert not sobram


def _ligacao(dominio: str = "dominio-x/t") -> "conferir.Ligacao":
    return conferir.Ligacao("d", "c", dominio, None, None)


@pytest.mark.parametrize(
    ("a", "b", "iguais"),
    [
        ("Via pública", "VIA PUBLICA", True),
        ("1 Masculino", "Masculino", True),
        ("Homicídio", "Acidente", False),
        ("Com sequela", "Sem sequela", False),
        ("1 a 3 anos", "1 a 7 anos", False),
    ],
)
def test_mesmo_rotulo_so_tolera_grafia(a: str, b: str, iguais: bool) -> None:
    assert conferir.mesmo_rotulo(a, b, "1") is iguais


def test_conflito_so_com_codigo_presente_nos_anos_da_candidata() -> None:
    usada = conferir.Tabela({"1": "Acidente", "3": "Homicídio"}, 1)
    antiga = conferir.Tabela({"1": "Homicídio", "3": "Acidente"}, 1)
    candidata = conferir.Candidata("antigo", "", "t", None, "", 1979, 1995)
    [achado] = conferir.conflitos_da_ligacao(
        _ligacao(), usada, [(candidata, antiga)], [("1", 1990, 7), ("3", 2000, 9)]
    )
    assert (achado["registros"], achado["anos"]) == (7, "1990-1990")
    assert not conferir.conflitos_da_ligacao(
        _ligacao(), usada, [(candidata, antiga)], [("1", 2000, 7)]
    )


def test_sinal_de_cobertura_que_despenca_em_parte_dos_anos() -> None:
    usada = conferir.Tabela({"1": "A", "2": "B"}, 1)
    valores = [("1", 2000, 500), ("9", 2001, 500)]
    [achado] = conferir.sinais_por_ano(_ligacao(), usada, valores)
    assert (achado["candidata"], achado["anos"]) == ("anos/cobertura", "2001-2001")


def test_sinal_de_codigo_que_passa_a_dominar_num_ano() -> None:
    usada = conferir.Tabela({"1": "Nenhuma", "2": "1 a 3 anos", "9": "Ignorado"}, 1)
    valores = [("1", ano, 100) for ano in range(2000, 2005)]
    valores += [("2", ano, 1900) for ano in range(2000, 2005)]
    valores[0] = ("1", 2000, 1900)
    valores[5] = ("2", 2000, 100)
    [achado] = conferir.sinais_por_ano(_ligacao(), usada, valores)
    assert (achado["candidata"], achado["anos"]) == ("anos/codigos", "2000-2000")
