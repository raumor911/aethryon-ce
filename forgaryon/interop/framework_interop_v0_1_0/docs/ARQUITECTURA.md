# Contrato AETHRYON–FORGARYON · v0.1.0

Estado: anexo DRAFT implementado y probado localmente. Fecha: 29 de octubre de 2026.

## Resultado buscado

Convertir el análisis trazable de AETHRYON en un plan de trabajo para FORGARYON, conservando las reglas presupuestales de CE. La inferencia prepara evidencia y justificaciones; Python valida, calcula y registra. Cambiar de modelo puede cambiar la interpretación de entrada, pero no debe cambiar el cálculo de una entrada congelada.

```mermaid
flowchart TD
    I["Solicitud y expediente"] --> L["LLM: interpretación"]
    L --> V["Validación del contrato"]
    V --> A["AETHRYON: métricas y compuertas"]
    A --> P["Plan y traspaso trazable"]
    P --> G{"Datos y restricciones"}
    G -->|"Bloqueo o faltante crítico"| R["Resolver y crear revisión"]
    R --> V
    G -->|"Cálculo admisible"| F["FORGARYON: costo y precio"]
    F --> H["Revisión y handoff M10"]
    H --> R
```

## Propiedad de cada decisión

| Objeto | Propietario | Regla del puente |
|---|---|---|
| Fuente, fecha, alcance e independencia | VYRA / analista | Se registra procedencia; el software no autentica el documento |
| ORYON y AVI | AETHRYON | Se conservan como profundidad de materialización; no equivalen a E0–E5 |
| NOX y SAS | AETHRYON | Orientan revisión; no fijan importes ni probabilidades |
| Alcance, diseño y cantidades | FORGARYON M01–M03 | Deben existir en su entrada nativa; el puente no inventa geometría |
| Aplicabilidad y materiales | FORGARYON M02C | Sigue siendo obligatorio; un fallo declarado no puede sortearse |
| Insumos y recetas | FORGARYON M04–M05 | Unidades, especificación y evidencia originales |
| Recargo, comisión, impuestos y brecha | FORGARYON M06–M07 | Se usa el motor original, no una fórmula paralela |
| Preparación del entregable | M08 / M10 | El encargo autoriza preparar; no se simula envío ni renderer |
| Comprometer recursos o contactar terceros | Responsable autorizado | Ningún score otorga permiso |

El puente aplica la ruta de presupuesto completa M00, M01, M02, M02C, M03, M04, M05, M06, M07 y M08. M09 se omite con razón hasta contar con costos ejecutados conciliados. M10 se registra como handoff separado. Esta versión no intenta ejecutar todos los engines de AETHRYON ni automatizar el diseño técnico: utiliza el lote determinista que entrega el analista y vincula una tarea SAS concreta.

## Contratos

Los JSON Schema usan Draft 2020-12 con un subconjunto deliberadamente sencillo: type, const, enum, properties, required, additionalProperties, items, minItems, maxItems, uniqueItems, minLength, maxLength, pattern y minimum. `bridge/contracts.py` valida ese subconjunto; no se anuncia como validador universal de JSON Schema. Los objetos nativos internos se validan además por los motores originales, cuyos esquemas documentales son parciales.

| Archivo | Función | Controles semánticos adicionales |
|---|---|---|
| `interop-request.schema.json` | Encargo versionado | Misma identidad de proyecto, cronología, revisiones, referencias y política |
| `execution-plan.schema.json` | Plan generado por Python | Dependencias fijas en orden; ORYON separado del estado presupuestal |
| `interop-result.schema.json` | Resultado auditado | Hash canónico, estado compuesto y ausencia de autorización automática |
| `tool-arguments.schema.json` | Argumentos del host | Solo `request_json`; validación completa posterior dentro de Python |

La entrada contiene: `run_id`, `revision`, hash anterior, tipo live/synthetic, fecha de corte con zona horaria, pasaporte del ejecutor, lote nativo AETHRYON, selector SAS, proyecto nativo FORGARYON, cronología de todas sus evidencias, cuatro revisiones, compuertas y política de reserva. No se pide cadena de pensamiento privada: las revisiones llevan hallazgos, razones y condición de resolución.

`run_id` identifica la revisión por convención del host; `revision=1` exige hash anterior nulo y una revisión posterior exige hash anterior. El puente no consulta una base de datos ni verifica automáticamente que ese hash pertenezca a un expediente existente. El host debe conservar el antecedente y comprobar la cadena al reanudar. La CLI impide reemplazar un archivo de salida, pero no garantiza unicidad global del ID.

Los estados de evidencia de AETHRYON mantienen el contrato original: observed, estimated, unknown, disputed, not_applicable. Estimated necesita método y supuestos. Unknown no se convierte en cero. El núcleo excluye información posterior al corte. En FORGARYON se exige un registro cronológico por evidencia nativa y se comprueban también fechas de precio y revisión regulatoria. Un precio antiguo no se convierte en vigente por superar la validación cronológica: el analista revisa vigencia y disponibilidad.

## Traspaso de riesgo a presupuesto

Se implementan dos modos explícitos:

1. `preserve_native`: conserva `commercial.risk_fixed`; la lista de partidas de reserva debe estar vacía.
2. `documented_items`: suma importes MXN documentados y los inyecta exclusivamente en `commercial.risk_fixed`. El valor nativo previo debe ser cero, las referencias deben existir y estar disponibles al corte. No se repite un mismo grupo causal en dos partidas de reserva.

