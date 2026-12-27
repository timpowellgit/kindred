"""Smoke test the standalone app and export both SVG collections."""

import os
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
out = root / "build"
out.mkdir(exist_ok=True)
errors = []
with sync_playwright() as q:
    b = q.chromium.launch(channel=os.environ.get("BROWSER_CHANNEL") or None)
    p = b.new_page(viewport={"width": 375, "height": 812}, device_scale_factor=2)
    p.on("pageerror", lambda e: errors.append(str(e)))
    p.goto((root / "index.html").as_uri())
    with zipfile.ZipFile(out / "Families.zip", "w", 8) as z:
        for i in range(100):
            svg, words, bad = p.evaluate(
                """i=>{wide=true;initTree(i);let bad=[...document.querySelectorAll('#pan g')].filter(g=>g.getBBox().width>288).map(g=>g.textContent);return [treeSVG,ends(families[i]),bad]}""",
                i,
            )
            assert not bad, bad
            assert len(set(words)) == len(words) >= 4
            ET.fromstring(svg)
            z.writestr(f"{i + 1:03}-" + "-".join(words[:3]) + ".svg", svg)
            assert p.evaluate("document.documentElement.scrollWidth<=375")
            assert p.evaluate(
                "()=>{wide=false;drawTree();return document.documentElement.scrollWidth<=375&&document.querySelectorAll('#pan g').length>3}"
            )
    p.fill("#query", "history")
    p.locator("#matches button").first.click()
    print(p.inner_text("#forest h1"))
    p.locator("#pan svg").screenshot(path=str(out / "history.png"))
    p.click("#why")
    p.click("#all")
    p.click("#nextF")
    p.click("#trees")
    assert p.is_visible("#art")
    with zipfile.ZipFile(out / "Diagrams.zip", "w", 8) as z:
        for i in range(130):
            svg, name = p.evaluate(
                "i=>{show(i);return [diagram(data[i]),num(i)+'-'+data[i].words.join('-')+'.svg']}",
                i,
            )
            ET.fromstring(svg)
            z.writestr(name, svg)
            assert p.evaluate("document.documentElement.scrollWidth<=375")
    p.click("#mode")
    p.click("#next")
    assert p.is_visible("#quiz")
    p.click("#reveal")
    assert p.is_visible("#art svg")
    p.set_viewport_size({"width": 1440, "height": 900})
    p.click("#trees")
    assert p.evaluate(
        "wide && document.querySelectorAll('#choose option').length===100"
    )
    assert not errors, errors
    b.close()
print("Checked 100 families, 130 pairs, search, comparison and quiz.")
