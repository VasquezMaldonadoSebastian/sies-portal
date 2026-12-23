"""Inicio: la institución elegida frente a sus pares y, debajo, el panorama nacional."""

from pathlib import Path

import streamlit as st

from sies_portal.analisis.agregados import con_grupos, matricula_por
from sies_portal.tablero.consultas import PREGRADO, filtrar
from sies_portal.tablero.datos import TABLAS_PARES, faltantes, tabla
from sies_portal.tablero.institucion import COMPARADOR, FICHA, PARES, enlace, selector
from sies_portal.tablero.pares_datos import comparar
from sies_portal.tablero.ui import fuente, kpis, linea, numero, porcentaje, variacion

matricula = tabla("matricula_ies")
ultimo = int(matricula["anio"].max())

st.title("Educación superior en Chile")
st.caption(f"Datos abiertos SIES / MiFuturo · último año {ultimo}")

st.subheader("Tu institución")
codigo = selector("sel_inicio")
propia = matricula_por(filtrar(matricula, codigos=[codigo]), ["anio"]).set_index("anio")
if propia.empty:
    st.info("Esta institución no tiene matrícula publicada.")
else:
    anio = int(propia.index.max())
    fila = propia.loc[anio]
    antes = propia.loc[anio - 1] if anio - 1 in propia.index else None
    crecimiento = None if antes is None else (fila.total / antes.total - 1) * 100
    tarjetas = [
        (
            f"Matrícula {anio}",
            numero(fila.total),
            variacion(crecimiento, "%", anio - 1),
            propia["total"].tolist(),
        )
    ]
    pares = None if faltantes(TABLAS_PARES) else tabla("pares_ies")
    if pares is not None:
        indicadores = tabla("indicadores_ies")
        historia = indicadores[indicadores["codigo_ies"] == codigo].sort_values("anio")
        filas = comparar(indicadores, pares, codigo).set_index("indicador")
        con_pares = codigo in set(pares["codigo_ies"])
        for indicador, rotulo, unidad in [
            ("retencion", "Retención 1er año", " %"),
            ("titulados_por_100", "Titulados por 100 est.", ""),
            ("estudiantes_por_jce", "Estudiantes por JCE", ""),
        ]:
            dato = filas.loc[indicador]
            valor = porcentaje(dato.institucion).removesuffix(" %")
            nota = f"sus pares: {numero(dato.mediana_pares, 1)}{unidad}" if con_pares else None
            valor = valor if valor == "s/d" else valor + unidad
            serie = historia[indicador].dropna().tolist()
            tarjetas.append((f"{rotulo} {int(dato.anio)}", valor, nota, serie if len(serie) > 1 else None))
    kpis(tarjetas)
    if pares is not None and con_pares:
        st.caption(
            "«Sus pares» es la mediana de las 8 instituciones de perfil más parecido. "
            "La curva muestra los años anteriores."
        )
with st.container(horizontal=True):
    enlace(FICHA, codigo)
    enlace(PARES, codigo)
    enlace(COMPARADOR, codigo, "Comparar con otras")

st.subheader("Panorama nacional")
nacional = matricula_por(matricula, ["anio"]).set_index("anio")
actual, previo = nacional.loc[ultimo], nacional.loc[ultimo - 1]
primer_anio = matricula.groupby("anio")["total_matricula_primer_ano"].sum()
pregrado = matricula_por(filtrar(matricula, niveles=[PREGRADO]), ["anio"]).set_index("anio")


def cambio(nuevo: float, viejo: float) -> str | None:
    return variacion((nuevo / viejo - 1) * 100, "%", ultimo - 1)


brecha = variacion(actual.pct_mujeres - previo.pct_mujeres, "pp", ultimo - 1)
kpis(
    [
        ("Matrícula total", numero(actual.total), cambio(actual.total, previo.total)),
        ("Matrícula de pregrado", numero(pregrado.loc[ultimo].total), None),
        ("Mujeres", porcentaje(actual.pct_mujeres), brecha),
        (
            "Primer año",
            numero(primer_anio.loc[ultimo]),
            cambio(primer_anio.loc[ultimo], primer_anio.loc[ultimo - 1]),
        ),
    ]
)

por_tipo = matricula_por(con_grupos(matricula, tabla("grupos"), "tipo"), ["anio", "grupo"])
izquierda, derecha = st.columns(2)
izquierda.plotly_chart(
    linea(por_tipo, "anio", "total", "grupo", "Matrícula por tipo de institución", eje_y="Estudiantes"),
    width="stretch",
)
derecha.plotly_chart(
    linea(
        por_tipo, "anio", "pct_mujeres", "grupo", "Mujeres por tipo de institución", eje_y="%", decimales=1
    ),
    width="stretch",
)
st.caption(
    "En 2026 el CFT INACAP pasó al IP INACAP: por eso bajan los CFT y suben los IP ese año. "
    "También cambia la proporción de mujeres de ambos."
)
fuente("Fuente: SIES, base de matrícula. El crecimiento desde 2016 es casi todo no presencial.")

st.divider()
_, centro, _ = st.columns([1, 2, 1])
centro.image(str(Path(__file__).resolve().parents[1] / "dgob.jpg"), width="stretch")
centro.markdown(
    "Dedicado al equipo DGOB de la Universidad Católica de Temuco, con cariño y gratitud.",
    text_alignment="center",
)
