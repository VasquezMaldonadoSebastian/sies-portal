from pathlib import Path

import openpyxl
import pandas as pd
import pytest

from sies_portal.pipeline.personal_academico import leer_personal_academico

RAIZ = Path(__file__).resolve().parents[1]

# Encabezado de tres niveles como el de SIES: los grupos son celdas combinadas (solo la primera trae
# texto) y hay hojas con hojas auxiliares que no se leen.
BASE = ["Periodo", "Código institución", "Nombre institución", "Tipo institución I"]
GRUPOS = [
    # (nivel 1, nivel 2, hojas hijas)
    ("N° por institución", None, ["Total Mujeres", "Total Hombres", "Total General"]),
    ("Promedio de edad", None, ["Promedio Mujeres", "Promedio Hombres"]),
    ("Rango de edad", "Mujeres", ["Menos de 35", "Sin información"]),
    (None, "Hombres", ["Menos de 35", "Sin información"]),
]


def _encabezado(niveles: int) -> list[list]:
    filas = [[None] * 4 for _ in range(niveles)]
    filas[0] = list(BASE)
    for nivel1, nivel2, hojas in GRUPOS:
        for i, hoja in enumerate(hojas):
            col = [None] * niveles
            if nivel1 and i == 0:
                col[0] = nivel1
            if nivel2 and i == 0:
                col[1] = nivel2
            col[niveles - 1] = hoja
            for fila, valor in zip(filas, col, strict=True):
                fila.append(valor)
    return filas


def _hoja(wb, nombre, niveles, datos, nota=None):
    ws = wb.create_sheet(nombre)
    if nota:
        ws.append([nota])
    for fila in _encabezado(niveles):
        ws.append(fila)
    for fila in datos:
        ws.append(fila)


def _xlsx(ruta: Path, periodo2="PAC_2007") -> Path:
    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    # año, código, nombre, tipo | total M, H, general | promedio M, H | rango M: <35, s/i | rango H: <35, s/i
    numero = [
        ["PAC_2026", 1, " UNIV A ", "Universidades", 3, 2, 5, 40.5, 41.5, 1, None, None, 2],
        [periodo2, 13, "UNIV B", "Universidades", None, 4, 4, None, 50.0, None, None, 3, 1],
    ]
    jce = [
        ["PAC_2026", 1, " UNIV A ", "Universidades", 2.5, 1.5, 4.0, 40.5, 41.5, 0.5, None, None, 1.5],
        [periodo2, 13, "UNIV B", "Universidades", None, 3.25, 3.25, None, 50.0, None, None, 2.0, 1.25],
    ]
    _hoja(wb, "BD_Acádemicos_Número", 3, numero)
    _hoja(wb, "BD_Académicos_JCE", 4, jce, nota="*Nota sobre el cálculo de JCE")
    wb.create_sheet("Glosario").append(["no se lee"])
    wb.save(ruta)
    return ruta


def test_columnas_planas_unicas_y_deterministas(tmp_path):
    hojas = leer_personal_academico(_xlsx(tmp_path / "p.xlsx"))

    assert set(hojas) == {"numero", "jce"}
    esperadas = [
        "anio",
        "codigo_de_institucion",
        "nombre_institucion",
        "tipo_institucion_i",
        "n_por_institucion_total_mujeres",
        "n_por_institucion_total_hombres",
        "n_por_institucion_total_general",
        "promedio_de_edad_promedio_mujeres",
        "promedio_de_edad_promedio_hombres",
        "rango_de_edad_mujeres_menos_de_35",
        "rango_de_edad_mujeres_sin_informacion",
        "rango_de_edad_hombres_menos_de_35",
        "rango_de_edad_hombres_sin_informacion",
    ]
    for df in hojas.values():
        assert list(df.columns) == esperadas
        assert df.columns.is_unique


