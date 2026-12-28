"""Test the contacts page in a real browser."""

from pathlib import Path

import pytest
from playwright.sync_api import expect, sync_playwright

HERE = Path(__file__).parent
PANEL = HERE.parent / "custom_components/google_contacts_sync/panel.js"
HTML = """<!doctype html><meta name=viewport content="width=device-width">
<style>html,body{margin:0;height:100%}</style><body>
<script type=module src="/panel.js?v=1"></script>"""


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
        if "/panel.js" in url:
            route.fulfill(
                content_type="text/javascript",
                body=PANEL.read_text().replace("__VERSION__", "1"),
            )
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
    assert not {"note", "labels"} & set(changes)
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


FAMILY = """() => {
  const home = { value: "Alter Weg 1, 12345 Ort", type: "home", street: "Alter Weg 1", extended: "", postal_code: "12345", city: "Ort", country: "" };
  const work = { ...home, value: "Amt 9, 12345 Ort", street: "Amt 9", type: "work" };
  window.contacts = [
    contact(1, "a", "Erika", "Muster", { addresses: [home], relations: [{ value: "Max Muster", type: "spouse" }, { value: "Oma Muster", type: "mother" }, { value: "Chef Beispiel", type: "manager" }] }),
    contact(2, "a", "Max", "Muster", { addresses: [work, home] }),
    contact(3, "a", "Oma", "Muster", { addresses: [{ ...home, value: "Omaweg 3, 54321 Dorf", street: "Omaweg 3", postal_code: "54321", city: "Dorf" }] }),
    contact(4, "a", "Chef", "Beispiel"),
    contact(5, "a", "Nina", "Nachbar", { addresses: [{ ...home, value: "Neuer Ring 5, 98765 Stadt", street: "Neuer Ring 5", postal_code: "98765", city: "Stadt" }] }),
  ];
  window.online = [{ street: "Neuer Ring 7", postal_code: "11111", city: "Anderswo", country: "Deutschland", abroad: false }];
  push();
}"""


def test_address_suggestions(page):
    page.evaluate(FAMILY)
    row(page, "Erika").click()
    page.locator("[data-a=edit]").click()
    street = page.locator("[data-p=street]")
    street.click()
    # Nothing is sent for merely looking at the field.
    page.wait_for_timeout(600)
    assert last(page, "address_search") is None
    # While it is empty, the family's addresses are offered.
    street.fill("")
    expect(page.locator(".st .hints")).to_contain_text("Omaweg 3")
    expect(page.locator(".st .hints")).not_to_contain_text("Neuer Ring")
    street.fill("neuer ri")
    expect(page.locator(".st .hint").first).to_contain_text("Nina Nachbar")
    expect(page.locator(".st .hint")).to_have_count(2)
    expect(page.locator(".st .hints")).to_contain_text("OpenStreetMap")
    assert last(page, "address_search")["query"] == "neuer ri"
    page.locator(".st .hint").nth(1).click()
    expect(street).to_have_value("Neuer Ring 7")
    expect(page.locator("[data-p=city]")).to_have_value("Anderswo")
    # One's own country is not added.
    expect(page.locator("[data-p=country]")).to_have_value("")


def test_move_together(page):
    page.evaluate(FAMILY)
    row(page, "Erika").click()
    page.locator("[data-a=edit]").click()
    page.locator("[data-p=street]").fill("Neuer Ring 5")
    page.locator(".st .hint").first.click()
    page.locator("[data-a=save]").click()
    dialog = page.locator(".dlg")
    expect(dialog).to_contain_text("Neuer Ring 5, 98765 Stadt")
    # Family and people with the same address, but not the boss
    expect(dialog.locator(".pickadr")).to_have_count(2)
    expect(dialog.locator(".pickadr").nth(0)).to_contain_text("Max Muster")
    expect(dialog.locator(".pickadr input").nth(0)).to_be_checked()
    expect(dialog.locator(".pickadr input").nth(1)).not_to_be_checked()
    page.locator("[data-a=move]").click()
    expect(dialog).to_have_count(0)
    saved = last(page, "save")
    assert saved["contact_id"] == "people/c2"
    work, home = saved["changes"]["addresses"]
    assert work == {"value": "Amt 9, 12345 Ort", "type": "work"}
    assert (home["street"], home["postal_code"], home["type"]) == (
        "Neuer Ring 5",
        "98765",
        "home",
    )
    assert home["original"] == "Alter Weg 1, 12345 Ort"


