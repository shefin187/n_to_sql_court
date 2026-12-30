"""Allows only a single SELECT query. The read-only DB user is the second lock."""
import sqlglot
from sqlglot import exp

BLOCKED = (exp.Insert, exp.Update, exp.Delete, exp.Drop, exp.Create,
           exp.Alter, exp.Into, exp.Command)


def is_safe(sql: str) -> bool:
    try:
        statements = sqlglot.parse(sql, read="postgres")
    except sqlglot.errors.SqlglotError:
        return False
    if len(statements) != 1 or not isinstance(statements[0], exp.Query):
        return False
    return statements[0].find(*BLOCKED) is None
