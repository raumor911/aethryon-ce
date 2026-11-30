---
name: aethryon-benchmark
description: Compara ofertas y competidores de un nicho o ICP con evidencia web trazable. Úsala cuando se pida un benchmark, análisis de competencia o comparación de precios y alcances.
---

# Benchmark

1. `python3 aethryon_buscar.py paquete --icp N --proposito benchmark`
2. Skill `aethryon-investigar-web` con propósito `benchmark`.
3. Lee la cola: `python3 aethryon_buscar.py buscar "consultoría precio alcance" --origen web --k 8`
4. Abre solo las páginas de los 3 a 5 actores más pertinentes. De cada una registra: qué ofrece, a quién, precio o rango (o "no publica"), alcance, evidencia que muestra y fecha.
5. Entrega una tabla por actor con esas columnas más `fuente` y `tipo de evidencia`. Un dato no visible es `unknown`.
6. Cierra con: qué muestran otros que RAUVIA no muestra, y qué no se pudo verificar.

Las autopresentaciones no son evidencia de resultados. Los precios encontrados van a NEXARYON como referencia de mercado; **no** alimentan FORGARYON ni cambian cotizaciones.

## Reglas fijas
- Ejecuta desde la raíz de la bóveda: `cd "Contenido/RAUVIA/Motor de intención"`.
- Tenant por defecto: RAUVIA. Para un cliente usa `--tenant NOMBRE`. Nunca mezcles datos de dos clientes. ISEM no se consulta.
- No leas archivos completos: usa tarjetas y abre solo los fragmentos necesarios.
- Marca cada afirmación: hecho de la bóveda, evidencia web (R, sin leer), inferencia o unknown. Lo no medido es unknown, no cero.
- No publiques, no envíes ni programes nada. No expongas fórmulas, umbrales ni datos de clientes.
