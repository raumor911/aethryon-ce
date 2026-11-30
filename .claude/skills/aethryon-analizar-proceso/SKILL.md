---
name: aethryon-analizar-proceso
description: "Analiza un proceso a partir de un registro de eventos: tiempo de ciclo, espera, retrabajo, variantes, conformidad y restricción observada con su incertidumbre. Úsala cuando se pida mapear, medir o diagnosticar un proceso, encontrar un cuello de botella o elegir qué automatizar con ORDARYON."
---

# Analizar un proceso

1. Fija el encuadre antes de medir: proceso, dónde empieza y dónde termina un caso, ámbito y tenant, fecha de corte. Si el ámbito no es claro, pregunta.
2. Consigue el registro. Una fila por actividad ejecutada en `tenants/<T>/procesos/<proceso>/eventos.csv`:
   `caso, actividad, inicio, fin, ejecutor, tipo_ejecutor, resultado, tipo, fuente`
   - `ejecutor` es un rol, nunca un nombre de persona.
   - `tipo`: O si se cronometró o salió de un sistema, R si lo contó el responsable, I si lo dedujiste, U si no hay evidencia.
   - Un tiempo que no se conoce se deja vacío. No lo estimes para llenar la celda.
3. Si el dueño del proceso tiene una versión declarada, guárdala en `definicion.json`: `nombre`, `objetivo`, `secuencia`, `decisiones_humanas`. Toda aprobación, firma o autorización va en `decisiones_humanas`.
4. Ejecuta: `python3 analizador_procesos.py --tenant T --proceso NOMBRE`
5. Lee `salidas/proceso_NOMBRE.md` y reporta en este orden, en menos de 250 palabras:
   - Suficiencia de los datos (si es «insuficiente», dilo primero y no concluyas).
   - Restricción observada y su estabilidad. Por debajo de 80 % no es una conclusión: di qué evidencia falta.
   - Dónde está el tiempo: espera frente a trabajo.
   - Retrabajo y casos fuera de la secuencia declarada.
   - Candidatas a revisar con ORDARYON, como propuesta.
6. Antes de que se cambie el proceso, propone registrar la predicción en `predicciones.csv` con la línea base de esta salida. Sin registro previo, la mejora no cuenta como acierto.
7. Si Raúl aprueba revisar una candidata, pásala a la skill `ordaryon-flujo-agentico`. Si pide costo, lo cuantifica FORGARYON: no lo simules.

No expliques causas que el registro no muestra. Una espera larga indica dónde mirar, no por qué ocurre. La restricción observada no es el cuello de botella de ELYTHERION ni una etapa de TESSARYON.

Especificación: nota `AETHRYON/AETHRYON OS — Analizador de procesos v0.1.md`. Caso de prueba: `casos/caso-02-proceso-sintetico/`.

## Reglas fijas
- Los comandos del motor se ejecutan desde `Contenido/RAUVIA/Motor de intención` (ruta relativa a la raíz de la bóveda).
- Tenant por defecto: RAUVIA. Para un cliente usa `--tenant NOMBRE`. Nunca mezcles datos de dos clientes. ISEM no se consulta en el motor.
- No leas archivos completos: usa tarjetas (`aethryon-buscar`) y abre solo los fragmentos necesarios.
- Marca cada afirmación: hecho de la bóveda, evidencia web (R, sin leer), inferencia o unknown. Lo no medido es unknown, no cero.
- No publiques, no envíes ni programes nada sin autorización explícita de Raúl. No expongas fórmulas, umbrales ni datos de clientes.
- Lo que no se ejecutó se dice. Tu revisión es autorrevisión.
- Mapa de capacidades: nota `AETHRYON/AETHRYON OS — Capacidades agénticas v0.1.md`.
