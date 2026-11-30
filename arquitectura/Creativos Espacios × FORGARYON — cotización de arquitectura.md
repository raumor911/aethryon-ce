---
tipo: indice
estado: borrador
version: 0.1.0
fecha_corte: 2026-11-21
fuente_url: 
procedencia: conversación
ambito: RAUVIA/cliente:Creativos Espacios
relacionado: ["[[Mapa de ámbito — Creativos Espacios]]", "[[Mapa de ámbito — FORGARYON]]", "[[Interacción — AETHRYON y FORGARYON (AF-INTEROP)]]", "[[Interacción — Calibración ATSA]]", "[[FORGARYON — Reglas vigentes]]", "[[FORGARYON — Carga y estado]]", "[[Cliente — Creativos Espacios]]", "[[index]]"]
tags: [cliente/ce, forgaryon/cotizacion, mapa/puente]
---

# Creativos Espacios × FORGARYON: cómo se cotiza la arquitectura de CE

> **Esencial:** esta nota **une dos mapas**: el de [[Mapa de ámbito — Creativos Espacios]] (los proyectos y sus cotizaciones) y el de [[Mapa de ámbito — FORGARYON]] (el motor que cuantifica recursos y costos). Cada cotización de arquitectura de CE (cafeterías, kioscos, oficinas, sanitarios, data center en contenedor) se apoya en FORGARYON. Aquí queda el recorrido, nota por nota. **No calcula nada ni valida ningún precio:** solo enlaza lo que ya existe y dice qué falta. La información de CE no se reutiliza en otros clientes.

## 1. El recorrido de una cotización

| Paso | Qué ocurre | FORGARYON (motor y reglas) | CE (proyecto y cotización) |
|---|---|---|---|
| 1 | Llega el encargo con medidas, uso y acabados | Reglas: se muestra siempre el precio calculado completo, sin ajustar para que «quepa» ([[FORGARYON — Reglas vigentes]]) | [[Cliente — Creativos Espacios]] · [[Registro de pendientes — Creativos Espacios]] |
| 2 | Se descompone en recetas y conceptos | [[CE_Recetario_FORGARYON_v0_1_1_README]] (recetas APU históricas; no usar como cotización al cliente) | [[CE_Playbook_presupuestos_parametricos_IA_v1]] |
| 3 | Se consultan precios y parámetros | Catálogo paramétrico: [[catalogo_ce_reporte]] y [[Nota de verificación — catálogo CE]] (el script y el reporte están en `FORGARYON/DRAFT/CE_catalogo/`) | — |
| 4 | Se calcula el costo y el precio | [[FORGARYON — Carga y estado]] · recargo sobre costo completo; el motor no se ejecuta desde Obsidian | Estimaciones y cotizaciones de abajo |
| 5 | Se cotiza al cliente | AETHRYON no cambia precios: [[Interacción — AETHRYON y FORGARYON (AF-INTEROP)]] | Cotización con su alcance |
| 6 | Se compara con otras cotizaciones y se calibra | [[Interacción — Calibración ATSA]] | [[CE — Protocolo y registro de predicciones]] · [[CE-CAF20-001 — Comparación de alcances y margen]] |
| 7 | Se registra lo que se aprendió | Sin cambio de fórmulas sin versión y aprobación | Bitácora de CE en `ORDARYON/07_Bitacora/Creativos Espacios/` |

## 2. Proyectos de CE cotizados con FORGARYON

