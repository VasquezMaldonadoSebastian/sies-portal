# Reglas para agentes — `sies-portal`

Este archivo manda sobre el `AGENTS.md` del hub (`Desktop\01_Proyectos`) dentro de este repositorio.

## Qué es

Proyecto de ciencia de datos sobre bases abiertas SIES/MiFuturo, por fases: datos → exploración → tablero
comparativo → indicadores → pronóstico. Plan en `docs/00_plan.md`; avance y bitácora en `odd/tasks/sies-portal.md`.

## Reglas

1. **Capas separadas.** `src/sies_portal/pipeline` escribe en `outputs/`; `src/sies_portal/tablero` solo lee `outputs/`.
2. **Nada crudo en git.** `data/raw` y `data/interim` se regeneran; en git van código, configuración y `outputs/`.
3. **Fuentes en `config/fuentes.toml`.** Una URL nueva de SIES se cambia ahí, nunca dentro del código.
4. **Test primero** para cada regla del pipeline (homologación, limpieza, cifras de control): `uv run pytest`.
5. **Sin claves.** Ninguna API key en el código ni en el historial; los secretos de Streamlit van en
   `.streamlit/secrets.toml`, que está ignorado.
6. **Commits** convencionales, sin atribución de IA. Una fase o tarea por commit revisable.
7. Antes de cerrar una sesión: actualizar la bitácora del documento de avance y la fila del registro del vault.
