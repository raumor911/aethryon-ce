---
tipo: anexo
estado: sin-clasificar
version: 
fecha_corte: 
fecha_importacion: 2026-11-11
fuente_url: 
procedencia: iCloud
origen_docx: "FORGARYON_OS_v2_1_Calibracion_y_politica_40.docx"
sha256_docx: 82968ec6500077dc9f33db94d78fd74c022f8b5b10fb9ac5189b245fda29417d
conversion: automatica (docx_a_md.py); revisar tablas y fórmulas contra el .docx
relacionado: []
tags: [conversion/docx]
---

> **Conversión automática** de `FORGARYON_OS_v2_1_Calibracion_y_politica_40.docx`. El `.docx` es el original y no se modificó. Imágenes extraídas: 0. Formas o iconos omitidos: 0.

# FORGARYON OS calibración comercial y recargo sobre costo

Creativos Espacios<br>Versión 2.1.0 · 28 de octubre de 2026<br>Actualización del framework y su núcleo ejecutable

## Resultado de la reproducción

La cotización Coffee Shop Propuesta B del 16 de julio de 2026, identificada en su portada como preparada por Cliente histórico A, se reprodujo por sus diez renglones de costo directo. El precio público total del modelo es \$162,710.49 MXN con IVA, igual al documento: diferencia \$0.00 y desviación total de 0.00%. La mayor diferencia de venta neta por renglón es \$0.01, equivalente a 0.0000762%.

| Comparación | Total con IVA MXN | Desviación |
|---|---|---|
| Referencia de el cliente histórico | 162,710.49 | Base |
| Regla general v2 aplicada a este alcance | 180,964.95 | +11.21898% |
| Modelo histórico calibrado v2.1 | 162,710.49 | 0.00000% |

## Qué se calibró

Se ajustaron las bases de cargos, el método aditivo histórico y el porcentaje de indirectos implícito en un renglón. Los costos directos proceden del mismo PDF; no se reconstruyeron sus insumos ni rendimientos porque ese documento no incluye las recetas de producción. El resultado comprueba reproducción comercial dentro del 5% solicitado para este caso, no capacidad predictiva del 5% para nuevos proyectos.

## Nueva política confirmada

La empresa aplica 40% de recargo sobre el costo, no margen de 40% sobre venta. En v2.1 se define como base el costo completo presupuestado: directos, indirectos, financiamiento y reserva explícita. Precio neto=1.40×costo; utilidad=0.40×costo; margen sobre venta=28.5714%, antes de comisión e impuestos sobre resultados. La comisión se muestra por separado y el IVA no se cuenta como ganancia.

El paquete distingue modo histórico de reproducción y modo de nueva política. No cambia los precios de el cliente histórico para hacerlos coincidir con la nueva utilidad. Incluye entradas, resultados, comparación por renglón, política y 58 pruebas automatizadas aprobadas.

<br>

# 1 Caso y protocolo de calibración

## Fuente y alcance

Cotización Indirectos Coffee Shop Propuesta B, 16 de julio de 2026, página 1; preparada por Cliente histórico A. Archivo en Drive: https://drive.google.com/file/d/1rv3atkXjHOgBBcGv9alGZjNTX-zi8LLg/view. Se verificaron visualmente el desglose, las columnas y la autoría. El original permanece sin cambios.

El proyecto histórico es una cafetería de 10 ft obtenida del corte de un contenedor de 20 ft, con dos ventanas proyectables y plataforma transitable sobre techo. Incluye adquisición del contenedor completo, maniobra de carga y transporte. No debe confundirse con la cafetería posterior de 20 ft sin terraza. Su plataforma se conserva en la reproducción para mantener alcance comparable.

## Diseño de la prueba

1 Fijar cantidades, costos directos, precios y fecha del PDF. 2 Ejecutar una regla general equivalente a v2: indirectos y financiamiento sobre todos los directos, y 20% de recargo sobre el costo completo. 3 Identificar las bases reales de el cliente histórico. 4 Obtener la tasa de indirectos exclusivamente de H01. 5 Verificar los seis renglones restantes sujetos a cargos y los tres renglones de paso. 6 Conciliar subtotal, IVA y total sin un factor corrector sobre el resultado.

