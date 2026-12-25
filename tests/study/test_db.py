"""Database access must be read-only and must never guess credentials."""
import psycopg2
import pytest

from study.db import connect

ENV = ("HOST", "PORT", "NAME", "USER", "PASS")


@pytest.mark.integration
@pytest.mark.parametrize("name", ["mimiciii", "mimiciv"])
def test_connection_is_read_only(name):
    conn = connect(name)
    try:
        with conn.cursor() as cur, pytest.raises(psycopg2.errors.ReadOnlySqlTransaction):
            cur.execute("CREATE TABLE public.should_not_exist (x int)")
    finally:
        conn.close()


@pytest.mark.parametrize("name,prefix", [("mimiciii", "DB_"), ("mimiciv", "MIMICIV_")])
def test_missing_credentials_raise(monkeypatch, name, prefix):
    for key in ENV:
        monkeypatch.setenv(prefix + key, "x")
    monkeypatch.delenv(prefix + "PASS")
    with pytest.raises(KeyError, match=prefix + "PASS"):
        connect(name, env_file=None)


def test_unknown_database_raises():
    with pytest.raises(ValueError):
        connect("eicu", env_file=None)
