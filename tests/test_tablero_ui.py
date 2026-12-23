import pandas as pd

from sies_portal.tablero.ui import PALETA, linea


def test_line_series_carry_the_theme_palette_explicitly():
    # Streamlit's own theme replaces the layout colorway, so colors must be set on each trace.
    df = pd.DataFrame({"x": [1, 1], "y": [1, 2], "s": ["a", "b"]})
    assert [t.line.color for t in linea(df, "x", "y", "s").data] == PALETA[:2]
