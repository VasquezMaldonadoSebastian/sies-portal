"""Ficha de una institución: perfil, indicadores y series en un solo lugar."""

import plotly.express as px
import streamlit as st

from sies_portal.tablero import ficha_datos as fd
from sies_portal.tablero.datos import tabla
from sies_portal.tablero.institucion import COMPARADOR, PARES, enlace, selector
from sies_portal.tablero.ui import (
    PALETA,
    estilo_figura,
    fuente,
    glosario,
    kpis,
    linea,
    numero,
    porcentaje,
    tabla_local,
    variacion,
)

instituciones = tabla("instituciones")
matricula = tabla("matricula_ies")
titulados = tabla("titulados_ies")
personal = tabla("personal_ies")
retencion = tabla("retencion_ies")
grupos = tabla("grupos")

st.title("Ficha de institución")
incluir_historicas = st.toggle("Incluir instituciones históricas (ya sin matrícula)", value=False)
codigo = selector("sel_ficha", historicas=incluir_historicas)

fila = instituciones[instituciones["codigo_ies"] == codigo].iloc[0]
st.header(fila["nombre"])
st.caption(
    f"{fila['tipo']} · {fila['clasificacion_3']} · Acreditación: {fila['acreditacion']} · "
    f"Datos {fila['anio_desde']}–{fila['anio_hasta']}"
)
pertenece = fd.pertenencias(grupos, codigo)
rotulos = {"propiedad": "Propiedad", "red": "Redes"}  # type and CRUCH are already in the line above
propias = [f"{rotulos[d]}: {', '.join(pertenece[d])}" for d in rotulos if d in pertenece]
if propias:
    st.caption(" · ".join(propias))

with st.container(horizontal=True):
    enlace(PARES, codigo)
    enlace(COMPARADOR, codigo, "Comparar con otras")

res = fd.resumen(matricula, titulados, personal, retencion, codigo)
if res["anio"] is None:
    st.info("Esta institución no tiene matrícula publicada.")
    st.stop()
anio = res["anio"]
staff = res["personal"]


def con_anio(rotulo: str, valor: int | None) -> str:
    return rotulo if valor is None else f"{rotulo} {valor}"


anio_staff = None if staff is None else staff["anio"]
kpis(
    [
        (f"Matrícula {anio}", numero(res["matricula"]), variacion(res["matricula_var_pct"], "%", anio - 1)),
        (f"Primer año {anio}", numero(res["primer_anio"]), None),
        (
            f"Mujeres {anio}",
            porcentaje(res["pct_mujeres"]),
            variacion(res["pct_mujeres_delta_pp"], "pp", anio - 1),
        ),
        (
            con_anio("Retención 1er año", res["retencion_cohorte"]),
            porcentaje(None if res["retencion"] is None else res["retencion"] * 100),
            None,
        ),
    ]
)
kpis(
    [
        (
            con_anio("Titulados", res["titulados_anio"]),
            "s/d" if res["titulados"] is None else numero(res["titulados"]),
            None,
        ),
        (con_anio("Académicos", anio_staff), "s/d" if staff is None else numero(staff["academicos"]), None),
        (con_anio("JCE", anio_staff), "s/d" if staff is None else numero(staff["jce"], 1), None),
        (
            con_anio("Con doctorado", anio_staff),
            porcentaje(None if staff is None else staff["pct_doctores"]),
            None,
        ),
    ]
)
st.caption("Cada cifra lleva su año: SIES publica titulados y retención después que la matrícula.")
glosario("retencion", "JCE", "pp", "CRUCH", "red", "esperado")

en_matricula, en_genero, en_resultados, en_personal = st.tabs(
    ["Matrícula", "Género", "Retención y titulados", "Personal académico"]
)

