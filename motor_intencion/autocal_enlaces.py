#!/usr/bin/env python3
"""Autocalibración por enlaces (v0.5): detecta cambios en las fuentes, pregunta y registra la decisión.

Uso:
    python3 autocal_enlaces.py --tenant RAUVIA            # detectar cambios y preguntar
    python3 autocal_enlaces.py --todos                    # detectar en todos los tenants
    python3 autocal_enlaces.py --tenant RAUVIA --estado   # ver detonadores pendientes
    python3 autocal_enlaces.py --tenant RAUVIA --decidir DET-20261109-01 \
        --decision aceptar|rechazar --por "Nombre" --motivo "texto"

Reglas:
  - Un cambio en una fuente enlazada genera un detonador con qué cambió, qué indicadores afecta
    y la mejora de precisión estimada. No se recalcula nada sin una decisión.
  - aceptar: ejecuta solo los cálculos enlazados, actualiza el manifiesto y sube la versión.
  - rechazar: no se recalcula; el cambio queda declinado y no se vuelve a preguntar por él.
  - Detonadores y decisiones se guardan en bitácoras de solo agregar, por tenant.
Solo biblioteca estándar de Python.
"""
import argparse
import csv
import hashlib
import json
import math
import subprocess
import sys
from datetime import date, datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent
TENANTS = BASE / "tenants"
DET_COLS = ["id", "fecha_hora", "tenant", "enlace", "archivo", "tipo_cambio", "hash_anterior", "hash_nuevo",
            "filas_antes", "filas_despues", "n_antes", "n_despues", "precision_estimada", "indicadores", "calculos"]
DEC_COLS = ["id_detonador", "fecha_hora", "decision", "decidido_por", "motivo", "version_antes", "version_despues",
            "calculos_ejecutados", "resultado"]


def leer_csv(path):
    if not path.exists() or path.stat().st_size == 0:
        return []
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def agregar(path, cols, filas):
    nuevo = not path.exists() or path.stat().st_size == 0
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        if nuevo:
            w.writeheader()
        w.writerows(filas)


def info_archivo(path, n_col=None):
    datos = path.read_bytes()
    h = hashlib.sha256(datos).hexdigest()[:16]
    filas, n = "", ""
    if path.suffix == ".csv":
        try:
            rows = list(csv.DictReader(datos.decode("utf-8").splitlines()))
            filas = len(rows)
            if n_col and rows and n_col in rows[0]:
                n = sum(float(str(r[n_col]).replace(",", ".") or 0) for r in rows)
        except (UnicodeDecodeError, ValueError):
            pass
    return {"hash": h, "filas": filas, "n": n}


def escanear(tdir, enlaces):
    actual = {}
    for e in enlaces["enlaces"]:
        for patron in e["patrones"]:
            for p in sorted(tdir.glob(patron)):
                if not p.is_file():
                    continue
                rel = p.relative_to(tdir).as_posix()
                n_col = e.get("n_columna") if p.name == e.get("n_archivo") else None
                actual[rel] = dict(info_archivo(p, n_col), enlace=e["id"])
    return actual


def precision(n_antes, n_despues, f_antes, f_despues):
    try:
        a, d = float(n_antes), float(n_despues)
        if a > 0 and d > 0:
            return f"observaciones {a:g} → {d:g}; ancho de intervalo estimado ×{math.sqrt(a / d):.2f}"
    except (TypeError, ValueError):
        pass
    if f_antes != "" and f_despues != "":
        return f"filas {f_antes} → {f_despues}; efecto en precisión no estimable sin recalcular"
    return "no estimable"


def pendientes(tdir):
    det = leer_csv(tdir / "ajuste" / "detonadores.csv")
    decididos = {d["id_detonador"] for d in leer_csv(tdir / "ajuste" / "decisiones.csv")}
    return [d for d in det if d["id"] not in decididos]