Para partidas de reserva \(r_i\), el traspaso es \(R=\sum_i r_i\). Cada importe es un **monto de escenario o evidencia declarado**, nunca una esperanza matemática derivada de un score. La versión 0.1.0 no implementa probabilidad × impacto ni contingencia porcentual automática. Una misma fuente puede describir riesgos distintos; si comparte grupo causal, esta implementación conservadora exige consolidarlos en una sola partida o revisar el expediente.

El puente guarda `field_bindings`: campo destino, método, moneda, importe y partidas con sus evidencias. No modifica recargo, impuestos, comisión, alcance, materiales ni aprobaciones. Una reserva no debe incluir un costo que ya está en una receta: Python detecta doble conteo del traspaso y de grupos, pero la comparación semántica contra todas las recetas corresponde al analista.

Después FORGARYON calcula el costo completo conforme a su política:

\[
C_{completo}=C_{directo}+C_{indirecto}+C_{financiero}+R
\]

Sin comisión que requiera cobertura, \(P_{neto}=C_{completo}(1+0.40)\). Con comisión se conserva exactamente la modalidad nativa elegida; el puente no la sustituye. El IVA se calcula después según el campo fiscal explícito del proyecto. El recargo del 40% equivale a un margen de \(0.40/1.40\approx28.5714\%\) antes de comisiones, no a margen de 40% sobre venta.

El redondeo y la precisión de FORGARYON se preservan: contexto Decimal de 28 dígitos y redondeos monetarios HALF_UP en los puntos originales. AETHRYON conserva su contexto de 50 dígitos y HALF_EVEN. La diferencia es intencional y documentada; usar un contexto universal cambiaría la reproducción histórica.

## Compuertas y estados

Las compuertas mínimas declaradas son `evidence_sufficiency`, `scope_integrity` y `technical_constraints`. Cada una tiene estado, razón, salidas afectadas y resolución requerida. Se registran además las cuatro revisiones causal, matemática, empírica y estratégica. Una autorrevisión no se etiqueta como independiente. La presencia de un registro pass no prueba que el revisor exista o que la conclusión sea verdadera.

| Estado del puente | Significado | Comportamiento |
|---|---|---|
| BLOCKED | Fallo declarado, contradicción o cálculo fallido | No presenta un total parcial como completo; conserva diagnóstico |
| WAITING_DATA | Cronología presupuestal incompleta | No ejecuta presupuesto hasta completar fechas |
| REVIEW | Estimación provisional, revisión pendiente, métrica incompleta, opacidad o simulación | Puede conservar precio completo E3 para revisión interna |
| READY_INTERNAL | Final, evidencia y revisiones declaradas resueltas, NOX admisible y E5 nativo | Handoff interno elegible; no se envía ni contrata |

Con NOX>0.80 o NOX desconocido se genera `review_depth=enhanced` y la salida queda en REVIEW. Es una regla conservadora nueva del **puente 0.1.0**, no una reescritura de la fórmula SAS ni una prohibición universal de investigar. Un SAS alto no elimina opacidad. Una cronología ex ante incompleta impide el cálculo de esa rama. Una evidencia AETHRYON posterior al corte deja su métrica excluida, mientras que el presupuesto puede seguir como REVIEW si tiene expediente propio completo y ninguna reserva usa esa evidencia.

Las bandas nativas ±15% preliminar y ±5% final comparan con el presupuesto del cliente sobre la misma base fiscal. No son garantía de precisión. El precio completo se mantiene aunque exceda el presupuesto. El puente no recorta esenciales para entrar en banda. Una nueva alternativa se calcula como nueva entrada completa y revisión, conservando original y política.

## Handoff a Report Studio

Se mantiene la especificación M10 0.1.0 existente. El puente devuelve módulo, hash del resultado interno, candidato M10-A para preliminar utilizable y elegibilidad interna para final. `renderer_executed=false` y `client_payload_generated=false` son explícitos.

El sobre completo contiene costos y política comercial y es **interno**. No debe entregarse al cliente como documento comercial. La proyección M10 debe seleccionar precios de venta, alcance, IVA y condiciones, ocultar costos/margen y conciliar totales. Su renderer y QA Word/PDF quedan fuera del ejecutable entregado; no se anuncia M10-C integrado por haber generado un hash.

## Reproducibilidad, recuperación y límites

Se canoniza JSON con claves ordenadas, UTF-8 y separadores fijos. Los decimales viajan como strings; se rechazan floats, NaN, infinito y claves duplicadas. `LOCK.json` congela código, esquemas y dependencias vendorizadas. La verificación se ejecuta antes del cálculo y detecta archivos añadidos o alterados en esas rutas. No es firma criptográfica ni defensa contra un atacante que sustituya código y lock juntos.

El sobre registra hash de entrada, hash del paquete, Python, revisión, plan, resultados nativos y hash final. Las referencias y los informes tienen sus propias huellas en el manifiesto de distribución. Reanudar significa recuperar una entrada guardada y crear la siguiente revisión; no volver a preguntar al modelo para reconstruir un número anterior.

Se probó reproducibilidad en repeticiones, procesos con distintas semillas de hash y contextos Decimal del llamador. No se probaron APIs de modelos, latencias, costos, sesiones remotas ni persistencia de producción. El análisis semántico, la evidencia y las aprobaciones declaradas requieren evaluación separada.
