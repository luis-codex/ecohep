
# Notas de defensa: Rayson López

Parte: diapositivas 4 y 5 (validación y cómo medimos).

## Qué voy a decir

**Diapositiva 4, validación.** Antes de comparar los tiempos de ejecución, necesitábamos comprobar que ambas implementaciones resolvían correctamente el mismo problema, ya que no tendría sentido que un método fuera más rápido si sus resultados fueran incorrectos.

Para ello, realizamos tres niveles de validación. Primero, utilizamos tres casos de prueba calculados manualmente, V1, V2 y V3, cuyas masas esperadas eran de 10, 8 y 100 GeV. Tanto Python como NumPy reprodujeron correctamente estos resultados.

Después, comparamos ambas implementaciones sobre los 100.000 eventos del conjunto de datos y verificamos que sus resultados eran numéricamente equivalentes dentro de las tolerancias establecidas.

Finalmente, contrastamos las masas calculadas con las publicadas por CMS e identificamos 40 discrepancias que superaban nuestro umbral de tolerancia.

Estas diferencias son compatibles con el redondeo de las componentes del archivo CSV. Al calcular la masa invariante, realizamos una resta entre cantidades que pueden ser muy grandes y cercanas entre sí. Por esta razón, pequeñas variaciones en los datos de entrada pueden amplificarse en el resultado final.

Para comprobarlo, estimamos la incertidumbre tomando media unidad del último dígito de cada componente y la propagamos primero a la masa al cuadrado y posteriormente a la masa. Los resultados mostraron que las 40 discrepancias y el caso con NaN son compatibles con la incertidumbre estimada por redondeo.

Además, las 40 masas publicadas se encuentran fuera de nuestra ventana de selección, establecida entre 60 y 120 GeV, por lo que estas discrepancias no modifican la selección de eventos.

De esta manera, comprobamos la equivalencia numérica de ambas implementaciones antes de evaluar su rendimiento.

**Diapositiva 5, cómo medimos.** Una vez validada la equivalencia de los resultados, establecimos una metodología para comparar el rendimiento de ambas implementaciones bajo condiciones comparables.

Utilizamos tres tamaños de entrada: 10.000, 50.000 y 100.000 eventos, respetando el orden original del archivo. Esto nos permitió analizar cómo evoluciona el tiempo de procesamiento conforme aumenta el volumen de datos.

Para cada método y tamaño realizamos dos ejecuciones de calentamiento y diez ensayos cronometrados. También alternamos el orden de ejecución: Python primero en los ensayos impares y NumPy primero en los pares, con el objetivo de reducir posibles sesgos asociados al orden de ejecución.

Como indicadores estadísticos utilizamos la mediana y el rango intercuartílico, conocido como IQR. La mediana representa el tiempo típico de ejecución y reduce la influencia de valores atípicos, mientras que el IQR mide la dispersión del 50 % central de las observaciones.

En el benchmark principal, el cronómetro comienza cuando los datos ya están preparados. Medimos específicamente el cálculo de las masas, la selección de eventos, el cálculo de la media y la construcción del resultado, excluyendo operaciones externas como la descarga y la lectura del archivo CSV.

Adicionalmente, realizamos una segunda medición desde las filas previamente cargadas, incluyendo el costo de convertir los datos al formato requerido por cada implementación.

Esto nos permitió diferenciar el rendimiento del procesamiento computacional del costo asociado a la preparación de los datos.

Los resultados obtenidos mediante esta metodología serán explicados por mi compañero Jorge.

## Preguntas que me pueden hacer

**¿Qué excluye el reloj?**

El benchmark principal excluye la descarga, la lectura y validación del CSV, la preparación de los datos de entrada, las comprobaciones posteriores y la generación de gráficos. Únicamente incluye el cálculo de las masas, la selección de eventos, el cálculo de la media y la construcción del resultado. La segunda medición incorpora también la conversión de los datos previamente cargados.

**Expliquen las 40 discrepancias con CMS.**

