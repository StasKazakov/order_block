import sqlite3
import pandas as pd

def export_to_excel(db_filename: str, excel_filename: str):
    """
    Export all tables from an SQLite database to an Excel file,
    creating separate sheets for each table.
    """
    try:
        # Connect to the SQLite database
        conn = sqlite3.connect(db_filename)
        cursor = conn.cursor()

        # Get the list of table names
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row[0] for row in cursor.fetchall()]

        if not tables:
            print("No tables found in the database.")
            return

        # Create an Excel writer object
        with pd.ExcelWriter(excel_filename, engine="xlsxwriter") as writer:
            for table in tables:
                # Load data from each table into a DataFrame
                df = pd.read_sql_query(f"SELECT * FROM {table}", conn)
                
                # Write DataFrame to an Excel sheet
                df.to_excel(writer, sheet_name=table, index=False)
                print(f"Exported table '{table}' to Excel.")
        
        print(f"All data successfully saved to {excel_filename}")
    except Exception as e:
        print(f"Error exporting data to Excel: {e}")
    finally:
        # Close database connection
        conn.close()

if __name__ == "__main__":
    db_filename = "btc_data.db"  # SQLite database file
    excel_filename = "btc_data.xlsx"  # Output Excel file
    export_to_excel(db_filename, excel_filename)


