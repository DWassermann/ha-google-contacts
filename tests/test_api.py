"""Test talking to Google: pages, errors and photos."""

import pytest
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from custom_components.google_contacts_sync import api as module
from custom_components.google_contacts_sync.api import (
    ApiError,
    AuthError,
    PeopleApi,
    SyncTokenExpired,
)

from .conftest import CONNECTIONS, person

BATCH = "https://people.googleapis.com/v1/people:batchGet"
PHOTO = "https://lh3.googleusercontent.com/contacts/x"


@pytest.fixture
def api(hass, aioclient_mock):
    async def token():
        return "secret-token"

    return PeopleApi(async_get_clientsession(hass), token)


async def test_every_page_is_read(api, monkeypatch):
    pages = [
        {"nextPageToken": "2"},
        {
            "contactGroups": [
                {
                    "resourceName": "contactGroups/f",
                    "name": "Friends",
                    "groupType": "USER_CONTACT_GROUP",
                }
            ]
        },
    ]
    asked = []

    async def request(method, path, params=None, body=None):
        asked.append(params.get("pageToken"))
        return pages.pop(0)

    monkeypatch.setattr(api, "_request", request)
    assert await api.async_get_labels() == {"contactGroups/f": "Friends"}
    assert asked == [None, "2"]


@pytest.mark.parametrize(
    ("status", "body", "error"),
    [
        (401, {"error": {"message": "no"}}, AuthError),
        (410, {"error": {"message": "old"}}, SyncTokenExpired),
        (
            400,
            {"error": {"details": [{"reason": "EXPIRED_SYNC_TOKEN"}]}},
            SyncTokenExpired,
        ),
        (429, {"error": {"message": "slow down"}}, ApiError),
        (500, None, ApiError),
        (200, [], ApiError),
    ],
)
async def test_errors(api, aioclient_mock, status, body, error):
    aioclient_mock.get(CONNECTIONS, status=status, json=body)
    with pytest.raises(ApiError) as raised:
        await api.async_get_contacts("token")
    assert type(raised.value) is error


async def test_unreachable(api, aioclient_mock):
    aioclient_mock.get(CONNECTIONS, exc=TimeoutError)
    with pytest.raises(ApiError, match="Could not reach Google"):
        await api.async_get_contacts(None)


async def test_missing_contact(api, aioclient_mock):
    aioclient_mock.get(
        BATCH,
        json={
            "responses": [
                {
                    "requestedResourceName": "people/c1",
                    "person": person(1, "Erika Muster"),
                }
            ]
        },
    )
    with pytest.raises(ApiError, match="1 of the contacts"):
        await api.async_get_people(["people/c1", "people/c2"])


async def test_photo(api, aioclient_mock, monkeypatch):
    aioclient_mock.get(f"{PHOTO}=s720", content=b"photo")
    assert await api.async_download_photo(f"{PHOTO}=s100") == b"photo"
    # Photo addresses are public: the token stays here.
    assert "Authorization" not in (aioclient_mock.mock_calls[0][3] or {})

    monkeypatch.setattr(module, "MAX_PHOTO_DOWNLOAD", 4)
    with pytest.raises(ApiError, match="too large"):
        await api.async_download_photo(PHOTO)
    aioclient_mock.clear_requests()
    aioclient_mock.get(f"{PHOTO}=s720", status=404)
    with pytest.raises(ApiError, match="could not be downloaded"):
        await api.async_download_photo(PHOTO)
    for url in ("http://example.com/x", "file:///etc/passwd"):
        with pytest.raises(ApiError, match="no secure address"):
            await api.async_download_photo(url)
