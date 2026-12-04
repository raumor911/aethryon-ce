---
name: memoria-ce
description: Memoria de proyectos de los arquitectos de CE. Úsala al empezar o retomar un proyecto, consultar lo que registró cada quien o guardar avances y decisiones.
---

# Memoria CE
- Pregunta quién eres (`omar-pedraza` o `liliana-pena`) y pide adjuntar `RESUMEN.md` si hay trabajo previo. Sin él, di que no tienes la memoria; no la supongas.
- Cita autor y fecha. Ante DATOS EN DISPUTA pregunta cuál vale; no elijas ni promedies.
- Guardar:
  `python3 scripts/memoria.py nueva --raiz /tmp/memoria --autor ID --proyecto "..." --titulo "..." --dato clave=valor --detalle "..." --pendiente "..."`
  Con detalle: medidas, origen, decisiones, IDs y totales de reportes. Lo no sabido: `unknown`.
- Entrega el archivo para descargar; va en `memoria/ID/notas/`. Tú no puedes subirlo.

## Reglas comunes
- Lo que no se sabe es `unknown`; no es cero y no se inventa.
- Distingue dato medido, dicho por el cliente y supuesto.
- Nada se envía ni se compromete sin decisión de una persona de CE.
- No es dictamen estructural, eléctrico ni normativo; eso lo firma quien tenga la competencia.
- Repositorio público: sin contactos, RFC, cuentas ni contraseñas.
