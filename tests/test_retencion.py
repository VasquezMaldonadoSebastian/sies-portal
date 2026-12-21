from pathlib import Path

import openpyxl
import pandas as pd
import pytest

from sies_portal.pipeline.retencion import leer_retencion

RAIZ = Path(__file__).resolve().parents[1]
HOJA = "Retención 1er año x IES"
NOTA = "Considera cohortes desde 10 casos para cada año de referencia."


def _libro(ruta: Path, filas: list[list]) -> Path:
    wb = openpyxl.Workbook()
    wb.active.title = "Indice"
    ws = wb.create_sheet(HOJA)
    for fila in filas:
        ws.append(fila)
    wb.save(ruta)
    return ruta


ENCABEZADO = ["Cod. Institución", "Nombre de la institución", 2024, 2025]
FILAS = [
    ["RETENCIÓN 1er AÑO DE PREGRADO - Evolución cohortes 2024 - 2025"],
    [],
    ["Evolución de Retención de 1er año - CFT"],
    ENCABEZADO,
    [959, "CFT ACADEMIA CHILENA DE YOGA", "n/a", 0.5652173913043478],
    [382, "CFT ALPES", 0.6896551724137931, 1],
    [NOTA],
    [],
    ["Evolución de Retención de 1er año de carreras técnicas - IP"],
    ENCABEZADO,
    [99, "IP AGRARIO ADOLFO MATTHEI", 0.8360655737704918, 0.7246376811594203],
    [NOTA],
    [],
    ["Fuente: Servicio de Información de Educación Superior (SIES)"],
]


def test_lee_los_bloques_en_formato_largo(tmp_path):
    df = leer_retencion(_libro(tmp_path / "r.xlsx", FILAS))

    assert list(df.columns) == [
        "tipo_institucion",
        "alcance",
        "codigo_de_institucion",
        "nombre_institucion",
        "cohorte",
        "tasa_retencion",
    ]
    assert len(df) == 6
    assert df["codigo_de_institucion"].dtype == "Int64"
    assert df["cohorte"].dtype == "int64"
    yoga = df[df["codigo_de_institucion"] == 959].set_index("cohorte")["tasa_retencion"]
    assert pd.isna(yoga[2024])
    assert yoga[2025] == pytest.approx(0.5652173913043478)
    alpes = df[df["codigo_de_institucion"] == 382].set_index("cohorte")
    assert alpes.loc[2025, "tasa_retencion"] == 1.0
    assert set(alpes["tipo_institucion"]) == {"CFT"}
    assert set(alpes["alcance"]) == {"total"}
    ip = df[df["codigo_de_institucion"] == 99]
    assert set(ip["tipo_institucion"]) == {"IP"}
    assert set(ip["alcance"]) == {"carreras técnicas"}


def test_celda_vacia_es_sin_dato(tmp_path):
    # El informe 2026 trae una celda vacía (IP IPG, carreras profesionales, cohorte 2022) en vez de «n/a».
    filas = [r[:] for r in FILAS]
    filas[10] = [99, "IP AGRARIO ADOLFO MATTHEI", None, 0.72]

    df = leer_retencion(_libro(tmp_path / "r.xlsx", filas))

    ip = df[df["codigo_de_institucion"] == 99].set_index("cohorte")["tasa_retencion"]
    assert pd.isna(ip[2024])
    assert ip[2025] == pytest.approx(0.72)


def test_tasa_fuera_de_rango_se_rechaza(tmp_path):
    filas = [r[:] for r in FILAS]
    filas[5] = [382, "CFT ALPES", 0.69, 1.4]

    with pytest.raises(ValueError, match="1.4"):
        leer_retencion(_libro(tmp_path / "r.xlsx", filas))


def test_texto_desconocido_en_tasa_se_rechaza(tmp_path):
    filas = [r[:] for r in FILAS]
    filas[5] = [382, "CFT ALPES", "s/i", 0.7]

    with pytest.raises(ValueError, match="s/i"):
        leer_retencion(_libro(tmp_path / "r.xlsx", filas))


def test_hoja_sin_bloques_se_rechaza(tmp_path):
    with pytest.raises(ValueError, match="bloques"):
        leer_retencion(_libro(tmp_path / "r.xlsx", [["sin tablas"]]))


@pytest.mark.skipif(not (RAIZ / "data" / "raw" / "retencion.xlsx").exists(), reason="base real no descargada")
def test_base_real_de_retencion():
    df = leer_retencion(RAIZ / "data" / "raw" / "retencion.xlsx")
    total = df[df["alcance"] == "total"]

    # Cifras de control medidas el 2026-12-21 sobre el informe 2026 (cohortes 2007–2025).
    assert (df["cohorte"].min(), df["cohorte"].max()) == (2007, 2025)
    assert total.groupby("tipo_institucion")["codigo_de_institucion"].nunique().to_dict() == {
        "CFT": 31,
        "IP": 23,
        "Universidad": 51,
    }
    assert sorted(df["alcance"].unique()) == ["carreras profesionales", "carreras técnicas", "total"]
    uch = total[(total["codigo_de_institucion"] == 70) & (total["cohorte"] == 2025)]["tasa_retencion"]
    assert uch.item() == pytest.approx(0.887551338337346)
