# aethryon-ce

AETHRYON OS para **Creativos Espacios**: método, motor de cotización (FORGARYON + SPEKTR/ARKHÉ), recetarios y skills para que los arquitectos de CE preparen preliminares y propuestas más rápido.

Desarrollado por RAUVIA. Versión 0.1.0 (borrador) · 2026-11-30.

## ¿Cuenta gratuita? Usa Claude Haiku en claude.ai
Claude Code requiere plan de pago. Con cuenta gratuita sigue la guía [`haiku/README.md`](haiku/README.md): se sube un solo ZIP como skill y Haiku captura datos mientras el script calcula.

## Cómo usarlo con Claude Code (plan de pago)
```bash
git clone https://github.com/raumor911/aethryon-ce.git
cd aethryon-ce
```
Abre la carpeta con Claude Code (o tu agente) y lee [`CLAUDE.md`](CLAUDE.md). Requiere Python 3.10+; el motor no necesita internet ni librerías externas.

Primera prueba:
```bash
cd forgaryon/motor/FORGARYON_Claude_v2_3_1
python3 -I -m unittest discover -p "test_*.py"
python3 -I forgaryon_claude.py doctor
```

## Qué incluye y qué no
- Incluye: motor de cotización, catálogo paramétrico y recetarios históricos de CE, núcleo AETHRYON v2, SPEKTR, skills y notas de método de arquitectura.
- **No incluye** (por ser público): cotizaciones de clientes, datos de contacto, evidencia original de calibración ni documentos de proyectos reales. Se retiraron nombres y correos de terceros de los ejemplos.
- Los precios del catálogo son **históricos** y deben validarse antes de usarse con un cliente.

## Estado
Experimental. Un preliminar del motor no es cotización final, dictamen estructural ni cumplimiento normativo; lo revisa un arquitecto de CE. Detalle en [`CLAUDE.md`](CLAUDE.md).

## Cotizaciones de clientes (decisión de Raúl, 2026-11-30)
`cotizaciones_clientes/` conserva las estimaciones y cotizaciones de EspressoCDMX, Spartan, KSTAR y Viking. Se omitieron el teléfono y el correo del cliente y el PDF enviado (su contenido está en la nota `.md`).
