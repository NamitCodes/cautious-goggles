import streamlit as st
import pandas as pd
import sqlite3
from datetime import datetime

st.set_page_config(layout="wide", page_title="Logistics Portal")

# Database connection helper
def get_db_connection():
    return sqlite3.connect('inventory.db')

# Simple Session State for Login
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.role = None
    st.session_state.user = None

# --- AUTHENTICATION UI ---
if not st.session_state.logged_in:
    st.title("🔐 Login to Warehouse Portal")
    user = st.text_input("Username")
    pw = st.text_input("Password", type="password")
    if st.button("Login"):
        if user == "admin" and pw == "admin":
            st.session_state.logged_in = True
            st.session_state.role = "admin"
            st.rerun()
        elif user == "client1" and pw == "client1":
            st.session_state.logged_in = True
            st.session_state.role = "client"
            st.session_state.user = "HYUNDAI MARINE" 
            st.rerun()
        else:
            st.error("Invalid credentials")

# --- APP CONTENT ---
else:
    st.sidebar.title(f"Welcome, {st.session_state.role}")
    if st.sidebar.button("Logout"):
        st.session_state.logged_in = False
        st.rerun()

    # --- ADMIN VIEW (WAREHOUSE TEAM) ---
# --- ADMIN VIEW (WAREHOUSE TEAM) ---
    if st.session_state.role == "admin":
        st.title("🏗️ Warehouse Management (Admin)")
        
        # 1. ADD NEW ENTRY
        with st.expander("➕ Add New Cargo Entry"):
            with st.form("entry_form"):
                col1, col2 = st.columns(2)
                in_date = col1.date_input("IN Date")
                vessel = col1.text_input("Vessel Name")
                customer = col2.selectbox("Assign to Customer", ["HYUNDAI MARINE", "VIKING", "ALFA LAVAL"])
                po = col2.text_input("PO Number")
                qty = col1.number_input("Quantity", min_value=1)
                
                if st.form_submit_button("Save to Database"):
                    conn = get_db_connection()
                    c = conn.cursor()
                    # Standardizing date format to DD-MM-YYYY
                    c.execute("INSERT INTO inventory (in_date, vessel, customer_name, po_number, qty) VALUES (?,?,?,?,?)",
                              (in_date.strftime('%d-%m-%Y'), vessel, customer, po, qty))
                    conn.commit()
                    conn.close()
                    st.success("Entry Saved!")
                    st.rerun()

        # FIX: Explicitly select 'rowid' as 'id' to ensure the DataFrame has an ID column
        conn = get_db_connection()
        df = pd.read_sql_query("SELECT rowid as id, * FROM inventory", conn)
        conn.close()

        # 2. UPDATE & DELETE SECTION
        if not df.empty:
            with st.expander("📝 Edit or Delete Existing Entry"):
                # Use the newly created 'id' column for the selection
                record_id = st.selectbox(
                    "Select Record to Modify", 
                    options=df['id'].tolist(),
                    format_func=lambda x: f"ID {x}: {df[df['id']==x]['vessel'].values[0]} (PO: {df[df['id']==x]['po_number'].values[0]})"
                )
                
                selected_row = df[df['id'] == record_id].iloc[0]
                
                col_edit1, col_edit2 = st.columns(2)
                with col_edit1:
                    up_vessel = st.text_input("Edit Vessel", value=selected_row['vessel'])
                    up_qty = st.number_input("Edit Qty", value=int(selected_row['qty']))
                with col_edit2:
                    up_po = st.text_input("Edit PO", value=selected_row['po_number'])
                    st.write("---")
                    confirm_del = st.checkbox("Confirm Deletion")
                
                btn_col1, btn_col2 = st.columns(2)
                if btn_col1.button("Update Record"):
                    conn = get_db_connection()
                    c = conn.cursor()
                    # Use 'rowid' in the WHERE clause to ensure accuracy
                    c.execute("UPDATE inventory SET vessel=?, qty=?, po_number=? WHERE rowid=?", 
                             (up_vessel, up_qty, up_po, int(record_id)))
                    conn.commit()
                    conn.close()
                    st.success("Updated successfully!")
                    st.rerun()
                
                if btn_col2.button("🗑️ Delete Record", type="primary"):
                    if confirm_del:
                        conn = get_db_connection()
                        c = conn.cursor()
                        c.execute("DELETE FROM inventory WHERE rowid=?", (int(record_id),))
                        conn.commit()
                        conn.close()
                        st.warning("Record Deleted.")
                        st.rerun()
                    else:
                        st.error("Please check 'Confirm Deletion' first.")

        # 3. SHOW ALL INVENTORY (Admin view)
        st.subheader("Current Inventory Overview")
        search_query = st.text_input("🔍 Quick Search (Vessel or PO)", "")
        if search_query:
            df = df[df['vessel'].str.contains(search_query, case=False) | df['po_number'].str.contains(search_query, case=False)]
        
        # Date fix for Admin view
        if not df.empty:
            df['in_date'] = pd.to_datetime(df['in_date'], dayfirst=True, errors='coerce')
        st.dataframe(df, use_container_width=True)

    # --- CLIENT VIEW (CUSTOMER) ---
    else:
        st.title(f"📦 My Inventory: {st.session_state.user}")
        
        conn = get_db_connection()
        query = "SELECT * FROM inventory WHERE customer_name = ?"
        df = pd.read_sql_query(query, conn, params=(st.session_state.user,))
        conn.close()
        
        if not df.empty:
            # FIX: Use dayfirst=True and errors='coerce' to handle format mismatch gracefully
            df['in_date'] = pd.to_datetime(df['in_date'], dayfirst=True, errors='coerce')
            
            # Calculate Days in Warehouse
            df['Days in WH'] = (datetime.now() - df['in_date']).dt.days
            
            # Search filter for clients
            c_search = st.text_input("Filter by PO or Vessel", "")
            if c_search:
                df = df[df['vessel'].str.contains(c_search, case=False) | df['po_number'].str.contains(c_search, case=False)]
            
            st.dataframe(df, use_container_width=True)
        else:
            st.info("No cargo found for your account.")