def test_tidy_up_addresses(page):
    page.evaluate(
        """() => {
      const item = (n) => ({ contact_id: "people/c" + n, seen: "t", key: "k" + n, original: `Musterstr. ${n}`, text: `Musterstraße ${n}, 12345 Ort`, street: `Musterstraße ${n}`, postal_code: "12345", city: "Ort" });
      window.contacts = [1, 2, 3, 4, 5, 6, 7].map((n) => contact(n, "a", "Person", "" + n));
      window.addresses = [{ entry_id: "a", items: [1, 2, 3, 4, 5, 6].map(item), incomplete: 1 }];
      window.completed = [item(7)];
      push(); document.querySelector("google-contacts-sync-panel")._suggest();
    }"""
    )
    page.locator("[data-a=tidy]").click()
    page.locator("[data-a=norm]").click()
    page.locator("[data-a=normWeb]").click()
    expect(page.locator(".norm .one")).to_have_count(7)
    page.locator(".norm .one").nth(1).uncheck()
    button = page.locator("[data-a=normApply]")
    expect(button).to_contain_text("6")
    assert last(page, "address_apply") is None
    button.click()
    expect(page.locator(".toast")).to_contain_text("6 contacts changed")
    calls = page.evaluate(
        "window.calls.filter((c) => c.type.endsWith('/address_apply'))"
    )
    assert [len(c["items"]) for c in calls] == [5, 1]
    # One batch, so that one undo is enough
    assert len({c["batch"] for c in calls}) == 1
    assert "people/c1" not in {i["contact_id"] for c in calls for i in c["items"]}


def test_different_contacts_are_two_entries(page):
    page.evaluate(
        """() => {
      const P = document.querySelector("google-contacts-sync-panel"), side = (n, e, missing = {}) => ({ entry_id: e, contact_id: "people/c" + n, missing, newer_photo: false });
      window.contacts = [contact(1, "a", "Steffi", "Muster"), contact(2, "b", "Stephanie", "Muster")];
      window.accounts.forEach((a) => { a.can_edit = true; });
      window.same = [[side(1, "a"), side(2, "b")]];
      window.pairs = [{ score: 2, reasons: ["name"], ignore: "k", differs: { name: ["Steffi Muster", "Stephanie Muster"] }, sides: [side(1, "a"), side(2, "b", { aliases: ["Tiffy"] })] }];
      push(); P._suggest();
    }"""
    )
    page.wait_for_timeout(300)
    expect(page.locator(".rows .row")).to_have_count(2)
    page.locator("[data-a=tidy]").click()
    page.locator("[data-a=sync]").click()
    # Jane's own spelling is the first choice. Leaving both or a new one is possible.
    expect(page.locator("input[type=radio]")).to_have_count(4)
    expect(page.locator("input[type=radio]").first).to_be_checked()
    page.evaluate("() => { window.identical = window.same; window.pairs = []; }")
    page.locator("[data-a=copy]").click()
    expect(page.locator(".toast")).to_have_text("Saved")
    saved = last(page, "save")
    assert (saved["contact_id"], saved["backup"]) == ("people/c2", True)
    assert saved["changes"] == {
        "given_name": "Steffi",
        "family_name": "Muster",
        "aliases": ["Tiffy"],
    }
    # Now they are the same, so they become one entry.
    expect(page.locator(".rows .row")).to_have_count(1)


def test_paypal(page):
    page.evaluate(
        """() => {
      window.contacts = [
        contact(1, "a", "Anna", "Mail", { emails: [{ value: "pay@example.com", type: "PayPal" }, { value: "anna@example.com", type: "home" }] }),
        contact(2, "a", "Ben", "Link", { emails: [{ value: "ben@example.com", type: "paypal" }], links: [{ value: "paypal.me/BenLink", type: "" }] }),
        contact(3, "a", "Carl", "Fake", { links: [{ value: "https://paypal.me.example.com/x", type: "" }] }),
      ];
      window.copied = []; document.execCommand = () => window.copied.push(document.activeElement.value) > 0;
      push();
    }"""
    )
    row(page, "Anna").click()
    button = page.locator(".acts [data-a=paypal]")
    assert button.get_attribute("href").startswith("https://www.paypal.com/")
    # The PayPal address is not the one for writing to.
    expect(page.locator(".acts a[href='mailto:anna@example.com']")).to_have_count(1)
    button.evaluate("(e) => e.addEventListener('click', (x) => x.preventDefault())")
    button.click()
    expect(page.locator(".toast")).to_contain_text("pay@example.com copied")
    assert page.evaluate("window.copied") == ["pay@example.com"]
    # With https, there is a real clipboard. If nothing works, the address is shown.
    page.evaluate(
        """() => { Object.defineProperty(navigator, "clipboard", { configurable: true, value: { writeText: async (t) => { window.copied.push("new " + t); } } }); }"""
    )
    button.click()
    page.wait_for_timeout(100)
    assert page.evaluate("window.copied.at(-1)") == "new pay@example.com"
    page.evaluate(
        "() => { delete navigator.clipboard; document.execCommand = () => false; }"
    )
    button.click()
    expect(page.locator(".toast")).to_contain_text("Enter pay@example.com")

    page.evaluate(
        "() => document.querySelector('google-contacts-sync-panel')._go({ n: 'contact', k: 'a/people/c2' })"
    )
    link = page.locator(".acts a[href='https://www.paypal.com/paypalme/BenLink']")
    expect(link).to_have_count(1)
    # Something that only looks like PayPal gets no button.
    page.evaluate(
        "() => document.querySelector('google-contacts-sync-panel')._go({ n: 'contact', k: 'a/people/c3' })"
    )
    expect(page.locator(".pane h1")).to_have_text("Carl Fake")
    expect(page.locator(".acts a[href*=paypal]")).to_have_count(0)