La tasa se ajusta con H01 y no con el total del proyecto. Las demás partidas sirven como comprobación dentro de la misma cotización, no como proyectos independientes. Se conserva n=1 proyecto para evaluar límites de validación. La repetición del documento en español e inglés y las versiones del mismo proyecto no aumentan n.

## Costo base y discrepancias de presentación

Se tomaron los costos directos totales impresos de cada renglón. Para AC01, el PU directo impreso \$42.44×55.62 m² da \$2,360.5128, mientras el CD total mostrado es \$2,360.70. El motor conserva ese total y deriva el PU implícito CD/cantidad, aproximadamente \$42.4433657/m². Es una conciliación del documento, no un nuevo precio de proveedor ni evidencia de costo real ejecutado.

En el JSON, los costos agregados usan una categoría técnica de importe directo global para pasar por el motor. Eso no afirma que el cliente histórico subcontrató las partidas ni crea un APU de insumos. Los proyectos nuevos deben usar recetas revisadas o costos globales explícitamente cotizados y vigentes.

<br>

# 2 Reglas históricas identificadas y ajuste del motor

## Bases por partida

Directos totales CD=\$122,150.42. Base sujeta a cargos D=\$68,550.42: corte, refuerzo, reconstrucción de pared, ambas ventanas, plataforma y preparación/primer. Se excluyen de esa base contenedor \$44,500, maniobra \$1,600 y transporte \$7,500. Estas exclusiones corresponden al documento histórico; no se transfieren automáticamente a nuevos proyectos.

## Modelo aditivo

i=130.20/2,641.47=0.04929073584, equivalente a 4.929073584%. El encabezado redondea el porcentaje; usar 4.9% o 4.93% no reproduce todos sus centavos. La tasa ajustada se guarda con su fuente y precisión. I=i×D; F=0.015×D; U=0.20×D. Venta neta=CD+I+F+U. Comisión interna=0.04×U; no se agrega a la venta ni se aplica como 4% del precio público.

| Concepto | Base o importe MXN |
|---|---|
| Costo directo total CD | 122,150.42 |
| Base de cargos D | 68,550.42 |
| Indirectos I | 3,378.90 |
| Financiamiento F | 1,028.26 |
| Utilidad histórica U | 13,710.08 |
| Venta neta | 140,267.66 |
| IVA histórico 16 por ciento | 22,442.83 |
| Total al público | 162,710.49 |
| Comisión interna sobre utilidad | 548.40 |

## Por qué fallaba la regla general

El motor v2 disponía de un modelo válido para otras políticas: aplicar recargo sobre costo completo. Para esta reproducción, ese modelo cargaba conceptos que el cliente histórico trató como paso y aplicaba utilidad sobre directos más cargos. El exceso de 11.21898% era un desajuste de estructura comercial, no prueba de que los precios de los insumos estuvieran 11% altos. No se corrigió multiplicando todo por un factor para forzar el total.

Se agregan commercial_model=historical_additive, indicadores de elegibilidad por renglón y comisión con base profit_internal. El modo histórico requiere purpose=historical_reproduction y no pasa a emitible aunque se activen banderas de aprobación.

<br>

# 3 Comparación de las diez partidas

| ID | CD fuente | Venta fuente | Venta modelo | Diferencia |
|---|---|---|---|---|
| CONT | 44,500.00 | 44,500.00 | 44,500.00 | 0.00 |
| H01 | 2,641.47 | 3,339.59 | 3,339.59 | 0.00 |
| H02 | 16,106.22 | 20,362.94 | 20,362.94 | 0.00 |
| H04b | 9,043.14 | 11,433.16 | 11,433.16 | 0.00 |
| H06 | 12,209.28 | 15,436.08 | 15,436.08 | 0.00 |
| H07 | 10,385.70 | 13,130.55 | 13,130.54 | -0.01 |
| H08 | 15,803.91 | 19,980.73 | 19,980.74 | 0.01 |
| AC01 | 2,360.70 | 2,984.61 | 2,984.61 | 0.00 |
| LOAD | 1,600.00 | 1,600.00 | 1,600.00 | 0.00 |
| TRUCK | 7,500.00 | 7,500.00 | 7,500.00 | 0.00 |

