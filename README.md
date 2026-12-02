# EcoHEP

EcoHEP compares a Python loop and a NumPy implementation of the dimuon invariant mass on 100,000 educational CMS events from 2011. Both implementations return one mass per input row, the positions and count of events in the inclusive range 60 to 120 GeV, and their mean mass.

EcoHEP is an academic project from ESPE's CERN preparation program. It is not an official collaboration with CERN.

Submission tag: `v1.0.1-entrega`.

## Setup and data

Install uv and run the setup commands from the repository root. You will need `curl` and `sha256sum` to download and verify the data. The project pins Python 3.13.14 in `.python-version`. The lockfile includes NumPy for the vectorized calculation, psutil for memory readings, and Matplotlib for plots. The development dependencies include pytest, Ruff, and python-pptx. [uv installation](https://docs.astral.sh/uv/getting-started/installation/)

```sh
uv sync --locked
mkdir -p data/original data/work
curl --fail --location --output data/original/Dimuon_DoubleMu.csv.part \
  https://opendata.cern.ch/record/545/files/Dimuon_DoubleMu.csv &&
mv data/original/Dimuon_DoubleMu.csv.part data/original/Dimuon_DoubleMu.csv &&
printf '%s  %s\n' \
  58caa45c580f8bcf4b457281c8525a56de0e0b8eb0e0b29e86a9b655a8e64d35 \
  data/original/Dimuon_DoubleMu.csv | sha256sum -c - &&
cp data/original/Dimuon_DoubleMu.csv data/work/Dimuon_DoubleMu.csv
```

The verified file has 13,935,840 bytes and SHA-256 `58caa45c580f8bcf4b457281c8525a56de0e0b8eb0e0b29e86a9b655a8e64d35`. CERN's collection metadata lists Adler-32 `5b87a72a`. Keep the original and reuse the working copy for later runs. If the download URL moves, find `Dimuon_DoubleMu.csv` in collection 545 and verify the checksum before reproducing the recorded experiment. [Collection 545](https://opendata.cern.ch/record/545) · [Collection metadata](https://opendata.cern.ch/api/records/545)

Thomas McCauley, *Events with two muons from 2011 (Primary dataset DoubleMu 2011A)*. CMS recorded the events in 2011. The CERN Open Data Portal published the educational extract in 2019 under CC0 1.0. The extract contains a subset of the event information and is intended for education and outreach. CMS and CERN disclaim endorsement of work using these data. [Dataset record 5201 and terms](https://opendata.cern.ch/record/5201)

The loader keeps `Run` and `Event` in input order and reads `E1,px1,py1,pz1,E2,px2,py2,pz2` for the calculation and `M` for comparison. The energies and momenta use natural units, and mass is in GeV.

## Run the checks and benchmark

```sh
uv run pytest
uv run python -m ecohep.benchmark --sizes 10000 --verify-only
uv run python -m ecohep.benchmark --output results/reproduction
```

The verification command prints both methods' agreement and the comparison with CMS. The full run writes to `results/reproduction` and takes ordered prefixes of 10,000, 50,000 and 100,000 rows. If a requested prefix exceeds the file length, the run uses all available rows and measures each effective size once. The following example selects a CSV, two sizes and 15 NumPy trials.

```sh
uv run python -m ecohep.benchmark data/work/Dimuon_DoubleMu.csv \
  --sizes 10000 50000 --repetitions 15 --method numpy --output results/numpy_only
```

Use `--method python`, `--method numpy` or `--method both`. Both implementations always run for verification. With only one timed method, the speedup field is empty. The benchmark requires at least ten timed trials per method and size.

## Numerical rules

The kernel adds the two four-momenta and takes the square root of `E² − (px² + py² + pz²)`. An invalid numeric field stops the run and reports its row and column. A tiny negative squared mass within `16 × machine epsilon × max(E², |p|²)` becomes zero. A more negative or non-finite squared mass yields `NaN` in its original position. The selection excludes those rows, and the reported mean is `null` when no rows are selected.

Verification requires identical selection positions and matching invalid and clamped counts. Masses and the selected mean use a tolerance of about `1e-10 GeV + 1e-12 × |reference|`. The predeclared CMS comparison uses `0.02 GeV + 0.001 × |M|` to allow for rounding of the published components. It records the count and first five examples above that threshold. A disagreement between implementations stops the run before new results are exported. The rounding audit propagates half a unit of the CSV's last digit through the invariant-mass formula for the largest measured prefix. Its intervals overlap the CMS values for all 100,000 rows in the recorded run.

## Read the results

- [trials.csv](results/trials.csv) records each elapsed time and both RSS readings.
- [summary.csv](results/summary.csv) gives latency quartiles, time per event, throughput, speedup and RSS in MiB. The figures [latency](results/latency.png), [time per event](results/per_event.png) and [memory](results/memory.png) are generated from the trials.
- [pipeline.csv](results/pipeline.csv) and [pipeline_summary.csv](results/pipeline_summary.csv) give separate measurements for preparation and calculation from already parsed rows. The calculation-only benchmark reuses prepared inputs.
- [memory_peaks.csv](results/memory_peaks.csv) records one peak allocation reading per method and size in a fresh subprocess. The chart shows those peaks in MiB.
- [cms_rounding.json](results/cms_rounding.json) records how many published masses fit the propagated rounding interval, with examples from the largest batch.
- [environment.json](results/environment.json) records the machine, versions, input hash and settings. [validation.json](results/validation.json) records the equivalence checks and the CMS comparison.

The timer covers calculation, selection and their returned result. CSV loading, input conversion and plotting are outside the timed region. Each method gets two warmups per size. Trial order alternates when both methods are timed. The latency plots show the median and 25th to 75th percentiles. RSS is sampled immediately before the timer starts and after it stops, while the result is still live. The readings cover the whole warmed process, including inputs and memory kept by its allocators. The peak measurement starts `tracemalloc` after preparation and captures temporary and retained allocations traced during the calculation. It includes NumPy buffers registered with the tracer. Its scope excludes the prepared inputs and untracked native memory. The benchmark does not measure energy. [NumPy memory management](https://numpy.org/doc/stable/reference/c-api/data_memory.html)

The technical report gives the recorded results and their limits. Run the commands from the repository root to rebuild it with Pandoc and XeLaTeX, generate the slide deck with the development dependencies, and export the deck to PDF with LibreOffice in Docker. The report and slides use the published snapshot in `results/`. [Technical report](docs/informe.pdf) · [Defense slides (PDF)](docs/EcoHEP_defensa.pdf) · [PowerPoint](docs/EcoHEP_defensa.pptx)

```sh
pandoc docs/informe.md --pdf-engine=xelatex -o docs/informe.pdf
uv run python docs/build_slides.py
docker run --rm --entrypoint soffice -v "$PWD/docs:/w" -w /w \
  lscr.io/linuxserver/libreoffice:latest --headless --convert-to pdf EcoHEP_defensa.pptx
```

## References

- CMS dimuon data and the parent collection. [Dataset 5201](https://opendata.cern.ch/record/5201) · [Collection 545](https://opendata.cern.ch/record/545)
- CERN openlab research on scientific computing workflows and infrastructure. [ODISSEE](https://openlab.cern/odissee-online-data-intensive-solutions-for-science-in-the-exabytes-era/) · [Sustainable Infrastructures](https://openlab.cern/sustainable-infrastructures/)
- Benchmark tools. [Python timer](https://docs.python.org/3/library/time.html#time.perf_counter_ns) · [NumPy memory management](https://numpy.org/doc/stable/reference/c-api/data_memory.html) · [psutil](https://psutil.readthedocs.io/) · [Matplotlib](https://matplotlib.org/stable/) · [pytest](https://docs.pytest.org/)

## Team & contributions

Group 4's defense assignments and speaker notes are listed below. [Defense notes](docs/notas/)

| Team member | Slides | Defense contribution |
| --- | --- | --- |
| Ismael Silva | 1–3 | Introduces the project, CMS data, and invariant mass. [Speaker notes](docs/notas/ismael.md) |
| Rayson López | 4–5 | Explains numerical validation, CSV precision, and the benchmark protocol. [Speaker notes](docs/notas/rayson.md) |
| Jorge Fuentes | 6–8 | Presents latency, cost per event, and input preparation. [Speaker notes](docs/notas/jorge.md) |
| Luis Tenorio | 9–11 | Explains memory measurements and limitations, and runs the demo. [Speaker notes](docs/notas/luis.md) |
