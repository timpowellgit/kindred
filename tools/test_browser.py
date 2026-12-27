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
    p.goto((root / "docs/index.html").as_uri())
    with zipfile.ZipFile(out / "Families.zip", "w", 8) as z:
        count = p.evaluate("families.length")
        assert count >= 100
        for i in range(count):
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
    p.fill("#query", "weird")
    p.press("#query", "Enter")
    assert "weird" in p.inner_text("#forest h1")
    assert p.is_visible("#caution")
    assert p.locator("#refs details").count() == 2
    p.locator('.explain[aria-label*="weird"]').click()
    assert "uncanny" in p.inner_text("#change")
    assert (
        p.locator("#change a")
        .first.get_attribute("href")
        .startswith("https://en.wiktionary.org/wiki/weird")
    )
    p.keyboard.press("Escape")
    p.click("#why")
    assert p.locator(".explain").count() == 0
    p.click("#why")
    p.select_option("#right", "version")
    p.reload()
    assert p.input_value("#right") == "version"
    p.fill("#query", "camera")
    p.locator("#matches button[data-p]").first.click()
    assert p.is_visible("#art")
    p.click("#trees")
    p.fill("#query", "history")
    p.locator("#matches button").first.click()
    p.locator('.explain[aria-label*="wístōr"]').press("Enter")
    assert "dental" in p.inner_text("#change")
    p.click("#change button")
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
        "document.querySelectorAll('#choose option').length===families.length"
    )
    assert not errors, errors
    b.close()
print(f"Checked {count} families, 130 pairs, search, comparison and quiz.")
