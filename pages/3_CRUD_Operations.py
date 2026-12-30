
import sqlite3
from pathlib import Path

import pandas as pd
import streamlit as st


# =====================================================
# 1. PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="BrickView | CRUD Operations",
    page_icon="🗄️",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "brickview.db"

TABLES = [
    "listings",
    "property_attributes",
    "agents",
    "sales",
    "buyers"
]


# =====================================================
# 2. DATABASE CONNECTION
# =====================================================

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def quote_identifier(name):
    return '"' + name.replace('"', '""') + '"'


# =====================================================
# 3. SCHEMA INFORMATION
# =====================================================

def get_schema(table):

    conn = get_connection()

    try:
        return conn.execute(
            f"PRAGMA table_info({quote_identifier(table)})"
        ).fetchall()

    finally:
        conn.close()


def get_records(table):

    conn = get_connection()

    try:
        return pd.read_sql_query(
            f"SELECT rowid AS __rowid__, * "
            f"FROM {quote_identifier(table)}",
            conn
        )

    finally:
        conn.close()


# =====================================================
# 4. VALUE CONVERSION
# =====================================================

def convert_value(value, column):

    if value == "":
        if column[3] == 1 or column[5] == 1:
            raise ValueError(
                f"{column[1]} cannot be empty."
            )
        return None

    data_type = column[2].upper()

    if "INT" in data_type:
        return int(value)

    if any(x in data_type for x in [
        "REAL", "FLOAT", "DOUBLE", "NUMERIC"
    ]):
        return float(value)

    return value


# =====================================================
# 5. CREATE RECORD
# =====================================================

def create_record(table, schema):

    st.subheader("➕ Add New Record")

    columns = [
        col for col in schema
        if not (
            col[5] == 1 and
            col[2].upper() == "INTEGER"
        )
    ]

    with st.form(f"create_record_form_{table}"):

        values = {}

        for col in columns:

            name = col[1]
            data_type = col[2]

            values[name] = st.text_input(
                name.replace("_", " ").title(),
                key=f"create_{table}_{name}",
                help=f"Database type: {data_type}"
            )

        submitted = st.form_submit_button(
            "Add Record",
            type="primary"
        )

        if submitted:

            try:

                converted = {
                    name: convert_value(
                        value,
                        next(c for c in schema if c[1] == name)
                    )
                    for name, value in values.items()
                }

                column_names = list(converted.keys())

                placeholders = ", ".join(
                    ["?"] * len(column_names)
                )

                sql = (
                    f"INSERT INTO {quote_identifier(table)} "
                    f"({', '.join(map(quote_identifier, column_names))}) "
                    f"VALUES ({placeholders})"
                )

                conn = get_connection()

                try:
                    conn.execute(
                        sql,
                        list(converted.values())
                    )
                    conn.commit()

                finally:
                    conn.close()

                st.success("Record added successfully!")
                st.rerun()

            except Exception as e:
                st.error(f"Unable to add record: {e}")


# =====================================================
# 6. UPDATE RECORD
# =====================================================

def update_record(table, schema, records):

    st.subheader("✏️ Update Existing Record")

    if records.empty:
        st.info("No records available.")
        return

    row_ids = records["__rowid__"].tolist()

    selected_id = st.selectbox(
        "Select record to update",
        row_ids,
        format_func=lambda x: f"Record ID: {x}",
        key=f"update_select_{table}"
    )

    current = records[
        records["__rowid__"] == selected_id
    ].iloc[0]

    with st.form(f"update_form_{table}"):

        values = {}

        for col in schema:

            name = col[1]

            if col[5] == 1:
                continue

            old_value = current[name]

            if pd.isna(old_value):
                old_value = ""

            values[name] = st.text_input(
                name.replace("_", " ").title(),
                value=str(old_value),
                key=f"update_{table}_{name}"
            )

        submitted = st.form_submit_button(
            "Update Record",
            type="primary"
        )

        if submitted:

            try:

                converted = {
                    name: convert_value(
                        value,
                        next(c for c in schema if c[1] == name)
                    )
                    for name, value in values.items()
                }

                assignments = ", ".join(
                    f"{quote_identifier(name)} = ?"
                    for name in converted
                )

                sql = (
                    f"UPDATE {quote_identifier(table)} "
                    f"SET {assignments} WHERE rowid = ?"
                )

                conn = get_connection()

                try:
                    conn.execute(
                        sql,
                        list(converted.values()) + [selected_id]
                    )
                    conn.commit()

                finally:
                    conn.close()

                st.success("Record updated successfully!")
                st.rerun()

            except Exception as e:
                st.error(f"Unable to update record: {e}")


# =====================================================
# 7. DELETE RECORD - CORRECTED
# =====================================================

