# Ask the case database (practice project, made-up data)

## Run it
1. Install PostgreSQL, then create the database: `createdb -U postgres courtdb`
2. `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and fill it in.
4. `python test_guard.py`
5. `python seed.py`
6. `python ask.py`

## Day plan
- 30 Dec: run it and read every line.
- 31 Dec: write 10 questions with hand-written SQL, then compare results.
- 1 Jan: add a `judges` table and join it.
- 2 Jan: add few-shot examples and retry once when the SQL fails.
- 3 Jan: rebuild from an empty folder without AI help.

## Questions to try
- How many bail cases are pending?
- Which district has the most pending cases?
- Average days to dispose of a civil case?
