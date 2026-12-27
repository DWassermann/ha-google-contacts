# Protecting `main` and releases

GitHub doesn't read these rules from the repository. The owner imports them once: **Settings > Rules > Rulesets > New ruleset > Import a ruleset**, one file at a time.

| File | Effect |
| --- | --- |
| [`main-owner-only.json`](../.github/rulesets/main-owner-only.json) | Only the owner can change `main`, also by merging |
| [`main-checked.json`](../.github/rulesets/main-checked.json) | Changes only through a pull request whose checks have passed, also for the owner. No force push, no deletion |
| [`version-tags.json`](../.github/rulesets/version-tags.json) | A published version tag can't be moved or deleted |

Also turn on, under **Settings**:

- **Advanced Security**: *Private vulnerability reporting*, *Dependabot alerts* and *Dependabot security updates*
- **General > Releases**: *Enable release immutability*, so that nobody can swap the files of a release
- **Actions > General**: *Read repository contents and packages permissions* for workflows, and approval for all external contributors
