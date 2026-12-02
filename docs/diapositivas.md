# EcoHEP · Guion de defensa

Presentación de 11 diapositivas para 12 a 15 minutos. [PDF](EcoHEP_defensa.pdf) · [PowerPoint](EcoHEP_defensa.pptx)

| # | Diapositiva | Qué mostrar |
|--:|-------------|------------|
| 1 | EcoHEP | Mismo cálculo, dos implementaciones |
| 2 | Datos CMS y CERN openlab | Colección 545, orden original, alcance educativo |
| 3 | Masa invariante | Cuatro-momentos, selección y valores inválidos |
| 4 | Validación y precisión | V1, V2, V3, concordancia y redondeo |
| 5 | Protocolo | Prefijos, calentamientos, repeticiones y orden alternado |
| 6 | Latencia | Figura del núcleo con entradas preparadas |
| 7 | Costo por evento | Figura y rendimiento para 100.000 filas |
| 8 | Preparación | Cómo cambia el resultado al contar la conversión |
| 9 | Memoria | Diferencia entre las instantáneas RSS y el pico rastreado |
| 10 | Alcance | Gobernador, planificación, muestra y alcance de las métricas |
| 11 | Demo | Comprobación corta y regeneración en una carpeta aparte |

## Demostración

Preparar el CSV según el README. Ejecutar desde la raíz del repositorio.

```sh
uv run pytest -q
uv run python -m ecohep.benchmark --sizes 10000 --verify-only
uv run python -m ecohep.benchmark --output results/demo
```

Mostrar el recuento y la media de la comprobación corta. Abrir `trials.csv`, `pipeline_summary.csv` y `cms_rounding.json` en la carpeta de la demo. Usar las figuras de la corrida citada en el informe para explicar el resultado.

## Preguntas de ensayo

- ¿Por qué una diferencia de 0,29 GeV llega al 76 %?
- ¿Cómo verificamos que un `NaN` proviene de los datos y el cálculo, y cómo informa el programa esa fila?
- ¿En qué etapa se paga la conversión de tuplas a columnas?
- ¿Por qué son distintos el pico rastreado y la variación de RSS?
