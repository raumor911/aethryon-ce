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
  zips=$(git -c core.quotepath=off diff --name-only "$antes" "$despues" -- skills/zips)
  if [ -n "$zips" ]; then
    echo; echo "AVISO: cambiaron skills. Vuelve a subirlas en claude.ai (Customize → Skills):"; echo "$zips"
  fi
fi
