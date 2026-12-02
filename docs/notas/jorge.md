# Notas de defensa: Jorge Fuentes

Parte: diapositivas 6 a 8 (tiempos y costo de preparar los datos).

> Borrador preparado por Luis. Revísalo, cámbialo con tus palabras y haz commit desde la web.

## Qué voy a decir

**Diapositiva 6, latencia.** Cuando los datos ya están listos para usarse, NumPy es más o menos 20 veces más rápido que el bucle normal de Python. Según el tamaño de la prueba, la diferencia va de unas 18 a unas 21 veces. Por ejemplo, con 100.000 filas el bucle tarda unos 17 milisegundos y NumPy menos de 1.
Las barras del gráfico no muestran un solo valor. Muestran el rango donde cayeron la mayoría de las mediciones. En NumPy ese rango varía bastante, así que no nos fijaríamos en los decimales. Lo que sí podemos asegurar es que NumPy es como diez veces o más rápido, no apenas un poquito.

**Diapositiva 7, costo por evento.** Aquí dividimos el tiempo total entre la cantidad de datos para ver cuánto cuesta procesar cada uno. Con 100.000 filas, el bucle procesa unos 6 millones de datos por segundo y NumPy unos 117 millones.
¿Por qué pasa esto? El bucle de Python va fila por fila y repite el mismo trabajo cada vez. NumPy, en cambio, agarra toda la columna de una vez y la procesa con código mucho más rápido por dentro. Eso sí, para hacerlo necesita algo más de memoria temporal. Con nuestra prueba no podemos decir cuánto de la mejora viene de cada cosa.

**Diapositiva 8, la preparación cuenta.** Ahora medimos todo el proceso, no solo el cálculo. El bucle trabaja directo con los datos tal como vienen. NumPy primero tiene que reorganizarlos a su formato, y eso toma tiempo.
Con 100.000 filas, NumPy se demora unos 18 milisegundos solo en preparar los datos, y menos de 1 en calcular. Al sumarlo todo, NumPy tarda unos 19 ms y el bucle unos 18 ms. O sea, si solo vas a hacer el cálculo una vez, el bucle termina un poquito antes.
¿Cuándo conviene NumPy entonces? Cuando los datos ya vienen en su formato o cuando vas a hacer varios cálculos sobre los mismos datos. Ahí la preparación se paga una sola vez y después todo va mucho más rápido. Algo que no medimos fue el tiempo de leer el archivo CSV.

## Preguntas que me pueden hacer

**¿Y de extremo a extremo, sigue ganando NumPy?**
Si es un solo cálculo, no. Con 100.000 filas, NumPy tarda 19 ms y el bucle 18 ms, porque solo preparar los datos ya le toma más que todo el bucle. NumPy gana cuando los datos ya están listos o se usan varias veces. Y ojo, no medimos la lectura del archivo.

**¿Por qué NumPy es más rápido en el cálculo?**
Porque procesa todos los números de golpe con código muy optimizado, en vez de ir uno por uno como Python. A cambio usa algo más de memoria.

**¿La aceleración es 19×?**
Ese número es solo de nuestra prueba y en nuestra computadora. Salió entre 18 y 21 según el tamaño. Lo que defendemos es que es muchas veces más rápido, no el número exacto.

**¿170 ns por evento en Python no es demasiado rápido?**
Es que le dimos los datos ya listos y hace pocas operaciones por fila. Además, ese tiempo no incluye leer el archivo ni preparar nada.

**¿Por qué los totales no son la suma de las fases?**
Porque cada tiempo es el valor del medio de su propio grupo de mediciones, calculado por separado. Por eso no tienen que cuadrar exacto al sumarlos.

**¿Fijaron núcleo y frecuencia?**
No. El procesador tiene núcleos rápidos y núcleos de ahorro, y estaba en modo ahorro de energía. Eso puede hacer que los tiempos varíen más. Es una limitación de la prueba.

**¿Los prefijos son independientes?**
No. Cada prueba grande incluye los datos de la más pequeña. Sirven para ver cómo crece el tiempo cuando hay más datos.

**¿Miden energía?**
No. Solo tiempo y memoria.
