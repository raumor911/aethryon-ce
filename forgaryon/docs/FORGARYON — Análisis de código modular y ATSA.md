---
tipo: motor
estado: borrador
version: 0.2.0
fecha_corte: 2026-11-06
fuente_url:
procedencia: iCloud
relacionado: ["[[FORGARYON — Carga y estado]]", "[[FORGARYON — Reglas vigentes]]", "[[Interacción — Calibración ATSA]]", "[[Interacción — SPEKTR en medio]]"]
tags: [aethryon/motor, forgaryon/codigo, forgaryon/modular, forgaryon/atsa]
---

# FORGARYON — Análisis de código modular y ATSA

**Qué es esta nota:** lectura del código de `universal_engine.py`, `deployment_engine.py`, `_quantification_v1/core_engine.py` y `forgaryon/calibration_engine.py` (ATSA), más comprobaciones ejecutadas en copias fuera de la bóveda. Es autorrevisión de Claude (principio 9), no revisión independiente.

## Universal Deployment: cómo funciona

1. **Valida el contrato** (`execution-plan.schema.json`). Todo campo desconocido se rechaza.
2. **Proyecta finanzas** (`financial_projection`) y calcula con aritmética exacta (fracciones desde cadenas decimales). Riesgo cualitativo `DESCONOCIDO` se rechaza, no se imputa.
3. **Cuantifica por escenario** (`optimistic`, `base`, `stress`): cantidad × precio ÷ base de precio, más contingencia por tasa de riesgo con tope. Los ensambles multiplican hijos con pesos exactos y se concilia la raíz contra la suma de hojas.
4. **Genera el plan operativo** (`deployment_engine.py`): tareas tipificadas por dominio, dependencias por fase, artefactos con productor, y presupuesto por tarea que debe sumar al total financiero.

## Comprobaciones ejecutadas (2026-11-06)

| Verificación | Resultado |
|---|---|
| Caso modular (`modular_project.json`, en la carpeta suelta de la bóveda): ledger = mensual = total, en base, optimista y stress | Cuadra en los tres escenarios (base 138,100.00; optimista 119,800.00; stress 229,550.00) |
| Acciones externas | No autorizadas; `actions_executed = false` |
| Pruebas del paquete | 37 OK |

## Limitaciones que hay que conocer

- **El resultado es costo, no precio.** `pricing_applied: false` y `tax_applied: false`. El caso modular no incluye el recargo de 40% ni el IVA de la política comercial. Para cotizar hay que aplicar la capa comercial de FORGARYON 2.3 por separado.
- **La "ruta crítica" no es una fecha.** `earliest_completion_hours` es la duración de la cadena de precedencias. No hay calendario laboral ni nivelación de recursos. El paquete lo declara en `scheduling_basis`, pero el nombre del campo puede inducir a error.
- **Barreras de fase.** Cada tarea depende de todas las tareas de la fase anterior. Es conservador: alarga la cadena crítica cuando hay tareas independientes dentro de una fase.
- **Contingencia con tope silencioso en el cálculo, visible en el resultado.** Si la suma de riesgos supera `cap_rate`, se aplica el tope y se marca `cap_applied: true`. Hay que revisar ese indicador en cada caso.

## ATSA: calibración declarada, no ajustada

- El perfil ATSA **declara** sus factores (`numerator`/`denominator`, p. ej. 152.87/2906.18). El historial guarda solo un **hash del documento fuente**, sin los valores numéricos.
- Por tanto, el código **no puede verificar** que el factor provenga de la cotización: valida estructura, fechas, fuga de datos, hash del perfil y registro de confianza, pero no recalcula el número.
- La reproducción de la cotización histórica (n = 1) demuestra que los parámetros declarados reproducen ese caso. Como los parámetros se eligieron para ajustarse a ese caso, la reproducción no es validación.
- Protección real: el modo de estimación exige un registro de confianza externo con al menos un proyecto de validación independiente. Hoy hay 0, así que ninguna estimación puede declararse calibrada. El diseño cierra por defecto (*fail-closed*), que es correcto.
- `commercial_rate` no entra al núcleo universal (`CAL_ADAPTER`); solo funciona en la reproducción histórica.

## Qué falta para que ATSA calibre de verdad

1. Guardar en el historial los valores numéricos del documento fuente, no solo su hash.
2. Que el código recalcule `numerator/denominator` desde esos valores, en lugar de aceptarlos declarados.
3. Al menos un proyecto independiente, reservado antes del ajuste, para validación.

## Recomendaciones (requieren aprobación)

- Documentar en la capa comercial que el resultado modular es costo: el precio se calcula aparte con el 40% sobre costo completo.
- Renombrar o explicar `earliest_completion_hours` como "duración de precedencia", no como fecha de entrega.
- Recalcular los factores ATSA desde sus valores fuente en una versión nueva del paquete.
