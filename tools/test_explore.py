"""End-to-end checks on the built files or a deployed Pages URL."""

import os
import sys
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

url = (
    sys.argv[1]
    if len(sys.argv) > 1
    else (Path(__file__).resolve().parents[1] / "docs/index.html").as_uri()
)
expect.set_options(timeout=18000)
with sync_playwright() as q:
    b = q.chromium.launch(channel=os.getenv("BROWSER_CHANNEL") or None)
    p = b.new_page(viewport={"width": 375, "height": 812})
    p.set_default_timeout(16000)
    errors = []
    p.on("pageerror", lambda e: errors.append(str(e)))
    p.on("response", lambda r: errors.append(r.url) if r.status >= 400 else None)

    def check():
        assert p.evaluate("document.documentElement.scrollWidth <= innerWidth"), p.url
        assert not errors, errors

    def goto(s):
        p.goto(url + "#" + s)

    def search(a, b=None):
        p.fill("#labform [name=a]", a)
        if b:
            p.fill("#labform [name=b]", b)
        p.click("#labform button")

    def contains(selector, text):
        expect(p.locator(selector)).to_contain_text(text)

    goto("family-1/all")
    fold = p.locator(".fold").last
    n = p.locator(".inspect").count()
    fold.click()
    assert p.locator(".inspect").count() == 1
    p.locator(".fold").press("Enter")
    assert p.locator(".inspect").count() == n
    p.locator('.inspect[aria-label*="history in English"]').click()
    contains("#explorer h1", "history")
    search("nice")
    contains("#labresults", "Shakespeare")
    contains("#labresults", "foolish")
    check()
    p.locator("#labresults summary").filter(has_text="Explore branches").first.click()
    contains("#labresults", "conscience")
    goto("word/tongue")
    p.locator("summary").filter(has_text="Meaning shifts & metaphors").click()
    contains("#labresults", "strip of land")
    goto("node/Latin/ferre")
    contains("#labresults", "fertile")
    check()
    p.click("[data-page=connect]")
    p.wait_for_selector("#labform [name=b]")
    search("hotel", "hospital")
    contains(".fork", "hospitalis")
    check()
    p.reload()
    contains(".fork", "hospitalis")
    search("history", "envy")
    contains(".fork", "*weyd-")
    search("fictitiouswordzz", "history")
    contains("#labresults", "No shared path")
    check()
    search("engine", "engine")
    contains("#labresults", "two different")
    search("camera", "comrade")
    contains("#labresults", "diagram")
    goto("shifts/tongue")
    contains("#cards", "strip of land")
    p.select_option("#secondFilter", label="English")
    p.select_option("#thirdFilter", label="ACCEPTED")
    contains("#cards", "English")
    check()
    goto("shifts//Semantic%20evolution")
    contains("#countRows", "367 matches")
    p.click("#moreRows")
    assert p.locator("#cards article").count() == 50
    p.click("[data-page=metaphors]")
    contains("#countRows", "14,368")
    p.select_option("#firstFilter", label="Old English")
    contains("#countRows", "2,486")
    p.select_option("#firstFilter", label="English")
    p.select_option("#secondFilter", label="Strong")
    contains("#countRows", "3,974")
    search("light")
    contains("#cards", "light")
    p.reload()
    contains("#cards", "light")
    assert p.input_value("#firstFilter") == "English"
    check()
    p.set_viewport_size({"width": 1360, "height": 940})
    goto("word/prevent")
    contains("#labresults", "precede")
    check()
    p.click("[data-page=families]")
    p.wait_for_selector("#pan .inspect")
    check()
    print(
        "Passed expansion, historical quotations, node links, arbitrary paths, empty results, shift filters, both maps, reloads and mobile layout",
        url,
    )
    b.close()
