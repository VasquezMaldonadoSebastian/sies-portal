import pandas as pd
import pytest

from sies_portal.tablero.ui import PALETA, csv_local, linea, nombre_corto, porcentaje, tabla_local, variacion

DF = pd.DataFrame({"x": [1, 1], "y": [1234.5, 2], "s": ["a", "b"]})


def test_line_series_carry_the_theme_palette_explicitly():
    # Streamlit's own theme replaces the layout colorway, so colors must be set on each trace.
    assert [t.line.color for t in linea(DF, "x", "y", "s").data] == PALETA[:2]


def test_line_series_differ_by_marker_and_use_dashes_only_when_crowded():
    a, b = linea(DF, "x", "y", "s").data
    assert a.marker.symbol != b.marker.symbol
    assert a.line.dash == b.line.dash == "solid"
    muchas = pd.DataFrame({"x": 1, "y": range(6), "s": list("abcdef")})
    assert len({t.line.dash for t in linea(muchas, "x", "y", "s").data}) > 1


def test_line_uses_chilean_separators_and_readable_axes():
    fig = linea(DF, "x", "y", "s", eje_y="Estudiantes")
    assert fig.layout.separators == ",."
    assert fig.layout.yaxis.title.text == "Estudiantes" and fig.layout.xaxis.title.text is None
    assert fig.layout.yaxis.tickformat == ",.0f"  # full thousands, never "120k"
    assert fig.layout.legend.title.text is None
    assert linea(DF, "x", "y", decimales=1).layout.yaxis.hoverformat == ",.1f"


def test_line_can_highlight_one_series():
    fig = linea(DF, "x", "y", "s", resaltar="b")
    ancho = {t.name: t.line.width for t in fig.data}
    assert ancho["b"] > ancho["a"]
    # and it always takes the first colour and a solid line, whatever its position in the data
    b = next(t for t in fig.data if t.name == "b")
    assert b.line.color == PALETA[0] and b.line.dash == "solid"


@pytest.mark.parametrize(
    ("valor", "unidad", "texto"),
    [
        (6.74, "%", "+6,7 % vs 2025"),
        (-0.2, "pp", "-0,2 pp vs 2025"),
        (None, "%", None),
        (-0.02, "pp", "sin cambio vs 2025"),
    ],
)
def test_deltas_use_decimal_comma(valor, unidad, texto):
    assert variacion(valor, unidad, 2025) == texto


def test_percentage_and_missing_value():
    assert porcentaje(53.27) == "53,3 %"
    assert porcentaje(None) == "s/d" and porcentaje(float("nan")) == "s/d"


def test_table_keeps_numbers_for_sorting_and_shows_them_in_chilean_format():
    df = pd.DataFrame({"n": [141711, 5], "p": [52.24, None], "t": ["a", "b"], "Año": [2026, 2025]})
    r = tabla_local(df, {"p": 1, "n": 0})
    assert r.data["n"].dtype.kind == "i"
    html = r.to_html()
    assert "141.711" in html and "52,2" in html and "s/d" in html and ">2026<" in html


def test_huge_tables_skip_the_styler():
    df = pd.DataFrame({"n": range(200_001)})
    assert tabla_local(df, {"n": 0}) is df


def test_csv_opens_in_chilean_excel():
    texto = csv_local(pd.DataFrame({"Región": ["Ñuble"], "% mujeres": [52.17379]}), {"% mujeres": 1})
    assert texto.decode("utf-8-sig").splitlines() == ["Región;% mujeres", "Ñuble;52,2"]


def test_short_names():
    assert nombre_corto("UNIVERSIDAD CATOLICA DE TEMUCO") == "U. CATOLICA DE TEMUCO"
    assert nombre_corto("PONTIFICIA UNIVERSIDAD CATOLICA DE CHILE") == "P. U. CATOLICA DE CHILE"
    assert nombre_corto("IP AIEP") == "IP AIEP"
