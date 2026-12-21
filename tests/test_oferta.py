from pathlib import Path

import openpyxl
import pytest

from sies_portal.pipeline.oferta import leer_oferta

RAIZ = Path(__file__).resolve().parents[1]

# Extracto con las rarezas de la base real: hoja `in`, encabezados con tildes y espacios, año como
# `OFE_<año>`, números nativos de Excel, el texto `No informado por Institución` en montos de 2022,
# celdas vacías y columnas que solo traen datos en algunos años.
ENCABEZADO = [
    "Año",
    "Código Único",
    "Región Sede",
    "Código IES",
    "Nombre IES",
    "Código Sede",
    "Código Carrera",
    "Nombre Carrera",
    "Versión",
    "Duración Estudios",
    "Año Inicio",
    "Demre",
    "Ponderación Notas",
    "Vacantes Semestre Uno",
    "Formato Valor",
    "Matrícula Anual",
    "Arancel Anual",
]
FILAS = [
    [
        "OFE_2026",
        "I1S1C1J1V1",
        " Araucanía ",
        1,
        "UNIVERSIDAD UNO",
        1,
        1,
        "DERECHO",
        1,
        10,
        2001,
        60250,
        12.5,
        30,
        "Monto en Pesos",
        3000000,
        4275000.0,
    ],  # fmt: skip
    [
        "OFE_2022",
        "I16S1C2J1V1",
        "Metropolitana",
        16,
        "UNIVERSIDAD LA REPUBLICA",
        1,
        2,
        "MEDICINA",
        1,
        14,
        0,
        None,
        0,
        None,
        "Monto en UF",
        "No informado por Institución",
        "No informado por Institución",
    ],  # fmt: skip
    [
        "OFE_2010",
        "I1S1C3J2V2",
        "",
        1,
        "UNIVERSIDAD UNO",
        1,
        3,
        "  ",
        2,
        8,
        0,
        450,
        0,
        25,
        None,
        100,
        200.5,
    ],  # fmt: skip
]


def _xlsx(ruta: Path, filas=FILAS, hoja: str = "in") -> Path:
    libro = openpyxl.Workbook()
    ws = libro.active
    ws.title = hoja
    ws.append(ENCABEZADO)
    for fila in filas:
        ws.append(fila)
    libro.save(ruta)
    return ruta


def test_lectura_normaliza_columnas_y_tipos(tmp_path):
    df = leer_oferta(_xlsx(tmp_path / "o.xlsx"))

    assert list(df.columns) == [
        "anio",
        "codigo_unico",
        "region_sede",
        "codigo_de_institucion",
        "nombre_ies",
        "codigo_sede",
        "codigo_carrera",
        "nombre_carrera",
        "version",
        "duracion_estudios",
        "ano_inicio",
        "demre",
        "ponderacion_notas",
        "vacantes_semestre_uno",
        "formato_valor",
        "matricula_anual",
        "arancel_anual",
    ]
    assert df["anio"].dtype == "int64"
    assert df["anio"].tolist() == [2026, 2022, 2010]
    assert df["codigo_de_institucion"].dtype == "Int64"
    assert df["codigo_de_institucion"].tolist() == [1, 16, 1]
    assert df["codigo_unico"].tolist() == ["I1S1C1J1V1", "I16S1C2J1V1", "I1S1C3J2V2"]
    # Texto: se recortan espacios y vacío = nulo.
    assert df["region_sede"].iloc[0] == "Araucanía"
    assert df["region_sede"].isna().tolist() == [False, False, True]
    assert df["nombre_carrera"].isna().tolist() == [False, False, True]
    # Enteros (Int64): ceros reales se conservan, vacíos son nulos.
    assert df["ano_inicio"].tolist() == [2001, 0, 0]
    assert df["demre"].isna().tolist() == [False, True, False]
    assert df["vacantes_semestre_uno"].isna().tolist() == [False, True, False]
    assert df["demre"].dtype == "Int64"
    # Decimales (float64).
    assert df["ponderacion_notas"].dtype == "float64"
    assert df["ponderacion_notas"].tolist() == pytest.approx([12.5, 0.0, 0.0])
    assert df["arancel_anual"].dtype == "float64"
    assert df["arancel_anual"].iloc[2] == pytest.approx(200.5)


def test_no_informado_por_institucion_es_nulo_en_montos(tmp_path):
    df = leer_oferta(_xlsx(tmp_path / "o.xlsx"))

    assert df["matricula_anual"].isna().tolist() == [False, True, False]
    assert df["matricula_anual"].tolist()[0] == 3000000
    assert df["arancel_anual"].isna().tolist() == [False, True, False]
    assert df["formato_valor"].isna().tolist() == [False, False, True]


def test_texto_inesperado_en_un_monto_falla(tmp_path):
    filas = [list(FILAS[0])]
    filas[0][15] = "mucho"
    with pytest.raises(ValueError):
        leer_oferta(_xlsx(tmp_path / "o.xlsx", filas))


def test_anio_con_formato_desconocido_se_rechaza(tmp_path):
    filas = [list(FILAS[0])]
    filas[0][0] = "2026?"
    with pytest.raises(ValueError, match="OFE_"):
        leer_oferta(_xlsx(tmp_path / "o.xlsx", filas))


def test_hoja_in_es_obligatoria(tmp_path):
    with pytest.raises(ValueError):
        leer_oferta(_xlsx(tmp_path / "o.xlsx", hoja="otra"))


REAL = RAIZ / "data" / "raw" / "oferta.xlsx"


@pytest.mark.lento
@pytest.mark.skipif(not REAL.exists(), reason="falta data/raw/oferta.xlsx (no se versiona)")
def test_base_real_cifras_de_control():
    df = leer_oferta(REAL)

    # Cifras medidas el 2026-12-21 sobre data/raw/oferta.xlsx.
    assert len(df) == 396_003
    assert (df["anio"].min(), df["anio"].max()) == (2010, 2026)
    assert df.loc[df["anio"] == 2026, "codigo_de_institucion"].nunique() == 131
    assert df["codigo_de_institucion"].nunique() == 220
    assert df["codigo_unico"].nunique() == 64_530
    # 408 `No informado por Institución` (OFE_2022) + 16 celdas vacías.
    assert df["arancel_anual"].isna().sum() == 424
