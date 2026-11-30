---
name: aethryon-investigacion-cientifica
description: "Conduce una investigación con método científico: pregunta falsable, hipótesis rivales, fuentes primarias, análisis reproducible y revisión. Úsala cuando la pregunta sea técnica o científica (materiales, procesos, mercados, organización), cuando se pida revisar literatura o evidencia, o diseñar y evaluar un experimento."
---

# Investigación científica agéntica

1. **Pregunta.** Escríbela de forma que un resultado pueda contradecirla. Fija población o sistema, territorio, horizonte y fecha de corte. Clasifica la entrada con los cinco ejes.
2. **Hipótesis rivales.** Al menos dos, más la hipótesis nula. Para cada una, qué observación la refutaría. Esto se escribe **antes** de buscar.
3. **Lo que ya hay.** Skill `aethryon-buscar` (máximo 2 búsquedas) para no repetir trabajo de la bóveda.
4. **Fuentes.** Skill `aethryon-investigar-web` con propósito `analisis`. Prefiere fuentes primarias: artículos con DOI, normas, datos oficiales, documentación del fabricante. Si la pregunta exige más de diez fuentes, propone usar la skill de investigación profunda.
   - Verifica que cada cita existe: abre el DOI o la URL. Una referencia que no abre no se usa.
   - Un preprint no es un artículo revisado. Una nota de prensa sobre un artículo no es el artículo.
5. **Tabla de evidencia.** Una fila por afirmación: afirmación, fuente, fecha, tipo (O, I, R, U), grupo de procedencia, grupo causal y a qué hipótesis apoya o contradice. Cinco fuentes que repiten el mismo origen cuentan una vez. Busca activamente evidencia en contra.
6. **Análisis.** Si hay datos, escribe un script (skill `aethryon-codigo-agentico`) con semilla y huella de los datos. Reporta intervalos, no solo puntos. Dato faltante es unknown. No simules resultados de un motor ni de un experimento que no se corrió.
7. **Revisión.** Pasa las cuatro: lógica y causal, matemática, empírica y estratégica. Lista las amenazas a la validez (selección, confusión, medición, generalización). Declara que es autorrevisión.
8. **Informe**, en este orden: respuesta en una línea con su grado de certeza · qué apoya y qué contradice cada hipótesis · qué queda unknown · qué evidencia cambiaría la conclusión · siguiente experimento mínimo.
9. Si el experimento se va a correr, registra hipótesis y predicción en `hipotesis.csv` y `predicciones.csv` del tenant antes de observar. Ofrece guardar el trabajo como expediente; no lo guardes sin avisar.

Correlación no demuestra causa. Un resultado que confirma lo esperado sin registro previo no cuenta como acierto. La lente del perfil de Raúl (`ra-inv-*`, `ra-iqm-*`) aporta criterio, no evidencia.

## Reglas fijas
- Los comandos del motor se ejecutan desde `Contenido/RAUVIA/Motor de intención` (ruta relativa a la raíz de la bóveda).
- Tenant por defecto: RAUVIA. Para un cliente usa `--tenant NOMBRE`. Nunca mezcles datos de dos clientes. ISEM no se consulta en el motor.
- No leas archivos completos: usa tarjetas (`aethryon-buscar`) y abre solo los fragmentos necesarios.
- Marca cada afirmación: hecho de la bóveda, evidencia web (R, sin leer), inferencia o unknown. Lo no medido es unknown, no cero.
- No publiques, no envíes ni programes nada sin autorización explícita de Raúl. No expongas fórmulas, umbrales ni datos de clientes.
- Lo que no se ejecutó se dice. Tu revisión es autorrevisión.
- Mapa de capacidades: nota `AETHRYON/AETHRYON OS — Capacidades agénticas v0.1.md`.
