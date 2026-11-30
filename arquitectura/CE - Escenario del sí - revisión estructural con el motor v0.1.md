---
tipo: flujo
estado: borrador
version: 0.1.0
fecha_corte: 2026-11-21
fuente_url: 
procedencia: conversación
ambito: RAUVIA/cliente:Creativos Espacios
relacionado: ["[[CE - Rol de ingeniero civil estructural (IA) v0.1]]", "[[CE - Revisión estructural preliminar de contenedores - método y fuentes v0.1]]", "[[CE - Preliminares comerciales y proyectos nuevos desde cero v0.1]]", "[[Creativos Espacios × FORGARYON — cotización de arquitectura]]", "[[FORGARYON — Carga y estado]]"]
tags: [cliente/ce, forgaryon/estructura, flujo]
---

# CE: el escenario del sí, revisión estructural con el motor

> **Esencial:** la revisión estructural preliminar de un contenedor con aberturas **es posible y queda diseñada de punta a punta**: quién aporta qué, con qué entrada, qué calcula el motor, qué compuertas pasa, qué sale y en qué condiciones es válido. Lo que hoy existe es poco y está dicho abajo con exactitud. Diseño propuesto, sin aplicar a ningún proyecto. Autorrevisión.

## 1. Qué existe hoy (hechos verificados el 2026-11-21)
- **Motor FORGARYON 2.3.1 / núcleo 2.3.0:** al ejecutar `doctor` sobre el paquete `FORGARYON_Claude_v2_3_1_Python.zip` (extraído fuera de la bóveda) devolvió `PASS`, 54 archivos, sin diferencias de integridad.
- **Lo que el motor NO tiene:** su módulo de utilidades declara «No engineering sizing» y M02C es un tamiz de requisitos, no un cálculo estructural. **Hay un hueco real: no existe cálculo de dintel, montante ni refuerzo.** El «cómo sí» es construirlo en el mismo estilo del motor (determinista, sin dependencias, con `null` y razón cuando falta un dato).
- **Recetas APU-001 (corte) y APU-002 (refuerzo PTR 3×2 cal. 14):** existen como pilotos E3; el propio recetario dice que el refuerzo «exige revisión estructural» y que las compuertas G2_DESIGN, G6_QC y G7_COMPLIANCE están `PENDING`. La revisión estructural es justo lo que destraba G2.
- **Prototipo construido hoy** (`estructural.py`, en el directorio temporal de la sesión, no instalado): propiedades de sección de PTR, momento, cortante y flecha de un dintel simplemente apoyado, con relaciones demanda/capacidad. **No lleva constantes de norma:** Fy, phi, límite de flecha, espesor y cargas se declaran en la entrada; lo faltante da `pending`, no un valor inventado. Cuatro pruebas pasaron (propiedades contra integración independiente, flecha contra fórmula de libro, faltantes, caso que falla). Un ejemplo (PTR 3×2 cal. 14, claro de 1.2 m, 2 N/mm, Fy 250 MPa declarado) dio demanda/capacidad de 0.16 en flexión, 0.03 en cortante y 0.14 en flecha: **es un ejemplo de verificación del código, no un diseño**.

## 2. El escenario, paso a paso
| # | Paso | Quién | Entrada | Salida | Compuerta |
|---|---|---|---|---|---|
| 1 | Ficha del contenedor | Comercial / Raúl | Tipo (20 ft, 40 ft HC), nuevo o usado, placa, fotos, espesores medidos, corrosión | `contenedor.json` con estado `observed` o `unknown` por campo | Sin ficha → se queda en `pending` |
| 2 | Definición de la modificación | Comercial | Lista de aberturas (ancho, alto, posición, cara), cortes, instalaciones que perforan | `modificaciones.json` | Si no se puede describir → ruta B (ver [[CE - Preliminares comerciales y proyectos nuevos desde cero v0.1]]) |
| 3 | Familia comparable | Motor + rol | Modificaciones contra familias ya revisadas en el catálogo | `coincide` / `fuera de familia` por partida y % de similitud | Dentro de familia revisada → preliminar con su condición de validez |
| 4 | Cargas y sitio | Raúl / cliente | Uso, equipo, plataforma en techo, ubicación, suelo, apoyo | `cargas.json` con fuente de cada valor | Valores de norma: tomados del texto vigente leído, citados con sección; si no se leyó, `unknown` |
| 5 | Cálculo | Rol de ingeniero civil + módulo `estructural` | Pasos 1, 2 y 4 | Demanda/capacidad por verificación, partidas de refuerzo, lista de no verificado | `G2_DESIGN`: `pass`, `fail` o `pending` con razón |
| 6 | Partidas al motor | Rol → FORGARYON | Perfil, longitud, soldadura, corte (APU-001/002) con la geometría resultante | Entrada nativa 2.3.0 → precio completo (recargo 40 % sobre costo completo) | Estado E3 mientras haya compuertas pendientes |
| 7 | Entrega | Rol | Resultados | Memoria de cálculo borrador + preliminar de precio, con etiqueta fija | «Revisión preliminar de apoyo, no firmada, autorrevisión de IA» |
| 8 | Firma de familia | Ingeniero con cédula | Memoria de las familias más usadas | Familia revisada con condiciones de validez | Solo así una familia pasa de preliminar a validada |
| 9 | Aprendizaje | Raúl + rol | Costo y diseño reales | Comparación y ajuste con el protocolo de calibración | Calibración y validación en casos separados |

