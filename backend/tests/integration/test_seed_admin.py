"""The admin seed script, run in-process through main() against a real SQLite file."""
import os
import sqlite3
import subprocess
import sys
from contextlib import closing
from pathlib import Path

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.db import Base
from app.repositories.user_repository import UserRepository
from app.security.passwords import PasswordHasher
from app.seed_admin import main
from app.services.auth_service import AuthService


@pytest.fixture
def seed_env(database_path, monkeypatch):
    """Environment for one seed run: this test's database plus the admin details."""
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{database_path}")
    monkeypatch.setenv("BCRYPT_ROUNDS", "4")
    monkeypatch.setenv("ADMIN_NAME", "Site Admin")
    monkeypatch.setenv("ADMIN_EMAIL", "admin@example.com")
    monkeypatch.setenv("ADMIN_PASSWORD", "admin-pass-123")
    # Seeding runs from a laptop against the hosted database, where the API's
    # signing secret has no business being. The script must not need it.
    monkeypatch.delenv("JWT_SECRET", raising=False)
    return monkeypatch


def test_seed_creates_the_admin_and_says_so(seed_env, database_path, capsys):
    main()

    with closing(sqlite3.connect(database_path)) as db:
        rows = db.execute("SELECT name, email, role FROM users").fetchall()
    assert rows == [("Site Admin", "admin@example.com", "ADMIN")]
    assert capsys.readouterr().out == "Admin created: admin@example.com\n"


@pytest.mark.parametrize("rounds", ["3", "17"])
def test_seed_refuses_bcrypt_rounds_outside_4_to_16_before_touching_the_database(
    seed_env, database_path, rounds
):
    seed_env.setenv("BCRYPT_ROUNDS", rounds)

    with pytest.raises(ValueError, match="BCRYPT_ROUNDS must be between 4 and 16"):
        main()

    assert not database_path.exists()


def test_seed_rerun_says_the_admin_exists_and_the_password_was_not_changed(seed_env, capsys):
    main()
    capsys.readouterr()  # Discard the first run's output.
    # Someone rotates the env var expecting the live password to follow.
    seed_env.setenv("ADMIN_PASSWORD", "rotated-pass-456")

    main()

    assert capsys.readouterr().out == (
        "Admin already exists, password not changed: admin@example.com\n"
    )


@pytest.mark.parametrize(
    ("variable", "value", "field"),
    [
        ("ADMIN_PASSWORD", "short", "password"),
        ("ADMIN_PASSWORD", "a" * 73, "password"),
        ("ADMIN_EMAIL", "not-an-email", "email"),
        ("ADMIN_NAME", "   ", "name"),
    ],
    ids=["password-too-short", "password-over-72-bytes", "bad-email", "blank-name"],
)
def test_seed_rejects_invalid_admin_details_with_exit_code_1(
    seed_env, database_path, capsys, variable, value, field
):
    # Same rules as registration: the script validates with RegisterRequest.
    seed_env.setenv(variable, value)

    with pytest.raises(SystemExit) as exit_info:
        main()

    assert exit_info.value.code == 1
    assert f"{field}: " in capsys.readouterr().err
    assert not database_path.exists()


@pytest.mark.parametrize(
    "rejected_password", ["Sh0rt!", "too-long-secret-" * 5], ids=["too-short", "too-long"]
)
def test_seed_rejection_never_prints_the_password(seed_env, capsys, rejected_password):
    # Seed output lands in deploy logs and terminal scrollback.
    seed_env.setenv("ADMIN_PASSWORD", rejected_password)

    with pytest.raises(SystemExit):
        main()

    output = capsys.readouterr()
    # A prefix, not the whole value: Pydantic shortens long values when printing
    # them ("too-long-secret-too-...ret-"), which still leaks most of a password.
    assert rejected_password[:8] not in output.out + output.err


@pytest.mark.parametrize(
    "variable", ["DATABASE_URL", "ADMIN_NAME", "ADMIN_EMAIL", "ADMIN_PASSWORD"]
)
def test_seed_refuses_to_run_with_a_required_variable_missing(
    seed_env, tmp_path, capsys, variable
):
    # DATABASE_URL has no fallback here, unlike the app: seeding from a laptop
    # without it would "succeed" into a local SQLite file, leaving the hosted
    # database with no admin.
    seed_env.chdir(tmp_path)  # Where that local file would appear.
    seed_env.delenv(variable)

    with pytest.raises(SystemExit) as exit_info:
        main()

    assert exit_info.value.code == 1
    assert f"{variable} is not set" in capsys.readouterr().err
    assert list(tmp_path.iterdir()) == []


def test_seed_refuses_an_email_that_belongs_to_a_regular_user(seed_env, database_path, capsys):
    engine = create_engine(f"sqlite:///{database_path}")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        AuthService(UserRepository(session), PasswordHasher(rounds=4)).register(
            "Early Bird", "admin@example.com", "member-pass-123"
        )

    with pytest.raises(SystemExit) as exit_info:
        main()

    assert exit_info.value.code == 1
    assert capsys.readouterr().err == (
        "admin@example.com belongs to a regular user; refusing to make it an admin.\n"
        "Set ADMIN_EMAIL to an address that is not registered.\n"
    )
    with closing(sqlite3.connect(database_path)) as db:
        rows = db.execute("SELECT email, role FROM users").fetchall()
    assert rows == [("admin@example.com", "USER")]


def test_seed_runs_as_the_real_deploy_command(database_path):
    # Every other test calls main() in-process. This one runs exactly what gets
    # typed on deploy, in a clean environment with no JWT_SECRET.
    backend_dir = Path(__file__).resolve().parents[2]
    env = {
        "PATH": os.environ["PATH"],
        "DATABASE_URL": f"sqlite:///{database_path}",
        "BCRYPT_ROUNDS": "4",
        "ADMIN_NAME": "Site Admin",
        "ADMIN_EMAIL": "admin@example.com",
        "ADMIN_PASSWORD": "admin-pass-123",
    }

    completed = subprocess.run(
        [sys.executable, "-m", "app.seed_admin"],
        cwd=backend_dir, env=env, capture_output=True, text=True, timeout=60,
    )

    assert completed.returncode == 0, completed.stderr
    assert completed.stdout == "Admin created: admin@example.com\n"
    with closing(sqlite3.connect(database_path)) as db:
        rows = db.execute("SELECT email, role FROM users").fetchall()
    assert rows == [("admin@example.com", "ADMIN")]
