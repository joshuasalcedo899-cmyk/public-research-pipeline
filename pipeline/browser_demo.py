"""Playwright exercise: render synthetic JS content locally, no site access."""
from playwright.sync_api import sync_playwright

def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.set_content('''<div id="results"></div><script>setTimeout(() => {
        document.querySelector('#results').innerHTML = '<article>Demo: dynamic review</article>';
        }, 100);</script>''')
        page.locator('article').wait_for(timeout=5000)
        print(page.locator('article').inner_text())
        browser.close()

if __name__ == '__main__': main()