def test_iban(page):
    row(page, "Erika").click()
    page.locator("[data-a=edit]").click()
    page.locator("[data-a=addVal][data-f=ibans]").click()
    field = page.locator("[data-v=ibans] input")
    # One wrong digit
    field.fill("DE89 3704 0044 0532 0130 01")
    page.locator("[data-a=save]").click()
    expect(page.locator(".toast")).to_contain_text("Please check this IBAN")
    assert last(page, "save") is None
    field.fill("de89 3704 0044 0532 0130 00")
    page.locator("[data-a=save]").click()
    shown = page.locator("[data-a=copyIban]")
    expect(shown).to_contain_text("DE89 3704 0044 0532 0130 00")
    assert last(page, "save")["changes"] == {"ibans": ["DE89370400440532013000"]}
    page.evaluate(
        "() => { window.copied = []; document.execCommand = () => window.copied.push(document.activeElement.value) > 0; }"
    )
    shown.click()
    expect(page.locator(".toast")).to_have_text("IBAN copied")
    assert page.evaluate("window.copied") == ["DE89370400440532013000"]


def test_reloads_after_an_update(page):
    row(page, "Erika").click()
    page.locator("[data-a=edit]").click()
    page.locator("[name=given_name]").fill("Erica")
    # Never while something is being edited
    page.evaluate("() => { window.version = '2'; push(); }")
    page.wait_for_timeout(200)
    expect(page.locator("[name=given_name]")).to_have_value("Erica")
    with page.expect_navigation():
        page.locator("[data-a=save]").click()
    # Only once, even if the old page comes back.
    page.evaluate((HERE / "panel.js").read_text())
    page.evaluate("() => { window.version = '2'; }")
    expect(page.locator(".rows .row:not(.sk)")).to_have_count(3)
    page.evaluate("() => push()")
    page.wait_for_timeout(300)
    assert page.evaluate("window.version") == "2"


def test_nothing_is_shortened_by_accident(page):
    show = """(can) => {
      const P = document.querySelector("google-contacts-sync-panel"), side = (n, e) => ({ entry_id: e, contact_id: "people/c" + n, missing: {}, newer_photo: false });
      window.contacts = [contact(1, "a", "Aida", "Muster"), contact(2, "b", "Aida", "")];
      window.accounts[1].can_edit = can;
      push();
      P._go({ n: "sync", back: { n: "tidy" }, s: { differs: { name: ["Aida Muster", "Aida"] }, sides: [side(1, "a"), side(2, "b")] } });
    }"""
    page.evaluate(show, False)
    # Only the short name could be copied, so nothing is chosen, and the page says why.
    expect(page.locator("input[value=both]")).to_be_checked()
    expect(page.locator("[data-a=copy]")).to_be_disabled()
    expect(page.locator(".pane")).to_contain_text("You may not change joe")
    page.evaluate(show, True)
    expect(page.locator("input[type=radio]:checked")).to_have_value("0")
    expect(page.locator(".pane")).not_to_contain_text("You may not change")


def test_tidy_up_phone_numbers(page):
    page.evaluate(
        """() => {
      window.phones = [{ entry_id: "a", items: [{ contact_id: "people/c1", seen: "t1", key: "k1", original: "0171 1234567", text: "+49 171 1234567", phone: "+49 171 1234567" }] }];
      document.querySelector("google-contacts-sync-panel")._suggest();
    }"""
    )
    page.locator("[data-a=tidy]").click()
    expect(page.locator(".pane")).to_contain_text("1 phone number could be")
    page.locator("[data-a=norm]").click()
    expect(page.locator(".pane h2")).to_have_text("Tidy up phone numbers")
    expect(page.locator(".norm")).to_contain_text("+49 171 1234567")
    page.locator("[data-a=normApply]").click()
    expect(page.locator(".toast")).to_contain_text("1 contacts changed")
    [item] = last(page, "address_apply")["items"]
    assert item["phone"] == "+49 171 1234567"


