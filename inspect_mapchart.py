# inspect_mapchart.py
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    page = browser.new_page()

    print("🌍 Going to MapChart...")
    page.goto("https://www.mapchart.net/world.html", wait_until="domcontentloaded", timeout=60000)

    # Wait a bit for everything to load
    page.wait_for_timeout(3000)

    # Click the Save/Load button to open modal and inspect
    print("📂 Opening Save/Load modal...")
    page.locator("#downup").click()
    page.wait_for_timeout(1000)

    # Get full HTML
    html = page.content()

    # Save full HTML
    with open("mapchart_full.html", "w", encoding="utf-8") as f:
        f.write(html)
    print("✅ Saved full HTML to mapchart_full.html")

    # Also extract key elements for selector analysis
    print("\n=== SAVE/LOAD BUTTON ===")
    btn = page.locator("#downup")
    print(f"Button: {btn.get_attribute('outerHTML')}")

    print("\n=== MODAL ===")
    modal = page.locator("#saveUploadModal")
    print(f"Modal: {modal.get_attribute('outerHTML')[:2000]}")

    print("\n=== TEXTAREA ===")
    ta = page.locator("#upload-config-textarea")
    print(f"Textarea: {ta.get_attribute('outerHTML')}")

    print("\n=== LOAD BUTTON ===")
    lb = page.locator("#upload-config")
    print(f"Load btn: {lb.get_attribute('outerHTML')}")

    print("\n=== MAP CONTAINER ===")
    mc = page.locator("#map-container")
    print(f"Map container: {mc.get_attribute('outerHTML')[:3000]}")

    print("\n=== SVG ===")
    svg = page.locator("#map-container svg")
    print(f"SVG: {svg.get_attribute('outerHTML')[:3000]}")

    print("\n=== LEGEND ===")
    legend = page.locator("#legend, g#legend_group")
    print(f"Legend: {legend.get_attribute('outerHTML')[:3000]}")

    print("\n=== DOWNLOAD BUTTON ===")
    dl = page.locator("#download")
    print(f"Download: {dl.get_attribute('outerHTML')}")

    # Get all country paths
    print("\n=== COUNTRY PATHS (first 5) ===")
    paths = page.locator('#map-container path[id^="country"]').all()
    for i, p in enumerate(paths[:5]):
        print(f"  {i}: id={p.get_attribute('id')}, class={p.get_attribute('class')}, stroke={p.get_attribute('stroke')}, stroke-width={p.get_attribute('stroke-width')}")

    browser.close()
    print("\n✅ Done!")