## Identificación de renglones

CONT: contenedor. H01: corte transversal. H02: refuerzo en cara cortada. H04b: reconstrucción de pared transversal. H06: ventana 2.30×1.00 m. H07: ventana 1.50×1.00 m. H08: plataforma transitable. AC01: preparación y primer 55.62 m². LOAD: maniobra. TRUCK: transporte. Todos los importes de esta tabla son netos, sin IVA.

## Criterio de aceptación

Error por renglón=(venta modelo−venta fuente)/venta fuente. Error total=(total modelo−total fuente)/total fuente. Se exige |error|≤5% tanto en cada renglón comparable como en el total. Se cumplen ambos controles en este caso. La diferencia máxima por renglón es un centavo y la total es cero después del redondeo. Se incluyen los datos completos en calibration/line_comparison.csv y calibration_report.json.

## Qué permanece paramétrico

Las cantidades alimentan el costo y las bases de cargos; no se utiliza el total histórico como entrada de venta. Al duplicar la cantidad de la ventana H06, aumenta su costo directo en \$12,209.28 y se recalculan indirectos, financiamiento, utilidad e IVA. Ese comportamiento se probó automáticamente. La misma receta agregada solo es transferible a un alcance equivalente; cambiar tamaño, perfil o sistema requiere nueva receta.

La equivalencia del total no autoriza reutilizar costos de julio como precios vigentes. Para una cotización nueva, actualizar recursos o solicitar el costo del conjunto comparable, conservar la fecha y recalcular sin modificar las fórmulas aprobadas.

<br>

# 4 Política empresarial de recargo de 40 por ciento

## Definiciones que debe mostrar FORGARYON

CD es costo directo de producir o adquirir el alcance. I son indirectos atribuibles no duplicados; F financiamiento; K reserva explícita. C=CD+I+F+K es costo completo presupuestado antes de utilidad, sin IVA recuperable. El sistema lo identifica como production_cost y muestra cada componente para distinguir gasto de producción y cargos del proyecto.

U=0.40×C; V=C+U=1.40×C. Recargo U/C=40%; margen U/V=28.5714%. Precio al público con impuestos=V+IVA aplicable. El IVA cobrado no es utilidad. Este margen es comercial presupuestado antes de comisión y tributación sobre resultados, no una promesa de utilidad neta contable.

## Mismo alcance histórico bajo la nueva política

| Componente | Importe MXN |
|---|---|
| Costo directo | 122,150.42 |
| Indirectos conservados del caso | 3,378.90 |
| Financiamiento conservado del caso | 1,028.26 |
| Costo completo de base | 126,557.58 |
| Utilidad por recargo 40 por ciento | 50,623.03 |
| Precio público sin IVA | 177,180.61 |
| IVA en el escenario 16 por ciento | 28,348.90 |
| Precio público con IVA | 205,529.51 |
| Margen sobre venta neta | 28.5714% |

Este escenario mantiene los costos históricos y las bases de indirectos del caso para aislar el cambio de política. No es una nueva cotización vigente y su diferencia frente al precio histórico no es error de calibración. Se asume comisión cero porque el usuario no ha fijado una comisión para proyectos nuevos; la comisión histórica se mantiene únicamente en el modo de reproducción.

## Comisiones y protección de utilidad

Si se paga comisión interna c sobre la utilidad y se conserva U=0.40C, utilidad retenida=0.40C(1−c). Si se desea retener 40% después de esa comisión, activar protect_company_markup_after_commission y usar U=0.40C/(1−c). Con comisión 4%, el recargo bruto necesario sería 41.6667%. La opción queda desactivada por defecto; no alterar el precio silenciosamente.

<br>

# 5 Reglas normativas para el agente y datos del modelo

## Política y compatibilidad

En nuevas entradas schema_version=2.1.0, el modo empresarial exige profit_mode=markup y profit_rate=0.40. Un valor distinto bloquea el cálculo salvo excepción comercial explícita y documentada en commercial_policy_override. El agente no inventa esa excepción. Las entradas antiguas 2.0 conservan compatibilidad para reproducir pruebas; al crear una cotización nueva deben migrarse a 2.1 y usar la política actual.

