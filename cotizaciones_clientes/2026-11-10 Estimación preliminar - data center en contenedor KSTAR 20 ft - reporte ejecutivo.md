---
tipo: expediente
estado: borrador
version: 0.1.0
fecha_corte: 2026-11-10
fuente_url: https://www.kstar.com/solution/detail/data-center-container.html
procedencia: web
ambito: RAUVIA/cliente:Creativos Espacios
relacionado: ["[[2026-11-10 Estimación preliminar - data center en contenedor KSTAR 20 ft - detalle]]"]
tags: [expedientes/presupuesto, ambito/cliente-ce]
---

# Reporte ejecutivo: data center en contenedor (referencia KSTAR)

## Qué se estimó
Un contenedor de 20 pies para data center, con racks de servidores y baterías de respaldo, sin servidores, sin extinción de incendios, sin distribución eléctrica y sin aire acondicionado, según el alcance que pidió Raúl.

## Resultado
- **Total parcial con IVA: $297,394.76 MXN.**
- Incluye contenedor, maniobra, corte y 6 racks 42U. No incluye baterías, UPS ni monitoreo, porque no tienen precio confiable.
- Con el contenedor en su precio alto, el total sube a $317,039. Con un rack más barato (que no cumple la especificación de 1500 kg), baja a $278,231.

## Qué falta para tener un total completo
1. **Carga y autonomía:** la ficha no define kW ni tiempo de respaldo. Sin eso no se dimensiona ni el UPS ni las baterías.
2. **Baterías y UPS:** sin precio. Un UPS de 10 kVA ronda entre $42,000 y $90,000, pero no hay referencia para 25 kVA ni para baterías.
3. **Monitoreo y alarmas:** la ficha lo incluye y no fue excluido. Sin precio.
4. **Transporte, base, acometida y permisos:** fuera de la ficha y del alcance cotizado.

## Qué hace confiable el resultado y qué no
- **Confiable:** la línea de racks está validada por el motor FORGARYON (estado E3), con precio de tienda de 2026.
- **No confiable todavía:** el contenedor, la maniobra y el corte vienen del catálogo de CE (precios de 2023) y se marcaron como equivalentes sin aprobación de ingeniería. El motor bloquea el caso completo por eso.
- **Supuestos:** 20 pies, 6 racks y tipo de cambio de 19.20 MXN/USD.

## Recomendación
1. Pedir a KSTAR una cotización con el alcance excluido, y con kW y autonomía definidos.
2. Pedir cotización de UPS y baterías para la misma carga.
3. Definir si el monitoreo entra en alcance.
4. Obtener la aprobación de ingeniería de las equivalencias de CE para que el motor pueda cerrar el cálculo completo.

## Límites
Estimación preliminar de orden de magnitud. No es una cotización, no tiene validación predictiva y no incluye análisis de cumplimiento local (el motor lo deja en REVIEW). El detalle de materiales y cálculos está en la nota de detalle vinculada.
