"""Creates the cases table, fills it with made-up data and a read-only user."""
import os
import random
from datetime import date, timedelta

import psycopg
from dotenv import load_dotenv

load_dotenv()
random.seed(42)  # same data every run

TYPES = ["bail", "civil", "criminal", "writ"]
DISTRICTS = ["Ernakulam", "Kollam", "Kozhikode", "Thrissur"]

with psycopg.connect(os.environ["ADMIN_DB_URL"]) as conn:
    conn.execute("DROP TABLE IF EXISTS cases")
    conn.execute("""
        CREATE TABLE cases (
            id          SERIAL PRIMARY KEY,
            case_type   TEXT NOT NULL,
            district    TEXT NOT NULL,
            filed_on    DATE NOT NULL,
            disposed_on DATE            -- NULL means still pending
        )""")
    for _ in range(500):
        filed = date(2024, 1, 1) + timedelta(days=random.randrange(1000))
        disposed = filed + timedelta(days=random.randrange(10, 90))
        conn.execute(
            "INSERT INTO cases (case_type, district, filed_on, disposed_on) "
            "VALUES (%s, %s, %s, %s)",
            (random.choice(TYPES), random.choice(DISTRICTS), filed,
             disposed if random.random() < 0.6 else None),
        )
    exists = conn.execute(
        "SELECT 1 FROM pg_roles WHERE rolname = 'court_reader'").fetchone()
    if not exists:
        conn.execute("CREATE ROLE court_reader LOGIN PASSWORD 'reader_pass'")
    conn.execute("GRANT SELECT ON cases TO court_reader")

print("Created 500 made-up cases.")