# Kindred

How did *envy*, *history* and *video* grow out of the same word for seeing?

## Automatic edition

Download [automatic.html](automatic.html) and open it locally. Try **weird** and **divorce** in family 17, then open the full tree to see **worth** and **version**. Each branch includes dictionary links for checking the proposed route. Browse the [ranked list](generated/families.csv), [complete trees](generated/families.json) or [run totals](generated/report.json).

The generator reads multilingual [Wiktionary](https://en.wiktionary.org/) entries extracted by [Wiktextract via Kaikki](https://kaikki.org/dictionary/rawdata.html). The scripts run without the editorial data, the earlier research files or a language model. The automatic trees, adapted definitions and diagrams are shared under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Entry links identify the sources.

### Run from scratch

Use Python 3.12. Allow several GB for the compressed dictionary and compact index. The browser and its tests are optional for generating the standalone HTML.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python tools/generate.py
python tools/test_rules.py
python -m playwright install chromium
python tools/test_auto.py
```

Open `build/auto/automatic.html`. The browser test checks all 100 trees in both modes and writes `build/auto/trees.zip`. Use `--input path/to/raw.jsonl.gz` with the generator for an existing dump. To rerank from the cached index, run `python tools/generate.py --index build/auto/lexicon.jsonl --count 50 --out build/sample`. The default download URL rolls forward. The published run used the October 2026 dump with gzip SHA-256 `5ff2c072f8099f2d2ce484bd6957bf179f046d2ad37bc36555edf8bb84cb5291`. The report records the compact index hash. A newer dump can change results.

### How a family gets picked

1. [Extract](tools/extract.py) forms, senses, source text and origin templates into a compact index.
2. [Trace](tools/automatic.py) English words back through earlier forms to Proto-Indo-European roots. Use sense identifiers and glosses to separate homonyms where possible. Skip unresolved conflicts.
3. [Rank](tools/selection.py) paths using familiarity, depth, spelling and definition differences, branch diversity and available explanations. Keep four to eight distinct English endpoints, at least two first branches and at least one path of three or more steps. Merge shared steps and select one family per root spelling.
4. [Export](tools/generate.py) HTML, JSON, CSV and a run report. The original searches can also be [replayed separately](research/README.md).

The run found 120 eligible groups across 544 root senses. The top 100 contain 607 English words. The score estimates interest. **These are unreviewed proposals.** The extractor can select a wrong meaning or skip historical stages. Of 1,924 arrows, 383 dashed ones use a dictionary root tag that leaves the immediate route unclear. Only 254 arrows carry notes, drawn from entry information and narrow rules for visible changes. Check the sources before quoting an etymology.

## Editorial edition

Kindred is an offline explorer for **100 branching word families** and **130 word pairs**. Open [index.html](index.html) after downloading the repository. There is no account, API key or server. Dictionary links open external sites only when selected.

Search for **history** and compare it with **envy**. The copper notes show how the Greek word for a knower became a word for inquiry. Switch to the full tree to see where *video* and *witness* fit. Each view can be saved as an SVG.

![Two paths from seeing to history and envy](docs/history.png)

## Rebuild and test the editorial edition

Use Python 3.12 in a virtual environment. The included data is enough to build the app offline once dependencies are installed.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python tools/build.py
python -m playwright install chromium
python tools/test_browser.py
```

Use `BROWSER_CHANNEL=chrome python tools/test_browser.py` to test with an installed Google Chrome instead. The browser check also writes two ZIP files of SVGs to `build/`. The generated HTML contains all scripts and data. Edit the files in `src/` and `data/`, then rebuild.

## Original Atlas search

```sh
python tools/discover.py
python tools/discover.py --depth 6 --min-frequency 2.3
```

The first run downloads a pinned Etymology Atlas snapshot (about 56 MB) and checks its SHA-256. Supply `--input path/to/etymologies.parquet` to use a local copy. The default search follows up to five borrowing, inheritance or derivation links from English through selected languages. It found 229 groups with four or more English words sharing a reconstructed spelling. Inspect the ranked paths in `build/candidates.json`. Each path starts at an English word and ends at the proposed root.

**Candidate discovery is automatic. Historical interpretation is editorial.** The dataset can collapse homonyms, skip intervening centuries or follow the wrong part of a compound. Before adding a discovery, check each sense and branch against historical dictionaries. Extra examples can come from outside the automatic search. The current editorial pool has 112 trees, including the three original examples. The builder requires four distinct endpoints, two branches at the root and at least one path with three steps. It ranks the 108 qualifying trees and keeps the first 100.

The score rewards differences in spelling (21%), path depth (19%), familiarity (18%), separate first branches (16%), differences in WordNet lexical categories (14%) and family size (12%). A default WordNet sense is a rough proxy for meaning. Missing categories receive a neutral score. This is a discovery aid, not a measure of historical certainty.

## Edit a tree

- `data/branches.txt` contains one tree per line. Separate the root, short explanation and branches with vertical bars. Separate paths with semicolons, historical steps with `>`, and English endpoints with commas after a colon. Attach a short note to the incoming arrow with `~`. See the language codes in `tools/engine.py`.
- `data/featured.txt` uses one space of indentation per generation. These three trees have additional notes in the engine.
- `tools/details.py` adds selected Germanic forms and transition notes. `data/germanic.json` and `data/matches.json` are compact Atlas lookups. `data/categories.json` contains WordNet lexical file numbers. `data/pairs.json` supplies the separate pairs view.

An asterisk marks a reconstruction. Arrows can span multiple stages. Notes highlight selected sound changes, formations and changes in use. The trees have been spot-checked, and individual proposals can be disputed. Corrections with a source and the affected branch are welcome.

## Data and attribution

- [Wiktionary contributors](https://en.wiktionary.org/) via [etymology-db](https://github.com/droher/etymology-db) and [Etymology Atlas](https://huggingface.co/datasets/lukeslp/etymology-atlas) ([CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)). The data has been filtered, regrouped, annotated and supplemented. Adapted trees, entries and diagrams are shared under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
- [Princeton WordNet 3.0](https://wordnet.princeton.edu/) supplies broad word categories. See the [WordNet license](data/WORDNET-LICENSE.txt). Frequency estimates come from [wordfreq](https://github.com/rspeer/wordfreq).
- The app links to [Etymonline](https://www.etymonline.com/) for comparison. For the opening example see [the reconstructed agent noun](https://en.wiktionary.org/wiki/Reconstruction:Proto-Indo-European/w%C3%A9ydt%C5%8Dr), [the Greek entry](https://en.wiktionary.org/wiki/ἵστωρ) and [the Greek grammar](https://services.perseids.org/sg/body.1_div1.1_div2.3.html).
