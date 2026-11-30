---
tipo: flujo
estado: borrador
pausa: detalle de recetas en pausa por decisión de Raúl (2026-11-21); la regla de ruteo de 85 % se retomó el mismo día
version: 0.1.0
fecha_corte: 2026-11-21
fuente_url: 
procedencia: conversación
ambito: RAUVIA/cliente:Creativos Espacios
relacionado: ["[[Creativos Espacios × FORGARYON — cotización de arquitectura]]", "[[CE — Protocolo y registro de predicciones]]", "[[CE_Playbook_presupuestos_parametricos_IA_v1]]", "[[FORGARYON/DRAFT/CE_Recetario_Ingenieria_v0_2_0/README|README del recetario de ingeniería v0.2.0]]", "[[CE_Recetario_FORGARYON_v0_1_1_README]]", "[[Nota de verificación — catálogo CE]]", "[[2026-11-12 Explosión de insumos v2 - Spartan Oficina y archivo 40HC]]", "[[CE-CAF20-001 — Comparación de alcances y margen]]", "[[FORGARYON — Reglas vigentes]]"]
tags: [cliente/ce, forgaryon/flujo, forgaryon/recetas]
---

# CE: preliminares del equipo comercial y proyectos nuevos desde cero

> **En pausa (2026-11-21):** el detalle de recetas, aprobación y entrenamiento de comerciales queda para más tarde, por decisión de Raúl. **Se retomó solo la regla de ruteo por similitud (§0).** Nada de lo demás está en curso.

> **Esencial:** dos rutas. **Ruta A:** el equipo comercial elabora un preliminar con FORGARYON cuando el tipo de proyecto ya tiene receta de fabricación y datos suficientes. **Ruta B:** un proyecto nuevo o sin receta lo trabaja arquitectura desde cero con todo el contexto, ajustando el caso de uso con sus insumos, horas y requerimientos. Esta nota es un **diseño propuesto**, sin probar: hoy **ninguna receta está aprobada para producción**.

## 0. Regla de ruteo por similitud (declarada por Raúl, 2026-11-21)

- **Alcance conocido o similar a proyectos anteriores en 85 % o más → ruta A:** se ofrece el preliminar.
- **Alcance totalmente nuevo, menos de 85 % → ruta B:** arquitectura lo diseña y lo estima.
- **Si nada de lo anterior alcanza** (catálogo de cortes y refuerzos, proyectos anteriores, modelo matemático), Raúl quiere la opción de un **agente de IA de ingeniería** que lo haga paso a paso: estimar, buscar, documentar y producir los documentos que falten.
- Raúl observa que, en la ruta A, la estimación de arquitectura suele ser parecida a la de FORGARYON por la forma de entrenar, de tipo RAG (testimonio).

**Lo que hay que definir para que la regla funcione (propuesto, decide Raúl):**
1. **Qué es «85 % similar».** El umbral de 85 % no está definido todavía como métrica, pero **la bóveda ya trae los ingredientes para definirlo** (ver §0c). Propuesta de definición, para que decida Raúl: **similitud = costo de las partidas del proyecto nuevo que tienen una equivalente en la misma familia comparable, con la misma especificación y el mismo incluye/excluye, dividido entre el costo total del proyecto nuevo.** Se pondera por costo y no por número de partidas, para que lo trivial no infle el porcentaje. No confundir con la banda de preliminar de 0.85B a 1.15B de [[FORGARYON — Reglas vigentes]]: esa banda compara contra el presupuesto del cliente, no mide parecido entre proyectos.
2. **Las modificaciones que no se saben describir cuentan como no coincidentes**, no como cero ni como «igual». Si no se pueden nombrar, bajan la similitud y empujan el caso hacia la ruta B.
3. **Quién calcula la similitud:** el comercial con una lista de control, el motor o arquitectura. Si lo calcula quien cotiza, hay incentivo a sobreestimarla. Convendría que lo revise otra persona al principio.
4. **Qué pasa en el borde** (84 % o 86 %): el umbral es una regla de decisión, no una frontera física. Se propone registrar la similitud con su método y revisar los casos entre 80 % y 90 %.
5. **Probar el umbral:** con el registro de preliminares, comparar el error de los casos por encima y por debajo de 85 % cuando haya costos reales. Hasta entonces el 85 % es una elección razonable, no un resultado.

