"""Ficha de una institución: perfil, indicadores y series en un solo lugar."""

import plotly.express as px
import streamlit as st

from sies_portal.tablero import ficha_datos as fd
from sies_portal.tablero.consultas import etiquetas_ies
from sies_portal.tablero.datos import tabla
from sies_portal.tablero.ui import PALETA, estilo_figura, fuente, kpis, linea, numero

instituciones = tabla("instituciones")
matricula = tabla("matricula_ies")
titulados = tabla("titulados_ies")
personal = tabla("personal_ies")
retencion = tabla("retencion_ies")
grupos = tabla("grupos")

st.title("Ficha de institución")
incluir_historicas = st.toggle("Incluir instituciones históricas (ya sin matrícula)", value=False)
etiquetas = etiquetas_ies(instituciones, solo_vigentes=not incluir_historicas)

# A link may open a given institution: ?ies=<codigo>
try:
    pedido = int(st.query_params.get("ies", ""))
except ValueError:
    pedido = None
if pedido in set(instituciones["codigo_ies"]) and pedido not in etiquetas:
    etiquetas = etiquetas_ies(instituciones)
codigos = list(etiquetas)
indice = codigos.index(pedido) if pedido in etiquetas else 0
codigo = st.selectbox("Institución", codigos, index=indice, format_func=etiquetas.get)

fila = instituciones[instituciones["codigo_ies"] == codigo].iloc[0]
st.header(fila["nombre"])
st.caption(
    f"{fila['tipo']} · {fila['clasificacion_3']} · Acreditación: {fila['acreditacion']} · "
    f"Datos {fila['anio_desde']}–{fila['anio_hasta']}"
)
pertenece = fd.pertenencias(grupos, codigo)
if pertenece:
    st.write(" · ".join(f"**{dim}**: {', '.join(vals)}" for dim, vals in pertenece.items()))

res = fd.resumen(matricula, titulados, personal, retencion, codigo)
if res["anio"] is None:
    st.info("Esta institución no tiene matrícula publicada.")
    st.stop()
anio = res["anio"]


def pct(valor: float | None, decimales: int = 1) -> str:
    return "s/d" if valor is None else f"{numero(valor, decimales)}%"


def delta(valor: float | None, unidad: str) -> str | None:
    return None if valor is None else f"{valor:+.1f} {unidad} vs {anio - 1}"


staff = res["personal"]
kpis(
    [
        ("Matrícula total", numero(res["matricula"]), delta(res["matricula_var_pct"], "%")),
        ("Matrícula de primer año", numero(res["primer_anio"]), None),
        ("Mujeres", pct(res["pct_mujeres"]), delta(res["pct_mujeres_delta_pp"], "pp")),
        ("Titulados", "s/d" if res["titulados"] is None else numero(res["titulados"]), None),
    ]
)
kpis(
    [
        ("Académicos", "s/d" if staff is None else numero(staff["academicos"]), None),
        ("JCE", "s/d" if staff is None else numero(staff["jce"], 1), None),
        ("Con doctorado", "s/d" if staff is None else pct(staff["pct_doctores"]), None),
        (
            "Retención de primer año",
            "s/d" if res["retencion"] is None else pct(res["retencion"] * 100),
            None,
        ),
    ]
)
st.caption(
    f"Cifras de matrícula y titulados de {anio}; personal académico de "
    f"{'s/d' if staff is None else staff['anio']}; retención de la última cohorte con dato."
)

# 1. Enrollment by modality
st.subheader("Evolución de la matrícula por modalidad")
por_modalidad = fd.matricula_por_modalidad(matricula, codigo)
st.plotly_chart(linea(por_modalidad, "anio", "total", "modalidad"), use_container_width=True)
st.caption("La modalidad figura como «Sin información» entre 2007 y 2010.")
fuente("Fuente: SIES, base de matrícula.")

# 2. Enrollment by campus region
st.subheader(f"Matrícula por región de la sede, {anio}")
por_region = fd.matricula_por_region(matricula, codigo, anio)
fig = estilo_figura(
    px.bar(por_region, x="total", y="region", orientation="h", color_discrete_sequence=PALETA)
)
fig.update_yaxes(autorange="reversed")
st.plotly_chart(fig, use_container_width=True)
fuente("Fuente: SIES, base de matrícula (región de la sede, todos los niveles y modalidades).")

# 3. Gender vs expectation from the area mix
st.subheader(f"Mujeres en pregrado: observado y esperado, {anio}")
genero = fd.pct_mujeres_esperado(matricula, codigo, anio)
if genero is None:
    st.info("Sin matrícula de pregrado para calcular la brecha.")
else:
    kpis(
        [
            ("% mujeres observado", pct(genero["actual"]), None),
            ("% esperado según sus áreas", pct(genero["esperado"]), None),
            ("Diferencia", f"{genero['actual'] - genero['esperado']:+.1f} pp", None),
        ]
    )
    st.caption(
        "El esperado aplica a la matrícula de cada área de la institución el % de mujeres nacional de esa "
        "área: así la brecha no se atribuye a la institución cuando viene de su oferta."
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
        tabla_area.style.format({"% mujeres institución": "{:.1f}", "% mujeres nacional del área": "{:.1f}"}),
        hide_index=True,
        use_container_width=True,
    )
fuente("Fuente: SIES, base de matrícula (pregrado, mujeres sobre mujeres + hombres).")

# 4. Degrees awarded
st.subheader("Titulados por nivel")
tit = titulados[titulados["codigo_de_institucion"] == codigo]
if tit.empty:
    st.info("Sin titulados publicados para esta institución.")
else:
    por_nivel = tit.groupby(["anio", "nivel_global"], as_index=False)["total"].sum()
    st.plotly_chart(linea(por_nivel, "anio", "total", "nivel_global"), use_container_width=True)
fuente("Fuente: SIES, base de titulados.")

# 5. Retention vs tipo average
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
    st.plotly_chart(linea(largo, "cohorte", "tasa", "serie"), use_container_width=True)
    st.caption("El promedio del tipo de institución es simple (cada institución pesa igual).")
fuente("Fuente: SIES, base de retención de primer año (alcance total).")

# 6. Students per JCE
st.subheader("Estudiantes por jornada completa equivalente (JCE)")
razon = fd.estudiantes_por_jce(matricula, personal, codigo)
if razon.empty:
    st.info("Sin personal académico publicado para esta institución desde 2013.")
else:
    st.plotly_chart(linea(razon, "anio", "estudiantes_por_jce"), use_container_width=True)
    st.caption("Desde 2013, año en que cambia la definición de JCE; antes no es comparable.")
fuente("Fuente: SIES, bases de matrícula y de personal académico.")
