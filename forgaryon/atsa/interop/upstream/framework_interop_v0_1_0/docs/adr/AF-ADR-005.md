# AF-ADR-005 · Perfiles de modelo y límite del host

Estado: adoptado para DRAFT 0.1.0; integración de red pendiente.

Contexto: las preferencias o1/GPT-4o describen necesidades de profundidad y rapidez; disponibilidad, precio y soporte pueden variar. Un modelo capaz de emitir llamadas no ejecuta herramientas por sí mismo.

Decisión: perfiles design/runtime configurables y sin identificadores inventados. Entregar contrato de herramienta estricto de forma externa y validación de JSON interno en Python. El host llama a dispatch y devuelve el sobre efectivo. No incluir cliente API, secretos, bucle de conversación ni selección automática sin verificarlos.

Consecuencias: el cálculo funciona desde hosts distintos, incluidos terminal o agentes con Python. La herramienta local no acredita desempeño de un proveedor. Elegir modelo requiere evaluaciones; el costo y la latencia se miden, no se presumen. El modo strict del proveedor no reemplaza reglas semánticas ni autentica evidencia.

Aceptación: herramienta desconocida rechazada; argumentos incorrectos devuelven error; el ejemplo corre sin red. La aceptación de un agente vivo requiere pruebas posteriores del host real.
