---
name: aethryon-plan-editorial
description: Genera la planeación editorial para interceptar intenciones de búsqueda de un ICP de RAUVIA o de un cliente. Úsala cuando se pida un calendario, un brief o temas de contenido.
---

# Plan editorial por ICP

1. Contexto mínimo: `python3 aethryon_buscar.py paquete --icp N --proposito editorial`
2. Si la evidencia web del paquete tiene menos de 5 registros, usa la skill `aethryon-investigar-web` con propósito `editorial`.
3. Elige intenciones en este orden: sin pieza → pieza pendiente → pieza publicada sin visibilidad. No propongas una pieza nueva si ya hay una publicada para la misma intención: propón actualizarla.
4. Entrega una tabla, una fila por pieza:
   | ID por canal | Canal y función | ICP · intención (ID) | Situación observable | Respuesta inicial | Ejemplo (hipotético rotulado o real autorizado) | Límites | CTA proporcional | Evidencia requerida | Decisión |
   - IDs: `RV-BLOG-AAAAMMDD`, `RV-RAUL-BLOG-`, `RV-LI-`, `RV-FB-`, `RV-IG-`, `RV-WEB-AAAA-MM-slug`.
   - Decisión: apto para brief, revisar o esperar, con motivo.
   - Usa el lenguaje del campo "Mensaje que funciona" y evita el de "Evitar".
5. Cierra con: intenciones cubiertas, intenciones sin cubrir y evidencia que falta.
6. Pregunta antes de guardar cualquier nota.

La firma final se define en el HTML de cada pieza. Sin promesas de resultados. La tríada del paquete es de trabajo (sombra): orienta, no decide.

## Reglas fijas
- Ejecuta desde la raíz de la bóveda: `cd "Contenido/RAUVIA/Motor de intención"`.
- Tenant por defecto: RAUVIA. Para un cliente usa `--tenant NOMBRE`. Nunca mezcles datos de dos clientes. ISEM no se consulta.
- No leas archivos completos: usa tarjetas y abre solo los fragmentos necesarios.
- Marca cada afirmación: hecho de la bóveda, evidencia web (R, sin leer), inferencia o unknown. Lo no medido es unknown, no cero.
- No publiques, no envíes ni programes nada. No expongas fórmulas, umbrales ni datos de clientes.
