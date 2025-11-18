#!/usr/bin/env python3
"""Script to load CSV data into Apache Spark for QuBit testing"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.data_sources.spark_setup import SparkDataLoader
import argparse


def main():
    parser = argparse.ArgumentParser(description="Load CSV data into Apache Spark")
    parser.add_argument("csv_path", help="Path to CSV file")
    parser.add_argument("--table-name", "-t", default="qubit_data", help="Table name (default: qubit_data)")
    parser.add_argument("--master", "-m", default="local[*]", help="Spark master URL (default: local[*])")
    parser.add_argument("--app-name", "-a", default="QuBit", help="Spark application name (default: QuBit)")
    parser.add_argument("--keep-alive", "-k", action="store_true", help="Keep Spark session alive after loading")
    
    args = parser.parse_args()
    
    # Check if CSV file exists
    csv_path = Path(args.csv_path)
    if not csv_path.exists():
        print(f"✗ Error: CSV file not found: {csv_path}")
        return 1
    
    print("=" * 60)
    print("QuBit - CSV to Apache Spark Data Loader")
    print("=" * 60)
    print()
    
    # Initialize Spark loader
    loader = SparkDataLoader(master=args.master, app_name=args.app_name)
    
    # Load CSV
    success = loader.load_csv_to_spark(
        csv_path=str(csv_path),
        table_name=args.table_name
    )
    
    if not success:
        return 1
    
    # Show schema
    print()
    print("Table Schema:")
    print("-" * 60)
    schema = loader.get_table_schema(args.table_name)
    if schema:
        for col in schema["columns"]:
            print(f"  {col['name']:30} {col['type']:20} {'nullable' if col.get('nullable') else 'not null'}")
    
    # Show sample data
    print()
    print("Sample Data (first 5 rows):")
    print("-" * 60)
    sample = loader.query_table(args.table_name, limit=5)
    if sample is not None:
        print(sample.to_string())
    
    # List all tables
    print()
    print("Registered Tables:")
    print("-" * 60)
    tables = loader.list_tables()
    for table in tables:
        print(f"  • {table}")
    
    if not args.keep_alive:
        print()
        print("Stopping Spark session...")
        loader.stop()
    else:
        print()
        print("✓ Spark session is running. You can now use it with QuBit.")
        print(f"  Table name: {args.table_name}")
        print("  Press Ctrl+C to stop.")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())