def test_edit_before_synchronizing(page):
    page.evaluate(
        """() => {
      const side = (n, e, missing = {}) => ({ entry_id: e, contact_id: "people/c" + n, missing, newer_photo: false });
      window.contacts = [contact(1, "a", "Aida", "Kulasim"), contact(2, "b", "Aida", "")];
      window.pairs = [{ score: 1, reasons: ["phone"], ignore: "k", differs: { name: ["Aida Kulasim", "Aida"] }, sides: [side(1, "a"), side(2, "b")] }];
      push(); document.querySelector("google-contacts-sync-panel")._suggest();
    }"""
    )
    page.locator("[data-a=tidy]").click()
    page.locator("[data-a=sync]").click()
    # Only one's own contact can be edited, but both can be looked at.
    expect(page.locator(".duo [data-a=editHere]")).to_have_count(1)
    page.locator(".duo .row").nth(1).click()
    expect(page.locator(".pane h1")).to_have_text("Aida")
    page.locator("[data-a=close]").click()
    expect(page.locator(".duo .row")).to_have_count(2)

    page.locator("[data-a=editHere]").click()
    page.locator("[name=family_name]").fill("Kulasin")
    page.evaluate("() => { window.pairs[0].differs.name[0] = 'Aida Kulasin'; }")
    page.locator("[data-a=save]").click()
    # Back where it was, with the new name
    expect(page.locator(".duo .row").first).to_contain_text("Aida Kulasin")
    expect(page.locator("[data-a=copy]")).to_have_count(1)

    # If nothing is left to do, the page says so.
    page.locator("[data-a=editHere]").click()
    page.locator("[name=family_name]").fill("")
    page.evaluate("() => { window.pairs = []; }")
    page.locator("[data-a=save]").click()
    expect(page.locator(".toast")).to_contain_text("Nothing left")


def test_edit_from_the_list_of_numbers(page):
    page.evaluate(
        """() => {
      window.phones = [{ entry_id: "a", items: [{ contact_id: "people/c1", seen: "t1", key: "k1", original: "0171 1234567", text: "+49 171 1234567", phone: "+49 171 1234567" }] }];
      document.querySelector("google-contacts-sync-panel")._suggest();
    }"""
    )
    page.locator("[data-a=tidy]").click()
    page.locator("[data-a=norm]").click()
    box = page.locator(".norm .one")
    box.uncheck()
    page.locator(".norm [data-a=editHere]").click()
    expect(page.locator("[name=given_name]")).to_have_value("Erika")
    page.locator("[data-a=close]").click()
    # The choice made before is still there.
    expect(box).not_to_be_checked()


def test_copy_iban_and_relationship(page):
    page.evaluate(
        """() => {
      const P = document.querySelector("google-contacts-sync-panel"), side = (n, e, missing = {}) => ({ entry_id: e, contact_id: "people/c" + n, missing, newer_photo: false });
      window.accounts[1].can_edit = true;
      window.contacts = [contact(1, "a", "Max", "Muster"), contact(2, "b", "Max", "Muster", { ibans: ["AT611904300234573201"], relations: [{ value: "Oma Muster", type: "mother" }] })];
      push();
      P._go({ n: "sync", back: { n: "tidy" }, s: { differs: {}, sides: [side(1, "a"), side(2, "b", { ibans: ["DE89370400440532013000"], relations: [{ value: "Stephanie Muster", type: "spouse" }] })] } });
    }"""
    )
    expect(page.locator(".pane")).to_contain_text("DE89 3704 0044 0532 0130 00")
    expect(page.locator(".pane")).to_contain_text("Spouse")
    page.locator("[data-a=copy]").click()
    expect(page.locator(".toast")).to_have_text("Saved")
    # What was there stays.
    assert last(page, "save")["changes"] == {
        "ibans": ["AT611904300234573201", "DE89370400440532013000"],
        "relations": [
            {"value": "Oma Muster", "type": "mother"},
            {"value": "Stephanie Muster", "type": "spouse"},
        ],
    }


def test_replacing_a_photo_can_be_undone(page):
    page.evaluate(
        """() => {
      const P = document.querySelector("google-contacts-sync-panel");
      P.sug.photos = [{ entry_id: "b", contact_id: "people/c2", from_entry_id: "a", from_contact_id: "people/c1", photo: "https://photos.test/9=s100" }];
      window.accounts[1].can_edit = true;
      window.contacts = [contact(2, "b", "Max", "Beispiel", { photo: "https://photos.test/2=s100", own_photo: true })];
      push();
      P._takePhoto(P.sug.photos[0]);
    }"""
    )
    expect(page.locator(".toast")).to_have_text("Saved")
    assert last(page, "save")["backup"] is True
    assert last(page, "save")["changes"] == {}
    assert last(page, "photo")["from"] == {"entry_id": "a", "contact_id": "people/c1"}


def test_choose_whom_to_merge_with(page):
    page.evaluate(
        "() => { window.contacts.push(contact(4, 'a', 'Rike', 'Muster'), contact(5, 'a', 'Otto', 'Anders')); push(); }"
    )
    # Even when the contact was opened from "Tidy up"
    page.evaluate(
        """() => document.querySelector("google-contacts-sync-panel")._go({ n: "contact", k: "a/people/c1", back: { n: "tidy" } })"""
    )
    page.locator("[data-a=mergeWith]").click()
    picks = page.locator(".picks [data-a=picked]")
    expect(picks.first).to_contain_text("Rike Muster")
    assert "Erika Muster" not in page.locator(".picks").inner_text()
    page.locator(".pane .find").fill("rike")
    expect(picks).to_have_count(1)
    picks.click()
    expect(page.locator("[data-a=merge]")).to_be_visible()
    assert last(page, "link")["ids"] == ["people/c1", "people/c4"]
    # The pair is in "Tidy up" as well.
    page.locator("[data-a=close]").first.click()
    expect(page.locator(".card")).to_contain_text("Chosen by you")


