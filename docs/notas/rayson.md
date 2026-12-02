# Notas de defensa: Rayson López

Parte: diapositivas 4 y 5 (validación y cómo medimos).

> Borrador preparado por Luis. Revísalo, cámbialo con tus palabras y haz commit desde la web.

## Qué voy a decir

**Diapositiva 4, validación.** Primero comprobamos que el cálculo está bien. En tres casos hechos a mano, V1, V2 y V3, las masas dan 10, 8 y 100 GeV, y los dos métodos lo reproducen. Después comparamos Python y NumPy sobre las 100.000 filas: las 100.000 masas coinciden. Luego comparamos con la masa que publica CMS y hay 40 discrepancias. El archivo trae las componentes redondeadas, y la masa al cuadrado es una resta de números enormes y casi iguales, así que ese redondeo se amplifica. Propagamos media unidad del último dígito a M² y luego a M. Con eso las 40 discrepancias quedan cubiertas por el redondeo, y también la fila con NaN. Además, las 40 masas publicadas están fuera de la ventana de 60 a 120 GeV, así que no cambian la selección.

**Diapositiva 5, cómo medimos.** Usamos los primeros 10.000, 50.000 y 100.000 eventos, en el orden del archivo. Para cada método y tamaño hacemos dos calentamientos y diez ensayos. Alternamos quién va primero: Python en los ensayos impares y NumPy en los pares. Reportamos la mediana y el IQR, que es la diferencia entre los percentiles 25 y 75. El reloj arranca con la entrada ya preparada y mide el cálculo, la selección y la entrega del resultado. Aparte repetimos el cronometraje desde las filas cargadas, para medir también la conversión de la entrada. Ese resultado lo explica Jorge.

## Preguntas que me pueden hacer

**¿Qué excluye el reloj?**
La descarga, la lectura y validación del CSV, la preparación de la entrada, las comprobaciones y los gráficos. Incluye masas, selección, media y construcción del resultado.

**Expliquen las 40 discrepancias con CMS.**
Son efecto del redondeo del CSV. Al propagar media unidad del último dígito, las 100.000 filas, con las 40, son compatibles con la masa publicada. Las 40 tienen una masa publicada mediana de 0,76 GeV y máxima de 25,82 GeV, y ninguna cae en la ventana.

**¿Cuál es la peor?**
En valor absoluto, Run 166701, Event 670692710: 6,961 GeV calculados frente a 7,790 publicados. En porcentaje, Run 166033, Event 442121755, con 76,36 %: 0,0887 frente a 0,3752 GeV. Es un porcentaje grande porque la masa de referencia es pequeña.

**¿Qué es la masa inválida?**
Run 166784, Event 47703178. M² sale en −0,0294 GeV², fuera de la banda de coma flotante, y queda como NaN. La incertidumbre por redondeo del CSV (0,478 GeV²) permite un valor positivo, y la banda contiene los 0,4148 GeV publicados. Es una estimación de primer orden.

**¿Por qué 16·epsilon y por qué el umbral de 0,02 GeV + 0,1 %?**
Los dos son márgenes que elegimos. El primero cubre el error aritmético de la resta en doble precisión y el segundo sirve para localizar casos. Ninguno es una cota demostrada.

**¿Por qué no float32?**
Empeoraría la resta entre números casi iguales.

**¿Por qué 2 calentamientos, 10 repeticiones y mediana?**
Son los mínimos que pedía la guía. La mediana resiste los valores atípicos. Con diez muestras no se puede dar un intervalo de confianza estrecho.

**¿Fijaron núcleo y frecuencia?**
No. El procesador mezcla núcleos P y E y el gobernador era `powersave`. Lo declaramos como limitación y lo mitigamos alternando el orden y usando mediana e IQR.

**¿Los prefijos son independientes?**
No, cada uno contiene al anterior. Muestran cómo escala el costo.
