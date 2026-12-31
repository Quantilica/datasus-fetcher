"""Constants and schema definitions for DATASUS microdata processing."""

from __future__ import annotations

# Não há lista global de valores que viram nulo: vazio e espaços viram nulo em toda
# coluna de texto (``wrangle_datasus``) e cada coluna do contrato declara as suas
# ``sentinelas`` (``999999`` é o município "ignorado" do SIA-PA, não ausência).

# Administrative and classification codes that MUST be preserved as clean
# strings with leading zeros
CODE_COLUMNS = {
    # Municipalities (IBGE 6-digit or 7-digit)
    "MUNIC_RES",
    "MUNIC_MOV",
    "MUNIC_ATEN",
    "MUNIC_NOT",
    "MUNIC_INTER",
    "COD_MUN",
    "CO_MUN_RES",
    "CO_MUN_NOT",
    "CO_MUN_ATEN",
    "CO_MUN_IN",
    "CO_MUN_DEF",
    "CO_MUNIC_R",
    "CO_MUNIC_N",
    "CO_MUNIC_O",
    "CO_MUNIC_S",
    # States and Zip
    "UF",
    "UF_HOSPITAL",
    "SG_UF",
    "CEP",
    "CEP_RES",
    # Diagnoses and Causes of Death (ICD-10 / CID-10, ICD-9)
    "CID10",
    "DIAG_PRINC",
    "DIAG_SECUN",
    "DIAGSEC1",
    "DIAGSEC2",
    "DIAGSEC3",
    "DIAGSEC4",
    "DIAGSEC5",
    "DIAGSEC6",
    "DIAGSEC7",
    "DIAGSEC8",
    "DIAGSEC9",
    "CID_MORTE",
    "CID_NOTIF",
    "CAUSABAS",
    "CAUSABAS_O",
    "CAUSAEXT",
    "CID",
    # Occupations and Professions (CBO 6-digit)
    "CBO",
    "CBO_MED",
    "CBO_SOLIC",
    "CBO_EXEC",
    "CO_OCUPA",
    "CO_CBO",
    # Facilities and Providers (CNES 7-digit)
    "CNES",
    "CNES_EXEC",
    "COD_ESTAB",
    "CO_UNIDADE",
    # Health Procedures (SUS SIA/SIH 10-digit codes)
    "PROC_REA",
    "PROC_SOLIC",
    "PROCED_REA",
    "PROCED_SOL",
    "PA_PROC_ID",
    "CO_PROCED",
    # Identification numbers
    "N_AIH",
    "NUM_AIH",
    "NUM_NOTIF",
    "NUM_DOC",
    "NUM_SUS",
    "CNS",
    "CNS_PAC",
    # Categorical codes: kept as text, not integers. As integers "01" became 1
    # and, with the lenient cast, letter codes (SEXO "M"/"F" in SINAN) became
    # null without warning. IDADE is left in its source type on purpose: in
    # the SIM it is a text code ("487" = 87 years, the first digit is the
    # unit); in the SIH it is a numeric field with the age.
    "SEXO",
    "RACA_COR",
    "RACACOR",
    "MORTE",
    "OBITO",
    "PARTO",
    "GRAVIDEZ",
    "GESTACAO",
    "ESTCIV",
    "ESC",
    "ESCOL",
}

# Datas, valores monetários e contagens NÃO têm mais lista aqui: o leitor entrega
# o texto (ou o tipo nativo do DBF) e o contrato do dataset converte, pelo
# ``formato`` de cada coluna. Os campos de data do SIM (DTOBITO, DTNASC...) são
# DDMMAAAA texto e ficam como texto no contrato quando podem ser parciais (1996 a
# 2005: só o ano, ou mês e ano), com uma ``data_*`` derivada (``DATAS_DERIVADAS``).

#: Campo de nascimento que o arquivo antigo traz em ``AAMMDD`` (seis dígitos): o leitor
#: antepõe o século, pois o pivô de ano do contrato não consegue mandar o ano ``00``
#: para 1900 nem reconhecer quem nasceu antes de 1900 (SIH-RD, 1992 a 1997). O campo é a
#: cópia de ``DATAS_DERIVADAS``: o texto original fica em ``texto_data_nascimento``.
NASCIMENTO_AAMMDD: dict[str, str] = {"sih-rd": "NASC_DATA"}

