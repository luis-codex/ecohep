# Preguntas probables en la defensa

Las cifras marcadas con (*) salen de comprobaciones hechas en la revisión (27-11-2026, mismo equipo). No están en el informe ni en `results/`; reprodúzcanlas antes de citarlas.

## Medición

**¿170 ns por evento en Python puro no es demasiado rápido?**
No. Recibe tuplas de `float` ya parseadas y hace unas diez operaciones y un `sqrt` en CPython 3.13. (*) Un bucle vacío cuesta ~3 ns por evento, uno mínimo con la fórmula ~100 ns y `reference` ~165 ns, medidos con `perf_counter`. No hay Numba ni NumPy dentro del bucle.

**¿Qué excluye el reloj?**
Descarga, lectura y validación del CSV, `prepare`, comprobaciones y gráficos. Incluye masas, selección, media y construcción del resultado.

**¿Y de extremo a extremo, sigue ganando NumPy?**
(*) Con 100 000 filas, convertir las tuplas a arreglos cuesta ~18 ms y el cálculo ~0,6 ms: más que los ~17 ms del bucle. Si se parte de tuplas y se calcula una sola vez, NumPy no gana. Leer el CSV (~0,27 s) domina ambos. La ventaja aparece si los datos ya están en arreglos o se reutilizan.

**¿Por qué NumPy es más rápido en el cálculo?**
Recorre `float64` contiguos en código compilado, sin despachar bytecode ni crear un objeto Python por operación. A cambio reserva arreglos temporales.

**¿La aceleración es 19×?**
Es la de esa corrida en ese equipo. (*) Tres repeticiones dieron entre 17× y 21×; cronometrando NumPy en llamadas seguidas, sin alternar, bajó a ~0,6 ms (~27×). Se defiende el orden de magnitud, no los decimales.

**¿Fijaron núcleo y frecuencia?**
No. El i7-14700F mezcla núcleos P y E, y el gobernador observado en la revisión (cpu0) era `powersave`. Es una limitación; se mitiga alternando el orden y usando mediana e IQR.

**¿Por qué 2 calentamientos, 10 repeticiones y mediana?**
Son los mínimos de la guía. La mediana resiste valores atípicos. Diez muestras no permiten un intervalo de confianza estrecho.

**¿Influye la localidad en memoria?**
(*) Sí: con las mismas filas barajadas el bucle pasó de ~17 a ~28 ms, probablemente porque las tuplas dejan de recorrerse en orden de asignación. El benchmark usa el orden del archivo.

**¿Los prefijos son independientes?**
No: cada lote contiene al anterior. Muestran escalado, no muestras estadísticas distintas.

## Memoria

**¿Qué método usa menos memoria?**
Con estas mediciones no se puede decir. Son dos lecturas de RSS en un proceso compartido que ya tiene las entradas de ambos métodos; no son pico.
(*) `tracemalloc`, 100 000 filas, solo asignaciones del cálculo: Python 3,26 MiB de pico y retenidos; NumPy 3,91 MiB de pico y 0,81 MiB retenidos.

**¿Cómo medirían el pico?**
Un proceso nuevo por método y tamaño, con `ru_maxrss` o muestreo de RSS, restando la línea base tras cargar las entradas.

**¿Miden energía o sostenibilidad?**
No. Solo tiempo y RSS. Haría falta RAPL o un medidor de potencia.

## Corrección numérica

**¿Por qué las diferencias entre métodos son exactamente cero?**
Ambos hacen las mismas operaciones IEEE-754 `float64` en el mismo orden por evento. La media puede diferir en el último dígito por el orden de la suma (*) (~2e-13 GeV); por eso hay tolerancia.

**Expliquen las 40 discrepancias con CMS.**
(*) El CSV trae componentes redondeadas (se observa hasta 4 decimales y unas 6 cifras significativas). M² es una resta de números enormes y casi iguales, así que ese redondeo se amplifica. Al propagar media unidad del último dígito a M² (primer orden) y a la M publicada, las 100 000 filas, incluidas las 40, son compatibles. Las 40 tienen masa publicada baja (mediana 0,76 GeV, máximo 25,8) y ninguna cae en [60, 120]. Usando `pt, eta, phi` y la masa del muón, 33 de 40 entran en tolerancia, pero esa fórmula falla en 4029 filas del total: no es un reemplazo.

**¿Cuál es la peor?**
Absoluta: Run 166701, Event 670692710, 6,961 frente a 7,790 GeV. Relativa (76 %): (*) Run 166033, Event 442121755, 0,089 frente a 0,375 GeV.

**¿Qué es la masa inválida?**
Run 166784, Event 47703178: M² = −0,0294 GeV², CMS publica 0,4148. Excede la banda de redondeo de `float64`, así que queda `NaN` y se cuenta. (*) La incertidumbre por redondeo del CSV (~0,48 GeV²) permite un M² positivo.

**¿Por qué 16·epsilon?**
Cubre el error aritmético de la resta en doble precisión, escalado a E² o p². Es un margen elegido, no una cota demostrada, y no cubre el redondeo de los datos de entrada.

**¿Por qué el umbral CMS 0,02 GeV + 0,1 %?**
Es un umbral de trabajo para localizar casos. Sin historial de commits no se puede demostrar que se fijó antes de ver resultados.

**¿Por qué no `float32` o la fórmula estable con masas y ángulos?**
`float32` agravaría la cancelación. La guía impone la fórmula con E y p.

**¿El pico cerca de 88 GeV es el bosón Z?**
La media seleccionada (88,4 GeV) está en la región del Z (91,2 GeV), pero es una media en una ventana, sin ajuste ni fondo. El extracto es didáctico y no permite conclusiones físicas.

## Ingeniería

**¿Cómo lo reproduzco?**
`uv sync --locked`, descargar el CSV, comprobar SHA-256, `uv run pytest` y `uv run python -m ecohep.benchmark --output results/demo`. Sin `--output` se sobrescriben los resultados que cita el informe.

**¿Qué pasa si los métodos discrepan?**
`compare` lanza error antes de exportar y el comando sale con código 1. Los archivos de una corrida anterior permanecen.

**¿Escalaría a un clúster?**
No se ha probado. Son 100 000 filas en un proceso y un equipo.
