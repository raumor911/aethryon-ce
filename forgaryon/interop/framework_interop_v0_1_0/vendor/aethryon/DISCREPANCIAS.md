# Discrepancias detectadas y decisiones de implementación

Los originales de Drive permanecen intactos. Estas observaciones no cambian pesos ni constituyen una nueva aprobación metodológica.

## D-01 — CCI, KERYTHION §4.5

El documento declara componentes (.85,.90,.75,.80,.70,.60), pesos (.25,.20,.20,.15,.10,.10) y resultado 79.75. La suma ponderada es:

100 × (.2125 + .18 + .15 + .12 + .07 + .06) = **79.25**.

El código conserva pesos y calcula 79.25. Si se proporciona 79.75 como entrada explícita a KQS, KQS la usa; no corrige silenciosamente la entrada. Se recomienda corregir el ejemplo fuente mediante una revisión futura.

## D-02 — EVSI, KERYTHION §4.15

Prior .55/.45; OWN +30/−25; WAIT 0. EU_now=5.25. La frase «acierta 80%» no define una matriz única; la interpretación simétrica requiere sensibilidad=.8 y especificidad=.8.

Con esa matriz, la contribución óptima de la señal positiva es .55×.8×30 − .45×.2×25 = **10.95**; para la señal negativa conviene WAIT con utilidad 0. EU_after=10.95. EVSI=10.95−5.25−1−.50 = **4.20**.

El ejemplo declara 9.10 y 2.35; esas cifras no se reproducen con la matriz simétrica. El runner obliga a especificar las probabilidades condicionales en vez de interpretar «80%» automáticamente.

## D-03 — K8, régimen y cantidad de observaciones

El régimen usa SMA200_t y SMA200_(t−20). Para obtener ambos de datos crudos se requieren **220 cierres alineados**. Con 200–219 el código devuelve régimen UNKNOWN; no sustituye la pendiente faltante por cero.

## D-04 — FIC, redondeo del ejemplo CE

FIC_pre=.87; FIC_post=.65×.87+.35×.72 = **.8175**, mostrado como .818 en el documento. Es una diferencia de presentación, no un cambio de fórmula. El núcleo conserva .8175.

## D-05 — Fórmulas alternativas y nombres compartidos

FIC tiene perfil de seis dimensiones, pre general y pre CE. No se elige uno por conveniencia del resultado. TCI de KERYTHION y confianza TYCHE son indicadores distintos; NOX comercial no debe sustituir NOX estructural sin indicar objeto y rúbrica. CRI, CVI, CR y ECI mantienen identidades separadas.

## D-06 — Extracción incompleta de NEXARYON-CI

La lectura de texto y la lectura nativa muestran espacios vacíos donde existen varias tablas/ecuaciones. La fórmula IAS no quedó disponible; no se reconstruye por intuición. `references/22_native_ci.txt` conserva la extracción nativa adicional. Las fórmulas visibles se implementan y IAS se recibe como input evaluado externamente.
