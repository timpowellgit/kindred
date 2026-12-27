"""Validate generated trees, compare mode, evidence and exported SVGs."""

import json
import os
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

from generate import walk
from playwright.sync_api import sync_playwright

out = (
    Path(sys.argv[1])
    if len(sys.argv) > 1
    else Path(__file__).resolve().parents[1] / "build" / "auto"
)
trees = json.loads((out / "families.json").read_text())
assert len(trees) == 100 and len({t["w"] for t in trees}) == 100
assert all(trees[i]["score"] >= trees[i + 1]["score"] for i in range(99))
errors = []
with sync_playwright() as lib:
    b = lib.chromium.launch(channel=os.environ.get("BROWSER_CHANNEL") or None)
    p = b.new_page(viewport={"width": 375, "height": 812}, device_scale_factor=2)
    p.on("pageerror", lambda error: errors.append(str(error)))
    p.goto((out / "automatic.html").resolve().as_uri())
    assert not errors, errors
    with zipfile.ZipFile(out / "trees.zip", "w", 8) as z:
        for i, t in enumerate(trees):
            leaves = [n["w"] for n in walk(t) if not n["c"]]
            assert (
                len(t["c"]) >= 2
                and len(set(leaves)) == len(leaves) >= 4
                and set(t["pair"]) <= set(leaves)
            )
            assert all(
                n["m"]
                and n["src"].startswith("https://en.wiktionary.org/wiki/")
                and (n is t or n["ref"].startswith("https://en.wiktionary.org/wiki/"))
                for n in walk(t)
            )
            svg, bad = p.evaluate(
                """i=>{wide=true;initTree(i);return [treeSVG,[...document.querySelectorAll('#pan g')].filter(g=>g.getBBox().width>289).map(g=>g.textContent)]}""",
                i,
            )
            if bad:
                errors.append((i, bad))
            ET.fromstring(svg)
            z.writestr(f"{i + 1:03}-" + "-".join(t["pair"]) + ".svg", svg)
            assert p.evaluate(
                "document.documentElement.scrollWidth<=375 && document.querySelectorAll('#refs details').length===ends(families[family]).length"
            )
            assert p.evaluate(
                "()=>{wide=false;drawTree();return document.documentElement.scrollWidth<=375&&document.querySelectorAll('#refs details').length===2}"
            )
    p.fill("#query", trees[0]["pair"][0])
    p.locator("#matches button").first.click()
    p.locator("#refs summary").first.click()
    p.click("#why")
    p.click("#all")
    p.click("#nextF")
    p.set_viewport_size({"width": 1380, "height": 900})
    p.evaluate("()=>{notes=true;wide=false;initTree(0)}")
    p.locator("#pan svg").screenshot(path=str(out / "preview.png"))
    b.close()
assert not errors, errors[:5]
print("100 trees checked in both modes. SVG archive written.")
