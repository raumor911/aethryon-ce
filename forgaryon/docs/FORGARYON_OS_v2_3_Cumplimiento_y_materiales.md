---
tipo: anexo
estado: sin-clasificar
version: 
fecha_corte: 
fecha_importacion: 2026-11-11
fuente_url: 
procedencia: iCloud
origen_docx: "FORGARYON_OS_v2_3_Cumplimiento_y_materiales.docx"
sha256_docx: 1a80a2c98e14be7db6c469ab118abb09bebd3d3339332448075fa7891b7ede6b
conversion: automatica (docx_a_md.py); revisar tablas y fórmulas contra el .docx
relacionado: []
tags: [conversion/docx]
---

> **Conversión automática** de `FORGARYON_OS_v2_3_Cumplimiento_y_materiales.docx`. El `.docx` es el original y no se modificó. Imágenes extraídas: 0. Formas o iconos omitidos: 0.

# FORGARYON OS motor de cumplimiento y selección de materiales

Creativos Espacios<br>Versión 2.3.0 · 28 de octubre de 2026<br>Módulo M02C para presupuestos paramétricos

## Decisión de diseño

La selección de materiales parte del uso, las operaciones, los riesgos y el lugar de instalación. FORGARYON identifica disposiciones candidatas, traduce cada requisito aplicable a una comprobación y elimina las alternativas que no cubren una propiedad obligatoria. Entre las alternativas elegibles compara el costo instalado y el mantenimiento durante un horizonte declarado. Solo entonces calcula la partida y el precio de venta.

El resultado es una revisión trazable para preparar presupuesto y cotización. No es una licencia, dictamen de cumplimiento, firma de proyecto ni sustituto de ingeniería, protección civil o verificación de la autoridad. Una ausencia de evidencia queda pendiente; un incumplimiento confirmado bloquea la opción. El 40% de recargo sobre el costo completo permanece después de resolver el alcance técnico.

## Qué se incorpora a FORGARYON

| Módulo | Entrada | Salida y decisión |
|---|---|---|
| M02C | Uso, procesos, riesgos, jurisdicción, disposición y ficha de material | Matriz de aplicabilidad, requisitos comprobables, opciones elegibles y pendientes. |
| M03 a M05 | Material seleccionado y vinculado a receta | Cantidad, insumos, rendimiento y costo directo de la solución apta. |
| M07 | Alternativas técnicamente elegibles y presupuesto del cliente | Costo y brecha de cada alternativa; nunca optimizar con opciones descartadas. |
| M08 | Revisión técnica y comercial | E3 si falta evidencia; E5 solo con requisitos revisados y controles anteriores satisfechos. |

M02C se inserta después de interpretación y diseño y antes de cantidades, búsqueda de precios y recetas. Mantiene los identificadores M00 a M09 y agrega una dependencia explícita; los históricos v2.0 a v2.2 permanecen reproducibles sin atribuirles una validación normativa retrospectiva.

<br>

# 1 Contrato de aplicabilidad

## Ficha mínima del caso

Capturar uso principal y usos secundarios, proceso real, presencia de alimentos sin envasar, contacto con agua o alimentos, operación por jornada, equipos y cargas conectadas, calor o gas, ocupación, accesos, municipio y estado, condición del contenedor, recortes y entorno de instalación. Separar equipo que se cotiza del equipo excluido cuyo consumo y espacio aún condicionan la obra.

El agente debe declarar si completó el inventario de procesos y riesgos. Si no conoce el municipio o no ha revisado las disposiciones locales, no declara cumplimiento final. Las reglas nacionales se consultan por versión y fecha; el reglamento municipal, uso de suelo, licencia, protección civil y criterios estructurales se revisan para el sitio. Una referencia en un catálogo no prueba que un producto específico cumpla.

## Matriz inicial para una cafetería en México