def delete_record(table, records):

    st.subheader("🗑️ Delete Records")

    if records.empty:
        st.info("No records available.")
        return

    st.write(
        "Select the record(s) you want to delete."
    )

    # Keep actual SQLite row ID in the displayed table

    display_records = records.copy()

    display_records = display_records.rename(
        columns={"__rowid__": "Database Row ID"}
    )

    display_records.insert(
        0,
        "Select",
        False
    )

    editor_key = f"delete_editor_{table}"

    edited_records = st.data_editor(
        display_records,
        hide_index=True,
        width="stretch",
        disabled=[
            col for col in display_records.columns
            if col != "Select"
        ],
        column_config={
            "Select": st.column_config.CheckboxColumn(
                "Select",
                help="Tick to select a record",
                default=False
            ),
            "Database Row ID": st.column_config.NumberColumn(
                "Database Row ID",
                format="%d"
            )
        },
        key=editor_key
    )

    # Extract the actual database row IDs

    selected_ids = edited_records.loc[
        edited_records["Select"] == True,
        "Database Row ID"
    ].tolist()

    selected_ids = [
        int(record_id)
        for record_id in selected_ids
    ]

    st.caption(
        f"Selected records: {len(selected_ids)}"
    )

    st.warning(
        "Deleting records is permanent. "
        "Foreign-key constraints may prevent deletion "
        "if related records exist."
    )

    # First delete button

    if st.button(
        "🗑️ Delete Selected Record(s)",
        type="primary",
        disabled=len(selected_ids) == 0,
        key=f"delete_button_{table}"
    ):

        st.session_state[
            f"pending_delete_{table}"
        ] = selected_ids

    # Confirmation section

    pending_key = f"pending_delete_{table}"

    if pending_key in st.session_state:

        pending_ids = st.session_state[pending_key]

        st.error(
            f"Are you sure you want to delete "
            f"{len(pending_ids)} selected record(s)?"
        )

        col1, col2 = st.columns(2)

        with col1:

            if st.button(
                "Yes, Delete",
                type="primary",
                key=f"confirm_delete_{table}"
            ):

                conn = get_connection()

                try:

                    placeholders = ", ".join(
                        ["?"] * len(pending_ids)
                    )

                    cursor = conn.execute(
                        f"DELETE FROM {quote_identifier(table)} "
                        f"WHERE rowid IN ({placeholders})",
                        pending_ids
                    )

                    deleted_count = cursor.rowcount

                    conn.commit()

                    st.session_state.pop(
                        pending_key,
                        None
                    )

                    st.session_state.pop(
                        editor_key,
                        None
                    )

                    if deleted_count > 0:

                        st.success(
                            f"{deleted_count} record(s) deleted successfully!"
                        )

                    else:

                        st.warning(
                            "No matching records were found."
                        )

                    st.rerun()

                except sqlite3.IntegrityError as e:

                    conn.rollback()

                    st.error(
                        "Foreign-key constraint prevented deletion. "
                        f"Details: {e}"
                    )

                except Exception as e:

                    conn.rollback()

                    st.error(
                        f"Unable to delete records: {e}"
                    )

                finally:
                    conn.close()

        with col2:

            if st.button(
                "Cancel",
                key=f"cancel_delete_{table}"
            ):

                st.session_state.pop(
                    pending_key,
                    None
                )

                st.rerun()


# =====================================================
# 8. MAIN CRUD INTERFACE
# =====================================================

st.title("🗄️ BrickView - Database Management")

st.markdown(
    "Manage property listings, agents, sales, "
    "property attributes and buyer information."
)

st.divider()

if not DB_PATH.exists():

    st.error("Database file not found.")
    st.stop()

selected_table = st.selectbox(
    "Select Database Table",
    TABLES
)

try:

    schema = get_schema(selected_table)
    records = get_records(selected_table)

    if not schema:

        st.error("Table not found or schema is empty.")
        st.stop()

    st.subheader(
        f"📋 {selected_table.replace('_', ' ').title()}"
    )

    st.dataframe(
        records.drop(columns=["__rowid__"]),
        width="stretch",
        hide_index=True
    )

    st.caption(
        f"Total records: {len(records):,}"
    )

    st.divider()

    create_tab, update_tab, delete_tab = st.tabs([
        "➕ Create",
        "✏️ Update",
        "🗑️ Delete"
    ])

    with create_tab:
        create_record(selected_table, schema)

    with update_tab:
        update_record(selected_table, schema, records)

    with delete_tab:
        delete_record(selected_table, records)

except Exception as e:

    st.error(f"CRUD page error: {e}")


# =====================================================
# 9. FOOTER
# =====================================================

st.divider()

st.caption(
    "BrickView | Real Estate Analytics Platform | "
    "SQLite Database Management"
)
