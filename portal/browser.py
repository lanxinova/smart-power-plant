"""Manual smoke test against the running bundle with real module requests."""
import os
from getpass import getpass
from playwright.sync_api import sync_playwright, expect
from portal.catalog import MODULES


def check(page, password):
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto("http://127.0.0.1:18860")
    page.fill("input[name=username]", "operator")
    page.fill("input[name=password]", password)
    page.locator("#signin button").click()
    expect(page.locator(".tile")).to_have_count(12)
    for key, mod in MODULES.items():
        page.locator(f'a[href="#modules/{key}"]').click()
        expect(page.locator("main h1")).to_have_text(mod.title)
        expect(page.locator(".metric")).to_have_count(len(mod.fields), timeout=15000)
        print(key, page.locator(".metric strong").all_text_contents())
        page.locator("main a").first.click()
    page.reload()
    expect(page.locator(".tile")).to_have_count(12)
    page.set_viewport_size({"width": 390, "height": 844})
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.click("#logout")
    expect(page.locator("#signin")).to_be_visible()
    assert page.request.get("http://127.0.0.1:18860/api/me").status == 401
    assert not errors, errors


if __name__ == "__main__":
    secret = os.getenv("PLANT_TEST_PASSWORD") or getpass("operator 密码 > ")
    with sync_playwright() as api:
        browser = api.chromium.launch(channel=os.getenv("PLANT_BROWSER", "chrome"))
        check(browser.new_page(), secret)
        browser.close()
