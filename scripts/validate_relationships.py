
import pandas as pd
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"


def load_json(filename):
    with open(RAW_DIR / filename, "r", encoding="utf-8") as f:
        return pd.DataFrame(json.load(f))


# Load datasets
listings = load_json("listings_final_expanded.json")
attributes = load_json("property_attributes_final_expanded.json")
agents = load_json("agents_cleaned.json")
buyers = load_json("buyers_cleaned.json")

sales = pd.read_csv(RAW_DIR / "sales_cleaned.csv")


def check_relationship(name, source, target, source_col, target_col):
    source_ids = set(source[source_col].dropna())
    target_ids = set(target[target_col].dropna())

    missing = source_ids - target_ids

    print(f"\n{name}")
    print("-" * 50)
    print("Source unique IDs:", len(source_ids))
    print("Matching IDs:", len(source_ids & target_ids))
    print("Unmatched IDs:", len(missing))

    if missing:
        print("Sample unmatched IDs:", list(missing)[:5])


print("\nDUPLICATE ID CHECK")
print("=" * 50)

print("Duplicate Listing IDs:",
      listings["Listing_ID"].duplicated().sum())

print("Duplicate Attribute Listing IDs:",
      attributes["listing_id"].duplicated().sum())

print("Duplicate Agent IDs:",
      agents["Agent_ID"].duplicated().sum())

print("Duplicate Sales Listing IDs:",
      sales["Listing_ID"].duplicated().sum())

print("Duplicate Buyer IDs:",
      buyers["buyer_id"].duplicated().sum())


print("\nRELATIONSHIP VALIDATION")
print("=" * 50)

check_relationship(
    "Listings -> Property Attributes",
    listings, attributes,
    "Listing_ID", "listing_id"
)

check_relationship(
    "Listings -> Agents",
    listings, agents,
    "Agent_ID", "Agent_ID"
)

check_relationship(
    "Sales -> Listings",
    sales, listings,
    "Listing_ID", "Listing_ID"
)

check_relationship(
    "Buyers -> Sales (using listing IDs)",
    buyers, sales,
    "sale_id", "Listing_ID"
)


print("\nBUYER ANALYSIS")
print("=" * 50)

print("Total buyers:", len(buyers))
print("Unique buyer sale references:",
      buyers["sale_id"].nunique())

print("Buyers without loans:",
      (~buyers["loan_taken"]).sum())

print("Buyers with loans:",
      buyers["loan_taken"].sum())


print("\nVALIDATION COMPLETED")
