# Task 04: Test and package demo (simulated field service booking)
All data is synthetic practice data.

## Run
Open `output/index.html` in a browser. No install or internet needed.

## Retest
`pip install playwright && playwright install chromium`, then `python tests/run_tests.py`.
`python build.py` regenerates the page from `input/practice-data.csv`.

## Workflow (original to output)
input/practice-data.csv (24 records, 5 fields) -> build.py embeds it -> output/index.html -> tests -> output/validation-results.csv + evidence/

## Tools
HTML, CSS, JavaScript, Python, Playwright (Chromium).

## Baseline
Rebuilt as a small baseline from the supplied input, as the Learning Guide allows when earlier output is not used.

## Assumptions and decisions
- New bookings start as `pending`; `open` and `pending` count as active.
- A technician cannot take a new booking in a slot where they have an active one.
- Services, slots and technicians are limited to values in the supplied data.
- Offline bookings are queued in localStorage and revalidated at sync; failures stay queued.
- Original records are not changed or "corrected".

## Defects found by testing and fixed
- T02: the form kept the previous selections after booking/reset, so an "empty" submit created a booking. The form is now cleared.
- T07: after reload, the queue synced but the screen showed old counts. Sync now runs before display.
First-run log: `evidence/test-log-before-fix.txt`.

## Limitations
- No date field, so slots are treated as one day. The supplied data already has repeated active technician/slot pairs; the rule applies only to new bookings.
- No server: data stays in one browser, and sync is simulated.
- Offline means the toggle or the browser's offline event. The page is not a PWA.
- Tested in headless Chromium at phone width, not on a physical phone.
- A queued booking that fails sync has no edit or delete button (use Reset).
