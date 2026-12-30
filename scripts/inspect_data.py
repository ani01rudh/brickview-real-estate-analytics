
import pandas as pd
import json
from pathlib import Path

# Project directory
BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"

# Dataset files
files = {
    "Listings": "listings_final_expanded.json",
    "Property Attributes": "property_attributes_final_expanded.json",
    "Agents": "agents_cleaned.json",
    "Sales": "sales_cleaned.csv",
    "Buyers": "buyers_cleaned.json"
}


def inspect_dataset(name, filename):
    file_path = RAW_DIR / filename

    print("\n" + "=" * 65)
    print(f"DATASET: {name}")
    print("=" * 65)

    if not file_path.exists():
        print(f"ERROR: File not found: {filename}")
        return

    try:
        if filename.endswith(".csv"):
            df = pd.read_csv(file_path)

        else:
            with open(file_path, "r", encoding="utf-8") as file:
                data = json.load(file)

            print("JSON root type:", type(data).__name__)

            if isinstance(data, list):
                print("Number of JSON records:", len(data))
                if data and isinstance(data[0], dict):
                    print("First record keys:", list(data[0].keys()))

            elif isinstance(data, dict):
                print("Top-level JSON keys:", list(data.keys()))

            df = pd.json_normalize(data)

        print("\nShape:", df.shape)

        print("\nColumns:")
        print(df.columns.tolist())

        print("\nData Types:")
        print(df.dtypes)

        print("\nMissing Values:")
        print(df.isnull().sum())

        print("\nFirst 5 Records:")
        print(df.head())

    except Exception as e:
        print("ERROR:", e)


# Inspect all five datasets
for name, filename in files.items():
    inspect_dataset(name, filename)

print("\n" + "=" * 65)
print("DATASET INSPECTION COMPLETED")
print("=" * 65)
