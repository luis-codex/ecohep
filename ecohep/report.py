"""Summarize raw trials and render comparison charts."""

import csv
from collections import defaultdict
from statistics import median, quantiles

from .dimuon import METHODS

MIB = 1024**2
LABELS = {"python": "Python loops", "numpy": "NumPy"}
COLORS = {"python": "#a04a26", "numpy": "#146c71"}


def grouped_trials(trials):
    groups = defaultdict(list)
    for trial in trials:
        groups[int(trial["events"]), trial["method"]].append(trial)
    return sorted(
        groups.items(), key=lambda pair: (pair[0][0], list(METHODS).index(pair[0][1]))
    )


def summarize(trials):
    summary = []
    for (events, method), group in grouped_trials(trials):
        elapsed = [int(trial["elapsed_ns"]) for trial in group]
        p25, _, p75 = quantiles(elapsed, n=4, method="inclusive")
        middle = median(elapsed)
        before = [int(trial["rss_before_bytes"]) for trial in group]
        after = [int(trial["rss_after_bytes"]) for trial in group]
        summary.append(
            {
                "events": events,
                "method": method,
                "trials": len(group),
                "median_ns": middle,
                "p25_ns": p25,
                "p75_ns": p75,
                "median_ms": middle / 1e6,
                "microseconds_per_event": middle / events / 1000,
                "events_per_second": events * 1e9 / middle,
                "rss_before_mib": median(before) / MIB,
                "rss_after_mib": median(after) / MIB,
                "rss_delta_mib": median(
                    end - start for start, end in zip(before, after)
                )
                / MIB,
            }
        )
    timings = {(row["events"], row["method"]): row["median_ns"] for row in summary}
    for row in summary:
        python = timings.get((row["events"], "python"))
        numpy = timings.get((row["events"], "numpy"))
        row["speedup"] = (
            python / numpy if python is not None and numpy is not None else None
        )
    return summary


def summarize_pipeline(trials):
    summary = []
    for (events, method), group in grouped_trials(trials):
        summary.append(
            {
                "events": events,
                "method": method,
                "trials": len(group),
                **{
                    f"median_{phase}_ms": median(
                        int(trial[f"{phase}_ns"]) for trial in group
                    )
                    / 1e6
                    for phase in ("prepare", "calculate", "total")
                },
            }
        )
    return summary


def export_report(output):
    with (output / "trials.csv").open(newline="", encoding="utf-8") as stream:
        summary = summarize(csv.DictReader(stream))
    with (output / "pipeline.csv").open(newline="", encoding="utf-8") as stream:
        pipeline_summary = summarize_pipeline(csv.DictReader(stream))
    with (output / "memory_peaks.csv").open(newline="", encoding="utf-8") as stream:
        peaks = list(csv.DictReader(stream))
    for filename, records in (
        ("summary.csv", summary),
        ("pipeline_summary.csv", pipeline_summary),
    ):
        with (output / filename).open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(records[0]))
            writer.writeheader()
            writer.writerows(records)
    render_plots(summary, peaks, output)


def render_plots(summary, peaks, output):
    import matplotlib

    matplotlib.use("Agg")
    from matplotlib import pyplot as plt
    from matplotlib.ticker import StrMethodFormatter

    for filename, title, ylabel in (
        ("latency", "Calculation time by batch size", "Median time (ms, log scale)"),
        (
            "per_event",
            "Calculation time per event",
            "Median time (µs/event, log scale)",
        ),
    ):
        fig, ax = plt.subplots(figsize=(7.2, 3.0), layout="constrained")
        for method, label in LABELS.items():
            rows = [row for row in summary if row["method"] == method]
            if not rows:
                continue
            x = [row["events"] for row in rows]
            divisors = [1e6 if filename == "latency" else 1000 * n for n in x]
            y = [row["median_ns"] / d for row, d in zip(rows, divisors)]
            low = [
                (row["median_ns"] - row["p25_ns"]) / d for row, d in zip(rows, divisors)
            ]
            high = [
                (row["p75_ns"] - row["median_ns"]) / d for row, d in zip(rows, divisors)
            ]
            ax.errorbar(
                x,
                y,
                yerr=[low, high],
                fmt="o-",
                capsize=4,
                color=COLORS[method],
                label=label,
            )
        ax.set(title=title, xlabel="Events in CSV prefix", ylabel=ylabel, yscale="log")
        ax.set_xticks(sorted({row["events"] for row in summary}))
        ax.xaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
        ax.grid(axis="y", alpha=0.25)
        ax.legend(frameon=False, ncols=2)
        fig.savefig(output / f"{filename}.png", dpi=170)
        plt.close(fig)

    sizes = sorted({int(row["events"]) for row in peaks})
    fig, ax = plt.subplots(figsize=(7.2, 3.0), layout="constrained")
    for method, label in LABELS.items():
        rows = [row for row in peaks if row["method"] == method]
        if not rows:
            continue
        x = [sizes.index(int(row["events"])) for row in rows]
        offset = (
            (-0.18 if method == "python" else 0.18) if len(peaks) > len(sizes) else 0
        )
        ax.bar(
            [position + offset for position in x],
            [int(row["peak_traced_bytes"]) / MIB for row in rows],
            width=0.34,
            color=COLORS[method],
            label=label,
        )
    ax.set(
        title="Peak traced allocations during calculation",
        xlabel="Events in CSV prefix",
        ylabel="Peak traced (MiB)",
        axisbelow=True,
    )
    ax.set_xticks(range(len(sizes)), labels=[f"{size:,}" for size in sizes])
    ax.grid(axis="y", alpha=0.25)
    ax.legend(frameon=False, ncols=2)
    fig.savefig(output / "memory.png", dpi=170)
    plt.close(fig)
