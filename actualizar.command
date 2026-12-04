#!/bin/bash
# Doble clic (Mac) para traer la última versión desde GitHub. No sube nada.
cd "$(dirname "$0")" || exit 1
antes=$(git rev-parse HEAD)
if ! git pull --ff-only; then
  echo; echo "NO SE ACTUALIZÓ. Hay cambios locales que chocan con GitHub. No se borró nada: pide ayuda."
  exit 1
fi
despues=$(git rev-parse HEAD)
if [ "$antes" = "$despues" ]; then echo "Ya estaba al día."; else
  echo; echo "Archivos que cambiaron:"; git -c core.quotepath=off diff --name-status "$antes" "$despues"
  if ! git diff --quiet "$antes" "$despues" -- haiku/cotizador-ce.zip; then
    echo; echo "AVISO: cambió la skill. Vuelve a subir haiku/cotizador-ce.zip en claude.ai (Customize → Skills)."
  fi
fi
