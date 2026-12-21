"""Panorama nacional: totales del último año y evolución por tipo de institución."""

import streamlit as st

from sies_portal.analisis.agregados import con_grupos, matricula_por
from sies_portal.tablero.consultas import PREGRADO, filtrar
from sies_portal.tablero.datos import tabla
from sies_portal.tablero.ui import fuente, kpis, linea, numero

matricula = tabla("matricula_ies")
ultimo = int(matricula["anio"].max())

st.title("Educación superior en Chile")
st.caption(f"Datos abiertos SIES / MiFuturo · último año {ultimo}")

nacional = matricula_por(matricula, ["anio"]).set_index("anio")
actual, previo = nacional.loc[ultimo], nacional.loc[ultimo - 1]
primer_anio = matricula.groupby("anio")["total_matricula_primer_ano"].sum()
pregrado = matricula_por(filtrar(matricula, niveles=[PREGRADO]), ["anio"]).set_index("anio")


def variacion(nuevo: float, viejo: float) -> str:
    return f"{(nuevo / viejo - 1) * 100:+.1f}% vs {ultimo - 1}"


brecha = f"{actual.pct_mujeres - previo.pct_mujeres:+.1f} pp"
kpis(
    [
        ("Matrícula total", numero(actual.total), variacion(actual.total, previo.total)),
        ("Matrícula de pregrado", numero(pregrado.loc[ultimo].total), None),
        ("Mujeres", f"{numero(actual.pct_mujeres, 1)}%", brecha),
        (
            "Primer año",
            numero(primer_anio.loc[ultimo]),
            variacion(primer_anio.loc[ultimo], primer_anio.loc[ultimo - 1]),
        ),
    ]
)

por_tipo = matricula_por(con_grupos(matricula, tabla("grupos"), "tipo"), ["anio", "grupo"])
st.plotly_chart(
    linea(por_tipo, "anio", "total", "grupo", "Matrícula por tipo de institución"), use_container_width=True
)
st.plotly_chart(
    linea(por_tipo, "anio", "pct_mujeres", "grupo", "Porcentaje de mujeres por tipo de institución"),
    use_container_width=True,
)
fuente(
    "Fuente: SIES, base de matrícula. El crecimiento desde 2016 es casi todo no presencial; "
    "ver el informe de exploración (docs/informe_exploracion.md)."
)
