# Box Office: Event Ticket Booking System

A full-stack ticket booking system, built test-first for the Incubyte TDD kata.
Users browse and search upcoming events, book tickets and cancel bookings.
Admins create, edit and delete events and add seats.

- **Backend:** FastAPI, SQLAlchemy 2, JWT auth. Postgres in production, SQLite locally.
- **Frontend:** React 19, TypeScript, Tailwind CSS v4, React Router.
- **Tests:** 193 backend tests (pytest, 99% line coverage) and 63 frontend tests
  (Vitest + React Testing Library). See the [test report](docs/test-report.md).

**Live demo:** https://event-booking-kata.vercel.app (frontend on Vercel)
· API: https://event-booking-kata.onrender.com (Render, with Render Postgres;
[API docs](https://event-booking-kata.onrender.com/docs)).

> **Opening the demo? Wake the API first.** It runs on Render's free plan,
> which puts it to sleep after about 15 minutes without traffic. Open
> **https://event-booking-kata.onrender.com/api/health** and wait until it
> shows `{"status":"ok"}`, which can take up to a minute. Then open the site.
> If you skip this, the first sign-in or page load may hang for that minute
> while the API wakes up; it is not broken.

### Demo accounts

| Role | Email | Password |
| --- | --- | --- |
| Admin | `admin@demo.com` | `DemoAdmin2026` |
| User | `user@demo.com` | `DemoUser2026` |

These accounts exist only on the demo deployment, and are shared so you can
try both roles. Anyone with them can book, cancel and edit events, so the demo
data may be changed or reset at any time. You can also register your own
account. To run the app with your own admin, see
[Create an admin](#2-create-an-admin).

![Events page](docs/screenshots/02-events.png)

## Contents

- [Features](#features)
- [Screenshots](#screenshots)
- [Running locally](#running-locally)
- [Configuration](#configuration)
- [Tests](#tests)
- [API](#api)
- [Design decisions](#design-decisions)
- [Deployment](#deployment)
- [Known limitations](#known-limitations)
- [My AI usage](#my-ai-usage)

## Features

**Users**

- Register and log in (JWT bearer token).
- Browse upcoming events as ticket stubs, soonest first, with times in their
  own time zone.
- Search by name or venue (partial, case-insensitive), category, date range
  and price range.
- Book from any event card: a ticket picker limited to the seats left, with
  a live total. Sold-out and started events can't be booked, and the button
  says why.
- See their bookings, newest first, cancelled ones included. Cancel a
  confirmed booking before the event starts; the seats go back on sale.

**Admins**

- Create, edit and delete events and add seats.
- A duplicate event code is reported on the Code field. Deleting an event
  that has bookings is refused, with the reason shown in the dialog.

**Business rules enforced by the API**

- Event codes are unique, compared trimmed and case-insensitive (stored in
  capitals).
- Tickets are an integer from 1 to the seats left. An invalid request leaves
  the seats unchanged.
- Events must start in the future; bookings close once an event starts.
- A booking records the user, event, tickets, the total at the time of
  booking, booked-at and status. A later price change doesn't touch it.
- Concurrent bookings never oversell (tested with 10 threads racing for 5
  seats).
- Only the owner can cancel, only before the event starts, and only once.

## Screenshots

| | |
| --- | --- |
| ![Book modal](docs/screenshots/03-book-modal.png) Picking tickets | ![Booked](docs/screenshots/04-booked.png) Booking confirmed |
| ![409 in the modal](docs/screenshots/05-book-409.png) Someone else took the seats first: the 409 stays in the modal and the count updates | ![Search](docs/screenshots/06-search.png) Search: concerts up to ₹1,000 |
| ![My bookings](docs/screenshots/07-my-bookings.png) My bookings, with the cancel confirmation | ![Admin](docs/screenshots/08-admin.png) Admin: actions menu on each event |
| ![Duplicate code](docs/screenshots/10-admin-duplicate-code.png) Duplicate code shown on the field | ![Delete refused](docs/screenshots/11-admin-delete-409.png) Delete refused for an event with bookings |

At 375px wide:

| | | | |
| --- | --- | --- | --- |
| ![Events](docs/screenshots/m1-events.png) | ![Book sheet](docs/screenshots/m3-book-sheet.png) | ![My bookings](docs/screenshots/m4-my-bookings.png) | ![Account menu](docs/screenshots/m5-account-menu.png) |

All screenshots are in [`docs/screenshots`](docs/screenshots). They were taken
from the running app against the real API.

## Running locally

You need Python 3.11+ and Node 20.19+.

### 1. Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt

export JWT_SECRET="$(python -c 'import secrets; print(secrets.token_urlsafe(32))')"
uvicorn app.main:create_app --factory --reload
```

The API runs on http://localhost:8000, with interactive docs at
http://localhost:8000/docs. With no `DATABASE_URL` it uses a SQLite file,
`backend/event_booking.db`. Tables are created on startup.

### 2. Create an admin

Admins can't sign up through the API. The seed script creates one:

```bash
cd backend
DATABASE_URL=sqlite:///./event_booking.db \
ADMIN_NAME="Admin" ADMIN_EMAIL=admin@example.com ADMIN_PASSWORD='choose-a-password' \
python -m app.seed_admin
```

It validates the input with the same rules as registration, and never prints
the password. Running it again leaves the existing admin unchanged and says
so. It won't promote an existing regular user.

### 3. Frontend

```bash
cd frontend
npm install
cp .env.example .env               # VITE_API_URL=http://localhost:8000
npm run dev
```

Open http://localhost:5173. Register a user, or sign in as the admin you
created.

## Configuration

**Backend** (environment variables)

| Variable | Required | Default | Purpose |
| --- | --- | --- | --- |
| `JWT_SECRET` | yes | none | Signs access tokens. The app refuses to start without it. |
| `DATABASE_URL` | no | `sqlite:///./event_booking.db` | SQLAlchemy URL. `postgres://` and `postgresql://` URLs (as Render gives them) are converted to the psycopg 3 driver. |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | no | `60` | Token lifetime; must be above 0. |
| `BCRYPT_ROUNDS` | no | `12` | Password hashing cost, 4 to 16. |
| `CORS_ORIGINS` | no | `http://localhost:5173` | Comma-separated origins allowed to call the API, e.g. the Vercel URL. |

**Seed script:** `DATABASE_URL` is required, with no default, so it can't
quietly create an admin in the wrong database. It also needs `ADMIN_NAME`,
`ADMIN_EMAIL` and `ADMIN_PASSWORD`; `BCRYPT_ROUNDS` is optional.

**Frontend:** `VITE_API_URL` is the base URL of the API, with no trailing
slash. It's read at build time.

## Tests

```bash
cd backend && pytest            # 193 tests; pytest --cov for coverage
cd frontend && npm test         # 63 tests; npm run coverage for coverage
```

The [test report](docs/test-report.md) maps each business rule in the brief
to the tests that cover it, and lists what the tests don't reach. The full
runs are in [`docs/test-report/`](docs/test-report).

**Against Postgres.** The suite runs on SQLite. A separate test file repeats
the cases where Postgres behaves differently:
- duplicate email and duplicate event code raced at the database;
- 10 concurrent bookings for 5 seats;
- create, case-insensitive search, book and cancel, end to end.

It's skipped unless `TEST_POSTGRES_URL` is set:

```bash
cd backend
TEST_POSTGRES_URL='<External Database URL>' pytest tests/postgres
```

Each test runs in its own temporary schema, which is dropped afterwards. The
app's tables are never touched, so it's safe to run against the live Render
database.

Every feature was built red → green → refactor with a commit per step, so
`git log` reads as the TDD history. The original plan is in
[`docs/test-list.md`](docs/test-list.md).

## API

All routes are under `/api`. Errors are `{"detail": "message"}`, or for a
422 a list of `{loc, msg, type}`. JSON fields are camelCase. Money is an
integer in the currency's minor unit; the UI shows rupees, so
`ticketPriceCents: 150000` is ₹1,500.00.

| Method | Path | Who | Notes |
| --- | --- | --- | --- |
| `POST` | `/api/auth/register` | anyone | `{name, email, password}` → 201 user. Password at least 8 characters. Duplicate email → 409. |
| `POST` | `/api/auth/login` | anyone | `{email, password}` → `{access_token, token_type}`. Wrong credentials → 401. |
| `GET` | `/api/events` | signed in | Upcoming events, soonest first. |
| `GET` | `/api/events/search` | signed in | Query: `name`, `venue`, `category`, `from`, `to` (ISO with time zone), `minPriceCents`, `maxPriceCents`. Ranges are inclusive. |
| `POST` | `/api/events` | admin | `{code, name, venue, category, startsAt, ticketPriceCents, seatsAvailable}` → 201. Duplicate code → 409. |
| `PUT` | `/api/events/{id}` | admin | Full replacement of the editable fields. `seatsAvailable` → 422; use add-seats. |
| `DELETE` | `/api/events/{id}` | admin | 204. Any booking, even a cancelled one → 409. |
| `POST` | `/api/events/{id}/add-seats` | admin | `{seats}`, an integer of at least 1. |
| `POST` | `/api/events/{id}/book` | signed in | `{tickets}` → 201 booking. Not enough seats, or the event has started → 409. |
| `GET` | `/api/bookings/me` | signed in | My bookings, newest first, each with its event. |
| `POST` | `/api/bookings/{id}/cancel` | the owner | Someone else's → 403. Started or already cancelled → 409. |
| `GET` | `/api/health` | anyone | `{"status": "ok"}` |

Categories: `concert`, `conference`, `sports`, `theatre`.

## Design decisions

- **Layers.** In the backend, routers handle HTTP only, services hold the
  business rules, and repositories hold the queries. Services raise domain
  errors; one handler maps them to status codes, and a test fails if a domain
  error has no mapping.
- **No overselling without locks.** Booking takes seats with one conditional
  `UPDATE … SET seats = seats - n WHERE seats >= n` and checks it changed a
  row. The booking row is written in the same transaction (a small unit of
  work). Cancelling flips `CONFIRMED → CANCELLED` with a conditional update,
  so two cancels can't both return the seats.
- **Unique codes enforced by the database**, not only checked first, so two
  admins creating the same code at once still get a clean 409. The check
  recognises both the SQLite and Postgres forms of the error.
- **Time is always aware.** The API rejects times without a time zone, and
  stores and returns UTC. The admin form turns the browser's `datetime-local`
  value, which has no zone, into ISO with the admin's offset, e.g.
  `2030-03-01T19:00:00+05:30`. Event times are shown in the viewer's zone,
  and the page says which.
- **Money as integers** in the minor unit, never floats.
- **An injected clock** decides "has this event started?", so those rules are
  tested without waiting or patching time.
- **One look, on purpose.** A box-office / gig-poster style: paper and ink,
  condensed type, sharp corners, thin rules. Vermilion is used only for the
  main clickable action. Disabled buttons are dashed and say why. Every
  control is a 44px target with a visible focus ring.

## Deployment

The API and its Postgres database are on Render; the frontend is on Vercel.

### Database: Render Postgres (free)

1. In Render, **New → Postgres**, free plan, in the same region as the API.
2. Note both URLs. The API uses the **Internal Database URL**, which only
   works from Render services in the same region. From your laptop, the seed
   script and the Postgres tests use the **External Database URL**.

> **Render's free Postgres expires about 30 days after it's created.** Render
> emails before it expires; after that the database and its data are gone
> unless it's upgraded. To recreate it:
>
> 1. Create a new free Postgres as above (optional: `pg_dump` the old one
>    first with its External URL, and restore it into the new one with `psql`).
> 2. In the API service, set `DATABASE_URL` to the new **Internal** URL and
>    save. Render redeploys, and the app creates the tables on startup.
> 3. Re-create the admin from your laptop with the new **External** URL (see
>    below).
> 4. Delete the old database in Render.

### API: Render web service

| Setting | Value |
| --- | --- |
| Root directory | `backend` |
| Build command | `pip install -r requirements.txt` |
| Start command | `uvicorn app.main:create_app --factory --host 0.0.0.0 --port $PORT` |
| Health check path | `/api/health` |
| Environment | `DATABASE_URL` (Internal URL), `JWT_SECRET` (long random string), `CORS_ORIGINS` (the Vercel URL), `PYTHON_VERSION=3.11.9` |

Free Render services sleep after about 15 minutes without traffic, so the
first request afterwards can take up to a minute.

**Create the admin.** The free plan has no shell, so run the seed script from
your laptop against the External URL:

```bash
cd backend
DATABASE_URL='<External Database URL>' \
ADMIN_NAME="Admin" ADMIN_EMAIL=admin@example.com ADMIN_PASSWORD='choose-a-password' \
python -m app.seed_admin
```

### Frontend: Vercel

| Setting | Value |
| --- | --- |
| Root directory | `frontend` |
| Framework preset | Vite (build `npm run build`, output `dist`) |
| Environment | `VITE_API_URL=https://<your-api>.onrender.com` |

Then set the API's `CORS_ORIGINS` to the Vercel URL.

## Known limitations

- **A user's role is read from their token, not the database.** Protected
  routes trust the `role` claim inside the signed JWT to avoid a database
  query per request. If a user's role were changed, tokens issued before the
  change would keep the old role until they expire. The app has no
  role-change feature today, so this cannot happen yet.
- **The frontend keeps the access token in `localStorage`.** It survives page
  reloads and is simple, but any script running on the page could read it, so
  a cross-site-scripting bug would expose the token until it expires (60
  minutes by default). React escapes rendered text, which limits that risk.
  The stronger alternative is an `HttpOnly` cookie, which needs CSRF
  protection and cookie settings that work across the two domains (Vercel and
  Render).
- **No database migrations.** Tables are created at startup with SQLAlchemy's
  `create_all`, which never changes a table that already exists. After a
  schema change, delete the local `backend/event_booking.db`, or recreate the
  Postgres database.
- **Past events aren't listed anywhere.** The brief's list and search
  endpoints return upcoming events only, so admins can't edit or delete an
  event once it has started.
- **The `…Cents` field names** hold paise once the UI shows rupees. The API
  stays currency-neutral; only the frontend formats ₹.

## My AI usage

I used **Claude Code** (Anthropic's coding agent, running Claude Opus in VS
Code) throughout this project: backend, frontend, tests, deployment checks and
these docs. The complete, unedited chat history is in [`prompts/`](prompts).
Commits the AI helped write carry a `Co-authored-by: Claude` trailer.

### How I used it

**I owned the process and the decisions; the AI did most of the typing.**
Before any code, I had it write a test list from the brief, then worked through
it one red → green → refactor cycle at a time, each step its own commit. At
first I ran every red test myself before allowing the green step. Once the
rhythm was reliable, I let it run all three steps per cycle and reviewed each
cycle's summary and diff before the next one.

**Decisions I made, which it then implemented.** Examples:

- Unique codes and emails enforced by the database, not just checked first,
  with the error recognised on both SQLite and Postgres. I pointed out that
  SQLite's error message carries no constraint name.
- A SQLite busy timeout, so the concurrency test produces real 409s instead
  of "database is locked" 500s.
- Strict integers for tickets and prices, and every rejection test also
  checking that the seat count didn't change.
- A test that changing an event's price leaves existing bookings' totals
  alone, since the brief says "price at time of booking".
- 403 when anyone but the owner, admins included, tries to cancel a booking.
- No ticket price inside the nested event on My bookings, because it would
  confuse users next to their own total.
- Time zones required on every date. In the admin form, the browser's
  `datetime-local` value (which has no zone) is sent as ISO with the admin's
  offset, so the API never gets an ambiguous time.
- Render Postgres with the internal URL for the API and the external URL from
  my laptop. Opt-in Postgres tests that I ran against the real database
  myself, after confirming they couldn't touch the live tables.

**Keeping the scope honest.** Halfway through, the backend plan had grown to
66 test items, many of them edge cases the brief never asked for. I cut it
back to the brief's endpoints and rules, with one parametrized validation test
per endpoint, and kept the careful treatment only where it matters: booking,
cancelling and concurrency.

**The frontend look.** I rejected the AI's first visual proposal as generic
"AI default" styling: indigo, Inter, rounded cards, soft shadows. I specified
a box-office / gig-poster direction instead: paper and ink, one accent colour
reserved for clickable actions, condensed type, ticket-stub cards, a SOLD OUT
stamp. I approved a static preview before any page was built, then reviewed
each page and asked for changes: rupees with Indian digit grouping, a one-row
header on phones, the header email normalised, and both 409s (duplicate code,
deleting an event with bookings) shown in context.

### What the AI did well

- **Fast, disciplined TDD.** With small cycles cheap to run, I kept them
  small. The tests caught real bugs before they shipped. For example, a red
  test showed that a negative ticket count would have *added* seats through
  the conditional update; the fix was a strict `≥ 1` integer.
- **Checking its own work in a real browser.** It drove headless Chrome
  against the running app for screenshots and for 375px phone layouts. That
  found layout bugs the unit tests couldn't see: a wrapped SOLD OUT stamp,
  booking rows overflowing, a header overlapping at 320px.
- **Laying out options for real decisions.** For example, three ways to
  validate the seed script's password; I chose reusing the registration
  rules, so they live in one place.
- **Drafting the docs.** It drafted the README and the test report, including
  mapping each rule in the brief to its tests.

### Where I had to step in

- **Over-engineering.** Left alone, it added defensive tests, pinning tests
  and abstractions beyond the brief. Trimming that was a constant job.
- **Confident summaries need checking.** Its reports were usually right, but
  not always. Once, a screenshot meant to show a booking conflict showed a
  successful booking, because its own helper script had a bug. It noticed and
  fixed it, but it's the reason I read the diffs and screens, not only the
  summaries.
- **Safety questions it didn't raise on its own.** Before running the
  Postgres tests on the live database, I asked whether they could wipe or
  pollute it. They run in a throwaway schema and clean up after themselves,
  but that's the kind of question I wouldn't skip.

### What I checked myself

I reviewed each step's summary and diff and ran the tests myself. The AI
created the GitHub repository and pushed at my request. I set up the
deployment myself: Render Postgres and web service, Vercel, and the
environment variables. I seeded the live admin and demo accounts from my
laptop, ran the Postgres tests against the Render database, and checked the
pages on a phone-sized screen.

### Reflection

AI made the slow parts of TDD cheap: writing the failing test, the boilerplate
to pass it, the refactor, the commit. That let me spend my attention on what
the tests should say and on the design decisions. The trade-off is that the
judgement stays with me. It will happily build more than asked, and its
summaries need the same review as a colleague's pull request. Next time I'd
set the brief-only scope on day one rather than trimming halfway.
