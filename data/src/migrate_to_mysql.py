"""
Migration script to move existing CSV data to MySQL database.
"""

import pandas as pd
from pathlib import Path
from db_manager import HealthDBManager

def migrate():
    # Paths
    project_root = Path(__file__).resolve().parents[2]
    csv_path = project_root / 'cleaned_health_data.csv'
    
    if not csv_path.exists():
        print(f"❌ Error: {csv_path} not found. Run cleaning pipeline first.")
        return

    print(f"Reading data from {csv_path}...")
    df = pd.read_csv(csv_path)
    
    # Ensure date is correctly formatted for MySQL
    df['date'] = pd.to_datetime(df['date']).dt.strftime('%Y-%m-%d')
    
    db = HealthDBManager()
    print("Connecting to MySQL...")
    if db.connect(create_db=True):
        print("Creating table...")
        db.create_table()
        
        print("Inserting data into MySQL...")
        if db.insert_dataframe(df):
            print("✅ Migration completed successfully!")
        else:
            print("❌ Migration failed during insertion.")
        db.close()
    else:
        print("❌ Migration failed: Could not connect to MySQL.")

if __name__ == "__main__":
    migrate()
