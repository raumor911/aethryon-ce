---
tipo: especificacion
estado: propuesta
version: 0.1.0
fecha_corte: 2026-11-09
procedencia: conversación
ambito: RAUVIA/interno
relacionado: ["[[README]]", "[[Estrategia de contenido RAUVIA]]", "[[RAUVIA 11 - Seguimiento y revisión diciembre]]", "[[Observación Google SERP noviembre 2026]]"]
tags: [rauvia/motor, rauvia/calibracion, rauvia/referencia]
---

# Especificación del motor autocalibrable · v0.1

> **Esencial:** el motor es flexible en las propuestas y estricto en la promoción. Calibra con referencias estadísticas y preliminares registrados antes de observar. Un cambio de parámetro entra en producción solo con una aprobación registrada de Raúl Morales.

## 1. Propósito

- Navegar la incertidumbre con valores de referencia, aunque sean débiles, declarando su calidad.
- Registrar cada hipótesis, preliminar y resultado para confirmar o refutar.
- Mejorar con el tiempo sin que el ajuste se confunda con confirmación de lo que ya se esperaba.

Límite: los parámetros oficiales de AETHRYON no cambian desde aquí. Los indicadores de este motor se llaman *proxies de referencia* hasta que haya calibración formal (CLAUDE §7, §12).

## 2. Principios

1. **Desconocido ≠ cero.** Sin datos, el prior es uniforme y su estado es `unknown`.
2. **Preliminar antes de observar.** Cada preliminar tiene fecha de registro, línea base, umbral y fuente. Sin registro previo, no cuenta.
3. **Referencia con calidad declarada.** Cada valor de referencia indica tamaño de muestra, origen y tipo de evidencia (E, R, P, U).
4. **Evaluación separada.** Los datos que sirven para ajustar no se usan para evaluar el mismo ciclo.
5. **Propuesta sí, promoción no.** El motor propone cambios en modo sombra. Solo `aprobaciones.csv` activa un cambio.
6. **Bitácora de solo agregar.** Ninguna fila se borra ni se edita.

## 3. Capas

| Capa | Archivo | Qué guarda |
|---|---|---|
| Referencia por nicho | `referencias/referencia_nicho.csv` | Proxy, nicho, prior uniforme, tamaño de muestra, estado. |
| Evidencia externa | `referencias/evidencia_externa.csv` | Estudios y cifras de terceros, con su calidad y sus discrepancias. |
| Búsqueda web | `referencias/busqueda_web_2026-11-09.csv` | Fuentes encontradas, clasificación y dato extraído. |
| Hipótesis | `hipotesis.csv` | Enunciado, preliminar asociado, qué la refutaría. |
| Preliminares | `predicciones.csv` | Registro ex ante. Sin edición después del registro. |
| Resultados | `resultados.csv` | Observaciones posteriores, con fecha y fuente. |
| Relaciones | `relaciones.csv` | Intención ↔ ICP ↔ pieza ↔ landing ↔ hipótesis ↔ preliminar. |
| Versión | `ajuste/version.json` | Versión vigente y su estado. |
| Aprobaciones | `ajuste/aprobaciones.csv` | Único lugar donde se activa un cambio. Lo completa Raúl. |

## 4. Proxies de referencia

Los cuatro indicadores de AETHRYON tienen constructos definidos sobre objetos internos. La búsqueda web no los observa directamente. Por eso el motor usa proxies observables, con nombre propio, y declara la relación con cada constructo como hipótesis:

| Proxy | Qué observa (en lenguaje llano) | Relación con el constructo |
|---|---|---|
| `prox_NOX` | Parte de los resultados que no dicen qué ofrecen, cuánto cuesta o qué alcance tienen. | H: relacionado con opacidad estructural. No equivale a NOX. |
| `prox_CONV` | Parte de los resultados que responden la misma intención con una solución concreta. | H: relacionado con convergencia de oferta. No equivale a la convergencia de capacidades. |
| `prox_TYCHE` | Exposición observada de RAUVIA por intención (impresiones y posición). | H: relacionado con exposición cualificada. No equivale a TYCHE. |
| `prox_CIV` | Respuesta observada del público a una pieza (clics y conversaciones). | H: relacionado con valor comunicacional. No equivale al CIV de NEXARYON-CI. |

Todos empiezan con prior uniforme (`Beta(1,1)`) y estado `unknown`. Su peso en decisiones es cero en v0.1.

## 5. Ciclo

1. **Registrar** hipótesis y preliminares con la línea base.
2. **Observar** con las mismas fuentes y definiciones.
3. **Evaluar** contra el umbral y contra la línea base simple.
4. **Proponer** cambios en sombra, con evidencia, efecto estimado en intervalo y riesgo.
5. **Revisar** cada propuesta. Raúl aprueba, rechaza o difiere en `aprobaciones.csv`.
6. **Versionar** el cambio aprobado con motivo y rollback.

Cadencia mensual. Si un preliminar no tiene observación al cierre, queda `pendiente`, no como fallida.

## 6. Reglas de evaluación

- Umbral mínimo de muestra por preliminar. Por debajo, el resultado es `U por tamaño`.
- Línea base simple siempre presente. Si el motor no supera la línea base en dos ciclos seguidos, regresa a la versión anterior.
- Intervalos en vez de puntos cuando la muestra es pequeña (intervalo de Wilson para proporciones).
- Las impresiones son exposición, no demanda. No se usan para evaluar captación.

## 7. Calidad de la referencia

| Calidad | Criterio |
|---|---|
| Alta | Estudio aleatorizado o registro primario, con fuente accesible y muestra declarada. |
| Media | Estudio secundario con cifras verificables, pero con discrepancias o sin acceso directo. |
| Baja | Blog o artículo sin muestra ni método. Solo como hipótesis. |
| Nula | Afirmación sin fuente. No entra al registro de referencias. |

## 8. Gobierno

- Responsable humano: Raúl Morales.
- Revisión independiente: pendiente. Una revisión hecha por el propio motor o por el asistente se declara como autorrevisión.
- Una propuesta de cambio no entra en vigor sin fila en `aprobaciones.csv`.

## 9. Alcance inicial

- Nichos: ICP 1, ICP 2, ICP 3, ICP 4 y el nicho médico como estrato separado (fuera del mapa hasta D03).
- Línea base: estado al 9/11 de Search Console (410 impresiones y 8 clics en tres meses; 178 con consulta visible).
- Canonical y duplicados entre hosts: fase posterior.
- Creativos Espacios: tenant separado, sin datos en este motor.

## 10. Lo que no hace

- No corre consultas GEO ni búsquedas de Google sin encargo.
- No publica, no programa ni modifica el sitio.
- No convierte cifras de terceros en priors sin revisar su muestra y su método.
- No afirma causalidad entre una publicación y un resultado.

## 11. Primer ejemplo

El primer ciclo registra referencias y tres preliminares para diciembre, con línea base del 9/11. Todavía no hay observaciones de diciembre, así que el resultado del ciclo es: referencias guardadas, preliminares pendientes y propuestas vacías. Esto es intencional: evita que el primer ciclo se confunda con una validación.
