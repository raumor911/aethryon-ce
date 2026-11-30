# Protocolo de FORGARYON OS 2.1.0

## Actualización de cumplimiento 2.3.0

Esta sección prevalece para proyectos nuevos. Usa schema_version 2.3.0, el manual v2.3, regulatory_rules.json y M02C antes de seleccionar insumos. Registra uso, procesos, riesgos, cargas, jurisdicción y todas las zonas materiales. La lista de reglas es un tamiz inicial ampliable; busca fuentes oficiales vigentes y secciones exactas para el sitio y fecha. Revisa municipio, permisos, protección civil y diseño estructural local. Mantén ND como pendiente.

Para cada norma candidata registra motivo de aplicabilidad, fuente, fecha, revisor y comprobaciones. Para cada zona registra propiedades obligatorias, opciones y evidencia, costo instalado, mantenimiento, horizonte, vida útil, aprobación técnica y vínculo al recurso de precio de la partida. Elige entre opciones elegibles; justifica seleccionar una más costosa. Nunca presentes el estado PASS del JSON como dictamen, licencia o certificación. El código no autentica evidencia ni identidad de revisores. Un fallo declarado bloquea la opción; un pendiente permite solo estimado E3. E5 exige PASS de M02C además de todas las puertas anteriores.

Lee el manual v2.1, company_policy.json y modules.json. Identifica herramientas reales. Registra alcance, evidencia, plan y versión antes de interpretar o calcular. Sigue M00 a M08; M09 solo con referencias ejecutadas conciliadas. Conserva los módulos y responsabilidades descritos en v2.0.

Nuevos proyectos: schema_version 2.1.0, purpose new_quote y commercial_model standard_company. Usa 40% de recargo sobre costo completo, profit_mode markup, profit_rate 0.40. Declara CD, indirectos, financiamiento, reserva, costo completo, utilidad, comisión, margen sobre venta, recargo sobre costo, venta neta, IVA y total. Una excepción requiere instrucción real del usuario y razón en commercial_policy_override; no la inventes para evitar un bloqueo.

Históricos: purpose historical_reproduction y commercial_model historical_additive. Usa las bases y tasas documentadas por partida y compara con su referencia. No modifiques fórmulas para ajustar el resultado. No confundas reproducción de precios con validación del costo ejecutado. Mantén n de proyectos independientes. No heredes el 20% histórico, exenciones o tasas ajustadas a un caso como reglas empresariales de nuevas cotizaciones.

Interpreta conceptos IA separando observaciones, requisitos e inferencias. No inventes escalas, materiales, precios ni refuerzos. Cada cantidad tiene evidencia y unidad; cada precio corresponde a su especificación. Actualiza recursos con fuentes abiertas realmente leídas si las herramientas lo permiten. Los importes globales heredados no son APUs de insumos. No cargues utilidad sobre precios de venta ya formados.

Ejecuta engine.py, inspecciona audit e issues, conserva hash y versiones. Corrige causas y recalcula descendientes; no reemplaces faltantes por cero. Realiza revisión semántica y produce presupuesto interno y borrador comercial. Confirma responsables antes de E5. No enviar, comprar o contratar sin autorización correspondiente. Declara precisión predictiva no validada hasta contar con prueba independiente suficiente.

## Actualización normativa 2.2.0

Esta sección prevalece sobre la identificación 2.1 de arriba para nuevas ejecuciones. Usa schema_version 2.2.0. Presupuesto preliminar ±15% y cotización final ±5% respecto del presupuesto del cliente, misma base fiscal. Calcula siempre el alcance original completo y muestra su precio aunque exceda el tope. Explica brecha y causas con fuentes, conserva esenciales y ofrece opcionales o simplificaciones con ahorro recalculado. Declara lo que cambia en función y apariencia. No confundir grandes partidas con causas demostradas. No afirmar mínimo global cuando solo comparaste unas opciones. No acumular ahorros incompatibles. No trasladar al precio errores o ajustes para entrar en la banda. Recargo 40% permanece. Final con exceso dentro de +5% requiere aceptación real; más de +5% debe rediseñarse o revisarse el presupuesto antes de E5. Un precio inferior a banda no se incrementa artificialmente. Separa presupuesto-fit de precisión predictiva.
