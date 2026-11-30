# AETHRYON DRAFT v2 · Anexo 07 · Interoperabilidad con FORGARYON

Versión del anexo 0.1.0 · 29 de octubre de 2026 · Estado DRAFT experimental.

## Adecuación incorporada

AETHRYON puede generar un encargo de presupuesto para FORGARYON mediante un contrato explícito y un puente Python. Se separan el trabajo de arquitectura y revisión profunda del trabajo cotidiano de interpretación y llamada a herramientas. Los modelos se eligen por capacidades y evaluación, no por una equivalencia entre marca y rigor.

Este anexo complementa los documentos 01–06 del núcleo integrado v2. No cambia sus fórmulas, escalas ni precedencia general. En el intercambio con FORGARYON, los campos y validaciones de `schemas/` y la política `AF-INTEROP-0.1.0` concretan el contrato ejecutable. Lo no modificado conserva su definición original.

## Mapa de inserción al framework

| Documento base | Adecuación del anexo |
|---|---|
| 01 Constitución | FORGARYON se reconoce como consumidor especializado de arquitectura de intervención y expediente técnico; no como sustituto de AETHRYON |
| 02 Reglas y compuertas | NOX/SAS no alteran precios; evidencia, alcance y restricciones conservan compuertas explícitas |
| 03 Modelo ejecutor | Perfiles design/runtime configurables; repetir cálculo se distingue de repetir inferencia |
| 04 Evidencia y aprendizaje | Se enlazan hash del encargo, versión del motor y resultado presupuestal; cambios generan revisiones |
| 05 Runtime | Se añade `framework_interop_execute`, lote AETHRYON, plan, cronología y handoff |
| 06 ADR y migración | Decisiones AF-ADR-001 a AF-ADR-006, regresión y reversión conservando originales |

## Responsabilidades que se mantienen

VYRA evalúa evidencia. ORYON mide materialización y AVI. NOX describe opacidad. SAS prioriza atención y no es probabilidad. El puente recibe las evaluaciones documentadas y ejecuta la aritmética del núcleo 0.1.0. No certifica que el modelo haya puntuado bien un fenómeno.

Las escalas no se convierten: ORYON 4 no implica FORGARYON E4 ni autoriza una cotización. La profundidad técnica requerida proviene del uso, sitio, alcance, peligros y datos de ingeniería; no se deduce únicamente del SAS.

El lote AETHRYON conserva su contrato `schema_version=1.0.0` y `core_version=0.1.0`; el sobre de interoperabilidad también usa 1.0.0 dentro de su propio namespace. Ninguno reemplaza `AETHRYON-RUNTIME` documental 2.0.0. El expediente documental completo puede contener el sobre como artefacto vinculado por hash, sin fingir que el puente implementa todas sus etapas.

## Flujo autorizado

1. Delimitar pregunta, actor, sitio, horizonte y corte; cargar fuentes pertinentes.
2. Registrar hechos, inferencias, supuestos y riesgos; preparar lote AETHRYON y proyecto FORGARYON.
3. Registrar las cuatro revisiones y las compuertas mínimas sin inventar estados pass.
4. Ejecutar `python3 -m bridge ...`; leer estado, métricas, auditoría y presupuesto reales.
5. Resolver únicamente las ramas afectadas; conservar la entrada anterior y crear una revisión.
6. Preparar entregables dentro del encargo. Cualquier envío o compromiso de recursos conserva su autorización correspondiente.

El encargo actual autoriza implementar y guardar esta mejora; no requiere microaprobaciones para cada revisión técnica. La marca `external_action_authorized=false` del puente impide inferir permiso de compra o envío desde un resultado analítico, pero no invalida la autorización del usuario para preparar archivos.

## Aceptación y límites

Se acepta el puente de escritorio cuando reproducen los cálculos, se conserva el precio nativo ante cambios de NOX/ORYON y las compuertas no pueden sortearse. Los resultados y sus pruebas están en `reports/VALIDACION.md`.

La prueba de un modelo orquestador real exige congelar casos e instrucciones, registrar modelo/versión/herramientas y medir citas, contrato, compuertas, costo y duración. Esta entrega no declara esa prueba ejecutada. Tampoco promueve el DRAFT a versión oficial ni recalibra pesos.

Archivos principales: `bridge/`, `schemas/execution-plan.schema.json`, `docs/ARQUITECTURA.md`, `docs/OPERACION_Y_MODELOS.md`, `docs/adr/`, `examples/` y `reports/`.
