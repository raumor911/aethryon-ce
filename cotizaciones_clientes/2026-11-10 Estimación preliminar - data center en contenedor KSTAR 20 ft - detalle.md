---
tipo: expediente
estado: borrador
version: 0.1.0
fecha_corte: 2026-11-10
fuente_url: https://www.kstar.com/solution/detail/data-center-container.html
procedencia: web
ambito: RAUVIA/cliente:Creativos Espacios
ruta: Build (supuesto)
estado_compuertas: pendiente (capacidad, UPS, baterías, equivalencias y precios)
relacionado: ["[[2026-11-10 Presupuesto preliminar - contenedor 20 pies con acabado alto]]", "[[FORGARYON — Reglas vigentes]]", "[[FORGARYON — Carga y estado]]"]
tags: [expedientes/presupuesto, forgaryon/calculo, ambito/cliente-ce]
---

# Estimación preliminar: data center en contenedor (referencia KSTAR), detalle

> **Esencial:** el alcance pedido solo cubre parte de la ficha KSTAR. Con lo que sí tiene precio, el total parcial es **$297,394.76 MXN con IVA** (contenedor, maniobra, corte y racks). Faltan baterías de respaldo, UPS y monitoreo, que no tienen precio confiable. FORGARYON valida la parte de racks (estado E3) y bloquea el resto por equivalencia no aprobada.

## 1. Alcance

### 1.1 Lo que pidió Raúl
- **Incluido:** racks de servidores, baterías de respaldo, contenedor, racks para instalar los equipos.
- **Excluido:** servidores, sistema de extinción de incendios, sistema de distribución de energía, sistema de aire acondicionado.

### 1.2 Lo que dice la ficha KSTAR y cómo queda
| Elemento de la ficha | Tratamiento | Motivo |
|---|---|---|
| Contenedor 20 o 40 ft | Incluido (20 ft) | Opción 20 ft asumida; la ficha no da dimensiones |
| Racks | Incluido, 6 unidades 42U (supuesto) | Pedido de Raúl; cantidad supuesta |
| UPS | **Pendiente** | No fue excluido, pero es necesario para las baterías; no hay precio para 25 kVA |
| Baterías y autonomía | **Incluido en alcance, sin precio** | Pedido de Raúl; no hay tipo, capacidad ni autonomía definidos |
| Distribución eléctrica | Excluido | Pedido de Raúl |
| Enfriamiento (contención de pasillos e in-row) | Excluido | Pertenece al sistema de aire acondicionado |
| Protección contra incendios | Excluido | Pedido de Raúl |
| Monitoreo y alarmas (audiovisuales, SMS, correo) | **Pendiente** | No fue excluido; no hay precio |
| Grado IP55 y envolvente cerrada | **Pendiente** | Afecta el costo del contenedor; no se cotizó |
| Certificaciones | **Pendiente** | No se publican |
| Servidores | Excluido | Pedido de Raúl |
| Transporte, grúa, base, acometida, permisos, pruebas en sitio | Fuera de la ficha | Necesario para llave en mano; no cotizado |

### 1.3 Supuestos
- Contenedor de 20 ft usado, con interior de referencia de 5.90 × 2.35 × 2.35 m.
- 6 racks de 42U, sin capacidad de carga definida.
- Carga IT, kW y autonomía de baterías: no definidos. No se usa ninguna cifra de carga en el cálculo.
- Corte de 6 ML para puerta y paso de cableado (perímetro supuesto).
- Tipo de cambio 19.20 MXN/USD (dato de trabajo de la bóveda).

## 2. Precios usados

