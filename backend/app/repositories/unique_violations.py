"""Recognise which unique constraint an IntegrityError broke, on SQLite and Postgres.

Repositories use this to turn a race (two inserts that both passed the
service's duplicate check) into the same domain error the check would raise.
"""
from sqlalchemy.exc import IntegrityError

from app.db import UNIQUE_CONSTRAINT_NAME


def is_unique_violation(error: IntegrityError, table: str, column: str) -> bool:
    # Postgres drivers (psycopg, psycopg2) name the broken constraint in .diag.
    diag = getattr(error.orig, "diag", None)
    constraint_name = getattr(diag, "constraint_name", None)
    if constraint_name is not None:
        return constraint_name == UNIQUE_CONSTRAINT_NAME % {
            "table_name": table, "column_0_name": column
        }
    # SQLite never names the constraint, only the column.
    return f"UNIQUE constraint failed: {table}.{column}" in str(error.orig)
