---
tipo: motor
estado: borrador
version: 2.3.1
fecha_corte: 2026-11-06
fuente_url:
procedencia: iCloud
relacionado: ["[[FORGARYON — Reglas vigentes]]", "[[Mapa vigente]]", "[[Interacción — AETHRYON y FORGARYON (AF-INTEROP)]]", "[[Interacción — Calibración ATSA]]", "[[Interacción — NEXARYON-CI y FORGARYON]]", "[[index]]"]
tags: [aethryon/motor, forgaryon/carga, forgaryon/estado]
---

# FORGARYON — Carga y estado

**Qué es esta nota:** inventario de `FORGARYON/DRAFT/` y de lo que Claude revisó en la carga del 2026-11-06. Separa lo leído, lo ejecutado y lo que sigue sin revisar. No es una certificación.

## 1. Lo leído (hecho)

| Documento | Versión | Cobertura |
|---|---|---|
| Guía de ejecución con Claude | 2.3.1 | Completa |
| Anexo de interoperabilidad AETHRYON | 0.1.0 | Completo |
| Informe de calibración ATSA | 0.3.1 | Completo |
| Calibración comercial y recargo sobre costo | 2.1.0 | Completo |
| Ajuste al presupuesto y alternativas | 2.2.0 | Completo |
| Motor de cumplimiento y materiales (M02C) | 2.3.0 | Completo |
| Protocolo del agente (`AGENT_PROTOCOL.md`), inicio, cambios y `CLAUDE.md` del paquete | 2.3.1 | Completo |
| Framework de ejecución agéntica | 2.0 | Secciones de arquitectura, precedencia, estados y prompts |
| Playbook de presupuestos | 1.2 | Secciones comerciales (§7) y de precisión |
| READMEs de Universal Deployment, recetarios y SPEKTR | 0.1.1 a 0.2.0 | Portada y contenido |
| Código núcleo: `engine.py`, `commercial.py`, `budget.py`, `compliance.py`, `math_tools.py`, `forgaryon_claude.py`, `tool_dispatch.py`, `regulatory_rules.json`, `company_policy.json` | 2.3.0 / 2.3.1 | Completo |

## 2. Lo ejecutado (fuera de la bóveda)

Se corrió todo en copias de los ZIP dentro del scratchpad, con `python3 -I`. Resultados detallados en [[FORGARYON — Reglas vigentes]].

- Núcleo 2.3.1: `doctor` PASS (54 archivos verificados), 97 pruebas OK, replay histórico con $162,710.49.
- ATSA 0.3.1: 41 pruebas OK; evaluaciones corren.
- Universal Deployment 0.2.0: 37 pruebas OK; caso modular corre (4 tareas, conciliación PASS, sin acciones externas).
- Interoperabilidad 0.1.0: 34 pruebas OK.
- SPEKTR 0.2.1 y 0.2.0: un error cada uno por un fixture faltante.
- Recetarios: 37 casos QA en E3/REVIEW con `production_ready = 0`; 9 pruebas OK en el piloto de ingeniería.

## 3. Estructura revisada, contenido no revisado

- **ZIP (9):** extraídos y listados (701 archivos en total). Los sueltos y los de dentro del ZIP coinciden en los documentos principales. No se hizo una comparación archivo por archivo de todos los hashes.
- **JSON (25 sueltos + los de los ZIP):** revisada la estructura de cada uno (claves de nivel superior). `recetario_ce_v0_1_1.json` (475 KB) y `historical_catalog.json` (309 KB) solo se revisaron por su encabezado; no se leyeron sus 37 APU ni sus 343 renglones uno por uno.
- **Catálogo paramétrico** (`CE_catalogo_cotizador_parametrico_v01.xlsx`, 10 hojas): revisado el encabezado de cada hoja y el número de filas (Catalogo 208, APU 39, Recetas 345, Insumos 127, Historial 493, Hallazgos 53, Formulas 3583, Fuentes 6). No se leyó celda por celda.

## 4. Revisión de código de arquitectura modular (2026-11-06)

- **SPEKTR (puente y compuertas):** leídos `forgaryon_bridge.py` y las compuertas de `core.py`. El puente bloquea sin revisión de AETHRYON, sin plan de FORGARYON, con unidades o cantidades que no coinciden, o con componentes cuantificados sin mapear. No inventa precios. Punto a vigilar: `review_verified` es un booleano que pasa quien llama; el código no puede verificar que la revisión ocurrió. Eso es autorrevisión, no revisión independiente (principio 9).
- **Universal Deployment (núcleo `_quantification_v1/core_engine.py`):** leído en su estructura. Usa fracciones exactas; rechaza riesgo `DESCONOCIDO` sin imputar número; exige que cada variable de riesgo tenga destino de costo; aplica la contingencia una sola vez por uso de recurso. El caso modular corre y concilia.
- **Defecto de empaquetado:** SPEKTR espera `examples/modular_project.json`, que no está en el paquete. El caso modular de Universal está en la carpeta suelta de la bóveda, no en el ZIP.

## 5. Lo que no se revisó

- Código de ATSA (`forgaryon/calibration_engine.py`, `interop/`): se ejecutaron sus pruebas y evaluaciones, pero no se leyó su código.
- Lógica detallada de `deployment_engine.py` (DAG y tareas) y de `universal_engine.py` más allá de su firma: sin leer en línea.
- Los archivos de evidencia del ATSA (PDF, CSV de comparación): no se abrieron.
- Los dos PDF de la cotización histórica: no se abrieron; solo sus textos ya extraídos.

## 6. Lo que no se puede afirmar

- Que el motor prediga proyectos nuevos. Hay 2 proyectos históricos usados para calibrar y 0 reservados para validación. La meta de 5% sigue **no validada**.
- Que los precios del catálogo estén vigentes. Las hojas marcan la mayoría como "Histórico; actualizar".
- Que una receta esté aprobada para compra o producción. Los recetarios están en E3.
- Que el cumplimiento normativo esté resuelto. M02C deja `REVIEW` en los ejemplos; no es dictamen.
- Que la comisión esté bien configurada por defecto. Ver el hallazgo de `sale_grossup` en [[FORGARYON — Reglas vigentes]].

## 7. Restricciones que siguen vigentes

- El puente de interoperabilidad **solo acepta proyectos nuevos 2.3.0**. El replay histórico se hace aparte.
- Un precio de venta histórico no se multiplica otra vez por 1.40.
- La cotización de calibración pertenece a una persona física. En las notas se cita como "cotización histórica de julio de 2026"; el nombre aparece en los documentos de `graphify-out/` y dentro de los paquetes.
- Obsidian no ejecuta los motores. Los cálculos se hacen fuera de la bóveda, en copias.

## 8. Pendientes

1. Aprobar una versión nueva del paquete con el guardia de comisión acotado a `markup` (ver [[FORGARYON — Reglas vigentes]]) y la base `profit_internal` en la política. Hoy ambos cambios solo están en prototipo.
2. Corregir el fixture faltante de SPEKTR (`examples/modular_project.json`).
3. Revisar el catálogo celda por celda con la hoja `Catalogo` como punto de partida, o confirmar que basta con la estructura.
4. Revisar el código de SPEKTR y de Universal Deployment si van a usarse para estimaciones modulares.
5. Decidir si los documentos estables se convierten a notas propias de la bóveda (propuesta pendiente en CLAUDE.md §12).
