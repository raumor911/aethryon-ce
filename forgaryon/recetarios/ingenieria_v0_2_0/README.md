# CE × FORGARYON — Piloto de ingeniería de recetas v0.2.0

**Estado:** BORRADOR DE INGENIERÍA / E3. **Ninguna receta queda aprobada para producción, compra o propuesta final.**

**Base inalterada:** `recetario_ce_v0_1_1.json` (incluido; SHA-256 controlado). **Compatibilidad:** FORGARYON núcleo 2.3.0 y adaptador 2.3.1. **Fecha:** 2026-11-02.

## Qué se incorporó realmente

Se estructuraron **dos pilotos de ingeniería**, sin inventar rendimientos, proveedores ni permisos, sobre las entradas históricas APU-001 y APU-002:

| Aspecto | APU-001 — corte | APU-002 — refuerzo |
|---|---|---|
| Unidad | ML de trayectoria de corte aprobada | ML de refuerzo instalado y aceptado |
| Método del APU importado | Plasma (desglose conocido); esmeril es alternativa sin receta detallada | PTR 3 × 2 cal. 14 y electrodo E6013 (método de soldadura por confirmar) |
| Cuadrilla histórica | 1 herrero + 1 ayudante, 1/20 JOR/ML | Igual, 1/50 JOR/ML |
| Equipo histórico | Cortadora plasma 1/12 HR/ML + compresor 1/12 HR/ML | Equipo de soldadura 1/12 HR/ML |
| Materiales explícitos del APU | Electrodo plasma 40 A: 0.1 pieza/ML | PTR de 6 m: 0.175 pieza/ML; electrodo E6013 0.103448... kg/ML |
| Costo directo histórico APU | $267.015563908046 / ML | $290.0182226896552 / ML |
| Proceso nuevo | Recepción→plano→aislamiento→corte→acabado→inspección | Recepción→revisión estructural→despiece→habilitado→soldadura→protección→inspección |
| Liberación | Bloqueada hasta verificar ingeniería, taller y calidad | Bloqueada; exige especial atención a trayectoria de carga, diseño de uniones y soldadura |

**Importante:** el catálogo del proyecto interno `CI-004` describe contramarcos con PTR **2 × 2 calibre 14 y soldadura MIG**. Eso no es la misma receta que el refuerzo APU-002 **PTR 3 × 2 calibre 14 / E6013**. No se mezclan.

## Distinción algebraica esencial del perfil de refuerzo

La fuente APU-002 asigna **0.175 piezas/ML**, y cada pieza dice **6 metros**. Así, el registro histórico equivale a **1.05 metros de perfil comprado/imputado por ML de refuerzo**, pero NO demuestra una merma real de 5 % ni una lista de corte ejecutable.

En un ejemplo *sintético* aislado de **4 ML**: el prorrateo histórico asigna **0.7 barras** (4.2 metros equivalentes). Si se adquiere material por barras completas y no existe inventario compartido, la compra sería **1 barra de 6 metros**, con **1.8 m no asignados** según esa hipótesis. No necesariamente es desperdicio: puede quedar como remanente valorizado y reutilizable. El costo histórico del PTR imputado en esos 4 ML sería **$451.06**; su compra completa, **$644.37**, antes de flete, impuestos u otros costos pendientes. **Nunca registrar simultáneamente ambos como gasto.**

El cómputo exacto de barras reales requiere planos, longitudes de cada pieza, pérdidas de corte, reglas de remanentes, lotes, existencia de stock y compras de proyecto. No es correcto aplicar un redondeo entero por cada metro lineal.

## Flujo y compuertas

**VYRA/AETHRYON → SPEKTR** (alcance, geometría, condiciones, cargas y alternativas) → **receta candidata** (BOM, recursos, método y ruta) → **compras + ingeniería de procesos + calidad** (verificación) → **FORGARYON M02C/M03–M07** (cuantificación determinista, estado E3 si hay pendientes) → **revisión y propuesta** → **ejecución** solo si hay liberación técnica y autorización humana.

Las ocho compuertas registradas en cada piloto son `G0_SOURCE`, `G1_AS_RECEIVED`, `G2_DESIGN`, `G3_PROCESS`, `G4_TIMESTUDY`, `G5_PRICES`, `G6_QC` y `G7_COMPLIANCE`. Solo la trazabilidad documental histórica de **G0** se considera evidenciada; todas las demás permanecen **PENDING**. Nadie fue supuesto como responsable técnico firmante.

