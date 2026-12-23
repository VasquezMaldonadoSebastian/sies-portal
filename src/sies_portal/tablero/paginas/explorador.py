"""Explorador: filtros combinables sobre la matrícula por institución y tabla descargable."""

import streamlit as st

from sies_portal.analisis.agregados import con_grupos, matricula_por
from sies_portal.tablero.consultas import PREGRADO, etiquetas_ies, filtrar
from sies_portal.tablero.datos import tabla
from sies_portal.tablero.ui import csv_local, fuente, glosario, numero, tabla_local

DIMENSIONES = {
    "Año": "anio",
    "Institución": "institucion",
    "Región de la sede": "region",
    "Modalidad": "modalidad",
    "Nivel": "nivel_global",
    "Área del conocimiento": "area_del_conocimiento",
    "Tipo de institución": "grupo",
}

COLUMNAS = {
    "total": "Matrícula",
    "mujeres": "Mujeres",
    "hombres": "Hombres",
    "no_binarios": "No binario o indefinido",
    "pct_mujeres": "% mujeres",
    "brecha_pp": "Brecha M−H (pp)",
}
DECIMALES = {c: 1 if c in ("% mujeres", "Brecha M−H (pp)") else 0 for c in COLUMNAS.values()}

matricula = tabla("matricula_ies")
etiquetas = etiquetas_ies(tabla("instituciones"))

st.title("Explorador de matrícula")
st.write("Filtra en el panel lateral, elige cómo agrupar y descarga la tabla.")
with st.sidebar:
    st.header("Filtros")
    desde, hasta = st.slider(
        "Años", int(matricula.anio.min()), int(matricula.anio.max()), (2016, int(matricula.anio.max()))
    )
    regiones = st.multiselect("Región de la sede", sorted(matricula.region.unique()), placeholder="Todas")
    modalidades = st.multiselect("Modalidad", sorted(matricula.modalidad.unique()), placeholder="Todas")
    niveles = st.multiselect(
        "Nivel", sorted(matricula.nivel_global.unique()), default=[PREGRADO], placeholder="Todos"
    )
    areas = st.multiselect(
        "Área del conocimiento", sorted(matricula.area_del_conocimiento.unique()), placeholder="Todas"
    )
    codigos = st.multiselect("Institución", list(etiquetas), format_func=etiquetas.get, placeholder="Todas")

datos = filtrar(
    matricula,
    anios=range(desde, hasta + 1),
    regiones=regiones,
    modalidades=modalidades,
    niveles=niveles,
    areas=areas,
    codigos=codigos,
)
datos = con_grupos(datos, tabla("grupos"), "tipo").assign(
    institucion=lambda d: d.codigo_de_institucion.map(etiquetas)
)
elegidas = st.multiselect(
    "Agrupar por", list(DIMENSIONES), default=["Año", "Tipo de institución"], placeholder="Elige una o más"
)
if not elegidas:
    st.warning("Elige al menos una dimensión para agrupar.")
    st.stop()

resultado = matricula_por(datos, [DIMENSIONES[d] for d in elegidas]).rename(
    columns={v: k for k, v in DIMENSIONES.items()} | COLUMNAS
)
if resultado.empty:
    st.info("No hay matrícula con estos filtros. Quita alguno en el panel lateral para ver resultados.")
    st.stop()
st.caption(f"{numero(len(resultado))} filas")
st.dataframe(tabla_local(resultado, DECIMALES), hide_index=True, width="stretch")
st.download_button(
    "Descargar CSV",
    csv_local(resultado, DECIMALES),
    file_name=f"sies_matricula_{desde}_{hasta}.csv",
    mime="text/csv",
    icon=":material/download:",
)
glosario("brecha", "pp")
fuente(
    "La modalidad no viene informada en 2007–2010 («Sin información»). "
    "La brecha se calcula entre mujeres y hombres; la categoría no binaria existe desde 2023."
)
