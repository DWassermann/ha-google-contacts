# Privacy

The software runs only in your own Home Assistant. **The author receives no data**: there is no server, no analytics, no crash reports and no tracking.

| Where data goes | What | When |
| --- | --- | --- |
| Google (`people.googleapis.com`, `openidconnect.googleapis.com`, `oauth2.googleapis.com`) | Your sign-in, and the contacts and photos you change | Always, through your own Google Cloud project |
| Google (`*.googleusercontent.com`) | Requests for contact photos, from Home Assistant and from the browser of whoever looks at the page | When photos are shown, copied or compared |
| OpenStreetMap (`nominatim.openstreetmap.org`) | Postal addresses, without names | Only if you turn on **Look up addresses for maps** |
| komoot (`photon.komoot.io`) | What you type into an address field, addresses without a postcode or town when you ask to complete them, and your home's position rounded to about 10 km, without names | Only if you turn on **Search addresses online while typing** |

## What is stored

In Home Assistant's `.storage` folder, not encrypted, like everything there:

- a copy of the contacts, deleted when you remove the account
- backups of the last 30 merges, deletions and address clean-ups, for undoing them, deleted when you remove the account
- for people in several accounts: the address, a checksum and the first-seen time of their photos, deleted when you remove the account
- positions of addresses that were looked up. They are kept when you remove an account. To delete them, delete `.storage/google_contacts_sync.places` while Home Assistant is stopped

Home Assistant's backups contain these files as well, so encrypt them.

## Who can see what

- Every signed-in Home Assistant user can read the contacts of all connected accounts, except for IBANs. Those are sent only to people who can change the account, and never by the search action.
- IBANs are saved as a custom field at Google and in the local copy, not encrypted there. Don't save them if you don't want that.
- Administrators can change all accounts, everyone else only the one that their person is set for, and those shared with them under **Who else may change these contacts**.
- Only connect an account if its owner agrees, and tell people who use your Home Assistant.
- The diagnostics download contains numbers only, no names, addresses, email addresses or tokens.

## Google permissions

The integration asks for `contacts` (read and write), `openid` and `email`. It uses them only to show and change your contacts and to tell accounts apart. To revoke access, open [your Google connections](https://myaccount.google.com/connections).
