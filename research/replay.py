"""Replay early searches and historical editorial selections in an isolated scratch folder."""

import json
import shutil
import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
dest = root / "build" / "research"
shutil.copytree(root / "research" / "pairs", dest, dirs_exist_ok=True)
atlas = (
    Path(sys.argv[1]).resolve()
    if len(sys.argv) > 1
    else root / "build" / "atlas.parquet"
)
if not atlas.is_file():
    raise SystemExit(
        "Run python tools/discover.py first or pass an Atlas parquet path."
    )
shutil.copyfile(atlas, dest / "e.parquet")
for script in ("mine.py", "expand.py", "routes", "deep", "big", "assemble.py"):
    with open(dest / (script + ".log"), "w") as log:
        subprocess.run([sys.executable, script], cwd=dest, check=True, stdout=log)
    print(script, "completed")
for filename in ("p.json", "expanded.json"):
    print(filename, len(json.loads((dest / filename).read_text())))
assert json.loads((dest / "reconstructed.json").read_text()) == json.loads(
    (root / "data" / "pairs.json").read_text()
)
print("All 130 edited pairs match.")
