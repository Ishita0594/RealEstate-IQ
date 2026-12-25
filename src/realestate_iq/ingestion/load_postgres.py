"""Load the five checked CSVs without overwriting existing database records."""

import logging
import os
from datetime import date
from hashlib import sha256

from dotenv import load_dotenv
import pandas as pd
import psycopg
from psycopg import sql

from ..simulation.generate import EXPORTS, PROPERTY_HASH, ROOT
from ..simulation.validate import read_exports, require, validate


def ensure_database():
    """Create only the named local project database if it does not exist."""
    require(os.getenv("PGDATABASE") == "realestate_iq", "Expected PGDATABASE=realestate_iq")
    require(os.getenv("PGHOST") in {"localhost", "127.0.0.1", "::1"}, "Expected local PostgreSQL")
    try:
        with psycopg.connect(connect_timeout=5):
            return
    except psycopg.OperationalError as error:
        if "does not exist" not in str(error):
            raise
    with psycopg.connect(dbname="postgres", autocommit=True, connect_timeout=5) as admin:
        admin.execute("CREATE DATABASE realestate_iq")


def load():
    """Load in parent-first order and compare every stored row before committing."""
    logging.getLogger("dotenv").setLevel(logging.ERROR)
    load_dotenv(ROOT / ".env", encoding="utf-8-sig")
    require(sha256((EXPORTS / "properties.csv").read_bytes()).hexdigest() == PROPERTY_HASH,
            "Export differs from the approved properties file")
    tables = read_exports()
    validate(tables)
    ensure_database()
    schema = (ROOT / "sql/schema/01_tables.sql").read_text(encoding="utf-8")
    with psycopg.connect(connect_timeout=5) as db:
        db.execute("SET LOCAL search_path TO public")
        db.execute("SET LOCAL TIME ZONE 'Asia/Kolkata'")
        db.execute(schema)
        for name, frame in tables.items():
            table = sql.Identifier(name)
            path = EXPORTS / f"{name}.csv"
            count = sql.SQL("SELECT COUNT(*) FROM {}").format(table)
            if db.execute(count).fetchone()[0] == 0:
                command = sql.SQL("COPY {} FROM STDIN WITH (FORMAT CSV, HEADER MATCH)").format(table)
                with db.cursor().copy(command) as copy:
                    copy.write(path.read_bytes())

            # A second run verifies the rows instead of inserting duplicates.
            size = db.execute(count).fetchone()[0]
            require(size == len(frame), f"{name} has a different row count. Load cancelled.")
            query = sql.SQL("SELECT * FROM {} ORDER BY 1").format(table)
            records = db.execute(query)
            require([col.name for col in records.description] == list(frame), f"{name} columns differ")
            for row, expected in zip(records, frame.itertuples(index=False, name=None), strict=True):
                for value, source in zip(row, expected):
                    if value is None:
                        require(pd.isna(source), f"{name} has an unexpected NULL")
                    elif isinstance(value, date) and isinstance(source, str):
                        require(value.isoformat() == source, f"{name} date mismatch")
                    else:
                        require(not pd.isna(source) and value == source, f"{name} value mismatch")
            print(f"{name}: CSV {len(frame):,} = PostgreSQL {size:,}. All fields matched.")
    print("Load committed.")


if __name__ == "__main__":
    try:
        load()
    except psycopg.Error as error:
        # Do not print connection details or source records in logs.
        raise SystemExit(f"PostgreSQL error ({error.sqlstate or 'connection'}). "
                         "Check local login, permissions and schema.") from None
