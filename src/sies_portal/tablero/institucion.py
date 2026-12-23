"""The institution in focus, shared by every page.

`?ies=<code>` is the source of truth, so a link always opens what it shows. Moving through the
side menu drops the query string; the session then remembers the last choice. UCT is the start.
"""

import streamlit as st
from streamlit.errors import StreamlitPageNotFoundError

from sies_portal.tablero.consultas import etiquetas_ies
from sies_portal.tablero.datos import tabla

UCT = 94
SESION = "ies_activa"
FICHA = ("ficha", "Ver ficha", ":material/account_balance:")
PARES = ("pares", "Ver pares", ":material/group_work:")
COMPARADOR = ("comparador", "Comparar", ":material/compare_arrows:")


def resolver(
    pedido: str | None, guardada: int | None, disponibles: set[int]
) -> tuple[int | None, str | None]:
    """(institution, rejected request): the URL wins, then the session, then UCT."""
    if pedido is not None:
        if pedido.isdecimal() and int(pedido) in disponibles:
            return int(pedido), None
        return None, pedido
    if guardada in disponibles:
        return guardada, None
    return (UCT if UCT in disponibles else min(disponibles)), None


def activa() -> tuple[int | None, str | None]:
    """Current institution, remembered in the session; None plus the raw value if the URL is wrong."""
    disponibles = {int(c) for c in tabla("instituciones")["codigo_ies"]}
    codigo, rechazado = resolver(st.query_params.get("ies"), st.session_state.get(SESION), disponibles)
    if codigo is not None:
        st.session_state[SESION] = codigo
    return codigo, rechazado


def aviso_desconocida(rechazado: str) -> None:
    st.warning(f"No existe una institución con el código «{rechazado}». Elige una de la lista.")


def selector(key: str, historicas: bool = False) -> int:
    """Institution picker in sync with the URL. Stops the page when nothing valid is chosen."""
    codigo, rechazado = activa()
    etiquetas = etiquetas_ies(tabla("instituciones"))
    vigentes = etiquetas if historicas else etiquetas_ies(tabla("instituciones"), solo_vigentes=True)
    opciones = [c for c in etiquetas if c in vigentes or c == codigo]
    if rechazado is not None:
        aviso_desconocida(rechazado)
    else:
        st.query_params["ies"] = str(codigo)
    st.session_state[key] = codigo

    def elegir() -> None:
        if st.session_state[key] is not None:  # clearing the box keeps the current institution
            st.query_params["ies"] = str(st.session_state[key])

    st.selectbox(
        "Institución",
        opciones,
        index=None,
        key=key,
        format_func=etiquetas.get,
        placeholder="Escribe un nombre o código",
        on_change=elegir,
    )
    if codigo is None:
        st.stop()
    return codigo


def enlace(destino: tuple[str, str, str], codigo: int, etiqueta: str | None = None) -> None:
    """Link to another page keeping (or changing) the institution."""
    pagina, texto, icono = destino
    try:
        st.page_link(
            f"paginas/{pagina}.py", label=etiqueta or texto, icon=icono, query_params={"ies": str(codigo)}
        )
    except StreamlitPageNotFoundError:  # a page run on its own, outside app.py, has no siblings
        st.markdown(f"[{etiqueta or texto}](/{pagina}?ies={codigo})")
