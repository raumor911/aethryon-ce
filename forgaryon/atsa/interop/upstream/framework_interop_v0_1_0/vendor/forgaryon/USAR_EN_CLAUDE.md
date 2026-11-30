# Ejecutar FORGARYON con Claude

Paquete de compatibilidad 2.3.1, núcleo 2.3.0. El mismo cálculo funciona con Claude y otros agentes que ejecuten Python. No requiere SDK, clave de API ni paquetes externos para calcular. Python 3.9 o posterior.

## Claude Code

Descomprime el ZIP, abre la carpeta del paquete en Claude Code y solicita:

> Lee CLAUDE.md y aplica FORGARYON. Ejecuta doctor, las pruebas y la reproducción histórica de el cliente histórico. Confirma total, estado y precisión pendiente. Después crea un caso nuevo con init y solicita solo los datos de mayor impacto que falten. No cambies el motor ni supongas aprobaciones.

`CLAUDE.md` suministra instrucciones de proyecto. En cada cálculo utiliza la interfaz Python y conserva la entrada, resultado y hash. El acceso a archivos locales y a herramientas depende de tu configuración de Claude Code.

## Claude en conversación con ejecución de código

Usa FORGARYON_Claude_bundle_v2_3_1.json, cuyo formato JSON figura entre los tipos admitidos en la documentación de Claude. Contiene los programas Python, reglas, guías, catálogo histórico en JSON y ejemplos como texto íntegro con SHA256. No presupongas que el cargador acepta ZIP o archivos .py directamente.

Adjunta el bundle JSON y escribe:

> Carga el JSON adjunto mediante tu herramienta de ejecución. Reconstruye sus archivos UTF-8 en una carpeta nueva, comprobando rutas relativas seguras, ausencia de duplicados y SHA256 de cada texto antes de escribir. No cambies su contenido. Lee CLAUDE.md y USAR_EN_CLAUDE.md. Ejecuta forgaryon_claude.py doctor, las pruebas y replay con calibration/historical_project.json. Muéstrame el resultado real y sus pendientes. Después usa FORGARYON para mi proyecto: [uso, lugar, medidas, presupuesto y alcance]. Mantén el 40% de recargo y aplica M02C. Si no puedes ejecutar código o leer el adjunto completo, dilo y no simules resultados.

La disponibilidad de ejecución depende de las capacidades habilitadas y de las políticas de la cuenta. Los archivos de referencia en un proyecto no garantizan que estén físicamente disponibles dentro del entorno de ejecución de cada conversación; adjunta el bundle al chat que realizará los cálculos y confirma su lectura real.

## Archivos Python

| Archivo | Función |
| --- | --- |
| forgaryon_claude.py | Interfaz de comandos y función execute para un host de herramientas |
| instalar_forgaryon.py | Reconstrucción verificada del bundle en carpeta nueva; no ejecuta programas |
| engine.py | Cantidades, recetas, trazabilidad y estado del proyecto |
| commercial.py | Costos, recargo, margen, comisión e impuestos |
| budget.py | Brecha presupuestal y alternativas completas |
| compliance.py | Revisión de aplicabilidad y elegibilidad de materiales declarados |
| math_tools.py | Cargas y energía, caja y evaluación descriptiva de errores |
| test_*.py | Pruebas del núcleo y de la interfaz portable |

## Comandos

```sh
python forgaryon_claude.py doctor
python -m unittest discover -p 'test_*.py' -v
python forgaryon_claude.py replay --input calibration/historical_project.json --output resultados/omar.json
python forgaryon_claude.py init --output casos/proyecto.json
python forgaryon_claude.py calculate --input casos/proyecto.json --output resultados/proyecto-v1.json
python forgaryon_claude.py compliance --input casos/proyecto.json --output resultados/revision-v1.json
python forgaryon_claude.py compare --input casos/base.json --candidate casos/alternativa.json --output resultados/comparacion-v1.json
python forgaryon_claude.py electrical --input claude_examples/electrical.json
python forgaryon_claude.py cashflow --input claude_examples/cashflow.json
python forgaryon_claude.py backtest --input claude_examples/backtest.json
python forgaryon_claude.py quantity --input claude_examples/quantity.json
```

init produce una entrada de proyecto con faltantes explícitos. Los otros comandos devuelven un sobre con adapter, core_runtime, operation, input_sha256, ok, result y errors. calculate/replay incluyen el resultado del núcleo en result, con su estado, totales y auditoría. REVIEW/E3 no son fallos de ejecución: se marcan provisional. Un error o BLOCKED devuelve código 2. Ningún comando envía cotizaciones. Se rechaza sobrescribir salidas existentes salvo --force explícito.

## Host de herramientas mediante API

claude_tools.json declara una herramienta personalizada forgaryon_execute. El host debe validar la llamada, importar execute desde forgaryon_claude.py y devolver su sobre como tool_result; la definición JSON por sí sola no ejecuta nada. tool_dispatch.py implementa la selección local de esa herramienta. No incluye cliente de red, credenciales, servidor MCP ni bucle de conversación. La integración API completa requiere cuenta y configuración propias del host.

## Alcance de la verificación

Las pruebas se ejecutaron localmente con Python. Se verifican el núcleo histórico, estados, interfaz por consola, lectura desde otra carpeta, errores y reconstrucción íntegra del bundle. No se ha realizado una sesión real en una cuenta de Claude ni una prueba de extremo a extremo con su API. doctor contrasta archivos con el manifiesto suministrado; no autentica por sí solo al editor del paquete. La precisión predictiva de 5% y el cumplimiento normativo del proyecto requieren evidencia independiente.

## Fuentes de compatibilidad consultadas el 28 de octubre de 2026

- Ejecución y archivos: https://support.claude.com/en/articles/12111783-create-and-edit-files-with-claude
- Tipos de archivo admitidos: https://support.claude.com/en/articles/8241126-upload-files-to-claude
- Instrucciones CLAUDE.md: https://code.claude.com/docs/en/memory
- Definiciones de herramientas: https://platform.claude.com/docs/en/agents-and-tools/tool-use/define-tools
