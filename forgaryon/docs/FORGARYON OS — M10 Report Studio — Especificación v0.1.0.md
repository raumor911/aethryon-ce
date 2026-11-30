---
tipo: anexo
estado: sin-clasificar
version: 0.1.0
fecha_corte: 
fecha_importacion: 2026-11-11
fuente_url: 
procedencia: iCloud
origen_docx: "FORGARYON OS — M10 Report Studio — Especificación v0.1.0.docx"
sha256_docx: ebde845accc317101867fa173b972d272a94506e4d52001861a5fc6dd7979065
conversion: automatica (docx_a_md.py); revisar tablas y fórmulas contra el .docx
relacionado: []
tags: [conversion/docx]
---

> **Conversión automática** de `FORGARYON OS — M10 Report Studio — Especificación v0.1.0.docx`. El `.docx` es el original y no se modificó. Imágenes extraídas: 0. Formas o iconos omitidos: 0.

**FORGARYON OS · M10 REPORT STUDIO**

Especificación 0.1.0 | Creativos Espacios | 28 de octubre de 2026

ESTADO: Módulo diseñado y generador de presupuesto de viabilidad funcional; integración al runtime FORGARYON 2.2 pendiente.

\1. PROPÓSITO

Convertir resultados económicos y técnicos versionados de FORGARYON en documentos corporativos reproducibles, adecuados al nivel de decisión y destinatario. M10 no calcula precios ni modifica márgenes, cantidades o recargos; consume la salida de M01–M09 con procedencia verificable.

\2. SALIDAS

M10-A · Presupuesto preliminar de viabilidad (implementado). Documento breve orientado al cliente antes de la ingeniería y propuesta detallada: inversión estimada, 4 a 7 conceptos macro, alcance, inclusiones, exclusiones, base fiscal y siguiente fase. Sin APU ni desglose de utilidad.

M10-B · Expediente técnico y arquitectónico (especificado; renderer genérico pendiente). Portada, brief, programa, acabados, instalaciones, presupuesto, evidencia y láminas arquitectónicas A3. Cada plano debe indicar madurez (conceptual, anteproyecto, ejecutivo), revisión, cotas y estado de validación.

M10-C · Propuesta económica detallada (especificado; renderer pendiente). Conceptos, unidades, cantidades, precios de venta, IVA, programa e inclusiones/exclusiones, reconciliados con la salida final autorizada.

\3. PUERTA DE DECISIÓN COMERCIAL

M01–M08 producen estimación provisional y estado de presupuesto. M10-A la presenta sin modificar la cifra. El cliente indica compatible, incompatible, requiere ajuste o pendiente. Compatible autoriza solamente acordar la próxima fase, no compra ni aprobación de ingeniería. Al aprobar el siguiente alcance, M02/M03 se refinan y se elabora M10-B; posteriormente se recalculan M03–M08 y se emite M10-C si están completas las autorizaciones.

\4. DATOS MÍNIMOS PARA M10-A

report_id, version, fecha, empresa, cliente, proyecto, breve objetivo, marca y logotipo, total neto agrupado, reserva, IVA, total estimado, base de moneda, estatus de cada fuente, inclusiones, exclusiones, supuestos, imagen conceptual autorizada, estado de revisión y siguiente fase. Un campo faltante no se reemplaza por cero.

\5. CONTROLES

Conciliar con Decimal: suma de capítulos macro + reserva + IVA = total. No revelar costos directos o política de margen al cliente. Mantener IVA, compra del contenedor, transporte y equipamiento explícitamente incluidos o excluidos. No presentar como precio firme un histórico o provisión. No afirmar exactitud constructiva por render; planos ejecutivos requieren dimensiones reales, cálculo y responsable competente. Revisar exportación visual Word/PDF, logotipo, cortes, tablas, bordes y derechos de imagen. No enviar sin autorización humana.

\6. LINEAMIENTOS EDITORIALES

Portada o encabezado de marca, jerarquía breve, tipografía legible, números alineados, una paleta corporativa y espacios en blanco equilibrados. M10-A se limita idealmente a una página; M10-B a expediente con anexos A3; M10-C presenta resumen y catálogo detallado. Evitar tablas excesivamente densas y bloques de notas legales fuera de alcance.

\7. MENSAJE DE TRANSICIÓN OBLIGATORIO

“Si este nivel de inversión se encuentra dentro de su expectativa económica, podremos acordar la siguiente fase para definir el alcance y elaborar una propuesta económica detallada, con conceptos, cantidades, especificaciones y condiciones del proyecto.”

\8. REFERENCIA REPRODUCIBLE

Paquete local FORGARYON_M10_ReportStudio_v0_1.zip:

\- M10_MODULE_SPEC.md: contrato y diseño completo.

\- report_studio.py: generador DOCX de M10-A.

\- examples/ce_cafeteria_budget.json: muestra parametrizada de Creativos Espacios.

\- assets/: logotipo e imagen conceptual.

\- test_report_studio.py: cinco pruebas de validación.

El ejemplo reproduce una referencia de inversión de \$321,321.53 MXN, incluyendo contenedor y adaptación, antes de transporte, maniobras y equipamiento comercial. El número es histórico/provisional, no un nuevo resultado certificado del motor FORGARYON 2.2.

\9. INTEGRACIÓN FUTURA

Registrar M10 en modules.json con activación de sus subtipos A/B/C, conectar la salida inmutable de M07/M08, registrar hashes de insumos/salidas, añadir pruebas end-to-end y publicar plantilla aprobada. No alterar el runtime existente hasta integrar y validar estas dependencias.
