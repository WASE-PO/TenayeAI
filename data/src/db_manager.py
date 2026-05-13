"""
MySQL Database Manager for Public Health Sentinel - Ethiopia
Handles connection, table creation, and data persistence.
"""

import os
import pandas as pd
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables
load_dotenv()

class HealthDBManager:
    def __init__(self):
        self.host = os.getenv('DB_HOST', 'localhost')
        self.user = os.getenv('DB_USER', 'root')
        self.password = os.getenv('DB_PASSWORD', '')
        self.database = os.getenv('DB_NAME', 'ethiopia_health_db')
        self.connection = None

    def connect(self, create_db=False):
        """Establish connection to MySQL server"""
        try:
            if create_db:
                # Connect without database to create it
                conn = mysql.connector.connect(
                    host=self.host,
                    user=self.user,
                    password=self.password
                )
                cursor = conn.cursor()
                cursor.execute(f"CREATE DATABASE IF NOT EXISTS {self.database}")
                conn.close()

            self.connection = mysql.connector.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database
            )
            if self.connection.is_connected():
                return True
        except Error as e:
            print(f"Error connecting to MySQL: {e}")
            return False
        return False

    def create_table(self):
        """Create the health data table if it doesn't exist"""
        if not self.connection:
            return False
        
        create_table_query = """
        CREATE TABLE IF NOT EXISTS health_records (
            id INT AUTO_INCREMENT PRIMARY KEY,
            date DATE,
            year INT,
            month INT,
            region VARCHAR(100),
            disease VARCHAR(100),
            age_group VARCHAR(20),
            gender VARCHAR(20),
            cases INT,
            deaths INT,
            healthcare_access_score FLOAT,
            avg_rainfall FLOAT,
            population_density FLOAT,
            altitude FLOAT,
            quarter INT,
            weekday INT,
            mortality_rate FLOAT,
            severity_index FLOAT,
            age_risk FLOAT,
            vulnerability_score FLOAT,
            prevalence_index FLOAT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
        try:
            cursor = self.connection.cursor()
            cursor.execute(create_table_query)
            self.connection.commit()
            return True
        except Error as e:
            print(f"Error creating table: {e}")
            return False

    def insert_dataframe(self, df):
        """Insert a pandas DataFrame into the health_records table"""
        if not self.connection:
            return False
        
        # Prepare columns and placeholders
        cols = ",".join([f"`{c}`" for c in df.columns])
        placeholders = ",".join(["%s"] * len(df.columns))
        sql = f"INSERT INTO health_records ({cols}) VALUES ({placeholders})"
        
        try:
            cursor = self.connection.cursor()
            # Convert DataFrame to list of tuples
            records = [tuple(x) for x in df.values]
            cursor.executemany(sql, records)
            self.connection.commit()
            print(f"Successfully inserted {cursor.rowcount} records into MySQL.")
            return True
        except Error as e:
            print(f"Error inserting data: {e}")
            return False

    def fetch_data(self):
        """Fetch all health records as a pandas DataFrame"""
        if not self.connection:
            return None
        
        query = "SELECT * FROM health_records"
        try:
            df = pd.read_sql(query, self.connection)
            # Remove the auto-increment ID for processing
            if 'id' in df.columns:
                df = df.drop(columns=['id'])
            if 'created_at' in df.columns:
                df = df.drop(columns=['created_at'])
            return df
        except Error as e:
            print(f"Error fetching data: {e}")
            return None

    def close(self):
        """Close the database connection"""
        if self.connection and self.connection.is_connected():
            self.connection.close()

if __name__ == "__main__":
    # Test script
    db = HealthDBManager()
    print("Testing MySQL Connection...")
    if db.connect(create_db=True):
        print("✅ Connected to MySQL!")
        if db.create_table():
            print("✅ Table 'health_records' is ready.")
        db.close()
    else:
        print("❌ Connection failed. Check your DB credentials in .env file.")