def test_choose_someone_from_the_other_account(page):
    row(page, "Erika").click()
    page.locator("[data-a=mergeWith]").click()
    page.locator(".picks [data-a=picked]").filter(has_text="Max").first.click()
    expect(page.locator("[data-a=copy]")).to_be_visible()
    page.locator("[data-a=close]").first.click()
    expect(page.locator(".card")).to_contain_text("Chosen by you")


def test_search_in_tidy_up(page):
    page.evaluate(
        """() => {
      const side = (n, e) => ({ entry_id: e, contact_id: "people/c" + n, missing: {}, newer_photo: false });
      window.contacts.push(contact(4, "a", "Otto", "Anders"), contact(5, "b", "Otto", "Anders"), contact(6, "a", "Erika", "Muster"));
      window.pairs = [{ score: 2, reasons: ["name"], differs: { company: ["x", "y"] }, ignore: "x", sides: [side(4, "a"), side(5, "b")] }];
      window.dups = [{ entry_id: "a", ids: ["people/c1", "people/c6"], score: 2, reasons: ["name"] }];
      window.undo = [{ id: "u", entry_id: "a", time: "2026-01-01T00:00:00Z", action: "merge", names: ["Zoe Beispiel"] }];
      push();
    }"""
    )
    page.locator("[data-a=tidy]").click()
    cards = page.locator(".pane .card:visible")
    expect(cards).to_have_count(2)
    find = page.locator(".tfind")
    find.fill("otto")
    expect(cards).to_have_count(1)
    expect(page.locator(".pane h2:visible")).to_have_text(
        ["Tidy up", "Compare accounts"]
    )
    # Still there, and still being typed in, after new suggestions
    page.evaluate(
        """() => document.querySelector("google-contacts-sync-panel")._suggest()"""
    )
    expect(find).to_have_value("otto")
    expect(find).to_be_focused()
    expect(cards).to_have_count(1)
    # Works although nothing is missing
    page.locator("[data-a=keep]:visible").click()
    page.wait_for_timeout(100)
    assert last(page, "ignore")["entry_id"] == "a"
    find.fill("zoe")
    expect(page.locator(".pane .li:visible")).to_have_count(1)
    find.fill("nobody")
    expect(page.locator(".zero")).to_be_visible()
    expect(page.locator(".pane h2:visible")).to_have_text(["Tidy up"])


SYNC = """(more) => {
  const P = document.querySelector("google-contacts-sync-panel"), side = (n, e, missing = {}) => ({ entry_id: e, contact_id: "people/c" + n, missing, newer_photo: false });
  window.accounts[1].can_edit = more.can ?? true;
  const wrong = { value: "030 111", type: "home" }, old = { value: "030 222", type: "work" }, keep = { value: "030 333", type: "main" };
  const adr = { value: "Weg 1, 12345 Ort", type: "home", street: "Weg 1", postal_code: "12345", city: "Ort" };
  window.contacts = [
    contact(1, "a", "Max", "Muster", { phones: [wrong, keep, old], company: "Alt", addresses: [adr], relations: [{ value: "Steffi", type: "friend" }] }),
    contact(2, "b", "Max", "Muster", { phones: [keep], company: "Neu", emails: [{ value: "x@example.com", type: "home" }] }),
    contact(3, "a", "Steffi", ""), contact(4, "b", "Stephanie", ""),
  ];
  window.same = [[side(3, "a"), side(4, "b")]];
  push();
  setTimeout(() => P._suggest().then(() => P._go({ n: "sync", back: { n: "tidy" }, s: { differs: { company: ["Alt", "Neu"] }, sides: [side(1, "a"), side(2, "b", { phones: [wrong, old], addresses: [adr], relations: [{ value: "Stephanie", type: "friend" }] })] } })), 50);
}"""


def saves(page):
    calls = page.evaluate("window.calls.filter((c) => c.type.endsWith('/save'))")
    return {c["contact_id"]: c for c in calls}