**Dos cuidados:**
- **Parecido entre arquitectura y FORGARYON no es confirmación independiente.** Si los dos se alimentan de los mismos proyectos anteriores, su parecido puede venir de la misma fuente (principio 11 del schema). No dice cuál se acerca al costo real.
- **Un agente de IA no reemplaza a un ingeniero responsable.** Puede estimar, buscar, documentar y preparar borradores de documentos faltantes, pero un documento técnico que afecte seguridad, estructura o normas necesita revisión y firma de quien tenga la competencia. Los resultados de cumplimiento son una revisión trazable para preparar presupuesto, no un dictamen (regla de FORGARYON).

## 0c. Evidencia que ya existe y sirve de base (revisada 2026-11-21)

Raúl señaló que hay más documentos y evidencia de los que había considerado. Esto es lo que se encontró y lo que sostiene:

| Pieza | Dónde | Qué aporta | Qué no demuestra |
|---|---|---|---|
| **Familia comparable** | [[CE_Playbook_presupuestos_parametricos_IA_v1]] §4: una tarifa por m² solo se transfiere dentro de una familia comparable; la unidad mínima es una especificación identificable; las variantes no se promedian para borrar diferencias de alcance | La regla para decidir qué partida «equivale» a otra, base de la similitud | Un umbral numérico |
| **Registro de conceptos** | Mismo playbook §4: cada concepto con ID, código original, familia, dimensiones, incluye/excluye, receta, base y fuente y vigencia. 169 conceptos CE y 37 APU ([[CE_Recetario_FORGARYON_v0_1_1_README]]) | El inventario sobre el que se calcula la similitud | Que los 169 sean despieces validados: el README dice que no |
| **Catálogo paramétrico** | [[catalogo_ce_reporte]], `catalogo_ce.py` y [[Nota de verificación — catálogo CE]] | Parámetros y precios de partida, incluidos corte, refuerzo y aberturas | Hash vigente: el archivo local y el reporte no coinciden |
| **Fórmulas de aberturas, cortes y refuerzos** | Playbook §3: corte rectangular P = 2 × (w + h), caso A sin refuerzo adicional, caso B con refuerzo por despiece, y el aviso de no sumar dos veces corte, sellado, botaguas o marco | Cómo cuantificar las modificaciones de abertura y refuerzo, las que más cuesta describir | Un umbral de m² para decidir refuerzo: el propio playbook dice que no se fije a partir de precios históricos |
| **Reproducción de un caso histórico** | `FORGARYON_OS_v2_1_Calibracion_y_politica_40` (cafetería de 10 ft del corte de un contenedor de 20 ft): error máximo por renglón de un centavo y total en cero tras el redondeo, con exigencia de ≤ 5 % por renglón y en el total | Que el motor reproduce un caso conocido, con renglones H01 corte, H02 refuerzo y ventanas H06 y H07 | Precisión en proyectos nuevos: el documento lo declara «no validada» |
| **Recargo y bandas** | [[FORGARYON — Reglas vigentes]] y v2.2: recargo de 40 % sobre costo completo; bandas de 0.85B a 1.15B para preliminar | Reglas comerciales ya aprobadas | — |
| **Pruebas automatizadas** | v2.2 declara 74 pruebas aprobadas (corte 2026-10-28) | Señal de solidez del código, según el documento; no las ejecuté | Validez predictiva |
| **Protocolo de calibración** | [[CE — Protocolo y registro de predicciones]] y el playbook §8: al menos 20 casos independientes por familia, calibración y prueba separadas por proyecto | Cómo probar el umbral de 85 % y la meta de 5 % | Resultados: faltan casos con costo real |

