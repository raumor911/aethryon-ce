---
name: aethryon-entregable
description: "Convierte un análisis en un documento de trabajo con estilo RAUVIA: brief, informe, propuesta, minuta, hoja de cálculo o presentación. Úsala cuando se pida redactar, documentar o preparar un entregable para Raúl o para un cliente."
---

# Entregable de trabajo de conocimiento

1. **Encuadre en cuatro datos:** qué entregable, quién lo lee, qué decisión debe permitir y de qué ámbito es. Si falta el lector o la decisión, pregunta.
2. **Evidencia.** Skill `aethryon-buscar` para el paquete; `aethryon-investigar-web` solo si falta evidencia externa. No completes con conocimiento general sin marcarlo.
3. **Estructura RAUVIA:** la situación como la vive el lector → qué significa → la solución. La primera línea dice lo esencial. Párrafos cortos; tablas solo para comparar.
4. **Vocabulario:** claridad, estructura, capacidad, restricción, sistema, evidencia, decisión, ejecución, medición. Prohibido «innovación disruptiva», «solución 360», «llevar al siguiente nivel» y similares. Español de México, directo.
5. **Cifras.** Cada cifra lleva fuente y fecha. Precios y costos: solo los que FORGARYON calculó o los expresos en un documento vigente; se muestra el precio completo aunque exceda el presupuesto, con la brecha y alternativas de alcance. Lo que falta es unknown.
6. **Formato.**
   - Primero la nota `.md` en la bóveda, con frontmatter y `[[enlaces]]` a sus fuentes. Pregunta dónde guardarla si la carpeta no es evidente.
   - Word, Excel, PowerPoint o PDF: solo después del VoBo de Raúl sobre el `.md`, con la skill del formato.
   - Propuesta económica: parte de la plantilla de propuesta económica de RAUVIA y confirma precios vigentes.
7. **Revisión antes de entregar:** cada afirmación material tiene fuente o etiqueta (hecho, inferencia, hipótesis, unknown); no hay datos de otro cliente; no hay fórmulas ni umbrales internos en un documento para terceros. Declara autorrevisión.
8. **Entrega a Raúl**, no al destinatario. Enviar es otra acción y requiere su autorización.

Para decidir entre alternativas usa `aethryon-decision`; para calendario y briefs de contenido, `aethryon-plan-editorial`.

## Reglas fijas
- Los comandos del motor se ejecutan desde `Contenido/RAUVIA/Motor de intención` (ruta relativa a la raíz de la bóveda).
- Tenant por defecto: RAUVIA. Para un cliente usa `--tenant NOMBRE`. Nunca mezcles datos de dos clientes. ISEM no se consulta en el motor.
- No leas archivos completos: usa tarjetas (`aethryon-buscar`) y abre solo los fragmentos necesarios.
- Marca cada afirmación: hecho de la bóveda, evidencia web (R, sin leer), inferencia o unknown. Lo no medido es unknown, no cero.
- No publiques, no envíes ni programes nada sin autorización explícita de Raúl. No expongas fórmulas, umbrales ni datos de clientes.
- Lo que no se ejecutó se dice. Tu revisión es autorrevisión.
- Mapa de capacidades: nota `AETHRYON/AETHRYON OS — Capacidades agénticas v0.1.md`.
