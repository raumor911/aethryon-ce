---
name: aethryon-buscar
description: Busca en la bóveda AETHRYON con tarjetas compactas y presupuesto de tokens. Úsala antes de leer cualquier nota o de responder una consulta sobre AETHRYON, FORGARYON, RAUVIA o sus clientes.
---

# Buscar en la bóveda

1. Actualiza el índice (tarda menos de un segundo): `python3 aethryon_buscar.py indexar`
2. Busca con palabras clave, no con frases largas: `python3 aethryon_buscar.py buscar "palabras clave" --k 6 --presupuesto 600`
   - Filtra por módulo con `--modulo FORGARYON` (o NEXARYON-CI, ELYTHERION, KERYTHION, TESSARYON, EDITORIAL…).
   - Solo evidencia web: `--origen web`.
3. Abre como máximo 3 fragmentos: `python3 aethryon_buscar.py buscar --abrir ID`
4. Responde citando `ruta:línea` de cada tarjeta usada. Si hay conflicto, gana el núcleo DRAFT v2 sobre lo heredado y el Knowledge Pack.
5. Si no hay resultados, dilo. No completes con conocimiento general sin marcarlo.

Para FORGARYON: solo se citan valores expresos en documentos. No simules el motor ni el catálogo.

## Reglas fijas
- Ejecuta desde la raíz de la bóveda: `cd "Contenido/RAUVIA/Motor de intención"`.
- Tenant por defecto: RAUVIA. Para un cliente usa `--tenant NOMBRE`. Nunca mezcles datos de dos clientes. ISEM no se consulta.
- No leas archivos completos: usa tarjetas y abre solo los fragmentos necesarios.
- Marca cada afirmación: hecho de la bóveda, evidencia web (R, sin leer), inferencia o unknown. Lo no medido es unknown, no cero.
- No publiques, no envíes ni programes nada. No expongas fórmulas, umbrales ni datos de clientes.
