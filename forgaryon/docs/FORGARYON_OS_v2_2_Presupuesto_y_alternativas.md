---
tipo: anexo
estado: sin-clasificar
version: 
fecha_corte: 
fecha_importacion: 2026-11-11
fuente_url: 
procedencia: iCloud
origen_docx: "FORGARYON_OS_v2_2_Presupuesto_y_alternativas.docx"
sha256_docx: 6bddd7e80c29e224fd0ecb4eaefce4488498fb174fd249c4d31b87ee6dd2a35b
conversion: automatica (docx_a_md.py); revisar tablas y fórmulas contra el .docx
relacionado: []
tags: [conversion/docx]
---

> **Conversión automática** de `FORGARYON_OS_v2_2_Presupuesto_y_alternativas.docx`. El `.docx` es el original y no se modificó. Imágenes extraídas: 0. Formas o iconos omitidos: 0.

# FORGARYON OS ajuste al presupuesto y alternativas de alcance

Creativos Espacios<br>Versión 2.2.0 · 28 de octubre de 2026<br>Reglas de compatibilidad presupuestal y cotización final

## Regla principal

FORGARYON siempre muestra el precio calculado del concepto completo, aunque supere el presupuesto del cliente. Presenta la brecha en pesos y porcentaje, explica los factores que la provocan y ofrece alternativas de alcance para reducir costos. No cambia el costo ni el recargo para aparentar que la idea cabe en el presupuesto.

## Bandas por etapa

| Etapa | Banda frente al presupuesto B | Tratamiento |
|---|---|---|
| Presupuesto preliminar | De 0.85B a 1.15B | Permite explorar el alcance; un exceso sigue visible y sujeto a decisión del cliente. |
| Cotización final | De 0.95B a 1.05B | Máximo +5% para el alcance a emitir bajo esta regla; el exceso sobre B requiere aceptación explícita. |
| Precio por debajo de la banda | Menor que 0.85B o 0.95B | Revisar omisiones, cantidades y equivalencia. Si el ahorro es real, conservarlo; no subir el precio para entrar a la banda. |

En esta versión las bandas se aplican a la desviación del precio frente al presupuesto del cliente, con igual base fiscal y alcance declarado. Son un criterio de ajuste presupuestal, distinto del error de estimación frente al costo real. La precisión predictiva para proyectos nuevos continúa no validada; estar en banda no prueba exactitud.

## Reglas conservadas

Se mantiene el recargo del 40% sobre costo completo, separado del margen sobre venta de 28.5714%. Se mantienen la trazabilidad de cantidades, recetas y precios, el modo histórico de reproducción y los controles de emisión. Esta actualización no altera la cotización histórica de el cliente histórico ni convierte sus precios en tarifas vigentes.

Estado de implementación: núcleo v2.2 con comparación de presupuesto y alternativas recalculadas, 74 pruebas aprobadas y ejemplos reproducibles. La explicación técnica y la clasificación de necesidades las realiza el agente con evidencia; el motor no puede decidir por una imagen qué componente es prescindible.

<br>

# 1 Modelo matemático y condiciones de avance

## Desviación y brecha

Sea B>0 el presupuesto del cliente y P el precio calculado en la misma base fiscal. Desviación δ=(P−B)/B. Brecha G=max(0,P−B). Para etapa preliminar τ=0.15; para cotización final τ=0.05. La banda es [B(1−τ),B(1+τ)]. Exceso sobre banda=max(0,P−B(1+τ)). El precio P se conserva sin modificaciones al clasificarlo.

budget_basis=gross compara con el total con IVA; net compara con venta neta. No comparar un presupuesto sin IVA con un precio con IVA ni mezclar compra de equipos con una base que los excluye. Si falta B, declarar evaluación no disponible. Un presupuesto cero o negativo no permite calcular desviación y bloquea esa entrada.

## Lectura del resultado

WITHIN_BAND indica compatibilidad con la banda de la etapa. ABOVE_BAND exige ajustar alcance o presupuesto. BELOW_BAND activa revisión de integridad; no representa un problema si existe ahorro válido. Un precio entre B y 1.15B sigue siendo mayor al presupuesto, aunque se admita como aproximación preliminar. El sistema debe mostrarlo como tal.

