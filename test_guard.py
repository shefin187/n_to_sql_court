from guard import is_safe

assert is_safe("SELECT count(*) FROM cases")
assert is_safe("WITH p AS (SELECT * FROM cases) SELECT * FROM p")
assert not is_safe("DELETE FROM cases")
assert not is_safe("SELECT 1; DROP TABLE cases")
assert not is_safe("WITH d AS (DELETE FROM cases RETURNING *) SELECT * FROM d")
assert not is_safe("SELECT * INTO copy FROM cases")
assert not is_safe("hello there")
print("All guard tests passed.")
