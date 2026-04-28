# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

Python is installed via the Microsoft Store, so scripts are not on PATH. Always use the `python -m` prefix:

```powershell
# Install dependencies (first time)
python -m pip install playwright pytest pytest-playwright python-dotenv pytest-html
python -m playwright install chromium

# Run all tests
python -m pytest

# Run only smoke tests (fast, ~4 tests)
python -m pytest -m smoke

# Run a single test file
python -m pytest tests/master/test_items.py

# Run a single test by name
python -m pytest -k "test_add_record_successfully"

# Run headless (for CI or faster local runs)
python -m pytest --headed=false

# Debug with slow motion (ms between actions)
python -m pytest --slowmo=500 tests/master/test_items.py

# View a Playwright trace after failure
python -m playwright show-trace "test-results/<test-folder>/trace.zip"
```

Reports land in `reports/report.html`. Screenshots, videos, and traces on failure go to `test-results/`.

## Environment Setup

The app uses SSO + MFA — credentials are never stored. Instead, log in manually once to create a saved session:

```powershell
# Step 1 — run once before first test run (and again when session expires)
python setup_auth.py
# A browser opens → complete SSO + MFA manually → browser closes automatically
# Saves session to auth-state.json

# Step 2 — run tests normally
python -m pytest
```

`.env` only needs the base URL and behaviour settings (no username/password):

```ini
BASE_URL=https://dev1-web.molace-pcc.net
HEADLESS=false
SLOW_MO=0
DEFAULT_TIMEOUT=30000
AUTH_STATE_FILE=auth-state.json
```

`auth-state.json` is gitignored — never commit it. Re-run `setup_auth.py` when tests start failing with session/redirect errors.

## Architecture

### Three-layer design

```
Test (tests/)
  └─ Page Object (pages/)        ← one class per ERP screen
       └─ Component (components/) ← reusable UI widgets
            └─ BasePage (pages/base_page.py) ← ERP wait helpers
```

**Components** are the scalability layer — they are instantiated inside page objects, not used directly in tests. A page object composes whichever components its screen needs.

### Adding a new master screen (CRUD)

1. Create `pages/master/<screen>_page.py` inheriting `MasterScreenPage`
2. Override `URL`, `TABLE_SELECTOR`, `ADD_BTN_SELECTOR`, and `FORM_FIELDS`
3. Add the URL path to `utils/url_map.py`
4. Add an `<screen>_page` fixture to `conftest.py`
5. Create `tests/master/test_<screen>.py` — copy `test_items.py` as the template

No logic needs to change — only selectors.

### Adding a complex screen (tabs, child grids, multi-step)

Compose from `components/`: `TabPanel` for tab switching, `ChildGrid` for nested line grids, `ModalForm` for add/edit forms. See `pages/complex/order_page.py` as the reference pattern.

### Key files

| File | Purpose |
|---|---|
| `pages/base_page.py` | All ERP wait helpers — loading overlays, AJAX spinners, toasts, modals, confirm dialogs |
| `pages/master/master_screen_page.py` | Generic CRUD base class; composes `DataTable` + `ModalForm` + `ConfirmDialog` + `Toast` |
| `components/data_table.py` | Table search, sort, pagination, and row-level action clicks |
| `components/modal_form.py` | Modal/drawer open/close, field filling, save/cancel, validation assertions |
| `components/confirm_dialog.py` | Custom HTML dialogs and browser-native `window.confirm()` |
| `utils/url_map.py` | Central registry of all ERP screen paths — never hardcode URLs in tests |
| `utils/test_data.py` | `unique_name()` / `unique_code()` generators — always use these for test data |
| `conftest.py` | Session-scoped auth state (login once, cache to file) + per-test isolated contexts |

### Auth strategy

The app uses SSO + MFA so login cannot be automated. Instead:

1. `python setup_auth.py` — opens a real browser, you complete SSO + MFA manually, session is saved to `auth-state.json`
2. `conftest.py` loads `auth-state.json` at the start of every test run (session-scoped `auth_state` fixture)
3. Each test gets a **fresh isolated browser context** restored from that saved state — no shared state between tests, no repeated logins

When `auth-state.json` is missing, pytest exits immediately with instructions to run `setup_auth.py`. Re-run it whenever the SSO session expires.

### Selector update workflow

All selectors ship as multi-candidate CSS strings (placeholders). When a screen is first automated:
1. Open the ERP in Chrome DevTools (F12)
2. Prefer `data-testid` > `id` > `name` attr > `aria-label` > stable CSS class
3. Replace the placeholder string in the relevant page class or component
4. If the delete confirmation is a browser `window.confirm()`, use `ConfirmDialog(page, native_confirm=True)`

### Test data isolation

Every test generates uuid-based unique names via `unique_name()` / `unique_code()`. Tests create their own data and clean it up in teardown (autouse fixtures with `yield`). Tests do not depend on pre-existing database state.