| Referencia | Disparador del caso | Comprobación que abre |
|---|---|---|
| NOM 251 SSA1 2009 | Preparación o servicio de alimentos y bebidas | Superficies limpiables, áreas sin grietas, lavado e higiene y prevención de plagas según proceso. |
| NOM 127 SSA1 2021 | Agua para bebida o contacto con alimentos | Calidad y evidencia del agua; interfaz de suministro y responsable de operación. |
| NOM 001 SEDE 2012 | Nueva instalación o modificación eléctrica | Cuadro de cargas, proyecto y pruebas de la instalación según alcance. |
| NOM 002 STPS 2010 | Centro de trabajo | Clasificación de riesgo de incendio y medidas correspondientes. |
| Normativa local | Ubicación concreta y obra en contenedor | Permisos, protección civil, estructura, accesibilidad y demás exigencias que correspondan. |

La matriz es un punto de partida, no una lista cerrada. El agente registra para cada regla: fuente oficial, fecha de revisión, sección aplicable, motivo de aplicabilidad o no aplicabilidad, comprobación, evidencia, responsable y estado. Una norma en proyecto o programa de modificación no sustituye por sí sola a la vigente; debe verificarse su entrada en vigor. El registro oficial consultado el 28 de octubre de 2026 indicaba NOM 001 SEDE 2012 como vigente.

<br>

# 2 Criterios para elegir materiales

## Primero restricciones obligatorias

Por zona se especifican propiedades observables: aptitud de la superficie para contacto con alimentos cuando exista, posibilidad de lavado y desinfección, resistencia a humedad y corrosión según exposición, seguridad al fuego o desempeño estructural cuando aplique, compatibilidad eléctrica, durabilidad prevista y capacidad de limpieza de juntas y encuentros. Cada atributo debe tener ficha, ensayo, certificación o revisión técnica pertinente. “Se ve higiénico” y “parece acero” no son evidencias.

Para barra de preparación o lavado, el acero inoxidable puede ser una solución conveniente por limpieza y servicio, pero la NOM 251 exige propiedades y prácticas verificables, no impone acero inoxidable a toda barra. El grado, espesor, acabado, soldadura, sustrato y detalles se seleccionan según exposición, desinfectantes, contacto y mantenimiento. La herrería pintada puede servir en soporte o cerramiento no expuesto al alimento si su sistema constructivo cumple los requisitos de esa zona.

## Después comparación entre elegibles

Definir horizonte T y condiciones iguales para las opciones. Para la comparación económica simple implementada: CVC_i = Cinst_i + T × MantAnual_i, siempre que la vida documentada de la opción sea al menos T. Cinst incluye material, fabricación, instalación y flete en la misma base fiscal. Si se prevén reposiciones o costos relevantes de operación, deben modelarse y aprobarse en una versión ampliada antes de usar CVC para elegir. El módulo no incorpora descuento financiero ni valor residual en esta versión.

Apto_i = 1 solo si todas las propiedades obligatorias se acreditan. Si alguna es falsa, opción descartada; si alguna es desconocida, opción pendiente. La recomendación económica es el menor CVC entre las opciones aptas, con evidencia comparable. Una opción más costosa puede seleccionarse por desempeño o preferencia del cliente si se registra la razón. No se atribuye a esta comparación el valor de una optimización global.

| Resultado de opción | Tratamiento |
|---|---|
| Elegible | Todas las propiedades verificadas, precio vinculado a receta y horizonte comparable. |
| Pendiente | Falta ficha, aprobación técnica, dato de mantenimiento, vida útil o vínculo al costo. |
| Descartada | Existe una propiedad obligatoria que la opción no satisface. |
| Selección distinta de menor CVC | Registrar razón técnica o decisión expresa del cliente; conservar comparación. |

<br>

# 3 Flujo de estados y aplicación a la cafetería

## Condiciones de avance

PASS significa que la matriz y los materiales declarados cuentan con evidencia y revisión registradas. REVIEW permite producir un presupuesto preliminar E3 con pendientes visibles. BLOCKED significa que se seleccionó un material descartado o falló un requisito obligatorio declarado; el motor no publica un total completo para esa opción. E5 exige PASS de M02C, además de diseño, precios, presupuesto final y aprobaciones anteriores.

PASS es una conclusión del registro proporcionado al motor; el código comprueba estructura, estados, referencias y vínculos de costo, pero no autentica fichas, identidad del revisor, permisos ni vigencia jurídica en tiempo real. El agente debe leer las fuentes y un responsable competente debe comprobar los puntos técnicos. Por ello la salida nunca se denomina “certificado de cumplimiento”.

