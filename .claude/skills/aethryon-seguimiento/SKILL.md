---
name: aethryon-seguimiento
description: Da seguimiento periódico a intenciones, consultas y evidencia de un ICP y detecta novedades. Úsala para revisiones semanales o mensuales y cuando llegue un export nuevo de Search Console.
---

# Seguimiento

1. `python3 aethryon_buscar.py plan --icp N --proposito seguimiento` (repite las consultas ya usadas, para comparar).
2. Skill `aethryon-investigar-web` con esas consultas. La ingesta reporta cuántas son nuevas y cuántas repetidas.
3. `python3 aethryon_buscar.py estado` y `python3 autocal_enlaces.py --tenant RAUVIA`.
4. Reporta en cinco líneas: novedades (fuentes nuevas), lo que no cambió, detonadores pendientes, predicciones vencidas y siguiente fecha.
5. Si hay detonador, muestra al usuario la pregunta y los dos comandos. No aceptes ni rechaces por él.

No compares series con configuraciones distintas. Ausencia de dato no es señal negativa.

## Reglas fijas
- Ejecuta desde la raíz de la bóveda: `cd "Contenido/RAUVIA/Motor de intención"`.
- Tenant por defecto: RAUVIA. Para un cliente usa `--tenant NOMBRE`. Nunca mezcles datos de dos clientes. ISEM no se consulta.
- No leas archivos completos: usa tarjetas y abre solo los fragmentos necesarios.
- Marca cada afirmación: hecho de la bóveda, evidencia web (R, sin leer), inferencia o unknown. Lo no medido es unknown, no cero.
- No publiques, no envíes ni programes nada. No expongas fórmulas, umbrales ni datos de clientes.
