"""Ask a question in English, get rows from PostgreSQL."""
import os

import psycopg
from dotenv import load_dotenv
from langchain_groq import ChatGroq

from guard import is_safe

SCHEMA = """Table cases(id, case_type, district, filed_on DATE, disposed_on DATE, judge_id)
Table judges(id, name)
cases.judge_id joins to judges.id
case_type is one of: bail, civil, criminal, writ
district is one of: Ernakulam, Kollam, Kozhikode, Thrissur
disposed_on IS NULL means the case is pending."""

EXAMPLES = """Question: How many bail cases are pending?
SQL: SELECT count(*) FROM cases WHERE case_type = 'bail' AND disposed_on IS NULL

Question: How many cases does each judge have?
SQL: SELECT j.name, count(*) FROM cases c JOIN judges j ON j.id = c.judge_id GROUP BY j.name

Question: What is the weather today?
SQL: NOT_ANSWERABLE"""


def make_sql(question: str, error: str = "") -> str:
    llm = ChatGroq(model=os.environ["MODEL"], temperature=0)
    prompt = (f"Write one PostgreSQL SELECT query for the question.\n{SCHEMA}\n"
              "Return only the SQL. If the question cannot be answered from these "
              f"tables, return NOT_ANSWERABLE.\n\n{EXAMPLES}\n\nQuestion: {question}")
    if error:
        prompt += f"\nYour last query failed with this error. Fix it: {error}"
    reply = llm.invoke(prompt).content.strip()
    return reply.removeprefix("```sql").strip("`").strip()


def run(sql: str):
    if not is_safe(sql):
        raise ValueError("Blocked: only a single SELECT is allowed.")
    with psycopg.connect(os.environ["DB_URL"]) as conn:
        conn.read_only = True
        conn.execute("SET statement_timeout = '5s'")
        return conn.execute(sql).fetchmany(50)


def answer(question: str):
    error = ""
    for attempt in (1, 2):  # the first try and one retry
        sql = make_sql(question, error)
        if sql == "NOT_ANSWERABLE":
            print("I can only answer questions about cases and judges.")
            return
        print("SQL:", sql)
        try:
            for row in run(sql):
                print(row)
            return
        except psycopg.errors.ProgrammingError as problem:  # wrong SQL
            if attempt == 2:
                raise
            error = str(problem)
            print("Query failed, trying once more.")


if __name__ == "__main__":
    load_dotenv()
    while question := input("\nQuestion (Enter to quit): ").strip():
        try:
            answer(question)
        except Exception as problem:  # keep the loop running
            print("Error:", problem)