| ID | Concepto | Precio sin IVA | Fuente | Fecha | Equivalencia |
|---|---|---:|---|---|---|
| P-CONT | Contenedor usado 20' DC (CE-0157, USD 2,200 × 19.20) | 42,240.00 | Catálogo CE (histórico 2023) | 2023-02-21 | Equivalente (asignada) |
| P-MAN | Maniobra de carga a camión (CE-0141) | 1,600.00 | Catálogo CE | 2023-02-21 | Equivalente (asignada) |
| P-CORTE | Corte de lámina de contenedor (CE-0001) | 258.67 / ML | Catálogo CE | 2023-02-21 | Equivalente (asignada) |
| P-RACK | Gabinete Intellinet 42U 600 × 800 mm, puerta de cristal, 1500 kg | 21,502.10 | [Digitalife](https://www.digitalife.com.mx/productos/713184/gabinete-para-servidor-intellinet-19-pulgadas-42u-600-x-800mm-hasta-1500kg) | 2026-11-10 | Exacta (especificación definida) |

Precios de referencia no usados en el total:
- Rack SBE Tech 42U 600 kg: 19,629 sin IVA en [Cyberpuerta](https://www.cyberpuerta.mx/Computo-Hardware/Servidores/Accesorios-para-Servidores/Racks-y-Gabinetes/SBE-Tech-Gabinete-para-Servidor-19-42U-Hasta-600kg-Negro-2.html), más envío de 3,361. Capacidad menor; no cumple la especificación de 1500 kg.
- UPS en línea de 10 kVA: entre 42,358 (sin baterías, [EPCOM/Rimeit](https://rimeit.mx/productos/ups-online-de-doble-conversion-10-kva-10-kw-salida-fase-dividida-220v-o-2-x-120v-paralelismo-hasta-4-unidades-pantalla-lcd-tactil-7-onda-senoidal-pura)) y 90,448 (con IVA, [Evans](https://evans.com.mx/ups-on-line-10-kva-upsev10kva.html)). No hay precio para 25 kVA ni para baterías.
- Contenedor de 20 pies con UPS y AC en fila listado en USD 19,000 para 24 kW ([Precision AC Units](https://spanish.precisionacunits.com/sale-13901447-20-foot-6-racks-portable-modular-data-center-with-inrow-air-conditioner-for-efficient-cooling.html) como referencia de catálogo). No incluye la especificación de la ficha KSTAR y tiene AC, por lo que no es comparable.
- Referencia de consultoría: 6,500 a 11,000 USD por kW de TI para DC modular Tier III, con generador, MEP y CDU ([Noxtel](https://noxtel.mx/es/cuanto-cuesta-un-data-center-modular-prefabricado-en-mexico-2026/)). Alcance mucho mayor; no se usa.

## 3. Cálculo (método FORGARYON, commercial 2.3.0)

Reglas aplicadas (de [[FORGARYON — Reglas vigentes]]):
- Costo indirecto: 5% sobre costo directo.
- Recargo: 40% sobre costo completo (`U = 0.40 × C`), precio sin IVA `1.40 × C`.
- IVA: 16%.

| Línea | Cantidad | Precio unitario | Directo |
|---|---:|---:|---:|
| L1 Contenedor 20' usado | 1 | 42,240.00 | 42,240.00 |
| L2 Maniobra de carga | 1 | 1,600.00 | 1,600.00 |
| L3 Corte para puerta y cableado | 6 ML | 258.67 | 1,552.02 |
| L4 Racks 42U | 6 | 21,502.10 | 129,012.60 |
| **Costo directo** | | | **174,404.62** |
| Indirectos 5% | | | 8,720.23 |
| **Costo completo C** | | | **183,124.85** |
| Recargo 40% | | | 73,249.94 |
| **Precio sin IVA** | | | **256,374.79** |
| IVA 16% | | | 41,019.97 |
| **Total con IVA (parcial)** | | | **297,394.76** |

### 3.1 Verificación con FORGARYON
- **Solo racks (L4), ejecutado con el motor:** estado E3; directo 129,012.60; indirectos 6,450.63; costo 135,463.23; precio sin IVA 189,648.52; IVA 30,343.76; total 219,992.28. Coincide con el cálculo manual de esa línea.
- **Proyecto completo:** el motor lo bloquea con `equivalence not approved`. Las tres partidas de catálogo CE están marcadas como equivalentes por el asistente, sin aprobación de ingeniería. El motor exige esa aprobación, por lo que la cifra de 297,394.76 se calculó fuera del motor con la misma fórmula.
- **Compliance (M02C):** estado REVIEW. Faltan municipio, estado, inventario de procesos y peligros, y la revisión de la regla de construcción local.
- Estado de precisión del motor: `UNVALIDATED_FOR_NEW_PROJECTS`. No hay validación predictiva.

### 3.2 Sensibilidades
| Cambio | Efecto en total con IVA | Total resultante |
|---|---:|---:|
| Contenedor a USD 2,800 (CE-0166) | +19,644 | 317,039 |
| Rack más barato (SBE 600 kg, sin envío, no cumple 1500 kg) | −19,164 | 278,231 |
| Agregar 1 UPS 25 kVA | Desconocido | No calculable |
| Agregar baterías | Desconocido | No calculable |

## 4. Lo que no se puede cotizar todavía
- **Baterías de respaldo:** sin tipo, capacidad, autonomía ni precio.
- **UPS:** sin potencia definida ni precio para 25 kVA.
- **Monitoreo y alarmas:** la ficha lo incluye; no hay precio.
- **Grado IP55 y aislamiento del contenedor:** no cotizados.
- **Certificaciones:** no publicadas.
- **Carga IT (kW) y número de racks:** no definidos. Sin ellos no se dimensionan UPS, baterías ni climatización.
- **Transporte, grúa, cimentación, acometida, permisos:** fuera de la ficha; no cotizados.

## 5. Revisión de alcance (reflexión)
La ficha KSTAR se leyó en dos páginas. La de producto no trae dimensiones, kW, tipo de racks ni precios, así que el alcance técnico no se puede cerrar desde la web. Además, el alcance que pidió Raúl deja fuera dos elementos de la ficha (enfriamiento y distribución) y uno que no se excluyó (monitoreo) necesita precio. La ruta de cierre es: definir kW y autonomía, pedir cotización a KSTAR con el alcance excluido, y pedir cotización de UPS y baterías.

## 6. Pendientes
1. Definir carga IT (kW), número de racks, autonomía y tipo de batería.
2. Confirmar si el UPS entra en alcance (no lo excluyó, pero es necesario para las baterías).
3. Confirmar si el monitoreo entra en alcance.
4. Pedir cotización a KSTAR con el alcance excluido.
5. Pedir aprobación de equivalencia de ingeniería para el contenedor, la maniobra y el corte, para que el motor los acepte.
6. Completar datos de municipio y estado para el análisis de cumplimiento.
7. Confirmar el tratamiento del IVA y del envío de racks.

## 7. Archivos de cálculo
- Caso completo: `dc_case/proyecto_dc.json` (scratchpad de la sesión).
- Caso de racks, ejecutado con el motor: `dc_case/resultado_racks.json` (scratchpad).
- Resultado completo bloqueado: `dc_case/resultado_dc_v2.json` (scratchpad).

## 8. Viabilidad para Creativos Espacios (con capacidades documentadas)
Fuente de capacidades: [[Creativos Espacios — Contexto maestro]] (resumen conversado, corte 2026-11-06; no verificado contra operación). No hay evidencia en la bóveda de experiencia en centros de datos, de personal eléctrico certificado ni de integración de UPS y baterías.

| Parte del alcance | Viabilidad para CE | Base en la bóveda | Condición |
|---|---|---|---|
| Suministro del contenedor 20 ft (usado) | Alta | Venta y renta de contenedores 20 y 40 pies | Disponibilidad y precio por verificar |
| Corte, refuerzo y puerta del contenedor | Alta | Fabricación y adaptación de espacios modulares; partidas de catálogo | Precios históricos de 2023 |
| Racks 42U y anclaje | Alta | Fabricación en taller; instalación de mobiliario y equipo | Especificación de rack por confirmar |
| Maniobras y transporte del contenedor | Media | Operación de maniobras de carga | Depende de la ubicación y de equipo de izaje |
| Baterías de respaldo e integración con UPS | Baja sin socio | No hay experiencia documentada | Requiere proveedor especialista |
| Monitoreo y alarmas | Media | No documentado | Requiere proveedor |
| Envolvente IP55 y certificaciones | Baja sin socio | No documentado | Requiere ingeniería y certificación |
| Distribución eléctrica y extinción de incendios | Fuera de alcance | Excluido por Raúl | Lo ejecuta el instalador del cliente |
| Aire acondicionado | Fuera de alcance | Excluido por Raúl | Lo ejecuta un tercero |

**Conclusión preliminar:** el alcance es alcanzable para CE como integrador de contenedor y racks. La parte de energía crítica (baterías, UPS, monitoreo y certificación) requiere socios especialistas, y esa condición debe quedar en la propuesta. Ninguna de estas capacidades se confirmó en operación.
