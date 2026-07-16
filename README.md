This scenario covers a key user flow: adding an app, which is the starting point for monitoring it in AppFollow. It is critical and was selected for automation because a failure at this step blocks the service’s core value: the user cannot add the app they need or receive its data.

## What the test covers

`tests/test_watch_apps.py` runs the same scenario for every source in `data/sources.py`:

1. Log in to AppFollow.
2. Open **My apps & competitors**.
3. Select a source.
4. Search for `clock`.
5. Add the first search result.
6. Return to the apps page, and assert that the added app is visible.
7. Remove test apps during fixture cleanup.

## Setup and run

Requirements: Python 3.14+, [uv](https://docs.astral.sh/uv/), and an AppFollow account with access to the target workspace.

```bash
uv sync --dev
uv run playwright install chromium
cp .env.example .env
```

Set these values in `.env`:

```dotenv
APPFOLLOW_EMAIL=your-email
APPFOLLOW_PASSWORD=your-password
# Optional; defaults to https://watch.appfollow.io
APPFOLLOW_BASE_URL=https://watch.appfollow.io
```

Run the suite headlessly:

```bash
uv run python -m pytest -q
```

Run with a visible browser while debugging:

```bash
uv run python -m pytest -q --headed --slowmo 250
```

## Test report

To generate evidence for a successful run, use:

```bash
mkdir -p reports
set -o pipefail
uv run python -m pytest -q \
  --html=reports/test-report.html \
  --self-contained-html \
  2>&1 | tee reports/pytest-output.txt
```

The HTML report contains the test status, the selected source, search query, added app name, visibility result, and a screenshot of the final app list for every case.

## What I would add with more time

- Cover every supported app source, not only the sources included in this test task.
- Verify that a user can add apps up to the limit allowed by their subscription plan, and that the product shows a clear message when the limit is reached.
- Cover the main controls on the app page: removing an app, adding it to favourites, and enabling or disabling monitoring.
- Test other critical flows: subscription changes, payment, and app search. For search, I would check that apps are returned from the selected source and for the selected country.
- Add negative scenarios: duplicate apps, no search results, unavailable sources, and failed cleanup.
- Make the suite faster by separating stable UI checks from live E2E tests and parallelising isolated cases where it is safe to do so.
- Collect Playwright traces, screenshots, and videos when a test fails to make failures easier to investigate.
