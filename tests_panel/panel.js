// A small imitation of Home Assistant around the contacts page. All people are made up.
() => {
  const accounts = [
    { entry_id: "a", account: "jane@example.com", person: "person.jane", can_edit: true, address_search: true, country: "DE" },
    { entry_id: "b", account: "joe@example.com", person: null, can_edit: false, country: "DE" },
  ];
  const contact = (id, entry, given, family, more = {}) => ({
    id: "people/c" + id, updated: "t" + id, name: `${given} ${family}`.trim(), given_name: given, family_name: family,
    nickname: "", aliases: [], company: "", job_title: "", emails: [], phones: [], links: [], relations: [], addresses: [], ibans: [],
    birthday: null, note: "", labels: [], photo: null, own_photo: false,
    source: { entry_id: entry, account: entry === "a" ? "jane@example.com" : "joe@example.com", person: null }, ...more,
  });
  const evil = `<img src=x onerror="window.hacked=1">`;
  window.contacts = [
    contact(1, "a", "Erika", "Muster", { phones: [{ value: "0171 1234567", type: "mobile" }], aliases: ["Eri", "Rike"], note: "private" }),
    contact(2, "b", "Max", "Beispiel", {
      company: "Beispiel GmbH", phones: [{ value: "030 5555555", type: "home" }], birthday: "1980-02-03", aliases: ["Maxi"], relations: [{ value: "Eri", type: "friend" }], note: "Joe's note", labels: ["Joe's label"],
      addresses: [{ value: "Weg 1, 12345 Ort", type: "home", street: "Weg 1", postal_code: "12345", city: "Ort", latitude: 1, longitude: 2 }],
      photo: "https://photos.test/2=s100", own_photo: true,
    }),
    contact(3, "a", evil, evil, {
      nickname: evil, aliases: [evil], company: evil, job_title: evil, note: evil, labels: [evil],
      phones: [{ value: evil, type: evil }], emails: [{ value: `"${evil}`, type: evil }],
      addresses: [{ value: evil, type: evil }], relations: [{ value: evil, type: evil }],
      links: [{ value: "javascript:window.hacked=1", type: "" }, { value: "data:text/html,x", type: "" }],
      photo: `https://photos.test/"onload="window.hacked=1`,
    }),
  ];
  window.calls = [];
  window.delay = 0;
  let send;
  const push = () => send({ contacts: window.contacts, accounts, version: window.version || "1" });
  Object.assign(window, { contact, push, accounts });
  const hass = {
    language: "en", user: { id: "1" }, entities: {},
    states: { "person.jane": { attributes: { friendly_name: "Jane", user_id: "1" } } },
    callService: async () => {},
    connection: { subscribeMessage: async (callback) => { send = callback; setTimeout(push, 10); return () => {}; } },
    callWS: async (message) => {
      window.calls.push(message);
      await new Promise((done) => setTimeout(done, window.delay));
      const command = message.type.split("/")[1];
      if (command === "suggestions") return { same: window.same || [], identical: window.identical || [], duplicates: window.dups || [], photos: [], accounts: window.pairs || [], undo: window.undo || [], addresses: window.addresses || [], phones: window.phones || [], relations: window.kin || [] };
      if (window.fail === command) throw { code: "google_error", message: "no" };
      if (command === "link") {
        const sides = message.ids.map((id) => window.contacts.find((c) => c.id === id)).map((c) => ({ entry_id: c.source.entry_id, contact_id: c.id, missing: c.source.entry_id === "a" ? { company: "Beispiel GmbH" } : {}, newer_photo: false }));
        if (sides[0].entry_id === sides[1].entry_id) window.dups = [{ entry_id: "a", ids: message.ids, score: 2, reasons: ["chosen"] }]; else window.pairs = [{ score: 2, reasons: ["chosen"], differs: {}, ignore: "x", sides }];
      }
      if (command === "merge_preview") return { contact: window.contacts.find((c) => c.id === message.ids[0]), photos: [], seen: {} };
      if (command === "address_search") return window.online || [];
      if (command === "address_complete") return window.completed;
      if (command === "address_apply") return { done: new Set(message.items.map((i) => i.contact_id)).size, skipped: 0 };
      if (command === "save") {
        let c = window.contacts.find((x) => x.id === message.contact_id);
        if (!c) window.contacts = [...window.contacts, (c = contact(100 + window.contacts.length, "a", "", ""))];
        Object.assign(c, message.changes);
        c.name = `${c.given_name} ${c.family_name}`.trim();
        setTimeout(push, 10);
        return { contact_id: c.id };
      }
      return null;
    },
  };
  const page = document.createElement("google-contacts-sync-panel");
  page.hass = hass;
  document.body.append(page);
}
