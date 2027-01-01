"""Gera ``dominios/quantilica_ocupacao.tsv``: a ocupação dos óbitos até 1995.

Os nomes são os do DATASUS: o do ``OCUPACAO.CNV`` onde ele nomeia o código e, nos
códigos que ele joga em "Ignorado" e o ``TABOCUP.DBF`` nomeia, um nome da própria
TABOCUP (:data:`NOMES`). O ``.cnv`` vem do pacote ``OBITOS_CID9_TAB.zip`` e a
TABOCUP, de ``TABELAS/TABOCUP.DBF`` em ``Docs-Tabs-CID9.zip`` (documentação do SIM).

    python scripts/gerar_ocupacao_cid9.py OBITOS_CID9_TAB.zip TABOCUP.DBF
"""

from __future__ import annotations

import hashlib
import sys
import zipfile
from collections import defaultdict
from pathlib import Path

from dbfread import DBF

from datasus_fetcher import lake_dominios as ld

SAIDA = (
    Path(__file__).parents[1] / "src/datasus_fetcher/dominios/quantilica_ocupacao.tsv"
)

#: Código só da TABOCUP -> o nome dela que vale para o código (o sem especificação).
NOMES = {
    "040": "TECNICO SEM ESPECIFICACAO",
    "130": "PROFESSOR DE ENSINO SUPERIOR S/ESPECIFICACAO",
    "140": "PROFESSOR SEM ESPECIFICACAO",
    "170": "ARTISTA SEM ESPECIFICACAO",
    "230": "DIRETOR SEM ESPECIFICACAO",
    "240": "GERENTE SEM ESPECIFICACAO",
    "300": "CHEFE SEM ESPECIFICACAO",
    "310": "FUNCIONARIO PUBLICO SEM ESPECIFICACAO",
    "390": "BANCARIO SEM ESPECIFICACAO",
    "392": "SECURITARIO SEM ESPECIFICACAO",
    "396": "AEROVIARIO SEM ESPECIFICAO",
    "397": "FERROVIARIO SEM ESPECIFICAÇAO",
    "398": "COMERCIARIO SEM ESPECIFICACAO",
    "440": "PUBLICITARIO SEM ESPECIFICACAO",
    "665": "PESCADOR SEM ESPECIFICACAO",
    "846": "MECANICO SEM ESPECIFICACAO",
    "850": "ELETRICISTA SEM ESPECIFICACAO",
    "870": "CORTADOR SEM ESPECIFICACAO",
    "920": "GRAFICO SEM ESPECIFICACAO",
    "930": "PINTOR SEM ESPECIFICACAO (SEM CURSO SUPERIOR)",
    "940": "CONFECCIONADOR SEM ESPECIFICACAO",
    "962": "OPERADOR SEM ESPECIFICACAO",
    "980": "TRANSPORTADOR SEM ESPECIFICACAO",
    "987": "TRATORISTA SEM ESPECIFICACAO",
    "990": "OPERARIO SEM ESPECIFICACAO",
    "991": "INDUSTRIARIO SEM ESPECIFICACAO",
    "992": "METALURGICO SEM ESPECIFICACAO",
    "993": "ACABADOR SEM ESPECIFICACAO",
    "994": "PRENSISTA SEM ESPECIFICACAO",
    "995": "MOLDADOR SEM ESPECIFICACAO",
    "996": "MONTADOR SEM ESPECIFICACAO",
    "997": "LAMINADOR SEM ESPECIFICACAO",
    "998": "FORNEIRO SEM ESPECIFICACAO",
}

#: Códigos que o dado desmente; ficam sem rótulo.
#: 001, "procura primeiro emprego": falecidos com idade mediana de 55 a 76 anos.
#: 540, "empregada doméstica": recebe dona de casa (36,9% dos falecidos em 1979,
#: cerca de 2% depois, com o 008 no caminho inverso) e continua misturado em UFs
#: depois de 1984 (MS, MT, PI, BA e, em 1991-1995, PB).
#: 634, "trabalhador de floricultura": 1,3% dos homens no RS em 1985-1989, zero antes
#: e depois. 703, "mestre de luz, água e gás": 112 idosos na BA só em 1993.
#: 971, "estivador/carregador": no PA até 1986 recebe o braçal (999) do interior.
FORA = {"001", "540", "634", "703", "971"}


def _sha(caminho: Path) -> str:
    return hashlib.sha256(caminho.read_bytes()).hexdigest()


def main(argv: list[str]) -> int:
    pacote, tabocup = map(Path, argv)
    nomes: defaultdict[str, list[str]] = defaultdict(list)
    for r in DBF(str(tabocup), encoding="cp850"):
        nomes[r["CODIGO"].strip()].append(r["DESCRICAO"].strip())
    with zipfile.ZipFile(pacote) as z:
        membro = next(n for n in z.namelist() if n.upper().endswith("OCUPACAO.CNV"))
        cnv = ld.tabela_de_cnv(z.read(membro), "ocupacao", membro)
    linhas = {
        codigo: (rotulo, "OCUPACAO.CNV")
        for codigo, rotulo, *_ in cnv.linhas
        if codigo and len(codigo) == 3 and rotulo != "Ignorado"
    }
    so_na_tabocup = sorted(set(nomes) - set(linhas))
    if so_na_tabocup != sorted(NOMES):
        raise SystemExit(f"rever NOMES: {sorted(set(so_na_tabocup) ^ set(NOMES))}")
    for codigo, nome in NOMES.items():
        if nome not in nomes[codigo]:
            raise SystemExit(f"{codigo}: {nome!r} não está na TABOCUP")
        mais = " e afins" if len(nomes[codigo]) > 1 else ""
        linhas[codigo] = (f"{nome.capitalize()}{mais}", "TABOCUP.DBF")
    linhas["000"] = ("Ignorado", "OCUPACAO.CNV")
    cabecalho = [
        "# Gerado por scripts/gerar_ocupacao_cid9.py; não editar à mão.",
        f"# OCUPACAO.CNV: OBITOS_CID9_TAB.zip (2015-05-19), sha256 {_sha(pacote)}",
        f"# TABOCUP.DBF: Docs-Tabs-CID9.zip (2018-06-05), sha256 {_sha(tabocup)}",
        "codigo\trotulo\tfonte",
    ]
    corpo = [
        f"{codigo}\t{rotulo}\t{fonte}"
        for codigo, (rotulo, fonte) in sorted(linhas.items())
        if codigo not in FORA
    ]
    SAIDA.write_text("\n".join(cabecalho + corpo) + "\n", "utf-8")
    print(len(corpo), "códigos em", SAIDA.name)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
