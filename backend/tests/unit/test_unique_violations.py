"""Recognising a unique-constraint violation on both databases we run on.

SQLite (local, tests) never reports a constraint's name, only "table.column".
Postgres (deploy) reports the name, in error.orig.diag.constraint_name. The
Postgres case is simulated here: the suite has no Postgres server.
"""
import sqlite3
from types import SimpleNamespace

import pytest
from sqlalchemy.exc import IntegrityError

from app.db import Base
from app.repositories.unique_violations import is_unique_violation


class FakePostgresError(Exception):
    """Shaped like psycopg's UniqueViolation: the name lives in .diag."""

    def __init__(self, constraint_name: str) -> None:
        super().__init__(f'duplicate key value violates unique constraint "{constraint_name}"')
        self.diag = SimpleNamespace(constraint_name=constraint_name)


def integrity_error(orig: Exception) -> IntegrityError:
    return IntegrityError("INSERT ...", {}, orig)


@pytest.mark.parametrize(
    ("orig", "expected"),
    [
        (sqlite3.IntegrityError("UNIQUE constraint failed: events.code"), True),
        (sqlite3.IntegrityError("UNIQUE constraint failed: users.email"), False),
        (sqlite3.IntegrityError("NOT NULL constraint failed: events.code"), False),
        (FakePostgresError("uq_events_code"), True),
        (FakePostgresError("uq_users_email"), False),
    ],
    ids=["sqlite-match", "sqlite-other-column", "sqlite-not-null", "postgres-match", "postgres-other"],
)
def test_unique_violation_on_events_code_is_recognised(orig, expected):
    assert is_unique_violation(integrity_error(orig), "events", "code") is expected


@pytest.mark.parametrize(("table", "name"), [("events", "uq_events_code"), ("users", "uq_users_email")])
def test_unique_constraints_carry_the_name_postgres_will_report(table, name):
    constraint_names = {constraint.name for constraint in Base.metadata.tables[table].constraints}
    assert name in constraint_names
