---
name: aethryon-investigar-web
description: Investigación web con plan de consultas, ingesta, deduplicación y ruteo a módulos de AETHRYON. Úsala cuando se pida buscar en la web para un ICP, un nicho, un análisis, un benchmark o un seguimiento.
---

# Investigar en la web

1. Genera el plan (sin pensar consultas a mano): `python3 aethryon_buscar.py plan --icp N --proposito editorial|benchmark|seguimiento|analisis|decision --max 6`
2. Ejecuta **una búsqueda web por consulta**, en modo estándar. No abras páginas todavía.
3. Escribe los resultados en un archivo JSONL del scratchpad, una línea por resultado:
   `{"consulta": "...", "titulo": "...", "url": "...", "resumen": "una frase con lo que dice el resultado", "fecha": ""}`
   - `resumen` vacío si el resultado no da información. No inventes contenido.
4. Ingesta: `python3 aethryon_buscar.py ingestar --icp N --proposito P --archivo RUTA.jsonl`
5. Revisa: `python3 aethryon_buscar.py estado`
6. Abre una página solo si una decisión depende de ella. Máximo 3 por tarea. Cinco resultados del mismo dominio son una sola confirmación.
7. Avisa de cambios: `python3 autocal_enlaces.py --tenant RAUVIA`. Si hay detonador, muestra la pregunta al usuario. **No decidas por él.**

Todo resultado queda como R, sin leer y con validación VYRA pendiente. El consumo se registra solo (búsquedas y tokens) como métrica para FORGARYON.

## Reglas fijas
- Ejecuta desde la raíz de la bóveda: `cd "Contenido/RAUVIA/Motor de intención"`.
- Tenant por defecto: RAUVIA. Para un cliente usa `--tenant NOMBRE`. Nunca mezcles datos de dos clientes. ISEM no se consulta.
- No leas archivos completos: usa tarjetas y abre solo los fragmentos necesarios.
- Marca cada afirmación: hecho de la bóveda, evidencia web (R, sin leer), inferencia o unknown. Lo no medido es unknown, no cero.
- No publiques, no envíes ni programes nada. No expongas fórmulas, umbrales ni datos de clientes.
