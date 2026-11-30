---
tipo: anexo
estado: sin-clasificar
version: 0.1.0
fecha_corte: 
fecha_importacion: 2026-11-11
fuente_url: 
procedencia: iCloud
origen_docx: "FORGARYON — NEXARYON-CI Prospecting _ Contrato económico y medición v0.1.0.docx"
sha256_docx: e72473725f9a16c2e14ef1bb272226cafc2b731a13ad99aa39986198172865a7
conversion: automatica (docx_a_md.py); revisar tablas y fórmulas contra el .docx
relacionado: []
tags: [conversion/docx]
---

> **Conversión automática** de `FORGARYON — NEXARYON-CI Prospecting _ Contrato económico y medición v0.1.0.docx`. El `.docx` es el original y no se modificó. Imágenes extraídas: 0. Formas o iconos omitidos: 0.

# FORGARYON — NEXARYON-CI PROSPECTING | Contrato económico v0.1.0

1 de noviembre de 2026. DRAFT experimental. Anexo de cuantificación de recursos de la capacidad NEXARYON-CI Prospecting v0.5.0 (AETHRYON). No modifica engine.py, commercial.py, budget.py, compliance.py ni FORGARYON Universal v0.2.0; no redefine la política comercial de CE.

## 1. Principio arquitectónico

AETHRYON y NEXARYON-CI identifican prospectos y producto. FORGARYON recibe únicamente métricas verificables de recursos y costos del proceso de descubrimiento, análisis, redacción y envío autorizado. En ningún caso el motor económico determina intención de compra ni sustituye gates de consentimiento o evidencia. El motor de prospección NO llama al motor arquitectónico de cotización para evaluar una empresa; utiliza cuantificación universal solo si se desea costear operación o proyecto posterior.

## 2. Unidad operativa y límites

Unidad analítica: primera operación de contacto confirmada por business_unit, fecha local e ICP/producto. Configuración del piloto: un run de Work por día hábil, modelo GPT-6.1 Terra Medio/Estándar, una zona y hasta dos ICP, límite de 15 candidatos, 20 búsquedas, 30 páginas/perfiles y TRES primeros contactos diarios. Cero contactos también es resultado válido. El costo de exploración no se atribuye únicamente a los contactos enviados; conservar costo completo del día para evitar sesgo.

## 3. Entradas observables

Por día: business_date (America/Mexico_City), business_unit, model_name, model_version_if_known, search_queries, page_visits, discovered_count, validated_count, reserved_first_contacts, confirmed_first_contacts, blocked_permission, unknown_delivery, input_tokens, output_tokens, cached_input_tokens, research_minutes, review_minutes, approved_external_costs. Cada precio es string decimal con moneda y procedencia (factura, tarifa publicada con fecha o costo interno aprobado). Las tasas son parámetros/versiones; nunca valores inventados ni extrapolados como observaciones.

## 4. Costo determinista

cost_ai = sum(uncached_input_tokens / 1000000 \* rate_input + cached_input_tokens / 1000000 \* rate_cached + output_tokens / 1000000 \* rate_output).

cost_search = billable_searches \* rate_search.

cost_tools = sum(cargos observados y autorizados).

cost_labor = research_minutes / 60 \* hourly_rate_research + review_minutes / 60 \* hourly_rate_review.

total = cost_ai + cost_search + cost_tools + cost_labor; separar subtotales por moneda. Si faltan tarifas, resultado parcial/UNKNOWN y prohibido convertirlo a 0. Las tasas por contacto confirmado y por prospecto validado se calculan solo si el denominador >0, o son null con explicación.

Se emplea decimal.Decimal para moneda y ratios; sin float ni suposiciones de tipo de cambio. La conversión a MXN requiere exchange_rate, fuente y fecha proporcionadas y aprobadas.

## 5. KPIs útiles y limitaciones

Costo por prospecto investigado, por ICP validado, por primer contacto confirmado y por contacto bloqueado; tasa de fit validado (validado / investigado); conversión a primer contacto (enviados / validado) y tasa de bloqueo (sin permiso / elegibles). Los resultados no demuestran ventas. Reuniones, negocio y LTV se medirán desde KYBERION después de promociones manuales; no contar UNKNOWN_DELIVERY como SENT. Los montos por oportunidad no se calculan desde una inferencia de interés ni desde CFS.

La atribución multiempresa debe separar business_unit y permisos; no presentar un mismo gasto como costo pagado por tres organizaciones si no existe acuerdo o facturación.

## 6. Integración del contrato

El JSON económico de entrada 'economics-input.schema.json' y el archivo Python 'calculate_economics.py' son adaptadores complementarios en el bundle prospecting; no se acoplan a los esquemas internos de presupuesto ni cambian el namespace FORGARYON-UQ-2.0.0. La salida calcula y documenta inputs, versión, fecha, fuente de tarifas, decimales, totales y fórmulas. Para un proyecto comercial contratado, generar encargo específico FORGARYON según sus compuertas y contratos existentes, en lugar de convertir una ficha de prospecto directamente en presupuesto.

## 7. Puntos de no interferencia

No tocar precio nativo, recargo 0.40 (markup) ni reservas de CE. No sumar contingencia basada en NOX ni convertir SAS/ORYON en probabilidades. No reinterpretar estados KYBERION como nivel de interés estadístico. No guardar información personal o secretos en logs de costos. No ejecutar compras, servicios externos, campañas ni integraciones WhatsApp desde este anexo.

## 8. Validación y fase de despliegue

Pruebas del adaptador decimal: reproducibilidad para mismo JSON, tasas desconocidas generan resultados pendientes, denominador cero no produce división, tokens cached separados, números como strings, costos por moneda sin mezcla, no duplicar cargos entre categorías, caso 0 contactos. Para aceptación comercial: comparar tarifa de proveedor real, costo observado del piloto y minutos del BDM; aprobación del fundador antes de elevar cupos. ESTADO: especificación documental DRAFT; no hay costos reales medidos del piloto, ni despliegue, ni prueba de producción.

## 9. Referencias vigentes

FORGARYON Universal README 0.2.0 / execution-plan.schema.json; FORGARYON Anexo Interoperabilidad con AETHRYON 0.1.0; AETHRYON Anexo 12 NEXARYON-CI Prospecting v0.5.0; KYBERION repositorio privado raumor911/kyberion (migración 001_pipeline_v1.sql, src/types/index.ts). Las reglas originales siguen teniendo precedencia en sus respectivos dominios.
