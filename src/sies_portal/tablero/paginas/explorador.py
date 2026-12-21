"""Explorador: filtros combinables sobre la matrícula por institución y tabla descargable."""

import streamlit as st

from sies_portal.analisis.agregados import con_grupos, matricula_por
from sies_portal.tablero.consultas import PREGRADO, etiquetas_ies, filtrar
from sies_portal.tablero.datos import tabla
from sies_portal.tablero.ui import fuente

DIMENSIONES = {
    "Año": "anio",
    "Institución": "institucion",
    "Región de la sede": "region",
    "Modalidad": "modalidad",
    "Nivel": "nivel_global",
    "Área del conocimiento": "area_del_conocimiento",
    "Tipo de institución": "grupo",
}

matricula = tabla("matricula_ies")
etiquetas = etiquetas_ies(tabla("instituciones"))

st.title("Explorador de matrícula")
with st.sidebar:
    st.header("Filtros")
    desde, hasta = st.slider(
        "Años", int(matricula.anio.min()), int(matricula.anio.max()), (2016, int(matricula.anio.max()))
    )
    regiones = st.multiselect("Región de la sede", sorted(matricula.region.unique()))
    modalidades = st.multiselect("Modalidad", sorted(matricula.modalidad.unique()))
    niveles = st.multiselect("Nivel", sorted(matricula.nivel_global.unique()), default=[PREGRADO])
    areas = st.multiselect("Área del conocimiento", sorted(matricula.area_del_conocimiento.unique()))
    codigos = st.multiselect("Institución", list(etiquetas), format_func=etiquetas.get)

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
elegidas = st.multiselect("Agrupar por", list(DIMENSIONES), default=["Año", "Tipo de institución"])
if not elegidas:
    st.warning("Elige al menos una dimensión para agrupar.")
    st.stop()

resultado = matricula_por(datos, [DIMENSIONES[d] for d in elegidas]).rename(
    columns={v: k for k, v in DIMENSIONES.items()}
)
st.caption(f"{len(resultado):,} filas".replace(",", "."))
st.dataframe(
    resultado,
    hide_index=True,
    use_container_width=True,
    column_config={
        "pct_mujeres": st.column_config.NumberColumn("% mujeres", format="%.1f"),
        "brecha_pp": st.column_config.NumberColumn("Brecha M−H (pp)", format="%.1f"),
    },
)
st.download_button(
    "Descargar CSV",
    resultado.to_csv(index=False).encode("utf-8-sig"),
    file_name="sies_matricula_explorador.csv",
    mime="text/csv",
)
fuente(
    "La modalidad no viene informada en 2007–2010 («Sin información»). "
    "La brecha se calcula entre mujeres y hombres; la categoría no binaria existe desde 2023."
)
