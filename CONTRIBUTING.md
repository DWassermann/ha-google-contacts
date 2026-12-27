# Contributing

Bug reports and pull requests are welcome. Please never include real contacts: every person in the tests is made up.

## Tests

```sh
pip install -r requirements_test.txt
pytest --cov               # integration and security, at least 95 % coverage

# The contacts page in a real browser, in an environment of its own
pip install -r requirements_panel.txt
playwright install chromium
pytest -c tests_panel/pytest.ini tests_panel
ruff check . && ruff format --check .
```

## Changes

1. Open a pull request against `main`. Only the owner can merge it, and only when all checks pass.
2. Translate new texts in `strings.json`, `translations/` and `panel.js`, in English and German.
3. By contributing, you agree that your work is licensed under the [Apache License 2.0](LICENSE).

## Releases

A release is made only from `main`. To make one, raise `version` in `manifest.json` in a pull request. After the merge, the **Release** workflow runs all tests and publishes the version with a checksum. A release made from anywhere else is turned back into a draft.

The protection of `main` and of version tags is described in [docs/branch-protection.md](docs/branch-protection.md).
