# Security

## Reporting a vulnerability

Please don't open a public issue. Use [**Report a vulnerability**](https://github.com/DWassermann/ha-google-contacts/security/advisories/new) on the Security tab. Describe what an attacker could do and how to reproduce it, and leave out real contacts, tokens and client secrets.

This is a private project without guaranteed response times. Fixes are made for the latest release only.

## What is protected, and how

- Changing contacts needs an administrator, or a user whose person the account is set for or shared with. Reading is open to every signed-in user of your Home Assistant.
- Tokens are kept by Home Assistant. They go only to Google and are never logged.
- Contact data is untrusted: the contacts page escapes it and opens only web, phone, text and mail links.
- There are no Python dependencies besides Home Assistant, and the page loads no code from other servers.

## Checks

Every pull request, every push to `main` and a weekly run go through CodeQL, Bandit, zizmor (for the workflows) and the project's own tests in [`tests/test_security.py`](tests/test_security.py). They check, among other things, that every command that writes is refused to other users, that nothing personal reaches logs, states or diagnostics, that the code contacts only known hosts, and that no secrets are in the repository.

Automatic checks find many problems, but not all of them.
