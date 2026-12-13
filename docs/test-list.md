# Backend test list

The cycles still to do, trimmed on 2026-12-13 to what the brief asks for: its
endpoints and business rules. Each row is one red → green → refactor cycle;
validation cases are grouped into one parametrized test per endpoint.

Already done: register, login, JWT protection (401 / 403), startup
configuration checks, and the admin seed script with the `admin_token` fixture.

## Events

| # | Cycle |
|---|---|
| 17 | Admin creates an event → 201 |
| 18 | Create validation → 422 (parametrized: missing field, bad category, negative price, bad seats, past `startsAt`, no timezone) |
| 19 | Duplicate code → 409 |
| 20 | List shows upcoming events only, soonest first |
| 21 | Search by name, venue, category, date range, price range |
| 22 | Update → 200; unknown id → 404; duplicate code → 409; validation incl. `seatsAvailable` → 422 |
| 23 | Delete → 204; unknown id → 404; any bookings → 409 |
| 24 | Non-admin → 403 on create, update, delete, add-seats (parametrized) |

## Bookings

| # | Cycle |
|---|---|
| 25 | Book → 201, status CONFIRMED, seats decrease, total price snapshot |
| 26 | Invalid ticket count → 422, seats unchanged (parametrized) |
| 27 | More tickets than seats → 409, seats unchanged; exactly the remaining seats succeeds |
| 28 | Event already started → 409 (injected clock) |
| 29 | Unknown event → 404 |
| 30 | Concurrent bookings never overbook |
| 31 | Add seats → seats increase; invalid count → 422; unknown event → 404 |
| 32 | My bookings → only your own, with event details |
| 33 | Cancel your own booking → CANCELLED, seats returned |
| 34 | Cancel someone else's → 403; twice → 409; after the event starts → 409; unknown → 404 |

## Then

- ~~Named `uq_users_email` constraint~~: done; unique violations are recognised
  on SQLite and Postgres (`app/repositories/unique_violations.py`).
- `load_settings` converts Render's `postgres://` URL to `postgresql+psycopg://`
  (SQLAlchemy reads plain `postgresql://` as psycopg2, which isn't installed).
- Opt-in Postgres test file, run only when `TEST_POSTGRES_URL` is set: the
  duplicate email and duplicate event code races against a real Postgres
  (Docker), since the suite only simulates Postgres's error. Run it once
  before deploying.
- Frontend (React + Tailwind)
- README, screenshots, test report, `prompts/`
