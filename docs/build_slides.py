"""Build the defense deck from the recorded benchmark snapshot."""

import csv
import json
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Inches, Pt

DOCS = Path(__file__).resolve().parent
RESULTS = DOCS.parent / "results"
PAPER = "FAFAF7"
INK = "172C3A"
TEAL = "146C71"
SEA = "A1DFCE"
MUTED = "526770"
LIGHT = "D7E2E6"
WHITE = "FFFFFF"


def text(
    slide,
    value,
    x,
    y,
    width,
    height,
    size,
    color=INK,
    *,
    bold=False,
    font="Liberation Sans",
):
    shape = slide.shapes.add_textbox(*(Inches(n) for n in (x, y, width, height)))
    frame = shape.text_frame
    frame.word_wrap = True
    frame.margin_left = frame.margin_right = frame.margin_top = frame.margin_bottom = 0
    frame.text = value
    for paragraph in frame.paragraphs:
        paragraph.font.name = font
        paragraph.font.size = Pt(size)
        paragraph.font.bold = bold
        paragraph.font.color.rgb = RGBColor.from_string(color)


def rectangle(slide, x, y, width, height, color):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, *(Inches(n) for n in (x, y, width, height))
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = RGBColor.from_string(color)
    shape.line.fill.background()


def add_slide(deck, title, *, dark=False):
    slide = deck.slides.add_slide(deck.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = RGBColor.from_string(INK if dark else PAPER)
    rectangle(slide, 0.72, 0.46, 0.45, 0.055, SEA if dark else TEAL)
    text(slide, title, 0.72, 0.72, 11.9, 0.86, 37, WHITE if dark else INK, bold=True)
    footer_color = LIGHT if dark else MUTED
    text(slide, "EcoHEP  /  Grupo 4", 0.72, 7.06, 4, 0.23, 11, footer_color)
    text(
        slide, str(len(deck.slides)).zfill(2), 12.12, 7.06, 0.42, 0.23, 11, footer_color
    )
    return slide


def section(slide, title, body, x, y, width):
    text(slide, title, x, y, width, 0.47, 21, TEAL, bold=True)
    text(slide, body, x, y + 0.56, width, 1.30, 21)


def stat(slide, value, label, x, y, width):
    text(slide, value, x, y, width, 0.68, 36, TEAL, bold=True)
    text(slide, label, x, y + 0.76, width, 0.81, 17, MUTED)


def plot_slide(deck, title, filename, value, label, notes):
    slide = add_slide(deck, title)
    slide.shapes.add_picture(
        str(RESULTS / filename), Inches(0.74), Inches(2.03), width=Inches(8.63)
    )
    stat(slide, value, label, 9.67, 2.18, 2.94)
    text(slide, notes, 9.67, 3.93, 2.94, 2.11, 17)
    return slide


def number(value, digits=2):
    return f"{float(value):.{digits}f}".replace(".", ",")


def read_100k(filename):
    with (RESULTS / filename).open(encoding="utf-8", newline="") as source:
        return {
            row["method"]: row
            for row in csv.DictReader(source)
            if row["events"] == "100000"
        }


def main():
    deck = Presentation()
    deck.slide_width = Inches(13.3333)
    deck.slide_height = Inches(7.5)
    deck.core_properties.title = "EcoHEP | Defensa técnica"
    deck.core_properties.author = "Grupo 4"
    kernel = read_100k("summary.csv")
    pipeline = read_100k("pipeline_summary.csv")
    peaks = read_100k("memory_peaks.csv")
    validation = json.loads((RESULTS / "validation.json").read_text())[-1]
    rounding = json.loads((RESULTS / "cms_rounding.json").read_text())

    slide = add_slide(deck, "EcoHEP", dark=True)
    text(
        slide,
        "Masa invariante de dos muones",
        0.72,
        2.0,
        11.7,
        1.02,
        43,
        WHITE,
        bold=True,
    )
    text(
        slide,
        "Bucle Python y NumPy sobre 100.000 eventos de CMS",
        0.74,
        3.17,
        11.6,
        0.69,
        27,
        SEA,
    )
    text(
        slide,
        "Ismael Silva · Luis Tenorio · Rayson López · Jorge Fuentes",
        0.74,
        5.65,
        11.75,
        0.54,
        19,
        LIGHT,
    )
    text(
        slide,
        "EcoHEP es un proyecto académico del programa de preparación de la ESPE. "
        "No es una colaboración oficial con CERN.",
        0.74,
        6.36,
        11.75,
        0.35,
        14,
        LIGHT,
    )

    slide = add_slide(deck, "Datos CMS y CERN openlab")
    section(
        slide,
        "Cómputo científico",
        "ODISSEE estudia flujos para datos del HL-LHC y otras infraestructuras. Medimos una operación en un equipo.",
        0.74,
        1.91,
        5.64,
    )
    section(
        slide,
        "Un archivo público",
        "Dimuon_DoubleMu.csv contiene 100.000 eventos de 2011 en su orden original. El conjunto educativo se publica bajo CC0 1.0.",
        6.91,
        1.91,
        5.52,
    )
    rectangle(slide, 0.74, 4.59, 11.79, 0.018, LIGHT)
    text(
        slide,
        "CERN Open Data · registro 5201 · colección 545",
        0.74,
        4.97,
        11.7,
        0.47,
        23,
        INK,
        bold=True,
    )
    text(
        slide,
        "Descarga verificada con SHA-256. El extracto sirve para educación.",
        0.74,
        5.62,
        11.7,
        0.7,
        19,
        MUTED,
    )

    slide = add_slide(deck, "Masa invariante")
    text(
        slide,
        "M² = E² − |p|²",
        0.74,
        1.93,
        11.8,
        1.14,
        44,
        TEAL,
        bold=True,
    )
    text(
        slide,
        "E y cada componente de p son las sumas de los dos muones.",
        0.74,
        3.06,
        11.8,
        0.55,
        23,
    )
    section(
        slide,
        "Resultado",
        "Una masa por fila, índices en [60, 120] GeV y media de la selección.",
        0.74,
        4.25,
        5.50,
    )
    section(
        slide,
        "Valor inválido",
        "Un M² negativo fuera de la banda de coma flotante deja un NaN en la fila.",
        6.91,
        4.25,
        5.52,
    )

    slide = add_slide(deck, "Validación y precisión")
    stat(
        slide, "10 / 8 / 100", "GeV en los casos manuales V1, V2 y V3", 0.74, 1.86, 3.55
    )
    stat(
        slide,
        f"{validation['events']:,}".replace(",", "."),
        "masas coincidentes entre los dos métodos",
        4.61,
        1.86,
        3.63,
    )
    stat(
        slide,
        f"{rounding['discrepancies_within_rounding_envelope']} / {rounding['discrepancies']}",
        "discrepancias CMS cubiertas por el redondeo",
        8.60,
        1.86,
        3.85,
    )
    rectangle(slide, 0.74, 3.74, 11.79, 0.018, LIGHT)
    text(
        slide,
        "Propagamos media unidad del último dígito a M² y luego a M.",
        0.74,
        4.12,
        11.6,
        0.52,
        23,
    )
    text(
        slide,
        "La banda cubre también la fila con NaN. Las 40 masas publicadas quedan fuera de la ventana de selección.",
        0.74,
        4.99,
        11.4,
        0.99,
        22,
    )

    slide = add_slide(deck, "Cómo medimos")
    section(
        slide,
        "Mismos prefijos",
        "10.000, 50.000 y 100.000 filas. Dos calentamientos y diez ensayos por método y tamaño.",
        0.74,
        1.88,
        5.48,
    )
    section(
        slide,
        "Orden alternado",
        "Python primero en ensayos impares, NumPy primero en los pares. Reportamos medianas e IQR.",
        6.91,
        1.88,
        5.48,
    )
    section(
        slide,
        "Núcleo",
        "El reloj empieza con la entrada ya preparada. Mide cálculo, selección y entrega del resultado.",
        0.74,
        4.34,
        5.48,
    )
    section(
        slide,
        "Serie aparte",
        "Repetimos el cronometraje desde las filas cargadas para medir también la conversión de la entrada.",
        6.91,
        4.34,
        5.48,
    )

    plot_slide(
        deck,
        "Latencia con entrada preparada",
        "latency.png",
        number(kernel["numpy"]["speedup"]) + "×",
        "aceleración en 100.000 filas",
        f"Medianas de {number(kernel['python']['median_ms'])} ms en Python y {number(kernel['numpy']['median_ms'])} ms en NumPy. Las barras van de P25 a P75.",
    )
    plot_slide(
        deck,
        "Costo por evento",
        "per_event.png",
        number(kernel["numpy"]["microseconds_per_event"], 5),
        "µs por evento con NumPy en el lote mayor",
        "NumPy ejecuta la fórmula en bloques de datos contiguos y reduce el trabajo del intérprete por fila.",
    )

    slide = add_slide(deck, "La preparación cuenta")
    stat(
        slide,
        number(pipeline["python"]["median_total_ms"]) + " ms",
        "Bucle Python · preparación y cálculo",
        0.74,
        1.94,
        5.72,
    )
    stat(
        slide,
        number(pipeline["numpy"]["median_total_ms"]) + " ms",
        "NumPy · preparación y cálculo",
        6.91,
        1.94,
        5.40,
    )
    rectangle(slide, 0.74, 3.77, 11.79, 0.018, LIGHT)
    prep = number(pipeline["numpy"]["median_prepare_ms"])
    calc = number(pipeline["numpy"]["median_calculate_ms"])
    text(
        slide,
        f"100.000 filas: NumPy tarda {prep} ms en preparar y {calc} ms en calcular.",
        0.74,
        4.17,
        11.6,
        0.9,
        23,
    )
    text(
        slide,
        "Con un único cálculo, el bucle acaba antes en este lote. Reutilizar las columnas reparte el costo de la conversión.",
        0.74,
        5.31,
        11.5,
        1.0,
        22,
    )

    peak_python = number(int(peaks["python"]["peak_traced_bytes"]) / 1024**2)
    peak_numpy = number(int(peaks["numpy"]["peak_traced_bytes"]) / 1024**2)
    plot_slide(
        deck,
        "Pico de memoria durante el cálculo",
        "memory.png",
        f"{peak_numpy} MiB",
        "pico rastreado de NumPy en 100.000 filas",
        f"Python registra {peak_python} MiB. tracemalloc mide una llamada en un proceso nuevo por método y tamaño.",
    )

    slide = add_slide(deck, "Alcance de los resultados")
    section(
        slide,
        "Equipo de la corrida",
        "i7-14700F con núcleos P y E. Gobernador powersave. El sistema decide dónde y cuándo ejecutar cada proceso.",
        0.74,
        1.88,
        5.48,
    )
    section(
        slide,
        "Tamaños anidados",
        "Cada prefijo grande contiene a los menores. La comparación describe este archivo y este equipo.",
        6.91,
        1.88,
        5.48,
    )
    section(
        slide,
        "Pico rastreado",
        "Describe asignaciones activas durante el cálculo. El CSV conserva también las lecturas anterior y posterior de RSS.",
        0.74,
        4.34,
        5.48,
    )
    section(
        slide,
        "Energía",
        "El experimento mide tiempo y memoria. Estimar consumo requiere una medición de potencia.",
        6.91,
        4.34,
        5.48,
    )

    slide = add_slide(deck, "Demostración", dark=True)
    text(slide, "Verificar 10.000 filas", 0.74, 1.87, 11.7, 0.46, 24, SEA, bold=True)
    text(
        slide,
        "uv run python -m ecohep.benchmark --sizes 10000 --verify-only",
        0.74,
        2.48,
        11.85,
        0.87,
        19,
        WHITE,
        font="Liberation Mono",
    )
    text(
        slide, "Regenerar tablas y figuras", 0.74, 3.62, 11.7, 0.46, 24, SEA, bold=True
    )
    text(
        slide,
        "uv run python -m ecohep.benchmark --output results/demo",
        0.74,
        4.21,
        11.85,
        0.83,
        19,
        WHITE,
        font="Liberation Mono",
    )
    text(
        slide,
        "Abrir trials.csv, pipeline_summary.csv y cms_rounding.json.",
        0.74,
        5.60,
        11.7,
        0.75,
        22,
        LIGHT,
    )
    deck.save(DOCS / "EcoHEP_defensa.pptx")


if __name__ == "__main__":
    main()
