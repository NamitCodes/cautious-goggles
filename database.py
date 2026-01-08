import sqlite3
import pandas as pd

def init_db():
    conn = sqlite3.connect('inventory.db')
    c = conn.cursor()
    # Create Users Table
    c.execute('''CREATE TABLE IF NOT EXISTS users 
                 (username TEXT PRIMARY KEY, password TEXT, role TEXT, customer_name TEXT)''')
    # Create Inventory Table (Based on your Excel)
    c.execute('''CREATE TABLE IF NOT EXISTS inventory 
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, in_date TEXT, vessel TEXT, 
                  location TEXT, supplier TEXT, po_number TEXT, qty INTEGER, 
                  wgt REAL, cbm REAL, customer_name TEXT, description TEXT)''')
    conn.commit()
    conn.close()

def get_data(query, params=()):
    conn = sqlite3.connect('inventory.db')
    df = pd.read_sql_query(query, conn, params=params)
    conn.close()
    return df
