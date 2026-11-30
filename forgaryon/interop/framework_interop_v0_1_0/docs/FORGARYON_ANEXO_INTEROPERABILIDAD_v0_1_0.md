# FORGARYON DRAFT · Anexo de interoperabilidad con AETHRYON

Versión del anexo 0.1.0 · 29 de octubre de 2026 · Core 2.3.0 y adaptador 2.3.1 conservados.

## Adecuación incorporada

FORGARYON recibe el expediente y los parámetros trazables de AETHRYON mediante un puente Python. El ingreso se realiza antes de M00; el presupuesto sigue calculándose con `engine.py`, `commercial.py`, `budget.py` y `compliance.py` originales. No se redefine un motor comercial paralelo.

El anexo complementa Framework v2.0, calibración/política v2.1, presupuesto/alternativas v2.2, cumplimiento/materiales v2.3, interfaz portable v2.3.1 y la especificación M10 0.1.0. Solo gobierna el intercambio implementado. Los manuales originales permanecen como referencia y las fórmulas no cambian.

## Inserción por módulo

| Módulo | Cambio aplicado |
|---|---|
| M00 | Ingreso `interop-request`, identidad/corte/versiones y plan con dependencias |
| M01 | Cronología obligatoria por evidencia nativa; referencias cruzadas de reserva |
| M02 | Diseño original preservado; AETHRYON no llena geometría o aprobaciones |
| M02C | No se permite degradar a esquemas 2.2 para omitir revisión; fallo técnico declarado bloquea |
| M03–M05 | Cantidades, precios, unidades, recetas y esenciales sin cambios |
| M06 | Reserva fija preservada o suma explícita documentada; recargo 40% intacto |
| M07 | Precio completo y brecha conservados; no se comprime el precio para entrar en banda |
| M08 | Estado compuesto del puente; E5 nativo necesario para elegibilidad final interna |
| M09 | Omitido con razón mientras no existan costos ejecutados conciliados |
| M10 | Handoff de hash y candidatura; renderer todavía separado |

La plantilla original `execution_plan.template.json` se identifica como 2.2 y no incluye M02C/M10. Se preserva para reproducción histórica, pero **no se usa como plantilla activa de este puente**. El plan nuevo se genera mediante `execution-plan.schema.json`, incluye M02C y declara explícitamente el handoff M10. `modules.json` original no se modifica para anunciar un renderer no integrado.

## Política comercial preservada

Se conserva `standard_company`, `profit_mode=markup`, `profit_rate=0.40`. El recargo aplica al costo completo; no es margen de 40% sobre venta. Comisión e IVA provienen de la entrada nativa. El puente 0.1.0 no admite excepciones comerciales: se tramitan fuera del puente con el procedimiento existente y una revisión explícita.

Las bandas preliminar ±15% y final ±5% son ajuste al presupuesto del cliente sobre la misma base fiscal, no precisión predictiva. No se aumentan precios bajos para consumir presupuesto. Se conserva el precio de todo el alcance y se recalcúla cada alternativa completa. El permiso de excepción presupuestal o aprobación responsable no se crea desde AETHRYON.

La reserva recibida conserva importe MXN, razón y evidencia. Se rechaza sumarla sobre otra reserva nativa no nula o duplicar grupo causal. La revisión debe comprobar además que ningún concepto reservado ya esté costeado en las recetas. El puente no infiere probabilidades ni aplica un porcentaje según NOX.

## Compatibilidad y migración

1. Conservar el paquete Python 2.3.1 y sus expedientes sin sobrescribirlos.
2. Descomprimir este paquete en una carpeta nueva; verificar `LOCK.json`.
3. Ejecutar regresión y el ejemplo sintético; comprobar E3/REVIEW y totales conciliados.
4. Para un caso real, usar proyecto 2.3.0 con `purpose=new_quote`, evidencia propia y fechas completas; no reciclar precios históricos como vigentes.
5. Guardar cada solicitud y resultado en rutas nuevas. La reversión consiste en ejecutar el paquete previo sobre su entrada original.

El núcleo conserva reproducción 2.0–2.2 e históricos por su propia interfaz. El puente solo admite nuevos proyectos 2.3.0; el replay histórico se verifica por separado. No se simula una certificación retrospectiva M02C sobre proyectos heredados.

## Criterio de entrega al cliente

El JSON con costos, utilidad, recetas y política es interno. Report Studio debe construir una proyección comercial reconciliada y verificar su presentación. El handoff no significa que un DOCX/PDF se haya generado, revisado o enviado. Una estimación provisional puede presentarse como viabilidad con sus límites; una propuesta firme exige las compuertas de alcance, diseño, M02C, presupuesto y responsables correspondientes.

Las pruebas locales cubren interoperabilidad y regresión matemática. La validez de cantidades, costo ejecutado, normas vigentes y aprobaciones requiere evidencia del proyecto. El anexo no afirma una precisión predictiva del 5%.