#: Campos de texto copiados, no leitor, para um campo de origem próprio, de onde o
#: contrato tira uma data derivada (a coluna texto_* com o valor original fica).
#: Por dataset: campo da fonte -> nome do campo derivado (derivada_de e
#: nome_na_fonte dos contratos; tests/test_idade.py confere).
DATAS_DERIVADAS: dict[str, dict[str, str]] = {
    "cnes-ee": {"DTPORTAR": "DTPORTAR_DATA", "MAPORTAR": "MAPORTAR_DATA"},
    "cnes-ef": {"DTPORTAR": "DTPORTAR_DATA", "MAPORTAR": "MAPORTAR_DATA"},
    "cnes-ep": {"DT_DESAT": "DT_DESAT_DATA"},
    "cnes-gm": {"DTPORTAR": "DTPORTAR_DATA", "MAPORTAR": "MAPORTAR_DATA"},
    "cnes-hb": {"DTPORTAR": "DTPORTAR_DATA", "MAPORTAR": "MAPORTAR_DATA"},
    "cnes-in": {"DTPORTAR": "DTPORTAR_DATA", "MAPORTAR": "MAPORTAR_DATA"},
    "cnes-rc": {"DTPORTAR": "DTPORTAR_DATA", "MAPORTAR": "MAPORTAR_DATA"},
    "sia-ps": {"DT_MOTCOB": "DT_MOTCOB_DATA"},
    "sia-sad": {"DT_MOTCOB": "DT_MOTCOB_DATA"},
    "sih-rd": {"NASC": "NASC_DATA"},
    "sim-do-cid09": {
        "DATAOBITO": "DATAOBITO_DATA",
        "DATANASC": "DATANASC_DATA",
        "DATAREG": "DATAREG_DATA",
    },
    "sim-do-cid10": {"DTOBITO": "DTOBITO_DATA", "DTNASC": "DTNASC_DATA"},
    "sim-doext-cid09": {
        "DATAOBITO": "DATAOBITO_DATA",
        "DATANASC": "DATANASC_DATA",
        "DATAREG": "DATAREG_DATA",
    },
    "sim-doext-cid10": {"DTOBITO": "DTOBITO_DATA", "DTNASC": "DTNASC_DATA"},
    "sim-dofet-cid09": {
        "DATAOBITO": "DATAOBITO_DATA",
        "DATANASC": "DATANASC_DATA",
        "DATAREG": "DATAREG_DATA",
    },
    "sim-dofet-cid10": {"DTOBITO": "DTOBITO_DATA", "DTNASC": "DTNASC_DATA"},
    "sim-doinf-cid09": {
        "DATAOBITO": "DATAOBITO_DATA",
        "DATANASC": "DATANASC_DATA",
        "DATAREG": "DATAREG_DATA",
    },
    "sim-doinf-cid10": {"DTOBITO": "DTOBITO_DATA", "DTNASC": "DTNASC_DATA"},
    "sim-domat-cid10": {"DTOBITO": "DTOBITO_DATA", "DTNASC": "DTNASC_DATA"},
    "sim-dorext-cid10": {"DTOBITO": "DTOBITO_DATA", "DTNASC": "DTNASC_DATA"},
    "sinasc-dn": {
        "DATA_CART": "DATA_CART_DATA",
        "DATA_NASC": "DATA_NASC_DATA",
        "DTNASC": "DTNASC_DATA",
    },
}


# Colunas do SINAN com o nome de uma partição do lake (``uf=``, ``ano=``), que o
# gravador descartaria. Ganham o nome do que guardam, conforme os dicionários de
# dados do SINAN e o preenchimento dos arquivos:
# - ``UF`` (dengue, chikungunya, febre tifoide, raiva...): UF onde o paciente foi
#   hospitalizado (``co_uf_hospital``), ao lado de ``HOSPITALIZ``, ``DT_INTERNA`` e
#   ``MUNICIPIO``;
# - ``ANO`` (dengue do SINAN Windows, 2000-2006): ano da dengue anterior, preenchido
#   quase só quando ``DENGUE`` (já teve dengue) = 1.
SINAN_RENAMES = {"UF": "UF_HOSPITAL"}
SINAN_DENG_RENAMES = {"ANO": "ANO_DENGUE_ANTERIOR"}
