
import sqlite3
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "brickview.db"

conn = sqlite3.connect(DB_PATH)

query = """
SELECT
    city,
    COUNT(*) AS total_properties,
    ROUND(AVG(latitude), 4) AS avg_latitude,
    ROUND(AVG(longitude), 4) AS avg_longitude,
    MIN(latitude) AS min_latitude,
    MAX(latitude) AS max_latitude,
    MIN(longitude) AS min_longitude,
    MAX(longitude) AS max_longitude
FROM listings
GROUP BY city
ORDER BY city;
"""

df = pd.read_sql_query(query, conn)

print("\nPROPERTY COORDINATE VALIDATION")
print("=" * 100)
print(df.to_string(index=False))

conn.close()
