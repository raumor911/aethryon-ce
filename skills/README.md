# Skills para arquitectura (CE)

## Instalar en claude.ai (cuenta gratuita)
1. Settings → Capabilities → activa **Code execution and file creation**.
2. Customize → Skills → **+** → Upload a skill → un ZIP de `skills/zips/`.
3. Mínimo recomendado: `guia-ce`, `cotizador-ce`, `memoria-ce`. Agrega las demás según el trabajo.

Si trabajas en CAD agrega `autocad-ce` o `sketchup-ce`.

Cada quien sube sus ZIP. No se actualizan solos: si `actualizar.command` muestra un ZIP cambiado, vuelve a subirlo.
Usa chats cortos, un proyecto por chat y modelo Haiku. Claude Code no está en el plan gratuito.

## Agregar o cambiar un módulo
1. Carpeta `skills/<nombre>/` con `SKILL.md` (`name`, `description` de máximo 200 caracteres), y `scripts/`, `plantillas/`, `datos/` si hacen falta.
2. Ficha en `skills/fichas/` y renglón en el índice.
3. `python3 skills/construir.py` y `python3 -m unittest discover -s skills/pruebas`.

El motor tiene una sola copia en `forgaryon/motor/`; `construir.py` la mete en cada ZIP que la necesita.
