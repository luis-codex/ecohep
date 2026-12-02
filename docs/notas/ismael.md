# Notas de defensa: Ismael Silva

Parte: diapositivas 1 a 3 (intro, datos de CMS y masa invariante). Unos 3 a 4 minutos.

## Qué voy a decir

**Diapositiva 1 (EcoHEP).** Lo que hicimos fue tomar un mismo cálculo y hacerlo de dos formas: con un bucle de Python y con NumPy. El cálculo es la masa invariante de pares de muones. Queríamos ver cuánto tarda y cuánta memoria usa cada forma, y asegurarnos de que las dos den exactamente el mismo resultado. Es un proyecto académico del programa de preparación CERN de ESPE, no una colaboración oficial con CERN.

**Diapositiva 2 (Datos CMS y CERN openlab).** Los datos vienen del portal de datos abiertos del CERN, de un archivo educativo con 100.000 eventos de dos muones registrados en 2011. Es público y de uso libre. Antes de usarlo comprobamos que el archivo estuviera completo y sin cambios, con su suma de verificación. Lo trabajamos en el mismo orden en que viene. Y como es un extracto pensado para enseñar, no sacamos conclusiones de física; CMS y CERN no avalan nuestro trabajo.

**Diapositiva 3 (Masa invariante).** Para cada evento sumamos la energía y el momento de los dos muones y con eso calculamos la masa. Después nos quedamos con los eventos cuya masa está entre 60 y 120 GeV: salen 6.124 y su promedio es 88,38 GeV. Un detalle: la fórmula es una resta entre dos números casi iguales, y por el redondeo a veces da un negativo muy pequeño. Si es diminuto, lo tratamos como cero. Si es más grande que eso, dejamos esa masa como no válida (NaN) en su lugar y la contamos aparte. En el archivo oficial solo hay una así.

## Preguntas que me pueden hacer

**¿Qué es la masa inválida?**
Es un evento (Run 166784, Event 47703178) donde la resta da un negativo, y no tan pequeño como para tratarlo como cero. Lo marcamos como NaN y lo contamos. El archivo trae los números redondeados, y ese redondeo alcanza para que el valor real sea positivo: la masa publicada, 0,4148 GeV, cabe dentro de lo que permite ese redondeo. Es una estimación aproximada, no una prueba exacta.

**¿Por qué usaron 16·epsilon?**
Es el margen que elegimos para el error normal de la resta en doble precisión. Es una decisión nuestra, no algo demostrado, y no cubre el redondeo que ya traen los datos.

**¿Por qué no float32 o una fórmula con masas y ángulos?**
float32 empeoraría el problema de la resta entre números casi iguales, y la guía del proyecto pedía la fórmula con energía y momento.

**¿El pico cerca de 88 GeV es el bosón Z?**
Está cerca de la región del Z, que ronda los 91 GeV, pero nosotros solo calculamos un promedio dentro de una ventana, sin ajuste ni modelo del fondo. Con este extracto educativo no podemos concluir nada de física; sirve para comparar los dos métodos.
