#!/usr/bin/env python3
"""Crea un tenant vacío para un cliente (versión de trabajo 0.1).

Uso:
    python3 nuevo_tenant.py --tenant CE --nombre "Creativos Espacios" --ruta "creativos espacios" --ruta "case-004"
    python3 nuevo_tenant.py --tenant ACME --nombre "Acme" --ruta "memoria/clientes/acme" --simular

Qué hace:
- Crea tenants/<ID>/ con la misma estructura que el tenant de referencia (RAUVIA): carpetas,
  config.json, archivos CSV solo con encabezado y un README.md.
- Copia estructura y vocabulario, nunca datos. Se transfieren patrones, no contenido.
- Declara en config.json las rutas de la bóveda que pertenecen al cliente (rutas_ambito).
  El buscador usa esas rutas para que lo de un cliente no aparezca en otro.
- Registra la línea base de la autocalibración, para que el primer dato real pregunte antes de recalcular.

Qué no hace:
- No crea un tenant que ya existe ni lo sobrescribe.
- No crea tenants para ISEM: ese ámbito no se registra en el motor.
- No carga ICP, intenciones, procesos ni productos: eso lo declara Raúl o el cliente, con fuente.
- No autoriza ninguna acción externa.
"""
import argparse
import csv
import json
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

BASE = Path(__file__).resolve().parent
TENANTS = BASE / "tenants"
VERSION = "0.1.0"
CSV_RAIZ = ["fuentes.csv", "hipotesis.csv", "intenciones.csv", "piezas.csv", "predicciones.csv", "relaciones.csv", "resultados.csv"]
CSV_AJUSTE = ["aprobaciones.csv"]
CARPETAS = ["ajuste", "busqueda/planes", "colas", "evidencia", "gsc", "procesos", "productos", "referencias", "salidas", "triada"]
CLAVES_VOCABULARIO = ["zona_horaria", "unidad_de_decision", "tipos_intencion", "tipos_intencion_especiales",
                      "niveles_madurez", "estados_pieza", "tipos_observacion"]
EVENTOS_COLS = ["caso", "actividad", "inicio", "fin", "ejecutor", "tipo_ejecutor", "resultado", "tipo", "fuente"]


def encabezado(path):
    with path.open(encoding="utf-8-sig", newline="") as fh:
        return next(csv.reader(fh), [])


