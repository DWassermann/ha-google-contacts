// Contacts page of Google Contacts Sync. No build step and no dependencies.
const D = "google_contacts_sync";
const TEXT = {
  en: {
    search: "Search contacts", all: "All", noPhoto: "No photo", ibans: "IBAN", addIban: "Add IBAN", ibanCopied: "IBAN copied", ibanBad: "Please check this IBAN: {m}", paypal: "PayPal", ppCopied: "{m} copied. Paste it as the recipient in PayPal.", ppType: "Enter {m} as the recipient in PayPal.", alreadySame: "Nothing left to synchronize here.", notYours: "You may not change {who}’s account, so nothing can be copied there. An administrator can allow it in the options of that account.", pName: "Name", isDifferent: "different", both: "Leave both", differs: "Which one is right for both?", undoSync: "Synchronized", acTitle: "Compare accounts", acHint: "These people are in both accounts, but not with the same details. Once both are the same, they become one entry in the list. Relationships count if both people are in both accounts. Notes and labels stay private.", acCheck: "Synchronize", keep: "Leave as is", lacks: "Missing for {who}", copyN: "Synchronize {n} details", applyN: "Apply {n} changes", apply1: "Apply 1 change", dropIt: "Remove", redoIt: "Set anew", goneAt: "Will be removed for {who}", newBoth: "New for both", newVal: "Something else for both", dropBoth: "Remove for both", syncHint: "Tick what both should have. With the pencil you set it anew for both, with the bin you remove it. All of it can be undone under “Tidy up”.", noValue: "Please fill in the new entry.", copy1: "Synchronize 1 detail", photoShort: "Photo", newPhoto: "Newer photo for {who}", newPhotoOf: "Newer photo from {who}", outdated: "New for {who}", replaces: "Replaces the previous one", none: "No contacts found", loading: "Loading contacts …", compares: "Comparing contacts …", notWith: "Not in {who}’s contacts", takeC: "Add", taken: "Added to {who}’s contacts", twice: "{who} already has a contact named {name}. Add another one?", takenNote: "Notes and labels are not copied.", noPic: "Added, but without the photo.",
    noAccount: "No Google account is connected yet. Add one under Settings > Devices & services.",
    lost: "The contacts could not be loaded.", retry: "Try again",
    call: "Call", message: "Message", email: "Email", route: "Map", edit: "Edit", remove: "Delete", back: "Back", menu: "Menu", add: "New contact",
    save: "Save", cancel: "Cancel", given_name: "First name", family_name: "Last name", nickname: "Nickname", adrFind: "Street, number and town", adrOnline: "Searching online …", adrOff: "The online search is not available right now.", adrSrc: "From OpenStreetMap", moveTitle: "Change it here as well?", moveNote: "New address: {a}", moveSame: "Has the previous address, which is replaced", moveNone: "Has no address yet", moveOther: "Has another one, which stays: {a}", moveDo: "Use for the selected ones", normTitle: "Tidy up addresses", normN: "{n} addresses could be written the usual way.", norm1: "1 address could be written the usual way.", normOpen: "Take a look", normHint: "Spelled the usual way, with postcode and town if another contact has them. Nothing changes until you confirm it, and you can undo all of it later.", normAll: "Select all", normApply: "Apply", normLeave: "Never suggest the selected ones again", normWeb: "Search online for missing postcodes and towns ({n})", normWebNone: "Nothing definite was found online.", openTitle: "Postcode or town is missing", openHint: "With the pencil you open the contact. While you type in the address, you get suggestions to choose from.", openLeave: "Don’t suggest any more", normWebDone: "{n} completed", normRun: "{i} of {n} …", normDone: "{n} contacts changed", normSkip: "{n} contacts changed, {m} skipped because they were changed meanwhile", normEmpty: "All addresses are tidy.", telTitle: "Tidy up phone numbers", telN: "{n} phone numbers could be written the same way.", tel1: "1 phone number could be written the same way.", telHint: "With the country code, so that they work abroad as well, and with the same spacing. Nothing changes until you confirm it, and you can undo all of it later.", telEmpty: "All phone numbers are tidy.", kinTitle: "Update relationships", kinN: "{n} relationships can be updated.", kin1: "1 relationship can be updated.", kinHint: "What is missing on the other person’s side is added, and mother, father, brother and sister become parent and sibling. Nothing changes until you confirm it, and you can undo all of it later.", kinEmpty: "All relationships are up to date.", kinAlso: "Also known. Tap to save it here:", twiceTel: "Is there twice, one stays", undoKin: "Relationships updated", kinFail: "Saved, but not on the page of {a}.", undoTel: "Phone numbers tidied up", undoAdr: "Addresses tidied up", more: "and {n} more", person1: "1 contact", personN: "{n} contacts", aliases: "Nicknames and other names", aliasHint: "Several names? Separate them with commas. Search and relationships find all of them.", company: "Company", job_title: "Job title",
    phones: "Phone", emails: "Email", addresses: "Address", birthday: "Birthday", note: "Note", labels: "Labels", account: "Account", origin: "Saved in {who}’s Google Contacts", day: "Day", month: "Month", year: "Year (optional)",
    addPhone: "Add phone", addEmail: "Add email", relations: "Relationships", addRelation: "Add relationship", spouse: "Spouse", partner: "Partner", domesticPartner: "Partner", child: "Child", mother: "Mother", father: "Father", parent: "Parent", brother: "Brother", sister: "Sister", sibling: "Sibling", relative: "Relative", friend: "Friend", colleague: "Colleague", manager: "Manager", assistant: "Assistant", employee: "Employee", relFind: "Name, address or number", adrTitle: "Same address?", adrLone: "Missing for {a}", adrShare: "Pass on address", adrGet: "Use {who}’s address", shareTitle: "Who lives here as well?", shareWhich: "Which address?", shareNote: "It is added as “Home”. Addresses that someone already has stay.", adrTake: "Use it", adrDiff: "{a} and {b} have different addresses. Which one is right for both?", adrMiss: "{a} has no address yet. Use the one of {b}?", adrKeep: "Keep the previous address as well", adrBoth: "Use for both", adrOne: "Add for {a}", adrNo: "Leave as is", relHint: "Choose what the person is to {who}. The other side shows up on their page by itself.", links: "Profiles and links", addLink: "Add profile or link", whatsapp: "WhatsApp", addAddress: "Add address", street: "Street and number", extended: "Additional line", postal_code: "Postcode", city: "Town", country: "Country", notFound: "Not found on the map", noBirthday: "Remove birthday", noYear: "Without a year is fine too.", mobile: "Mobile", home: "Home", work: "Work", main: "Main", other: "Other", profile: "Profile", homePage: "Website", blog: "Blog", noType: "No label",
    photo: "Change photo", pick: "Choose from phone or Google Photos", pickHint: "On Android, the picture chooser also offers Google Photos, where you can search for people.",
    take: "Use this photo", from: "Photo from {who}", removePhoto: "Remove photo", crop: "Move and zoom", zoom: "Zoom",
    merge: "Merge", mergeWith: "Merge with …", mergePick: "Who is the same person as {who}?", mergeNote: "Contacts of the same account are merged, those of different accounts are synchronized. You see everything before anything changes.", pickLike: "Similar", pickAll: "All contacts", chosen: "Chosen by you", findTidy: "Search in Tidy up", tidy: "Tidy up", dup1: "1 possible duplicate", dups: "{n} possible duplicates", ph1: "1 photo suggestion",
    sure: "Very likely the same person", likely: "Maybe the same person", name: "Same name", similar_name: "Similar name", phone: "Same phone number", rEmail: "Same email", rBirthday: "Same birthday",
    different: "Different people", check: "Compare", whichName: "Which name?", whichPhoto: "Which photo?", result: "Result", mergeNow: "Merge {n} contacts", mergeHint: "Nothing gets lost: all numbers, addresses and notes move to one contact. You can undo this later.",
    undoTitle: "Undo", undo: "Undo", undoMerge: "Merged", undoDelete: "Deleted", nothing: "Nothing to tidy up. No duplicates found.",
    askDelete: "Delete {who} from Google Contacts?", askDeleteHint: "The contact disappears from all devices of this account. You can undo it under “Tidy up”.", years: "turns {n}", age: "{n} years old",
    sync: "Sync now", synced: "Up to date", syncFail: "Google could not be reached for {who}. The next try is in 5 minutes.", saved: "Saved", merged: "Merged", deleted: "Deleted", undone: "Undone", readOnly: "Only {who} or an administrator can change this contact.",
    changed_meanwhile: "The contact was changed somewhere else in the meantime. Please check it again.", google_error: "Google did not accept the change: {m}", failed: "That didn't work: {m}", badPhoto: "This picture could not be read.", badDate: "Please check the birthday.", empty: "Please enter a name, a phone number or an email address.", discard: "Discard your changes?", yes: "Discard",
  },
  de: {
    search: "Kontakte suchen", all: "Alle", noPhoto: "Ohne Foto", ibans: "IBAN", addIban: "IBAN hinzufügen", ibanCopied: "IBAN kopiert", ibanBad: "Bitte prüfe diese IBAN: {m}", paypal: "PayPal", ppCopied: "{m} kopiert. Füge sie in PayPal als Empfänger ein.", ppType: "Gib in PayPal {m} als Empfänger ein.", alreadySame: "Hier gibt es nichts mehr zu synchronisieren.", notYours: "Das Konto von {who} darfst du nicht ändern, deshalb lässt sich nichts dorthin übernehmen. Ein Administrator kann es in den Optionen des Kontos erlauben.", pName: "Name", isDifferent: "verschieden", both: "Beide so lassen", differs: "Was gilt für beide?", undoSync: "Synchronisiert", acTitle: "Konten abgleichen", acHint: "Diese Personen stehen in beiden Konten, aber nicht mit denselben Angaben. Sobald beide gleich sind, werden sie in der Liste zu einem Eintrag. Beziehungen zählen mit, wenn beide Personen in beiden Konten stehen. Notizen und Labels bleiben privat.", acCheck: "Synchronisieren", keep: "So lassen", lacks: "Fehlt bei {who}", copyN: "{n} Angaben synchronisieren", applyN: "{n} Änderungen übernehmen", apply1: "1 Änderung übernehmen", dropIt: "Entfernen", redoIt: "Neu festlegen", goneAt: "Wird bei {who} entfernt", newBoth: "Neu für beide", newVal: "Etwas anderes für beide", dropBoth: "Bei beiden entfernen", syncHint: "Hake an, was beide haben sollen. Mit dem Stift legst du es für beide neu fest, mit dem Papierkorb entfernst du es. Alles lässt sich unter „Aufräumen“ rückgängig machen.", noValue: "Bitte fülle den neuen Eintrag aus.", copy1: "1 Angabe synchronisieren", photoShort: "Foto", newPhoto: "Neueres Foto für {who}", newPhotoOf: "Neueres Foto von {who}", outdated: "Neu für {who}", replaces: "Ersetzt das bisherige", none: "Keine Kontakte gefunden", loading: "Kontakte werden geladen …", compares: "Kontakte werden verglichen …", notWith: "Fehlt in den Kontakten von {who}", takeC: "Übernehmen", taken: "In die Kontakte von {who} übernommen", twice: "{who} hat schon einen Kontakt namens {name}. Trotzdem noch einen anlegen?", takenNote: "Notizen und Labels werden nicht mitkopiert.", noPic: "Übernommen, aber ohne das Foto.",
    noAccount: "Es ist noch kein Google-Konto verbunden. Füge eins unter Einstellungen > Geräte & Dienste hinzu.",
    lost: "Die Kontakte konnten nicht geladen werden.", retry: "Erneut versuchen",
    call: "Anrufen", message: "Nachricht", email: "E-Mail", route: "Karte", edit: "Bearbeiten", remove: "Löschen", back: "Zurück", menu: "Menü", add: "Neuer Kontakt",
    save: "Speichern", cancel: "Abbrechen", given_name: "Vorname", family_name: "Nachname", nickname: "Spitzname", adrFind: "Straße, Hausnummer und Ort", adrOnline: "Suche online …", adrOff: "Die Online-Suche ist gerade nicht erreichbar.", adrSrc: "Von OpenStreetMap", moveTitle: "Auch hier ändern?", moveNote: "Neue Adresse: {a}", moveSame: "Hat die bisherige Adresse, sie wird ersetzt", moveNone: "Hat noch keine Adresse", moveOther: "Hat eine andere, sie bleibt erhalten: {a}", moveDo: "Für Ausgewählte übernehmen", normTitle: "Adressen vereinheitlichen", normN: "{n} Adressen lassen sich einheitlich schreiben.", norm1: "1 Adresse lässt sich einheitlich schreiben.", normOpen: "Ansehen", normHint: "Einheitlich geschrieben, mit Postleitzahl und Ort, wenn ein anderer Kontakt sie kennt. Es ändert sich nichts ohne deine Bestätigung, und du kannst später alles rückgängig machen.", normAll: "Alle auswählen", normApply: "Übernehmen", normLeave: "Ausgewählte nicht mehr vorschlagen", normWeb: "Fehlende Postleitzahlen und Orte online suchen ({n})", normWebNone: "Online wurde nichts Eindeutiges gefunden.", openTitle: "Postleitzahl oder Ort fehlt", openHint: "Mit dem Stift öffnest du den Kontakt. Sobald du in der Adresse tippst, bekommst du Vorschläge zur Auswahl.", openLeave: "Nicht mehr vorschlagen", normWebDone: "{n} ergänzt", normRun: "{i} von {n} …", normDone: "{n} Kontakte geändert", normSkip: "{n} Kontakte geändert, {m} übersprungen, weil sie inzwischen geändert wurden", normEmpty: "Alle Adressen sind einheitlich.", telTitle: "Telefonnummern vereinheitlichen", telN: "{n} Telefonnummern lassen sich einheitlich schreiben.", tel1: "1 Telefonnummer lässt sich einheitlich schreiben.", telHint: "Mit Ländervorwahl, damit sie auch im Ausland funktionieren, und mit gleichen Abständen. Es ändert sich nichts ohne deine Bestätigung, und du kannst später alles rückgängig machen.", telEmpty: "Alle Telefonnummern sind einheitlich.", kinTitle: "Beziehungen aktualisieren", kinN: "{n} Beziehungen lassen sich aktualisieren.", kin1: "1 Beziehung lässt sich aktualisieren.", kinHint: "Fehlt eine Beziehung bei der anderen Person, wird sie dort ergänzt. Aus Mutter, Vater, Bruder und Schwester werden Elternteil und Geschwister. Es ändert sich nichts ohne deine Bestätigung, und du kannst später alles rückgängig machen.", kinEmpty: "Alle Beziehungen sind aktuell.", kinAlso: "Außerdem bekannt. Tippe darauf, um es hier zu speichern:", twiceTel: "Steht doppelt da, eine bleibt", undoKin: "Beziehungen aktualisiert", kinFail: "Gespeichert, aber nicht bei {a} eingetragen.", undoTel: "Telefonnummern vereinheitlicht", undoAdr: "Adressen vereinheitlicht", more: "und {n} weitere", person1: "1 Kontakt", personN: "{n} Kontakte", aliases: "Spitznamen und Rufnamen", aliasHint: "Mehrere Namen? Trenne sie mit Kommas. Suche und Beziehungen finden alle davon.", company: "Firma", job_title: "Position",
    phones: "Telefon", emails: "E-Mail", addresses: "Adresse", birthday: "Geburtstag", note: "Notiz", labels: "Labels", account: "Konto", origin: "Gespeichert in den Google-Kontakten von {who}", day: "Tag", month: "Monat", year: "Jahr (optional)",
    addPhone: "Telefon hinzufügen", addEmail: "E-Mail hinzufügen", relations: "Beziehungen", addRelation: "Beziehung hinzufügen", spouse: "Ehepartner/in", partner: "Partner/in", domesticPartner: "Partner/in", child: "Kind", mother: "Mutter", father: "Vater", parent: "Elternteil", brother: "Bruder", sister: "Schwester", sibling: "Geschwister", relative: "Verwandt", friend: "Befreundet", colleague: "Kollege/Kollegin", manager: "Vorgesetzte/r", assistant: "Assistenz", employee: "Mitarbeiter/in", relFind: "Name, Adresse, Nummer", adrTitle: "Gleiche Adresse?", adrLone: "Fehlt noch bei {a}", adrShare: "Adresse weitergeben", adrGet: "Adresse von {who} übernehmen", shareTitle: "Wer wohnt noch hier?", shareWhich: "Welche Adresse?", shareNote: "Sie wird als „Privat“ eingetragen. Adressen, die jemand schon hat, bleiben erhalten.", adrTake: "Übernehmen", adrDiff: "{a} und {b} haben verschiedene Adressen. Welche gilt für beide?", adrMiss: "Bei {a} steht noch keine Adresse. Die von {b} übernehmen?", adrKeep: "Bisherige Adresse zusätzlich behalten", adrBoth: "Für beide übernehmen", adrOne: "Bei {a} eintragen", adrNo: "So lassen", relHint: "Wähle, was die Person für {who} ist. Die Gegenseite erscheint bei ihr von selbst.", links: "Profile und Links", addLink: "Profil oder Link hinzufügen", whatsapp: "WhatsApp", addAddress: "Adresse hinzufügen", street: "Straße und Hausnummer", extended: "Adresszusatz", postal_code: "PLZ", city: "Ort", country: "Land", notFound: "Auf der Karte nicht gefunden", noBirthday: "Geburtstag entfernen", noYear: "Geht auch ohne Jahr.", mobile: "Mobil", home: "Privat", work: "Arbeit", main: "Haupt", other: "Andere", profile: "Profil", homePage: "Webseite", blog: "Blog", noType: "Ohne Label",
    photo: "Foto ändern", pick: "Vom Handy oder aus Google Fotos", pickHint: "Unter Android bietet die Bildauswahl auch Google Fotos an. Dort kannst du nach Personen suchen.",
    take: "Foto übernehmen", from: "Foto von {who}", removePhoto: "Foto entfernen", crop: "Verschieben und zoomen", zoom: "Zoom",
    merge: "Zusammenführen", mergeWith: "Zusammenführen mit …", mergePick: "Wer ist dieselbe Person wie {who}?", mergeNote: "Kontakte aus demselben Konto werden zusammengeführt, aus verschiedenen Konten synchronisiert. Du siehst alles, bevor sich etwas ändert.", pickLike: "Ähnlich", pickAll: "Alle Kontakte", chosen: "Von dir ausgewählt", findTidy: "In Aufräumen suchen", tidy: "Aufräumen", dup1: "1 mögliche Dublette", dups: "{n} mögliche Dubletten", ph1: "1 Fotovorschlag",
    sure: "Sehr wahrscheinlich dieselbe Person", likely: "Vielleicht dieselbe Person", name: "Gleicher Name", similar_name: "Ähnlicher Name", phone: "Gleiche Telefonnummer", rEmail: "Gleiche E-Mail", rBirthday: "Gleicher Geburtstag",
    different: "Verschiedene Personen", check: "Vergleichen", whichName: "Welcher Name?", whichPhoto: "Welches Foto?", result: "Ergebnis", mergeNow: "{n} Kontakte zusammenführen", mergeHint: "Es geht nichts verloren: Alle Nummern, Adressen und Notizen wandern in einen Kontakt. Du kannst es später rückgängig machen.",
    undoTitle: "Rückgängig machen", undo: "Rückgängig", undoMerge: "Zusammengeführt", undoDelete: "Gelöscht", nothing: "Nichts aufzuräumen. Keine Dubletten gefunden.",
    askDelete: "{who} aus Google Kontakte löschen?", askDeleteHint: "Der Kontakt verschwindet von allen Geräten dieses Kontos. Unter „Aufräumen“ kannst du das rückgängig machen.", years: "wird {n}", age: "{n} Jahre alt",
    sync: "Jetzt synchronisieren", synced: "Alles auf dem neuesten Stand", syncFail: "Google war für {who} nicht erreichbar. Der nächste Versuch läuft in 5 Minuten.", saved: "Gespeichert", merged: "Zusammengeführt", deleted: "Gelöscht", undone: "Rückgängig gemacht", readOnly: "Diesen Kontakt können nur {who} oder ein Administrator ändern.",
    changed_meanwhile: "Der Kontakt wurde inzwischen woanders geändert. Bitte prüfe ihn noch einmal.", google_error: "Google hat die Änderung nicht angenommen: {m}", failed: "Das hat nicht geklappt: {m}", badPhoto: "Dieses Bild konnte nicht gelesen werden.", badDate: "Bitte prüfe den Geburtstag.", empty: "Bitte gib einen Namen, eine Telefonnummer oder eine E-Mail-Adresse ein.", discard: "Änderungen verwerfen?", yes: "Verwerfen",
  },
};
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);
const fold = (s) => s.toLowerCase().normalize("NFKD").replace(/\p{M}/gu, "").replace(/ß/g, "ss").replace(/([aou])e/g, "$1");
// The words of a name in any order, so that "Doe, Jane" is "Jane Doe"
const nameKey = (s) => fold(s).split(/[^\p{L}\d]+/u).filter(Boolean).sort().join(" ");
const digits = (s) => s.replace(/\D/g, "").replace(/^0+/, "");
const icon = (n) => `<ha-icon icon="mdi:${n}"></ha-icon>`;
const TYPES = { phones: ["mobile", "home", "work", "main", "other"], emails: ["home", "work", "PayPal", "other"], addresses: ["home", "work", "other"], links: ["profile", "homePage", "blog", "work", "other"], relations: ["spouse", "partner", "child", "parent", "sibling", "relative", "friend", "colleague", "manager", "assistant"] };
// What a contact is to someone who says "this is my …"
const INVERSE = { spouse: "spouse", partner: "partner", domesticPartner: "partner", child: "parent", mother: "child", father: "child", parent: "child", brother: "sibling", sister: "sibling", sibling: "sibling", relative: "relative", friend: "friend", colleague: "colleague", manager: "employee", assistant: "manager" };
// People who often live together
const FAMILY = ["spouse", "partner", "domesticPartner", "child", "mother", "father", "parent", "brother", "sister", "sibling", "relative"];
// What the texts of each list for tidying up start with
const PRE = { phones: "tel", addresses: "norm", relations: "kin" };
const PARENTS = ["mother", "father", "parent"];
// The order in which relationships are listed, everywhere: partner, children, parents, brothers and sisters, everyone else
const KIN = [["spouse", "partner", "domesticPartner"], ["child"], PARENTS, ["brother", "sister", "sibling"], ["relative"]];
// Calling codes, to turn a national number into the international one that WhatsApp needs
const CODES = { DE: 49, AT: 43, CH: 41, LI: 423, LU: 352, NL: 31, BE: 32, FR: 33, IT: 39, ES: 34, PT: 351, GB: 44, IE: 353, DK: 45, SE: 46, NO: 47, FI: 358, PL: 48, CZ: 420, US: 1, CA: 1, AU: 61, NZ: 64 };
const compact = (v) => v.replace(/[\s-]/g, "").toUpperCase(), grouped = (v) => compact(v).replace(/(.{4})(?=.)/g, "$1 ");
// The two check digits catch almost every typing error.
const isIban = (v) => /^[A-Z]{2}\d{2}[A-Z0-9]{11,30}$/.test(v) && (!v.startsWith("DE") || v.length === 22) && [...(v.slice(4) + v.slice(0, 4))].reduce((r, x) => (r * (x > "9" ? 100 : 10) + parseInt(x, 36)) % 97, 0) === 1;
const VERSION = new URL(import.meta.url).searchParams.get("v");
const PAYPAL = "https://www.paypal.com/myaccount/transfer/homepage", isPayPal = (e) => (e.type || "").trim().toLowerCase() === "paypal";
const NETS = [["instagram.com", "Instagram", "instagram"], ["linkedin.com", "LinkedIn", "linkedin"], ["facebook.com", "Facebook", "facebook"], ["xing.com", "Xing", "account-tie-outline"], ["youtube.com", "YouTube", "youtube"], ["github.com", "GitHub", "github"], ["tiktok.com", "TikTok", "music-note"], ["t.me", "Telegram", "send"], ["x.com", "X", "twitter"], ["twitter.com", "X", "twitter"], ["snapchat.com", "Snapchat", "snapchat"], ["paypal.me", "PayPal", "wallet-outline"]];
const keyOf = (c) => c.source.entry_id + "/" + c.id;

