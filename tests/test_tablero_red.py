"""Network layout and drawing data (pure)."""

from itertools import combinations

import pandas as pd

from sies_portal.tablero import red

NODOS = [{"id": i, "r": 10.0, "grupo": "x" if i < 6 else "y"} for i in range(12)]
VINCULOS = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (6, 7), (7, 8), (8, 9), (9, 10), (10, 11)]


def test_layout_is_stable_inside_its_box_and_without_overlaps():
    cajas = {"x": (0, 0, 300, 300), "y": (300, 0, 600, 300)}
    pos = red.disponer(NODOS, VINCULOS, cajas)
    assert pos == red.disponer(NODOS, VINCULOS, cajas)  # same map on every visit
    for n in NODOS:
        x0, y0, x1, y1 = cajas[n["grupo"]]
        assert x0 <= pos[n["id"]][0] <= x1 and y0 <= pos[n["id"]][1] <= y1
    for a, b in combinations(pos.values(), 2):
        assert ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5 >= 20


def test_institution_network_links_each_one_to_its_peers():
    pares = pd.DataFrame({"codigo_ies": [1, 1, 2, 3], "codigo_par": [2, 3, 1, 2], "orden": [1, 2, 1, 1]})
    familias = pd.DataFrame({"codigo_ies": [1, 2, 3], "familia": ["Universidades"] * 3})
    matricula = pd.Series({1: 100, 2: 400, 3: 900})
    datos = red.instituciones(pares, familias, {1: "UNO", 2: "DOS", 3: "TRES"}, matricula, foco=1)
    assert datos["foco"] == "1"
    assert datos["vecinos"] == {"1": ["2", "3"], "2": ["1"], "3": ["2"]}  # nearest first
    assert len(datos["vinculos"]) == 3  # 1-2 is drawn once
    radios = {n["id"]: n["r"] for n in datos["nodos"]}
    assert radios["1"] < radios["2"] < radios["3"]


def test_html_cannot_be_closed_by_a_name():
    datos = {"nodos": [{"id": "1", "nombre": "</script><b>"}], "vinculos": [], "vecinos": {}, "foco": "1"}
    assert "</script><b>" not in red.html(datos, "Red")