def test_remove_and_set_anew_while_synchronizing(page):
    page.evaluate(SYNC, {})
    rows = page.locator(".det")
    expect(rows).to_have_count(4)
    rows.nth(0).locator("[data-a=drop]").click()
    expect(rows.nth(0)).to_contain_text("Will be removed for Jane")
    rows.nth(1).locator("[data-a=redo]").click()
    rows.nth(1).locator(".redo input").fill("")
    page.locator("[data-a=copy]").click()
    # Nothing is written with an empty entry.
    expect(page.locator(".toast")).to_contain_text("Please fill in")
    assert saves(page) == {}
    rows.nth(1).locator(".redo input").fill("030 999")
    rows.nth(2).locator("[data-a=redo]").click()
    rows.nth(2).locator("[data-p=street]").fill("Weg 2")
    rows.nth(3).locator("[data-a=redo]").click()
    rows.nth(3).locator(".redo select").select_option("partner")
    page.locator("input[name=dif-company][value=new]").check()
    page.locator(".redo[data-new=company] input").fill("Ganz neu")
    expect(page.locator("[data-a=copy]")).to_have_text("Apply 5 changes")
    page.locator("[data-a=copy]").click()
    expect(page.locator(".toast")).to_have_text("Saved")
    one, two = saves(page)["people/c1"], saves(page)["people/c2"]
    assert one["backup"] is two["backup"] is True
    assert one["changes"]["phones"] == [
        {"value": "030 333", "type": "main"},
        {"value": "030 999", "type": "work"},
    ]
    assert two["changes"]["phones"] == one["changes"]["phones"]
    assert one["changes"]["addresses"][0]["street"] == "Weg 2"
    assert one["changes"]["addresses"][0]["original"] == "Weg 1, 12345 Ort"
    assert "original" not in two["changes"]["addresses"][0]
    assert one["changes"]["relations"] == [{"value": "Steffi", "type": "partner"}]
    assert two["changes"]["relations"] == [{"value": "Stephanie", "type": "partner"}]
    assert one["changes"]["company"] == two["changes"]["company"] == "Ganz neu"
    assert "emails" not in two["changes"]


def test_remove_for_both_and_change_of_mind(page):
    page.evaluate(SYNC, {})
    rows = page.locator(".det")
    # Tapping again takes it back.
    rows.nth(0).locator("[data-a=drop]").click()
    rows.nth(0).locator("[data-a=drop]").click()
    expect(rows.nth(0).locator("input")).to_be_checked()
    rows.nth(3).locator("[data-a=drop]").click()
    for i in (1, 2):
        rows.nth(i).locator("input").uncheck()
    page.locator("input[name=dif-company][value=drop]").check()
    page.locator("[data-a=copy]").click()
    expect(page.locator(".toast")).to_have_text("Saved")
    assert saves(page)["people/c1"]["changes"] == {"company": "", "relations": []}
    assert saves(page)["people/c2"]["changes"] == {
        "company": "",
        "phones": [
            {"value": "030 333", "type": "main"},
            {"value": "030 111", "type": "home"},
        ],
    }


def test_removing_needs_both_accounts(page):
    page.evaluate(SYNC, {"can": False})
    expect(page.locator("input[name=dif-company]").first).to_be_visible()
    assert page.locator("input[value=drop], input[value=new]").count() == 0


BARTHS = """(type) => {
  const adr = { value: "Weg 9, 12345 Ort", type, street: "Weg 9", extended: "", postal_code: "12345", city: "Ort", country: "", latitude: 1, longitude: 2 };
  window.contacts = [
    contact(1, "a", "Simon", "Muster", { addresses: [adr], relations: [{ value: "Anita Muster", type: "spouse" }, { value: "Conny Muster", type: "sister" }, { value: "Jacomo Muster", type: "child" }] }),
    contact(2, "a", "Anita", "Muster"), contact(3, "a", "Jacomo", "Muster"),
    contact(4, "a", "Conny", "Muster", { addresses: [{ ...adr, value: "Ring 1, 54321 Dorf", street: "Ring 1", type: "home" }] }),
  ];
  push();
}"""


def test_pass_on_an_address(page):
    page.evaluate(BARTHS, "home")
    row(page, "Simon").click()
    expect(page.locator(".card")).to_contain_text(
        "Missing for Anita Muster, Jacomo Muster"
    )
    page.locator("[data-a=share]").click()
    boxes = page.locator(".dlg .pickadr input")
    expect(boxes).to_have_count(3)
    # The partner and the children, but not the sister, who lives elsewhere
    assert [boxes.nth(i).is_checked() for i in range(3)] == [True, True, False]
    page.locator("[data-a=move]").click()
    expect(page.locator(".dlg")).to_have_count(0)
    assert set(saves(page)) == {"people/c2", "people/c3"}
    for call in saves(page).values():
        [address] = call["changes"]["addresses"]
        assert (address["street"], address["type"]) == ("Weg 9", "home")
        assert "latitude" not in address


def test_take_over_an_address_labelled_work(page):
    page.evaluate(BARTHS, "work")
    row(page, "Jacomo").click()
    button = page.locator("[data-a=share]")
    expect(button).to_contain_text("Use Simon Muster")
    expect(page.locator(".card")).to_have_count(0)
    button.click()
    checked = page.locator(".dlg .pickadr:has(:checked)")
    # Only for the one whose page this is. The others can be ticked.
    expect(checked).to_have_count(1)
    expect(checked).to_contain_text("Jacomo")
    page.locator(".dlg .pickadr").filter(has_text="Anita").click()
    page.locator("[data-a=move]").click()
    expect(page.locator(".dlg")).to_have_count(0)
    assert set(saves(page)) == {"people/c2", "people/c3"}