## Caso de referencia 20 ft sin terraza

Uso: cafetería profesional durante 8 horas; sin minisplit; equipo operativo fuera del precio de obra pero dentro del levantamiento de carga y espacio. Se mantienen superficies de acero inoxidable para lavado, café, fríos, pan y entrega o cobro según el alcance solicitado, con herrería sencilla para bases y soportes. No se propone eliminarlas por costo sin evaluar función, higiene y aceptación del cliente.

Ruta técnica: 1 zonificar manipulación y entrega de alimentos; 2 identificar contacto directo, humedad y frecuencia de limpieza; 3 separar tarja de lavado, barras de trabajo, exhibición y soporte; 4 verificar agua, drenaje, ventilación y cuadro de cargas; 5 clasificar cortes y refuerzos con criterio estructural; 6 comparar fichas de inoxidable, sustratos y acabados aplicables a cada zona; 7 incluir las partidas de seguridad, permisos y pruebas que correspondan; 8 recalcular el presupuesto completo.

El expediente actual no aporta municipio, proyecto eléctrico firmado, fichas de producto ni dictámenes locales para cerrar M02C. El ejemplo del paquete conserva por eso estado REVIEW de forma deliberada. Los costos históricos utilizados en el ejemplo de software no representan una cotización nueva de la cafetería de 20 ft.

<br>

# 4 Operación del agente y fuentes

## Preguntas de mayor valor

Solicitar en una ronda el municipio y sitio, el menú y procesos reales, lista de equipos con placa eléctrica y simultaneidad, contacto directo de cada superficie con alimento, agua y drenaje disponibles, y alcance de recortes. El agente puede adelantar la matriz y un presupuesto preliminar con ND para lo desconocido. No convertir un supuesto en cumplimiento confirmado.

## Salida obligatoria por alternativa

Uso y zona; requisito con fuente y sección; evidencia del producto; decisión apta, pendiente o descartada; material recomendado y justificación; cantidad y receta vinculada; costo instalado y CVC cuando sea comparable; partidas de obra e instalaciones exigidas; presupuesto y brecha; responsable y pendientes. La opción más barata no entra al comparativo comercial si falla una exigencia obligatoria.

## Instrucción reutilizable para GPT

Aplica FORGARYON OS 2.3.0. Antes de elegir materiales o buscar el menor precio, describe el uso, proceso, riesgos y jurisdicción. Construye una matriz de disposiciones candidatas y verifica en fuentes oficiales su vigencia, aplicabilidad y secciones concretas. Convierte cada requisito aplicable en una comprobación con evidencia. Descarta materiales que fallen propiedades obligatorias; deja pendientes los que carezcan de prueba. Compara costo instalado y mantenimiento solo entre opciones aptas, vincula cada selección a una receta y recalcula la cotización con el 40% de recargo. Muestra precio completo, brecha presupuestal y alternativas sin quitar seguridad, higiene o estructura. Declara revisión provisional o bloqueo cuando falten datos; no llames dictamen a la salida del agente.

## Fuentes oficiales consultadas el 28 de octubre de 2026

NOM 251 SSA1 2009 Diario Oficial  https://dof.gob.mx/normasOficiales/3980/salud/salud.htm

NOM 127 SSA1 2021 Diario Oficial  https://www.dof.gob.mx/nota_detalle.php?codigo=5650705&fecha=02/05/2022

NOM 001 SEDE 2012 registro oficial  https://platiica.economia.gob.mx/normalizacion/NOM-001-SEDE-2012/

NOM 002 STPS 2010 Diario Oficial  https://dof.gob.mx/normasOficiales/4228/stps/stps.htm

Jerarquía de versión: v2.3 gobierna M02C; v2.2 conserva bandas y alternativas; v2.1 gobierna recargo de 40% y reproducción histórica; v2.0 conserva arquitectura. El paquete incorpora reglas, motor, pruebas y ejemplo. La meta de error predictivo de 5% permanece sin validación en proyectos nuevos.
