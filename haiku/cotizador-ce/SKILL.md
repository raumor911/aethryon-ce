---
name: cotizador-ce
description: Preliminares de arquitectura y contenedores de Creativos Espacios con el motor FORGARYON. Úsala al cotizar, presupuestar o estimar puertas, ventanas, refuerzos, instalaciones o contenedores.
---

# Cotizador CE

Tú capturas datos. El script calcula. **Nunca calcules ni inventes precios tú.**

## Pasos
1. Pide en un solo mensaje lo que falte: descripción, medidas, municipio y estado, indirectos %, financiamiento MXN, riesgo MXN, IVA %, presupuesto del cliente (opcional). Si algo de dinero no se sabe, pregunta; no pongas 0 por tu cuenta.
2. Busca cada concepto, uno por uno:
   `python3 scripts/cotizar.py buscar "puerta abatible"`
   Muestra al arquitecto el ID elegido y su unidad. Si dudas entre dos, pregunta.
3. Crea el pedido: `python3 scripts/cotizar.py plantilla /tmp/pedido.json` y llénalo.
   - `cantidad` en la unidad del ID. `origen_cantidad`: de dónde salió el número.
   - Lo que no tenga ID va en `faltantes`. Deja `faltantes` vacío (`[]`) si no hay.
4. `python3 scripts/cotizar.py calcular /tmp/pedido.json`
5. **Copia el reporte completo, sin cambiar cifras ni quitar avisos.** Si dice NO SE CALCULÓ, haz las preguntas que enumera.

## Reglas
- Prefiere IDs `APU-` (costo directo, pasan por el motor). Los `CE-` son precios de venta históricos.
- No cobres el mismo concepto como `APU-` y como `CE-`.
- Es un preliminar: no es cotización final, dictamen estructural ni cumplimiento normativo.
- No envíes nada a clientes. No pidas teléfonos, correos ni RFC.
- Si no puedes ejecutar código, dilo y detente. No simules resultados.

## Memoria de los arquitectos (Omar Pedraza y Liliana Peña)
- Al empezar, pregunta quién eres (`omar-pedraza` o `liliana-pena`) y pide adjuntar `RESUMEN.md` si hay trabajo previo. Sin él, di que no tienes la memoria; no la supongas.
- Cita autor y fecha. Si hay DATOS EN DISPUTA que afecten el preliminar, pregunta cuál vale; no elijas ni promedies.
- Cuando pidan guardar:
  `python3 scripts/memoria.py nueva --raiz /tmp/memoria --autor ID --proyecto "..." --titulo "..." --dato clave=valor --detalle "..." --pendiente "..."`
  Incluye todo lo dicho con detalle: medidas, origen de cada dato, decisiones, IDs usados y totales del reporte. Lo no sabido va como `unknown`.
- Entrega el archivo creado para descargar y di que va en `memoria/ID/notas/`. Tú no puedes subirlo.
- El repositorio es público: nunca guardes contactos, RFC, cuentas ni contraseñas.