## Inventario de archivos

- `recetas_piloto_v0_2_0.json`: overlay de dos recetas, métodos, rutas, controles, parámetros, bloqueadores y compuertas.
- `recetario_ce_v0_1_1.json`: referencia canónica importada sin modificación, validada por hash.
- `captura_taller_APU-001.csv` y `captura_taller_APU-002.csv`: plantillas para captura real de proceso/rendimientos/aprobaciones, aún vacías.
- `native_inputs/APU-001-4ML-SYNTHETIC.json` y `APU-002-4ML-SYNTHETIC.json`: casos **sintéticos** al contrato nativo 2.3.0.
- `native_results/`: resultados reales calculados por FORGARYON núcleo 2.3.0. Los dos son **E3, M02C=REVIEW**, no finales.
- `ejemplo_sintetico_4ml.json`: sensibilidad de material por barra completa; usa precios históricos, no cotización.
- `qa_piloto.py`: pruebas de trazabilidad, integridad, cálculos, bloqueos y respuestas del núcleo.

## Cómo verificar

Desde esta carpeta:

```bash
python3 qa_piloto.py
```

Para replicar los casos reales con el paquete completo del motor (no incluido ni modificado), ejecutar, ajustando las rutas:

```bash
python3 FORGARYON/forgaryon_claude.py doctor
python3 FORGARYON/forgaryon_claude.py calculate --input native_inputs/APU-001-4ML-SYNTHETIC.json --output /tmp/CE-APU-001-resultado.json
python3 FORGARYON/forgaryon_claude.py calculate --input native_inputs/APU-002-4ML-SYNTHETIC.json --output /tmp/CE-APU-002-resultado.json
```

Los casos computaron respectivamente **$1,068.06** y **$1,160.07 MXN de costo directo histórico** para 4 ML sintéticos. No incluyen un nuevo diseño aprobado, compras reales por barra entera, cotizaciones actualizadas, modificaciones complementarias ni verificación estructural. **No son precios de venta ni estimaciones de producción verificadas.**

## Trabajo pendiente para pasar a producción

1. Elegir y medir un contenedor de lote real, revisar corrosion, espesor y despiece.
2. Obtener plano y cargas aprobadas; determinar si el corte y el refuerzo modifican la resistencia del contenedor.
3. Obtener procesos y parámetros de corte/soldadura autorizados y específicos del equipo; documentar material, consumibles, operadores y metodología.
4. Ejecutar pruebas de rendimiento controladas con horas reales de cuadrilla, tiempo de equipo, reprocesos, merma y uso de remanentes.
5. Renovar cotizaciones proveedor, disponibilidad, base fiscal, flete, y costo de jornada/equipo por separado.
6. Definir criterios de inspección, tolerancias, puntos de parada, registro de no conformidades y aprobación técnica; revisar M02C y requerimientos locales.
7. Crear una **nueva revisión** del overlay con evidencia; **no sobrescribir** el histórico ni cambiar a E5 solo por completar celdas.

## Trazabilidad documental

- [Catálogo paramétrico CE](https://drive.google.com/file/d/1LMKhHEyKc1WpwNLE_uphfMd_ZIGq76K_/view): desgloses APU-001 y APU-002, hoja `Recetas` y hoja `APU`.
- [Catálogo de cortes y refuerzos CI-004 (13 ago 2026)](https://drive.google.com/file/d/1O4EoC1jQEx1pvuNeFtcrPfxG6EeiYEx2/view): comparación independiente de otra familia de cortes/contramarcos.
- [FORGARYON DRAFT](https://drive.google.com/drive/folders/1Cs9SDj95VpOFBgbEltJeTRh-GraYspJX): paquete 2.3.1 y biblioteca histórica v0.1.1.

**Limitaciones:** La reproducción exacta del APU original no valida precisión de rendimientos, costos unitarios, compatibilidad del acero, seguridad de uniones ni conformidad con normas. El motor calcula las entradas; la evidencia técnica debe provenir de taller, inspecciones y responsables competentes.

## Resultado de pruebas 2026-11-02

- QA overlay: **9/9** pruebas aprobadas.
- Motor FORGARYON intacto: `doctor=PASS`, **97/97** pruebas de regresión aprobadas.
- Casos sintéticos a 4 ML: **2/2** procesados con `ok=true`, `provisional=true`, `state=E3`, `M02C=REVIEW`.
- No se ha realizado verificación en taller; **0/2** recetas liberadas para fabricación.