**Qué cambia de mi lectura:** el umbral de 85 % sí se puede construir con lo que existe. Lo que sigue en `unknown` no es la posibilidad, sino la **medición**: aplicar la definición a proyectos reales y comprobar con costos reales si por encima de 85 % el error baja. Los documentos mismos separan «reproduce un caso» de «predice proyectos nuevos».

## 0b. Agente de ingeniería (diseño propuesto, sin construir)

| Paso | Qué hace | Salida | Lo que no hace |
|---|---|---|---|
| 1. Estimar | Parte del catálogo, proyectos anteriores y el modelo matemático; calcula con datos conocidos | Preliminar con su estado (E0 a E6) y `ND` donde falte un dato | Convertir un dato desconocido en cero |
| 2. Buscar | Busca precios, rendimientos y especificaciones con fuente y fecha | Tabla de evidencia con grado de confianza | Afirmar sin fuente |
| 3. Documentar | Escribe supuestos, partidas, horas e insumos y las modificaciones con su ficha (antes, después, por qué, qué toca) | Expediente del proyecto | Presentar un supuesto como requisito del cliente |
| 4. Documentos faltantes | Prepara borradores de lo que falte (levantamiento, lista de insumos, memoria de partidas) | Borradores marcados como tales | Firmar, sellar o emitir |
| 5. Entregar a arquitectura | Entrega el paquete y la lista de lo no resuelto | Paquete para revisión | Cerrar el caso por su cuenta |

Cada paso queda en el registro de preliminares. Este agente no existe aún: es una especificación. Habría que probarlo primero con un caso cerrado.

## 1. Lo que Raúl declaró (2026-11-21)
- FORGARYON da muy buenos resultados (testimonio; ver [[CE — Protocolo y registro de predicciones]]).
- Con los comerciales hará falta darle **recetas de fabricación**, para que sepan **cuándo faltan datos**.
- Los proyectos **nuevos y desde cero** los hace arquitectura a partir de todo este contexto, ajustando el caso de uso con sus insumos, horas y requerimientos.

## 2. Dónde estamos (hecho de la bóveda)
- Recetario v0.1.1: 37 análisis de precio unitario, 343 renglones de recursos, 169 conceptos comerciales y 61 alertas. **Recetas aprobadas para producción: 0.** Nueve APU no concilian y hay dos advertencias críticas de procedencia (APU-036 y APU-037). Marcado «DRAFT HISTÓRICO»: no usar directamente como cotización al cliente ([[CE_Recetario_FORGARYON_v0_1_1_README]]).
- El playbook ya define los estados **E0 a E6**, el uso de **ND con motivo** (un dato desconocido no es cero), cinco datos mínimos y una ficha de proyecto ([[CE_Playbook_presupuestos_parametricos_IA_v1]] §1 y §2). Esta nota no los reemplaza: los baja a lenguaje del comercial.
- Hay un método de explosión de insumos aplicado a Spartan que se puede reutilizar para recetas nuevas ([[2026-11-12 Explosión de insumos v2 - Spartan Oficina y archivo 40HC]]).
- `unknown`: qué recetas cubren los tipos de proyecto que más se venden; quién aprueba una receta; cuántas horas de mano de obra por partida están verificadas.

## 3. Ruta A: preliminar del equipo comercial

**Cuándo aplica:** similitud de 85 % o más (§0), el tipo de proyecto tiene una receta de fabricación aprobada y los cinco datos mínimos del playbook están respondidos (uso y operación, ubicación y entrega, contenedor y dimensiones, aberturas y alcance, presupuesto y condiciones).

