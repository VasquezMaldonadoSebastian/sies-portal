# Grafo de conocimiento SIES

Origen: proyecto `sies-dashboard` (`grafo/grafo_sies.json`), copiado sin cambios.
Se extrajo de 5 informes SIES con un modelo local (llama3.2:3b), sin servicios externos.
Contenido: 89 entidades (7 instituciones, 1 región, 81 conceptos), 506 hechos, 500 menciones y 5 relaciones directas (3 con ambos extremos presentes en las entidades).
Límites conocidos:
- La extracción es automática: los hechos y cifras no están verificados y deben contrastarse con el informe fuente.
- La clave del año en `documentos` tiene un error de codificación; el lector del tablero la tolera.
- Las co-menciones indican aparición en el mismo documento, no una relación causal.
