"""Test the contacts page in a real browser."""

from pathlib import Path

import pytest
from playwright.sync_api import expect, sync_playwright

HERE = Path(__file__).parent
PANEL = HERE.parent / "custom_components/google_contacts_sync/panel.js"
HTML = """<!doctype html><meta name=viewport content="width=device-width">
<style>html,body{margin:0;height:100%}</style><body>
<script type=module src="/panel.js"></script>"""


@pytest.fixture(scope="module")
def browser():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        yield browser
        browser.close()


@pytest.fixture
def page(browser):
    page = browser.new_page(viewport={"width": 412, "height": 820})
    errors, outside = [], []
    page.on("pageerror", lambda error: errors.append(str(error)))

    def answer(route):
        url = route.request.url
        if url.endswith("/panel.js"):
            route.fulfill(content_type="text/javascript", body=PANEL.read_text())
        elif url == "http://ha.test/contacts":
            route.fulfill(content_type="text/html", body=HTML)
        else:
            if not url.startswith("https://photos.test/"):
                outside.append(url)
            route.abort()

    page.route("**/*", answer)
    page.goto("http://ha.test/contacts")
    page.evaluate((HERE / "panel.js").read_text())
    expect(page.locator(".rows .row:not(.sk)")).to_have_count(3)
    yield page
    assert errors == []
    # The page asks nobody but Home Assistant and Google's photo server.
    assert [u for u in outside if not u.startswith("http://ha.test/")] == []
    page.close()


def last(page, command):
    return page.evaluate(
        "(c) => window.calls.findLast((m) => m.type.endsWith('/' + c)) ?? null", command
    )


def row(page, text):
    return page.locator(".rows .row").filter(has_text=text).first


def test_search_and_show(page):
    page.locator(".find").fill("0171 12")
    expect(page.locator(".rows .row")).to_have_count(1)
    row(page, "Erika").click()
    expect(page.locator(".pane h1")).to_have_text("Erika Muster")
    assert page.locator(".act").first.get_attribute("href") == "tel:01711234567"


def test_account_without_a_person_shows_a_short_name(page):
    expect(page.locator(".chips .chip").filter(has_text="Jane").first).to_be_visible()
    chips = page.locator(".chips").inner_text()
    assert "joe" in chips
    assert "@" not in chips


def test_hostile_contact(page):
    """Contacts can come from anyone, so nothing in them may run."""
    row(page, "onerror").click()
    expect(page.locator(".pane h1")).to_contain_text("onerror")
    page.wait_for_timeout(200)
    links = page.locator("a").evaluate_all(
        "(l) => l.map((a) => a.getAttribute('href'))"
    )
    for link in filter(None, links):
        assert link.split(":")[0] in ("https", "http", "tel", "sms", "mailto"), link
    page.locator("[data-a=edit]").click()
    page.wait_for_timeout(200)
    assert page.evaluate("window.hacked") is None
    assert page.locator("img[src='x'], [onerror], [onload]").count() == 0


def test_edit(page):
    row(page, "Erika").click()
    page.locator("[data-a=edit]").click()
    page.locator("[name=given_name]").fill("Erica")
    page.locator("[data-a=save]").click()
    expect(page.locator(".pane h1")).to_have_text("Erica Muster")
    saved = last(page, "save")
    assert saved["contact_id"] == "people/c1"
    # Only what was seen is overwritten.
    assert saved["seen"] == "t1"


def test_aliases(page):
    page.locator(".find").fill("rike")
    expect(page.locator(".rows .row b")).to_have_text("Erika Muster")
    row(page, "Erika").click()
    expect(page.locator(".head")).to_contain_text("„Eri“, „Rike“")
    # Max's relationship says "Eri", and still leads to Erika.
    expect(page.locator(".pane [data-a=openRel]")).to_contain_text("Max Beispiel")
    page.locator("[data-a=edit]").click()
    page.locator("[name=aliases]").fill("Eri, Rike , , Erle")
    page.locator("[data-a=save]").click()
    expect(page.locator(".head")).to_contain_text("„Erle“")
    assert last(page, "save")["changes"] == {"aliases": ["Eri", "Rike", "Erle"]}


def test_company_suggestions(page):
    row(page, "Erika").click()
    page.locator("[data-a=edit]").click()
    company = page.locator("[name=company]")
    company.fill("xyz")
    expect(page.locator(".co .hint")).to_have_count(0)
    company.fill("gmb")
    expect(page.locator(".co .hint")).to_have_text(["Beispiel GmbH1 contact"])
    page.locator(".co .hint").click()
    expect(company).to_have_value("Beispiel GmbH")
    page.locator("[data-a=save]").click()
    expect(page.locator(".head")).to_contain_text("Beispiel GmbH")
    assert last(page, "save")["changes"] == {"company": "Beispiel GmbH"}


def test_other_peoples_contacts_are_read_only(page):
    row(page, "Max").click()
    expect(page.locator(".pane h1")).to_have_text("Max Beispiel")
    for action in ("edit", "askDelete", "photo", "mergeWith"):
        assert page.locator(f".pane [data-a={action}]").count() == 0


def test_take_over_a_contact(page):
    row(page, "Max").click()
    page.locator("[data-a=adopt]").click()
    expect(page.locator(".toast")).to_contain_text("Added to Jane")
    expect(page.locator(".origin")).to_contain_text("jane@example.com")
    saved = last(page, "save")
    assert saved["entry_id"] == "a"
    assert "contact_id" not in saved
    changes = saved["changes"]
    assert (changes["given_name"], changes["family_name"]) == ("Max", "Beispiel")
    assert changes["birthday"] == "1980-02-03"
    assert changes["addresses"][0]["street"] == "Weg 1"
    assert not {"latitude", "longitude"} & set(changes["addresses"][0])
    assert changes["aliases"] == ["Maxi"]
    # What is personal stays with Joe.
    assert not {"note", "labels", "relations"} & set(changes)
    assert last(page, "photo")["from"] == {"entry_id": "b", "contact_id": "people/c2"}


def test_take_over_asks_if_the_name_exists(page):
    page.evaluate(
        "() => { window.contacts[0].name = 'Beispiel, Max'; window.contacts[0].given_name = 'Max'; }"
    )
    row(page, "030").click()
    page.locator("[data-a=adopt]").click()
    expect(page.locator(".dlg")).to_contain_text("already has a contact")
    assert last(page, "save") is None
    page.locator("[data-a=noDialog]").click()
    assert last(page, "save") is None


def test_filter_for_missing_contacts(page):
    page.locator(".chip").filter(has_text="Missing for Jane").click()
    expect(page.locator(".rows .row")).to_have_count(1)
    expect(page.locator(".rows .row b")).to_have_text("Max Beispiel")


def test_loading_and_errors_are_shown(page):
    page.evaluate("() => { window.delay = 600; window.fail = 'delete'; }")
    row(page, "Erika").click()
    page.locator("[data-a=askDelete]").click()
    # Nothing is deleted without asking.
    assert last(page, "delete") is None
    page.locator("[data-a=yesDialog]").click()
    expect(page.locator(".root.wait .prog")).to_be_visible()
    expect(page.locator(".toast")).to_contain_text("Google did not accept")
    expect(page.locator(".root")).not_to_have_class("wait")
    expect(page.locator(".pane h1")).to_have_text("Erika Muster")
