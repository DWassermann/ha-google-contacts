"""Test how addresses are searched."""

import pytest

from custom_components.google_contacts_sync.geocode import queries


@pytest.mark.parametrize(
    ("address", "tidy", "structured"),
    [
        (
            "9 Musterstraße, Musterstadt 12345",
            "Musterstraße 9, 12345 Musterstadt",
            ("Musterstraße 9", "12345"),
        ),
        (
            "12 Beispielweg, Musterdorf 12345, DE",
            "Beispielweg 12, 12345 Musterdorf, Deutschland",
            ("Beispielweg 12", "12345"),
        ),
        (
            "Beispielweg, 19, Musterdorf, DE",
            "Beispielweg 19, Musterdorf, Deutschland",
            None,
        ),
        (
            "Beispielweg 3, 12345 Musterdorf",
            "Beispielweg 3, 12345 Musterdorf",
            ("Beispielweg 3", "12345"),
        ),
        ("12345 Musterdorf", "12345 Musterdorf", None),
        ("Musterdorf", "Musterdorf", None),
    ],
)
def test_queries(address, tidy, structured):
    result = queries(address)
    assert result[0] == {"q": tidy}
    assert {"q": address} in result
    last = result[-1]
    assert (last.get("street"), last.get("postalcode")) == (structured or (None, None))


async def test_falls_back_and_retries_after_improvement(
    hass, hass_storage, aioclient_mock
):
    from custom_components.google_contacts_sync.const import DOMAIN
    from custom_components.google_contacts_sync.geocode import URL, Geocoder

    address = "Beispielweg 3, 12345 Misspelt"
    today = (
        __import__("homeassistant.util.dt", fromlist=["utcnow"]).utcnow().toordinal()
    )
    hass_storage[f"{DOMAIN}.places"] = {
        "version": 1,
        "key": f"{DOMAIN}.places",
        "data": {address: {"tried": today}, "Known": {"tried": today, "version": 3}},
    }
    aioclient_mock.get(
        URL, params={"q": address, "format": "jsonv2", "limit": "1"}, json=[]
    )
    aioclient_mock.get(
        URL,
        params={
            "street": "Beispielweg 3",
            "postalcode": "12345",
            "format": "jsonv2",
            "limit": "1",
        },
        json=[{"lat": "48", "lon": "10"}],
    )
    geocoder = Geocoder(hass)
    await geocoder.async_load()
    geocoder.async_queue([address, "Known"])
    await hass.async_block_till_done(wait_background_tasks=True)
    assert geocoder.get(address) == (48.0, 10.0)
    assert aioclient_mock.call_count == 2


def test_venue():
    result = queries("CAFE, Beispielpl. 6, 12345 Ort, Deutschland")
    assert {"q": "Beispielplatz 6, 12345 Ort, Deutschland"} in result
    assert result[-1] == {"street": "Beispielplatz 6", "postalcode": "12345"}


async def test_locate(hass, aioclient_mock, hass_ws_client, make_entry):
    from custom_components.google_contacts_sync.const import DOMAIN
    from custom_components.google_contacts_sync.geocode import URL

    from .conftest import CONNECTIONS, GROUPS

    aioclient_mock.get(GROUPS, json={})
    aioclient_mock.get(CONNECTIONS, json={"nextSyncToken": "s"})
    entry = make_entry()
    await hass.config_entries.async_setup(entry.entry_id)
    client = await hass_ws_client(hass)

    async def locate():
        await client.send_json_auto_id(
            {"type": f"{DOMAIN}/locate", "address": "Weg 1, Ort"}
        )
        return await client.receive_json()

    assert (await locate())["error"]["code"] == "not_allowed"
    hass.config_entries.async_update_entry(entry, options={"geocode": True})
    aioclient_mock.get(URL, status=503)
    assert (await locate())["error"]["code"] == "unavailable"
    aioclient_mock.clear_requests()
    aioclient_mock.get(URL, json=[{"lat": "48", "lon": "10"}])
    assert (await locate())["result"]["position"] == [48.0, 10.0]
    assert (await locate())["result"]["position"] == [48.0, 10.0]
    assert aioclient_mock.call_count == 1
