import csv
import json
import math
from statistics import median

import pytest

from ecohep import benchmark, csv_source, dimuon

HEADER = "Run,Event,E1,px1,py1,pz1,E2,px2,py2,pz2,M\n"
ROWS = [
    "7,20,5,3,0,0,5,-3,0,0,10",
    "7,18,5,3,0,0,5,3,0,0,8",
    "7,19,50,10,0,0,50,-10,0,0,100",
]


def test_v1_v2_v3_and_inclusive_selection():
    rows = [
        (5, 3, 0, 0, 5, -3, 0, 0),
        (5, 3, 0, 0, 5, 3, 0, 0),
        (50, 10, 0, 0, 50, -10, 0, 0),
        (30, 0, 0, 0, 30, 0, 0, 0),
        (60, 0, 0, 0, 60, 0, 0, 0),
    ]
    for method in dimuon.METHODS.values():
        result = method(dimuon.prepare(rows, method))
        assert list(result.masses) == [10, 8, 100, 60, 120]
        assert list(result.selected) == [2, 3, 4]
        assert result.count == 3
        assert result.mean == pytest.approx(280 / 3)


def test_roundoff_invalid_and_no_selection():
    rows = [
        (1, 1 + 2e-16, 0, 0, 0, 0, 0, 0),
        (1, 2, 0, 0, 0, 0, 0, 0),
        (1e308, 0, 0, 0, 1e308, 0, 0, 0),
    ]
    for method in dimuon.METHODS.values():
        result = method(dimuon.prepare(rows, method))
        assert result.masses[0] == 0
        assert all(math.isnan(value) for value in result.masses[1:])
        assert result.invalid == 2
        assert result.clamped == 1
        assert result.count == 0
        assert result.mean is None


def test_comparison_detects_value_and_selection_changes():
    rows = [(50, 0, 0, 0, 50, 0, 0, 0), (5, 0, 0, 0, 5, 0, 0, 0)]
    reference = dimuon.reference(rows)
    optimized = dimuon.vectorized(dimuon.prepare(rows, dimuon.vectorized))
    assert dimuon.compare(reference, optimized)["matching_masses"] == 2
    optimized.masses[0] = 99
    with pytest.raises(ValueError, match="masses"):
        dimuon.compare(reference, optimized)
    optimized.masses[0] = 100
    optimized.selected[0] = 1
    with pytest.raises(ValueError, match="selection"):
        dimuon.compare(reference, optimized)


@pytest.fixture
def cms_sample(tmp_path):
    path = tmp_path / "sample.csv"
    path.write_text(HEADER + "\n".join(ROWS) + "\n")
    return path


def test_csv_preserves_identifiers_and_published_mass(cms_sample):
    batch = csv_source.read_csv(cms_sample)
    assert batch.ids == [(7, 20), (7, 18), (7, 19)]
    assert batch.published == [10, 8, 100]
    assert batch.rows[1] == (5, 3, 0, 0, 5, 3, 0, 0)


@pytest.mark.parametrize(
    ("content", "message"),
    [
        ("", "header"),
        (HEADER, "no data"),
        (HEADER.replace(",M", ""), "Missing columns: M"),
        (HEADER + ROWS[0].replace(",10", ",NaN"), "row 2, M"),
        (HEADER + ROWS[0].replace(",10", ",inf"), "row 2, M"),
        (HEADER + ROWS[0].replace(",10", ",oops"), "row 2, M"),
        (HEADER + ROWS[0].rsplit(",", 1)[0], "row 2"),
    ],
)
def test_csv_validation(tmp_path, content, message):
    path = tmp_path / "invalid.csv"
    path.write_text(content)
    with pytest.raises(ValueError, match=message):
        csv_source.read_csv(path)


def test_benchmark_regenerates_reports(cms_sample, tmp_path):
    output = tmp_path / "output"
    args = [str(cms_sample), "--sizes", "1", "2", "10", "--output", str(output)]
    assert benchmark.main(args) == 0

    with (output / "trials.csv").open() as stream:
        trials = list(csv.DictReader(stream))
    assert len(trials) == 60
    assert {int(trial["events"]) for trial in trials} == {1, 2, 3}
    assert [trial["method"] for trial in trials[:4]] == [
        "python",
        "numpy",
        "numpy",
        "python",
    ]
    validation = json.loads((output / "validation.json").read_text())
    assert validation[-1]["cms"]["numpy"]["discrepancies"] == 0
    with (output / "summary.csv").open() as stream:
        summary = list(csv.DictReader(stream))
    medians = {
        (events, method): median(
            int(trial["elapsed_ns"])
            for trial in trials
            if (trial["events"], trial["method"]) == (events, method)
        )
        for events in ("1", "2", "3")
        for method in ("python", "numpy")
    }
    for row in summary:
        events = row["events"]
        expected_ns = medians[events, row["method"]]
        assert float(row["median_ns"]) == expected_ns
        assert float(row["microseconds_per_event"]) == pytest.approx(
            expected_ns / int(events) / 1000
        )
        assert float(row["speedup"]) == pytest.approx(
            medians[events, "python"] / medians[events, "numpy"]
        )

    pipeline_path = output / "pipeline.csv"
    assert pipeline_path.is_file(), "Missing prepare-and-calculate timing"
    with pipeline_path.open() as stream:
        pipeline = list(csv.DictReader(stream))
    assert len(pipeline) == 60
    assert all(
        int(row["prepare_ns"]) + int(row["calculate_ns"]) == int(row["total_ns"])
        for row in pipeline
    )
    with (output / "pipeline_summary.csv").open() as stream:
        pipeline_summary = list(csv.DictReader(stream))
    for row in pipeline_summary:
        matching = [
            int(trial["total_ns"])
            for trial in pipeline
            if (trial["events"], trial["method"]) == (row["events"], row["method"])
        ]
        assert float(row["median_total_ms"]) == pytest.approx(median(matching) / 1e6)

    with (output / "memory_peaks.csv").open() as stream:
        peaks = list(csv.DictReader(stream))
    assert len(peaks) == 6
    assert len({row["pid"] for row in peaks}) == 6
    assert all(int(row["peak_traced_bytes"]) > 0 for row in peaks)
    for name in ("latency", "per_event", "memory"):
        assert (output / f"{name}.png").stat().st_size > 1000


def test_verify_one_batch(cms_sample, capsys):
    assert benchmark.main([str(cms_sample), "--sizes", "3", "--verify-only"]) == 0
    assert json.loads(capsys.readouterr().out)[0]["equivalence"]["matching_masses"] == 3
