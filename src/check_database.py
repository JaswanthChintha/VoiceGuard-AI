
from src.database.db import get_connection

connection = get_connection()

total = connection.execute(
    "SELECT COUNT(*) FROM conversations"
).fetchone()[0]

violations = connection.execute(
    "SELECT COUNT(*) FROM violations"
).fetchone()[0]

benchmark = connection.execute(
    "SELECT COUNT(*) FROM conversations WHERE conversation_id LIKE ?",
    ("BENCH-%",)
).fetchone()[0]

print("Total conversations:", total)
print("Total violations:", violations)
print("Benchmark records:", benchmark)

connection.close()
