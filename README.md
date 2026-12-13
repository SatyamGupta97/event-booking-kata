# Event Ticket Booking System

A full-stack event ticket booking system built test-first: a FastAPI backend
(routers → services → repositories, SQLite via SQLAlchemy, JWT auth) and a
React + Tailwind frontend.

> This README is a work in progress. Setup instructions, screenshots, the test
> report and the "My AI Usage" section will be added as the project is built.

## Known limitations

- **A user's role is read from their token, not the database.** Protected
  routes trust the `role` claim inside the signed JWT to avoid a database
  query per request. If a user's role were changed, tokens issued before the
  change would keep the old role until they expire. The app has no
  role-change feature today, so this cannot happen yet.
- **No database migrations yet.** Tables are created at startup with
  SQLAlchemy's `create_all`, which never changes a table that already exists.
  After a schema change, delete any local `backend/event_booking.db` so it is
  recreated.