Una tarifa ya expresada como precio de venta no se multiplica otra vez por 1.40. Si se desconoce su costo de producción, declarar costo no disponible o pedir la receta; no dividir entre 1.40 salvo que conste que esa tarifa fue formada exactamente con la misma base y política. Diferenciar precio histórico, costo ejecutado, costo presupuestado y precio público.

## Campos añadidos

| Campo | Función |
|---|---|
| commercial_model | standard_company o historical_additive. |
| indirect_eligible | Indica si el directo del renglón integra base de indirectos. |
| finance_eligible | Base de financiamiento porcentual en reproducción. |
| profit_eligible | Base de utilidad histórica; la política nueva usa C completo. |
| commission_basis | profit_internal o venta con cobertura explícita del cargo. |
| purpose | Distingue reproducción histórica de escenario o nueva cotización. |
| production_cost | Costo completo antes de utilidad. |
| gross_profit y profit_after_commission | Separa utilidad comercial y retenida. |
| markup_on_production_cost y margin_on_sale_net | Muestra ambos porcentajes con denominadores distintos. |

## Instrucción para próximas ejecuciones

Aplica FORGARYON OS 2.1.0. Para proyectos nuevos usa recargo del 40% sobre costo completo y muestra CD, indirectos, financiamiento, reserva, costo completo, utilidad, comisión, precio neto, IVA y precio público. No confundas recargo con margen. No apliques cargos sobre precios de venta ya formados. Actualiza insumos comparables y registra sus fuentes. Si reproduces un histórico, conserva sus reglas bajo modo separado y mide error por partida y total sin cambiar precios para alcanzar el objetivo. Declara qué costos provienen de recetas y cuáles son importes globales heredados.

<br>

# 6 Verificación y alcance de la validación

## Pruebas ejecutadas

Pasaron 58 pruebas automatizadas: las 46 del núcleo v2 y 12 nuevas de reproducción, bases comerciales, recargo del 40%, diferencia con margen, comisión interna, protección opcional de utilidad, cantidad paramétrica, tolerancia por renglón y bloqueo de emisión histórica. El paquete conserva test_calibration.py y las entradas y resultados calculados para repetirlas.

## Qué demuestra el 0 por ciento

Demuestra que el motor ajustado reproduce el documento comercial elegido con costos directos conocidos, cantidades fijadas y reglas identificadas. La comprobación de los seis renglones no usados para ajustar indirectos es una prueba dentro del proyecto. No hay proyectos independientes de validación ni costos ejecutados conciliados. No se ha estimado productividad real, consumo de materiales o variabilidad mediante esta reproducción.

## Cómo validar la meta predictiva

Separar familias y proyectos por fecha; reservar cotizaciones o costos ejecutados que no intervengan en el ajuste. Para evaluar producción, comparar estimación de costo con costo real bajo alcance conciliado. Para evaluar venta, comparar políticas y bases equivalentes; no penalizar el cambio autorizado de recargo como error. Reportar n independiente, sesgo, error absoluto por partida, error total y proporción dentro del 5%, con incertidumbre de la muestra.

Si una partida supera 5%, identificar si la causa está en cantidad, receta, precio, rendimiento o base comercial. Ajustar el parámetro causal con evidencia y volver a probar sin reutilizar el caso como validación independiente. No permitir que errores positivos y negativos grandes se compensen en el total. Ampliar evidencia antes de afirmar un límite universal de error.

## Archivos y precedencia

El paquete v2.1 incluye motor actualizado, commercial.py, política empresarial, proyectos y resultados históricos y de 40%, reporte y CSV, pruebas, catálogo previo y manuales anteriores. Este documento y company_policy.json gobiernan la política comercial actual; el manual v2.0 conserva arquitectura y el v1.2 metodología. Los resultados de ejemplo v2.0 se conservan solo como antecedente identificado.

No se modificó la cotización de Drive ni se enviaron propuestas al cliente. Estado de esta versión: reproducción comercial aprobada para un caso; precisión predictiva para proyectos nuevos no validada. Fecha de corte 28 de octubre de 2026.
