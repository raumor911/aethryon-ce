---
name: aethryon-decision
description: Prepara un análisis breve o un expediente de decisión para Raúl con opciones, evidencia e incertidumbre. Úsala cuando se pida decidir, priorizar o recomendar entre alternativas.
---

# Análisis y decisión

1. `python3 aethryon_buscar.py paquete --icp N --proposito decision`
2. Busca reglas aplicables: skill `aethryon-buscar` (máximo 2 búsquedas).
3. Si falta evidencia externa: skill `aethryon-investigar-web` con propósito `analisis`.
4. Entrega, en este orden y en menos de 300 palabras:
   - Situación (hechos con fuente).
   - Opciones (2 o 3), cada una con ventaja, costo y riesgo.
   - Recomendación y motivo.
   - Qué evidencia cambiaría la recomendación.
   - Qué queda unknown.
5. La decisión es de Raúl. Recomendar no es autorizar. Una prioridad alta no autoriza actuar con evidencia insuficiente.

Si la decisión implica costos o recursos, FORGARYON cuantifica: indícalo y no simules su resultado.

## Reglas fijas
- Ejecuta desde la raíz de la bóveda: `cd "Contenido/RAUVIA/Motor de intención"`.
- Tenant por defecto: RAUVIA. Para un cliente usa `--tenant NOMBRE`. Nunca mezcles datos de dos clientes. ISEM no se consulta.
- No leas archivos completos: usa tarjetas y abre solo los fragmentos necesarios.
- Marca cada afirmación: hecho de la bóveda, evidencia web (R, sin leer), inferencia o unknown. Lo no medido es unknown, no cero.
- No publiques, no envíes ni programes nada. No expongas fórmulas, umbrales ni datos de clientes.