const CSS = `
/* Home Assistant pads the page by these insets, so take them off or the page slides under the status bar */
:host{display:block;height:calc(100dvh - var(--safe-area-inset-top,0px) - var(--safe-area-inset-bottom,0px));overflow:hidden;background:var(--primary-background-color);color:var(--primary-text-color);font-family:var(--ha-font-family-body,Roboto,system-ui,sans-serif);font-size:15px;line-height:21px;-webkit-tap-highlight-color:transparent;
  --line:color-mix(in srgb,var(--primary-text-color) 13%,transparent);--soft:color-mix(in srgb,var(--primary-text-color) 7%,transparent);--mute:var(--secondary-text-color);--acc:var(--primary-color)}
*{box-sizing:border-box}button,input,select,textarea{font:inherit;color:inherit}button{border:0;background:none;padding:0;cursor:pointer}[hidden]{display:none!important}
:focus-visible{outline:2px solid var(--acc);outline-offset:2px}
.app{display:grid;grid-template-rows:minmax(0,1fr);grid-template-columns:100%;height:100%;overflow:hidden;position:relative}.wide .app{grid-template-columns:minmax(300px,38%) 1fr}
.list,.pane{overflow-y:auto;height:100%;min-width:0;overscroll-behavior:contain}.wide .list{border-right:1px solid var(--line)}
.app:not(.wide *) .pane{position:absolute;inset:0;background:var(--primary-background-color);z-index:3}
.top{position:sticky;top:0;z-index:2;background:var(--primary-background-color);padding:10px 12px 8px}.bar{display:flex;gap:8px;align-items:center}
.ib{flex:none;width:44px;height:44px;border-radius:22px;display:grid;place-items:center;color:var(--primary-text-color);--mdc-icon-size:22px}.ib:hover{background:var(--soft)}.ib.on{background:var(--soft)}
.find{flex:1;min-width:0;height:44px;border-radius:22px;border:1px solid var(--line);background:var(--card-background-color);padding:0 18px;outline-offset:0}
.chips{display:flex;gap:8px;overflow-x:auto;scrollbar-width:none;padding:10px 0 2px}.chip{flex:none;display:flex;align-items:center;gap:7px;height:34px;padding:0 14px;border-radius:17px;border:1px solid var(--line);font-size:13px;font-weight:500;white-space:nowrap;--mdc-icon-size:17px}.chip.on{background:color-mix(in srgb,var(--acc) 26%,transparent);border-color:transparent}.chip .av{margin-left:-8px}
.sec{padding:14px 18px 4px;font-size:13px;font-weight:600;color:var(--mute)}
.row{display:flex;align-items:center;gap:13px;width:100%;min-height:60px;padding:7px 16px;text-align:left;content-visibility:auto;contain-intrinsic-size:auto 60px}.row:hover,.row.on{background:var(--soft)}.row .t{flex:1;min-width:0}.row b,.row small{display:block;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.row b{font-weight:500}.row small{font-size:13px;line-height:18px;color:var(--mute)}
.av{flex:none;position:relative;width:var(--s,42px);height:var(--s,42px);border-radius:50%;overflow:hidden;display:grid;place-items:center;background:color-mix(in srgb,var(--h,var(--acc)) 30%,var(--card-background-color));font-weight:600;font-size:calc(var(--s,42px)*.38);line-height:1}.av img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.src{display:flex}.src .av{--s:20px}.src .av+.av{margin-left:-7px}
.pane .in{max-width:620px;margin:0 auto;padding:0 18px 48px}.head{display:flex;flex-direction:column;align-items:center;text-align:center;gap:4px;padding:6px 0 18px}.head h1{margin:12px 0 0;font-size:25px;line-height:31px;font-weight:600;overflow-wrap:anywhere}.head p{margin:0;color:var(--mute);overflow-wrap:anywhere}
.ph{position:relative;border-radius:50%}.ph .cam{position:absolute;right:-2px;bottom:-2px;width:40px;height:40px;border-radius:20px;display:grid;place-items:center;background:var(--acc);color:var(--text-primary-color,#fff);--mdc-icon-size:20px}
.acts{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:8px;margin-bottom:18px}.act{min-width:0;overflow-wrap:anywhere;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:5px;min-height:66px;border-radius:16px;background:var(--soft);color:inherit;text-decoration:none;font-size:12px;line-height:16px;font-weight:500;--mdc-icon-size:22px;text-align:center}.act.off{opacity:.35;pointer-events:none}
.det+.det{border-top:1px solid var(--line)}.det .li{padding-right:6px}.det .ib+.ib{margin-left:-10px}.redo+.li{border-top:1px solid var(--line)}.det.gone .t>.x{text-decoration:line-through;opacity:.6}.redo{padding:2px 16px 12px}.redo [data-a=dropVal]{display:none}.redo .val,.redo .three{margin-bottom:0}.redo .val:not(.one){grid-template-columns:minmax(0,1fr) 130px}.redo .adr{border:0;padding:0;margin:0}
.duo{display:flex;align-items:center;gap:4px}.duo .row{flex:1;min-width:0}
.acts.six{grid-template-columns:repeat(3,minmax(0,1fr))}
.box{border:1px solid var(--line);border-radius:16px;background:var(--card-background-color);margin-bottom:14px;overflow:hidden}.li{display:flex;align-items:center;gap:14px;min-height:54px;padding:9px 16px;color:inherit;text-decoration:none;width:100%;text-align:left;--mdc-icon-size:21px}.li+.li{border-top:1px solid var(--line)}.in .li>input,.dlg .li>input{flex:none;width:21px;height:21px;min-height:0;margin:0;accent-color:var(--acc)}label.li{cursor:pointer}.li>ha-icon{flex:none;color:var(--mute)}.li .t{flex:1;min-width:0;overflow-wrap:anywhere;white-space:pre-line}.li small{display:block;font-size:13px;line-height:17px;color:var(--mute)}
.btn{min-height:44px;padding:0 20px;border-radius:22px;background:var(--soft);font-weight:500;display:inline-flex;align-items:center;justify-content:center;gap:8px;--mdc-icon-size:19px}.btn.p{background:var(--acc);color:var(--text-primary-color,#fff)}.btn.d{color:var(--error-color)}.btn[disabled]{opacity:.45;cursor:default}.btns{display:flex;flex-wrap:wrap;gap:10px;margin-top:14px}.btns.e{justify-content:flex-end}
.f{display:block;margin-bottom:12px}.f>span,.lab{display:block;font-size:13px;color:var(--mute);margin:0 0 5px 4px}.in input,.in select,.in textarea,.dlg select{width:100%;min-height:46px;border-radius:12px;border:1px solid var(--line);background:var(--card-background-color);padding:0 13px}.in textarea{padding:11px 13px;min-height:90px;resize:vertical}.two{display:grid;grid-template-columns:1fr 1fr;gap:10px}.three{display:grid;grid-template-columns:1fr 1.5fr 1.4fr;gap:10px}.val.one.one{grid-template-columns:minmax(0,1fr) 44px}.val{display:grid;grid-template-columns:minmax(0,1fr) 112px 44px;gap:6px;margin-bottom:8px}.more{color:var(--primary-text-color);min-height:40px;padding:0 6px;display:flex;align-items:center;gap:7px;font-weight:500;margin-bottom:8px;--mdc-icon-size:19px}
.val[data-v=relations]{grid-template-columns:minmax(0,1fr) 140px 44px}.hints{grid-column:1/-1;border:1px solid var(--line);border-radius:14px;background:var(--card-background-color);overflow:hidden;min-width:0}.hints:empty{display:none}.hint{display:flex;align-items:center;gap:12px;width:100%;min-height:54px;padding:8px 12px;text-align:left}.hint+.hint{border-top:1px solid var(--line)}.hint:hover,.hint:focus-visible{background:var(--soft)}.hint .t{flex:1;min-width:0}.hint b,.hint small{display:block;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.hint b{font-weight:500}.hint small{font-size:12.5px;line-height:17px;color:var(--mute)}
.pickadr{border:1px solid var(--line);border-radius:14px;margin-bottom:8px}.pickadr:has(:checked){border-color:var(--acc);background:color-mix(in srgb,var(--acc) 14%,transparent)}.dlg .li.keepadr{border:0;padding:4px 16px}
.origin{display:flex;align-items:center;justify-content:center;gap:11px;margin:30px 0 0;padding-top:20px;border-top:1px solid var(--line);font-size:13px;line-height:18px;color:var(--mute);overflow-wrap:anywhere}.origin .src .av{--s:26px}
.row .wrap{white-space:normal}
.co .hints,.st .hints{margin-top:8px}.town .hints{margin:0 0 10px}.st .hint,.town .hint{--mdc-icon-size:20px}.hints .src2{display:flex;align-items:center;gap:10px;margin:6px 4px 10px;font-size:13px;color:var(--mute)}.li.open{padding-right:6px}.li.open .ib+.ib{margin-left:-10px}.norm s{color:var(--mute);overflow-wrap:anywhere}.norm .t b{white-space:normal;overflow-wrap:anywhere;margin-top:3px}
.co .hint{--mdc-icon-size:20px}
.twins{display:flex;gap:8px;margin-top:12px}
.adr{border:1px solid var(--line);border-radius:16px;padding:14px 14px 4px;margin-bottom:10px}.adr .f{margin-bottom:10px}.plz{display:grid;grid-template-columns:112px minmax(0,1fr);gap:10px}.plz.r{grid-template-columns:minmax(0,1fr) 130px}.warn{display:flex;align-items:center;gap:8px;margin:0 0 12px;font-size:13px;line-height:18px;color:var(--warning-color,#e0a458);--mdc-icon-size:18px}.age{min-height:20px;margin:-6px 0 6px 4px;font-size:13px;color:var(--mute)}
.card{border:1px solid var(--line);border-radius:18px;background:var(--card-background-color);padding:14px 16px 16px;margin-bottom:14px}.card .row{padding:6px 0;min-height:52px}.card .row:hover{background:none}.why{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 6px}.why span{font-size:12.5px;line-height:18px;padding:3px 10px;border-radius:12px;background:var(--soft)}.why span:first-child{background:color-mix(in srgb,var(--acc) 26%,transparent)}
.opt{display:flex;gap:10px;flex-wrap:wrap;margin-bottom:16px}.opt button{min-height:44px;border:1.5px solid var(--line);border-radius:14px;padding:6px 14px;text-align:left}.opt button.on{border-color:var(--acc);background:color-mix(in srgb,var(--acc) 18%,transparent)}.opt.pics button{padding:4px;border-radius:50%}
.note{color:var(--mute);font-size:13.5px;line-height:19px;margin:0 0 14px}.mid{padding:70px 24px;text-align:center;color:var(--mute)}h2{font-size:17px;line-height:23px;margin:20px 0 10px;font-weight:600}
.veil{position:absolute;inset:0;z-index:9;background:#000a;display:grid;place-items:center;padding:16px}.dlg{width:min(420px,100%);max-height:100%;overflow:auto;border-radius:22px;background:var(--card-background-color);border:1px solid var(--line);padding:20px}.dlg h2{margin:0 0 8px}.dlg .btn.w{width:100%;margin-top:9px}
.crop{position:relative;width:100%;aspect-ratio:1;border-radius:18px;overflow:hidden;background:#000;touch-action:none;cursor:grab}.crop canvas{width:100%;height:100%;display:block}.crop::after{content:"";position:absolute;inset:0;border-radius:50%;box-shadow:0 0 0 999px #0009;pointer-events:none}.dlg label.li+label.li{border-top:1px solid var(--line)}.dlg label.keepadr.li{border:0}.dlg input[type=range]{width:100%;margin:16px 0 4px;accent-color:var(--acc)}
.toast{position:absolute;left:50%;bottom:22px;transform:translateX(-50%);z-index:12;max-width:calc(100% - 32px);padding:11px 18px;border-radius:14px;background:var(--primary-text-color);color:var(--primary-background-color);font-weight:500;width:max-content}
.busy{cursor:progress}.busy .btn,.busy .act{pointer-events:none}
.turn{opacity:.6}
.prog{position:absolute;top:0;left:0;right:0;height:3px;z-index:13;overflow:hidden;pointer-events:none;opacity:0;transition:opacity .2s;background:color-mix(in srgb,var(--acc) 25%,transparent)}.wait .prog{opacity:1;transition-delay:.15s}.prog::after{content:"";position:absolute;inset:0;background:var(--acc);transform:translateX(-30%)}
.spin{display:inline-block;flex:none;width:18px;height:18px;border-radius:50%;border:2.5px solid color-mix(in srgb,currentColor 30%,transparent);border-top-color:currentColor;box-sizing:border-box}
.load{display:flex;align-items:center;justify-content:center;gap:12px}
[aria-busy=true]:is(.btn,.chip,.act,.hint,.opt button,.cam){position:relative}[aria-busy=true]:is(.btn,.chip,.act,.cam)>*{visibility:hidden}[aria-busy=true]:is(.btn,.chip,.act,.cam){-webkit-text-fill-color:transparent}[aria-busy=true]:is(.btn,.chip,.act,.cam)::after{content:"";position:absolute;left:calc(50% - 10px);top:calc(50% - 10px);width:20px;height:20px;box-sizing:border-box;border-radius:50%;border:2.5px solid color-mix(in srgb,currentColor 30%,transparent);border-top-color:currentColor}
.sk{pointer-events:none}.sk i{display:block;border-radius:7px;background:var(--soft)}.sk .av{background:var(--soft)}.sk b i{height:14px;width:var(--w,50%);margin-bottom:8px}.sk small i{height:11px;width:32%}
@media (prefers-reduced-motion:no-preference){.wait .prog::after{animation:prog 1.1s ease-in-out infinite}@keyframes prog{from{transform:translateX(-100%)}to{transform:translateX(100%)}}.spin,[aria-busy=true]:is(.btn,.chip,.act,.cam)::after{animation:spin .8s linear infinite}@keyframes spin{to{transform:rotate(360deg)}}.sk{animation:sk 1.2s ease-in-out infinite alternate}@keyframes sk{to{opacity:.45}}.turn ha-icon{animation:turn 1s linear infinite}@keyframes turn{to{transform:rotate(-360deg)}}.pane>.in{animation:in .16s ease-out}@keyframes in{from{opacity:0;transform:translateY(6px)}}}
`;

