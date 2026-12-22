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
    page.locator('a[href="#dashboard"]').click()
    expect(page.locator("main h1")).to_have_text("运行驾驶舱")
    expect(page.locator(".powers .metric")).to_have_count(4)
    expect(page.locator(".pointlist button")).to_have_count(13)
    first = page.locator(".stamp").inner_text()
    expect(page.locator(".stamp")).not_to_have_text(first, timeout=12000)
    page.select_option('[aria-label="工况"]', "loss")
    page.get_by_text("回放", exact=True).click()
    expect(page.locator(".stamp")).to_contain_text("历史回放")
    expect(page.locator(".powers .warn")).to_have_count(2)
    assert page.locator(".trend rect").count() > 0
    page.select_option('[aria-label="趋势测点"]', "P01.CP01.VIB")
    page.select_option('[aria-label="工况"]', "cooling")
    expect(page.locator(".stamp")).to_contain_text("循环水异常")
    expect(page.locator(".powers .warn")).to_have_count(0)
    page.get_by_text("返回实时", exact=True).click()
    expect(page.locator(".stamp")).to_contain_text("连续仿真")
    page.locator('a[href="#flows"]').click()
    expect(page.locator("main h1")).to_have_text("跨系统试算")
    for idx, expected in enumerate(("19259.28", "281.809")):
        form = page.locator("main form").nth(idx)
        form.locator("button").click()
        expect(form.locator(".metric strong").first).to_have_text(expected, timeout=30000)
        form.locator("summary").click()
        assert len(form.locator("code").inner_text()) == 64
    page.locator('a[href="#modules"]').click()
    expect(page.locator("main h1")).to_have_text("专业工作台")
    page.locator('a[href="#alarms"]').click()
    expect(page.locator("main h1")).to_have_text("报警追溯")
    expect(page.locator(".event").first).to_be_visible()
    pending = page.get_by_text("确认已读", exact=True)
    if pending.count():
        pending.first.click()
    expect(page.locator(".event").filter(has_text="operator 已确认").first).to_be_visible()
    page.locator('a[href="#assistant"]').click()
    expect(page.locator("main h1")).to_have_text("运行助手")
    page.get_by_text("现在全厂出力是多少", exact=True).click()
    expect(page.locator("main section")).to_contain_text("P01.BUS01.P")
    page.fill(".ask input", "请关闭燃机")
    page.locator(".ask button").click()
    expect(page.locator("main section")).to_contain_text("仅支持")
    page.locator('a[href="#cost"]').click()
    expect(page.locator("main h1")).to_have_text("发电成本比选")
    page.get_by_role("button", name="比选一小时方案", exact=True).click()
    expect(page.locator("main section h2")).to_contain_text("932.34")
    page.fill("input[name=movement]", "0")
    page.get_by_role("button", name="比选一小时方案", exact=True).click()
    expect(page.locator("main section h2")).to_have_text("0 元")
    page.set_viewport_size({"width": 390, "height": 844})
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert page.locator("nav").evaluate("nav => nav.scrollWidth <= nav.clientWidth")
    page.locator('a[href="#modules"]').click()
    expect(page.locator("main h1")).to_have_text("专业工作台")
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
