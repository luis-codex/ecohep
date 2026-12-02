---
title-meta: "EcoHEP · Informe técnico final"
author-meta: "Grupo 4"
lang: es
fontsize: 11pt
geometry: margin=2.1cm
papersize: a4
colorlinks: true
---

\begin{titlepage}
\raggedright
\vspace*{3.3cm}
{\Large Universidad de las Fuerzas Armadas -- ESPE\par}
\vspace{0.4cm}
{\large Programa de Preparación para Oportunidades CERN\par}
\vspace{1.7cm}
{\Huge\bfseries EcoHEP\par}
\vspace{0.35cm}
{\LARGE Rendimiento del cálculo de masa invariante de dos muones\par}
\vspace{0.9cm}
{\large Informe técnico final · Proyecto 07 · Grupo 4\par}
\vspace{0.55cm}
{\large Ismael Silva, Luis Tenorio, Rayson López y Jorge Fuentes\par}
\vspace{1cm}
\url{https://github.com/luis-codex/ecohep}\par
Etiqueta: \texttt{v1.0.1-entrega}
\vfill
EcoHEP es un proyecto académico del programa de preparación de la ESPE. No es una colaboración oficial con CERN.
\end{titlepage}

# Problema y objetivo

¿Cuánto cuesta calcular y seleccionar las masas de pares de muones con un bucle Python y con NumPy? Medimos la latencia, el tiempo por evento y la memoria en tres prefijos del mismo CSV. Los métodos deben producir una masa por fila en el orden original y seleccionar exactamente las mismas posiciones. Además, comparamos las masas calculadas con las publicadas y medimos el costo de preparar la entrada.

# Justificación y alineación con CERN

CERN openlab participa en ODISSEE, que estudia cómo procesar los volúmenes de datos del HL-LHC y otras infraestructuras con flujos más eficientes. Su área de infraestructuras sostenibles incluye la evaluación de arquitecturas de cómputo. En EcoHEP aplicamos esa práctica a una operación sobre datos educativos, en un solo equipo (refs. 1–2).

# Solución

Usamos *Events with two muons from 2011 (Primary dataset DoubleMu 2011A)*, publicado por Thomas McCauley en el portal CERN Open Data en 2019. El archivo educativo `Dimuon_DoubleMu.csv` de la colección 545 contiene 100.000 eventos registrados en 2011 y pesa 13.935.840 bytes. Su Adler-32 coincide con el registrado por CERN, `5b87a72a`. El README indica cómo comprobar el SHA-256 con `sha256sum -c`. Conservamos una copia original y leímos una copia de trabajo idéntica (refs. 3–4).

El cálculo recibe ocho columnas. `E1` y `E2` representan las energías. `px1`, `py1`, `pz1`, `px2`, `py2` y `pz2` contienen las componentes de momento. `Run` y `Event` identifican filas en los diagnósticos, y `M` es la masa publicada. CERN distribuye el extracto bajo CC0 1.0 para fines educativos. CMS y CERN declinan el aval de las obras derivadas.

Sumamos las energías de los dos muones y, por separado, cada componente de momento. Con $c=1$ la masa del par es $M=\sqrt{M^2}$, donde

$$ M^2 = (E_1+E_2)^2 -
\big[(p_{x1}+p_{x2})^2+(p_{y1}+p_{y2})^2+(p_{z1}+p_{z2})^2\big]. $$

El lector valida cabeceras, campos por fila, identificadores enteros y valores numéricos finitos. El bucle opera con tuplas de escalares Python. NumPy recibe ocho columnas contiguas de `float64`. Ambas implementaciones devuelven las masas en orden, los índices de las masas en $[60,120]$ GeV y su media. La media queda sin valor si la selección está vacía.

El cálculo puede producir un $M^2$ negativo cuando los dos términos de la resta son casi iguales. Para errores de aritmética de doble precisión aplicamos una banda de $16\epsilon\max(E^2,|\vec p|^2)$, con $\epsilon$ igual a la distancia entre 1 y el siguiente número representable. Un negativo dentro de esa banda pasa a cero. Si rebasa la banda o el cálculo resulta no finito, la masa queda como `NaN` en su posición y se contabiliza como inválida.

# Tecnologías

Python ejecuta la referencia y NumPy opera sobre las columnas. El benchmark usa `time.perf_counter_ns()` para medir la duración, psutil para leer RSS y `tracemalloc` para rastrear asignaciones. Matplotlib genera las figuras y pytest ejecuta las pruebas. Usamos uv para instalar las dependencias fijadas en el repositorio.

\newpage

# Pruebas y resultados

## Pruebas de equivalencia

| Caso | Energías (GeV) | Momentos en $x$ (GeV) | Masa (GeV) | Selección |
|:-----|:--------------|:----------------------|----------:|:----------|
| V1 | 5 y 5 | 3 y −3 | 10 | Fuera |
| V2 | 5 y 5 | 3 y 3 | 8 | Fuera |
| V3 | 50 y 50 | 10 y −10 | 100 | Dentro |

En estos ejemplos los momentos en $y$ y $z$ son cero. Las 15 pruebas cubren también los límites de la ventana, la selección vacía, `NaN`, infinito y el control de errores de lectura. La prueba del benchmark verifica las repeticiones, el orden alternado, el aislamiento de los procesos de memoria y recalcula las medianas, el costo por evento y la aceleración desde `trials.csv`.

Antes de cronometrar, verificamos la longitud, la selección y el número de masas inválidas o ajustadas. Para masas y medias usamos tolerancias absoluta y relativa de $10^{-10}$ GeV y $10^{-12}$. En el archivo oficial, las masas finitas coincidieron exactamente y los dos métodos devolvieron `NaN` para la misma fila. Para comparar con la columna publicada fijamos un umbral de $0{,}02\ \mathrm{GeV}+0{,}001|M|$.

## Comparación con CMS

| Eventos | Coinciden entre métodos | Selección | Media (GeV) | Discrepancias con CMS |
|--------:|-----------------------:|----------:|------------:|----------------------:|
| 10.000 | 10.000 | 504 | 88,6132 | 1 |
| 50.000 | 50.000 | 2.285 | 88,2690 | 16 |
| 100.000 | 100.000 | 6.124 | 88,3781 | 40 |

## Protocolo

Tomamos los primeros 10.000, 50.000 y 100.000 eventos en el orden original. Preparamos ambas entradas antes de cronometrar el cálculo. Cada combinación tiene dos calentamientos y diez mediciones con `time.perf_counter_ns()`. Alternamos el orden de los métodos por repetición. El reloj del núcleo incluye fórmula, selección y entrega del resultado.

La corrida se hizo el 27 de noviembre de 2026 a las 02:54 UTC en Linux 7.2.11 (Arch, x86-64), con un Intel Core i7-14700F, 28 CPU lógicas y 15,44 GiB de RAM. Usamos Python 3.13.14, NumPy 2.5.5, Matplotlib 3.11.2 y psutil 7.2.2. Los parámetros quedan en `results/environment.json`.

Para repetir el experimento sin pisar la corrida citada, descargar el CSV según el README y ejecutar `uv run pytest` y `uv run python -m ecohep.benchmark --output results/reproduction`. Los CSV, las figuras y las comprobaciones se vuelven a generar en esa carpeta.

## Latencia con entradas preparadas

| Eventos | Python mediana (IQR), ms | NumPy mediana (IQR), ms | Python / NumPy |
|--------:|-------------------------:|------------------------:|---------------:|
| 10.000 | 1,6408 (0,0823) | 0,0921 (0,0320) | 17,82× |
| 50.000 | 8,4693 (0,3409) | 0,4017 (0,1518) | 21,08× |
| 100.000 | 16,8768 (0,1849) | 0,8508 (0,2671) | 19,84× |

Las barras abarcan los percentiles 25 a 75. IQR es su diferencia. La aceleración es el cociente de las medianas del mismo lote. A 100.000 filas, el IQR de NumPy equivale al 31 % de la mediana.

\newpage

## Latencia y costo por evento

![Latencia del cálculo por tamaño.](results/latency.png){width=90%}

![Costo del cálculo por evento.](results/per_event.png){width=90%}

El tiempo por evento divide la mediana por el tamaño del lote. Ambas curvas tienen un costo por fila parecido entre tamaños. A 100.000 filas, el bucle usó 0,16877 µs por evento y procesó 5,93 millones de eventos por segundo. NumPy usó 0,00851 µs por evento y procesó 117,54 millones por segundo con las columnas preparadas.

## Costo de preparación

En otra serie de diez ensayos por tamaño y método, cronometramos el recorrido completo desde las filas ya cargadas hasta el resultado. La preparación del bucle reutiliza las tuplas. NumPy convierte y reorganiza los datos en columnas contiguas. El reloj mide la preparación y el cálculo en el mismo ensayo, con una lectura al cruzar de una fase a otra. La descarga, el parseo del CSV y los gráficos se quedan fuera de la medición.

| Eventos | Python total, ms | Preparar NumPy (ms) | Calcular NumPy (ms) | NumPy total, ms |
|--------:|-----------------:|----------------------:|------------------:|----------------:|
| 10.000 | 1,6841 | 1,5263 | 0,0773 | 1,6065 |
| 50.000 | 8,5663 | 7,7857 | 0,3822 | 8,1578 |
| 100.000 | 17,7621 | 18,3225 | 0,7711 | 19,1066 |

\newpage

## Memoria

![Pico de asignaciones rastreadas durante el cálculo.](results/memory.png){width=80%}

| Eventos | Pico Python (MiB) | Pico NumPy (MiB) |
|--------:|------------------:|-----------------:|
| 10.000 | 0,326 | 0,394 |
| 50.000 | 1,647 | 1,958 |
| 100.000 | 3,265 | 3,913 |

Medimos un cálculo por método y tamaño en un proceso hijo nuevo. Iniciamos `tracemalloc` con la entrada ya preparada. El pico cuenta las asignaciones que el trazador registra durante esa llamada, incluidos los bloques de arreglos que NumPy incorpora al trazador. En 100.000 filas, el pico de NumPy superó al del bucle en 0,65 MiB, alrededor de 20 %. El trazador excluye entradas preexistentes, memoria del proceso ajena a la llamada y asignaciones nativas que no se registran (ref. 6).

El CSV de latencia conserva además las lecturas de RSS hechas justo antes y después de cada cálculo, con la salida aún en memoria. La mediana de la diferencia por ensayo fue 0 MiB en las seis combinaciones. Esas lecturas cubren el proceso y conservan el efecto de los asignadores. El trazador en un proceso separado permite observar temporales que pueden liberarse antes de la segunda lectura.

# Análisis y limitaciones

## Efecto del redondeo

Las 40 discrepancias tienen una masa publicada mediana de 0,76 GeV y máxima de 25,82 GeV. Ninguna cae en $[60,120]$ GeV. La selección sobre la columna de CMS también devuelve las mismas 6.124 posiciones. El error absoluto máximo entre masas finitas fue 0,8292 GeV. Surgió en `Run 166701, Event 670692710`, donde $E^2$ y $|\vec p|^2$ están en torno a 2,68 millones de GeV$^2$ y su diferencia es solo 48,46 GeV$^2$.

Para comprobar si la precisión del CSV basta para explicar las diferencias, asignamos a cada componente $v$ media unidad del último dígito. Tomamos el mayor valor entre $5\times 10^{-5}$ GeV y media unidad de la sexta cifra significativa. Sumamos los radios de los dos muones en cada componente total $s_j$ para obtener $\delta_j$. La propagación de primer orden da el radio $B=2\sum_j|s_j|\delta_j$ para $M^2$, en GeV$^2$. Intersectamos $[M^2-B,M^2+B]$ con valores no negativos y aplicamos la raíz a los extremos. El programa compara ese intervalo con $M$ publicado, al que también asigna media unidad del último dígito.

\newpage

`results/cms_rounding.json` muestra solapamiento en las 100.000 filas, incluidas las 40 discrepancias. Entre las masas finitas, el mayor error relativo fue 76,36 % en `Run 166033, Event 442121755`. El cálculo da 0,0887 GeV frente a 0,3752 GeV publicados. La banda propagada va de 0 a 0,4578 GeV. Un cambio absoluto de 0,2865 GeV produce un porcentaje grande cuando la masa de referencia es pequeña.

En `Run 166784, Event 47703178`, las componentes publicadas dan $M^2\approx -0{,}02944$ GeV$^2$, fuera de la banda de coma flotante del cálculo. La incertidumbre por redondeo de las columnas es mayor, con $B\approx 0{,}47818$ GeV$^2$. La banda física resultante va de 0 a 0,6699 GeV y contiene los 0,4148 GeV publicados. El CSV permite explicar el `NaN` sin ajustar el resultado ni recuperar las componentes originales. La comprobación es una estimación de primer orden basada en la precisión visible de los datos.

## Costo de preparar las columnas

El bucle ejecuta operaciones y decisiones de control una fila a la vez en el intérprete. NumPy aplica operaciones compiladas a columnas contiguas de `float64` y hace la selección en bloque. Con ello reduce el costo de manejar objetos Python y repetir instrucciones de control por evento. La corrida no identifica cuánto aporta cada optimización.

El total es la mediana de tiempos completos. Las medianas de las dos fases se calculan por separado y pueden sumar un valor distinto. Con 100.000 filas, la conversión sola demoró más que el recorrido completo del bucle. Para una única operación en ese lote, el bucle terminó unos 1,34 ms antes. Si las columnas ya están en NumPy o se reutilizan para varios cálculos, la conversión se paga una vez y cobra importancia la ventaja del núcleo.

## Alcance del experimento

El equipo usó el gobernador `powersave` y un procesador con ocho núcleos P y doce E. Dejamos la planificación al sistema y no fijamos afinidad. La frecuencia y el tipo de núcleo que atiende cada ensayo pueden contribuir a la dispersión. Los prefijos se solapan e incluyen las mismas filas al crecer. Cualquier inferencia sobre energía requeriría medir potencia, y la selección solo se interpreta dentro del extracto educativo (ref. 8).

# Conclusiones

Con las entradas preparadas, NumPy calculó y seleccionó las masas entre 17,82 y 21,08 veces más rápido en los tamaños medidos. Ambos métodos seleccionaron las mismas filas. A 100.000 eventos, el bucle terminó antes al contar la conversión de las tuplas y tuvo un pico de asignaciones rastreadas menor durante el cálculo. Para una sola pasada, la elección depende de cómo llegan los datos.

# Referencias

\small

1. CERN openlab. ODISSEE. <https://openlab.cern/odissee-online-data-intensive-solutions-for-science-in-the-exabytes-era/>
2. CERN openlab. Sustainable Infrastructures. <https://openlab.cern/sustainable-infrastructures/>
3. Thomas McCauley. *Events with two muons from 2011 (Primary dataset DoubleMu 2011A)*. CERN Open Data Portal, 2019. Registro 5201. <https://opendata.cern.ch/record/5201>
4. CERN Open Data Portal. Datasets derivados de Run2011A. Colección 545. <https://opendata.cern.ch/record/545>
5. Python. Temporizadores y rastreo de asignaciones. [`time.perf_counter_ns`](https://docs.python.org/3/library/time.html#time.perf_counter_ns) · [`tracemalloc`](https://docs.python.org/3/library/tracemalloc.html)
6. NumPy. Gestión de memoria. <https://numpy.org/doc/stable/reference/c-api/data_memory.html>
7. [psutil](https://psutil.readthedocs.io/) · [Matplotlib](https://matplotlib.org/stable/) · [pytest](https://docs.pytest.org/) · [uv](https://docs.astral.sh/uv/)
8. Intel. Especificaciones del [Core i7-14700F](https://www.intel.com/content/www/us/en/products/sku/236854/intel-core-i7-processor-14700f-33m-cache-up-to-5-40-ghz/specifications.html).
