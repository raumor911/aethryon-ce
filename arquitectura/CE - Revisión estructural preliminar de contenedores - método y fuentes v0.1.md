---
tipo: concepto
estado: borrador
version: 0.1.0
fecha_corte: 2026-11-21
fuente_url: 
procedencia: web
ambito: RAUVIA/cliente:Creativos Espacios
relacionado: ["[[Creativos Espacios × FORGARYON — cotización de arquitectura]]", "[[CE - Preliminares comerciales y proyectos nuevos desde cero v0.1]]", "[[CE_Playbook_presupuestos_parametricos_IA_v1]]", "[[FORGARYON — Reglas vigentes]]"]
tags: [cliente/ce, forgaryon/estructura, investigacion/metodo]
---

# CE: revisión estructural preliminar de contenedores, método y fuentes

> **Esencial:** una revisión estructural **preliminar** de un contenedor con aberturas y refuerzos se puede preparar con método documentado: es un cálculo con supuestos declarados, no una firma. Esta nota deja **qué fuentes lo sustentan, qué pasos sigue y qué datos exige**. Lo que no resuelve es la **responsabilidad profesional** del dictamen: ahí un ingeniero o arquitecto con competencia revisa y firma. Es un método propuesto, sin aplicar a ningún proyecto. Conocimiento externo de búsqueda web (2026-11-21), solo de resultados y fragmentos; ninguna fuente se leyó completa.

## 1. Qué sí se puede hacer y qué no
- **Sí:** comprobar con cálculo manual o en Python, con supuestos escritos, si un dintel, un marco de refuerzo o una abertura cumplen resistencia y deformación bajo cargas definidas; documentar el camino de cargas; listar lo que falta; preparar la memoria de cálculo como borrador.
- **No (por sí solo):** emitir un dictamen firmado, sustituir al responsable que exigiera el reglamento para una obra concreta, ni garantizar el comportamiento de un contenedor usado cuyo estado no se ha inspeccionado.
- **Etiqueta obligatoria en todo resultado:** «revisión preliminar de apoyo, no firmada, autorrevisión de IA».

## 2. Lo que dicen las fuentes encontradas
| Hallazgo | Fuente | Alcance |
|---|---|---|
| Un estudio sobre contenedores ISO convertidos en vivienda indica que las aberturas necesarias reducen la integridad estructural y que la pared corrugada puede aportar hasta 95 % de la rigidez total; usó modelo de elementos finitos y pruebas físicas con dos configuraciones de abertura | [Jurnal Teknologi (UTM)](https://journals.utm.my/jurnalteknologi/article/download/22270/8677/90236) | Solo fragmentos; los resultados numéricos no se leyeron |
| En un caso de práctica, se retiró acero de pared y de cubierta donde había aberturas y se añadió refuerzo según planos estructurales; el panel corrugado es típicamente de calibre 14 | [Structure magazine](https://www.structuremag.org/?p=22699) | Artículo de práctica, un caso |
| La norma de diseño y prueba de contenedores de carga general cubre pruebas de apilamiento, izaje y restricción longitudinal; los herrajes de esquina se definen en otra norma (ISO 1161) | [ISO 1496-1, edición 1990, texto público](https://law.resource.org/pub/us/cfr/ibr/004/iso.1496-1.1990.pdf) y [ISO 1496-1:2013, vista previa](https://webstore.ansi.org/preview-pages/ISO/preview_ISO+1496-1-2013.pdf) | Edición de 1990 superada; no se obtuvieron los valores de las ediciones vigentes |
| Refuerzos de pared por soldadura de placa y perfiles en canal | [Patente US 6382457](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/6382457) | Patente, no norma de diseño |
| Las normas técnicas complementarias de la Ciudad de México para estructuras de acero y para diseño por sismo se actualizaron en 2023 (publicadas en la Gaceta Oficial el 2023-11-06) | [Artículo de revista UNAM](https://www.revistaingenieria.unam.mx/numeros/2023/v24n1-08.pdf) y [texto de sismo 2023](https://iisee.kenken.go.jp/worldlist/34_Mexico/Mexico%202023-09-16%20NTC-SISMO%20-%20Para%20Entrega.pdf) | Edición de 2023 como propuesta o publicación: verificar vigencia y la actualización posterior en la Gaceta Oficial |

**No se encontró** en esta búsqueda: el esquema de responsables de obra o corresponsables que exige el reglamento, ni resultados de estudios de abertura en pared de contenedor con refuerzo. Quedan como `unknown` y como búsqueda pendiente.

## 3. Método propuesto (pasos)
1. **Identificar el contenedor.** Tipo (20 ft estándar, 40 ft high cube), si es nuevo o usado, placa del contenedor, espesores y calidad del acero, corrosión, reparaciones previas, peso en vacío.
2. **Definir el modelo estructural.** Marco de esquinas, cubierta, piso, paneles corrugados como elemento que aporta rigidez; qué se corta y cuánto.
3. **Definir las cargas.** Peso propio, cargas de uso, cubierta y plataforma si hay, viento y sismo del sitio según la norma local vigente, apilamiento si lo hay.
4. **Trayectoria de cargas con abertura.** Lo que cargaba la pared cortada pasa a dintel, montantes, placas, anclajes y soldadura, como describe el caso B del playbook ([[CE_Playbook_presupuestos_parametricos_IA_v1]]).
5. **Verificaciones.** Resistencia y deformación del dintel y montantes; pandeo local de paneles cercanos; soldaduras y conexiones; rigidez lateral restante; anclaje a cimentación o apoyos.
6. **Cimentación y suelo** si el contenedor se apoya en el sitio (dato del cliente o del estudio de suelo).
7. **Documentar.** Supuestos, cargas, cálculos, resultado por verificación y lo que no se pudo verificar.
8. **Revisión.** Un profesional competente la revisa; si el reglamento lo exige para esa obra, firma. Esa decisión depende del tipo de obra y de la jurisdicción (`unknown` hasta confirmar).

## 4. Datos que exige (todos `unknown` hoy, salvo la generalidad «son contenedores»)
- Estado real del contenedor (nuevo o usado, inspección, placa).
- Calidad y espesor del acero de pared, piso y cubierta.
- Cargas de uso: equipo, plataforma sobre techo, cargas puntuales.
- Ubicación exacta: zona sísmica y viento; tipo de suelo y apoyo.
- Número, tamaño y posición de las aberturas; si están cerca de esquinas o de otras aberturas.
- Si hay apilamiento o ampliaciones.

## 5. Cómo se vuelve útil para el comercial
Una revisión por proyecto es lenta. Lo que escala es **revisar una vez, con firma, una familia de aberturas y refuerzos estándar** (por ejemplo, cierto tamaño de ventana con refuerzo caso A o B, en un contenedor de cierto tipo y estado) y registrarla en el catálogo con sus condiciones de validez. Un caso fuera de esas condiciones pasa a la ruta B ([[CE - Preliminares comerciales y proyectos nuevos desde cero v0.1]]). Así la familia validada alimenta el cálculo de similitud: una partida estructural dentro de una familia revisada cuenta como coincidente.

## 6. Qué no se ha hecho
- No se aplicó este método a ningún proyecto ni se produjo ninguna memoria de cálculo.
- No se leyó ninguna fuente completa, ni la norma vigente de acero o de sismo, ni las ediciones actuales de ISO 1496-1 o 1161.
- No se verificó el marco legal de responsables de obra.
- Autorrevisión.

Volver a [[Creativos Espacios × FORGARYON — cotización de arquitectura]].
