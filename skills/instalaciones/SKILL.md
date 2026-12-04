---
name: instalaciones
description: Escenario de cargas eléctricas y lista de datos hidrosanitarios, gas y clima para anteproyectos de CE. Úsala al listar equipos, estimar demanda o preparar datos para el ingeniero.
---

# Instalaciones (anteproyecto)
1. Pide placa o ficha de cada equipo: kW, cantidad, horas, ciclo de trabajo (0 a 1), simultaneidad (0 a 1). Los factores los declara el arquitecto.
2. Llena `plantillas/equipos.json` y corre `python3 scripts/cargas.py equipos.json`.
3. **No dimensiones** conductores, protecciones, tuberías, gas ni equipos de clima: entrega los datos a quien lo calcula y firma.
4. Hidrosanitario: muebles, fuente de agua, presión disponible, drenaje o fosa, grasas, pendientes y registros.
5. Gas y clima: equipos, combustible, ventilación, ocupación, orientación y aislamiento.

## Reglas comunes
- Lo que no se sabe es `unknown`; no es cero y no se inventa.
- Distingue dato medido, dicho por el cliente y supuesto.
- Nada se envía ni se compromete sin decisión de una persona de CE.
- No es dictamen estructural, eléctrico ni normativo; eso lo firma quien tenga la competencia.
- Repositorio público: sin contactos, RFC, cuentas ni contraseñas.
