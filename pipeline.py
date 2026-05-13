"""
Automated Pipeline for Public Health Sentinel - Ethiopia
Runs data generation, cleaning, EDA, and ML model training.
"""

import sys
import subprocess
import time
import argparse
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

def run_command(script_path, description, cwd=BASE_DIR):
    print(f"\n--- {description} ---")
    try:
        script_abs = (BASE_DIR / script_path).resolve() if isinstance(script_path, str) else script_path
        cmd_list = [sys.executable, str(script_abs)]
        result = subprocess.run(
            cmd_list,
            check=True,
            capture_output=True,
            text=True,
            cwd=cwd,
        )
        print(result.stdout)
        return True
    except subprocess.CalledProcessError as e:
        print(f"Error during {description}:")
        print(e.stderr)
        return False

def main():
    parser = argparse.ArgumentParser(description="Public Health Sentinel Pipeline")
    parser.add_argument("--sync-db", action="store_true", help="Sync data to MySQL database")
    args = parser.parse_args()

    start_time = time.time()
    print("Starting Public Health Sentinel Automation Pipeline...")

    # Step 1: Data Generation
    if not run_command("data/generate_data.py", "Generating Synthetic Data"):
        return

    # Step 2: Data Cleaning
    if not run_command("data/src/data_cleaning.py", "Cleaning and Preprocessing Data"):
        return

    # Step 3: EDA Analysis
    if not run_command("data/src/eda_analysis.py", "Running Exploratory Data Analysis"):
        return

    # Step 4: ML Model Training
    if not run_command("data/src/ml_models.py", "Training Forecasting Models"):
        return

    # Optional Step 5: Database Sync
    if args.sync_db:
        if not run_command("data/src/migrate_to_mysql.py", "Syncing Data to MySQL"):
            print("⚠️ Database sync failed. Check your MySQL connection settings.")
        else:
            print("✅ Database sync completed.")

    end_time = time.time()
    duration = end_time - start_time
    print(f"\nPipeline completed successfully in {duration:.2f} seconds!")
    print("You can now run the dashboard with: python -m streamlit run data/src/dashboard/app.py")

if __name__ == "__main__":
    main()
