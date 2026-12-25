"""Read-only connections to the MIMIC databases."""
import os
from pathlib import Path
from typing import Literal, Optional

import psycopg2
from dotenv import dotenv_values
from psycopg2.extensions import connection

from study.config import StudyConfig

PREFIXES = {"mimiciii": "DB_", "mimiciv": "MIMICIV_"}
DatabaseName = Literal["mimiciii", "mimiciv"]


def connect(
    name: DatabaseName, env_file: Optional[Path] = StudyConfig().env_file
) -> connection:
    """Open a read-only connection.

    Args:
        name: Which MIMIC database to open.
        env_file: File holding credentials; None uses the environment only.

    Raises:
        ValueError: If the database name is unknown.
        KeyError: If any credential is missing. No default is ever used.
    """
    if name not in PREFIXES:
        raise ValueError(f"Unknown database: {name}")
    prefix = PREFIXES[name]
    values = {**(dotenv_values(env_file) if env_file else {}), **os.environ}
    settings = {key: values[prefix + key] for key in ("HOST", "PORT", "NAME", "USER", "PASS")}
    conn = psycopg2.connect(
        host=settings["HOST"],
        port=settings["PORT"],
        dbname=settings["NAME"],
        user=settings["USER"],
        password=settings["PASS"],
        connect_timeout=10,
        options="-c default_transaction_read_only=on",
    )
    conn.set_session(readonly=True)
    return conn
