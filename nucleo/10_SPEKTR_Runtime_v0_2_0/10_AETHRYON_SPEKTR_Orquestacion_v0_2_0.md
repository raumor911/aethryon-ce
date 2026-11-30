# AETHRYON DRAFT v2 — Anexo 10: SPEKTR · Runtime de ingeniería de necesidades


**Versión:** 0.2.0 · **Fecha:** 31 octubre 2026 · **Estado:** DRAFT experimental. Sin cambios a 01–06 del núcleo.


## Alcance de este anexo


AETHRYON ORCHESTRATOR decide la ruta de SPEKTR cuando un problema exige configurar una capacidad nueva o modificar una existente. SPEKTR convierte necesidades a requisitos, sistema y alternativas técnicas con STRATOS/AXON/MORPHO. FORGARYON Universal 0.2.0 cuantifica y produce plan operativo **una vez que el contrato técnico y el plan de recursos están completos**. KYBERION sigue siendo Command Center. Esta separación se aplica tanto a construcción modular como a construcción, TI, operaciones y modelos de negocio.


## Ruta operativa


1. `CREATED/LOADING`: fuente, actor, sitio/entorno, intención, corte, restricciones y pasaporte de evidencia; ausencia de fuentes se registra.
2. `PLANNED`: ORCHESTRATOR determina si necesita SPEKTR, dominio, adapter y validaciones externas; genera `SPEKTR-CASE-0.2.0`.
3. `ANALYZING / STRATOS`: GPT o Claude proponen necesidades y causales, en JSON neutral; ninguna hipótesis sustituye a un hecho.
4. `ANALYZING / AXON`: descomposición jerárquica y requisitos con vínculos `need_id`, `requirement_id`, `component_id`; cálculos de dimensión ejecutados en Python.
5. `ANALYZING / MORPHO`: alternativas y relaciones según dominio; sus propuestas son hipótesis hasta prueba.
6. `REVIEWING`: `spektr/core.py` valida contrato, unidades, relaciones y compuertas G-S1..G-S5; después aplican las cuatro revisiones AETHRYON (causal, matemática, empírica y estratégica).
7. `HANDOFF`: solo cuando el expediente es suficiente se llama a `make_handoff`, con `mapping` y plan externo `FORGARYON-UQ-2.0.0`. No se rellenan precios ausentes; se conserva `external_action_authorized=false`.
8. `READY/DELIVERED`: OBSIDIUM comunica resultados y limitaciones, conservando autorización humana; si FORGARYON devuelve incompatibilidades, AETHRYON crea nueva revisión y solo reabre dependencias afectadas.


## Contratos y namespaces


- Entrada: `SPEKTR-CASE-0.2.0`.
- Propuesta de solución: `SPEKTR-SOLUTION-0.2.0`, con provenance `openai|anthropic|human|other` y hashes.
- Validación Python: `SPEKTR-VALIDATION-0.2.0`.
- Sobre de intercambio: `AF-SPEKTR-HANDOFF-0.2.0`.
- Ejecutable financiero y operativo existente: `FORGARYON-UQ-2.0.0` **sin cambios ni sustitución de núcleo**.
- Runtime documental de AETHRYON v2.0.0 conserva su propio namespace. Ninguna numeración precedente se confunde con la de FORGARYON.


## Restricciones


Las métricas ORYON, NOX, SAS, VAELKOR no modifican precios ni se convierten en porcentajes de contingencia. No se autoriza una acción externa por respuesta de LLM. `unknown != 0`, ninguna compuerta crítica `pending` es `pass`; presupuesto y normas deben acreditar fuentes y fecha, sin precisión autoasignada.


## Integración en GPT y Claude


Ambos consumen el mismo `spektr-case.schema.json`, la misma `provider-prompts.json` y producen `spektr-solution.schema.json`; solo cambia `model_provenance` y el adaptador de transporte/API fuera del motor. No se despliegan secretos ni llamadas a APIs en el navegador. La validación no depende de la marca del modelo, y se repite con los mismos fixtures para comparar resultados de extracción y trazabilidad.


## G0–G3


- G0: base histórica ARKHÉ inventariada sin alterar GitHub; UI y parsers se mantienen archivados como referencia, no fuente de verdad matemática.
- G1: contratos + política + núcleo Python + fixtures, en paquete FORGARYON, pruebas offline verificables.
- G2: integración real con plataforma AETHRYON, verificaciones y aprobaciones del host; enlazar supervisión a KYBERION.
- G3: calibración y validación por dominio, primero modular y TI; medir faltantes, errores, reproducibilidad, cumplimiento y calidad del replanteamiento.


## Criterios de aceptación de este anexo


C-01 AETHRYON distingue ruta de ingeniería y cuantificación; C-02 funciona igual con respuestas JSON GPT y Claude; C-03 Python rechaza floats y datos críticos estimados; C-04 la configuración no inventa cantidades ni precios; C-05 handoff completo referencia nodos reales FORGARYON; C-06 una llamada real al motor Universal 0.2.0 es reproducible con fixture; C-07 ninguna acción externa se autoriza; C-08 regresión sin alterar fórmulas históricas; C-09 los documentos 01–06 permanecen intactos.


## Límites de estado


Este anexo especifica el runtime y el contrato portable; no supone que la API de GPT o Claude ya está conectada a AETHRYON. La invocación de modelos, aprobaciones autenticadas y prueba end-to-end de un proyecto real deben implementarse y verificarse como evolución posterior.