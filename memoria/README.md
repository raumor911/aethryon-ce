# Memoria compartida de arquitectura

Cada quien escribe solo en su carpeta y lee las dos. Una nota por archivo: así no chocan.

- [Omar Pedraza](omar-pedraza/README.md)
- [Liliana Peña](liliana-pena/README.md)

> **El repositorio es público.** Cualquiera en internet puede leer estas notas. Sin correos, teléfonos, RFC, cuentas ni contraseñas. El revisor detecta patrones comunes, **no** nombres de clientes ni precios negociados: eso lo cuidas tú.

## Día a día
1. **Antes de trabajar:** doble clic en `sincronizar-omar.command` o `sincronizar-liliana.command` (Windows: `python memoria/sincronizar.py omar-pedraza` o `liliana-pena`).
2. En claude.ai, adjunta `memoria/RESUMEN.md` al chat: trae las notas de ambos.
3. **Al terminar:** pide «guarda esto en mi memoria». Claude te entrega un archivo `.md`.
4. Ponlo en `memoria/<tu-carpeta>/notas/` y sincroniza otra vez.

Sin Claude, desde la carpeta del repositorio:
```bash
python3 skills/memoria-ce/scripts/memoria.py nueva --autor liliana-pena --proyecto "Nombre" --titulo "Medidas" --dato largo-m=6.05 --detalle "Qué se midió y cómo"
```

## Cuando no coinciden
Si ambos dan valores distintos del mismo dato en el mismo proyecto, la consulta lo marca **EN DISPUTA** y muestra los dos. No se promedia. Para resolver, quien deba corregir escribe una nota nueva con el valor confirmado. Las notas anteriores no se borran.

Usen el **mismo nombre de proyecto** y las mismas claves (`largo-m`, `ancho-m`, `acabado`); si no, no se detecta la disputa.

## Requisito para subir
Cada arquitecto necesita cuenta de GitHub, ser colaborador del repositorio y tener git con sesión iniciada (GitHub Desktop es lo más simple). Sin eso puede leer, y enviar sus notas a quien administra el repositorio.

Volver a [[INICIO]] · [[Skill — Memoria]].
