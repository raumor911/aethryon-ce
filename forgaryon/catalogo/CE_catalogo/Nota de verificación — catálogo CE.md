---
tipo: registro
estado: borrador
fecha_corte: 2026-11-12
procedencia: conversación
ambito: RAUVIA/cliente:Creativos Espacios
relacionado: ["[[FORGARYON — Reglas vigentes]]", "[[Solicitud a GPT — catálogo paramétrico CE a Python]]"]
tags: [forgaryon/catalogo, cliente/ce]
---

# Nota de verificación — catálogo CE

> **Esencial:** el módulo `catalogo_ce.py` y su reporte están guardados aquí. Corren sobre el `.xlsx` de esta carpeta padre y dan los mismos conteos e hallazgos que el reporte. **El hash que dice el reporte no coincide con el archivo local**, así que la identidad de la versión leída está sin resolver.

## Propósito

Esta parametrización nació de una iteración para que los cálculos de CE sean **escalables y reproducibles**, a partir de las cotizaciones que ha hecho Arquitectura (ver [[00_Indice de expedientes]] y las cotizaciones de módulo café en `Expedientes/`). El catálogo es la fuente de precios y recetas; el módulo solo lee el XML y no calcula. Cualquier cálculo sigue las reglas de FORGARYON y no se usa como precio vigente sin validar fuente y fecha.

## Qué se comprobó (2026-11-12)

| Comprobación | Resultado |
|---|---|
| `python3 -I catalogo_ce.py` sobre `FORGARYON/DRAFT/CE_catalogo_cotizador_parametrico_v01.xlsx` | Sin error. Conteos por hoja iguales al reporte (total 4,871 registros). |
| Hallazgos de validación | 256, mismo total y mismo reparto por tipo que el reporte. |
| SHA-256 del `.xlsx` local | `e2e0cb4600bdbc5fb769edf5597c434915fbab9edfa152a68408e2bdd841cb1c` |
| SHA-256 que dice el reporte | `faa416ccbe1fa604b5042bc1cc534fab3d1347a743f57736c67cc0db4fcf5a3a` |

**Lectura:** el reporte no verifica la copia local, pese a lo que afirma. Su hash no aparece en ninguna copia de esta carpeta. Puede tratarse de otra versión del archivo, por ejemplo la que se adjuntó en el prompt a GPT.

## Qué sigue sin resolverse

- Confirmar qué archivo leyó GPT y su SHA-256 real.
- Si el hash es distinto, decidir cuál versión es la vigente antes de usar el módulo o cargar datos.
- Probar `validar_catalogo` contra la versión confirmada.

## Límites

- El módulo no calcula cotizaciones ni cambia fórmulas. Solo lee el XML.
- Los precios del catálogo no están verificados como vigentes. El reporte los deja en «No verificado».
- No se abrieron las fuentes externas de la hoja `Fuentes`.
- Ningún dato personal se copió al reporte.

## Archivos en esta carpeta

- `catalogo_ce.py`: lector del catálogo. SHA-256 `d69411afc1c1500635814cb48cdd6c930abd360bb01c1c5299294d1cb1a2f79d`.
- `catalogo_ce_reporte.md`: reporte de GPT, sin cambios. SHA-256 `8ded04624b136442654a9042d895ebe7dc6f030c1f894b8a43149b28361df5b7`.
