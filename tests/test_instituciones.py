from pathlib import Path

import pandas as pd
import pytest

from sies_portal.pipeline.cli import main
from sies_portal.pipeline.instituciones import tabla_instituciones

RAIZ = Path(__file__).resolve().parents[1]


def _matricula(filas: list[tuple]) -> pd.DataFrame:
    columnas = [
        "anio",
        "codigo_de_institucion",
        "nombre_institucion",
        "clasificacion_institucion_nivel_1",
        "clasificacion_institucion_nivel_2",
        "clasificacion_institucion_nivel_3",
        "acreditacion_institucional",
        "total_matricula",
    ]
    df = pd.DataFrame(filas, columns=columnas)
    df["codigo_de_institucion"] = df["codigo_de_institucion"].astype("Int64")
    df["total_matricula"] = df["total_matricula"].astype("Int64")
    return df


U = "Universidades"
FILAS = [
    # Código 71: dos carreras el mismo año, una con el sufijo de convenio; cambia de acreditación.
    (
        2025,
        71,
        "UNIVERSIDAD DE SANTIAGO DE CHILE",
        U,
        "Universidades Estatales CRUCH",
        "Estatales",
        "NO ACREDITADA",
        100,
    ),
    (
        2026,
        71,
        "UNIVERSIDAD DE SANTIAGO DE CHILE",
        U,
        "Universidades Estatales CRUCH",
        "Estatales",
        "ACREDITADA",
        120,
    ),
    (
        2026,
        71,
        "UNIVERSIDAD DE SANTIAGO DE CHILE (* CARRERA EN CONVENIO U. IBEROAMERICANA)",
        U,
        "Universidades Estatales CRUCH",
        "Estatales",
        "ACREDITADA",
        5,
    ),
    # Código 500: cambió de nombre y de clasificación; cerró en 2020.
    (2010, 500, "INSTITUTO ANTIGUO", "Institutos Profesionales", "IP", "IP privado", "NO ACREDITADA", 40),
    (
        2020,
        500,
        "INSTITUTO NUEVO",
        "Institutos Profesionales",
        "IP",
        "IP privado con fines",
        "ACREDITADA",
        30,
    ),
]


def test_una_fila_por_institucion_con_datos_del_ultimo_anio():
    t = tabla_instituciones(_matricula(FILAS)).set_index("codigo_ies")

    assert list(t.index) == [71, 500]
    usach = t.loc[71]
    assert usach["nombre"] == "UNIVERSIDAD DE SANTIAGO DE CHILE"
    assert usach["tipo"] == U
    assert usach["acreditacion"] == "ACREDITADA"
    assert (usach["anio_desde"], usach["anio_hasta"]) == (2025, 2026)
    assert usach["vigente"]
    assert usach["matricula_ultimo_anio"] == 125

    cerrada = t.loc[500]
    assert cerrada["nombre"] == "INSTITUTO NUEVO"
    assert cerrada["clasificacion_3"] == "IP privado con fines"
    assert not cerrada["vigente"]
    assert cerrada["matricula_ultimo_anio"] == 30
    assert cerrada["nombres_historicos"] == "INSTITUTO ANTIGUO | INSTITUTO NUEVO"


def test_columnas_del_contrato():
    t = tabla_instituciones(_matricula(FILAS))

    assert list(t.columns) == [
        "codigo_ies",
        "nombre",
        "tipo",
        "clasificacion_2",
        "clasificacion_3",
        "acreditacion",
        "anio_desde",
        "anio_hasta",
        "vigente",
        "matricula_ultimo_anio",
        "nombres_historicos",
    ]


def test_codigo_vacio_se_rechaza():
    filas = [*FILAS, (2026, None, "SIN CODIGO", U, "x", "y", "ACREDITADA", 1)]

    with pytest.raises(ValueError, match="sin código"):
        tabla_instituciones(_matricula(filas))


def test_cli_procesa_instituciones_a_outputs(tmp_path, capsys):
    interim = tmp_path / "interim"
    interim.mkdir()
    _matricula(FILAS).to_parquet(interim / "matricula.parquet", index=False)
    salidas = tmp_path / "outputs"

    codigo = main(["procesar", "instituciones", "--datos", str(tmp_path), "--salidas", str(salidas)])

    assert codigo == 0
    t = pd.read_parquet(salidas / "instituciones.parquet")
    assert len(t) == 2
    salida = capsys.readouterr().out
    assert "2 instituciones" in salida
    assert "1 vigentes" in salida


@pytest.mark.skipif(
    not (RAIZ / "data" / "interim" / "matricula.parquet").exists(), reason="matrícula real no procesada"
)
def test_tabla_real():
    t = tabla_instituciones(pd.read_parquet(RAIZ / "data" / "interim" / "matricula.parquet"))

    # Cifras de control medidas el 2026-12-20 sobre el corte del 10-07-2026.
    assert len(t) == 217
    assert int(t["vigente"].sum()) == 116
    assert t["codigo_ies"].is_unique
    assert not t["nombre"].str.contains("CONVENIO").any()