## 3. Qué falta construir en el módulo (con orden)
1. **Instalación:** decidir dónde vive el módulo (propuesta: junto a `math_tools.py` en la copia del motor, con su prueba y entrada en `claude_tools.json`). Requiere tu aprobación, porque implica una carpeta o archivo de código nuevo.
2. **Verificaciones:** pandeo local de paredes del PTR, pandeo lateral-torsional, soldadura de filete, aplastamiento en apoyos. Todas con fórmulas de libro y las constantes tomadas del texto vigente de la norma, citadas con sección.
3. **Montantes y marco de abertura:** carga que pasa de la pared cortada al marco y a los postes de esquina; verificación de postes a compresión.
4. **Rigidez lateral con abertura:** aquí no hay fórmula cerrada confiable. Se define como **módulo de calibración**: un modelo reducido (marcos y paneles) contrastado con los resultados publicados de contenedores con aberturas y con un caso diseñado por Omar. Mientras no exista, la rigidez lateral se marca `pending`, no se supone.
5. **Contrato de entrada** (`project.schema.json` del motor es el modelo): campos obligatorios y estados `observed`, `estimated`, `unknown`, `disputed`.

## 4. Condiciones de validez de cualquier resultado
- Contenedor dentro de la ficha (tipo, espesores, estado) y aberturas dentro de los rangos de la familia.
- Cargas y factores de norma con fuente leída y vigente al día del cálculo.
- Revisión de un ingeniero con cédula para cualquier obra donde el reglamento la exija (jurisdicción y tipo de obra: `unknown` hasta confirmar).
- Si algo de lo anterior falta, el resultado es `pending` y dice qué falta.

## 5. Riesgos y cómo fallaría (pre-mortem)
- **Constantes mal tomadas** de la norma por haberla leído en fragmento. Mitigación: nada de constantes en el código; todas entran como dato con sección citada; el segundo calculista (un ingeniero) las contrasta en el caso piloto.
- **Contenedor usado** con corrosión no medida. Mitigación: espesor medido como dato obligatorio; sin él, `pending`.
- **Coincidencia entre mi cálculo y el de arquitectura tomada por validación.** No lo es: leen las mismas fuentes (principio 11). Validación = comparación con un diseño firmado y con costo real.
- **Cambio de familia sin avisar.** Mitigación: la similitud se calcula con la definición de [[CE - Preliminares comerciales y proyectos nuevos desde cero v0.1]] §0c.

## 6. Lo que necesito de ti para avanzar
1. Aprobación de dónde instalar el módulo (propuesta arriba).
2. Un caso piloto con respuesta conocida: planos o memoria de refuerzo de un proyecto de Omar Pedraza (aunque sea de una sola abertura).
3. Las normas vigentes en texto completo, o el permiso para buscarlas y citarlas por sección.

## 7. Qué no se ha hecho
- El módulo no está instalado en el motor ni en la bóveda; existe solo en el directorio temporal de esta sesión.
- Ningún proyecto de CE se ha calculado con él.
- Las normas no se han leído completas; el marco legal de responsables no se verificó.
- Autorrevisión.

Volver a [[CE - Rol de ingeniero civil estructural (IA) v0.1]].
