# Validación reproducible SPEKTR x FORGARYON v0.2.0

Fecha: 2026-10-31. Alcance: validación offline de contratos, cálculos geométricos y puente universal; no pruebas con APIs reales GPT/Claude, no ejecución externa.

## Resultados efectivos

- 14 pruebas de SPEKTR: PASS (`python3 -m unittest discover -s tests -v`).
- 37 pruebas existentes de FORGARYON Universal 0.2.0: PASS, paquete original sin modificación (`python3 -m unittest discover -s tests -v` dentro del paquete original). Las 41 pruebas financieras anteriores permanecen documentadas por FORGARYON, pero no se ejecutaron de nuevo en esta entrega.
- Esquemas JSON Schema Draft 2020-12: 3 esquemas válidos; 4 fixtures positivos conformes con `jsonschema` 4.26.0.
- Integración: `execute_with_existing_forgaryon` ejecutó el `quantify` real del paquete Universal 0.2.0 con caso sintético aprobado en el test (revisión mock únicamente) y recibió `quantification` y `deployment_execution_plan`.
- Ejemplo modular con requerimiento crítico estimado: BLOQUEADO; área exacta `5.898 × 2.35 = 13.86030 m²` (Decimal).
- Ejemplo software con datos estimados: BLOQUEADO; no se inventan áreas ni precios.
- Revisión de host (`review_verified`) requerida explícitamente: no se obtiene de la respuesta del LLM.

## Brechas declaradas

- No existe conexión real de APIs GPT/Claude: transporte del modelo queda fuera del núcleo y debe habilitarse en entorno autenticado.
- Los criterios de completitud dependen de la evidencia y de revisión humana real; los tests usan fixtures sintéticos.
- No hay solver espacial certificado; MORPHO heredado es interfaz experimental no migrada en este paquete.
- No se genera un plan FORGARYON desde un brief sin fuentes: se exige el contrato Universal 2.0.0 completo y vigente, con cantidades, costos y políticas propias.
- La señal host `review_verified` no constituye firma criptográfica. AETHRYON debe verificar aprobación y autoridad fuera del LLM.
- No se generaron cotizaciones vigentes, no se realizó deploy y no se alteró GitHub ARKHE.


## Anexo v0.2.1 — validación de agentes por etapa

- Nuevos artefactos: 3 definiciones JSON, 3 esquemas por agente, políticas neutrales, validador Python y fixtures modular/software.
- **31 pruebas PASS** ejecutadas localmente sobre paquete consolidado: 17 nuevas + 14 heredadas.
- Esquemas Draft 2020-12 verificados con `jsonschema` 4.26.0 para seis fixtures de etapa; `jsonschema` es dependencia QA opcional, no de la lógica Python.
- Caso modular sintético: `5.898×2.35 = 13.86030 m2` por `Decimal`, estado estimado, no se promueve a condición conocida.
- Caso software: relaciones `depends_on` y no Muther, requisitos críticos estimados; el validador bloquea afirmaciones impropias.
- Invariantes: expediente/revisión consistente, medios obligatorios, N→R, árbol acíclico de cuatro niveles, adyacencias referenciadas, alternativa vinculada, no floats ni visualizaciones como evidencia de diseño.
- Los fixtures NO son resultados de GPT/Claude conectados. No se probó ejecución real de obra, dimensionamiento normativo, ni aprobaciones autenticadas del host AETHRYON.
- **No se modificó** el motor FORGARYON Universal 0.2.0 ni el repositorio ARKHÉ.
