# Diseño y runtime · perfiles y operación

## Dos perfiles sin dependencia de un nombre comercial

El perfil **design** se usa para revisar requisitos, esquemas, ADR, código, escenarios límite y regresión. El perfil **runtime** interpreta solicitudes, reúne datos y llama herramientas con argumentos estructurados. Ambos deben registrar proveedor, identificador exacto, versión conocida, interfaz, herramientas y configuración admitida. Los valores desconocidos permanecen null.

La mención de o1 y GPT-4o en el encargo se incorpora como intención de separar profundidad analítica y eficiencia operativa. No se convierte en dependencia permanente ni en afirmación de que sean las mejores opciones actuales. `model-profiles.json` deja los identificadores sin asignar hasta una selección verificable. No existe un parámetro de temperatura universal que garantice determinismo de inferencia.

Selección: fijar casos y criterios antes del ensayo, evaluar una configuración de alta capacidad como referencia y comparar candidatos de runtime. Medir cumplimiento de contrato, citas verificables, desconocidos, contradicciones, compuertas y cálculo correcto, además de costo por caso y duración p50/p95. Probar repeticiones bajo evidencia congelada; comparar recuperación con navegación por separado. No hay resultados de rendimiento de modelos en esta entrega ni porcentaje de ahorro inventado.

La guía oficial de selección aconseja experimentar con modelos y niveles de razonamiento para el trabajo concreto. Se usa como respaldo de esta estrategia, no como validación de AETHRYON: https://developers.openai.com/api/docs/guides/model-selection (consulta: 29-oct-2026).

## Contrato de llamada a herramienta

`tool-definition.json` declara una función `framework_interop_execute` con `strict=true`. Su argumento es un único string `request_json`. El host debe pasar el contenido íntegro a `bridge.runtime.dispatch` y devolver el sobre real al modelo.

Se eligió un string porque los objetos nativos de ambos frameworks contienen contratos extensibles y no se ha demostrado que todo el esquema compuesto pertenezca al subconjunto estricto del proveedor. El modo estricto garantiza la forma externa compatible; el JSON interno se parsea y valida en Python antes de ejecutarse. No se afirma que strict compruebe la verdad de la evidencia ni las reglas de negocio.

El flujo de function calling requiere que la aplicación ejecute la función y devuelva su resultado. El esquema por sí solo no ejecuta Python. Requisitos y límites del modo estricto consultados en la documentación oficial: https://developers.openai.com/api/docs/guides/function-calling (29-oct-2026).

El dispatcher local permite solo la herramienta nombrada. No admite comandos arbitrarios, eval, rutas o importaciones que el LLM proponga. Los motores incluidos no hacen llamadas de red. El host será responsable de autenticación, secretos, selección del modelo, conversación, tiempo/costo, persistencia y permisos. Esa conexión API no está implementada ni probada aquí.

## Prompt de escritorio

```text
Aplica AETHRYON DRAFT v2 y el anexo de interoperabilidad 0.1.0.
Lee README.md, docs/ARQUITECTURA.md y los ADR. Usa solo las fuentes y
versiones del manifiesto. Revisa esquema, referencias, fechas, unidades,
compuertas, reservas, recargo e impuestos. Preserva ambos motores originales.
Implementa cambios en el puente, versiona contrato/política cuando corresponda
y ejecuta las pruebas proporcionadas. Conserva entradas y resultados previos.
Entrega decisiones breves y verificables, diferencias, resultados efectivos
y límites. No solicites ni registres cadena de pensamiento privada.
No declares integración API o renderer si no se ejecutaron.
```

## Prompt de runtime

```text
Opera AETHRYON–FORGARYON bajo AF-INTEROP-0.1.0.
Delimita solicitud y fecha de corte; registra modelo y fuentes realmente leídas.
Separa hechos, supuestos e inferencias. Usa null para faltantes; no inventes
precios, cantidades, normas, aprobaciones ni identidad de revisores.
Prepara interop-request con los dos payloads nativos, cuatro revisiones,
compuertas y cronología. Usa preserve_native salvo reserva fija documentada.
Llama framework_interop_execute y presenta solo resultados reales del sobre.
Si falla el contrato, corrige la causa con evidencia, conservando la versión
anterior; no alteres el motor ni fabriques datos para obtener PASS.
Con REVIEW conserva el precio completo y explica pendientes. Con BLOCKED
o WAITING_DATA detén la rama dependiente y expón la resolución necesaria.
El JSON completo es interno; para el cliente se requiere proyección comercial
M10 y revisión. No envíes, compres ni contrates por tener SAS alto o E5.
```

## Recuperación y escalamiento

Los errores de contrato se devuelven en un sobre `ok=false`; no se simulan resultados. Una revisión profunda puede resolver ambigüedades, pero debe producir nuevos datos/justificaciones versionados. Escalar el modelo no autoriza cambiar hechos, ignorar fallos o promover un E3 a E5.

Los reintentos del host deben ser limitados y conservar la causa. Ante indisponibilidad de un modelo, una configuración alternativa debe superar los casos congelados o trabajar con alcance exploratorio. El puente no implementa selección automática ni reintentos de red. Los procesos locales tienen timeout; un timeout se reporta como fallo, no se persiste como resultado reproducible de negocio.

Para conectar posteriormente una API, primero debe elegirse el modelo disponible y resolver de forma segura la credencial correspondiente. La fase actual de escritorio no necesita ni accede a claves. La puesta en vivo es una fase distinta con evaluación de conversación, herramientas y persistencia reales.