Las discrepancias son compatibles con la precisión decimal limitada de las componentes del CSV. Al calcular la masa invariante, la resta entre magnitudes cercanas puede amplificar pequeñas diferencias introducidas por el redondeo. Mediante la propagación de media unidad del último dígito, comprobamos que las 100.000 filas son compatibles con las masas publicadas por CMS dentro de los intervalos estimados. Las 40 discrepancias tienen una masa publicada mediana de 0,76 GeV y una máxima de 25,82 GeV, por lo que ninguna pertenece a la ventana de selección de 60 a 120 GeV.

**¿Cuál es la peor?**

En términos de diferencia absoluta, corresponde al Run 166701, Event 670692710, con una masa calculada de 6,961 GeV frente a los 7,790 GeV publicados.

En términos porcentuales, corresponde al Run 166033, Event 442121755, con una diferencia del 76,36 %: 0,0887 GeV calculados frente a 0,3752 GeV publicados. El porcentaje es considerable porque la masa utilizada como referencia es pequeña, lo que amplifica el error relativo.

**¿Qué es la masa inválida?**

Corresponde al Run 166784, Event 47703178. Durante el cálculo obtuvimos una masa al cuadrado de −0,0294 GeV², cuyo valor negativo supera la tolerancia establecida para los errores de coma flotante. Por esta razón, el resultado se representa como NaN.

Sin embargo, la incertidumbre estimada por el redondeo del CSV es de 0,478 GeV², lo que permite considerar valores positivos de la masa al cuadrado. El intervalo resultante contiene los 0,4148 GeV publicados por CMS. Cabe aclarar que esta propagación de incertidumbre corresponde a una aproximación de primer orden.

**¿Por qué 16·epsilon y por qué el umbral de 0,02 GeV + 0,1 %?**

Son dos márgenes establecidos como parte de la metodología. El primero permite tratar pequeños valores negativos de la masa al cuadrado que pueden estar asociados a errores aritméticos de coma flotante en doble precisión.

El segundo combina una tolerancia absoluta de 0,02 GeV con una tolerancia relativa del 0,1 %, permitiendo identificar discrepancias tanto en masas pequeñas como en masas grandes.

Ambos son criterios operativos definidos para el experimento, no cotas de error demostradas matemáticamente.

**¿Por qué no float32?**

Porque float32 proporciona una precisión numérica inferior a float64. En el cálculo de la masa invariante realizamos restas entre magnitudes que pueden ser muy grandes y cercanas entre sí. Utilizar una precisión inferior podría amplificar los errores numéricos y producir resultados menos confiables.

**¿Por qué 2 calentamientos, 10 repeticiones y mediana?**

Los dos calentamientos y las diez repeticiones corresponden a los mínimos establecidos por la guía del experimento.

Los calentamientos permiten reducir la influencia de las condiciones iniciales de ejecución. Las repeticiones permiten observar la variabilidad de los tiempos, mientras que la mediana reduce la influencia de posibles valores atípicos.

Complementamos la mediana con el IQR, calculado como la diferencia entre los percentiles 75 y 25. Sin embargo, reconocemos que diez observaciones son insuficientes para garantizar un intervalo de confianza estrecho.

**¿Fijaron núcleo y frecuencia?**

No. El procesador utiliza una arquitectura híbrida con núcleos de rendimiento (P-cores) y eficiencia (E-cores), y el gobernador de frecuencia estaba configurado en `powersave`.

Esto puede introducir variaciones en los tiempos de ejecución debido a la asignación de núcleos y a los cambios de frecuencia del procesador.

Lo documentamos como una limitación experimental y buscamos reducir su influencia mediante la alternancia del orden de ejecución, las repeticiones y el uso de la mediana y el IQR. Estas medidas mitigan posibles sesgos, pero no los eliminan completamente.

**¿Los prefijos son independientes?**

No. Los conjuntos de datos son acumulativos: los primeros 10.000 eventos están contenidos dentro de los 50.000, y estos, a su vez, dentro de los 100.000.

El objetivo no es obtener muestras estadísticamente independientes, sino analizar cómo escala el costo computacional de ambas implementaciones conforme aumenta el volumen de datos, manteniendo un criterio de selección reproducible.
