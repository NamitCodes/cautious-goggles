import sqlite3
import pandas as pd

def import_excel_to_db(file_path):
    # Connect to the database
    conn = sqlite3.connect('inventory.db')
    
    # Load your data
    # Note: Ensure your CSV headers match the list below or rename them in the dataframe
    df = pd.read_csv(file_path)
    
    # Selecting and renaming columns to match our database schema
    # Adjust names based on your actual CSV headers
    db_ready_df = df[[
        'IN DATE', 'VESSEL NAME', 'LOCATION', 'SUPPLIER', 
        'PO NUMBER', 'QTY', 'WGT', 'CBM', 'DESCRIPTION'
    ]].copy()
    
    # Map 'SUPPLIER' or another column to 'customer_name' for role-based access
    db_ready_df['customer_name'] = db_ready_df['SUPPLIER'] 
    
    # Convert column names to lowercase to match our SQL table schema
    db_ready_df.columns = [
        'in_date', 'vessel', 'location', 'supplier', 
        'po_number', 'qty', 'wgt', 'cbm', 'description', 'customer_name'
    ]

    # Write to the SQLite table 'inventory'
    db_ready_df.to_sql('inventory', conn, if_exists='append', index=False)
    
    conn.close()
    print("Successfully imported data to inventory.db")

if __name__ == "__main__":
    import_excel_to_db('inventory_data.csv')
