#!/usr/bin/env python3
"""Script to load CSV data into Azure Databricks for QuBit testing"""

import sys
from pathlib import Path
import os

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.data_sources.spark_setup import DatabricksDataLoader
import argparse


def main():
    parser = argparse.ArgumentParser(description="Load CSV data into Azure Databricks")
    parser.add_argument("csv_path", help="Path to CSV file")
    parser.add_argument("--table-name", "-t", default="qubit_data", help="Table name (default: qubit_data)")
    parser.add_argument("--server-hostname", help="Databricks server hostname (or set DATABRICKS_SERVER_HOSTNAME)")
    parser.add_argument("--http-path", help="Databricks HTTP path (or set DATABRICKS_HTTP_PATH)")
    parser.add_argument("--access-token", help="Databricks access token (or set DATABRICKS_ACCESS_TOKEN)")
    parser.add_argument("--catalog", default="hive_metastore", help="Catalog name (default: hive_metastore)")
    parser.add_argument("--schema", default="default", help="Schema name (default: default)")
    
    args = parser.parse_args()
    
    # Check if CSV file exists
    csv_path = Path(args.csv_path)
    if not csv_path.exists():
        print(f"✗ Error: CSV file not found: {csv_path}")
        return 1
    
    # Get connection details
    server_hostname = args.server_hostname or os.getenv("DATABRICKS_SERVER_HOSTNAME")
    http_path = args.http_path or os.getenv("DATABRICKS_HTTP_PATH")
    access_token = args.access_token or os.getenv("DATABRICKS_ACCESS_TOKEN")
    
    if not all([server_hostname, http_path, access_token]):
        print("✗ Error: Missing connection details")
        print("  Provide via arguments or environment variables:")
        print("    --server-hostname / DATABRICKS_SERVER_HOSTNAME")
        print("    --http-path / DATABRICKS_HTTP_PATH")
        print("    --access-token / DATABRICKS_ACCESS_TOKEN")
        return 1
    
    print("=" * 60)
    print("QuBit - CSV to Azure Databricks Data Loader")
    print("=" * 60)
    print()
    
    # Initialize Databricks loader
    loader = DatabricksDataLoader(
        server_hostname=server_hostname,
        http_path=http_path,
        access_token=access_token,
        catalog=args.catalog,
        schema=args.schema
    )
    
    # Load CSV
    success = loader.load_csv_to_databricks(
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
            print(f"  {col['name']:30} {col['type']:20}")
    
    # Show sample data
    print()
    print("Sample Data (first 5 rows):")
    print("-" * 60)
    sample = loader.query_table(args.table_name, limit=5)
    if sample is not None:
        print(sample.to_string())
    
    print()
    print("✓ Data loaded successfully!")
    print(f"  Full table name: {args.catalog}.{args.schema}.{args.table_name}")
    print("  You can now use this table with QuBit.")
    
    loader.close()
    
    return 0


if __name__ == "__main__":
    sys.exit(main())

