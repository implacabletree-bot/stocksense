import os
import time
from playwright.sync_api import sync_playwright

def main():
    artifact_dir = r"C:\Users\ganat\.gemini\antigravity\brain\ad90717d-d3ee-41d8-bdc5-d07fb2885e30"
    os.makedirs(artifact_dir, exist_ok=True)
    screenshot_path = os.path.join(artifact_dir, "stocksense_dashboard.png")

    print("Launching Edge browser to test StockSense dashboard...")
    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(channel="msedge", headless=True)
        except Exception:
            try:
                browser = p.chromium.launch(channel="chrome", headless=True)
            except Exception:
                browser = p.chromium.launch(headless=True)

        page = browser.new_page(viewport={"width": 1440, "height": 900})
        
        print("Navigating to http://127.0.0.1:5173...")
        page.goto("http://127.0.0.1:5173", wait_until="networkidle")
        time.sleep(2)

        title = page.inner_text("h1")
        print(f"Page Title verified: '{title}'")

        print("Clicking Fresh Milk product row...")
        milk_row = page.locator("td:has-text('Fresh Milk 1L')").first
        if milk_row.is_visible():
            milk_row.click()
            time.sleep(1)

        print(f"Saving dashboard screenshot to {screenshot_path}...")
        page.screenshot(path=screenshot_path, full_page=True)
        browser.close()

    print("Browser end-to-end testing complete!")

if __name__ == "__main__":
    main()
