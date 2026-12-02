# Estado de EcoHEP

| Entregable | Estado | Evidencia |
|:-----------|:-------|:----------|
| E1 | Preparado para publicación | Git local, [README en inglés](README.md), versión 0.1.0, `.python-version`, `pyproject.toml` y `uv.lock`. El historial, la etiqueta y el enlace de GitHub quedan a cargo del usuario. |
| E2 | Completo | CSV del [portal oficial](https://opendata.cern.ch/record/545) con 100.000 filas, 13.935.840 bytes, Adler-32 `5b87a72a` y SHA-256 verificado. El README incluye la licencia y la comprobación con `sha256sum -c`. |
| E3 | Completo | [Bucle Python y NumPy](ecohep/dimuon.py) por el mismo [comando](ecohep/benchmark.py). |
| E4 | Completo | 15 pruebas, incluidos V1–V3, infinito en PT03 y cálculo desde los ensayos crudos en PT10. [Validación](results/validation.json) registra concordancia entre variantes. La [auditoría](results/cms_rounding.json) cubre las 100.000 filas, las 40 discrepancias y una masa inválida. |
| E5 | Completo | Dos calentamientos y diez ensayos por método y tamaño. Series separadas para cálculo con entrada preparada y para preparación más cálculo. RSS antes y después, más un pico de asignaciones rastreadas por tamaño y método en procesos nuevos. |
| E6 | Completo | [60 ensayos de cálculo](results/trials.csv), [60 ensayos de preparación y cálculo](results/pipeline.csv), [medianas del núcleo](results/summary.csv), [medianas de ambas fases](results/pipeline_summary.csv), [seis picos](results/memory_peaks.csv) y figuras de [latencia](results/latency.png), [costo por evento](results/per_event.png) y [memoria](results/memory.png). |
| E7 | Completo | Informe de seis páginas en [Markdown](docs/informe.md) y [PDF](docs/informe.pdf). |
| E8 | Completo | [PowerPoint de 11 diapositivas](docs/EcoHEP_defensa.pptx), [generador](docs/build_slides.py) y [guion de la demo](docs/diapositivas.md). Queda el ensayo del equipo. |

## Resultados del archivo oficial

| Filas | Aceleración del núcleo NumPy | Preparación y cálculo Python / NumPy (ms) | Pico rastreado Python / NumPy (MiB) |
|------:|-----------------------------:|-----------------------------------------:|------------------------------------:|
| 10.000 | 17,82× | 1,684 / 1,607 | 0,326 / 0,394 |
| 50.000 | 21,08× | 8,566 / 8,158 | 1,647 / 1,958 |
| 100.000 | 19,84× | 17,762 / 19,107 | 3,265 / 3,913 |

En 100.000 filas, la mediana de NumPy fue 18,322 ms de preparación y 0,771 ms de cálculo en la serie que mide ambas fases. Las 40 discrepancias con CMS tienen una masa publicada mediana de 0,75665 GeV y máxima de 25,8176 GeV. Ninguna cae en la ventana entre 60 y 120 GeV. El diagnóstico se puede comprobar en el JSON de auditoría.

## Verificación

El gate de Python usa el lock de uv, Ruff y pytest. La reproducción escribe en una carpeta aparte para conservar la corrida citada.

```sh
uv sync --locked
uv run ruff format --check
uv run ruff check
uv run pytest
uv run python -m ecohep.benchmark --sizes 10000 --verify-only
uv run python -m ecohep.benchmark --output results/reproduction
jq -e '.within_rounding_envelope == 100000 and
       .discrepancies_within_rounding_envelope == 40 and
       .invalid_within_rounding_envelope == 1' results/reproduction/cms_rounding.json
pandoc docs/informe.md --pdf-engine=xelatex -o docs/informe.pdf
uv run python docs/build_slides.py
```

Los tiempos y picos citados corresponden a la corrida registrada por `results/environment.json` en un i7-14700F con el gobernador `powersave`. Para recalcular las medianas desde los ensayos:

```sh
duckdb -csv -c "
SELECT events, method, count(*) AS trials, median(elapsed_ns)/1e6 AS median_ms
FROM read_csv_auto('results/trials.csv') GROUP BY ALL ORDER BY events, method;"
```
