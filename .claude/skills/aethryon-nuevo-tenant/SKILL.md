---
name: aethryon-nuevo-tenant
description: "Crea el espacio aislado de un cliente nuevo en el motor (tenant) y registra sus productos y procesos. Úsala cuando llegue un cliente nuevo, cuando se pida replicar la estructura para otro cliente o cuando se quiera dar de alta un producto o un proceso en un tenant."
---

# Tenant, producto y proceso nuevos

## Cliente nuevo
1. Confirma con Raúl: nombre del cliente, identificador corto en mayúsculas y que **es cliente de RAUVIA**. ISEM no se registra en el motor.
2. Ubica dónde están sus notas en la bóveda (por ejemplo `Memoria/Clientes/<nombre>`). Esos fragmentos de ruta son los que el buscador tratará como del cliente.
3. Simula primero: `python3 nuevo_tenant.py --tenant ID --nombre "Nombre" --ruta "fragmento de ruta" --simular`
4. Con el visto bueno, ejecuta sin `--simular`. Después: `python3 aethryon_buscar.py indexar`
5. Comprueba el aislamiento: una búsqueda de algo del cliente **sin** `--tenant ID` no debe devolverlo; con `--tenant ID`, sí.
6. No cargues ICP, intenciones ni datos por tu cuenta. El tenant nace vacío; lo que falta es unknown.
7. Confirma la confidencialidad con Raúl antes de cargar el primer dato. Queda `unknown` en `config.json` hasta entonces.

## Producto nuevo en un tenant
1. Carpeta `tenants/<T>/productos/<ID>/` con `producto.json`. Toma como modelo `tenants/RAUVIA/productos/RAUVIAWEB/producto.json`.
2. Cada campo lleva su fuente. Precio, modalidades o casos sin fuente verificada quedan `unknown` con la razón; no copies importes reportados como si fueran vigentes.
3. Si el producto tiene un proceso de producción, decláralo abajo y enlázalo en el campo `proceso`.

## Proceso nuevo en un tenant
1. Carpeta `tenants/<T>/procesos/<proceso>/` con `definicion.json` (nombre, objetivo, secuencia, decisiones_humanas, fuente) y `eventos.csv` solo con encabezado.
2. La secuencia sale de un documento o de lo que declare el dueño del proceso. No la inventes.
3. Toda aprobación o autorización va en `decisiones_humanas`.
4. Para medir, sigue la skill `aethryon-analizar-proceso`.

Se copia estructura, nunca datos: lo de un cliente no se reutiliza en otro. Crear un tenant no autoriza ninguna acción con el cliente.

## Reglas fijas
- Los comandos del motor se ejecutan desde `Contenido/RAUVIA/Motor de intención` (ruta relativa a la raíz de la bóveda).
- Tenant por defecto: RAUVIA. Para un cliente usa `--tenant NOMBRE`. Nunca mezcles datos de dos clientes. ISEM no se consulta en el motor.
- No leas archivos completos: usa tarjetas (`aethryon-buscar`) y abre solo los fragmentos necesarios.
- Marca cada afirmación: hecho de la bóveda, evidencia web (R, sin leer), inferencia o unknown. Lo no medido es unknown, no cero.
- No publiques, no envíes ni programes nada sin autorización explícita de Raúl. No expongas fórmulas, umbrales ni datos de clientes.
- Lo que no se ejecutó se dice. Tu revisión es autorrevisión.
- Mapa de capacidades: nota `AETHRYON/AETHRYON OS — Capacidades agénticas v0.1.md`.
