# Notas de defensa: Luis Tenorio

Parte: diapositivas 9 a 11 (memoria, alcance y demo).

## Qué voy a decir

**Diapositiva 9, memoria.** Medimos la memoria de dos maneras y no dicen lo mismo. Las lecturas de RSS antes y después del cálculo dieron una diferencia mediana de 0 MiB en las seis combinaciones, porque el proceso ya tenía reservada esa memoria. Por eso medimos también el pico con `tracemalloc`, un cálculo por método en un proceso nuevo. Con 100.000 filas, el pico de Python fue 3,265 MiB y el de NumPy 3,913 MiB. NumPy usó unos 0,65 MiB más, alrededor de un 20 %, por los arreglos temporales.

**Diapositiva 10, alcance.** Estos números valen para este equipo: un i7-14700F con ocho núcleos P y doce E y el gobernador `powersave`. No fijamos afinidad ni frecuencia, así que eso puede ensanchar la dispersión. Los prefijos de 10.000, 50.000 y 100.000 filas se solapan, de modo que muestran escalado y no muestras independientes. No medimos energía, y la selección solo se interpreta dentro de este extracto educativo.

**Diapositiva 11, demo.** Desde la raíz del repositorio escribo:
1. `uv run python -m ecohep.benchmark --sizes 10000 --verify-only`
2. Señalo en la salida las 504 filas seleccionadas de 10.000 y la media de 88,61 GeV.
3. Muestro que los dos métodos no discrepan entre sí y que hay una sola discrepancia con CMS (Run 166701).
4. Si sobra tiempo, `uv run python -m ecohep.benchmark --output results/demo`, que no pisa los resultados del informe.

Si falla: si falta el CSV, digo que no se descargó en este equipo y sigo con las figuras y las tablas del informe. El README tiene el comando de descarga y el SHA-256. Probé el comando de la demo y termina bien.

## Preguntas que me pueden hacer

**¿Qué método usa menos memoria?**
Según el pico rastreado, Python en estos tamaños: 3,265 MiB frente a 3,913 MiB con 100.000 filas. Las lecturas de RSS no sirven para comparar, porque dieron 0 MiB de diferencia en los dos métodos.

**¿Cómo medirían el pico de verdad?**
Con un proceso nuevo por método y tamaño. Es lo que hicimos con `tracemalloc`, con la entrada ya preparada. Excluye las entradas existentes y las asignaciones nativas que el trazador no registra.

**¿Miden energía o sostenibilidad?**
No. Solo tiempo y memoria. Para energía haría falta medir potencia.

**¿Fijaron núcleo y frecuencia?**
No. El procesador mezcla núcleos P y E y el gobernador era `powersave`. Dejamos la planificación al sistema y lo declaramos como limitación.

**¿Los prefijos son independientes?**
No. Cada uno contiene al anterior, así que muestran cómo escala el costo y no son muestras estadísticas distintas.

**¿El pico cerca de 88 GeV es el bosón Z?**
Está en la región del Z, pero es la media de una ventana, sin ajuste ni fondo. El extracto es educativo y no permite conclusiones físicas.

**¿Cómo lo reproduzco?**
Siguiendo el README: `uv sync --locked`, descargar el CSV y comprobar el SHA-256, `uv run pytest` y `uv run python -m ecohep.benchmark --output results/reproduction`.

**¿Qué pasa si los métodos discrepan?**
`compare` lanza un error antes de exportar y el comando sale con código 1.

**¿Escalaría a un clúster?**
No lo probamos. Son 100.000 filas en un proceso y un equipo.
