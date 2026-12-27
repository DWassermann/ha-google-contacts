<img src="custom_components/google_contacts_sync/brand/icon.png" alt="" width="96">

# Google Contacts Sync for Home Assistant

Your Google contacts in Home Assistant, from one or more Google accounts. Every contact keeps its source, so you always know whose address book it is in, and accounts are never merged.

**This version only reads.** Writing changes back to Google is planned. The sign-in already asks for permission to edit contacts so that you won't have to sign in again, but there is no code that writes yet.

## What you get

- Names, companies, emails, phone numbers, postal addresses, birthdays, labels and photos
- Updates every 5 minutes that fetch only what changed
- A sensor per account with the number of contacts
- The action `google_contacts_sync.search`, which returns matching contacts
- A WebSocket command, `google_contacts_sync/subscribe`, for dashboard cards
- Optional map positions for postal addresses

## Setup

1. In your [Google Cloud](https://console.cloud.google.com/) project, enable the **People API**.
2. Create an **OAuth client ID** of the type **Web application** with the redirect URI `https://my.home-assistant.io/redirect/oauth`. If the Google Calendar integration is already signed in, skip this step: its client is used automatically. Enable the People API in that client's project.
3. Under **Audience**, publish the app. While it is in *Testing*, Google signs you out after 7 days.
4. In Home Assistant, add **Google Contacts Sync** under **Settings > Devices & services** and sign in. Repeat this for each account.
5. Optionally, open the options of an account to choose the person it belongs to and to look up addresses.

## Privacy

- Contacts are stored in Home Assistant's `.storage` folder and are deleted from it when you remove the account.
- Every signed-in Home Assistant user can read the contacts of all accounts through the WebSocket command and the action.
- Contacts are never written to state attributes, so they don't end up in the history.
- **Look up addresses for maps** is off by default. When it is on, each postal address is sent once to OpenStreetMap's [Nominatim](https://nominatim.openstreetmap.org/), without the name.
