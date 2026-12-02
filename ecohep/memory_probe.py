"""Read peak traced allocations for one prepared calculation in a fresh process."""

import json
import os
import sys
import tracemalloc
from pathlib import Path

from .csv_source import read_csv
from .dimuon import METHODS, prepare


def main():
    source, limit, name = sys.argv[1:]
    method = METHODS[name]
    inputs = prepare(read_csv(Path(source)).rows[: int(limit)], method)
    tracemalloc.start()
    result = method(inputs)
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    print(
        json.dumps(
            {
                "events": len(result.masses),
                "method": name,
                "pid": os.getpid(),
                "peak_traced_bytes": peak,
            }
        )
    )


if __name__ == "__main__":
    main()
