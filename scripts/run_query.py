
import sqlite3
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "database" / "brickview.db"
SQL_PATH = BASE_DIR / "queries" / "analysis_queries.sql"

# Read SQL query
with open(SQL_PATH, "r", encoding="utf-8") as file:
    query = file.read()

# Connect to SQLite database
connection = sqlite3.connect(DB_PATH)

# Execute query
result = pd.read_sql_query(query, connection)

print("\nSQL QUERY RESULTS")
print("=" * 60)

print(result.to_string(index=False))

connection.close()