| Proyecto | Nota | Estado |
|---|---|---|
| Cafetería modular 20 ft (Alín Godínez) | [[CE - Cafetería modular 20 ft - Alín Godínez - Estimación]] | Sin costo real; en espera de NDA |
| Kiosco de café, módulo 150 | [[2026-11-11 Cotización - Módulo Café 150 (kiosco de café, 1.70 × 1.50 m)]] y [[2026-11-11 Cotización - Módulo Café 150 v1.0 (exterior 2.00 x 1.50 x 2.00)]] | Varias versiones; sin costo real |
| Módulo Café para EspressoCDMX | [[2026-11-11 Cotización - Módulo Café v1.1 - CE para EspressoCDMX]] · [[2026-11-11 Cotización - Módulo Café v1.2 - CE para EspressoCDMX]] · [[2026-11-11 Cotización enviada - CE-RETAILCAFE-001 v1.2 - EspressoCDMX]] | Cotización enviada |
| Evolución del kiosco | [[2026-11-11 Estimación kiosco v0.5 - exterior básico e interior en MDF]] · [[2026-11-11 Estimación kiosco v0.6 - básico, barista afuera, sin detalles extras]] · [[2026-11-11 Estimación kiosco v0.7 - fondo 1.50, cortina 1.20, sin aislante de techo]] · [[2026-11-11 Estimación kiosco v0.8 - exterior 1.70 x 1.50, interior 1.50 x 1.30]] · [[2026-11-11 Estimación kiosco v0.9 - costos actualizados]] | Iteraciones de alcance |
| Levantamientos de kiosco | [[2026-11-11 Levantamiento y presupuesto - kiosco v0.4 (fiel a imagen de referencia)]] · [[2026-11-11 Levantamiento y presupuesto - kiosco de café 2.0 x 1.5 x 2.0 m]] | Preliminares |
| Contenedor 20 ft, acabado alto | [[2026-11-10 Presupuesto preliminar - contenedor 20 pies con acabado alto]] | Preliminar |
| Data center en contenedor 20 ft | [[2026-11-10 Estimación preliminar - data center en contenedor KSTAR 20 ft - reporte ejecutivo]] · [[2026-11-10 Estimación preliminar - data center en contenedor KSTAR 20 ft - detalle]] | Referencia, sin cotización al cliente |
| Oficina y archivo 40 ft HC (Spartan Containers) | [[2026-11-12 Explosión de insumos v2 - Spartan Oficina y archivo 40HC]] | Lista de insumos; sin documento de precio en la bóveda |

## 3. Lo que sabemos y lo que no

- **Hecho de la bóveda:** las notas de arriba existen y están enlazadas; el registro de predicciones separa precio calculado de costo real.
- **`unknown`:** costo real de cualquiera de estos proyectos; hash vigente del catálogo (el reporte y el archivo local no coinciden, según la [[Nota de verificación — catálogo CE]]); qué proyectos van a calibración y cuáles a validación.
- **No hecho:** esta nota no ejecutó el motor ni revisó ninguna cotización. Autorrevisión.

## 3a. Papel de FORGARYON en CE (declarado por Raúl, 2026-11-21)

FORGARYON es el **motor generador de los preliminares y propuestas** de arquitectura de CE. Raúl lo describe como experimental y muy eficiente para que el personal comercial prepare preliminares, con variaciones de 5 % a 15 % frente a la estimación del arquitecto. Es testimonio de valor: las tres comparaciones con cifra que hay en la bóveda, y por qué no son todavía validación, están en [[CE — Protocolo y registro de predicciones]].

Cómo lo usan los comerciales y qué hace arquitectura con un proyecto nuevo: [[CE - Preliminares comerciales y proyectos nuevos desde cero v0.1]].

## 3b. Piezas de apoyo (enlazadas por ruta porque su nombre se repite)

- Recetas de ingeniería de CE (FORGARYON): [[FORGARYON/DRAFT/CE_Recetario_Ingenieria_v0_2_0/README|README del recetario de ingeniería v0.2.0]].
- Despliegue universal de FORGARYON: [[FORGARYON/DRAFT/FORGARYON_Universal_Deployment_v0_2_0/README|README del despliegue]] · [[FORGARYON/DRAFT/FORGARYON_Universal_Deployment_v0_2_0/VALIDACION|VALIDACION del despliegue]].
- Tenant de CE en el motor de intención (es del motor de AETHRYON, no de FORGARYON; está vacío): [[Contenido/RAUVIA/Motor de intención/tenants/CE/README|README del tenant CE]].
- Bitácora de CE (por día): [[ORDARYON/07_Bitacora/00_Indice de bitácora|índice de bitácora]].
- Método y fuentes para una revisión estructural preliminar de contenedores con aberturas y refuerzos (borrador, sin aplicar): [[CE - Revisión estructural preliminar de contenedores - método y fuentes v0.1]].
- Rol de ingeniero civil estructural (IA) para estimaciones de CE: [[CE - Rol de ingeniero civil estructural (IA) v0.1]].
- Escenario completo del sí (pasos, compuertas, módulo de cálculo por construir): [[CE - Escenario del sí - revisión estructural con el motor v0.1]].

## 4. Cómo se mantiene
Cuando se agregue una cotización de CE a `Expedientes/`, se enlaza aquí en §2 y en el registro de predicciones. Los mapas de ámbito se regeneran con `mapa_ambitos.py` y conservan el enlace a esta nota.

Volver a [[index]].