**Qué entrega al comercial la receta de fabricación (propuesto):** una ficha por tipo de proyecto con
1. los datos que **debe** tener para calcular y los que **cambian** el precio;
2. las partidas, insumos y **horas de mano de obra** que lleva, con su fuente;
3. los datos que **si faltan** impiden dar precio, y los que solo lo vuelven condicionado;
4. lo que no incluye (por ejemplo, terraza excluida: un cero válido y explícito).

**Semáforo de faltantes (traducción de los estados del playbook; propuesto):**

| Semáforo | Estado | Qué puede hacer el comercial |
|---|---|---|
| Rojo | E0 o E1 con datos mínimos faltantes | Pedir los datos. **No** da precio. |
| Amarillo | E2 o E3 con supuestos abiertos | Da un preliminar condicionado, con el subtotal conocido y la lista de faltantes. El total no está determinado. |
| Verde | E3 completo, E4 revisado | Entrega el preliminar con su alcance y supuestos. Emitir como cotización exige E5 (responsable confirma). |

Un preliminar **no es** cotización, ni confirmación, ni autorización.

**Regla del precio:** se muestra siempre el precio calculado completo, aunque exceda el presupuesto del cliente; se presenta la brecha y las alternativas de alcance. No se ajusta el costo para que «quepa» ([[FORGARYON — Reglas vigentes]]).

**Registro:** cada preliminar entra al [[CE — Protocolo y registro de predicciones]] con su conjunto (calibración o validación), su versión de entrada y, cuando exista, su costo real.

## 4. Ruta B: proyecto nuevo o sin receta (arquitectura)

**Cuándo aplica:** similitud menor de 85 % (§0), el tipo de proyecto no tiene receta, el alcance sale de lo habitual o faltan datos que el semáforo marca en rojo y no se pueden conseguir por el cliente.

**Paquete que recibe arquitectura (propuesto):** requerimientos del cliente y uso; ubicación y entrega; presupuesto tope; los precedentes de CE similares (por ejemplo, [[CE-CAF20-001 — Comparación de alcances y margen]]); y las recetas más cercanas como punto de partida.

**Qué hace arquitectura:** ajusta el caso de uso a sus **insumos, horas y requerimientos**; propone partidas y rendimientos con su fuente; declara supuestos y `unknown`. **No** copia una receta aprobada de otro tipo sin decirlo.

**Qué sale:** una receta **candidata**, no aprobada, que se usa solo para ese proyecto; el preliminar con su estado; y la lista de datos que faltarían para volverla receta del equipo comercial.

**Cómo una receta candidata se vuelve receta del comercial (propuesto):** (1) un segundo proyecto del mismo tipo la usa sin cambios mayores; (2) su aritmética concilia; (3) un responsable la aprueba; (4) se registra con versión. Aprobarla es decisión de Raúl con arquitectura; no se modifica ninguna fórmula de FORGARYON por este camino.

## 5. Qué hace falta (por orden)
1. **Elegir los tipos de proyecto** para las primeras recetas de comerciales. Candidatos que ya están en la bóveda: cafetería modular 20 ft, kiosco de café, oficina y archivo 40 ft HC, sanitarios 20 ft. Decide Raúl.
2. **Ficha de receta** por tipo (§3). Arquitectura las llena con Omar Pedraza y el factor humano.
3. **Quién aprueba** una receta y con qué criterio (`unknown`).
4. **Conciliar las alertas del recetario** antes de usar una receta existente (nueve APU y dos advertencias críticas).
5. **Medir** el tiempo de elaboración de cada preliminar y quién lo hizo, para volver evidencia la eficiencia.
6. Los costos reales y los desgloses por partida de cotizaciones que Raúl ya pidió a la ingesta.

## 6. Qué no se ha hecho
- No se ejecutó FORGARYON ni se probó este flujo con un comercial.
- No se aprobó ninguna receta. No se revisó ningún desglose de Omar.
- No se cambió ninguna fórmula. Autorrevisión.

Volver a [[Creativos Espacios × FORGARYON — cotización de arquitectura]].