class ContactsPanel extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this.view = { n: "none" }; // none, contact, edit, tidy, merge
    this.contacts = []; this.accounts = []; this.sug = { duplicates: [], photos: [], accounts: [], undo: [] }; this.twins = new Map();
    this.q = ""; this.filter = ""; this.state = "loading";
  }
  set hass(h) {
    const first = !this._h; this._h = h;
    if (first) { this.t = TEXT[(h.language || "en").slice(0, 2)] || TEXT.en; if (this.isConnected) this._start(); }
  }
  set narrow(v) { this._narrow = v; }
  set panel(v) {}
  connectedCallback() { if (this._h) this._start(); }
  disconnectedCallback() {
    this._ro?.disconnect(); removeEventListener("popstate", this._pop);
    this._unsub?.then((u) => u()).catch(() => {}); this._unsub = null;
  }
  tx(k, v = {}) { return (this.t[k] ?? k).replace(/\{(\w+)\}/g, (m, n) => v[n] ?? m); }

  _start() {
    this._colors();
    const r = this.shadowRoot;
    if (!this.$app) {
      r.innerHTML = `<style>${CSS}</style><div class="root" style="height:100%"><div class="app"><div class="list"><div class="top"><div class="bar"><button class="ib" data-a="menu" aria-label="${this.tx("menu")}">${icon("menu")}</button><input class="find" type="search" enterkeyhint="search" autocomplete="off" placeholder="${this.tx("search")}" aria-label="${this.tx("search")}"><button class="ib" data-a="refresh" aria-label="${this.tx("sync")}">${icon("sync")}</button><button class="ib" data-a="add" aria-label="${this.tx("add")}">${icon("account-plus-outline")}</button></div><div class="chips"></div></div><div class="rows"></div></div><div class="pane" hidden></div><div class="over" hidden></div><div class="prog" role="progressbar"></div><div class="toast" role="status" hidden></div></div></div>`;
      const q = (s) => r.querySelector(s);
      this.$root = q(".root"); this.$app = q(".app"); this.$rows = q(".rows"); this.$chips = q(".chips"); this.$pane = q(".pane"); this.$over = q(".over"); this.$toast = q(".toast");
      q(".find").oninput = (e) => { this.q = e.target.value; this._list(); };
      this.$app.addEventListener("click", (e) => {
        const b = e.target.closest("[data-a]");
        if (b && !b.disabled) { e.stopPropagation(); this._act(b.dataset.a, b.dataset, b); }
      });
      // Photos that no longer exist fall back to the initials behind them.
      this.$app.addEventListener("error", (e) => { if (e.target.tagName === "IMG") e.target.remove(); }, true);
      this.$app.addEventListener("keydown", (e) => { if (e.key === "Escape" && !this.$over.hidden) this._dialog(); });
    }
    this._ro = new ResizeObserver(() => { const w = this.clientWidth >= 760; if (w !== this.wide) { this.wide = w; this.$root.classList.toggle("wide", w); this._show(); } });
    this._ro.observe(this);
    this._pop = () => { if (this._deep) { this._deep = false; this._close(true); } };
    addEventListener("popstate", this._pop);
    this._subscribe(); this._list();
  }
  // Colours from a scheme that dashboards keep in this browser. Without a dashboard open, nothing else applies them here.
  _colors() {
    if (getComputedStyle(document.documentElement).getPropertyValue("--fs-text")) return;
    let c; try { c = JSON.parse(localStorage.getItem("farbschema")); } catch (e) { return; }
    const to = { hintergrund: ["--primary-background-color", "--text-primary-color"], flaeche: ["--card-background-color"], text: ["--primary-text-color"], nebentext: ["--secondary-text-color"], akzent: ["--primary-color"], rot: ["--error-color"], orange: ["--warning-color"] };
    for (const [k, l] of Object.entries(to)) if (/^#[0-9a-f]{6}$/i.test(c?.[k])) for (const v of l) (this.parentElement || this).style.setProperty(v, c[k]);
  }
  _subscribe() {
    this.state = "loading";
    this._unsub = this._h.connection.subscribeMessage((m) => {
      this.state = "ok"; this.accounts = m.accounts; this._latest = m.version; if (this._renew()) return;
      this.contacts = m.contacts; for (const c of m.contacts) { c.find = null; c.links ||= []; c.relations ||= []; c.ibans ||= []; c.aliases ||= c.nickname ? [c.nickname] : []; }
      this._list(); if (this.view.n === "contact") this._show();
      clearTimeout(this._st); this._st = setTimeout(() => this._suggest(), 400);
    }, { type: D + "/subscribe" });
    this._unsub.catch(() => { this.state = "lost"; this._unsub = null; this._list(); });
  }
  // After an update, the open page is still the old one. Load the new one, once, and never while something is being edited.
  _renew() {
    if (!VERSION || !this._latest || this._latest === VERSION || this._dirty || this._busy || !this.$over?.hidden) return false;
    try { if (sessionStorage.getItem(D) === this._latest) return false; sessionStorage.setItem(D, this._latest); } catch (e) { return false; }
    location.reload(); return true;
  }
  // Show that something is going on for as long as it takes: a line at the top, and a circle on the button that started it.
  async _load(work, button) {
    this._loads = (this._loads || 0) + 1; this.$root.classList.add("wait"); button?.setAttribute("aria-busy", "true");
    try { return await work; } finally { if (!--this._loads) this.$root.classList.remove("wait"); button?.removeAttribute("aria-busy"); }
  }
  async _suggest() {
    try { this.sug = await this._load(this._h.callWS({ type: D + "/suggestions" })); this._sugOk = true; } catch (e) { return; }
    const before = JSON.stringify([...this.twins]); this.twins = new Map();
    for (const pair of this.sug.same || []) { const k = pair.map((x) => x.entry_id + "/" + x.contact_id); k.forEach((x) => this.twins.set(x, [...new Set([...(this.twins.get(x) || []), ...k.filter((y) => y !== x)])])); }
    // Only what is the same in both accounts is one entry in the list.
    const same = JSON.stringify([...(this.same || [])]); this.same = new Set((this.sug.identical || []).map((p) => p.map((x) => x.entry_id + "/" + x.contact_id).sort().join("|")));
    if (JSON.stringify([...this.twins]) !== before || JSON.stringify([...this.same]) !== same) this._list(); else this._chips(); if (this.view.n === "tidy" || this.view.n === "contact") this._show();
  }

  // ---- helpers
  // The same person's contacts in the other accounts
  others(c) { return (this.twins.get(keyOf(c)) || []).map((k) => this.get(k)).filter(Boolean); }
  joined(c) { return this.others(c).filter((o) => this.same?.has([keyOf(c), keyOf(o)].sort().join("|"))); }
  mine(c) { const a = this.account(c.source.entry_id), p = this._h.states[a.person]; return (p && p.attributes.user_id === this._h.user?.id ? 2 : 0) + (a.can_edit ? 1 : 0); }
  get(k) { return this.contacts.find((c) => keyOf(c) === k); }
  account(id) { return this.accounts.find((a) => a.entry_id === id) || {}; }
  who(id) { const a = this.account(id); return this._h.states[a.person]?.attributes.friendly_name || (a.account || "").split("@")[0]; }
  avatar(c, size) {
    const n = c.name || "?", big = size > 60 ? 400 : 100;
    const url = /^https:\/\//.test(c.photo || "") ? c.photo.replace(/=[^=/]*$/, "=s" + big) : "";
    const hue = [...n].reduce((a, x) => (a * 31 + x.codePointAt(0)) % 360, 7);
    const ini = (n.match(/\p{L}|\d/u) || ["?"])[0].toUpperCase();
    return `<span class="av" style="--h:hsl(${hue} 45% 60%)${size ? `;--s:${size}px` : ""}" aria-hidden="true">${esc(ini)}${url ? `<img loading="lazy" referrerpolicy="no-referrer" alt="" src="${esc(url)}">` : ""}</span>`;
  }
  face(id) {
    const p = this._h.states[this.account(id).person], u = p?.attributes.entity_picture, n = this.who(id);
    return `<span class="av" title="${esc(n)}">${esc((n[0] || "?").toUpperCase())}${u ? `<img alt="" src="${esc(u)}">` : ""}</span>`;
  }
  sub(c) { return [c.company, c.phones[0]?.value || c.emails[0]?.value].filter(Boolean).join(" · "); }
  date(b) {
    if (!b) return "";
    const [y, m, d] = b.startsWith("-") ? [0, +b.slice(2, 4), +b.slice(5)] : b.split("-").map(Number), now = new Date();
    const s = new Date(2000, m - 1, d).toLocaleDateString(this._h.language, { day: "numeric", month: "long" }) + (y ? " " + y : "");
    if (!y) return s;
    const next = m - 1 > now.getMonth() || (m - 1 === now.getMonth() && d >= now.getDate());
    return s + " · " + this.tx(next ? "years" : "age", { n: now.getFullYear() - y });
  }
  // Only http and https links are ever opened, whatever is saved in the contact.
  link(v) {
    let u; try { u = new URL(/^[a-z][a-z0-9+.-]*:/i.test(v) ? v : "https://" + v); } catch (e) { return null; }
    if (!/^https?:$/.test(u.protocol)) return null;
    const host = u.hostname.replace(/^www\./, ""), n = NETS.find(([d]) => host === d || host.endsWith("." + d));
    return { u: u.href, icon: n?.[2] || "link-variant", name: n?.[1] || "", show: host + u.pathname.replace(/\/$/, "") };
  }
  // A PayPal.Me link leads straight to the person. PayPal has no such link for an email address, so that one is copied for pasting.
  paypal(c) {
    for (const x of c.links) { const l = this.link(x.value), m = l && new URL(l.u), host = m?.hostname.replace(/^www\./, ""), me = host === "paypal.me" ? m.pathname.match(/^\/(\w+)/) : host === "paypal.com" ? m.pathname.match(/^\/paypalme\/(\w+)/i) : null; if (me) return { u: "https://www.paypal.com/paypalme/" + me[1] }; }
    const mail = c.emails.find((e) => isPayPal(e))?.value; return mail ? { u: PAYPAL, mail } : null;
  }
  async _copyText(m, done, typed) {
    let ok = false;
    try { await navigator.clipboard.writeText(m); ok = true; } catch (e) {
      // Without https, browsers only allow the old way.
      const t = document.createElement("textarea"); t.value = m; t.style.cssText = "position:fixed;opacity:0"; document.body.append(t); t.select(); try { ok = document.execCommand("copy"); } catch (e2) { /* shown for typing instead */ } t.remove();
    }
    this._say(this.tx(ok ? done : typed, { m }), 8000);
  }
  // The number in the form wa.me needs, or "" if the country is unknown
  wa(p) {
    const code = CODES[this.accounts[0]?.country], n = p.replace(/\(0\)/, "").replace(/[^\d+]/g, "");
    if (n.startsWith("+")) return n.slice(1); if (n.startsWith("00")) return n.slice(2);
    if (!code || n.length < 7) return ""; return n.startsWith("0") ? code + n.slice(code === 39 ? 0 : 1) : code === 1 && n.length === 10 ? "1" + n : "";
  }
  // Google stores relationships as plain names, so look for the contact with that name, in the same account first.
  // Every name someone goes by: the full name, the aliases, and the aliases with the family name
  names(c) { return (c.keys ||= new Set([c.name, ...c.aliases, ...c.aliases.map((a) => a + " " + c.family_name)].map(nameKey))); }
  // Without second first names, such as "John Doe" for John Paul Doe
  short(c) { const g = c.given_name.split(/\s+/); return g.length > 1 && c.family_name ? nameKey(g[0] + " " + c.family_name) : null; }
  named(name, entry) { const n = nameKey(name), exact = this.contacts.filter((c) => nameKey(c.name) === n), alias = exact.length ? exact : this.contacts.filter((c) => this.names(c).has(n)), l = alias.length ? alias : this.contacts.filter((c) => this.short(c) === n), own = l.filter((c) => c.source.entry_id === entry); return own.length === 1 ? own[0] : !own.length && l.length === 1 ? l[0] : null; }
  _byKin(l, type, name) {
    const cmp = new Intl.Collator(this._h.language).compare, at = (x) => { const n = KIN.findIndex((k) => k.includes(type(x))); return n < 0 ? KIN.length : n; };
    return [...l].sort((a, b) => at(a) - at(b) || cmp(name(a), name(b)));
  }
  // Everyone related to a contact: what is saved on it, what others say about it, and brothers and sisters through the same parents
  related(c) {
    const out = [], self = [c, ...this.others(c)], seen = new Set(self.map(keyOf));
    const add = (o, name, t, calc) => { const k = o ? keyOf(o) : "n:" + nameKey(name); if (seen.has(k)) return; seen.add(k); if (o) this.others(o).forEach((x) => seen.add(keyOf(x))); out.push({ o, name: o?.name || name, t, calc }); };
    for (const x of self) for (const r of x.relations) add(this.named(r.value, x.source.entry_id), r.value, r.type);
    const back = (x, f) => { const me = [x, ...this.others(x)], n = new Set([...this.names(x), this.short(x)]); for (const o of this.contacts) if (!me.includes(o)) for (const r of o.relations) if (n.has(nameKey(r.value)) && me.includes(this.named(r.value, o.source.entry_id))) f(o, r.type); };
    back(c, (o, t) => INVERSE[t] && add(o, "", INVERSE[t], true));
    for (const p of out.filter((r) => r.o && PARENTS.includes(r.t)).map((r) => r.o)) {
      for (const x of [p, ...this.others(p)]) for (const r of x.relations) if (r.type === "child") add(this.named(r.value, x.source.entry_id), r.value, "sibling", true);
      back(p, (o, t) => PARENTS.includes(t) && add(o, "", "sibling", true));
    }
    return this._byKin(out, (r) => r.t, (r) => r.name);
  }
  type(t) { return this.t[t] && [...Object.values(TYPES).flat(), ...Object.keys(INVERSE), "employee"].includes(t) ? this.t[t] : t; }

  // ---- list
  _chips() {
    const s = this.sug, n = s.duplicates.length + s.accounts.length + this._due().length, chip = (f, h) => `<button class="chip${this.filter === f ? " on" : ""}" data-a="filter" data-f="${esc(f)}" aria-pressed="${this.filter === f}">${h}</button>`;
    const labels = [...new Set(this.contacts.flatMap((c) => c.labels))].sort((a, b) => a.localeCompare(b));
    this.$chips.innerHTML = (n || s.undo.length ? `<button class="chip" data-a="tidy">${icon("auto-fix")}${this.tx("tidy")}${n ? " · " + n : ""}</button>` : "")
      + chip("", this.tx("all"))
      + (this.accounts.length > 1 ? this.accounts.map((a) => chip("a:" + a.entry_id, `<span class="src">${this.face(a.entry_id)}</span>${esc(this.who(a.entry_id))}`)).join("") : "")
      + labels.map((l) => chip("l:" + l, esc(l))).join("") + chip("p", this.tx("noPhoto"))
      + (this._sugOk ? this.accounts.filter((a) => a.can_edit && this.accounts.length > 1).map((a) => chip("m:" + a.entry_id, esc(this.tx("lacks", { who: this.who(a.entry_id) })))).join("") : "");
  }
  _hits() {
    const f = this.filter;
    return this.contacts.filter((c) => {
      if (f === "p" && c.photo) return false;
      if (f.startsWith("a:") && c.source.entry_id !== f.slice(2)) return false;
      if (f.startsWith("m:") && !this._without(c).some((a) => a.entry_id === f.slice(2))) return false;
      if (f.startsWith("l:") && !c.labels.includes(f.slice(2))) return false;
      return this._match(c, this.q);
    });
  }
  _match(c, q) {
    const words = fold(q).split(/\s+/).filter(Boolean), num = digits(q); if (!words.length) return true;
    c.find ||= fold([c.name, ...c.aliases, c.company, c.job_title, ...c.labels, ...c.emails.map((v) => v.value), ...c.addresses.map((v) => v.value)].join(" "));
    return words.every((w) => c.find.includes(w)) || (num.length > 2 && !/\p{L}/u.test(q) && c.phones.some((p) => digits(p.value).includes(num)));
  }
  _list() {
    if (!this.$rows) return; this._chips();
    const mid = (s, more = "") => { this.$rows.innerHTML = `<div class="mid">${s}${more}</div>`; };
    if (this.state === "loading") {
      this.$rows.innerHTML = `<div class="mid load" role="status" style="padding:22px 24px 14px"><span class="spin"></span>${this.tx("loading")}</div>` + [54, 38, 62, 45, 58, 35, 50, 42].map((w) => `<div class="row sk" aria-hidden="true"><span class="av"></span><span class="t"><b><i style="--w:${w}%"></i></b><small><i></i></small></span></div>`).join("");
      return;
    }
    if (this.state === "lost") return mid(this.tx("lost"), `<div class="btns" style="justify-content:center"><button class="btn" data-a="retry">${this.tx("retry")}</button></div>`);
    if (!this.accounts.length) return mid(this.tx("noAccount"));
    let hits = this._hits();
    if (!this.filter.startsWith("a:")) {
      // People in several accounts get one row: the contact from the user's own account, if it is there
      const seen = new Set(), all = new Set(hits.map(keyOf));
      hits = [...hits].sort((a, b) => this.mine(b) - this.mine(a)).filter((c) => { if (seen.has(keyOf(c))) return false; for (const o of this.joined(c)) if (all.has(keyOf(o))) seen.add(keyOf(o)); return true; });
    }
    if (!hits.length) return mid(this.tx("none"));
    const cmp = new Intl.Collator(this._h.language).compare;
    let last = "";
    this.$rows.innerHTML = hits.sort((a, b) => cmp(a.name, b.name)).map((c) => {
      const l = (fold(c.name)[0] || "#").toUpperCase(), g = /\p{L}/u.test(l) ? l : "#", h = g !== last ? `<div class="sec">${g}</div>` : ""; last = g;
      return h + this.row(c, "open", !this.filter.startsWith("a:"));
    }).join("");
  }
  row(c, a, both) {
    const k = keyOf(c), more = both ? this.joined(c) : []; if (!c.photo && more.some((o) => o.photo)) c = { ...c, photo: more.find((o) => o.photo).photo };
    return `<button class="row${this.view.k === k ? " on" : ""}" data-a="${a}" data-k="${esc(k)}">${this.avatar(c)}<span class="t"><b>${esc(c.name || "–")}</b><small>${esc(this.sub(c))}</small></span>${this.accounts.length > 1 ? `<span class="src">${[c, ...more].map((o) => this.face(o.source.entry_id)).join("")}</span>` : ""}</button>`;
  }

  // ---- pane
  _go(view) {
    if (this._renew()) return;
    this.view = view; this._show(); this.$pane.scrollTop = 0;
    this.$rows.querySelectorAll(".row.on").forEach((r) => r.classList.remove("on"));
    if (view.k) [...this.$rows.querySelectorAll(".row")].find((r) => r.dataset.k === view.k)?.classList.add("on");
    // The phone's back button closes the contact instead of leaving the page.
    if (!this.wide && !this._deep && view.n !== "none") { this._deep = true; history.pushState({ ...history.state, contact: 1 }, ""); }
  }
  _close(fromBack) {
    if (this._dirty && !fromBack) return this._ask(this.tx("discard"), "", this.tx("yes"), () => { this._dirty = false; this._close(); });
    this._dirty = false; const v = this.view;
    if (!fromBack && v.back) return ["sync", "norm"].includes(v.back.n) && v.n !== v.back.n ? this._return(v.back) : this._go(v.back);
    this._dialog(); this._tq = ""; this.view = { n: "none" }; this._show();
    this.$rows.querySelectorAll(".row.on").forEach((r) => r.classList.remove("on"));
    if (this._deep) { this._deep = false; history.back(); }
  }
  _show() {
    if (!this.$pane) return; const v = this.view;
    this.$pane.hidden = v.n === "none" && !this.wide;
    if (v.n === "none") { this.$pane.innerHTML = this.wide ? `<div class="mid">${icon("account-box-multiple-outline")}</div>` : ""; return; }
    this["_" + v.n + "View"](v);
  }
  _top(right = "", mid = "") { return `<div class="top bar"><button class="ib" data-a="close" aria-label="${this.tx("back")}">${icon("arrow-left")}</button>${mid || '<span style="flex:1"></span>'}${right}</div>`; }
  // Choose who is the same person: from any account, the most similar ones first
  _pickView(v) {
    const c = this.get(v.k); if (!c) return this._close();
    const own = new Set([c, ...this.joined(c)].map(keyOf)), words = (x) => fold([x.name, ...x.aliases].join(" ")).split(/[^\p{L}\p{N}]+/u).filter((w) => w.length > 2), mine = new Set(words(c)), cmp = new Intl.Collator(this._h.language).compare;
    const all = this.contacts.filter((x) => !own.has(keyOf(x))).sort((a, b) => cmp(a.name, b.name)), near = (x) => words(x).filter((w) => mine.has(w)).length, like = all.filter(near).sort((a, b) => near(b) - near(a)).slice(0, 8);
    this.$pane.innerHTML = this._top("", `<input class="find" type="search" enterkeyhint="search" autocomplete="off" placeholder="${this.tx("search")}" aria-label="${this.tx("search")}">`) + `<div class="in"><h2>${esc(this.tx("mergePick", { who: c.name }))}</h2><p class="note">${this.tx("mergeNote")}</p><div class="picks"></div></div>`;
    const f = this.$pane.querySelector(".find"), rows = (l) => l.map((x) => this.row(x, "picked")).join("");
    const fill = () => { const q = f.value.trim(), l = q ? all.filter((x) => this._match(x, q)) : []; this.$pane.querySelector(".picks").innerHTML = q ? rows(l) || `<p class="note">${this.tx("none")}</p>` : (like.length ? `<h2>${this.tx("pickLike")}</h2>${rows(like)}` : "") + `<h2>${this.tx("pickAll")}</h2>${rows(all)}`; };
    f.oninput = fill; fill(); if (this.wide) f.focus({ preventScroll: true });
  }
  // From now on the two are listed under "Tidy up". Open them there right away.
  async _link(a, b) {
    if (!a || !b) return this._close();
    const ids = [a.id, b.id], one = a.source.entry_id === b.source.entry_id;
    if (!(await this._ws("link", { entry_id: a.source.entry_id, ids }))) return;
    await this._suggest();
    if (one) { this._go({ n: "tidy" }); return this._compare(a.source.entry_id, ids, { n: "tidy" }); }
    const s = this.sug.accounts.find((g) => g.sides.every((x) => ids.includes(x.contact_id)));
    if (s) return this._go({ n: "sync", s, back: { n: "tidy" } });
    this._say(this.tx("alreadySame")); this._go({ n: "tidy" });
  }
  _contactView(v) {
    const c = this.get(v.k); if (!c) return this._close();
    const a = this.account(c.source.entry_id), ed = a.can_edit, tel = c.phones[0]?.value, mail = (c.emails.find((e) => !isPayPal(e)) || c.emails[0])?.value, pp = this.paypal(c), ort = c.addresses[0]?.value, wa = this.wa((c.phones.find((p) => p.type === "mobile") || c.phones[0])?.value || ""), rel = this.related(c), same = [c, ...this.others(c)].sort((x, y) => this.mine(y) - this.mine(x));
    const t = (p) => "tel:" + p.replace(/[^\d+*#]/g, ""), m = (p) => "sms:" + p.replace(/[^\d+*#]/g, ""), g = (p) => "https://www.google.com/maps/search/?api=1&query=" + encodeURIComponent(p);
    const act = (u, i, l) => `<a class="act${u ? "" : " off"}"${u ? ` href="${esc(u)}"${u.startsWith("https") ? ' target="_blank" rel="noopener noreferrer"' : ""}` : ' aria-disabled="true"'}>${icon(i)}${this.tx(l)}</a>`;
    const li = (u, i, x) => `<a class="li" href="${esc(u)}"${u.startsWith("https") ? ' target="_blank" rel="noopener noreferrer"' : ""}>${icon(i)}<span class="t">${esc(x.value)}${x.type ? `<small>${esc(this.type(x.type))}</small>` : ""}</span></a>`;
    const box = (h) => (h ? `<div class="box">${h}</div>` : ""), adr = this._passing(c, rel),
      hint = this.sug.photos.find((s) => s.entry_id === c.source.entry_id && s.contact_id === c.id);
    this.$pane.innerHTML = this._top(ed ? `<button class="ib" data-a="edit" aria-label="${this.tx("edit")}">${icon("pencil-outline")}</button><button class="ib" data-a="askDelete" aria-label="${this.tx("remove")}">${icon("trash-can-outline")}</button>` : "")
      + `<div class="in"><div class="head"><div class="ph">${this.avatar(c, 128)}${ed ? `<button class="cam" data-a="photo" aria-label="${this.tx("photo")}">${icon("camera-outline")}</button>` : ""}</div><h1>${esc(c.name)}</h1>${c.aliases.length ? `<p>${esc(c.aliases.map((a) => `„${a}“`).join(", "))}</p>` : ""}${c.company || c.job_title ? `<p>${esc([c.job_title, c.company].filter(Boolean).join(" · "))}</p>` : ""}${same.length > 1 ? `<div class="twins">${same.map((o) => `<button class="chip${o === c ? " on" : ""}" data-a="twin" data-k="${esc(keyOf(o))}" aria-pressed="${o === c}"><span class="src">${this.face(o.source.entry_id)}</span>${esc(this.who(o.source.entry_id))}</button>`).join("")}</div>` : ""}</div>
      <div class="acts${pp ? " six" : ""}">${act(tel && t(tel), "phone", "call")}${act(tel && m(tel), "message-text", "message")}${act(wa && "https://wa.me/" + wa, "whatsapp", "whatsapp")}${act(mail && "mailto:" + mail, "email", "email")}${act(ort && g(ort), "map-marker", "route")}${pp ? act(pp.u, "wallet-outline", "paypal").replace("<a ", pp.mail ? `<a data-a="paypal" data-m="${esc(pp.mail)}" ` : "<a ") : ""}</div>`
      + this._without(c).map((a) => `<div class="card"><div class="row" style="cursor:default"><span class="src" style="--s:42px">${this.face(a.entry_id)}</span><span class="t"><b class="wrap">${esc(this.tx("notWith", { who: this.who(a.entry_id) }))}</b><small class="wrap">${this.tx("takenNote")}</small></span><button class="btn p" data-a="adopt" data-e="${esc(a.entry_id)}">${this.tx("takeC")}</button></div></div>`).join("")
      + (hint ? `<div class="card"><div class="row" style="cursor:default">${this.avatar({ name: c.name, photo: hint.photo })}<span class="t"><b>${this.tx("ph1")}</b><small>${esc(this.tx("from", { who: this.who(hint.from_entry_id) }))}</small></span><button class="btn" data-a="takePhoto">${this.tx("take")}</button></div></div>` : "")
      + box(c.phones.map((p) => li(t(p.value), "phone-outline", p)).join("")) + box(c.emails.map((p) => (isPayPal(p) ? li(PAYPAL, "wallet-outline", p).replace("<a ", `<a data-a="paypal" data-m="${esc(p.value)}" `) : li("mailto:" + p.value, "email-outline", p))).join("")) + box(c.addresses.map((p) => li(g(p.value), p.not_found ? "map-marker-alert-outline" : "map-marker-outline", p.not_found ? { value: p.value, type: [this.type(p.type), this.tx("notFound")].filter(Boolean).join(" · ") } : p)).join(""))
      + (!adr ? "" : adr.lack.length ? `<div class="card"><div class="row" style="cursor:default">${icon("home-heart")}<span class="t"><b>${esc(adr.a.value)}</b><small class="wrap">${esc(this.tx("adrLone", { a: [...new Set(adr.lack.map((x) => x.name))].join(", ") }))}</small></span><button class="btn" data-a="share" data-k="${esc(keyOf(adr.from))}">${this.tx("adrTake")}</button></div></div>` : `<button class="more" data-a="share" data-k="${esc(keyOf(adr.from))}">${icon("home-heart")}${esc(adr.from === c ? this.tx("adrShare") : this.tx("adrGet", { who: adr.from.name }))}</button>`)
      + (rel.length ? box(rel.map((r) => `<${r.o ? `button data-a="openRel" data-k="${esc(keyOf(r.o))}"` : "div"} class="li">${this.avatar(r.o || { name: r.name })}<span class="t">${esc(r.name)}${r.t ? `<small>${esc(this.type(r.t))}</small>` : ""}</span>${r.o ? icon("chevron-right") : ""}</${r.o ? "button" : "div"}>`).join("")) : "")
      + box(c.links.map((x) => { const l = this.link(x.value); return l ? `<a class="li" href="${esc(l.u)}" target="_blank" rel="noopener noreferrer">${icon(l.icon)}<span class="t">${esc(l.name || l.show)}${l.name ? `<small>${esc(l.show)}</small>` : ""}</span></a>` : ""; }).join(""))
      + box(c.ibans.map((i) => `<button class="li" data-a="copyIban" data-m="${esc(i)}">${icon("bank-outline")}<span class="t">${esc(grouped(i))}<small>IBAN</small></span>${icon("content-copy")}</button>`).join(""))
      + box((c.birthday ? `<div class="li">${icon("cake-variant-outline")}<span class="t">${esc(this.date(c.birthday))}</span></div>` : "") + (c.note ? `<div class="li">${icon("note-text-outline")}<span class="t">${esc(c.note)}</span></div>` : "") + (c.labels.length ? `<div class="li">${icon("label-outline")}<span class="t">${esc(c.labels.join(", "))}</span></div>` : ""))
      + (ed ? `<button class="btn" data-a="mergeWith">${icon("call-merge")}${this.tx("mergeWith")}</button>` : `<p class="note">${esc(this.tx("readOnly", { who: this.who(c.source.entry_id) }))}</p>`)
      + `<p class="origin"><span class="src">${this.face(c.source.entry_id)}</span><span>${esc(this.tx("origin", { who: this.who(c.source.entry_id) }))}<br>${esc(c.source.account)}</span></p></div>`;
  }
  _addr(v = { type: "home" }) {
    const f = (n, more = "") => `<label class="f"><span>${this.tx(n)}</span><input data-p="${n}" value="${esc(v[n] || "")}" autocomplete="off" ${more}></label>`, known = ["", ...TYPES.addresses], all = known.includes(v.type || "") ? known : [...known, v.type];
    return `<div class="adr" data-v="addresses" data-o="${esc(v.value || "")}">${v.not_found ? `<p class="warn">${icon("map-marker-alert-outline")}${this.tx("notFound")}</p>` : ""}<div class="f st"><input data-p="street" value="${esc(v.street || "")}" autocomplete="off" aria-label="${this.tx("street")}" placeholder="${this.tx("adrFind")}"><div class="hints"></div></div>${f("extended")}<div class="town"><div class="plz">${f("postal_code", 'inputmode="numeric"')}${f("city")}</div><div class="hints"></div></div><div class="plz r">${f("country")}<label class="f"><span>${this.tx("labels")}</span><select data-p="type">${all.map((t) => `<option value="${esc(t)}"${t === (v.type || "") ? " selected" : ""}>${esc(t ? this.type(t) : this.tx("noType"))}</option>`).join("")}</select></label></div><button class="more" data-a="dropVal">${icon("trash-can-outline")}${this.tx("remove")}</button></div>`;
  }
  _val(k, v = { value: "", type: { phones: "mobile", links: "profile", relations: "spouse" }[k] || "home" }) {
    if (k === "ibans") return `<div class="val one" data-v="ibans"><input value="${esc(grouped(typeof v === "string" ? v : ""))}" aria-label="IBAN" placeholder="DE00 0000 0000 0000 0000 00" autocomplete="off" autocapitalize="characters" autocorrect="off" spellcheck="false"><button class="ib" data-a="dropVal" aria-label="${this.tx("remove")}">${icon("close")}</button></div>`;
    const known = ["", ...TYPES[k]], all = known.includes(v.type || "") ? known : [...known, v.type];
    return `<div class="val" data-v="${k}"><input value="${esc(v.value)}" aria-label="${this.tx(k)}" ${k === "phones" ? 'type="tel"' : k === "emails" ? 'type="email" autocapitalize="off"' : k === "links" ? 'type="url" autocapitalize="off" placeholder="instagram.com/…"' : `placeholder="${this.tx("relFind")}" autocomplete="off" autocorrect="off" spellcheck="false"`}><select aria-label="${this.tx("labels")}">${all.map((t) => `<option value="${esc(t)}"${t === (v.type || "") ? " selected" : ""}>${esc(t ? this.type(t) : this.tx("noType"))}</option>`).join("")}</select><button class="ib" data-a="dropVal" aria-label="${this.tx("remove")}">${icon("close")}</button>${k === "relations" ? '<div class="hints"></div>' : ""}</div>`;
  }
  _bdayFields(b) {
    const y = b && !b.startsWith("-") ? b.slice(0, 4) : "";
    return `<div class="three f"><select name="bd" aria-label="${this.tx("day")}"><option value="">${this.tx("day")}</option>${[...Array(31)].map((_, i) => `<option${b && +b.slice(-2) === i + 1 ? " selected" : ""}>${i + 1}</option>`).join("")}</select><select name="bm" aria-label="${this.tx("month")}"><option value="">${this.tx("month")}</option>${[...Array(12)].map((_, i) => `<option value="${i + 1}"${b && +b.slice(-5, -3) === i + 1 ? " selected" : ""}>${esc(new Date(2000, i, 1).toLocaleDateString(this._h.language, { month: "long" }))}</option>`).join("")}</select><input name="by" inputmode="numeric" maxlength="4" placeholder="${this.tx("year")}" aria-label="${this.tx("year")}" value="${y}"></div>`;
  }
  _editView(v) {
    if (v.done) return; v.done = true;
    const c = v.k ? this.get(v.k) : { phones: [{ value: "", type: "mobile" }], emails: [], addresses: [], links: [], relations: [], ibans: [], birthday: "" }, f = (k) => `<label class="f"><span>${this.tx(k)}</span><input name="${k}" value="${esc(c[k] || "")}" autocomplete="off"></label>`;
    v.c = structuredClone(c); c.relations = v.c.relations = this._byKin(c.relations, (x) => x.type, (x) => x.value); const b = c.birthday || "", can = this.accounts.filter((a) => a.can_edit);
    // What the page shows although it isn't saved on this contact, such as the other children of the same parents
    const known = !v.k ? [] : this.related(this.get(v.k)).filter((r) => r.o && r.t).map((r) => ({ t: r.t, o: [r.o, ...this.others(r.o)].find((o) => o.source.entry_id === c.source.entry_id) })).filter((r) => r.o && !c.relations.some((x) => this.named(x.value, c.source.entry_id) === r.o)).map((r) => ({ t: r.t, n: r.o.name }));
    const many = (k, add) => `<span class="lab">${this.tx(k)}</span>${k === "relations" ? `<p class="note">${esc(this.tx("relHint", { who: c.given_name || c.name || "…" }))}</p>` : ""}<div data-l="${k}">${c[k].map((x) => (k === "addresses" ? this._addr(x) : this._val(k, x))).join("")}</div>${k === "relations" && known.length ? `<div class="also"><p class="note">${this.tx("kinAlso")}</p>${known.map((r) => `<button class="more" data-a="addKin" data-n="${esc(r.n)}" data-f="${esc(r.t)}">${icon("plus")}${esc(r.n)} (${esc(this.type(r.t))})</button>`).join("")}</div>` : ""}<button class="more" data-a="addVal" data-f="${k}">${icon("plus")}${this.tx(add)}</button>`;
    this.$pane.innerHTML = this._top(`<button class="btn p" data-a="save">${this.tx("save")}</button>`) + `<div class="in"><h2>${this.tx(v.k ? "edit" : "add")}</h2>
      ${!v.k && can.length > 1 ? `<label class="f"><span>${this.tx("account")}</span><select name="entry">${can.map((a) => `<option value="${esc(a.entry_id)}"${this._h.states[a.person]?.attributes.user_id === this._h.user?.id ? " selected" : ""}>${esc(this.who(a.entry_id))}</option>`).join("")}</select></label>` : ""}
      <div class="two">${f("given_name")}${f("family_name")}</div>${many("phones", "addPhone")}${many("emails", "addEmail")}${many("addresses", "addAddress")}${many("relations", "addRelation")}${many("links", "addLink")}${many("ibans", "addIban")}
      <span class="lab">${this.tx("birthday")}</span>${this._bdayFields(b)}<p class="age"></p><button class="more" data-a="noBday">${icon("close")}${this.tx("noBirthday")}</button>
      <label class="f"><span>${this.tx("aliases")}</span><input name="aliases" value="${esc((c.aliases || []).join(", "))}" autocomplete="off" aria-describedby="ah"></label><p class="note" id="ah">${this.tx("aliasHint")}</p><span class="lab">${this.tx("company")}</span><div class="f co"><input name="company" value="${esc(c.company || "")}" autocomplete="off" aria-label="${this.tx("company")}"><div class="hints"></div></div>${f("job_title")}<label class="f"><span>${this.tx("note")}</span><textarea name="note">${esc(c.note || "")}</textarea></label></div>`;
    const box = this.$pane.querySelector(".in"), age = () => { const d = this._bday(), e = box.querySelector(".age"); e.textContent = d ? this.date(d) : d === "" ? "" : this.tx("noYear"); box.querySelector("[data-a=noBday]").hidden = d === ""; };
    this._assist(box); box.addEventListener("input", (e) => { this._dirty = true; if (/^b[dmy]$/.test(e.target.name)) age(); }); age();
  }
  // Suggestions below the fields for relationships, companies and addresses, wherever these can be entered
  _assist(box) {
    const at = (e) => e.target.closest?.("[data-v=relations],.co,.st,.town"), into = (r) => r.querySelector("input");
    box.addEventListener("focusin", (e) => {
      const r = at(e); if (r) { if (e.target.tagName === "INPUT" && !e.target.readOnly) this._hints(r, e.target); } else this._closeHints();
    });
    box.addEventListener("keydown", (e) => {
      const r = at(e), l = r ? [...r.querySelectorAll(".hint")] : []; if (!l.length) return;
      if (e.key === "Escape") { r.querySelector(".hints").innerHTML = ""; return; }
      if (e.key === "Enter" && e.target.tagName === "INPUT") { e.preventDefault(); return l[0].click(); }
      const step = { ArrowDown: 1, ArrowUp: -1 }[e.key]; if (!step || e.target.tagName === "SELECT") return;
      e.preventDefault(); const n = l.indexOf(e.target.closest(".hint")) + step; (l[n] || (n < 0 ? into(r) : l[l.length - 1])).focus();
    });
    box.addEventListener("input", (e) => {
      const a = e.target.closest(".adr"), r = at(e); if (a) a.dataset.x = 1; if (!r || e.target.tagName !== "INPUT" || e.target.readOnly) return;
      if (r.matches(".st,.town")) r.dataset.typed = 1; this._hints(r, e.target);
    });
  }
  // Suggest contacts by name, address or phone number. While the field is empty: people who share the family name, address or number.
  _line(a) { return [a.street, a.extended, [a.postal_code, a.city].filter(Boolean).join(" "), a.country].filter(Boolean).join(", "); }
  // Addresses of other contacts at once, and a moment later those from the online search
  _places(row, field) {
    const adr = row.closest(".adr"), get = (k) => adr.querySelector(`[data-p=${k}]`).value.trim(), town = row.matches(".town"), box = row.querySelector(".hints"), v = this.view;
    const text = town ? [get("street"), [get("postal_code"), get("city")].filter(Boolean).join(" ")].filter(Boolean).join(", ") : get("street"), words = fold(text).split(/[\s,]+/).filter(Boolean), found = [];
    // Whose address this is: the contact being edited, or both of those being compared
    const mine = v.n === "sync" ? v.s.sides.map((x) => this.get(x.entry_id + "/" + x.contact_id)).filter(Boolean) : v.k ? [v.c, ...this.others(v.c)] : [], own = mine.map(keyOf);
    const family = fold((this.$pane.querySelector("[name=family_name]")?.value ?? mine[0]?.family_name ?? "").trim());
    const kin = new Set((v.n === "sync" ? mine.flatMap((c) => this.related(c).map((r) => r.o)) : [...this.$pane.querySelectorAll("[data-v=relations] input")].map((e) => this.named(e.value.trim(), v.c.source?.entry_id))).filter(Boolean).map(keyOf));
    if (town) {
      // Towns from other contacts, by what is typed into this field
      const t = fold(field.value.trim()), by = new Map();
      if (t) for (const x of this.contacts) for (const a of x.addresses) if (a.postal_code && a.city && fold(a[field.dataset.p]).startsWith(t) && (fold(a.postal_code) !== fold(get("postal_code")) || fold(a.city) !== fold(get("city")))) { const k = fold(a.postal_code + a.city), o = by.get(k) || { a: { postal_code: a.postal_code, city: a.city }, n: 0 }; o.n++; by.set(k, o); }
      found.push(...[...by.values()].sort((x, y) => y.n - x.n || x.a.city.localeCompare(y.a.city)));
    } else for (const x of this.contacts) for (const a of x.addresses) {
      if (!a.street || !a.city || own.includes(keyOf(x))) continue;
      const near = (kin.has(keyOf(x)) ? 2 : 0) + (family && fold(x.family_name || "") === family ? 1 : 0), have = fold(a.value).split(/[\s,]+/);
      if (words.length ? !words.every((w) => have.some((h) => h.startsWith(w))) : !near) continue;
      const same = found.find((f) => this._sameAddress(f.a, a)); if (same) { same.near = Math.max(same.near, near); if (!same.who.includes(x.name)) same.who.push(x.name); if (a.postal_code && !same.a.postal_code) same.a = a; } else found.push({ a, near, who: [x.name] });
    }
    const local = town ? found.slice(0, 4) : found.filter((f) => ["street", "postal_code", "city"].some((k) => fold(f.a[k]) !== fold(get(k)))).sort((x, y) => y.near - x.near || y.who.length - x.who.length).slice(0, 4);
    const hint = (a, small, ic) => `<button class="hint" data-a="place" data-n="${esc(JSON.stringify({ street: a.street, extended: a.extended || "", postal_code: a.postal_code, city: a.city, country: a.country, abroad: a.abroad ?? true }))}">${icon(ic)}<span class="t"><b>${esc(a.street)}</b><small>${esc([a.postal_code, a.city, a.abroad ? a.country : ""].filter(Boolean).join(" "))}</small>${small ? `<small>${esc(small)}</small>` : ""}</span></button>`;
    const near = town ? local.map((f) => `<button class="hint" data-a="place" data-n="${esc(JSON.stringify(f.a))}">${icon("map-marker-outline")}<span class="t"><b>${esc(f.a.postal_code + " " + f.a.city)}</b></span></button>`).join("") : local.map((f) => hint({ ...f.a, abroad: undefined }, f.who.slice(0, 2).join(", ") + (f.who.length > 2 ? " " + this.tx("more", { n: f.who.length - 2 }) : ""), "account-outline")).join("");
    clearTimeout(this._typing); const run = (this._run = (this._run || 0) + 1), entry = v.n === "sync" ? v.s.sides.map((x) => x.entry_id).find((id) => this.account(id)?.can_edit && this.account(id).address_search) : v.k ? v.c.source.entry_id : this.$pane.querySelector("[name=entry]")?.value || this.accounts.find((a) => a.can_edit)?.entry_id;
    // Only for what was typed just now, not for merely touching the field
    const online = text.length > 3 && row.dataset.typed && (!town || (get("street") && (get("city").length > 1 || get("postal_code").length > 3))) && this.account(entry)?.address_search, show = (more) => { const a = this.shadowRoot.activeElement; if (run === this._run && box.isConnected && (!a || row.contains(a))) box.innerHTML = near + more; };
    show(online ? `<div class="src2" role="status"><span class="spin"></span>${this.tx("adrOnline")}</div>` : "");
    if (online) this._typing = setTimeout(async () => {
      let l; try { l = await this._h.callWS({ type: D + "/address_search", entry_id: entry, query: text }); } catch (e) { return show(`<p class="src2">${this.tx("adrOff")}</p>`); }
      l = l.filter((a) => town || !local.some((f) => this._sameAddress(f.a, { value: this._line({ ...a, country: "" }) })));
      show(l.length ? l.map((a) => hint(a, "", "map-marker-outline")).join("") + `<p class="src2">© ${this.tx("adrSrc")}</p>` : "");
    }, 450);
  }
  _place(el) {
    const r = el.closest(".adr"), a = JSON.parse(el.dataset.n), set = (k, x) => { r.querySelector(`[data-p=${k}]`).value = x; };
    for (const k of ["street", "extended", "postal_code", "city"]) if (k in a) set(k, a[k] || (k === "extended" ? r.querySelector("[data-p=extended]").value : ""));
    // The own country only where one was written before
    if (a.abroad || r.querySelector("[data-p=country]").value.trim()) set("country", a.country || "");
    clearTimeout(this._typing); this._run++; r.dataset.x = 1; this._dirty = true; r.querySelectorAll(".hints").forEach((h) => { h.innerHTML = ""; }); r.querySelectorAll(".st,.town").forEach((h) => { delete h.dataset.typed; }); r.querySelector("[data-p=extended]").focus({ preventScroll: true });
  }
  // Companies that other contacts already have, the most common ones first, so that each is spelled one way
  _companies(row) {
    const text = fold(row.children[0].value.trim()), found = new Map();
    for (const x of this.contacts) if (x.company) { const k = fold(x.company), f = found.get(k) || { name: x.company, who: new Set() }; f.who.add(nameKey(x.name)); found.set(k, f); }
    const starts = (k) => k.startsWith(text) ? 2 : k.split(/[^\p{L}\d]+/u).some((w) => w.startsWith(text)) ? 1 : 0;
    const l = [...found].filter(([k]) => k !== text && (!text || starts(k))).sort(([a, x], [b, y]) => (text ? starts(b) - starts(a) : 0) || y.who.size - x.who.size || a.localeCompare(b)).slice(0, 5);
    row.querySelector(".hints").innerHTML = l.map(([, f]) => `<button class="hint" data-a="company" data-n="${esc(f.name)}">${icon("domain")}<span class="t"><b>${esc(f.name)}</b><small>${esc(this.tx(f.who.size === 1 ? "person1" : "personN", { n: f.who.size }))}</small></span></button>`).join("");
  }
  // Close the lists of fields that are no longer in use. A moment later, or what was tapped would move away under the finger.
  _closeHints() {
    clearTimeout(this._closing);
    this._closing = setTimeout(() => { const a = this.shadowRoot.activeElement; this.$pane.querySelectorAll(".hints").forEach((h) => { if (!h.parentElement.contains(a)) h.innerHTML = ""; }); }, 250);
  }
  _hints(row, field) {
    this._closeHints();
    if (row.matches(".co")) return this._companies(row);
    if (row.matches(".st,.town")) return this._places(row, field);
    const v = this.view, c = v.c, text = row.children[0].value.trim(), words = fold(text).split(/\s+/).filter(Boolean), num = /\p{L}/u.test(text) ? "" : digits(text), entry = c.source?.entry_id;
    const taken = new Set([...this.$pane.querySelectorAll("[data-v=relations]")].filter((r) => r !== row).map((r) => fold(r.children[0].value.trim())));
    const family = fold(this.$pane.querySelector("[name=family_name]").value.trim()), homes = new Set((c.addresses || []).map((a) => fold(a.value))), nums = new Set(c.phones.map((x) => digits(x.value).slice(-7)).filter((x) => x.length === 7));
    const rate = (x) => {
      const n = fold([x.name, ...x.aliases].join(" ")).split(/\s+/), near = (family && fold(x.family_name || "") === family ? 2 : 0) + (x.addresses.some((a) => homes.has(fold(a.value))) ? 3 : 0) + (x.phones.some((y) => nums.has(digits(y.value).slice(-7))) ? 3 : 0);
      if (!text) return near;
      if (num.length > 2 && x.phones.some((y) => digits(y.value).includes(num))) return 20 + near;
      if (words.every((w) => n.some((m) => m.startsWith(w)))) return 30 + near;
      const place = fold(x.addresses.map((a) => a.value).join(" "));
      return words.every((w) => n.some((m) => m.startsWith(w)) || (w.length > 2 && place.includes(w))) ? 10 + near : 0;
    };
    const cmp = new Intl.Collator(this._h.language).compare;
    const l = this.contacts.filter((x) => x.name && !(x.id === c.id && x.source.entry_id === entry) && !taken.has(fold(x.name))).map((x) => [rate(x), x]).filter(([r]) => r)
      .sort((a, b) => b[0] - a[0] || (b[1].source.entry_id === entry) - (a[1].source.entry_id === entry) || cmp(a[1].name, b[1].name)).map(([, x]) => x).filter((x, i, a) => !this.others(x).some((o) => a.indexOf(o) >= 0 && a.indexOf(o) < i)).slice(0, 6);
    row.querySelector(".hints").innerHTML = l.map((x) => `<button class="hint" data-a="hint" data-n="${esc(x.name)}">${this.avatar(x, 38)}<span class="t"><b>${esc(x.name)}</b>${x.addresses[0] ? `<small>${esc(x.addresses[0].value)}</small>` : ""}${x.phones[0] ? `<small>${esc(x.phones[0].value)}</small>` : ""}</span>${this.accounts.length > 1 ? `<span class="src">${this.face(x.source.entry_id)}</span>` : ""}</button>`).join("");
  }
  // The birthday as entered: "" if there is none, null if it isn't a date (yet)
  _bday() {
    const g = (n) => this.$pane.querySelector(`[name=${n}]`).value.trim(), d = +g("bd"), m = +g("bm"), y = g("by"), two = (n) => String(n).padStart(2, "0");
    if (!d && !m && !y) return "";
    const t = new Date(+y || 2000, m - 1, d);
    if (!d || !m || t.getDate() !== d || t.getMonth() !== m - 1 || (y && (!/^(1[6-9]|20)\d\d$/.test(y) || t > new Date()))) return null;
    return `${y || "-"}-${two(m)}-${two(d)}`;
  }
  async _save() {
    const v = this.view, p = this.$pane, val = (n) => p.querySelector(`[name=${n}]`)?.value.trim() ?? "", old = v.c, ch = {};
    for (const k of ["given_name", "family_name", "company", "job_title", "note"]) if (val(k) !== (old[k] || "")) ch[k] = val(k);
    const names = val("aliases").split(",").map((x) => x.trim()).filter(Boolean); if (val("aliases") !== (old.aliases || []).join(", ")) ch.aliases = names;
    // Addresses nobody touched are sent as they were, so that Google keeps its version of them.
    const adr = [...p.querySelectorAll(".adr")].map((e) => { const o = { value: e.dataset.x ? "" : e.dataset.o }; for (const f of e.querySelectorAll("[data-p]")) if (e.dataset.x || f.dataset.p === "type") o[f.dataset.p] = f.value.trim(); if (e.dataset.x && e.dataset.o) o.original = e.dataset.o; return o; }).filter((o) => o.value || ["street", "extended", "postal_code", "city", "country"].some((k) => o[k]));
    if (adr.length !== old.addresses.length || p.querySelector(".adr[data-x]")) ch.addresses = adr;
    for (const k of ["phones", "emails", "links", "relations"]) {
      const l = [...p.querySelectorAll(`[data-v=${k}]`)].map((e) => ({ value: e.children[0].value.trim(), type: e.children[1].value })).filter((x) => x.value);
      if (JSON.stringify(l) !== JSON.stringify(old[k].filter((x) => x.value).map((x) => ({ value: x.value, type: x.type || "" })))) ch[k] = l;
    }
    const ibans = [...p.querySelectorAll("[data-v=ibans] input")].map((e) => compact(e.value)).filter(Boolean), bad = ibans.find((i) => !isIban(i) && !old.ibans.includes(i));
    if (bad) return this._say(this.tx("ibanBad", { m: grouped(bad) }), 6000);
    if (ibans.join() !== old.ibans.join()) ch.ibans = ibans;
    const b = this._bday(); if (b === null) return this._say(this.tx("badDate"));
    if (b !== (old.birthday || "")) ch.birthday = b;
    if (!v.k && !["given_name", "family_name", "company"].some((k) => ch[k]) && !ch.phones?.length && !ch.emails?.length) return this._say(this.tx("empty"));
    if (v.k && !Object.keys(ch).length) { this._dirty = false; return this._close(); }
    const entry = v.k ? old.source.entry_id : val("entry") || this.accounts.find((a) => a.can_edit)?.entry_id;
    const r = await this._ws("save", { entry_id: entry, changes: ch, ...(v.k ? { contact_id: old.id, seen: old.updated } : {}) }); if (!r) return;
    const had = new Set(old.relations.map((x) => fold(x.value))), fresh = (ch.relations || []).filter((x) => FAMILY.includes(x.type) && !had.has(fold(x.value))).map((x) => x.value);
    this._dirty = false; if (r.failed?.length) this._say(this.tx("kinFail", { a: r.failed.join(", ") }), 6000); else this._say(this.tx("saved"));
    if (["sync", "norm"].includes(v.back?.n)) return this._return(v.back);
    this._openSoon(entry + "/" + r.contact_id, 0, v.back?.n === "contact" ? v.back.back : undefined);
    const k = entry + "/" + r.contact_id, next = () => fresh.length && this._sameHome(k, fresh);
    const now = ch.addresses?.find((a) => !a.value && a.type !== "work" && a.original) || ch.addresses?.find((a) => !a.value && a.type !== "work");
    if (now || fresh.length) setTimeout(() => (now ? this._moved(k, now, fresh.map(fold), next) : next()), 500);
  }
  // After an address was changed: offer it to related people, first of all to those who had the same one.
  _moved(k, now, skip, next) {
    if (this.view.n !== "contact" || this.view.k !== k) return;
    const c = this.get(k), to = { ...now, value: this._line(now) }, l = [], seen = new Set();
    for (const r of c ? this.related(c) : []) {
      if (!r.o || skip.includes(fold(r.name))) continue;
      for (const o of [r.o, ...this.others(r.o)]) {
        if (seen.has(keyOf(o)) || !this.account(o.source.entry_id).can_edit || o.addresses.some((a) => this._sameAddress(a, to))) continue;
        const had = now.original && o.addresses.find((a) => this._sameAddress(a, { value: now.original }));
        if (had || FAMILY.includes(r.t)) { seen.add(keyOf(o)); l.push({ o, had, other: this._homeOf(o) }); }
      }
    }
    if (!l.length) return next();
    l.sort((a, b) => !!b.had - !!a.had); this._move = { l, now, next };
    this._dialog(`<h2>${this.tx("moveTitle")}</h2><p class="note">${esc(this.tx("moveNote", { a: to.value }))}</p>${l.map(({ o, had, other }, i) => `<label class="li pickadr"><input type="checkbox" value="${i}"${had ? " checked" : ""}>${this.avatar(o, 38)}<span class="t">${esc(o.name)}<small>${esc(had ? this.tx("moveSame") : other ? this.tx("moveOther", { a: other.value }) : this.tx("moveNone"))}</small></span>${this.accounts.length > 1 ? `<span class="src">${this.face(o.source.entry_id)}</span>` : ""}</label>`).join("")}<div class="btns e"><button class="btn" data-a="noMove">${this.tx("adrNo")}</button><button class="btn p" data-a="move">${this.tx("moveDo")}</button></div>`);
    const any = () => { this.$over.querySelector("[data-a=move]").disabled = !this.$over.querySelector(".pickadr :checked"); }; this.$over.querySelector(".dlg").onchange = any; any();
  }
  async _doMove() {
    const { l, now, next } = this._move, plain = (a) => ({ value: a.value, type: a.type || "" }), { original, ...copy } = now;
    for (const e of [...this.$over.querySelectorAll(".pickadr [type=checkbox]:checked")]) {
      const { o, had } = l[+e.value], c = this.get(keyOf(o)) || o, at = had ? c.addresses.findIndex((a) => a.value === had.value) : -1;
      const addresses = at < 0 ? [{ ...copy, type: copy.type || "home" }, ...c.addresses.map(plain)] : c.addresses.map((a, i) => (i === at ? { ...copy, original: a.value, type: a.type || "" } : plain(a)));
      if (!(await this._ws("save", { entry_id: c.source.entry_id, contact_id: c.id, seen: c.updated, changes: { addresses } }))) return;
      // Trying again after an error must not add it twice.
      e.checked = false; e.disabled = true;
    }
    this._dialog(); this._say(this.tx("saved")); setTimeout(next, 400);
  }
  _homeOf(x) { return x.addresses.find((a) => a.type === "home") || x.addresses.find((a) => a.type !== "work"); }
  _words(a) { return new Set(fold(a).replace(/str(asse|\.)/g, "str ").replace(/(\p{L})str(?!\p{L})/gu, "$1 str").split(/[^\p{L}\d]+/u).filter((w) => w && !["de", "deutschland", "germany"].includes(w))); }
  _sameAddress(a, b) { const x = this._words(a.value), y = this._words(b.value), [s, l] = x.size < y.size ? [x, y] : [y, x]; return [...s].every((w) => l.has(w)); }
  // Relatives who could get an address, in every account that may be changed. The ones likely to live there come first.
  _kin(c, a) {
    const l = [], seen = new Set([keyOf(c)]), near = (t) => ["spouse", "partner", "domesticPartner", "child"].includes(t);
    for (const x of [{ o: c }, ...this.related(c)]) if (x.o && (x.o === c || FAMILY.includes(x.t))) for (const o of [x.o, ...this.others(x.o)]) {
      if (seen.has(keyOf(o)) || !this.account(o.source.entry_id).can_edit) continue; seen.add(keyOf(o));
      if (!o.addresses.some((b) => this._sameAddress(a, b))) l.push({ o, near: x.o === c || near(x.t), other: this._homeOf(o) });
    }
    return l.sort((x, y) => y.near - x.near);
  }
  // What a contact's page offers: to pass on its address, or to take over the one of a partner, parent or child
  _passing(c, rel) {
    const best = (x) => this._homeOf(x) || x.addresses[0], own = best(c);
    const from = own ? c : this.account(c.source.entry_id).can_edit && ["spouse partner domesticPartner", "mother father parent", "child"].map((t) => rel.find((r) => r.o?.addresses.length && t.split(" ").includes(r.t))).find(Boolean)?.o; if (!from) return null;
    const a = best(from), l = this._kin(from, a); if (!l.length) return null;
    // A work address is probably not where the others live, so it is only offered quietly.
    return { from, a, lack: a.type === "work" ? [] : own ? l.filter((x) => x.near && !x.o.addresses.length).map((x) => x.o) : [c] };
  }
  _share(c, to, at) {
    const l = c.addresses; at ??= Math.max(0, l.indexOf(this._homeOf(c))); const a = l[at]; if (!a) return;
    const kin = this._kin(c, a), { latitude, longitude, not_found, loose, ...now } = a, on = ({ o, near }) => o === to || (near && !o.addresses.length && a.type !== "work");
    this._move = { l: kin, now: { ...now, type: "home" }, next: () => {} };
    this._dialog(`<h2>${this.tx("shareTitle")}</h2>${l.length > 1 ? `<p class="note">${this.tx("shareWhich")}</p>${l.map((x, i) => `<label class="li pickadr"><input type="radio" name="which" value="${i}"${i === at ? " checked" : ""}><span class="t">${esc(x.value)}${x.type ? `<small>${esc(this.type(x.type))}</small>` : ""}</span></label>`).join("")}` : `<p class="note">${esc(a.value)}</p>`}<p class="note">${this.tx("shareNote")}</p>${kin.map((k, i) => `<label class="li pickadr"><input type="checkbox" value="${i}"${on(k) ? " checked" : ""}>${this.avatar(k.o, 38)}<span class="t">${esc(k.o.name)}<small>${esc(k.other ? this.tx("moveOther", { a: k.other.value }) : this.tx("moveNone"))}</small></span>${this.accounts.length > 1 ? `<span class="src">${this.face(k.o.source.entry_id)}</span>` : ""}</label>`).join("")}<div class="btns e"><button class="btn" data-a="noDialog">${this.tx("cancel")}</button><button class="btn p" data-a="move">${this.tx("moveDo")}</button></div>`);
    const any = () => { this.$over.querySelector("[data-a=move]").disabled = !this.$over.querySelector("[type=checkbox]:checked"); };
    this.$over.querySelector(".dlg").onchange = (e) => (e.target.name === "which" ? this._share(c, to, +e.target.value) : any()); any();
  }
  // After a relationship was added: compare both addresses, and copy one of them only if wanted.
  _sameHome(k, names) {
    if (this.view.n !== "contact" || this.view.k !== k) return;
    const c = this.get(k); let o; while (names.length && !o) { const n = names.shift(); o = typeof n === "string" ? this.named(n, k.split("/")[0]) : n; }
    if (!c || !o || o === c) return;
    const home = (x) => this._homeOf(x), can = (x) => this.account(x.source.entry_id).can_edit, next = () => this._sameHome(k, names);
    const pair = [c, o].map((x) => ({ x, a: home(x) }));
    // Which address could go where: only to someone who doesn't have it, in an account that may be changed
    const from = pair.map((p, i) => ({ ...p, to: pair[1 - i].x })).filter((p) => p.a && can(p.to) && !p.to.addresses.some((b) => this._sameAddress(p.a, b)));
    if (!from.length || (pair[0].a && pair[1].a && this._sameAddress(pair[0].a, pair[1].a))) return next();
    const miss = pair.find((p) => !p.a), both = !miss;
    this._home = { from, next };
    this._dialog(`<h2>${this.tx("adrTitle")}</h2><p class="note">${esc(miss ? this.tx("adrMiss", { a: miss.x.name, b: from[0].x.name }) : this.tx("adrDiff", { a: c.name, b: o.name }))}</p>${from.map((p, i) => `<label class="li pickadr"><input type="radio" name="adr" value="${i}"${from.length === 1 ? " checked" : ""}>${this.avatar(p.x, 38)}<span class="t">${esc(p.a.value)}<small>${esc(p.x.name)}</small></span></label>`).join("")}${both ? `<label class="li keepadr"><input type="checkbox" checked><span class="t">${this.tx("adrKeep")}</span></label>` : ""}<div class="btns e"><button class="btn" data-a="noHome">${this.tx("adrNo")}</button><button class="btn p" data-a="takeHome"${from.length > 1 ? " disabled" : ""}>${esc(miss ? this.tx("adrOne", { a: miss.x.given_name || miss.x.name }) : this.tx("adrBoth"))}</button></div>`);
    this.$over.querySelector(".dlg").onchange = () => { this.$over.querySelector("[data-a=takeHome]").disabled = !this.$over.querySelector("[name=adr]:checked"); };
  }
  async _takeHome() {
    const { from, next } = this._home, p = from[+this.$over.querySelector("[name=adr]:checked").value], keep = this.$over.querySelector(".keepadr input")?.checked ?? true;
    const to = this.get(keyOf(p.to)) || p.to, plain = (a) => ({ value: a.value, type: a.type || "" }), { latitude, longitude, not_found, ...copy } = p.a; copy.type = "home";
    const old = to.addresses.find((a) => a.type === "home") || to.addresses.find((a) => a.type !== "work");
    const addresses = keep || !old ? [copy, ...to.addresses.map(plain)] : to.addresses.map((a) => (a === old ? copy : plain(a)));
    if (await this._ws("save", { entry_id: to.source.entry_id, contact_id: to.id, seen: to.updated, changes: { addresses } })) { this._dialog(); this._say(this.tx("saved")); setTimeout(next, 400); }
  }
  _openSoon(k, n = 0, back) {
    if (this.get(k)) return this._go({ n: "contact", k, back });
    if (n < 20) this._load(new Promise((ok) => setTimeout(ok, 100))).then(() => this._openSoon(k, n + 1, back)); else this._close();
  }
  _norm(kind) { const l = (k) => (this.sug[k] || []).map((x) => ({ incomplete: 0, ...x, kind: k })); return kind ? l(kind) : [...l("relations"), ...l("addresses"), ...l("phones")]; }
  // Lists with something to do. Incomplete addresses count where the online search can help.
  _due() { return this._norm().filter((x) => x.items.length || (x.incomplete && this.account(x.entry_id)?.address_search)); }
  _normView(v) {
    const pre = PRE[v.kind], x = this._norm(v.kind).find((y) => y.entry_id === v.e) || { items: [], incomplete: 0 }, web = v.web || [], l = v.l = [...web, ...x.items.filter((i) => !web.some((w) => w.key === i.key))], off = (v.off ||= new Set()), open = (x.open || []).filter((o) => !l.some((i) => i.key === o.key));
    this.$pane.innerHTML = this._top(l.length ? `<button class="btn p" data-a="normApply">${this.tx("normApply")}</button>` : "") + `<div class="in norm"><h2>${this.tx(pre + "Title")}</h2>${!l.length && open.length ? "" : `<p class="note">${this.tx(pre + (l.length ? "Hint" : "Empty"))}</p>`}`
      + (x.incomplete && !v.asked && this.account(v.e)?.address_search ? `<button class="more" data-a="normWeb">${icon("cloud-search-outline")}${esc(this.tx("normWeb", { n: Math.min(x.incomplete, 25) }))}</button>` : "")
      + (l.length ? `<div class="box"><label class="li"><input type="checkbox" class="all"><span class="t">${this.tx("normAll")}</span></label>${l.map((i, n) => `<label class="li"><input type="checkbox" class="one" data-i="${n}"${off.has(i.key) ? "" : " checked"}><span class="t">${esc(this.get(v.e + "/" + i.contact_id)?.name || "")}${i.relation ? `${i.was ? `<small><s>${esc(this.type(i.was))}</s></small>` : ""}<b>${esc(this.type(i.relation))}: ${esc(i.original)}</b>` : `<small><s>${esc(i.original)}</s></small><b>${esc(i.text)}</b>${i.twice ? `<small>${this.tx("twiceTel")}</small>` : ""}`}</span>${this._pen(this.get(v.e + "/" + i.contact_id))}</label>`).join("")}</div><button class="more" data-a="normLeave">${icon("eye-off-outline")}${this.tx("normLeave")}</button>` : "")
      + (open.length ? `<h2>${this.tx("openTitle")}</h2><p class="note">${this.tx("openHint")}</p><div class="box">${open.map((o) => `<div class="li open"><span class="t">${esc(this.get(v.e + "/" + o.contact_id)?.name || "")}<small>${esc(o.original)}</small></span>${this._pen(this.get(v.e + "/" + o.contact_id))}<button class="ib" data-a="openLeave" data-n="${esc(o.key)}" aria-label="${this.tx("openLeave")}">${icon("eye-off-outline")}</button></div>`).join("")}</div>` : "") + "</div>";
    const box = this.$pane.querySelector(".in"), all = box.querySelector(".all"), ones = [...box.querySelectorAll(".one")]; if (!all) return;
    const count = () => { const n = ones.filter((e) => e.checked).length; all.checked = n === ones.length; all.indeterminate = n > 0 && n < ones.length; const b = this.$pane.querySelector("[data-a=normApply]"); b.disabled = !n; b.firstChild.textContent = `${this.tx("normApply")} · ${n}`; box.querySelector("[data-a=normLeave]").hidden = !n; };
    box.onchange = (e) => { if (e.target === all) ones.forEach((o) => { o.checked = all.checked; }); ones.forEach((o) => off[o.checked ? "delete" : "add"](l[+o.dataset.i].key)); count(); }; count();
  }
  async _normApply(v) {
    const l = v.l.filter((i) => !v.off.has(i.key)), byId = new Map(), batch = [...crypto.getRandomValues(new Uint8Array(16))].map((b) => b.toString(16).padStart(2, "0")).join("");
    // All addresses of one contact go together, since each change gives it a new version.
    for (const i of l) byId.set(i.contact_id, [...(byId.get(i.contact_id) || []), i]);
    const people = [...byId.values()], n = people.length; let done = 0, skipped = 0;
    for (let i = 0; i < n; i += 5) {
      this._say(this.tx("normRun", { i, n }), 60000);
      const r = await this._ws("address_apply", { entry_id: v.e, batch, items: people.slice(i, i + 5).flat() }); if (!r) return this._again();
      done += r.done; skipped += r.skipped;
    }
    this._say(this.tx(skipped ? "normSkip" : "normDone", { n: done, m: skipped }), 5000); this._again();
  }
  async _normWeb(v) {
    const r = await this._ws("address_complete", { entry_id: v.e }); if (!r) return;
    v.asked = true; v.web = r; this._say(r.length ? this.tx("normWebDone", { n: r.length }) : this.tx("normWebNone")); if (this.view === v) this._show();
  }
  async _normLeave(v) { if (await this._ws("address_ignore", { entry_id: v.e, keys: v.l.filter((i) => !v.off.has(i.key)).map((i) => i.key) })) { await this._suggest(); v.web = null; this._show(); } }
  _tidyView() {
    const s = this.sug, R = { email: "rEmail", birthday: "rBirthday" };
    // Suggestions can arrive while someone is typing.
    const old = this.$pane.querySelector(".tfind"), typing = old && this.shadowRoot.activeElement === old && [old.selectionStart, old.selectionEnd];
    const who = (l) => ` data-who="${esc(l.map(keyOf).join("|"))}"`, any = s.duplicates.length || s.accounts.length || s.undo.length || this._due().length;
    this.$pane.innerHTML = this._top("", any ? `<input class="find tfind" type="search" enterkeyhint="search" autocomplete="off" value="${esc(this._tq || "")}" placeholder="${this.tx("findTidy")}" aria-label="${this.tx("findTidy")}">` : "") + `<div class="in"><h2>${this.tx("tidy")}</h2><p class="note zero" hidden>${this.tx("none")}</p>` + (s.duplicates.length || s.accounts.length || this._due().length ? "" : this._sugOk ? `<p class="note">${this.tx("nothing")}</p>` : `<p class="note load" role="status"><span class="spin"></span>${this.tx("compares")}</p>`)
      + (s.duplicates.length ? `<h2>${this.tx(s.duplicates.length > 1 ? "dups" : "dup1", { n: s.duplicates.length })}</h2>` : "") + s.duplicates.map((g, i) => { const l = g.ids.map((x) => this.get(g.entry_id + "/" + x)).filter(Boolean); return l.length < 2 ? "" : `<div class="card"${who(l)}><div class="why"><span>${this.tx(g.score > 1 ? "sure" : "likely")}</span>${g.reasons.map((r) => `<span>${this.tx(R[r] || r)}</span>`).join("")}</div>${l.map((c) => this.row(c, "openBack")).join("")}<div class="btns"><button class="btn p" data-a="compare" data-i="${i}">${this.tx("check")}</button><button class="btn" data-a="dismiss" data-i="${i}">${this.tx("different")}</button></div></div>`; }).join("")
      + (s.accounts.length ? `<h2>${this.tx("acTitle")}</h2><p class="note">${this.tx("acHint")}</p>` + s.accounts.map((g, i) => {
        const l = g.sides.map((x) => this.get(x.entry_id + "/" + x.contact_id)).filter(Boolean); if (l.length < 2) return "";
        const other = Object.keys(g.differs || {}).map((f) => `<span>${esc(this.tx({ name: "pName", photo: "photoShort" }[f] || f))}: ${esc(this.tx("isDifferent"))}</span>`).join("");
        const lacks = other + g.sides.map((x) => { const k = Object.keys(x.missing).filter((f) => f !== "photo" || !x.newer_photo), who = this.who(x.entry_id); return (k.length ? `<span>${esc(this.tx("lacks", { who }))}: ${esc(k.map((f) => this.tx(f === "photo" ? "photoShort" : f)).join(", "))}</span>` : "") + (x.newer_photo ? `<span>${esc(this.tx("newPhoto", { who }))}</span>` : ""); }).join("");
        return `<div class="card"${who(l)}><div class="why"><span>${this.tx(g.reasons.includes("chosen") ? "chosen" : g.score > 1 ? "sure" : g.score < 1 ? "phone" : "likely")}</span>${lacks}</div>${l.map((c) => this.row(c, "openBack")).join("")}<div class="btns"><button class="btn p" data-a="sync" data-i="${i}">${this.tx("acCheck")}</button><button class="btn" data-a="keep" data-i="${i}">${this.tx("keep")}</button><button class="btn" data-a="notSame" data-i="${i}">${this.tx("different")}</button></div></div>`;
      }).join("") : "")
      + this._due().map((x) => `<h2>${this.tx(PRE[x.kind] + "Title")}</h2><div class="card"${who([...x.items, ...(x.open || [])].map((i) => this.get(x.entry_id + "/" + i.contact_id)).filter(Boolean))}><div class="row" style="cursor:default">${icon({ phones: "phone-check-outline", relations: "account-heart-outline" }[x.kind] || "map-marker-check-outline")}<span class="t"><b class="wrap">${esc(this.who(x.entry_id))}</b><small class="wrap">${esc(x.items.length ? this.tx(PRE[x.kind] + (x.items.length === 1 ? "1" : "N"), { n: x.items.length }) : this.tx("normWeb", { n: x.incomplete }))}</small></span><button class="btn p" data-a="norm" data-f="${x.kind}" data-e="${esc(x.entry_id)}">${this.tx("normOpen")}</button></div></div>`).join("")
      + (s.undo.length ? `<h2>${this.tx("undoTitle")}</h2><div class="box">${s.undo.map((u) => `<div class="li" data-names="${esc(u.names.join(" "))}"><span class="t">${esc([...new Set(u.names)].slice(0, 4).join(", ") + (new Set(u.names).size > 4 ? " " + this.tx("more", { n: new Set(u.names).size - 4 }) : ""))}<small>${this.tx({ merge: "undoMerge", addresses: "undoAdr", phones: "undoTel", relations: "undoKin", sync: "undoSync" }[u.action] || "undoDelete")} · ${esc(new Date(u.time).toLocaleString(this._h.language, { dateStyle: "medium", timeStyle: "short" }))}</small></span><button class="btn" data-a="undo" data-u="${esc(u.id)}" data-e="${esc(u.entry_id)}">${this.tx("undo")}</button></div>`).join("")}</div>` : "") + "</div>";
    const f = this.$pane.querySelector(".tfind"); if (!f) return;
    // Hide what doesn't match, and headings with nothing left below them
    const sift = () => {
      const q = this._tq = f.value, words = fold(q).split(/\s+/).filter(Boolean), box = this.$pane.querySelector(".in"); let hits = 0;
      for (const e of box.querySelectorAll("[data-who], [data-names]")) { e.hidden = words.length > 0 && !("names" in e.dataset ? words.every((w) => fold(e.dataset.names).includes(w)) : e.dataset.who.split("|").some((k) => { const c = this.get(k); return c && this._match(c, q); })); hits += !e.hidden; }
      let head = [], full = false; const done = () => head.forEach((e) => { e.hidden = words.length > 0 && !full; });
      for (const e of [...box.children].slice(2)) { if (e.tagName === "H2") { done(); head = [e]; full = false; } else if (e.matches(".note")) head.push(e); else { if (e.matches(".box")) e.hidden = ![...e.children].some((x) => !x.hidden); full ||= !e.hidden; } }
      done(); box.querySelector(".zero").hidden = !words.length || hits > 0;
    };
    f.oninput = sift; sift(); if (typing) { f.focus({ preventScroll: true }); f.setSelectionRange(...typing); }
  }
  // What one account lacks, as single details that can be ticked
  _lack(m) { return Object.entries(m).flatMap(([k, v]) => (Array.isArray(v) ? v.map((x) => ({ k, v: x })) : [{ k, v }])); }
  _syncView(v) {
    if (v.done) return; v.done = true;
    const I = { phones: "phone-outline", emails: "email-outline", addresses: "map-marker-outline", birthday: "cake-variant-outline", company: "domain", links: "link-variant", aliases: "account-outline", job_title: "briefcase-outline", name: "account-outline", ibans: "bank-outline", relations: "account-heart-outline" }, l = v.s.sides.map((x) => this.get(x.entry_id + "/" + x.contact_id));
    if (l.some((c) => !c)) return this._close();
    v.seen = l.map((c) => c.updated);
    const newer = (d, i) => d.k === "photo" && v.s.sides[i].newer_photo;
    // Removing and setting anew also change the account that has it, so that one has to be editable too.
    const tools = (d, i) => {
      const y = l[1 - i], b = (a, ic, t) => `<button class="ib" data-a="${a}" aria-pressed="false" aria-label="${this.tx(t)}">${icon(ic)}</button>`;
      if (!this.account(y.source.entry_id).can_edit || newer(d, i) || this._where(y, l[i], d) < 0) return "";
      return (d.k === "photo" ? "" : b("redo", "pencil-outline", "redoIt")) + b("drop", "trash-can-outline", "dropIt");
    };
    const line = (d, i, n) => `<div class="det" data-s="${i}" data-n="${n}"><label class="li"><input type="checkbox" checked data-s="${i}" data-n="${n}">${newer(d, i) ? this.avatar(l[i], 52) + icon("arrow-right") : ""}${d.k === "photo" ? this.avatar({ name: l[i].name, photo: d.v }, 52) : icon(I[d.k])}<span class="t"><span class="x">${esc(newer(d, i) ? this.tx("newPhotoOf", { who: this.who(v.s.sides[1 - i].entry_id) }) : d.k === "photo" ? this.tx("photoShort") : d.k === "birthday" ? this.date(d.v) : d.k === "ibans" ? grouped(d.v) : d.v.value ?? d.v)}</span>${newer(d, i) ? `<small>${this.tx("replaces")}</small>` : ""}${d.v.type ? `<small>${esc(this.type(d.v.type))}</small>` : ""}<small class="will" hidden></small></span>${tools(d, i)}</label></div>`;
    this.$pane.innerHTML = this._top() + `<div class="in"><h2>${this.tx("acTitle")}</h2><p class="note">${this.tx("syncHint")}</p>${l.map((c) => `<div class="duo">${this.row(c, "openHere")}${this._pen(c)}</div>`).join("")}`
      + v.s.sides.map((x, i) => { const m = this._lack(x.missing); return m.length ? `<h2>${esc(this.tx(x.newer_photo ? "outdated" : "lacks", { who: this.who(x.entry_id) }))}</h2><div class="box">${m.map((d, n) => line(d, i, n)).join("")}</div>` : ""; }).join("")
      + l.filter((c) => !this.account(c.source.entry_id).can_edit).map((c) => `<p class="note">${esc(this.tx("notYours", { who: this.who(c.source.entry_id) }))}</p>`).join("") + this._choices(v, l) + `<div class="btns"><button class="btn p" data-a="copy"></button><button class="btn" data-a="close">${this.tx("cancel")}</button></div></div>`;
    const b = this.$pane.querySelector("[data-a=copy]"), num = v.num = () => {
      this.$pane.querySelectorAll(".redo[data-new]").forEach((e) => { e.hidden = !this.$pane.querySelector(`[name="dif-${e.dataset.new}"][value=new]`)?.checked; });
      const own = this.$pane.querySelectorAll(".det.gone, .det.anew, input[value=new]:checked, input[value=drop]:checked").length, n = own + this.$pane.querySelectorAll("input:checked:not([value=both]):not([value=new]):not([value=drop])").length;
      b.textContent = this.tx(own ? (n === 1 ? "apply1" : "applyN") : n === 1 ? "copy1" : "copyN", { n }); b.disabled = !n;
    };
    this.$pane.querySelector(".in").onchange = num; num(); this._assist(this.$pane.querySelector(".in"));
  }
  // Where a contact has what the other one lacks: its place in the list, 0 for a single detail, or -1
  _where(y, x, { k, v }) {
    if (k === "photo") return y.own_photo ? 0 : -1;
    if (!Array.isArray(y[k])) return y[k] ? 0 : -1;
    if (k !== "relations") return y[k].findIndex((o) => (o.value ?? o) === (v.value ?? v));
    // Relationships are named the way the other account does.
    return y[k].findIndex((o) => { const p = (o.type || "") === (v.type || "") && this.named(o.value, y.source.entry_id); return p && this.others(p).some((t) => t.source.entry_id === x.source.entry_id && t.name === v.value); });
  }
  // The fields for setting one detail anew
  _redo(k, v) {
    const f = (n, x) => `<label class="f"><span>${this.tx(n)}</span><input data-f="${n}" value="${esc(x || "")}" autocomplete="off"></label>`;
    if (k === "name") return `<div class="two">${f("given_name", v.given_name)}${f("family_name", v.family_name)}</div>`;
    if (k === "birthday") return this._bdayFields(v || "");
    if (k === "addresses") return this._addr(v);
    if (["company", "job_title", "aliases"].includes(k)) return f(k, v);
    return k === "relations" ? this._val(k, v).replace("<input ", "<input readonly ") : this._val(k, v);
  }
  // What was entered there, or null with a message if it can't be used
  _redone(e, k) {
    const bad = (m, x) => { this._say(this.tx(m, x), 6000); return null; }, get = (n) => e.querySelector(`[data-f=${n}]`).value.trim();
    if (k === "name") return get("given_name") || get("family_name") ? { given_name: get("given_name"), family_name: get("family_name") } : bad("noValue");
    if (k === "birthday") return this._bday() || bad("badDate");
    if (["company", "job_title", "aliases"].includes(k)) return get(k) || bad("noValue");
    if (k === "addresses") { const o = { value: "" }; for (const p of e.querySelectorAll("[data-p]")) o[p.dataset.p] = p.value.trim(); return ["street", "extended", "postal_code", "city", "country"].some((p) => o[p]) ? o : bad("noValue"); }
    const row = e.querySelector(".val"), x = row.children[0].value.trim(); if (!x) return bad("noValue");
    if (k === "ibans") return isIban(compact(x)) ? compact(x) : bad("ibanBad", { m: x });
    return { value: x, type: row.children[1].value };
  }
  // Remove a detail, or set it anew. Tapping again takes that back.
  _mark(el, how) {
    const e = el.closest(".det"), v = this.view, i = +e.dataset.s, d = this._lack(v.s.sides[i].missing)[+e.dataset.n], on = !e.classList.contains(how), c = e.querySelector("input[type=checkbox]"), w = e.querySelector(".will");
    e.querySelector(".redo")?.remove(); e.classList.remove("gone", "anew"); e.querySelectorAll("[aria-pressed]").forEach((b) => { b.setAttribute("aria-pressed", "false"); b.classList.remove("on"); });
    c.checked = !on; c.disabled = on; w.hidden = !on;
    if (on) {
      e.classList.add(how); el.classList.add("on"); el.setAttribute("aria-pressed", "true");
      w.textContent = how === "anew" ? this.tx("newBoth") : this.tx("goneAt", { who: this.who(v.s.sides[1 - i].entry_id) });
      if (how === "anew") { e.insertAdjacentHTML("beforeend", `<div class="redo">${this._redo(d.k, d.v)}</div>`); e.querySelector(".redo input:not([readonly]), .redo select").focus({ preventScroll: true }); }
    }
    v.num();
  }
  // What both have, but differently: one of them for both, first of all what the user's own account says
  _choices(v, l) {
    const own = this.mine(l[1]) > this.mine(l[0]) ? 1 : 0, can = l.map((c) => this.account(c.source.entry_id).can_edit), more = (k, x, t, ok) => ok ? `<label class="li"><input type="radio" name="dif-${k}" value="${x}"><span class="t">${this.tx(t)}</span></label>` : "";
    return Object.entries(v.s.differs || {}).map(([k, two]) => {
      const free = [0, 1].filter((i) => can[1 - i]);
      // Prefer the fuller one, such as "Jane Doe" over "Jane". With only one direction left, nothing is overwritten unless chosen.
      const has = (i) => k !== "photo" && fold(two[i]).split(/\s+/).every((w) => fold(two[1 - i]).split(/\s+/).includes(w)), on = free.length < 2 ? "both" : has(own) ? 1 - own : own;
      const show = (i) => k === "birthday" ? this.date(two[i]) : two[i], text = (i) => (k === "photo" ? this.avatar({ name: l[i].name, photo: two[i] }, 52) : "") + `<span class="t">${k === "photo" ? "" : esc(show(i))}<small>${esc(this.who(l[i].source.entry_id))}</small></span>`;
      return `<h2>${esc(this.tx({ name: "pName", photo: "photoShort" }[k] || k))}</h2><p class="note">${this.tx("differs")}</p><div class="box">${free.map((i) => `<label class="li"><input type="radio" name="dif-${k}" value="${i}"${i === on ? " checked" : ""}>${text(i)}</label>`).join("")}${more(k, "new", "newVal", free.length > 1 && k !== "photo")}${free.length > 1 && k !== "photo" ? `<div class="redo" data-new="${k}" hidden>${this._redo(k, k === "name" ? l[own] : two[own])}</div>` : ""}${more(k, "drop", "dropBoth", free.length > 1 && k !== "name" && (k !== "photo" || l.every((c) => c.own_photo)))}<label class="li"><input type="radio" name="dif-${k}" value="both"${on === "both" ? " checked" : ""}><span class="t">${this.tx("both")}</span></label></div>`;
    }).join("");
  }
  // Work out everything first, so that nothing is written if an entry can't be used.
  async _copy(v) {
    const q = (x) => [...this.$pane.querySelectorAll(x)], c = v.s.sides.map((x) => this.get(x.entry_id + "/" + x.contact_id)); if (c.some((x) => !x)) return this._again();
    const ch = [{}, {}], over = [false, false], photo = [null, null], plain = (z) => typeof z === "object" ? { value: z.value, type: z.type || "" } : z;
    const list = (i, k) => (ch[i][k] ||= c[i][k].map(plain)), single = (i, k, x) => { if (k === "name") Object.assign(ch[i], x); else ch[i][k] = x; over[i] = true; };
    for (const e of q("input[type=radio]:checked:not([value=both])")) {
      const k = e.name.slice(4);
      if (e.value === "new") { const x = this._redone(this.$pane.querySelector(`.redo[data-new="${k}"]`), k); if (x === null) return; single(0, k, x); single(1, k, x); }
      else if (e.value === "drop") for (const i of [0, 1]) { if (k === "photo") { photo[i] = "drop"; over[i] = true; } else single(i, k, ""); }
      else {
        const from = +e.value, i = 1 - from;
        if (k === "photo") { photo[i] = "copy"; over[i] = true; } else single(i, k, k === "name" ? { given_name: c[from].given_name, family_name: c[from].family_name } : v.s.differs[k][from]);
      }
    }
    const gone = [new Map(), new Map()];
    for (const e of q(".det")) {
      const i = +e.dataset.s, o = 1 - i, x = v.s.sides[i], { k, v: d } = this._lack(x.missing)[+e.dataset.n], drop = e.classList.contains("gone"), anew = e.classList.contains("anew");
      if (drop || anew) {
        const n = anew ? this._redone(e.querySelector(".redo"), k) : null; if (anew && n === null) return;
        if (k === "photo") { photo[o] = "drop"; over[o] = true; continue; }
        if (!Array.isArray(c[o][k])) { for (const s of [0, 1]) if (anew || c[s][k]) single(s, k, n ?? ""); continue; }
        const at = this._where(c[o], c[i], { k, v: d }), was = c[o][k][at]; if (at < 0) return this._again();
        list(o, k); over[o] = true; if (!gone[o].has(k)) gone[o].set(k, new Set()); gone[o].get(k).add(at);
        // In a relationship, only the kind is set anew. The name stays the one that each account uses.
        if (anew) { ch[o][k][at] = k === "relations" ? { value: was.value, type: n.type } : k === "addresses" ? { ...n, original: was.value } : n; gone[o].get(k).delete(at); const have = list(i, k); if (!have.some((z) => !(k === "addresses") && fold(z.value ?? z) === fold(n.value ?? n))) have.push(n); }
      } else if (e.querySelector("input[type=checkbox]").checked) {
        if (k === "photo") { photo[i] = "copy"; over[i] ||= x.newer_photo; } else if (Array.isArray(c[i][k])) list(i, k).push(typeof d === "object" ? { ...d, type: d.type || "" } : d); else ch[i][k] = d;
      }
    }
    // Only now, since taking something out moves everything after it
    for (const i of [0, 1]) for (const [k, at] of gone[i]) ch[i][k] = ch[i][k].filter((_, n) => !at.has(n));
    for (const i of [0, 1]) {
      const x = v.s.sides[i], y = v.s.sides[1 - i], to = { entry_id: x.entry_id, contact_id: x.contact_id };
      if ((over[i] || Object.keys(ch[i]).length) && !(await this._ws("save", { ...to, seen: v.seen[i], changes: ch[i], ...(over[i] ? { backup: true } : {}) }))) return this._again();
      if (photo[i] && !(await this._ws("photo", { ...to, ...(photo[i] === "drop" ? { remove: true } : { from: { entry_id: y.entry_id, contact_id: y.contact_id } }) }))) return this._again();
    }
    this._say(this.tx("saved")); this._again();
  }
  // The accounts that may be changed and don't have this person yet
  _without(c) { const have = new Set([c, ...this.others(c)].map((o) => o.source.entry_id)); return this._sugOk ? this.accounts.filter((a) => a.can_edit && !have.has(a.entry_id)) : []; }
  // Add someone from another account. What is personal, such as notes, stays where it is.
  async _adopt(c, entry_id, sure) {
    const who = this.who(entry_id);
    if (!sure && this.contacts.some((o) => o.source.entry_id === entry_id && nameKey(o.name) === nameKey(c.name))) return this._ask(this.tx("takeC"), this.tx("twice", { who, name: c.name }), this.tx("takeC"), () => this._adopt(c, entry_id, true));
    const changes = {};
    for (const k of ["given_name", "family_name", "company", "job_title", "birthday"]) if (c[k]) changes[k] = c[k];
    if (c.aliases.length) changes.aliases = c.aliases; if (c.ibans.length) changes.ibans = c.ibans;
    // Relationships to people who are in that account as well, by the name they have there
    const rel = c.relations.flatMap((r) => { const o = this.named(r.value, c.source.entry_id), there = o && this.others(o).find((x) => x.source.entry_id === entry_id); return there ? [{ value: there.name, type: r.type || "" }] : []; }); if (rel.length) changes.relations = rel;
    for (const k of ["phones", "emails", "links"]) if (c[k].length) changes[k] = c[k].map((x) => ({ value: x.value, type: x.type || "" }));
    if (c.addresses.length) changes.addresses = c.addresses.map(({ latitude, longitude, not_found, original, ...a }) => ({ ...a, type: a.type || "" }));
    if (!c.given_name && !c.family_name && !c.company && c.name) changes.given_name = c.name;
    const r = await this._ws("save", { entry_id, changes }); if (!r) return;
    const photo = !c.own_photo || (await this._ws("photo", { entry_id, contact_id: r.contact_id, from: { entry_id: c.source.entry_id, contact_id: c.id } }));
    this._say(photo ? this.tx("taken", { who }) : this.tx("noPic"), photo ? 2600 : 6000); this._openSoon(entry_id + "/" + r.contact_id); this._suggest();
  }
  // Afterwards, or when something went wrong halfway: show what is still missing.
  // Edit a contact from a list of suggestions, and come back to it afterwards
  _pen(c) { return c && this.account(c.source.entry_id).can_edit ? `<button class="ib" data-a="editHere" data-k="${esc(keyOf(c))}" aria-label="${esc(this.tx("edit") + ": " + c.name)}">${icon("pencil-outline")}</button>` : ""; }
  // What was suggested may have changed meanwhile, so ask again.
  async _return(to) {
    await new Promise((ok) => setTimeout(ok, 60)); await this._suggest();
    if (to.n === "norm") return this._go({ ...to, web: null });
    const ids = (g) => g.sides.map((x) => x.contact_id).sort().join("|"), s = this.sug.accounts.find((g) => ids(g) === ids(to.s));
    if (s) return this._go({ n: "sync", s, back: to.back });
    this._say(this.tx("alreadySame")); this._go({ n: "tidy" });
  }
  async _again() { await this._suggest(); this._go({ n: "tidy" }); }
  async _compare(entry, ids, back) {
    const r = await this._ws("merge_preview", { entry_id: entry, ids }); if (!r) return;
    this._go({ n: "merge", entry, ids, back, r, name: r.contact.id, pic: r.photos.find((p) => p.id === r.contact.id)?.id || r.photos[0]?.id });
  }
  _mergeView(v) {
    const l = v.ids.map((i) => this.get(v.entry + "/" + i)).filter(Boolean), c = v.r.contact, pic = v.r.photos.find((p) => p.id === v.pic);
    if (l.length < 2) return this._close();
    const names = l.filter((x, i) => l.findIndex((y) => y.name === x.name) === i), line = (i, x) => `<div class="li">${icon(i)}<span class="t">${esc(x)}</span></div>`;
    this.$pane.innerHTML = this._top() + `<div class="in"><h2>${this.tx("merge")}</h2>${l.map((x) => this.row(x, "")).join("").replace(/ data-a=""/g, " tabindex=-1")}
      ${names.length > 1 ? `<h2>${this.tx("whichName")}</h2><div class="opt">${names.map((x) => `<button data-a="pickName" data-i="${esc(x.id)}" class="${names.some((n) => n.id === v.name) ? (x.id === v.name ? "on" : "") : x.name === c.name ? "on" : ""}">${esc(x.name)}</button>`).join("")}</div>` : ""}
      ${v.r.photos.length > 1 ? `<h2>${this.tx("whichPhoto")}</h2><div class="opt pics">${v.r.photos.map((p) => `<button data-a="pickPic" data-i="${esc(p.id)}" class="${p.id === v.pic ? "on" : ""}" aria-label="${this.tx("whichPhoto")}">${this.avatar({ name: c.name, photo: p.photo }, 76)}</button>`).join("")}</div>` : ""}
      <h2>${this.tx("result")}</h2><div class="box"><div class="li">${this.avatar({ name: c.name, photo: pic?.photo })}<span class="t"><b>${esc(c.name)}</b>${c.company ? `<small>${esc(c.company)}</small>` : ""}</span></div>${c.phones.map((p) => line("phone-outline", p.value)).join("")}${c.emails.map((p) => line("email-outline", p.value)).join("")}${c.addresses.map((p) => line("map-marker-outline", p.value)).join("")}${c.birthday ? line("cake-variant-outline", this.date(c.birthday)) : ""}${c.note ? line("note-text-outline", c.note) : ""}</div>
      <p class="note">${this.tx("mergeHint")}</p><div class="btns"><button class="btn p" data-a="merge">${this.tx("mergeNow", { n: l.length })}</button><button class="btn" data-a="close">${this.tx("cancel")}</button></div></div>`;
  }

  // ---- actions
  async _ws(cmd, data) {
    if (this._busy) return null;
    this._busy = true; this.$root.classList.add("busy");
    try { return (await this._load(this._h.callWS({ type: `${D}/${cmd}`, ...data }), this._from)) ?? {}; } catch (e) {
      this._say(this.tx(["changed_meanwhile", "google_error"].includes(e.code) ? e.code : "failed", { m: e.message || e.code }), 6000); return null;
    } finally { this._busy = false; this.$root.classList.remove("busy"); }
  }
  _say(s, ms = 2600) { this.$toast.textContent = s; this.$toast.hidden = false; clearTimeout(this._tt); this._tt = setTimeout(() => { this.$toast.hidden = true; }, ms); }
  _dialog(html) {
    this.$over.hidden = !html; this.$over.innerHTML = html ? `<div class="veil" data-a="veil"><div class="dlg" role="dialog" aria-modal="true" tabindex="-1" data-a="stay">${html}</div></div>` : "";
    if (html) this.$over.querySelector(".dlg").focus({ preventScroll: true });
  }
  _ask(title, text, yes, run) {
    this._run = run; this._dialog(`<h2>${esc(title)}</h2>${text ? `<p class="note">${esc(text)}</p>` : ""}<div class="btns e"><button class="btn" data-a="noDialog">${this.tx("cancel")}</button><button class="btn d" data-a="yesDialog">${esc(yes)}</button></div>`);
  }
  // Ask Google for changes now. Home Assistant's own action does this through the sensor that each account has.
  async _sync(b) {
    if (this._syncing) return; this._syncing = true; b.classList.add("turn"); b.setAttribute("aria-busy", "true");
    const ids = Object.values(this._h.entities || {}).filter((e) => e.platform === D).map((e) => e.entity_id);
    try {
      if (ids.length) await this._load(this._h.callService("homeassistant", "update_entity", { entity_id: ids }).then(() => new Promise((ok) => setTimeout(ok, 700))));
      const off = ids.filter((i) => this._h.states[i]?.state === "unavailable").map((i) => this._h.states[i].attributes.friendly_name || i);
      this._say(off.length || !ids.length ? this.tx("syncFail", { who: off.join(", ") || "Google" }) : this.tx("synced"), off.length ? 6000 : 2600);
      this._suggest();
    } catch (e) { this._say(this.tx("failed", { m: e.message || e.code }), 6000); } finally { this._syncing = false; b.classList.remove("turn"); b.removeAttribute("aria-busy"); }
  }
  async _takePhoto(s) {
    const c = this.get(s.entry_id + "/" + s.contact_id);
    // Keep the photo that gets replaced, so that this can be undone
    if (c?.own_photo && !(await this._ws("save", { entry_id: s.entry_id, contact_id: s.contact_id, seen: c.updated, changes: {}, backup: true }))) return;
    if (await this._ws("photo", { entry_id: s.entry_id, contact_id: s.contact_id, from: { entry_id: s.from_entry_id, contact_id: s.from_contact_id } })) { this._say(this.tx("saved")); this._suggest(); }
  }
  async _act(a, d, el) {
    const v = this.view, c = v.k && this.get(v.k), g = this.sug.duplicates[d.i];
    if (el && !this._busy) this._from = el;
    switch (a) {
      case "menu": return this.dispatchEvent(new CustomEvent("hass-toggle-menu", { bubbles: true, composed: true }));
      case "retry": this._subscribe(); return this._list();
      case "refresh": return this._sync(el);
      case "filter": this.filter = this.filter === d.f ? "" : d.f; return this._list();
      case "open":
        if (this._dirty) return this._ask(this.tx("discard"), "", this.tx("yes"), () => { this._dirty = false; this._act("open", d); });
        return this._go({ n: "contact", k: d.k });
      case "openBack": return this._go({ n: "contact", k: d.k, back: { n: "tidy" } });
      case "close": return this._close();
      case "add": return this._dirty ? null : this._go({ n: "edit" });
      case "openHere": return this._go({ n: "contact", k: d.k, back: v });
      case "editHere": return this._go({ n: "edit", k: d.k, back: v });
      case "edit": return this._go({ n: "edit", k: v.k, back: v });
      case "save": return this._save();
      case "twin": return this._go({ n: "contact", k: d.k, back: v.back });
      case "share": return this._share(this.get(d.k), d.k === v.k ? null : c);
      case "move": return this._doMove();
      case "noMove": this._dialog(); return this._move.next();
      case "noHome": this._dialog(); return this._home.next();
      case "takeHome": return this._takeHome();
      case "paypal": return this._copyText(d.m, "ppCopied", "ppType");
      case "copyIban": return this._copyText(d.m, "ibanCopied", "failed");
      case "place": return this._place(el);
      case "company": { const r = el.closest(".co"); r.children[0].value = d.n; r.querySelector(".hints").innerHTML = ""; this._dirty = true; this.$pane.querySelector("[name=job_title]").focus({ preventScroll: true }); return; }
      case "hint": { const r = el.closest(".val"); r.children[0].value = d.n; r.querySelector("select").focus({ preventScroll: true }); r.querySelector(".hints").innerHTML = ""; this._dirty = true; return; }
      case "openRel": return this._go({ n: "contact", k: d.k, back: v });
      case "noBday": for (const n of ["bd", "bm", "by"]) { const e = this.$pane.querySelector(`[name=${n}]`); e.value = ""; e.dispatchEvent(new Event("input", { bubbles: true })); } return;
      case "addVal": { const l = this.$pane.querySelector(`[data-l=${d.f}]`); l.insertAdjacentHTML("beforeend", d.f === "addresses" ? this._addr() : this._val(d.f)); return l.lastElementChild.querySelector("input").focus(); }
      case "addKin": { const l = this.$pane.querySelector("[data-l=relations]"), box = el.parentElement; l.insertAdjacentHTML("beforeend", this._val("relations", { value: d.n, type: d.f })); el.remove(); if (!box.querySelector("button")) box.remove(); this._dirty = true; return; }
      case "tidy": return this._dirty ? null : this._go({ n: "tidy" });
      case "norm": return this._go({ n: "norm", e: d.e, kind: d.f, back: { n: "tidy" } });
      case "normApply": return this._normApply(v);
      case "normWeb": return this._normWeb(v);
      case "normLeave": return this._normLeave(v);
      case "openLeave": if (await this._ws("address_ignore", { entry_id: v.e, keys: [d.n] })) { await this._suggest(); if (this.view === v) this._show(); } return;
      case "compare": return this._compare(g.entry_id, g.ids, { n: "tidy" });
      case "dismiss": if (await this._ws("dismiss", { entry_id: g.entry_id, ids: g.ids })) this._suggest(); return;
      case "pickName": { const r = await this._ws("merge_preview", { entry_id: v.entry, ids: v.ids, name_from: d.i }); if (r) { v.r = r; v.name = d.i; this._show(); } return; }
      case "pickPic": v.pic = d.i; return this._show();
      case "merge": { const r = await this._ws("merge", { entry_id: v.entry, ids: v.ids, seen: v.r.seen, name_from: v.name, ...(v.pic ? { photo_from: v.pic } : {}) }); if (r) { this._say(this.tx("merged")); this._openSoon(v.entry + "/" + r.contact_id); this._suggest(); } return; }
      case "sync": return this._go({ n: "sync", s: this.sug.accounts[d.i], back: { n: "tidy" } });
      case "keep": case "notSame": {
        const s = this.sug.accounts[d.i], entry_id = s.sides.find((x) => this.account(x.entry_id).can_edit).entry_id;
        if (await (a === "keep" ? this._ws("ignore", { entry_id, key: s.ignore }) : this._ws("dismiss", { entry_id, ids: s.sides.map((x) => x.contact_id) }))) this._suggest(); return;
      }
      case "copy": return this._copy(v);
      case "drop": return this._mark(el, "gone");
      case "redo": return this._mark(el, "anew");
      case "mergeWith": return this._go({ n: "pick", k: v.k, back: v });
      case "picked": return this._link(this.get(v.k), this.get(d.k));
      case "undo": if (await this._ws("undo", { entry_id: d.e, backup_id: d.u })) { this._say(this.tx("undone")); this._suggest(); } return;
      case "askDelete": return this._ask(this.tx("askDelete", { who: c.name }), this.tx("askDeleteHint"), this.tx("remove"), async () => { if (await this._ws("delete", { entry_id: c.source.entry_id, contact_id: c.id })) { this._say(this.tx("deleted")); if (this.view.k === v.k) this._close(); this._suggest(); } });
      case "photo": return this._photoDialog(c);
      case "adopt": return this._adopt(c, d.e);
      case "takePhoto": return this._takePhoto(d.i ? this.sug.photos[d.i] : this.sug.photos.find((s) => s.contact_id === c.id && s.entry_id === c.source.entry_id));
      case "pickFile": return this.$over.querySelector("input").click();
      case "removePhoto": this._dialog(); if (await this._ws("photo", { entry_id: c.source.entry_id, contact_id: c.id, remove: true })) this._say(this.tx("saved")); return;
      case "usePhoto": { const data = this._crop.toDataURL("image/jpeg", 0.9).split(",")[1]; if (await this._ws("photo", { entry_id: c.source.entry_id, contact_id: c.id, data })) { this._dialog(); this._say(this.tx("saved")); } return; }
      case "yesDialog": { const r = this._run; this._dialog(); return r?.(); }
      case "veil": case "noDialog": return this._dialog();
      case "dropVal": this._dirty = true; return el.parentElement.remove();
      case "stay": return;
    }
  }
  _photoDialog(c) {
    const same = this.sug.photos.find((s) => s.contact_id === c.id && s.entry_id === c.source.entry_id);
    this._dialog(`<h2>${this.tx("photo")}</h2><p class="note">${this.tx("pickHint")}</p><input type="file" accept="image/*" hidden><button class="btn p w" data-a="pickFile">${icon("image-search-outline")}${this.tx("pick")}</button>${same ? `<button class="btn w" data-a="takePhoto">${this.tx("from", { who: esc(this.who(same.from_entry_id)) })}</button>` : ""}${c.own_photo ? `<button class="btn d w" data-a="removePhoto">${this.tx("removePhoto")}</button>` : ""}<button class="btn w" data-a="noDialog">${this.tx("cancel")}</button>`);
    this.$over.querySelector("input").onchange = async (e) => {
      const f = e.target.files[0]; if (!f) return;
      let img; try { img = await this._load(createImageBitmap(f, { imageOrientation: "from-image" }), this.$over.querySelector("[data-a=pickFile]")); } catch (x) { return this._say(this.tx("badPhoto")); }
      this._cropDialog(img);
    };
  }
  _cropDialog(img) {
    this._dialog(`<h2>${this.tx("crop")}</h2><div class="crop"><canvas width="720" height="720"></canvas></div><input type="range" min="1" max="5" step="0.01" value="1" aria-label="${this.tx("zoom")}"><div class="btns e"><button class="btn" data-a="noDialog">${this.tx("cancel")}</button><button class="btn p" data-a="usePhoto">${this.tx("take")}</button></div>`);
    const cv = (this._crop = this.$over.querySelector("canvas")), g = cv.getContext("2d"), r = this.$over.querySelector("input"), min = 720 / Math.min(img.width, img.height);
    let z = 1, x = 360, y = img.height > img.width ? (img.height * min) / 2 * 0.8 + 72 : 360;
    const draw = () => {
      const w = img.width * min * z, h = img.height * min * z; x = Math.min(w / 2, Math.max(720 - w / 2, x)); y = Math.min(h / 2, Math.max(720 - h / 2, y));
      g.fillStyle = "#fff"; g.fillRect(0, 0, 720, 720); g.imageSmoothingQuality = "high"; g.drawImage(img, x - w / 2, y - h / 2, w, h);
    };
    // Zoom around a point of the picture, which stays where it is
    const zoom = (n, cx = 360, cy = 360) => { n = Math.min(5, Math.max(1, n)); x = cx + ((x - cx) * n) / z; y = cy + ((y - cy) * n) / z; z = n; r.value = z; draw(); };
    const box = cv.parentElement, spot = (e) => { const b = box.getBoundingClientRect(), k = 720 / b.width; return [(e.clientX - b.left) * k, (e.clientY - b.top) * k]; };
    r.oninput = () => zoom(+r.value);
    // Fingers: each event lists the ones that are really there, so one that was lifted unnoticed can't get in the way.
    const hand = (e) => { const l = [...e.targetTouches].slice(0, 2).map(spot), [a, b = a] = l; return l.length ? { n: l.length, x: (a[0] + b[0]) / 2, y: (a[1] + b[1]) / 2, gap: Math.hypot(a[0] - b[0], a[1] - b[1]) } : null; };
    let was = null;
    for (const t of ["touchstart", "touchend", "touchcancel"]) box.addEventListener(t, (e) => { if (e.cancelable) e.preventDefault(); was = hand(e); }, { passive: false });
    box.addEventListener("touchmove", (e) => {
      if (e.cancelable) e.preventDefault(); const now = hand(e);
      if (now && was?.n === now.n) { x += now.x - was.x; y += now.y - was.y; if (now.n === 2 && was.gap) zoom((z * now.gap) / was.gap, now.x, now.y); else draw(); }
      was = now;
    }, { passive: false });
    // Mouse and pen
    let from = null;
    box.onpointerdown = (e) => { if (e.pointerType !== "touch") { box.setPointerCapture(e.pointerId); from = spot(e); } };
    box.onpointerup = box.onpointercancel = () => { from = null; };
    box.onpointermove = (e) => { if (e.pointerType === "touch" || !from || !e.buttons) return; const p = spot(e); x += p[0] - from[0]; y += p[1] - from[1]; from = p; draw(); };
    box.addEventListener("wheel", (e) => { e.preventDefault(); zoom(z * (e.deltaY < 0 ? 1.1 : 0.9), ...spot(e)); }, { passive: false });
    draw();
  }
}
if (!customElements.get("google-contacts-sync-panel")) customElements.define("google-contacts-sync-panel", ContactsPanel);
