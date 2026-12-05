"""Connection configuration and typed-driver boundary tests; never open a socket."""

import sys
from types import SimpleNamespace

import pytest

from saferev.operations.postgres import PostgresConnection, PostgresStore


class Cursor:
    description = None
    rowcount = 1

    def __init__(self):
        self.closed = False

    def close(self):
        self.closed = True


@pytest.mark.parametrize(
    "dsn",
    [
        "",
        "postgresql://user:private@example.org/postgres",
        "postgresql://user:private@db.abcdefghijklmnopqrst.supabase.co/postgres?sslmode=disable",
        "postgresql://user:private@db.abcdefghijklmnopqrst.supabase.co/postgres?host=example.org",
        "postgresql://user:private@db.abcdefghijklmnopqrst.supabase.co:bad/postgres",
    ],
)
def test_unsafe_or_missing_connection_configuration_fails_without_echoing_secret(
    monkeypatch, tmp_path, dsn
):
    certificate = tmp_path / "ca.pem"
    certificate.write_text("AUTHORED CA path only")
    monkeypatch.setenv("SAFEREV_OPERATIONS_DATABASE_URL", dsn)
    monkeypatch.setenv("SAFEREV_OPERATIONS_CA_FILE", str(certificate))

    def forbidden(*args, **kwargs):
        raise AssertionError("No provider connection allowed")

    monkeypatch.setitem(sys.modules, "psycopg", SimpleNamespace(connect=forbidden))
    with pytest.raises(ValueError) as failure:
        PostgresStore.from_environment()
    assert "private" not in str(failure.value)
    if dsn:
        assert dsn not in str(failure.value)


def test_verified_tls_and_autocommit_are_enforced_without_logging_dsn(monkeypatch, tmp_path):
    certificate = tmp_path / "ca.pem"
    certificate.write_text("AUTHORED CA path only")
    monkeypatch.setenv(
        "SAFEREV_OPERATIONS_DATABASE_URL",
        "postgresql://user:private@db.abcdefghijklmnopqrst.supabase.co/postgres",
    )
    monkeypatch.setenv("SAFEREV_OPERATIONS_CA_FILE", str(certificate))
    calls = []

    def connect(dsn, **kwargs):
        calls.append(kwargs)
        raise RuntimeError("provider included user:private in failure prose")

    monkeypatch.setitem(sys.modules, "psycopg", SimpleNamespace(connect=connect))
    with pytest.raises(ConnectionError) as failure:
        PostgresStore.from_environment()
    assert "private" not in str(failure.value)
    assert calls[0]["sslmode"] == "verify-full" and calls[0]["sslrootcert"] == str(certificate)
    assert calls[0]["autocommit"] is True and calls[0]["connect_timeout"] == 10


def test_only_fixed_sql_syntax_is_adapted_values_stay_driver_parameters():
    calls = []
    cursor = Cursor()

    class Raw:
        def execute(self, query, parameters):
            calls.append((query, parameters))
            return cursor

    value = b"UNTRUSTED ? %s \\x00"
    result = PostgresConnection(Raw()).execute(
        "UPDATE op_attempt SET raw=CAST(raw||? AS BLOB)", (value,)
    )
    assert calls == [("UPDATE op_attempt SET raw=CAST(raw||%s AS BYTEA)", (value,))]
    assert cursor.closed and result.rowcount == 1
