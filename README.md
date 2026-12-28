<img src="custom_components/google_contacts_sync/brand/icon.png" alt="" width="96">

# Google Contacts Sync for Home Assistant

> **Export your contacts at [contacts.google.com](https://contacts.google.com) before you start.** This software can change, merge and delete contacts in your Google account. It is a private, free project without any warranty: see the [disclaimer](DISCLAIMER.md).

Your Google contacts in Home Assistant, from one or more Google accounts, in sync both ways. Every contact keeps its source, so you always know whose address book it is in, and nothing is copied between accounts unless you ask for it.

## What you get

- A **Contacts** page in the sidebar: search, call, text, open a WhatsApp chat, email, open the address in Google Maps, add, edit and delete
- **Relationships** such as spouse, child or father, saved in Google. They are always entered on both contacts, changed on both and removed from both, and “Tidy up” adds the side that is still missing. Brothers and sisters are worked out from shared parents. When you add a relative whose address differs, you can use one address for both. An address can also be passed on to partner, children and other relatives in one go
- **Nicknames and other names**, as many as you like. Search, relationships and the comparison of accounts know all of them
- **IBAN**, checked for typing errors, saved as a custom field in Google Contacts and copied with one tap. Only people who can change an account see its IBANs
- **PayPal**: label an email address as PayPal, or add a PayPal.Me link, and pay the person from their page. A PayPal.Me link opens the person directly. PayPal has no such link for email addresses, so the address is copied for you to paste
- **Social profiles and links**
- **Photos**: choose one from your device, crop it, or take over the photo another connected account has of the same person
- **Merging duplicates**: suggestions based on names, phone numbers, emails and birthdays, with a preview of the result. Contacts with the same phone number are always listed, even if their names differ. You decide on each one. **Merge with …** on a contact lets you choose the other one yourself, from any account
- **Comparing accounts**: when two accounts have the same person, see what each one lacks and where they differ, choose what is right, and make both the same with one tap. You can also remove a detail, or set it anew for both. Short names such as Bill and William are recognized. That includes a photo one of them is missing, and one that was replaced in the other account: the newer photo is suggested, and nothing changes until you confirm it. If one account shows the photo that the person chose for their Google account, you decide which one both should have. Relationships are included if both people are in both accounts. Notes and labels stay private
- **Address suggestions** while typing, from your other contacts and, if you turn it on, from OpenStreetMap
- **Moving together**: when you change an address, related people can get the new one as well
- **Tidying up addresses** in one go: spelled the usual way, with missing postcodes and towns. You choose from a list, and can undo all of it
- **Tidying up phone numbers** the same way, with the country code. Complete for German numbers, with the code only for Austria and Switzerland, and others stay as they are
- **Taking over a contact** that only another account has, with one tap. Notes and labels are not copied
- **One entry per person**: once two accounts have the same details about someone, they are listed once. Until then, both contacts are listed
- **Undo** for merged and deleted contacts, from a backup that is made before anything is written
- Updates from Google every 5 minutes that fetch only what changed. A button on the page syncs right away. Changes you make go to Google right away
- A sensor per account with the number of contacts, and the action `google_contacts_sync.search`
- A WebSocket command, `google_contacts_sync/subscribe`, for dashboard cards, with optional map positions for addresses, and `google_contacts_sync/locate` for the position of any other address

Suggesting photos from Google Photos isn't possible: since March 2025, Google no longer lets apps search a photo library. On Android, the picture chooser offers Google Photos as a source.

## Installation

You need Home Assistant 2026.10 or newer and HACS, or its successor, the Marketplace.

1. Add `https://github.com/DWassermann/ha-google-contacts` as a custom repository of the type **Integration**.
2. Download **Google Contacts Sync** and restart Home Assistant. Restart after updates as well. If an update changes nothing but the contacts page, the new page already appears before that.

New versions show up as updates there. Each one is released only after all tests and security checks have passed.

## Setup

1. In your [Google Cloud](https://console.cloud.google.com/) project, enable the **People API**.
2. Create an **OAuth client ID** of the type **Web application** with the redirect URI `https://my.home-assistant.io/redirect/oauth`. If the Google Calendar integration is already signed in, skip this step: its client is used automatically. Enable the People API in that client's project.
3. Under **Audience**, publish the app. While it is in *Testing*, Google signs you out after 7 days.
4. In Home Assistant, add **Google Contacts Sync** under **Settings > Devices & services** and sign in. Choose the person the account belongs to: the page then shows a name and a picture instead of the email address. Repeat this for each account.
5. Under the account's options, you can change the person later and turn on looking up addresses and searching them while you type.

## Privacy

- Contacts are stored in Home Assistant's `.storage` folder and are deleted from it when you remove the account.
- Every signed-in Home Assistant user can read the contacts of all accounts. Administrators can change all of them, everyone else only those of the account that their person is set for, or that was shared with them in its options. IBANs are the exception: only those who can change an account get to see them, and only those who can change both accounts can copy them from one to the other.
- The last 30 merged and deleted contacts are kept in `.storage` for undoing.
- Google doesn't say when a photo was set. For people in several accounts, Home Assistant therefore notes when it first saw each photo. Which of two photos is newer is only known for changes made after that.
- Contacts are never written to state attributes, so they don't end up in the history.
- **Search addresses online while typing** is off by default. When it is on, what you type into an address field is sent to [Photon](https://photon.komoot.io/) by komoot, with your home's position rounded to about 10 km. The same goes for incomplete addresses when you ask to complete them. Names are not sent. Photon is a free service for fair use, so there is at most one request per second.
- **Look up addresses for maps** is off by default. When it is on, each postal address is sent once to OpenStreetMap's [Nominatim](https://nominatim.openstreetmap.org/), without the name.

Details are in [Privacy](PRIVACY.md).

## Removing it

Delete the accounts under **Settings > Devices & services**, then remove the download and restart Home Assistant. Your contacts at Google stay as they are. To revoke the access, open [your Google connections](https://myaccount.google.com/connections).

## Help

- Something doesn't work: [open an issue](https://github.com/DWassermann/ha-google-contacts/issues), without real contacts. The account's **Download diagnostics** contains only numbers.
- A security problem: see [Security](SECURITY.md), and please don't open a public issue.
- You want to contribute: see [CONTRIBUTING.md](CONTRIBUTING.md).

## License

[Apache License 2.0](LICENSE), without any warranty. See the [disclaimer](DISCLAIMER.md), also in German.

This project is not made, endorsed or supported by Google, OpenStreetMap, Home Assistant or the Open Home Foundation. Google and Google Contacts are trademarks of Google LLC.
