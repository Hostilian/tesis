"""Run against an explicitly generated local viewer; no server or network."""
import argparse
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("viewer", type=Path)
    args = parser.parse_args()
    base = args.viewer.resolve()
    expected = len(json.loads((base/"graph.json").read_text(encoding="utf-8"))["nodes"])
    assert expected > 0
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome", headless=True)
        for w, h in [(1440,1000),(390,844)]:
            page = browser.new_page(viewport={"width":w,"height":h}, reduced_motion="reduce")
            errors, remote = [], []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.on("request", lambda r: remote.append(r.url) if r.url.startswith(("http:","https:")) else None)
            page.goto((base/"index.html").as_uri())
            assert page.locator("#results button").count() == expected
            assert page.evaluate("cy.nodes().length") == expected
            page.locator("#results button").first.focus()
            page.keyboard.press("Enter")
            assert "explicit links" in page.locator("#detail").inner_text()
            page.locator("#filter").fill("unlikely-no-match")
            assert page.locator("#results button").count() == 0
            page.locator("#filter").fill("")
            assert page.locator("#results button").count() == expected
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            assert not errors, errors
            assert not remote, remote
            print(f"{w}x{h}: graph, keyboard, filter, viewport, no network/errors: PASS")
            page.close()
        browser.close()

if __name__ == "__main__":
    main()
