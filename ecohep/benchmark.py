"""Run the dimuon benchmark and write the evidence for each batch."""

import argparse
import csv
import json
import math
import platform
import subprocess
import sys
from datetime import UTC, datetime
from importlib.metadata import version
from pathlib import Path
from time import perf_counter_ns

import psutil

from .cms_rounding import audit
from .csv_source import read_csv
from .dimuon import (
    CMS_ATOL,
    CMS_RTOL,
    EQUIVALENCE_ATOL,
    EQUIVALENCE_RTOL,
    METHODS,
    ROUNDING_RTOL,
    compare,
    mass_errors,
    prepare,
)
from .report import export_report

WARMUPS = 2
TRIAL_KEY = ("events", "method", "repetition", "order")
TRIAL_FIELDS = (
    *TRIAL_KEY,
    "elapsed_ns",
    "rss_before_bytes",
    "rss_after_bytes",
)


def validate(batch, size, calculations):
    equivalence = compare(calculations["python"], calculations["numpy"])
    cms = {}
    for name, result in calculations.items():
        stats, mismatches = mass_errors(
            result.masses, batch.published[:size], CMS_ATOL, CMS_RTOL
        )
        cms[name] = {
            **stats,
            "first_discrepancies": [
                {
                    "index": int(index),
                    "run": batch.ids[index][0],
                    "event": batch.ids[index][1],
                    "published_gev": batch.published[index],
                    "calculated_gev": float(result.masses[index])
                    if math.isfinite(result.masses[index])
                    else None,
                }
                for index in mismatches[:5]
            ],
        }
    baseline = calculations["python"]
    return {
        "events": size,
        "selected": baseline.count,
        "selected_mean_gev": baseline.mean,
        "invalid_mass": baseline.invalid,
        "roundoff_clamped": baseline.clamped,
        "equivalence": equivalence,
        "cms": cms,
    }


def trial_order(methods, repetitions):
    for repetition in range(1, repetitions + 1):
        order = methods if repetition % 2 else methods[::-1]
        for position, name in enumerate(order, start=1):
            yield repetition, position, name


def measure(size, prepared, methods, repetitions):
    process = psutil.Process()
    for _ in range(WARMUPS):
        for name in methods:
            METHODS[name](prepared[name])
    trials = []
    for repetition, position, name in trial_order(methods, repetitions):
        method, inputs = METHODS[name], prepared[name]
        before = process.memory_info().rss
        start = perf_counter_ns()
        result = method(inputs)
        elapsed = perf_counter_ns() - start
        after = process.memory_info().rss
        del result
        trials.append(
            dict(
                zip(
                    TRIAL_FIELDS,
                    (size, name, repetition, position, elapsed, before, after),
                )
            )
        )
    return trials


def measure_pipeline(rows, methods, repetitions):
    for _ in range(WARMUPS):
        for name in methods:
            method = METHODS[name]
            method(prepare(rows, method))
    trials = []
    for repetition, position, name in trial_order(methods, repetitions):
        method = METHODS[name]
        start = perf_counter_ns()
        inputs = prepare(rows, method)
        ready = perf_counter_ns()
        result = method(inputs)
        finished = perf_counter_ns()
        del result, inputs
        trial = dict(zip(TRIAL_KEY, (len(rows), name, repetition, position)))
        trials.append(
            {
                **trial,
                "prepare_ns": ready - start,
                "calculate_ns": finished - ready,
                "total_ns": finished - start,
            }
        )
    return trials


def measure_peaks(path, sizes, methods):
    return [
        json.loads(
            subprocess.check_output(
                [
                    sys.executable,
                    "-m",
                    "ecohep.memory_probe",
                    str(path),
                    str(size),
                    name,
                ],
                text=True,
            )
        )
        for size in sizes
        for name in methods
    ]


def cpu_governors():
    paths = Path("/sys/devices/system/cpu/cpufreq").glob("policy*/scaling_governor")
    return sorted({path.read_text().strip() for path in paths})


def cpu_model():
    cpuinfo = Path("/proc/cpuinfo")
    if cpuinfo.is_file():
        with cpuinfo.open() as stream:
            for line in stream:
                if line.startswith("model name"):
                    return line.partition(":")[2].strip()
    return platform.processor() or platform.machine()