def test_order_of_relationships(page):
    page.evaluate(
        """() => {
      const r = (value, type) => ({ value, type });
      window.contacts = [contact(1, "a", "Simon", "Muster", { relations: [r("Bea", "friend"), r("Zoe", "child"), r("Conny", "sister"), r("Änne", "child"), r("Oma", "mother"), r("Ben", "child"), r("Anita", "spouse")] })];
      push();
    }"""
    )
    row(page, "Simon").click()
    order = ["Anita", "Änne", "Ben", "Zoe", "Oma", "Conny", "Bea"]
    names = page.locator(".pane .li .t").all_inner_texts()
    assert [n.split("\n")[0] for n in names] == order
    page.locator("[data-a=edit]").click()
    inputs = page.locator("[data-v=relations] input")
    assert [inputs.nth(i).input_value() for i in range(7)] == order
    # The order alone is no change.
    page.locator("[data-a=save]").click()
    expect(page.locator(".pane h1")).to_have_text("Simon Muster")
    assert last(page, "save") is None


def test_addresses_that_cannot_be_completed(page):
    page.evaluate(
        """() => {
      window.addresses = [{ entry_id: "a", items: [], incomplete: 1, open: [{ contact_id: "people/c1", original: "Weg 26, Ort", key: "k1" }] }];
      window.completed = [];
      document.querySelector("google-contacts-sync-panel")._suggest();
    }"""
    )
    page.locator("[data-a=tidy]").click()
    page.locator("[data-a=norm]").click()
    pane = page.locator(".pane")
    # The page says which one it is, not that everything is fine.
    expect(pane).to_contain_text("Weg 26, Ort")
    expect(pane).not_to_contain_text("All addresses are tidy")
    page.locator("[data-a=normWeb]").click()
    expect(page.locator(".toast")).to_contain_text("Nothing definite")
    expect(pane).to_contain_text("Erika Muster")
    page.locator(".open [data-a=editHere]").click()
    expect(page.locator("[name=given_name]")).to_have_value("Erika")
    page.locator("[data-a=close]").click()
    page.locator("[data-a=openLeave]").click()
    page.wait_for_timeout(100)
    assert last(page, "address_ignore")["keys"] == ["k1"]


def test_add_the_missing_side_of_relationships(page):
    page.evaluate(
        """() => {
      window.kin = [{ entry_id: "a", items: [{ contact_id: "people/c1", seen: "t1", key: "k1", original: "Max Beispiel", text: "Max Beispiel", relation: "mother" }] }];
      document.querySelector("google-contacts-sync-panel")._suggest();
    }"""
    )
    page.locator("[data-a=tidy]").click()
    expect(page.locator(".pane")).to_contain_text("1 relationship can be updated")
    page.locator("[data-a=norm]").click()
    expect(page.locator(".norm")).to_contain_text("Mother: Max Beispiel")
    page.locator("[data-a=normApply]").click()
    expect(page.locator(".toast")).to_contain_text("1 contacts changed")
    assert last(page, "address_apply")["items"][0]["relation"] == "mother"


def test_known_relationships_while_editing(page):
    page.evaluate(
        """() => {
      const r = (value, type) => ({ value, type });
      window.contacts = [
        contact(1, "a", "Anton", "Muster", { relations: [r("Berta Muster", "sibling"), r("Oma Muster", "parent")] }),
        contact(2, "a", "Berta", "Muster"),
        contact(3, "a", "Clara", "Muster", { relations: [r("Oma Muster", "parent")] }),
        contact(4, "a", "Oma", "Muster"),
      ];
      push();
    }"""
    )
    row(page, "Berta").click()
    page.locator("[data-a=edit]").click()
    also = page.locator("[data-a=addKin]")
    expect(also).to_have_text(["Anton Muster (Sibling)"])
    also.click()
    expect(page.locator("[data-v=relations] input")).to_have_value("Anton Muster")
    expect(page.locator(".also")).to_have_count(0)
    # Neutral ones only
    kinds = page.locator("[data-v=relations] option").all_inner_texts()
    assert {"Parent", "Sibling"} <= set(kinds)
    assert not {"Mother", "Father", "Brother", "Sister"} & set(kinds)
    page.locator("[data-a=save]").click()
    expect(page.locator(".pane h1")).to_have_text("Berta Muster")
    assert last(page, "save")["changes"] == {
        "relations": [{"value": "Anton Muster", "type": "sibling"}]
    }


def test_relationship_without_the_second_first_name(page):
    page.evaluate(
        """() => {
      window.contacts = [contact(1, "a", "Jacomo", "Muster", { relations: [{ value: "Josephine Muster", type: "sibling" }, { value: "Nina", type: "colleague" }] }), contact(2, "a", "Josephine Frieda", "Muster")];
      push();
    }"""
    )
    row(page, "Jacomo").click()
    expect(page.locator(".pane")).to_contain_text("Colleague")
    page.locator("[data-a=openRel]").click()
    expect(page.locator(".pane h1")).to_have_text("Josephine Frieda Muster")
    expect(page.locator("[data-a=openRel]")).to_contain_text("Jacomo Muster")


