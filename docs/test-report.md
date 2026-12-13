# Test report

Run on 13 Dec 2026 against commit `e5fdfed` and later docs-only commits.
Full output, with every test name, is in
[`test-report/backend.txt`](test-report/backend.txt) and
[`test-report/frontend.txt`](test-report/frontend.txt).

| Suite | Tests | Result | Line coverage | Branch coverage | Time |
| --- | --- | --- | --- | --- | --- |
| Backend (pytest) | 193 | all passed | 99% (674 / 679) | 94% (79 / 84) | 3.8 s |
| Frontend (Vitest + React Testing Library) | 63 | all passed | 95.9% (396 / 413) | 87.2% (326 / 374) | 2.1 s |

Environment: macOS, Python 3.11.9, Node 24.12.0. The backend suite runs on
SQLite; see [Postgres](#postgres) for the opt-in run against Postgres.

## How to run

```bash
# Backend, from backend/ with the virtualenv active
pip install -r requirements-dev.txt
pytest                      # all tests
pytest --cov                # with line and branch coverage

# Frontend, from frontend/
npm install
npm test                    # all tests
npm run coverage            # with coverage
```

## How the tests were written

Every feature went red → green → refactor, each step its own commit
(`test:` → `feat:` → `refactor:`), so `git log` shows the failing test before
the code that made it pass. The backend tests drive the real FastAPI app
through `TestClient` against a fresh SQLite file per test. Time-dependent
rules ("has the event started?") use an injected clock. The frontend tests
render the whole app in a router, stub `fetch`, and assert on what a user sees
and on the exact requests sent.

## The brief's rules and where they are tested

| Rule | Tests |
| --- | --- |
| Register and log in; JWT on protected routes | `test_auth_register.py`, `test_auth_login.py`, `test_auth_protection.py` (missing, invalid and expired tokens → 401) |
| Create, update, delete and add seats are admin-only | `test_auth_protection.py::test_admin_only_route_rejects_a_regular_user_with_403`, parametrized over all four routes |
| Event code is unique | `test_events_create.py::test_create_event_with_duplicate_code_is_rejected_with_409`, `…differing_only_in_case_or_whitespace…`, `test_events_update.py::test_update_to_another_events_code_is_rejected_with_409`, `…keeping_the_events_own_code_is_not_a_conflict` |
| Search by name, venue, category, date range, price range | `test_events_search.py` (partial and case-insensitive text, inclusive ranges, past events excluded, `from > to` → 422) |
| Tickets are an integer from 1 to the seats left; invalid requests leave seats unchanged | `test_bookings_book.py::test_booking_with_invalid_ticket_count_is_rejected_with_422` (0, negative, decimal, string, missing; each checks the seat count afterwards), `…more_tickets_than_seats_left_is_rejected_with_409`, `…exactly_the_seats_left_succeeds` |
| No booking once the event has started | `test_bookings_book.py::test_booking_an_event_that_has_started_is_rejected_with_409` |
| A booking stores user, event, tickets, total price at booking time, booked-at and status | `test_bookings_book.py::test_user_books_tickets`, `…total_keeps_the_price_at_the_time_of_booking` (the admin changes the price afterwards; the total does not move) |
| Bookings never oversell | `test_bookings_concurrency.py::test_concurrent_bookings_never_oversell`: 10 threads start together for 5 seats; exactly 5 get 201, 5 get 409, no 500s, 0 seats left, 5 rows in the table |
| My bookings shows only my own, newest first | `test_bookings_mine.py` (two users; neither sees the other's bookings) |
| Only the owner cancels, only before the event starts, never twice; seats come back | `test_bookings_cancel.py`: someone else (admin included) → 403, started → 409, second cancel → 409 with seats returned once, success returns the seats |
| An event with bookings cannot be deleted | `test_events_delete.py::test_delete_of_an_event_with_any_booking_is_rejected_with_409` |
| UI: Book is disabled when sold out or started | `events.test.tsx`: "disables booking for a sold-out event", "…for an event that has already started" |
| UI: Cancel only on cancellable bookings | `bookings.test.tsx`: "offers Cancel only on confirmed bookings of events that have not started" |
| UI: the API's errors reach the user | `errors.test.ts`; `events.test.tsx` (409 inside the book modal), `admin.test.tsx` (duplicate code on the Code field, delete refused in the dialog), `auth.test.tsx` (422 under the field) |

## Backend tests by file

| File | Tests |
| --- | --- |
| `integration/test_auth_register.py` | 30 |
| `integration/test_events_create.py` | 21 |
| `integration/test_auth_login.py` | 17 |
| `integration/test_events_update.py` | 17 |
| `integration/test_seed_admin.py` | 16 |
| `integration/test_auth_protection.py` | 14 |
| `integration/test_bookings_book.py` | 12 |
| `integration/test_events_search.py` | 11 |
| `unit/test_auth_service.py` | 9 |
| `integration/test_events_add_seats.py` | 7 |
| `unit/test_unique_violations.py` | 7 |
| `integration/test_bookings_cancel.py` | 6 |
| `integration/test_configuration.py` | 6 |
| `integration/test_cors.py` | 4 |
| `integration/test_events_delete.py` | 4 |
| `integration/test_bookings_mine.py` | 2 |
| `integration/test_user_repository.py` | 2 |
| `unit/test_config.py` | 2 |
| `integration/test_bookings_concurrency.py` | 1 |
| `integration/test_event_repository.py` | 1 |
| `integration/test_events_list.py` | 1 |
| `integration/test_health.py` | 1 |
| `unit/test_error_handlers.py` | 1 |
| `unit/test_password_hasher.py` | 1 |
| **Total** | **193** |

Parametrized cases count one each.

## Frontend tests by file

| File | Tests | Covers |
| --- | --- | --- |
| `pages/events.test.tsx` | 9 | event cards, Book rules, search filters, book modal (stepper, total, confirm, 409) |
| `pages/admin.test.tsx` | 8 | admin-only route, create, duplicate code, 422s, edit, add seats, delete, delete refused |
| `api/errors.test.ts` | 8 | reading `{"detail": ...}` as a string, a 422 list, or anything else |
| `api/client.test.ts` | 7 | Bearer token, JSON body, 204, `ApiError`, network failure, 401 sign-out |
| `pages/auth.test.tsx` | 7 | login redirect, wrong password, sign out, phone account menu, register, field errors |
| `lib/money.test.ts` | 7 | paise to `₹` with Indian grouping, `FREE` |
| `pages/bookings.test.tsx` | 6 | booking rows, Cancel rule, confirm and keep, refused cancel, empty state |
| `auth/session.test.ts` | 6 | reading role and expiry from the token, expired and malformed tokens |
| `lib/dates.test.ts` | 5 | `datetime-local` → ISO with the local offset in UTC, India and New York (both sides of DST) |
| **Total** | **63** | |

## What the tests do not reach

Backend, 5 lines:

- `app/db.py:20`: the non-SQLite engine. Exercised by the Postgres run below.
- `app/services/booking_service.py:36`: a second cancel that wins the race
  between the status check and the conditional update. The conditional update
  makes the outcome safe; forcing the interleaving would need test hooks in the
  service.
- `app/repositories/event_repository.py:112`: re-raising an integrity error
  that is not the unique code.
- `app/api/error_handlers.py:42`: a domain error with no HTTP mapping. A unit
  test instead checks that every domain error has a mapping.
- `app/seed_admin.py:81`: the `__main__` line. `test_seed_admin.py` runs the
  real `python -m app.seed_admin` in a subprocess, which coverage does not
  measure.

Frontend: the lowest file is `components/Modal.tsx` (64% of lines). Escape,
the backdrop, focus on open and returning focus are used by the tests; the
Tab-key focus trap is not, because jsdom does not move focus on Tab. It was
checked by hand in Chrome.

## Postgres

The suite runs on SQLite. Two behaviours differ on Postgres: how a unique
violation is reported (by constraint name, not message), and how concurrent
writers are serialized. `tests/postgres/test_postgres.py` covers them against
a real Postgres. It's skipped unless `TEST_POSTGRES_URL` is set, and each test
runs in a temporary schema that is dropped afterwards.

| Test | What it proves on Postgres |
| --- | --- |
| `test_duplicate_email_raced_past_the_service_is_still_a_409_error` | `uq_users_email` is recognised by constraint name → `EmailAlreadyRegisteredError` |
| `test_duplicate_code_raced_past_the_service_is_still_a_409_error` | `uq_events_code` likewise → `EventCodeAlreadyExistsError` |
| `test_concurrent_bookings_never_oversell` | 10 parallel requests for 5 seats: five 201s, five 409s, 0 seats left, 5 bookings |
| `test_book_search_and_cancel_end_to_end` | time zones round-trip (`+05:30` in, `Z` out), `ILIKE` search, booking and cancel move the seats |

| Run | Postgres | Result |
| --- | --- | --- |
| Local, 13 Dec 2026 | 14 (Homebrew, throwaway server) | 4 passed |
| Render, 13 Dec 2026 | Render free Postgres, External URL, run from a laptop (Python 3.11.9) | 4 passed in 33.4 s; no `kata_test_` schemas left, demo accounts intact |

The seed script was also run once against that local server through a
`postgres://` URL, to check the URL conversion end to end.

## Live smoke test

Run on 13 Dec 2026 against https://event-booking-kata.vercel.app and
https://event-booking-kata.onrender.com. It drove headless Chrome through the
real UI, with real logins and no injected tokens, and cross-checked the
results through the API.

| Check | Result |
| --- | --- |
| `GET /api/health` | 200 `{"status":"ok"}` |
| CORS preflight from the Vercel origin | allowed; another origin gets no `Access-Control-Allow-Origin` |
| Demo logins (admin and user); wrong password | both return tokens with the right role; 401 |
| Deep links `/`, `/events`, `/bookings`, `/admin` on Vercel | 200 (SPA rewrite) |
| Opening `/bookings` signed out → login → back to `/bookings` | works |
| Admin creates an event in the form at 19:00 in India | stored as `13:30Z`, shown as 19:00 |
| Admin creates `ROCK-01 ` again | 409 shown on the Code field, form kept |
| Admin adds 50 seats | 350 → 400 |
| Admin deletes an event with no bookings | gone |
| User books 2 tickets for Rock Night | BOOKED, ₹3,000.00; seats 120 → 118 |
| User cancels it from My bookings | CANCELLED; seats back to 120 |
| Search: concerts up to ₹1,000 | only Jazz Evening |
| Admin deletes Rock Night (it has a booking) | refused; the reason is shown in the dialog |
| Events page at 375px | one-row header, Filters button, cards fit |

It left the five demo events (Rock Night, Jazz Evening, City Derby sold out,
Tech Summit free, Hamlet) and one cancelled booking in the demo user's
history.
