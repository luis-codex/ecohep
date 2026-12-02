"""Read CMS-format CSV data and retain the original event order."""

import csv
import hashlib
import math
from dataclasses import dataclass
from pathlib import Path

from .dimuon import MOMENTA


@dataclass(frozen=True)
class Batch:
    rows: list[tuple[float, ...]]
    ids: list[tuple[int, int]]
    published: list[float]
    sha256: str


def read_csv(path: Path) -> Batch:
    rows, ids, published = [], [], []
    required = ("Run", "Event", *MOMENTA, "M")
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        header = next(reader, None)
        if not header:
            raise ValueError("CSV header is empty")
        if len(set(header)) != len(header):
            raise ValueError("CSV header has duplicate columns")
        missing = [field for field in required if field not in header]
        if missing:
            raise ValueError(f"Missing columns: {', '.join(missing)}")
        positions = [header.index(field) for field in required]

        for row in reader:
            if len(row) != len(header):
                raise ValueError(
                    f"CSV row {reader.line_num} has {len(row)} fields, expected {len(header)}"
                )
            values = []
            for field, position in zip(required, positions):
                try:
                    value = (
                        int(row[position])
                        if field in ("Run", "Event")
                        else float(row[position])
                    )
                except ValueError:
                    raise ValueError(
                        f"Invalid number at CSV row {reader.line_num}, {field}"
                    ) from None
                if field not in ("Run", "Event") and not math.isfinite(value):
                    raise ValueError(
                        f"Non-finite number at CSV row {reader.line_num}, {field}"
                    )
                values.append(value)
            ids.append(tuple(values[:2]))
            rows.append(tuple(values[2:-1]))
            published.append(values[-1])
    if not rows:
        raise ValueError("CSV has no data rows")
    return Batch(rows, ids, published, digest)
