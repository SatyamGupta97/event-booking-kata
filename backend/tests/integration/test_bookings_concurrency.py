"""Bookings racing for the last seats must never oversell."""
import sqlite3
import threading
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing

from fastapi.testclient import TestClient

ATTEMPTS = 10
SEATS = 5


def test_concurrent_bookings_never_oversell(
    client, user_token, create_event, seats_left, database_path
):
    event = create_event(seatsAvailable=SEATS)
    start_together = threading.Barrier(ATTEMPTS)

    def attempt(_: int) -> int:
        with TestClient(client.app) as own_client:  # One client per thread.
            start_together.wait()
            response = own_client.post(
                f"/api/events/{event['id']}/book",
                json={"tickets": 1},
                headers={"Authorization": f"Bearer {user_token}"},
            )
            return response.status_code

    with ThreadPoolExecutor(max_workers=ATTEMPTS) as pool:
        status_codes = sorted(pool.map(attempt, range(ATTEMPTS)))

    # Every request gets a real answer: no 500 from "database is locked".
    assert status_codes == [201] * SEATS + [409] * (ATTEMPTS - SEATS)
    assert seats_left(event["id"]) == 0
    with closing(sqlite3.connect(database_path)) as db:
        (booking_count,) = db.execute("SELECT COUNT(*) FROM bookings").fetchone()
    assert booking_count == SEATS
