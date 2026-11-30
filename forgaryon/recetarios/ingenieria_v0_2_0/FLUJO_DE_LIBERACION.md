# Flujo de fabricación controlada CE × FORGARYON — 0.2.0

```mermaid
flowchart TD
  A[Alcance y evidencia AETHRYON] --> B[Geometria y requisitos SPEKTR]
  B --> C[Seleccionar APU-001 corte o APU-002 refuerzo]
  C --> D[Superponer receta de ingenieria v0.2]
  D --> E{Plano y contenedor real validados?}
  E -- No --> W[REVIEW E3: pendientes y responsabilidades]
  E -- Si --> F[Despiece de perfiles y ruta operativa]
  F --> G{Método, material y procesos aprobados?}
  G -- No --> W
  G -- Si --> H[Captura rendimiento, horas, consumibles, merma]
  H --> I[Compras: precio, IVA, stock, barras enteras]
  I --> J[FORGARYON M02C y M03-M07]
  J --> K{Calidad y permisos revisados?}
  K -- No --> W
  K -- Si --> L[Aprobaciones humanas para avanzar]
  L --> M[Produccion y control de ejecucion]
  M --> N[Costos reales, incidencias y retroalimentacion]
  N --> D
  W --> B
```

Las flechas de liberación describen el **proceso objetivo**: no indican aprobaciones existentes. No usar E3 como instrucción de fabricar.
