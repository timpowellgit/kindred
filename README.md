# Kindred

**[Explore Kindred in your browser](https://timpowellgit.github.io/kindred/)** · [Fork the project](https://github.com/timpowellgit/kindred/fork)

How did *envy*, *history* and *video* grow out of a word for seeing? Follow the branches from a shared ancestor, compare two words, or try guessing the link before revealing it.

- [History and envy](https://timpowellgit.github.io/kindred/#family-1/history/envy) · [Their full family](https://timpowellgit.github.io/kindred/#family-1/all)
- [Weird and divorce](https://timpowellgit.github.io/kindred/#family-104/weird/divorce) · [Camera and comrade](https://timpowellgit.github.io/kindred/#pair-1)

Search across 158 trees and 130 pairs. Use **Copy link** to send someone the exact comparison. An asterisk marks a reconstructed word. Dashed lines flag uncertain or missing steps. Sources are below each tree. These are exploratory connections, and some may be wrong.

![How history and envy connect](docs/history.png)

## Explore the data

- [Connect two words](https://timpowellgit.github.io/kindred/#connect/hotel/hospital) searches two ancestry indexes covering 51,625 distinct English spellings. It also surfaces existing diagrams. The shortest shared route in the dictionary index need not be the complete historical route. The Atlas fallback only compares explicit ancestor records. Homonyms, missing stages and ambiguous compounds can mislead either search. No match leaves the question open.
- [Word history](https://timpowellgit.github.io/kindred/#word/nice) includes 26,996 English headwords with archaic or obsolete senses and 16,282 cited examples. Senses are grouped by entry, ordered by example year where available. A quotation dates a use, not the birth of a sense. Terms without a known transition are shown separately.
- [Explore branches](https://timpowellgit.github.io/kindred/#family-1/all) with the + and − controls. Select a form for nearby branches, related words and matching semantic records. A match on spelling and language can include meanings from different origins.
- [Meaning shifts](https://timpowellgit.github.io/kindred/#shifts/tongue) covers 31,979 records, including coexisting senses and derived words. Filter by language, relationship and review status. A question mark indicates uncertainty and a dash leaves the direction unspecified.
- [Metaphors](https://timpowellgit.github.io/kindred/#metaphors/light) explores 11,882 English and 2,486 Old English category links. Filters cover period, evidence strength and map. Dates are for the earliest evidence of a category link, not each example.

All searches run in your browser. Data is loaded from the same site on demand. No model, external search service or key is required.

## Fork and run

Fork the repo and enable GitHub Pages from the main branch’s `/docs` folder. There is one website, with no API keys, accounts or database. For a local preview run `python3 -m http.server 8000 --directory docs` and visit [localhost](http://localhost:8000).

To change the app, edit `src/` or the data files, rebuild with Python 3.12 and commit the updated `docs/index.html` along with your changes.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python tools/build.py
python tools/test_rules.py
python tools/test_changes.py
python tools/test_auto.py
python -m playwright install chromium
python tools/test_browser.py
python tools/test_assets.py
python tools/test_explore.py
```

The browser test covers every family and pair. Use `BROWSER_CHANNEL=chrome` with an installed Chrome. The build uses the checked-in data and works offline after installing dependencies.

### Optional research data refresh

The site needs the whole `docs/` directory, including `assets/`. For a full rebuild run the following from the repository root. Use the same Wiktextract snapshot for both passes. The original dump is about 3 GB and stays in the ignored build directory. The final command uses curl to submit public table searches for all categories, then reads the CSV downloads. No visitor contacts those services during a search.

```sh
python tools/generate.py
python tools/discover.py
python tools/histories.py build/auto/wiktextract.jsonl.gz
python tools/network.py build/auto/lexicon.jsonl build/atlas.parquet
python tools/sources.py --download
python tools/build.py
python tools/test_assets.py
python tools/test_explore.py
```

Inspect the generated data before committing. The integration checks assert counts for the current snapshot. To reuse local CSVs and the dictionary extract, omit `--download`. The cached files in `build/lab/` are `english.csv`, `old-english.csv`, `lexemes.tsv` and `history.json`.

## Where the trees come from

The first searches produced candidate connections. We selected examples, added intermediate steps and wrote explanations for the original 100 trees and 130 pairs. These received spot checks, not a complete scholarly review. [Replay the original experiments](research/README.md).

The [discovery scripts](tools/generate.py) independently mine [Wiktionary](https://en.wiktionary.org/) via [Kaikki and Wiktextract](https://kaikki.org/dictionary/rawdata.html). The build adds 58 proposed trees from the [100 ranked candidates](generated/families.csv). When root spellings match, the annotated tree takes precedence. Spelling alone cannot safely identify the same historical sense. Proposed paths include source links for each step. The distinction describes how the data was assembled, not a confidence score.

### Refresh discovery data

This optional step downloads about 3 GB. Run `python tools/generate.py` and then `python tools/test_auto.py build/auto`. Inspect the results before copying `families.json`, `families.csv` and `report.json` from `build/auto/` into `generated/` and rebuilding. The search does not read the hand-selected examples.

Use `--input path/to/raw.jsonl.gz` with the generator for an existing dump. To rerank from the cached index, run `python tools/generate.py --index build/auto/lexicon.jsonl --count 50 --out build/sample`. The default download URL rolls forward. The published run used the October 2026 dump with gzip SHA-256 `5ff2c072f8099f2d2ce484bd6957bf179f046d2ad37bc36555edf8bb84cb5291`. The report records the compact index hash. A newer dump can change results.

### How a family gets picked

1. [Extract](tools/extract.py) forms, senses, source text and origin templates into a compact index.
2. [Trace](tools/automatic.py) English words back through earlier forms to Proto-Indo-European roots. Use sense identifiers and glosses to separate homonyms where possible. Skip unresolved conflicts.
3. [Rank](tools/selection.py) paths using familiarity, depth, spelling and definition differences, branch diversity and available explanations. Keep four to eight distinct English endpoints, at least two first branches and at least one path of three or more steps. Merge shared steps and select one family per root spelling.
4. [Export](tools/generate.py) HTML, JSON, CSV and a run report. The original searches can also be [replayed separately](research/README.md).

The run found 120 eligible groups across 544 root senses. The top 100 contain 607 English words. The score estimates interest. **These are unreviewed proposals.** The extractor can select a wrong meaning or skip historical stages. Of 1,924 arrows, 383 dashed ones use a dictionary root tag that leaves the immediate route unclear. 550 of those candidate arrows carry notes. The website combines a subset of these candidates with earlier trees. Check the sources before quoting an etymology.

## How the arrow notes work

Tap an underlined copper note to see its source. Try [the Greek branch of history](https://timpowellgit.github.io/kindred/#family-1/history/envy), [weird](https://timpowellgit.github.io/kindred/#family-104/weird/divorce) or [the spelling of debt](https://timpowellgit.github.io/kindred/#family-133/debt/endeavor).

[changes.py](tools/changes.py) runs after ranking, using regular expressions, dictionary templates and explicit phonological conditions. There are no model calls or API keys. A grammar link supports the pattern and cannot by itself prove that a word descends from the proposed ancestor. An intermediate form or a borrowing tells you the route. A change of meaning requires explicit wording in the entry matching the displayed sense.

- The dictionary pass matches a language, word and etymology. It looks for a matching ancestor in templates, rejects ambiguous readings and checks the order of forms in prose before naming a missing stage. Quoted evidence and adapted notes come from Wiktionary contributors via Kaikki under CC BY-SA 4.0.
- The rules check both languages and the actual forms. Examples include [Indo-European initial consonants](https://palaeolexicon.com/Tools/PIEPhonology), [Greek consonant changes](https://services.perseids.org/sg/body.1_div1.1_div2.3.html) and [Middle English endings](https://chaucer.fas.harvard.edu/lesson-3). The rules skip dashed root-only links. Unmatched steps can remain blank.
- The generator embeds evidence in the candidate JSON. To refresh the other trees, run `python tools/build.py --index build/auto/lexicon.jsonl` after discovery. Commit `generated/changes.json` and the rebuilt site. The regular offline build reads this cache and runs the rules for those trees. Existing annotations take priority over general rules.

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

- [Wiktionary contributors](https://en.wiktionary.org/) via [Kaikki/Wiktextract](https://kaikki.org/dictionary/rawdata.html), adapted under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The history pass selects archaic and obsolete senses of English words and up to one short historical quotation per sense with a source reference beginning in 1000–1899. Quoted works are credited with their individual examples.
- Zalizniak A. et al. (2024). [Database of Semantic Shifts](https://datsemshift.ru/). Moscow, Institute of Linguistics, Russian Academy of Sciences. [Lexibank CLDF edition](https://zenodo.org/records/11041625), [source snapshot](https://github.com/lexibank/datsemshift/tree/783be8651466abebeff53b8a7308d807f0e0e9d9). Selected fields from the lexemes table, excluding suspended records. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- University of Glasgow, [Mapping Metaphor with the Historical Thesaurus](https://mappingmetaphor.arts.gla.ac.uk/). English and Old English map table exports, combined and reformatted for search under [CC BY 4.0](https://mappingmetaphor.arts.gla.ac.uk/how-to-use/copyright/).

- [Wiktionary contributors](https://en.wiktionary.org/) via [etymology-db](https://github.com/droher/etymology-db) and [Etymology Atlas](https://huggingface.co/datasets/lukeslp/etymology-atlas) ([CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)). The data has been filtered, regrouped, annotated and supplemented. Adapted trees, entries and diagrams are shared under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
- [Princeton WordNet 3.0](https://wordnet.princeton.edu/) supplies broad word categories. See the [WordNet license](data/WORDNET-LICENSE.txt). Frequency estimates come from [wordfreq](https://github.com/rspeer/wordfreq).
- The app links to [Etymonline](https://www.etymonline.com/) for comparison. For the opening example see [the reconstructed agent noun](https://en.wiktionary.org/wiki/Reconstruction:Proto-Indo-European/w%C3%A9ydt%C5%8Dr), [the Greek entry](https://en.wiktionary.org/wiki/ἵστωρ) and [the Greek grammar](https://services.perseids.org/sg/body.1_div1.1_div2.3.html).