def test_tipos_y_valores_numero(tmp_path):
    df = leer_personal_academico(_xlsx(tmp_path / "p.xlsx"))["numero"]

    assert df["anio"].dtype == "int64"
    assert df["anio"].tolist() == [2026, 2007]
    assert df["codigo_de_institucion"].dtype == "Int64"
    assert df["codigo_de_institucion"].tolist() == [1, 13]
    assert df["nombre_institucion"].tolist() == ["UNIV A", "UNIV B"]
    assert df["n_por_institucion_total_general"].dtype == "Int64"
    # Celda vacía en un conteo = 0 (verificado en la base real: así suman el total).
    assert df["n_por_institucion_total_mujeres"].tolist() == [3, 0]
    assert df["rango_de_edad_hombres_sin_informacion"].tolist() == [2, 1]
    assert df["rango_de_edad_mujeres_sin_informacion"].tolist() == [0, 0]
    # Los promedios no son conteos: vacío sigue siendo nulo.
    assert df["promedio_de_edad_promedio_mujeres"].dtype == "float64"
    assert df["promedio_de_edad_promedio_mujeres"].iloc[0] == pytest.approx(40.5)
    assert pd.isna(df["promedio_de_edad_promedio_mujeres"].iloc[1])


def test_jce_es_decimal_y_salta_la_nota(tmp_path):
    df = leer_personal_academico(_xlsx(tmp_path / "p.xlsx"))["jce"]

    assert len(df) == 2
    assert df["anio"].tolist() == [2026, 2007]
    assert df["n_por_institucion_total_general"].dtype == "float64"
    assert df["n_por_institucion_total_mujeres"].tolist() == [2.5, 0.0]
    assert df["rango_de_edad_hombres_sin_informacion"].tolist() == [1.5, 1.25]


def test_anio_con_formato_desconocido_se_rechaza(tmp_path):
    with pytest.raises(ValueError, match="2007"):
        leer_personal_academico(_xlsx(tmp_path / "p.xlsx", periodo2="2007?"))


def test_hoja_faltante_falla(tmp_path):
    ruta = tmp_path / "p.xlsx"
    wb = openpyxl.Workbook()
    wb.active.title = "otra"
    wb.save(ruta)
    with pytest.raises(ValueError, match="hoja"):
        leer_personal_academico(ruta)


# Cifras medidas el 2026-12-21 sobre PAC_web_2008_2026_SIES_EE.xlsx.
REAL = RAIZ / "data" / "raw" / "personal_academico.xlsx"


@pytest.mark.skipif(not REAL.exists(), reason="falta data/raw/personal_academico.xlsx")
def test_base_real_cifras_de_control():
    hojas = leer_personal_academico(REAL)

    totales = {"numero": "n_de_academicos_por_insitucion_total", "jce": "n_de_jce_por_institucion_total"}
    # Grupos cuya suma cierra con el total general en todas las filas (los de edad y región de JCE no).
    grupos = {
        "numero": [
            "nivel_de_formacion",
            "_region_",
            "nacionalidad",
            "instituciones_en_que",
            "rango_de_horas",
        ],
        "jce": ["nivel_de_formacion", "nacionalidad", "rango_de_horas", "_en_1_"],
    }
    for clave, df in hojas.items():
        assert len(df) == 2820
        assert df["anio"].min() == 2008
        assert df["anio"].max() == 2026
        assert df.columns.is_unique
        assert df["codigo_de_institucion"].nunique() == 208
        assert df[df["anio"] == 2026]["codigo_de_institucion"].nunique() == 117
        total = df[f"{totales[clave]}_general"]
        por_sexo = df[[f"{totales[clave]}_{s}" for s in ("mujeres", "hombres", "no_binarios_o_indefinidos")]]
        assert (por_sexo.sum(axis=1) - total).abs().max() < 1e-6
        for grupo in grupos[clave]:
            cols = [c for c in df.columns if grupo in c and not c.startswith("promedio")]
            assert cols
            assert (df[cols].sum(axis=1) - total).abs().max() < 1e-6, grupo
