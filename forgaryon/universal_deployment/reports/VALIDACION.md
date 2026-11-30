# Validación efectiva · FORGARYON Universal 0.2.0

29 de octubre de 2026 · CPython 3.9.6 · PASS.

| Control | Resultado |
|---|---:|
| Universalidad y planificación | 37 pruebas PASS |
| Regresión financiera congelada | 41 pruebas PASS |
| Total de pruebas de código | 78 PASS |
| Contraste estructural independiente | 1911 casos coincidentes |
| Discrepancias de esquema | 0 |

La meta-validación Draft 2020-12 pasa con jsonschema 4.25.1. Se comparan
el validador interno y el independiente sobre inputs positivos, faltantes,
campos desconocidos y mutaciones de tipos. Las reglas de DAG, evidencia,
unidades y presupuesto se verifican además con pruebas semánticas separadas.

Los bytes del núcleo financiero 0.1.0 y su esquema coinciden con la base anterior.
Se compara también el resultado financiero completo contra la proyección
directa para los cuatro dominios. Todos los 16 tipos de acción tienen un caso
positivo procesado. No se ejecutaron acciones externas ni verificaciones reales
en Vercel, obra o mercado.

Se verifican ciclos, artefactos incompatibles, productores no antecesores,
presupuestos duplicados o sin asignar, parámetros desconocidos, tipos numéricos,
duraciones fraccionarias, límites explícitos, invariancia entre paralelo y
secuencial, procesos independientes con semillas de hash distintas y
preservación de archivos de salida. Se incluyen estructuras financieras de
1,500 niveles y un DAG operativo de 1,203 tareas sin scheduler recursivo.

Los ejemplos son sintéticos. Los mapas de contingencia no están calibrados;
los criterios de aceptación son referencias pendientes de ejecución real.
El control de determinismo no acredita exactitud de los supuestos.
