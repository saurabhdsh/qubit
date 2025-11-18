#!/usr/bin/env python3
"""Alternative CSV to Spark loader using pandas (avoids Java compatibility issues)"""

import sys
from pathlib import Path
import pandas as pd

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

import argparse
import os as os_module


def main():
    parser = argparse.ArgumentParser(description="Load CSV data into Apache Spark (via pandas)")
    parser.add_argument("csv_path", help="Path to CSV file")
    parser.add_argument("--table-name", "-t", default="qubit_data", help="Table name (default: qubit_data)")
    parser.add_argument("--keep-alive", "-k", action="store_true", help="Keep Spark session alive after loading")
    
    args = parser.parse_args()
    
    # Check if CSV file exists
    csv_path = Path(args.csv_path)
    if not csv_path.exists():
        print(f"✗ Error: CSV file not found: {csv_path}")
        return 1
    
    print("=" * 60)
    print("QuBit - CSV to Apache Spark Data Loader (Pandas Method)")
    print("=" * 60)
    print()
    
    # Read CSV with pandas first
    print(f"Reading CSV file: {csv_path}")
    try:
        df_pandas = pd.read_csv(csv_path)
        print(f"✓ Loaded {len(df_pandas):,} rows, {len(df_pandas.columns)} columns")
    except Exception as e:
        print(f"✗ Error reading CSV: {e}")
        return 1
    
    # Show schema
    print("\nCSV Schema:")
    print("-" * 60)
    for col in df_pandas.columns:
        dtype = str(df_pandas[col].dtype)
        nulls = df_pandas[col].isna().sum()
        print(f"  {col:30} {dtype:20} {nulls:,} nulls")
    
    # Save to parquet (Spark can read this directly)
    parquet_dir = f"/tmp/spark-warehouse/{args.table_name}"
    os_module.makedirs(parquet_dir, exist_ok=True)
    parquet_file = f"{parquet_dir}/data.parquet"
    
    print(f"\nSaving to parquet: {parquet_file}")
    try:
        df_pandas.to_parquet(parquet_file, index=False, engine='pyarrow')
        print(f"✓ Saved to parquet successfully")
    except Exception as e:
        print(f"⚠ Could not save to parquet (pyarrow may not be installed): {e}")
        print("  Trying to install pyarrow...")
        try:
            import subprocess
            subprocess.check_call([sys.executable, "-m", "pip", "install", "pyarrow", "-q"])
            df_pandas.to_parquet(parquet_path, index=False, engine='pyarrow')
            print(f"✓ Saved to parquet successfully (after installing pyarrow)")
        except Exception as e2:
            print(f"✗ Error saving to parquet: {e2}")
            print("\n  Alternative: The CSV data is ready. You can:")
            print("  1. Use the CSV connector in QuBit CLI")
            print("  2. Or manually load into Spark later")
            return 1
    
    # Try to initialize Spark and register table
    print("\nAttempting to register table in Spark...")
    try:
        from pyspark.sql import SparkSession
        
        # Set Java options
        java_opts = "--enable-native-access=ALL-UNNAMED --add-opens=java.base/java.lang=ALL-UNNAMED --add-opens=java.base/java.lang.invoke=ALL-UNNAMED"
        os_module.environ["JAVA_TOOL_OPTIONS"] = java_opts
        
        spark = SparkSession.builder \
            .appName("QuBit") \
            .master("local[*]") \
            .config("spark.sql.warehouse.dir", "/tmp/spark-warehouse") \
            .getOrCreate()
        
        spark.sparkContext.setLogLevel("ERROR")
        
        # Read parquet and register as table
        df_spark = spark.read.parquet(parquet_dir)
        df_spark.createOrReplaceTempView(args.table_name)
        
        print(f"✓ Registered table '{args.table_name}' in Spark")
        print(f"  Rows: {df_spark.count():,}")
        print(f"  Columns: {len(df_spark.columns)}")
        
        # Show sample
        print("\nSample Data (first 3 rows):")
        print("-" * 60)
        df_spark.show(3, truncate=False)
        
        if args.keep_alive:
            print("\n✓ Spark session is running. You can now use it with QuBit.")
            print(f"  Table name: {args.table_name}")
            print("  Press Ctrl+C to stop.")
            try:
                import time
                while True:
                    time.sleep(1)
            except KeyboardInterrupt:
                print("\nStopping Spark session...")
                spark.stop()
        else:
            spark.stop()
            print("\n✓ Table saved to parquet. Spark can read it when needed.")
        
        return 0
        
    except Exception as e:
        print(f"⚠ Could not initialize Spark: {e}")
        print("\n  However, the data has been saved to parquet format.")
        print(f"  Location: {parquet_dir}")
        print("  You can:")
        print("  1. Use the CSV connector in QuBit CLI (it will read the CSV directly)")
        print("  2. Or load the parquet file into Spark later")
        print("\n  To load parquet into Spark later:")
        print(f"    df = spark.read.parquet('{parquet_dir}')")
        print(f"    df.createOrReplaceTempView('{args.table_name}')")
        return 0  # Still success - data is saved


if __name__ == "__main__":
    sys.exit(main())

