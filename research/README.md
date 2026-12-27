# Replaying the first experiments

These are the original exploratory searches and selection inputs, isolated from both the app and the automatic generator. The historical scripts expect scratch files with specific names. Run them from the repository root through this wrapper.

```sh
python tools/discover.py
python research/replay.py
```

The first command downloads a pinned Atlas snapshot. If you already have the file, use `python research/replay.py /path/to/etymologies.parquet` instead. The wrapper populates `build/research`, runs the searches there and compares the rebuilt pairs with the saved edition. It never writes the editorial data.

- `mine.py` and `expand.py` search two steps back at frequency thresholds of 3.15 and 2.45. The original run found 4,222 and 8,188 pairs.
- `routes` extracts potential intermediate forms. `deep` and `big` search up to five links back at thresholds of 3.3 and 2.6. The maintained version is `tools/discover.py`.
- `assemble.py` combines the original pair builder and enrichment steps. The files `picks`, `meanings` and `new` contain editorial choices, including candidate and route indices. Those indices depend on the original input order. The final equality check catches drift.
- Optional inspection scripts run with Python from inside the scratch directory. For example, `python show 0 200` lists a slice of the candidate pairs. The other helpers are `q`, `list`, `inspectp`, `extras` and `more`.

The new generator does not read this directory. Data attribution and license terms are in the main README.
