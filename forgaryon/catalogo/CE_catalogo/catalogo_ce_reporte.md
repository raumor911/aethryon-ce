# Catálogo paramétrico de Creativos Espacios v01

El módulo lee `CE_catalogo_cotizador_parametrico_v01.xlsx` desde la ruta indicada. La conversión se verificó con la copia local homónima de FORGARYON, idéntica byte por byte a las demás copias localizadas. No se pudo verificar su identidad contra un adjunto independiente en este turno.

**SHA-256 del XLSX leído** `faa416ccbe1fa604b5042bc1cc534fab3d1347a743f57736c67cc0db4fcf5a3a`

```bash
python3 -I catalogo_ce.py CE_catalogo_cotizador_parametrico_v01.xlsx
```

`cargar_catalogo(ruta_xlsx)` devuelve un diccionario ordenado por hoja. Cada hoja incluye `encabezados` con sus coordenadas, `registros` con los nombres de encabezado originales y `filas_adicionales` para títulos, parámetros y notas. Cada registro tiene `hoja` y `fila`. Cada campo contiene `celda` y `valor`, o bien `celda`, `formula` y `valor_guardado` para una fórmula activa. El texto de la fórmula conserva la representación del XML. Los números se leen como `Decimal` y las fechas se conservan como cadenas XML literales. Los vacíos se devuelven como `None`.

## Filas por hoja

| Hoja | Filas de registros | Filas adicionales | Encabezado | Filas almacenadas en XML |
|---|---:|---:|---|---:|
| Cotizador | 20 | 11 | 11 | 32 |
| Aberturas | 13 | 1 | 5 | 15 |
| Catalogo | 206 | 1 | 5 | 208 |
| APU | 37 | 1 | 5 | 39 |
| Recetas | 343 | 1 | 5 | 345 |
| Insumos | 125 | 1 | 5 | 127 |
| Historial | 491 | 1 | 5 | 493 |
| Hallazgos | 51 | 1 | 5 | 53 |
| Formulas | 3,581 | 1 | 5 | 3,583 |
| Fuentes | 4 | 1 | 5 | 6 |
| **Total** | **4,871** | **20** | **10 encabezados** | **4,901** |

El conteo de registros del Cotizador incluye las 18 filas de plantilla de la 14 a la 31. Las filas adicionales del Cotizador abarcan el título, el bloque de parámetros y resumen, y las notas. Las demás hojas tienen una fila adicional de título.

## Fórmulas y valores fijos

| Hoja | Fórmulas activas en el XLSX | Valores fijos |
|---|---|---|
| Cotizador | 166. `B6:B9`, `D12:D13` y columnas `B, C, E, G, H, I, K, L` en filas 12–31. | `A12:A13`, `D14:D31`, `F12:F31`, `J12:J31`, parámetros `B4:B5`, etiquetas y notas. |
| Aberturas | 4. `B10`, `B11`, `B13`, `B15`. | Etiquetas en `A`, criterios en `C` y valores presentes en el resto de `B`. |
| Catalogo | 74. `F175:G211`. | `A:E`, `H:K` y `F6:G174`. |
| APU | 185. Columnas `F, G, K, M, N` en filas 6–42. | `A:E`, `H:J`, `L`, `O:Q`. |
| Recetas | 766. `I6:I348`, `K6:K348` y 80 celdas de `F`. | Las otras 263 celdas de `F` y los valores presentes en `A:E`, `G:H`, `J`, `L:N`. `N` conserva la fórmula histórica como texto. |
| Insumos | 0 | Todas las columnas. |
| Historial | 0 | Todas las columnas, incluida `J` para las fórmulas históricas como texto. |
| Hallazgos | 0 | Todas las columnas. |
| Formulas | 0 | Todas las columnas. `D` conserva el texto histórico y `E` el resultado registrado en el inventario. |
| Fuentes | 0 | Todas las columnas, incluidas las cuatro URLs de `D6:D9` y las cuatro fechas de `F6:F9`. |

De las 1,195 fórmulas activas, 1,069 tienen resultado guardado y 126 carecen de él. Se contrastaron las celdas con el XML de origen para comprobar coordenadas, tipos de datos, valores literales y texto de fórmulas. La lectura de `Historial` y `Hallazgos` preserva los contenidos de sus celdas. Las URLs se conservaron sin abrirlas.

## Hallazgos de validación

| Hoja | Celdas | Cantidad | Hallazgo |
|---|---|---:|---|
| Cotizador | Columnas `B, C, E, G, I, K, L` en cada fila 14–31 | 126 | Fórmula activa sin resultado guardado en el XML. `valor_guardado` es `None`. |
| Cotizador | `A14:A31` | 18 | Fila de plantilla sin ID capturado. |
| Cotizador | `B14:B31` | 18 | Fila de plantilla sin concepto guardado. Estas mismas celdas aparecen en el primer hallazgo. |
| Recetas | `C83:C84`, `C91:C92`, `C104:C106`, `C119:C121`, `C131:C133`, `C211:C213` | 16 | Código de recurso vacío. |
| Insumos | `D6:D42`, `D44`, `D73`, `D82`, `D90`, `D95`, `D114` | 43 | Código vacío. |
| Formulas | `E1879`, `E1968`, `E2063`, `E2114` | 4 | Fórmula histórica inventariada sin resultado guardado. |
| Recetas | Véase la tabla de referencias | 31 | Sin coincidencia en las hojas de destino según los criterios indicados. |
| **Total** | | **256** | Conteo de hallazgos, con verificaciones que pueden coincidir en una celda. |

Los diez conjuntos de encabezados coincidieron. La validación arrojó cero claves duplicadas, cero números almacenados como texto en las columnas numéricas revisadas, cero celdas ilegibles y cero celdas omitidas por datos personales. Las claves primarias se contrastaron por ID o por ubicación de origen, según la hoja.

## Referencias entre hojas sin coincidencia

| Origen | Celdas | Destino y criterio | Cantidad |
|---|---|---|---:|
| Recetas | `C299`, `C303:C305`, `C320`, `C333`, `C337`, `C341`, `C345` | `Insumos`, coincidencia exacta de código para filas del grupo `MATERIALES`. | 9 |
| Recetas | `M309:M329`, `M345` | `Formulas`, coincidencia de ID de fuente y celda original para filas que contienen texto de fórmula original. | 22 |

Se encontraron coincidencias para los IDs capturados del Cotizador en Catalogo, los IDs APU de Catalogo y Recetas, los IDs explícitos de Fuentes, la procedencia de los precios de venta de Catalogo en Historial y la procedencia de APU en Formulas. Los códigos de mano de obra y de equipo y herramienta se conservaron. El cruce con Insumos se aplicó a materiales porque el listado con código en Insumos procede de la hoja de origen `Materiales`.

## No verificado

- Vigencia de precios ni validez comercial de las bases históricas.
- Contenido y disponibilidad de las fuentes externas. El inventario registra dependencias externas en `Formulas!F1383:F1386`, `F1390:F1393`, `F1396:F1399`, `F2851`, `F2853` y `F2855`.
- Correspondencia entre el resultado que produciría cada fórmula y su valor guardado. La verificación se limitó a la lectura literal del XML.
- Identidad con un adjunto independiente del mensaje. Las copias locales encontradas de la v01 coincidieron por SHA-256.

La mayor incertidumbre de la conversión es si el adjunto mencionado coincide con la copia local v01 verificada.
