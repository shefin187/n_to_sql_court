"""Adds made-up judges and gives every case one judge."""
import os

import psycopg
from dotenv import load_dotenv

load_dotenv()

with psycopg.connect(os.environ["ADMIN_DB_URL"]) as conn:
    conn.execute("ALTER TABLE cases DROP COLUMN IF EXISTS judge_id")
    conn.execute("DROP TABLE IF EXISTS judges")
    conn.execute("CREATE TABLE judges (id SERIAL PRIMARY KEY, name TEXT NOT NULL)")
    for name in ["Judge A", "Judge B", "Judge C", "Judge D", "Judge E"]:
        conn.execute("INSERT INTO judges (name) VALUES (%s)", (name,))
    conn.execute("ALTER TABLE cases ADD COLUMN judge_id INT REFERENCES judges(id)")
    conn.execute("UPDATE cases SET judge_id = id %% 5 + 1", ())
    conn.execute("GRANT SELECT ON judges TO court_reader")

print("Added 5 made-up judges.")