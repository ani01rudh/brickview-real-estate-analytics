
import sqlite3
import pandas as pd
from pathlib import Path

# Project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Database location
DB_PATH = BASE_DIR / "database" / "brickview.db"

# SQL files
QUERY_FILES = [
    BASE_DIR / "queries" / "01_property_pricing" / "01_property_pricing.sql",
    BASE_DIR / "queries" / "02_sales_market" / "02_sales_market.sql",
    BASE_DIR / "queries" / "03_agent_performance" / "03_agent_performance.sql",
    BASE_DIR / "queries" / "04_buyer_financing" / "04_buyer_financing.sql"
]


def clean_sql(sql_content):
    """Remove standalone SQL comments."""
    cleaned_lines = []

    for line in sql_content.splitlines():
        if not line.strip().startswith("--"):
            cleaned_lines.append(line)

    return "\n".join(cleaned_lines)


def execute_queries():

    if not DB_PATH.exists():
        print(f"ERROR: Database not found: {DB_PATH}")
        return

    conn = sqlite3.connect(DB_PATH)

    total_queries = 0
    successful_queries = 0
    failed_queries = 0

    try:

        for file_path in QUERY_FILES:

            print("\n" + "=" * 80)
            print(f"FILE: {file_path.name}")
            print("=" * 80)

            if not file_path.exists():
                print(f"ERROR: File not found: {file_path}")
                failed_queries += 1
                continue

            sql_content = file_path.read_text(encoding="utf-8")

            # Remove comments before splitting
            cleaned_sql = clean_sql(sql_content)

            # Split SQL statements
            queries = [
                q.strip()
                for q in cleaned_sql.split(";")
                if q.strip()
            ]

            for index, query in enumerate(queries, start=1):

                total_queries += 1

                print(f"\n{'-' * 60}")
                print(f"QUERY {index}")
                print("-" * 60)

                try:
                    result = pd.read_sql_query(query, conn)

                    print(f"Rows returned: {len(result)}")

                    if result.empty:
                        print("No records found.")
                    else:
                        print(result.to_string(index=False))

                    successful_queries += 1

                except Exception as error:

                    failed_queries += 1

                    print("QUERY FAILED!")
                    print(f"Error: {error}")

    finally:
        conn.close()

    print("\n" + "=" * 80)
    print("FINAL EXECUTION SUMMARY")
    print("=" * 80)

    print(f"Total queries: {total_queries}")
    print(f"Successful queries: {successful_queries}")
    print(f"Failed queries: {failed_queries}")

    if failed_queries == 0 and total_queries == 30:
        print("\nALL 30 QUERIES EXECUTED SUCCESSFULLY!")
    else:
        print("\nPlease review the failed queries.")


if __name__ == "__main__":
    execute_queries()
