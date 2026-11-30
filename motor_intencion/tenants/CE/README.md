---
tipo: entidad
estado: borrador
version: 0.1.0
fecha_corte: 2026-11-10
fuente_url:
procedencia: conversación
ambito: "RAUVIA/cliente:Creativos Espacios"
relacionado: ["[[AETHRYON OS — Capacidades agénticas v0.1]]", "[[AETHRYON OS — Analizador de procesos v0.1]]", "[[AETHRYON OS — Autocalibración por enlaces v0.5]]"]
tags: [rauvia/motor, rauvia/tenant]
---

# Tenant CE · Creativos Espacios

> **Esencial:** espacio aislado de Creativos Espacios dentro del motor. Creado el 2026-11-10 con `nuevo_tenant.py` v0.1.0, **vacío**: tiene la estructura del tenant RAUVIA, sin datos. Nada de aquí se usa en otro cliente.

## Qué pertenece a este tenant

Rutas de la bóveda que el buscador trata como de este cliente (`rutas_ambito` en `config.json`):

- `creativos espacios`
- `case-004`
- `tenants/ce/`

Con `--tenant CE` el buscador ve lo de RAUVIA y lo de este cliente. Sin esa opción, lo de este cliente no aparece.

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
python3 aethryon_buscar.py buscar "palabras clave" --tenant CE
```

```bash
python3 analizador_procesos.py --tenant CE
```

```bash
python3 autocal_enlaces.py --tenant CE --estado
```

Los cálculos de intención, referencia, tríada y calibración necesitan datos de este cliente. Sin ellos se detienen o entregan `unknown`; no se rellenan con datos de RAUVIA.

## Reglas

1. Un dato de este cliente no se copia a otro tenant. Se transfieren patrones, no contenido.
2. Ejecutores y responsables se capturan como rol, no como nombre de persona.
3. Lo que falta es `unknown`, no cero.
4. El vocabulario y las reglas de cobertura se heredaron de RAUVIA como punto de partida: revisarlos antes de usarlos.
5. Ninguna acción externa sin autorización explícita de Raúl.