def write_json(path, payload):
    path.write_text(
        json.dumps(payload, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )


def run(args):
    batch = read_csv(args.csv)
    sizes = sorted({min(size, len(batch.rows)) for size in args.sizes})
    methods = list(METHODS) if args.method == "both" else [args.method]
    checks = []
    trials = []
    recorded_at = datetime.now(UTC).isoformat()
    for size in sizes:
        rows = batch.rows[:size]
        prepared = {name: prepare(rows, method) for name, method in METHODS.items()}
        calculations = {
            name: method(prepared[name]) for name, method in METHODS.items()
        }
        checks.append(validate(batch, size, calculations))
        del calculations
        if not args.verify_only:
            trials.extend(measure(size, prepared, methods, args.repetitions))
        del prepared

    if args.verify_only:
        print(json.dumps(checks, indent=2, allow_nan=False))
        return

    pipeline = [
        trial
        for size in sizes
        for trial in measure_pipeline(batch.rows[:size], methods, args.repetitions)
    ]
    peaks = measure_peaks(args.csv, sizes, methods)
    rounding = audit(batch, sizes[-1])
    output = args.output
    output.mkdir(parents=True, exist_ok=True)
    write_json(
        output / "environment.json",
        {
            "recorded_at_utc": recorded_at,
            "input_path": str(args.csv),
            "input_sha256": batch.sha256,
            "input_rows": len(batch.rows),
            "requested_sizes": args.sizes,
            "measured_sizes": sizes,
            "warmups_per_method": WARMUPS,
            "repetitions_per_method": args.repetitions,
            "methods": methods,
            "os": platform.platform(),
            "cpu": cpu_model(),
            "logical_cpus": psutil.cpu_count(),
            "cpu_governors": cpu_governors(),
            "ram_bytes": psutil.virtual_memory().total,
            "python": platform.python_version(),
            "libraries": {
                name: version(name) for name in ("numpy", "matplotlib", "psutil")
            },
            "timer": "time.perf_counter_ns",
            "memory": "psutil.Process.memory_info().rss before and after calculation, in bytes",
            "pipeline": "in-memory rows through native preparation and calculation, timed separately",
            "memory_peak": "one tracemalloc calculation per fresh child process after input preparation",
            "roundoff_rtol": ROUNDING_RTOL,
            "equivalence_tolerance": {
                "atol_gev": EQUIVALENCE_ATOL,
                "rtol": EQUIVALENCE_RTOL,
            },
            "cms_tolerance": {"atol_gev": CMS_ATOL, "rtol": CMS_RTOL},
        },
    )
    write_json(output / "validation.json", checks)
    write_json(output / "cms_rounding.json", rounding)
    for filename, records in (
        ("trials.csv", trials),
        ("pipeline.csv", pipeline),
        ("memory_peaks.csv", peaks),
    ):
        with (output / filename).open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(records[0]))
            writer.writeheader()
            writer.writerows(records)
    export_report(output)
    print(
        f"Wrote {len(trials)} kernel trials, {len(pipeline)} pipeline trials and {len(peaks)} memory peaks to {output}"
    )


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "csv", nargs="?", type=Path, default=Path("data/work/Dimuon_DoubleMu.csv")
    )
    parser.add_argument(
        "--sizes", type=int, nargs="+", default=[10_000, 50_000, 100_000]
    )
    parser.add_argument("--method", choices=("both", *METHODS), default="both")
    parser.add_argument("--repetitions", type=int, default=10)
    parser.add_argument("--output", type=Path, default=Path("results"))
    parser.add_argument(
        "--verify-only",
        action="store_true",
        help="Compare both methods and CMS without timing",
    )
    args = parser.parse_args(argv)
    if min(args.sizes) < 1:
        parser.error("sample sizes must be positive")
    if not args.verify_only and args.repetitions < 10:
        parser.error(
            "the benchmark requires at least 10 repetitions per method and size"
        )
    try:
        run(args)
    except (ValueError, OSError, csv.Error, subprocess.CalledProcessError) as error:
        print(f"EcoHEP: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
