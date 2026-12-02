# Notas de defensa: Jorge Fuentes

Parte: diapositivas 6 a 8 (tiempos y costo de preparar los datos).

> Borrador preparado por Luis. Revísalo, cámbialo con tus palabras y haz commit desde la web.

## Qué voy a decir

**Diapositiva 6, latencia.** Con la entrada ya preparada, NumPy es entre 17,82 y 21,08 veces más rápido que el bucle, según el tamaño. Con 100.000 filas la mediana del bucle es 16,88 ms y la de NumPy 0,85 ms, una aceleración de 19,84. Las barras del gráfico van del percentil 25 al 75. En 100.000 filas, el IQR de NumPy es el 31 % de su mediana, así que los decimales de la aceleración no son firmes. Lo que defendemos es el orden de magnitud.

**Diapositiva 7, costo por evento.** Dividimos la mediana entre el tamaño del lote. Con 100.000 filas, el bucle gasta 0,16877 microsegundos por evento y NumPy 0,00851. Eso es 5,93 millones de eventos por segundo contra 117,54 millones. NumPy aplica la fórmula a columnas contiguas en código compilado, y evita repetir instrucciones del intérprete en cada fila. A cambio reserva arreglos temporales. Nuestra corrida no separa cuánto aporta cada mejora.

**Diapositiva 8, la preparación cuenta.** Repetimos el cronometraje desde las filas cargadas hasta el resultado. El bucle reutiliza sus tuplas y casi no prepara nada. NumPy tiene que convertirlas en columnas. Con 100.000 filas, NumPy tarda 18,32 ms en preparar y 0,77 ms en calcular. El total es 19,11 ms para NumPy y 17,76 ms para el bucle. Para una sola operación, el bucle termina unos 1,34 ms antes. Si los datos ya están en arreglos o se reutilizan en varios cálculos, la conversión se paga una vez y la ventaja del núcleo sí cuenta. Lo que no medimos aquí es la lectura del CSV.

## Preguntas que me pueden hacer

**¿Y de extremo a extremo, sigue ganando NumPy?**
Con una sola pasada y 100.000 filas, no: 19,11 ms frente a 17,76 ms. La conversión sola demora más que el recorrido completo del bucle. La ventaja aparece si los datos ya están en arreglos o se reutilizan. La lectura del CSV queda fuera de la medición.

**¿Por qué NumPy es más rápido en el cálculo?**
Recorre `float64` contiguos en código compilado, sin crear un objeto Python por operación. Reserva arreglos temporales a cambio.

**¿La aceleración es 19×?**
Es la de esta corrida en este equipo: 17,82, 21,08 y 19,84 según el tamaño. Defendemos el orden de magnitud.

**¿170 ns por evento en Python no es demasiado rápido?**
El bucle recibe tuplas de `float` ya parseadas y hace pocas operaciones por evento. El tiempo excluye el parseo del CSV y la preparación.

**¿Por qué los totales no son la suma de las fases?**
Cada mediana se calcula por separado. Por eso la suma de las medianas de las fases puede diferir del total.

**¿Fijaron núcleo y frecuencia?**
No. El procesador mezcla núcleos P y E y el gobernador era `powersave`. Es una limitación que puede ensanchar la dispersión.

**¿Los prefijos son independientes?**
No, cada uno contiene al anterior. Muestran cómo escala el costo.

**¿Miden energía?**
No. Solo tiempo y memoria.
