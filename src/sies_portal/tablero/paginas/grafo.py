"""Knowledge graph extracted from five SIES reports (no chat, no diagnosis, no LLM calls)."""

import json

import pandas as pd
import streamlit as st

from sies_portal.tablero import grafo_datos as gd
from sies_portal.tablero.datos import OUTPUTS
from sies_portal.tablero.ui import PALETA, fuente

TIPOS = {"concepto": "Concepto", "institucion": "Institución", "region": "Región"}
COLUMNAS = {
    "contexto": "Contexto",
    "seccion": "Sección",
    "documento": "Informe",
}
GRIS_VINCULO = "#7C8798"


def legible(filas: list[dict]) -> pd.DataFrame:
    """Readable headers and report names; columns without any value are dropped."""
    tabla = pd.DataFrame(filas).replace("", None).dropna(axis=1, how="all")
    if "documento" in tabla:
        tabla["documento"] = tabla["documento"].str.removesuffix(".md").str.replace("_", " ")
    return tabla.rename(columns=COLUMNAS).drop_duplicates()


st.title("Grafo de conocimiento")
st.markdown(
    "**Para qué sirve:** ver qué temas, instituciones y regiones aparecen juntos en cinco informes SIES y "
    "saber en cuál buscar cada uno.\n\n"
    "**Cómo leerlo:** cada punto es un tema, más grande si aparece en más informes. Una línea une dos temas "
    "que comparten informes. Arrastra para moverte y usa la rueda para acercarte."
)

datos = gd.cargar(OUTPUTS / "grafo" / "grafo_sies.json")
if datos is None:
    st.info("No se encontró el grafo (outputs/grafo/grafo_sies.json).")
    st.stop()

nodos, aristas = gd.construir(datos)
tipos_todos = sorted({n["tipo"] for n in nodos})
colores = {t: PALETA[i % len(PALETA)] for i, t in enumerate(tipos_todos)}

with st.sidebar:
    st.header("Filtros")
    tipos = st.multiselect(
        "Tipo de tema",
        tipos_todos,
        default=tipos_todos,
        format_func=lambda t: TIPOS.get(t, t),
        placeholder="Elige uno o más",
    )
    peso_max = max([a["peso"] for a in aristas] + [1])
    peso_min = st.slider("Informes en común, mínimo", 1, max(peso_max, 2), min(2, peso_max))
    aislados = st.toggle("Mostrar temas sin vínculos", value=False)

# The extracted facts stay out on purpose: most are empty and some are false (docs in odd/tasks, L34).
st.warning(
    "Un modelo automático detectó los temas y puede equivocarse. No se muestran las cifras que extrajo "
    "porque muchas son erróneas: para cifras usa las demás páginas o el informe original."
)

vis_nodos, vis_aristas = gd.filtrar(nodos, aristas, set(tipos), peso_min)
if not vis_nodos:
    st.info("Elige al menos un tipo de tema en el panel lateral.")
    st.stop()
entidades = sorted(vis_nodos, key=lambda n: (-n["n_documentos"], n["id"]))
if not aislados:
    vis_nodos = gd.sin_aislados(vis_nodos, vis_aristas)

_nodos_js = [
    {
        "id": n["id"],
        "label": n["label"][:25],
        "color": colores[n["tipo"]],
        "value": n["n_documentos"],
        "title": f"{n['id']} · {TIPOS.get(n['tipo'], n['tipo'])} · {n['n_documentos']} informe(s)",
    }
    for n in vis_nodos
]
_aristas_js = [
    {
        "from": a["origen"],
        "to": a["destino"],
        "width": 2 if a["directa"] else max(0.5, a["peso"] * 0.5),
        "color": {
            "color": PALETA[0] if a["directa"] else GRIS_VINCULO,
            "opacity": 0.8 if a["directa"] else 0.5,
        },
        "title": "Relación mencionada en un informe" if a["directa"] else f"{a['peso']} informe(s) en común",
    }
    for a in vis_aristas
]
_HTML = """<div id="red" style="height:600px;border:1px solid #D9D4CF;border-radius:12px;
background:#FCFAFA"></div>
<script src="https://unpkg.com/vis-network@9.1.9/standalone/umd/vis-network.min.js"></script>
<script>
new vis.Network(document.getElementById('red'),
  {nodes: new vis.DataSet(%s), edges: new vis.DataSet(%s)},
  {physics: {stabilization: {iterations: 150}, barnesHut: {gravitationalConstant: -3500, springLength: 200}},
   nodes: {shape: 'dot',
    font: {size: 20, color: '#2B2520', strokeWidth: 4, strokeColor: '#FCFAFA'}}, 
   edges: {smooth: {type: 'continuous'}},
   interaction: {hover: true, navigationButtons: false}});
</script>"""
# json.dumps may emit "</script>" inside labels; escape the slash to keep the HTML intact
_cargar = lambda x: json.dumps(x, ensure_ascii=False).replace("</", "<\\/")  # noqa: E731
st.iframe(_HTML % (_cargar(_nodos_js), _cargar(_aristas_js)), height=620)

leyenda = " · ".join(f'<span style="color:{colores[t]}">●</span> {TIPOS.get(t, t)}' for t in tipos_todos)
st.markdown(
    f'{leyenda}<br><span style="color:{PALETA[0]}">━</span> Relación mencionada en un informe · '
    f'<span style="color:{GRIS_VINCULO}">━</span> Informes en común (más gruesa, más informes)',
    unsafe_allow_html=True,
)
st.caption(f"{len(vis_nodos)} temas · {len(vis_aristas)} vínculos visibles.")

st.subheader("En qué informes aparece")
nombre = st.selectbox("Tema", [n["id"] for n in entidades])
_, menciones = gd.ficha_entidad(datos, nombre)
if menciones:
    st.dataframe(legible(menciones), hide_index=True, width="stretch")
else:
    st.caption("Sin menciones registradas.")
fuente("Fuente: cinco informes SIES 2021–2025, procesados automáticamente en sies-dashboard (llama3.2:3b).")
