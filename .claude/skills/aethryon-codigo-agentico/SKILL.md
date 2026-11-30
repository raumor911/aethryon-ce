---
name: aethryon-codigo-agentico
description: "Escribe, prueba e integra código determinista para los motores (cálculos, analizadores, adaptadores, integraciones). Úsala cuando se pida programar, automatizar un cálculo, corregir un script del motor o construir una herramienta para un flujo."
---

# Código agéntico

1. **Contrato antes del código.** Escribe en cinco líneas: entrada, salida, reglas, casos límite y criterio de aceptación. Si falta uno, pregunta.
2. **Dónde vive.**
   - Scripts del motor: `Contenido/RAUVIA/Motor de intención/`, Python estándar, con `--tenant`.
   - Paquetes de FORGARYON y SPEKTR: no se editan en la bóveda. Trabaja en una copia fuera de iCloud y propone la versión nueva.
   - Proyectos con git: fuera de iCloud. No crees un repositorio dentro de la bóveda.
3. **Prueba antes de integrar**, en el scratchpad, con datos sintéticos marcados como tales:
   - caso normal con resultado conocido de antemano,
   - entrada vacía, columnas faltantes y fechas ilegibles,
   - denominador cero,
   - dos corridas seguidas con la misma salida.
4. **Reglas de cálculo.** Dato faltante es `None` y se imprime `unknown`; nunca cero. Dinero con decimales exactos, sin mezclar monedas. Azar siempre con semilla registrada. Umbrales como constantes con nombre, declarados como hipótesis.
5. **Sin sorpresas.** Sin dependencias nuevas, sin red y sin escribir fuera del tenant, salvo aprobación. Código de terceros o de un ZIP se corre con `python3 -I` en una carpeta aparte.
6. **Integración.** Si el script lee fuentes que cambian, añade su enlace en `enlaces.json` y comprueba que `python3 autocal_enlaces.py --tenant RAUVIA --estado` responde igual que antes. Documenta en una nota: qué hace, cómo se ejecuta, qué se probó y qué no.
7. **Entrega.** Muestra la salida real de las pruebas. Di qué no se probó. No despliegues, no subas código ni programes ejecuciones sin autorización.

No cambies fórmulas, pesos ni compuertas del núcleo: eso requiere versión, conjunto de calibración y aprobación. Un script nuevo corre en sombra hasta que Raúl lo promueva.

## Reglas fijas
- Los comandos del motor se ejecutan desde `Contenido/RAUVIA/Motor de intención` (ruta relativa a la raíz de la bóveda).
- Tenant por defecto: RAUVIA. Para un cliente usa `--tenant NOMBRE`. Nunca mezcles datos de dos clientes. ISEM no se consulta en el motor.
- No leas archivos completos: usa tarjetas (`aethryon-buscar`) y abre solo los fragmentos necesarios.
- Marca cada afirmación: hecho de la bóveda, evidencia web (R, sin leer), inferencia o unknown. Lo no medido es unknown, no cero.
- No publiques, no envíes ni programes nada sin autorización explícita de Raúl. No expongas fórmulas, umbrales ni datos de clientes.
- Lo que no se ejecutó se dice. Tu revisión es autorrevisión.
- Mapa de capacidades: nota `AETHRYON/AETHRYON OS — Capacidades agénticas v0.1.md`.