## Cotización final

Para entradas 2.2, emitir requiere estimate_stage=final_quote, presupuesto conocido, P≤1.05B y las validaciones de alcance, precios y responsable ya establecidas. Si B&lt;P≤1.05B, registrar aceptación real del exceso en budget_overrun_approval. Estar dentro de la banda no constituye autorización automática para gastar más. Si P>1.05B, conservar el precio calculado como propuesta fuera de banda y presentar alternativas; no pasa a E5.

Un precio inferior a 0.95B conserva posibilidad de emisión después de revisar cobertura y aprobar el alcance. El límite inferior es una señal de revisión, no una obligación de consumir el presupuesto. Si el cliente establece un tope rígido, usar B como máximo efectivo o registrar el presupuesto revisado antes de emitir.

## Presupuesto y precisión

La meta de error de 5% frente a una referencia real sigue siendo un control separado del ajuste al presupuesto. No usar la banda de cliente para declarar calibración ni aplicar un descuento de 5% a un precio incierto. El agente debe reportar estado de la precisión y alcance de la evidencia en cada salida.

<br>

# 2 Diagnóstico del sobrecosto y alcance prescindible

## Explicar por qué la idea no cabe

Presentar el total completo, presupuesto, brecha y porcentaje. Identificar los principales costos directos y cargos del proyecto, pero no confundir participación de costo con causa demostrada del sobrecosto. Relacionar cada causa con una decisión: dimensiones y número de vanos, refuerzos requeridos, material, terminación, mobiliario fijo, servicios disponibles, montaje, transporte o plazo. Citar el generador, receta o fuente que sustenta la conclusión.

Distinguir alcance obligatorio de preferencias. Si no existe una alternativa verificada que conserve requisitos dentro de B, indicar: con el alcance y costos evaluados, la idea requiere P y no cabe en B; la menor alternativa evaluada es Pmín. Pmín es el mínimo de opciones examinadas, no un óptimo global ni el costo mínimo técnicamente posible.

## Clasificación por elemento

| Clasificación | Criterio y acción |
|---|---|
| Esencial | Necesario para función, integridad, seguridad o requisito aplicable confirmado. No eliminar como ahorro. |
| Compromiso del cliente | Prestación expresamente obligatoria. Mantener hasta que el cliente modifique el requisito. |
| Simplificable | Puede cambiar de sistema o acabado manteniendo función; definir solución y comprobar costo. |
| Opcional | Preferencia que puede retirarse sin impedir el uso acordado; mostrar la pérdida y pedir selección de alcance. |
| No definido | Falta evidencia para clasificar; conservar provisional y solicitar el dato de mayor impacto. |

Ejemplos potenciales de simplificación: recubrimientos decorativos, mobiliario accesorio, iluminación ornamental o plataforma adicional cuando no es parte del uso obligatorio. No eliminar refuerzos, protecciones eléctricas, sellos, ventilación o instalaciones necesarias para forzar el ajuste. Su necesidad depende del caso y de revisión técnica; el agente no los declara prescindibles por costo.

## Contrato de alternativas

Para cada alternativa registrar elementos retirados o sustituidos, ahorro recalculado, nuevo total, desviación, función o apariencia afectada, dependencia de otras partidas, plazo y pendientes. Presentar primero el concepto completo; después la opción recomendada y, si aporta valor, otra más austera. No sumar ahorros aislados cuando las alternativas comparten componentes o son mutuamente excluyentes.

<br>

# 3 Recálculo y ejemplo reproducible

## Regla de ahorro real

Ahorro=Pbase−Palternativa, después de recalcular cantidades, compras, mano de obra, indirectos y la política comercial aplicable. No equivale necesariamente al importe aislado de la partida eliminada. Conservar las mismas reglas y base fiscal para comparar. Si cambia logística, financiamiento o duración, construir una versión adicional con justificación y calendario actualizados; no modificar esos cargos sin explicarlo.

El comparador de v2.2 recibe dos proyectos completos y los ejecuta de nuevo. Bloquea si se elimina cobertura registrada como esencial o si cambia moneda, presupuesto, base fiscal, etapa o política comercial en una comparación de alcance. Requiere motivo de la alternativa. Los elementos esenciales deben estar identificados por el agente; el motor no detecta una clasificación falsa o incompleta.

