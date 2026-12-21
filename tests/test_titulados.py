from pathlib import Path

import pandas as pd
import pytest
from openpyxl import Workbook

from sies_portal.pipeline.titulados import leer_titulados

RAIZ = Path(__file__).resolve().parents[1]

# Extracto con el formato del XLSX de SIES: hoja `in`, encabezados con tildes y espacios, año como
# `TIT_<año>`, dos formatos de código de programa y recuentos vacíos.
ENCABEZADO = [
    "AÑO",
    "TOTAL TITULACIONES",
    "TITULACIONES MUJERES POR PROGRAMA",
    "CÓDIGO INSTITUCIÓN",
    "NOMBRE INSTITUCIÓN",
    "REGIÓN",
    "DURACIÓN ESTUDIO CARRERA",
    "CÓDIGO PROGRAMA",
    "RANGO DE EDAD 15 A 19 AÑOS",
    "PROMEDIO EDAD PROGRAMA",
]
FILAS = [
    ["TIT_2025", 12, 7, 1, " UNIVERSIDAD DE CHILE ", "Metropolitana", 10, "I1S1C1J1V1", 0, 25.5],
    ["TIT_2007", 3, None, 13, "UNIVERSIDAD X", "", 8, "I13T5N2", None, None],
]


def _xlsx_sies(ruta: Path, filas=FILAS) -> Path:
    libro = Workbook()
    hoja = libro.active
    hoja.title = "in"
    hoja.append(ENCABEZADO)
    for fila in filas:
        hoja.append(fila)
    libro.save(ruta)
    return ruta


def test_lectura_normaliza_columnas_y_tipos(tmp_path):
    df = leer_titulados(_xlsx_sies(tmp_path / "t.xlsx"))

    assert list(df.columns) == [
        "anio",
        "total_titulaciones",
        "titulaciones_mujeres_por_programa",
        "codigo_de_institucion",
        "nombre_institucion",
        "region",
        "duracion_estudio_carrera",
        "codigo_programa",
        "rango_de_edad_15_a_19_anos",
        "promedio_edad_programa",
    ]
    assert str(df["anio"].dtype) == "int64"
    assert df["anio"].tolist() == [2025, 2007]
    assert df["total_titulaciones"].tolist() == [12, 3]
    assert df["titulaciones_mujeres_por_programa"].isna().tolist() == [False, True]
    assert str(df["titulaciones_mujeres_por_programa"].dtype) == "Int64"
    assert df["codigo_de_institucion"].tolist() == [1, 13]
    assert str(df["codigo_de_institucion"].dtype) == "Int64"
    assert df["nombre_institucion"].iloc[0] == "UNIVERSIDAD DE CHILE"
    assert pd.isna(df["region"].iloc[1])
    assert df["duracion_estudio_carrera"].tolist() == [10, 8]
    assert df["codigo_programa"].tolist() == ["I1S1C1J1V1", "I13T5N2"]
    assert df["rango_de_edad_15_a_19_anos"].isna().tolist() == [False, True]
    assert df["promedio_edad_programa"].dtype == "float64"
    assert df["promedio_edad_programa"].iloc[0] == pytest.approx(25.5)
    assert pd.isna(df["promedio_edad_programa"].iloc[1])


def test_anio_con_formato_desconocido_se_rechaza(tmp_path):
    malas = [["2025?", *FILAS[0][1:]]]

    with pytest.raises(ValueError, match="2025\\?"):
        leer_titulados(_xlsx_sies(tmp_path / "t.xlsx", malas))


def test_recuento_no_numerico_se_rechaza(tmp_path):
    malas = [["TIT_2025", "n/d", *FILAS[0][2:]]]

    with pytest.raises(ValueError):
        leer_titulados(_xlsx_sies(tmp_path / "t.xlsx", malas))


REAL = RAIZ / "data" / "raw" / "titulados.xlsx"


@pytest.mark.lento
@pytest.mark.skipif(not REAL.exists(), reason="falta data/raw/titulados.xlsx")
def test_base_real_cifras_de_control():
    # Cifras medidas el 2026-12-21 sobre TITULADO_2007-2025_web_27_05_2026_E-1.xlsx.
    df = leer_titulados(REAL)

    assert len(df) == 234_074
    assert (df["anio"].min(), df["anio"].max()) == (2007, 2025)
    assert df.loc[df["anio"] == 2025, "total_titulaciones"].sum() == 329_011
    assert df.loc[df["anio"] == 2025, "codigo_de_institucion"].nunique() == 123
