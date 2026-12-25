"""Export each numbered PostgreSQL report using one read-only transaction."""
import csv
from pathlib import Path

import psycopg
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[3]
OUTPUT = ROOT / "data/analytics"


def main():
    """Run the 15 reports against a consistent snapshot and export UTF-8 CSVs."""
    load_dotenv(ROOT / ".env")
    queries = sorted((ROOT / "sql/analysis").glob("[0-9][0-9]_*.sql"))
    if [q.name[:2] for q in queries] != [f"{i:02}" for i in range(1, 16)]:
        raise ValueError("Expected exactly one query for each number from 01 through 15.")
    results = {}
    with psycopg.connect(options="-c default_transaction_read_only=on", connect_timeout=5) as db:
        db.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")
        db.execute("SET LOCAL TIME ZONE 'Asia/Kolkata'")
        for path in queries:
            cursor = db.execute(path.read_text(encoding="utf-8"))
            results[path.stem] = ([col.name for col in cursor.description], cursor.fetchall())

    OUTPUT.mkdir(exist_ok=True)
    for name, (columns, rows) in results.items():
        with (OUTPUT / f"{name}.csv").open("w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(columns)
            writer.writerows(rows)
        print(f"{name}: {len(rows)} rows")


if __name__ == "__main__":
    try:
        main()
    except psycopg.OperationalError:
        raise SystemExit("Cannot connect. Check the local server and private .env.") from None