def test_address_suggestions_in_the_town_fields(page):
    page.evaluate(FAMILY)
    row(page, "Erika").click()
    page.locator("[data-a=edit]").click()
    city = page.locator("[data-p=city]")
    city.fill("sta")
    hint = page.locator(".town .hint")
    # A town that somebody else lives in, and the whole address from the online search
    expect(hint).to_have_text(["98765 Stadt", "Neuer Ring 711111 Anderswo"])
    assert last(page, "address_search")["query"] == "Alter Weg 1, 12345 sta"
    hint.first.click()
    expect(city).to_have_value("Stadt")
    expect(page.locator("[data-p=postal_code]")).to_have_value("98765")
    # The street stays.
    expect(page.locator("[data-p=street]")).to_have_value("Alter Weg 1")
    page.locator("[data-p=postal_code]").fill("5432")
    expect(hint.first).to_have_text("54321 Dorf")


def test_address_suggestions_while_synchronizing(page):
    page.evaluate(SYNC, {})
    page.evaluate(
        """() => {
      window.contacts.push(contact(9, "a", "Nina", "Muster", { addresses: [{ value: "Neuer Ring 5, 98765 Stadt", type: "home", street: "Neuer Ring 5", postal_code: "98765", city: "Stadt" }] }));
      window.online = []; push();
    }"""
    )
    page.locator(".det").nth(2).locator("[data-a=redo]").click()
    page.locator("[data-p=street]").fill("neuer")
    page.locator(".st .hint").filter(has_text="Nina Muster").click()
    expect(page.locator("[data-p=city]")).to_have_value("Stadt")
    page.locator("[data-a=copy]").click()
    expect(page.locator(".toast")).to_have_text("Saved")
    for call in saves(page).values():
        assert call["changes"]["addresses"][0]["street"] == "Neuer Ring 5"


CROP = """async () => {
  const P = document.querySelector("google-contacts-sync-panel"), c = new OffscreenCanvas(600, 600), g = c.getContext("2d");
  // Every place has its own colour, to see where the picture is.
  for (let i = 0; i < 60; i++) for (let j = 0; j < 60; j++) { g.fillStyle = `rgb(${i * 4},${j * 4},0)`; g.fillRect(i * 10, j * 10, 10, 10); }
  P._cropDialog(await createImageBitmap(c));
}"""


def middle(page):
    return page.evaluate(
        """() => [...document.querySelector("google-contacts-sync-panel").shadowRoot.querySelector(".crop canvas").getContext("2d").getImageData(360, 360, 1, 1).data].slice(0, 2)"""
    )


@pytest.mark.parametrize("lost", [False, True])
def test_move_a_photo_after_zooming(browser, page, lost):
    page.evaluate(CROP)
    box = page.locator(".crop").bounding_box()
    x, y = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
    touch = page.context.new_cdp_session(page)

    def send(kind, *points):
        touch.send(
            "Input.dispatchTouchEvent",
            {
                "type": kind,
                "touchPoints": [{"x": a, "y": b, "id": i} for i, a, b in points],
            },
        )

    if lost:
        # Phones don't always say that a finger was lifted.
        page.evaluate(
            """() => { window.addEventListener("touchend", (e) => e.stopImmediatePropagation(), { capture: true }); const b = document.querySelector("google-contacts-sync-panel").shadowRoot.querySelector(".crop"); b.setPointerCapture = () => {}; b.dispatchEvent(new PointerEvent("pointerdown", { pointerId: 1, pointerType: "touch", clientX: 50, clientY: 50 })); }"""
        )
    send("touchStart", (0, x - 30, y))
    send("touchStart", (0, x - 30, y), (1, x + 30, y))
    for d in (50, 70, 90):
        send("touchMove", (0, x - d, y), (1, x + d, y))
    send("touchEnd", (1, x + 90, y))
    send("touchEnd")
    zoomed = middle(page)
    assert float(page.locator(".crop + input").input_value()) > 2
    send("touchStart", (2, x, y))
    for d in (20, 40, 60):
        send("touchMove", (2, x + d, y + d))
    send("touchEnd")
    moved = middle(page)
    # Dragged to the lower right, so what was at the upper left is in the middle now
    assert moved[0] < zoomed[0] - 8
    assert moved[1] < zoomed[1] - 8


def test_move_a_photo_with_the_mouse(page):
    page.evaluate(CROP)
    page.locator(".crop + input").fill("3")
    before = middle(page)
    box = page.locator(".crop").bounding_box()
    page.mouse.move(box["x"] + 100, box["y"] + 100)
    page.mouse.down()
    page.mouse.move(box["x"] + 160, box["y"] + 100, steps=4)
    page.mouse.up()
    after = middle(page)
    assert after[0] < before[0] - 8
    assert after[1] == before[1]
    page.mouse.move(box["x"] + 100, box["y"] + 200)
    assert middle(page) == after
