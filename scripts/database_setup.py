
import json
import sqlite3
import pandas as pd
from pathlib import Path

# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
DB_DIR = BASE_DIR / "database"

DB_DIR.mkdir(exist_ok=True)

DB_PATH = DB_DIR / "brickview.db"


# --------------------------------------------------
# 2. LOAD DATASETS
# --------------------------------------------------

def load_json(filename):
    file_path = RAW_DIR / filename

    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


listings = load_json("listings_final_expanded.json")
attributes = load_json("property_attributes_final_expanded.json")
agents = load_json("agents_cleaned.json")
buyers = load_json("buyers_cleaned.json")

sales = pd.read_csv(RAW_DIR / "sales_cleaned.csv")


# Convert missing values to SQL NULL and booleans to integers
def clean(value):
    if value is None:
        return None

    if pd.isna(value):
        return None

    if hasattr(value, "item"):
        value = value.item()

    if isinstance(value, bool):
        return int(value)

    return value


# --------------------------------------------------
# 3. CREATE DATABASE TABLES
# --------------------------------------------------

connection = sqlite3.connect(DB_PATH)
connection.execute("PRAGMA foreign_keys = ON")

try:
    with connection:

        connection.executescript("""

        CREATE TABLE IF NOT EXISTS agents (
            agent_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            phone TEXT,
            email TEXT,
            commission_rate REAL,
            deals_closed INTEGER,
            rating REAL,
            experience_years INTEGER,
            avg_closing_days INTEGER
        );

        CREATE TABLE IF NOT EXISTS listings (
            listing_id TEXT PRIMARY KEY,
            city TEXT NOT NULL,
            property_type TEXT NOT NULL,
            price REAL NOT NULL,
            area_sqft REAL NOT NULL,
            date_listed TEXT,
            agent_id TEXT NOT NULL,
            latitude REAL,
            longitude REAL,

            FOREIGN KEY (agent_id)
            REFERENCES agents(agent_id)
        );

        CREATE TABLE IF NOT EXISTS property_attributes (
            attribute_id INTEGER PRIMARY KEY,
            listing_id TEXT NOT NULL UNIQUE,
            bedrooms INTEGER,
            bathrooms INTEGER,
            floor_number INTEGER,
            total_floors INTEGER,
            year_built INTEGER,
            is_rented INTEGER,
            tenant_count INTEGER,
            furnishing_status TEXT,
            metro_distance_km REAL,
            parking_available INTEGER,
            power_backup INTEGER,

            FOREIGN KEY (listing_id)
            REFERENCES listings(listing_id)
        );

        CREATE TABLE IF NOT EXISTS sales (
            listing_id TEXT PRIMARY KEY,
            sale_price REAL NOT NULL,
            date_sold TEXT,
            days_on_market REAL,

            FOREIGN KEY (listing_id)
            REFERENCES listings(listing_id)
        );

        CREATE TABLE IF NOT EXISTS buyers (
            buyer_id INTEGER PRIMARY KEY,
            sale_id TEXT NOT NULL,
            buyer_type TEXT,
            payment_mode TEXT,
            loan_taken INTEGER,
            loan_provider TEXT,
            loan_amount REAL,

            FOREIGN KEY (sale_id)
            REFERENCES sales(listing_id)
        );

        CREATE INDEX IF NOT EXISTS idx_listings_city
        ON listings(city);

        CREATE INDEX IF NOT EXISTS idx_listings_agent
        ON listings(agent_id);

        CREATE INDEX IF NOT EXISTS idx_listings_type
        ON listings(property_type);

        CREATE INDEX IF NOT EXISTS idx_sales_date
        ON sales(date_sold);

        """)

        # --------------------------------------------------
        # 4. INSERT AGENT DATA
        # --------------------------------------------------

        connection.executemany("""
            INSERT INTO agents VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, [
            (
                clean(r["Agent_ID"]),
                clean(r["Name"]),
                clean(r["Phone"]),
                clean(r["Email"]),
                clean(r["commission_rate"]),
                clean(r["deals_closed"]),
                clean(r["rating"]),
                clean(r["experience_years"]),
                clean(r["avg_closing_days"])
            )
            for r in agents
        ])

        # --------------------------------------------------
        # 5. INSERT LISTINGS
        # --------------------------------------------------

        connection.executemany("""
            INSERT INTO listings VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, [
            (
                clean(r["Listing_ID"]),
                clean(r["City"]),
                clean(r["Property_Type"]),
                clean(r["Price"]),
                clean(r["Sqft"]),
                clean(r["Date_Listed"]),
                clean(r["Agent_ID"]),
                clean(r["Latitude"]),
                clean(r["Longitude"])
            )
            for r in listings
        ])

        # --------------------------------------------------
        # 6. INSERT PROPERTY ATTRIBUTES
        # --------------------------------------------------

        connection.executemany("""
            INSERT INTO property_attributes
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, [
            (
                clean(r["attribute_id"]),
                clean(r["listing_id"]),
                clean(r["bedrooms"]),
                clean(r["bathrooms"]),
                clean(r["floor_number"]),
                clean(r["total_floors"]),
                clean(r["year_built"]),
                clean(r["is_rented"]),
                clean(r["tenant_count"]),
                clean(r["furnishing_status"]),
                clean(r["metro_distance_km"]),
                clean(r["parking_available"]),
                clean(r["power_backup"])
            )
            for r in attributes
        ])

        # --------------------------------------------------
        # 7. INSERT SALES
        # --------------------------------------------------

        connection.executemany("""
            INSERT INTO sales VALUES (?, ?, ?, ?)
        """, [
            (
                clean(r["Listing_ID"]),
                clean(r["Sale_Price"]),
                clean(r["Date_Sold"]),
                clean(r["Days_on_Market"])
            )
            for r in sales.to_dict("records")
        ])

        # --------------------------------------------------
        # 8. INSERT BUYERS
        # --------------------------------------------------

        connection.executemany("""
            INSERT INTO buyers VALUES (?, ?, ?, ?, ?, ?, ?)
        """, [
            (
                clean(r["buyer_id"]),
                clean(r["sale_id"]),
                clean(r["buyer_type"]),
                clean(r["payment_mode"]),
                clean(r["loan_taken"]),
                clean(r["loan_provider"]),
                clean(r["loan_amount"])
            )
            for r in buyers
        ])

    print("\nDATABASE CREATED SUCCESSFULLY!")

    print("\nINSERTED RECORD COUNTS")
    print("=" * 40)

    for table in [
        "agents",
        "listings",
        "property_attributes",
        "sales",
        "buyers"
    ]:
        count = connection.execute(
            f"SELECT COUNT(*) FROM {table}"
        ).fetchone()[0]

        print(f"{table}: {count}")

    # Check foreign key integrity
    errors = connection.execute(
        "PRAGMA foreign_key_check"
    ).fetchall()

    print("\nForeign key errors:", len(errors))

    print("\nDatabase location:", DB_PATH)

finally:
    connection.close()
