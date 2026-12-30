
import sqlite3

conn = sqlite3.connect("database/brickview.db")
cursor = conn.cursor()

# Get all database tables
cursor.execute("""
    SELECT name
    FROM sqlite_master
    WHERE type = 'table'
    AND name NOT LIKE 'sqlite_%'
""")

tables = cursor.fetchall()

for (table,) in tables:
    print("\n" + "=" * 60)
    print(f"TABLE: {table}")
    print("=" * 60)

    cursor.execute(f'PRAGMA table_info("{table}")')
    columns = cursor.fetchall()

    for column in columns:
        print(
            f"Column: {column[1]:25} "
            f"Type: {column[2]:12} "
            f"Primary Key: {column[5]}"
        )

    cursor.execute(f'PRAGMA foreign_key_list("{table}")')
    foreign_keys = cursor.fetchall()

    print("\nForeign Keys:")
    if foreign_keys:
        for fk in foreign_keys:
            print(f"References: {fk[2]} -> {fk[4]}")
    else:
        print("No foreign keys")

conn.close()