with en_matricula:
    st.subheader("Evolución por modalidad")
    por_modalidad = fd.matricula_por_modalidad(matricula, codigo)
    st.plotly_chart(linea(por_modalidad, "anio", "total", "modalidad", eje_y="Estudiantes"), width="stretch")
    st.caption("La modalidad figura como «Sin información» entre 2007 y 2010.")

    por_region = fd.matricula_por_region(matricula, codigo, anio)
    st.subheader(f"Región de la sede, {anio}")
    if len(por_region) == 1:
        st.write(f"Toda su matrícula está en **{por_region['region'].iloc[0]}**.")
    else:
        fig = estilo_figura(
            px.bar(por_region, x="total", y="region", orientation="h", color_discrete_sequence=PALETA)
        )
        fig.update_traces(hovertemplate="%{y}: %{x:,.0f}<extra></extra>")
        fig.update_xaxes(title_text="Estudiantes", tickformat=",.0f")
        fig.update_yaxes(title_text=None, autorange="reversed")
        st.plotly_chart(fig, width="stretch")
    fuente("Fuente: SIES, base de matrícula (todos los niveles y modalidades).")

with en_genero:
    st.subheader(f"Mujeres en pregrado: observado y esperado, {anio}")
    genero = fd.pct_mujeres_esperado(matricula, codigo, anio)
    if genero is None:
        st.info("Sin matrícula de pregrado para calcular la brecha.")
    else:
        diferencia = genero["actual"] - genero["esperado"]
        kpis(
            [
                ("Mujeres, observado", porcentaje(genero["actual"]), None),
                ("Esperado según sus áreas", porcentaje(genero["esperado"]), None),
                ("Diferencia", f"{'+' if diferencia >= 0 else '-'}{numero(abs(diferencia), 1)} pp", None),
            ]
        )
        st.caption(
            "El esperado aplica a la matrícula de cada área de la institución el % de mujeres nacional de "
            "esa área: así la brecha no se atribuye a la institución cuando viene de su oferta."
        )
        tabla_area = genero["por_area"].rename(
            columns={
                "area_del_conocimiento": "Área",
                "matricula": "Matrícula",
                "pct_mujeres": "% mujeres institución",
                "pct_mujeres_nacional": "% mujeres nacional del área",
            }
        )
        st.dataframe(
            tabla_local(
                tabla_area, {"Matrícula": 0, "% mujeres institución": 1, "% mujeres nacional del área": 1}
            ),
            hide_index=True,
            width="stretch",
        )
    fuente("Fuente: SIES, base de matrícula (pregrado, mujeres sobre mujeres + hombres).")

with en_resultados:
    st.subheader("Retención de primer año")
    ret = fd.retencion_vs_tipo(retencion, codigo)
    if ret.empty:
        st.info("Sin retención publicada para esta institución.")
    else:
        largo = ret.melt("cohorte", var_name="serie", value_name="tasa")
        largo["serie"] = largo["serie"].map(
            {"institucion": "Institución", "promedio_tipo": f"Promedio {fila['tipo']}"}
        )
        largo["tasa"] *= 100
        st.plotly_chart(
            linea(
                largo, "cohorte", "tasa", "serie", eje_y="Retención (%)", decimales=1, resaltar="Institución"
            ),
            width="stretch",
        )
        st.caption(
            "Por año de ingreso. El promedio del tipo de institución es simple (cada institución pesa igual)."
        )
    fuente("Fuente: SIES, base de retención de primer año (alcance total).")

    st.subheader("Titulados por nivel")
    tit = titulados[titulados["codigo_de_institucion"] == codigo]
    if tit.empty:
        st.info("Sin titulados publicados para esta institución.")
    else:
        por_nivel = tit.groupby(["anio", "nivel_global"], as_index=False)["total"].sum()
        st.plotly_chart(linea(por_nivel, "anio", "total", "nivel_global", eje_y="Titulados"), width="stretch")
    fuente("Fuente: SIES, base de titulados.")

with en_personal:
    st.subheader("Estudiantes por jornada completa equivalente (JCE)")
    razon = fd.estudiantes_por_jce(matricula, personal, codigo)
    if razon.empty:
        st.info("Sin personal académico publicado para esta institución desde 2013.")
    else:
        st.plotly_chart(
            linea(razon, "anio", "estudiantes_por_jce", eje_y="Estudiantes por JCE", decimales=1),
            width="stretch",
        )
        st.caption("Desde 2013, año en que cambia la definición de JCE; antes no es comparable.")
    fuente("Fuente: SIES, bases de matrícula y de personal académico.")