## Demostración sobre costos históricos

Se usa el escenario de recargo 40% sobre el alcance histórico de julio, con un presupuesto hipotético de \$180,000 con IVA. Solo para esta demostración se declara opcional la plataforma transitable del techo. No se cambia la cotización original ni se afirma que ese elemento fuera opcional para su cliente.

| Concepto | Alcance base | Sin plataforma opcional |
|---|---|---|
| Precio con IVA MXN | 205,529.51 | 178,598.89 |
| Desviación frente a 180,000 | +14.1831% | −0.7784% |
| Brecha sobre el presupuesto | 25,529.51 | 0.00 |
| Ahorro con IVA | 0.00 | 26,930.62 |
| Banda preliminar ±15% | Dentro, con exceso visible | Dentro |
| Banda final ±5% | Fuera por exceso | Dentro, sujeto a revisión |

La eliminación reduce directo de plataforma y el indirecto proporcional correspondiente; se conserva el financiamiento fijo del escenario. El recargo de 40% y el IVA se recalculan. El ahorro de \$26,930.62 corresponde a esta política y estos datos históricos, no a una oferta vigente. Se pierde la superficie transitable de techo y debe confirmarse que el uso del cliente no la requiere.

Los archivos budget_examples incluyen entrada base, alternativa, resultado y comparación. Pruebas adicionales verifican límites exactos de ±15% y +5%, ahorro real, protección de esenciales, invariancia del precio al cambiar de etapa y condiciones de emisión.

<br>

# 4 Protocolo del agente y control de versión

## Secuencia de ejecución

M01 registra presupuesto, IVA, equipos incluidos y rigidez del tope. M02 clasifica necesidades y genera alternativas técnicamente explícitas. M03 a M06 calculan el concepto completo. M07 compara contra B, explica causas y recalcula alternativas. M08 presenta el precio original y las opciones con sus diferencias y condiciones. La aceptación de un alcance genera nueva versión; no reemplaza silenciosamente el concepto recibido.

## Salida obligatoria cuando P supera B

1 Precio del concepto completo y costo de base. 2 Presupuesto y brecha en pesos y porcentaje. 3 Banda de la etapa y estado. 4 Causas documentadas de la brecha. 5 Esenciales que deben conservarse. 6 Opcionales o simplificaciones con ahorro y pérdida de prestaciones. 7 Alternativa recomendada y precio resultante. 8 Decisiones pendientes y estado de precisión. Si no hay opción comprobada dentro del tope, decirlo claramente.

## Prompt para activar la regla

Aplica FORGARYON OS 2.2.0. Calcula primero el precio completo del concepto sin ajustarlo artificialmente al presupuesto. Compara en igual base fiscal con el tope del cliente y usa ±15% para presupuesto preliminar y ±5% para cotización final. Si supera el tope, muestra brecha, causas con evidencia, esenciales que se conservan y opcionales o simplificaciones que pueden reducir costo. Recalcula cada alternativa completa con recargo de 40%; entrega ahorro, nuevo precio y prestaciones que cambian. No elimines elementos técnicos necesarios ni supongas aceptación del exceso. Separa ajuste presupuestal de precisión predictiva.

## Campos y precedencia

Se agregan estimate_stage, budget_basis, essential_coverage, alternative_reason y budget_overrun_approval. budget_analysis devuelve precio, presupuesto, desviación, banda, estado, brecha, principales directos y condición de ajuste final. El núcleo mantiene compatibilidad de lectura con 2.0 y 2.1; nuevas cotizaciones usan 2.2 para aplicar todas las reglas.

Esta actualización y company_policy.json gobiernan bandas y alternativas; v2.1 gobierna el recargo y el modo histórico; v2.0 conserva la arquitectura. El paquete incluye los manuales antecedentes, motor, catálogo histórico, pruebas y ejemplos. Pasaron 74 pruebas automatizadas. Fecha de corte 28 de octubre de 2026. Las bandas son reglas operativas del usuario; no son estándares externos ni evidencia de precisión empírica.