def detectar(tenant, enlaces):
    tdir = TENANTS / tenant
    aj = tdir / "ajuste"
    man_path = aj / "manifiesto.json"
    actual = escanear(tdir, enlaces)
    ahora = datetime.now().strftime("%Y-%m-%d %H:%M")
    if not man_path.exists():
        aj.mkdir(parents=True, exist_ok=True)
        man = {"registrado_el": ahora, "calibrado": {k: {x: v[x] for x in ("hash", "filas", "n")} for k, v in actual.items()}, "declinado": {}}
        man_path.write_text(json.dumps(man, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"[{tenant}] Línea base registrada: {len(actual)} archivos enlazados. Sin detonador.")
        return
    man = json.loads(man_path.read_text(encoding="utf-8"))
    cal, dec = man["calibrado"], man.get("declinado", {})
    ya = {(d["archivo"], d["hash_nuevo"]) for d in pendientes(tdir)}
    por_id = {e["id"]: e for e in enlaces["enlaces"]}
    cambios = []
    for rel, inf in actual.items():
        previo = cal.get(rel)
        if previo and previo["hash"] == inf["hash"]:
            continue
        if dec.get(rel) == inf["hash"] or (rel, inf["hash"]) in ya:
            continue
        cambios.append((rel, "modificado" if previo else "nuevo", previo or {"hash": "", "filas": "", "n": ""}, inf))
    for rel, previo in cal.items():
        if rel not in actual and dec.get(rel) != "ELIMINADO" and (rel, "ELIMINADO") not in ya:
            enlace = next((e["id"] for e in enlaces["enlaces"] if any(Path(rel).match(p) for p in e["patrones"])), "desconocido")
            cambios.append((rel, "eliminado", previo, {"hash": "ELIMINADO", "filas": "", "n": "", "enlace": enlace}))
    if not cambios:
        pend = pendientes(tdir)
        print(f"[{tenant}] Sin cambios nuevos. Detonadores pendientes de decisión: {len({p['id'] for p in pend})}.")
        return
    hoy = date.today().strftime("%Y%m%d")
    usados = {d["id"] for d in leer_csv(aj / "detonadores.csv")}
    k = 1
    while f"DET-{hoy}-{k:02d}" in usados:
        k += 1
    det_id = f"DET-{hoy}-{k:02d}"
    filas = []
    for rel, tipo, previo, inf in cambios:
        e = por_id.get(inf["enlace"], {"indicadores": [], "calculos": []})
        filas.append({"id": det_id, "fecha_hora": ahora, "tenant": tenant, "enlace": inf["enlace"], "archivo": rel,
                      "tipo_cambio": tipo, "hash_anterior": previo["hash"], "hash_nuevo": inf["hash"],
                      "filas_antes": previo["filas"], "filas_despues": inf["filas"],
                      "n_antes": previo["n"], "n_despues": inf["n"],
                      "precision_estimada": precision(previo["n"], inf["n"], previo["filas"], inf["filas"]),
                      "indicadores": "; ".join(e["indicadores"]), "calculos": "; ".join(e["calculos"])})
    agregar(aj / "detonadores.csv", DET_COLS, filas)
    print(f"[{tenant}] DETONADOR {det_id}: {len(filas)} cambio(s) en fuentes enlazadas.")
    for f in filas:
        print(f"  - {f['archivo']} ({f['tipo_cambio']}; enlace {f['enlace']})")
        print(f"      afecta: {f['indicadores']}")
        print(f"      precisión: {f['precision_estimada']}")
    print("  ¿Actualizar la autocalibración con estos cambios? No se recalcula nada hasta decidir:")
    print(f"    python3 autocal_enlaces.py --tenant {tenant} --decidir {det_id} --decision aceptar --por \"NOMBRE\" --motivo \"...\"")
    print(f"    python3 autocal_enlaces.py --tenant {tenant} --decidir {det_id} --decision rechazar --por \"NOMBRE\" --motivo \"...\"")


def decidir(tenant, det_id, decision, por, motivo, enlaces):
    tdir = TENANTS / tenant
    aj = tdir / "ajuste"
    filas = [d for d in leer_csv(aj / "detonadores.csv") if d["id"] == det_id]
    if not filas:
        sys.exit(f"No existe el detonador {det_id} en {tenant}.")
    if any(d["id_detonador"] == det_id for d in leer_csv(aj / "decisiones.csv")):
        sys.exit(f"{det_id} ya tiene una decisión registrada.")
    if not por.strip():
        sys.exit("Falta --por: la decisión debe tener un responsable humano.")
    man_path = aj / "manifiesto.json"
    man = json.loads(man_path.read_text(encoding="utf-8"))
    ver_path = aj / "version.json"
    ver = json.loads(ver_path.read_text(encoding="utf-8")) if ver_path.exists() else {"version": "0.0.0"}
    v_antes = ver["version"]
    ahora = datetime.now().strftime("%Y-%m-%d %H:%M")
    reg = {"id_detonador": det_id, "fecha_hora": ahora, "decision": decision, "decidido_por": por, "motivo": motivo,
           "version_antes": v_antes, "version_despues": v_antes, "calculos_ejecutados": "", "resultado": ""}

    if decision == "rechazar":
        for f in filas:
            man.setdefault("declinado", {})[f["archivo"]] = f["hash_nuevo"]
        man_path.write_text(json.dumps(man, ensure_ascii=False, indent=2), encoding="utf-8")
        reg["resultado"] = "sin recalcular; cambio declinado"
        agregar(aj / "decisiones.csv", DEC_COLS, [reg])
        print(f"[{tenant}] {det_id} rechazado por {por}. No se recalculó nada. Versión vigente: {v_antes}.")
        return

    # aceptar: las fuentes deben seguir como cuando se preguntó
    actual = escanear(tdir, enlaces)
    for f in filas:
        h = actual.get(f["archivo"], {"hash": "ELIMINADO"})["hash"]
        if h != f["hash_nuevo"]:
            sys.exit(f"{f['archivo']} cambió después del detonador. Ejecuta la detección de nuevo.")
    necesarios = {c.strip() for f in filas for c in f["calculos"].split(";") if c.strip()}
    orden = [c for c in enlaces["orden_calculos"] if c in necesarios and (BASE / c).exists()]
    errores = []
    for c in orden:
        r = subprocess.run([sys.executable, str(BASE / c), "--tenant", tenant], capture_output=True, text=True)
        print(f"  {c}: {'ok' if r.returncode == 0 else 'ERROR'}")
        if r.returncode != 0:
            errores.append(f"{c}: {(r.stderr or r.stdout).strip().splitlines()[-1] if (r.stderr or r.stdout).strip() else 'error'}")
            break
    reg["calculos_ejecutados"] = "; ".join(orden)
    if errores:
        reg["resultado"] = "error; manifiesto y versión sin cambios: " + " | ".join(errores)
        agregar(aj / "decisiones.csv", DEC_COLS, [reg])
        print(f"[{tenant}] {det_id} aceptado, pero un cálculo falló. Nada se promovió. {errores[0]}")
        return
    for f in filas:
        if f["hash_nuevo"] == "ELIMINADO":
            man["calibrado"].pop(f["archivo"], None)
        else:
            a = actual[f["archivo"]]
            man["calibrado"][f["archivo"]] = {"hash": a["hash"], "filas": a["filas"], "n": a["n"]}
        man.get("declinado", {}).pop(f["archivo"], None)
    man_path.write_text(json.dumps(man, ensure_ascii=False, indent=2), encoding="utf-8")
    p = v_antes.split(".")
    v_despues = ".".join(p[:2] + [str(int(p[2]) + 1)]) if len(p) == 3 and p[2].isdigit() else v_antes + ".1"
    ver.update({"version": v_despues, "fecha": date.today().isoformat()})
    ver_path.write_text(json.dumps(ver, ensure_ascii=False, indent=2), encoding="utf-8")
    hist = aj / "historial.csv"
    cols = ["fecha", "version_anterior", "version_nueva", "cambio", "estado", "huella_predicciones", "aprobado_por"]
    pred = tdir / "predicciones.csv"
    huella = hashlib.sha256(pred.read_bytes()).hexdigest()[:16] if pred.exists() else ""
    agregar(hist, cols, [{"fecha": date.today().isoformat(), "version_anterior": v_antes, "version_nueva": v_despues,
                          "cambio": f"recalibración por {det_id} ({', '.join(sorted({f['enlace'] for f in filas}))})",
                          "estado": ver.get("estado", "sombra"), "huella_predicciones": huella, "aprobado_por": por}])
    reg.update({"version_despues": v_despues, "resultado": "recalibrado"})
    agregar(aj / "decisiones.csv", DEC_COLS, [reg])
    print(f"[{tenant}] {det_id} aceptado por {por}. Versión {v_antes} → {v_despues}.")


def estado(tenant):
    pend = pendientes(TENANTS / tenant)
    ids = sorted({p["id"] for p in pend})
    print(f"[{tenant}] Detonadores pendientes: {len(ids)}")
    for i in ids:
        for p in [x for x in pend if x["id"] == i]:
            print(f"  {i} · {p['fecha_hora']} · {p['archivo']} ({p['tipo_cambio']}) · {p['precision_estimada']}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tenant")
    ap.add_argument("--todos", action="store_true")
    ap.add_argument("--estado", action="store_true")
    ap.add_argument("--decidir")
    ap.add_argument("--decision", choices=["aceptar", "rechazar"])
    ap.add_argument("--por", default="")
    ap.add_argument("--motivo", default="")
    a = ap.parse_args()
    enlaces = json.loads((BASE / "enlaces.json").read_text(encoding="utf-8"))
    tenants = sorted(p.name for p in TENANTS.iterdir() if p.is_dir()) if a.todos else [a.tenant]
    if not tenants or tenants == [None]:
        sys.exit("Indica --tenant NOMBRE o --todos.")
    for t in tenants:
        if not (TENANTS / t).is_dir():
            sys.exit(f"No existe el tenant {t}.")
        if a.decidir:
            if not a.decision:
                sys.exit("Falta --decision aceptar|rechazar.")
            decidir(t, a.decidir, a.decision, a.por, a.motivo, enlaces)
        elif a.estado:
            estado(t)
        else:
            detectar(t, enlaces)
    return 0


if __name__ == "__main__":
    sys.exit(main())
