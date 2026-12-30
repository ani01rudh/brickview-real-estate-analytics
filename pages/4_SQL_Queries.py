
import sqlite3
import re
from pathlib import Path

import pandas as pd
import streamlit as st

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="BrickView - SQL Queries",
    page_icon="🧮",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "brickview.db"
QUERIES_DIR = BASE_DIR / "queries"

QUERY_FILES = {
    "Property & Pricing": QUERIES_DIR / "01_property_pricing" / "01_property_pricing.sql",
    "Sales & Market": QUERIES_DIR / "02_sales_market" / "02_sales_market.sql",
    "Agent Performance": QUERIES_DIR / "03_agent_performance" / "03_agent_performance.sql",
    "Buyer & Financing": QUERIES_DIR / "04_buyer_financing" / "04_buyer_financing.sql",
}


# --------------------------------------------------
# DATABASE CONNECTION
# --------------------------------------------------

def get_connection():
    return sqlite3.connect(DB_PATH)


# --------------------------------------------------
# LOAD AND SPLIT SQL QUERIES
# --------------------------------------------------

def load_queries(file_path):
    if not file_path.exists():
        return []

    sql_text = file_path.read_text(encoding="utf-8")
    queries = []
    current_statement = ""

    for line in sql_text.splitlines():
        current_statement += line + "\n"

        if sqlite3.complete_statement(current_statement):
            statement = current_statement.strip()
            current_statement = ""

            # Ignore empty statements and comment-only blocks
            executable_lines = [
                line for line in statement.splitlines()
                if line.strip() and not line.strip().startswith("--")
            ]

            if executable_lines:
                queries.append(statement)

    # Handle a final statement without a trailing semicolon
    if current_statement.strip():
        statement = current_statement.strip()
        executable_lines = [
            line for line in statement.splitlines()
            if line.strip() and not line.strip().startswith("--")
        ]

        if executable_lines:
            queries.append(statement)

    return queries


# --------------------------------------------------
# EXTRACT QUERY LABEL
# --------------------------------------------------

def get_query_label(sql, index):
    match = re.search(r"Q\s*0*(\d+)", sql, re.IGNORECASE)

    if match:
        return f"Q{int(match.group(1)):02d}"

    return f"Query {index}"


# --------------------------------------------------
# EXECUTE QUERY
# --------------------------------------------------

def execute_query(sql):
    try:
        with get_connection() as conn:
            df = pd.read_sql_query(sql, conn)

        return df, None

    except Exception as error:
        return None, str(error)


# --------------------------------------------------
# PAGE HEADER
# --------------------------------------------------

st.title("🧮 SQL Queries & Analysis")
st.write(
    "Explore the 30 SQL analysis questions used in the "
    "BrickView Real Estate Analytics Platform."
)

st.divider()


# --------------------------------------------------
# CATEGORY SELECTION
# --------------------------------------------------

category = st.selectbox(
    "Select Analysis Category",
    list(QUERY_FILES.keys())
)

selected_file = QUERY_FILES[category]
queries = load_queries(selected_file)

st.subheader(category)

if not selected_file.exists():
    st.error(f"SQL file not found: {selected_file}")
    st.stop()

if not queries:
    st.warning("No SQL queries were found in this file.")
    st.stop()

st.caption(f"{len(queries)} queries available in this category.")

# --------------------------------------------------
# DISPLAY EACH QUERY AND ITS RESULT
# --------------------------------------------------

for index, sql in enumerate(queries, start=1):

    query_label = get_query_label(sql, index)

    with st.expander(
        f"{query_label} — View SQL and Results",
        expanded=False
    ):

        st.markdown("#### SQL Query")

        st.code(sql, language="sql")

        if st.button(
            f"Run {query_label}",
            key=f"run_{category}_{index}"
        ):

            result, error = execute_query(sql)

            if error:
                st.error(f"Query execution failed: {error}")

            else:
                st.success("Query executed successfully.")

                st.markdown("#### Query Output")

                if result.empty:
                    st.info("The query executed successfully but returned no rows.")
                else:
                    st.dataframe(
                        result,
                        use_container_width=True,
                        hide_index=True
                    )

                    st.caption(
                        f"Rows returned: {len(result)}"
                    )
