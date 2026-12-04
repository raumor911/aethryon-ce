# AETHRYON-CE con Claude Haiku (cuenta gratuita)

Funciona en **claude.ai** (web, escritorio o celular). **Claude Code no está en el plan gratuito.**

## Instalar (una vez, cada arquitecto)
1. Descarga [`cotizador-ce.zip`](cotizador-ce.zip) (botón *Download raw file*).
2. En claude.ai: Settings → Capabilities → activa **Code execution and file creation**.
3. Customize → Skills → **+** → Create skill → **Upload a skill** → elige el ZIP.
4. En Settings → Privacy, decide si desactivas el uso de tus conversaciones para entrenar el modelo (recomendado si hablas de proyectos).

## Usar
Chat nuevo, modelo **Haiku**, y escribe:

> Usa la skill cotizador-ce. Quiero un preliminar de: [qué es, medidas, municipio]. Indirectos __ %, financiamiento $__, riesgo $__, IVA __ %.

## Para que rinda el límite gratuito
- Un proyecto por chat; chats cortos.
- Manda todos los datos en el primer mensaje.
- No subas el repositorio ni documentos grandes: la skill ya trae el catálogo.
- El plan gratuito tiene límite por 5 horas y por semana. Anthropic no publica la cifra.

## Qué sí y qué no hace
- Sí: busca en 37 APU y 169 precios históricos, calcula con el motor, aplica el 40 % de recargo a los APU, marca faltantes.
- No: no dictamina estructura ni normas, no cotiza lo que no está en el catálogo, no sustituye la revisión de un arquitecto.
- Haiku puede elegir mal un concepto: **revisa cada ID y cantidad del reporte.**