def readme(tid, nombre, rutas, hoy, ref):
    lista = "\n".join(f"- `{r}`" for r in rutas)
    return f"""---
tipo: entidad
estado: borrador
version: 0.1.0
fecha_corte: {hoy}
fuente_url:
procedencia: conversación
ambito: "RAUVIA/cliente:{nombre}"
relacionado: ["[[AETHRYON OS — Capacidades agénticas v0.1]]", "[[AETHRYON OS — Analizador de procesos v0.1]]", "[[AETHRYON OS — Autocalibración por enlaces v0.5]]"]
tags: [rauvia/motor, rauvia/tenant]
---

# Tenant {tid} · {nombre}

> **Esencial:** espacio aislado de {nombre} dentro del motor. Creado el {hoy} con `nuevo_tenant.py` v{VERSION}, **vacío**: tiene la estructura del tenant {ref}, sin datos. Nada de aquí se usa en otro cliente.

## Qué pertenece a este tenant

Rutas de la bóveda que el buscador trata como de este cliente (`rutas_ambito` en `config.json`):

{lista}

Con `--tenant {tid}` el buscador ve lo de RAUVIA y lo de este cliente. Sin esa opción, lo de este cliente no aparece.

## Qué hay cargado

| Elemento | Estado |
|---|---|
| ICP y necesidades (`icp_necesidades.json`, `icp_validos`) | Vacío. Se declaran con fuente |
| Intenciones, piezas, fuentes, hipótesis, predicciones | Solo encabezados |
| Procesos (`procesos/<proceso>/eventos.csv`) | Ninguno |
| Productos (`productos/<ID>/producto.json`) | Ninguno |
| Evidencia web, Search Console, tríada | Ninguno |
| Confidencialidad | `unknown` en `config.json`; confirmar antes de cargar datos |

## Qué se puede ejecutar ya

```bash
python3 aethryon_buscar.py buscar "palabras clave" --tenant {tid}
```

```bash
python3 analizador_procesos.py --tenant {tid}
```

```bash
python3 autocal_enlaces.py --tenant {tid} --estado
```

Los cálculos de intención, referencia, tríada y calibración necesitan datos de este cliente. Sin ellos se detienen o entregan `unknown`; no se rellenan con datos de {ref}.

## Reglas

1. Un dato de este cliente no se copia a otro tenant. Se transfieren patrones, no contenido.
2. Ejecutores y responsables se capturan como rol, no como nombre de persona.
3. Lo que falta es `unknown`, no cero.
4. El vocabulario y las reglas de cobertura se heredaron de {ref} como punto de partida: revisarlos antes de usarlos.
5. Ninguna acción externa sin autorización explícita de Raúl.
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tenant", required=True, help="identificador corto en mayúsculas, p. ej. CE")
    ap.add_argument("--nombre", required=True, help="nombre del cliente")
    ap.add_argument("--ruta", action="append", default=[], help="fragmento de ruta de la bóveda que pertenece al cliente (repetible)")
    ap.add_argument("--referencia", default="RAUVIA", help="tenant del que se copia la estructura")
    ap.add_argument("--simular", action="store_true", help="muestra lo que haría, sin escribir")
    a = ap.parse_args()

    tid = a.tenant.strip()
    if not re.fullmatch(r"[A-Z][A-Z0-9_]{1,15}", tid):
        sys.exit("El identificador debe tener de 2 a 16 caracteres: mayúsculas, dígitos o guion bajo, y empezar con letra.")
    if tid == a.referencia:
        sys.exit("El tenant de referencia no se recrea.")
    todo = " ".join([tid, a.nombre] + a.ruta).lower()
    if "isem" in todo:
        sys.exit("ISEM no se registra en el motor. No se creó nada.")
    ref = TENANTS / a.referencia
    if not (ref / "config.json").exists():
        sys.exit(f"No existe el tenant de referencia {a.referencia}.")
    tdir = TENANTS / tid
    if tdir.exists():
        sys.exit(f"El tenant {tid} ya existe. No se sobrescribe.")
    rutas = []
    for r in a.ruta + [f"tenants/{tid.lower()}/"]:
        r = r.strip().lower()
        if len(r) < 4:
            sys.exit(f"Ruta demasiado corta para ser segura: «{r}».")
        if r not in rutas:
            rutas.append(r)
    for otro in sorted(TENANTS.glob("*/config.json")):
        ajenas = json.loads(otro.read_text(encoding="utf-8")).get("rutas_ambito", [])
        choque = [(r, x) for r in rutas for x in ajenas if r in x or x in r]
        if choque:
            sys.exit(f"Las rutas chocan con el tenant {otro.parent.name}: {choque}. No se creó nada.")

    hoy = date.today().isoformat()
    cfg_ref = json.loads((ref / "config.json").read_text(encoding="utf-8"))
    cfg = {"tenant": tid, "nombre": a.nombre, "ambito": f"RAUVIA/cliente:{a.nombre}", "fecha_corte": hoy,
           "estado": "propuesta", "aprobacion": "pendiente (Raúl Morales)",
           "creado_con": f"nuevo_tenant.py {VERSION}", "estructura_copiada_de": a.referencia,
           "rutas_ambito": rutas, "confidencialidad": "unknown",
           "icp_validos": [], "icp_nombres": {}}
    for k in CLAVES_VOCABULARIO:
        if k in cfg_ref:
            cfg[k] = cfg_ref[k]
    cfg["reglas_cobertura"] = cfg_ref.get("reglas_cobertura", [])
    cfg["nota_herencia"] = f"Vocabulario y reglas de cobertura heredados de {a.referencia} como punto de partida; revisar antes de usar."
    cfg["exclusiones"] = ["No se cargan datos de otros tenants.",
                          "No se cargan nombres de personas: ejecutores y responsables se capturan como rol.",
                          "No se ejecutan búsquedas ni consultas por sí solo: el motor solo lee datos."]
    enlaces = json.loads((BASE / "enlaces.json").read_text(encoding="utf-8"))
    version = {"motor": "AETHRYON autocalibrable (versión de trabajo)", "version": enlaces.get("version", "0.0.0"),
               "estado": "sombra", "fecha": hoy, "pesos_en_decision": 0, "cambios_aprobados": [],
               "regla": "un cambio entra en producción solo con fila en aprobaciones.csv",
               "responsable_humano": "Raúl Morales", "revision_independiente": "pendiente"}

    plan = [f"carpeta {tdir.relative_to(BASE)}/"] + [f"carpeta {c}/" for c in CARPETAS]
    plan += ["config.json", "icp_necesidades.json (lista vacía)", "README.md", "ajuste/version.json"]
    plan += [f"{c} (solo encabezado)" for c in CSV_RAIZ] + [f"ajuste/{c} (solo encabezado)" for c in CSV_AJUSTE]
    if a.simular:
        print(f"SIMULACIÓN · tenant {tid} · {a.nombre}\nRutas del cliente: {rutas}\nSe crearía:")
        print("\n".join("  - " + p for p in plan))
        return

    for c in CARPETAS:
        (tdir / c).mkdir(parents=True, exist_ok=True)
    (tdir / "config.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (tdir / "icp_necesidades.json").write_text("[]\n", encoding="utf-8")
    (tdir / "ajuste" / "version.json").write_text(json.dumps(version, ensure_ascii=False, indent=2), encoding="utf-8")
    for nombre, origen in [(c, ref / c) for c in CSV_RAIZ] + [(f"ajuste/{c}", ref / "ajuste" / c) for c in CSV_AJUSTE]:
        cols = encabezado(origen) if origen.exists() else []
        if not cols:
            print(f"  aviso: {origen.name} no existe en {a.referencia}; se omite")
            continue
        with (tdir / nombre).open("w", encoding="utf-8", newline="") as fh:
            csv.writer(fh).writerow(cols)
    (tdir / "README.md").write_text(readme(tid, a.nombre, rutas, hoy, a.referencia), encoding="utf-8")

    r = subprocess.run([sys.executable, str(BASE / "autocal_enlaces.py"), "--tenant", tid], capture_output=True, text=True)
    print(f"Tenant {tid} creado en {tdir.relative_to(BASE)}/ (vacío; estructura de {a.referencia}).")
    print("  " + (r.stdout.strip() or r.stderr.strip()))
    print("Siguiente paso:")
    print("  python3 aethryon_buscar.py indexar        # aplica las rutas del cliente al buscador")
    print(f"  revisar tenants/{tid}/README.md y confirmar confidencialidad antes de cargar datos")
    print(f"  columnas de un registro de proceso: {', '.join(EVENTOS_COLS)}")


if __name__ == "__main__":
    sys.exit(main())
