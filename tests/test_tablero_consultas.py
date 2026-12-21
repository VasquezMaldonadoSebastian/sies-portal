import pandas as pd
import pytest

from sies_portal.tablero.consultas import etiquetas_ies, filtrar


def _tabla():
    return pd.DataFrame(
        {
            "anio": [2025, 2026, 2026],
            "codigo_de_institucion": [1, 1, 2],
            "modalidad": ["Presencial", "Presencial", "No Presencial"],
            "region": ["Maule", "Maule", "Metropolitana"],
        }
    )


def test_filtrar_combines_filters_and_ignores_empty_selections():
    r = filtrar(_tabla(), anios=[2026], modalidades=["Presencial"], regiones=[])
    assert r.codigo_de_institucion.tolist() == [1]
    assert len(filtrar(_tabla())) == 3


def test_filtrar_rejects_filter_on_missing_column():
    with pytest.raises(KeyError, match="nivel_global"):
        filtrar(_tabla(), niveles=["Pregrado"])


def test_etiquetas_ies_sorted_by_name_and_optionally_current_only():
    inst = pd.DataFrame({"codigo_ies": [2, 1], "nombre": ["B", "A"], "vigente": [True, False]})
    assert etiquetas_ies(inst) == {1: "A (1)", 2: "B (2)"}
    assert list(etiquetas_ies(inst, solo_vigentes=True)) == [2]
