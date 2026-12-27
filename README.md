<img src="custom_components/google_contacts_sync/brand/icon.png" alt="" width="96">

# Google Contacts Sync for Home Assistant

Your Google contacts in Home Assistant, from one or more Google accounts, in sync both ways. Every contact keeps its source, so you always know whose address book it is in, and contacts are never moved between accounts.

## What you get

- A **Contacts** page in the sidebar: search, call, text, open a WhatsApp chat, email, open the address in Google Maps, add, edit and delete
- **Relationships** such as spouse, child or father, saved in Google. The other side, and brothers and sisters, are worked out from them. When you add a relative whose address differs, you can use one address for both
- **Social profiles and links**
- **Photos**: choose one from your device, crop it, or take over the photo another connected account has of the same person
- **Merging duplicates**: suggestions based on names, phone numbers, emails and birthdays, with a preview of the result. You decide on each one
- **Comparing accounts**: when two accounts have the same person, see what each one lacks and copy the details you choose. That includes a photo one of them is missing, and one that was replaced in the other account: the newer photo is suggested, and nothing changes until you confirm it. Contacts are never copied as a whole, and notes and labels stay private
- **One row per person**: someone who is in several accounts is listed once, and you can switch between the contacts
- **Undo** for merged and deleted contacts, from a backup that is made before anything is written
- Updates from Google every 5 minutes that fetch only what changed. A button on the page syncs right away. Changes you make go to Google right away
- A sensor per account with the number of contacts, and the action `google_contacts_sync.search`
- A WebSocket command, `google_contacts_sync/subscribe`, for dashboard cards, with optional map positions for addresses, and `google_contacts_sync/locate` for the position of any other address

Suggesting photos from Google Photos isn't possible: since March 2025, Google no longer lets apps search a photo library. On Android, the picture chooser offers Google Photos as a source.

## Setup

1. In your [Google Cloud](https://console.cloud.google.com/) project, enable the **People API**.
2. Create an **OAuth client ID** of the type **Web application** with the redirect URI `https://my.home-assistant.io/redirect/oauth`. If the Google Calendar integration is already signed in, skip this step: its client is used automatically. Enable the People API in that client's project.
3. Under **Audience**, publish the app. While it is in *Testing*, Google signs you out after 7 days.
4. In Home Assistant, add **Google Contacts Sync** under **Settings > Devices & services** and sign in. Repeat this for each account.
5. Optionally, open the options of an account to choose the person it belongs to and to look up addresses.

## Privacy

- Contacts are stored in Home Assistant's `.storage` folder and are deleted from it when you remove the account.
- Every signed-in Home Assistant user can read the contacts of all accounts. Administrators can change all of them, everyone else only those of the account that their person is set for.
- The last 30 merged and deleted contacts are kept in `.storage` for undoing.
- Google doesn't say when a photo was set. For people in several accounts, Home Assistant therefore notes when it first saw each photo. Which of two photos is newer is only known for changes made after that.
- Contacts are never written to state attributes, so they don't end up in the history.
- **Look up addresses for maps** is off by default. When it is on, each postal address is sent once to OpenStreetMap's [Nominatim](https://nominatim.openstreetmap.org/), without the name.
