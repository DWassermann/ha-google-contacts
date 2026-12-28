"""Constants for Google Contacts Sync."""

from datetime import timedelta

DOMAIN = "google_contacts_sync"

OAUTH2_AUTHORIZE = "https://accounts.google.com/o/oauth2/v2/auth"
OAUTH2_TOKEN = "https://oauth2.googleapis.com/token"  # noqa: S105  # nosec B105
USERINFO_URL = "https://openidconnect.googleapis.com/v1/userinfo"
PEOPLE_API = "https://people.googleapis.com/v1"

CONTACTS_SCOPE = "https://www.googleapis.com/auth/contacts"
OAUTH2_SCOPES = [CONTACTS_SCOPE, "openid", "email"]

CONF_PERSON = "person"
CONF_EDITORS = "editors"
CONF_GEOCODE = "geocode"
CONF_ADDRESS_SEARCH = "address_search"

SIGNAL_CHANGED = f"{DOMAIN}_changed"

UPDATE_INTERVAL = timedelta(minutes=5)
STORAGE_VERSION = 1
# Raise this when contact.parse returns something new, so that everything is read again.
CONTACT_FORMAT = 9
