# QuBit Spark & Databricks Data Loading Scripts

## Overview

These scripts help you load CSV data into Apache Spark or Azure Databricks, and then test QuBit with the loaded data.

## Scripts

### 1. `load_csv_to_spark.py`
Load CSV data into Apache Spark for local testing.

**Usage:**
```bash
python scripts/load_csv_to_spark.py <csv_file> [options]
```

**Options:**
- `--table-name, -t`: Table name (default: `qubit_data`)
- `--master, -m`: Spark master URL (default: `local[*]`)
- `--app-name, -a`: Spark application name (default: `QuBit`)
- `--keep-alive, -k`: Keep Spark session alive after loading

**Example:**
```bash
# Load provider proforma data
python scripts/load_csv_to_spark.py data/provider_proforma.csv -t provider_data

# Load with custom Spark master
python scripts/load_csv_to_spark.py data/claims.csv -t claims_data -m "spark://localhost:7077"

# Keep session alive for QuBit testing
python scripts/load_csv_to_spark.py data/data.csv -t qubit_data -k
```

### 2. `load_csv_to_databricks.py`
Load CSV data into Azure Databricks.

**Usage:**
```bash
python scripts/load_csv_to_databricks.py <csv_file> [options]
```

**Options:**
- `--table-name, -t`: Table name (default: `qubit_data`)
- `--server-hostname`: Databricks server hostname
- `--http-path`: Databricks HTTP path
- `--access-token`: Databricks access token
- `--catalog`: Catalog name (default: `hive_metastore`)
- `--schema`: Schema name (default: `default`)

**Environment Variables:**
You can also set these environment variables:
- `DATABRICKS_SERVER_HOSTNAME`
- `DATABRICKS_HTTP_PATH`
- `DATABRICKS_ACCESS_TOKEN`

**Example:**
```bash
# Using command line arguments
python scripts/load_csv_to_databricks.py data/provider_proforma.csv \
  --server-hostname myworkspace.cloud.databricks.com \
  --http-path /sql/1.0/warehouses/abc123 \
  --access-token dapi123... \
  --table-name provider_data

# Using environment variables
export DATABRICKS_SERVER_HOSTNAME=myworkspace.cloud.databricks.com
export DATABRICKS_HTTP_PATH=/sql/1.0/warehouses/abc123
export DATABRICKS_ACCESS_TOKEN=dapi123...
python scripts/load_csv_to_databricks.py data/provider_proforma.csv -t provider_data
```

### 3. `test_spark_with_qubit.py`
Test QuBit agentic workflow with Apache Spark data.

**Usage:**
```bash
python scripts/test_spark_with_qubit.py [options]
```

**Options:**
- `--table-name, -t`: Spark table name (default: `qubit_data`)
- `--master, -m`: Spark master URL (default: `local[*]`)
- `--vertical, -v`: Business vertical (default: `provider_network`)

**Example:**
```bash
# Test with default table
python scripts/test_spark_with_qubit.py

# Test with specific table and vertical
python scripts/test_spark_with_qubit.py -t provider_data -v provider_network
```

## Workflow

### Step 1: Load CSV into Spark
```bash
python scripts/load_csv_to_spark.py data/provider_proforma.csv -t provider_data -k
```

### Step 2: Test with QuBit
```bash
# In another terminal (or after stopping the loader)
python scripts/test_spark_with_qubit.py -t provider_data
```

## Requirements

### For Apache Spark:
```bash
pip install pyspark
```

### For Azure Databricks:
```bash
pip install databricks-sql-connector
```

## Data Format

CSV files should have:
- Header row with column names
- Standard comma delimiter (configurable)
- Data types will be inferred automatically

## Integration with QuBit CLI

After loading data into Spark, you can use it with the QuBit CLI:

1. Start QuBit CLI:
   ```bash
   python -m cli start
   ```

2. Select "Apache Spark™" as data source

3. Enter Spark master URL (e.g., `local[*]`)

4. Select "Analyze Data" from main menu

5. Enter table name (e.g., `provider_data`)

6. QuBit will analyze the data and show results

## Troubleshooting

### "PySpark not installed"
**Solution:** Install PySpark:
```bash
pip install pyspark
```

### "Table not found"
**Solution:** Make sure you've loaded the CSV first:
```bash
python scripts/load_csv_to_spark.py <csv_file> -t <table_name>
```

### "Spark session already running"
**Solution:** Stop existing Spark sessions or use a different app name:
```bash
python scripts/load_csv_to_spark.py <csv_file> -a "QuBit-2"
```

### "Databricks connection failed"
**Solution:** 
1. Check your credentials
2. Verify network connectivity
3. Ensure Databricks workspace is accessible
4. Check HTTP path is correct

## Next Steps

1. Load your CSV data into Spark/Databricks
2. Test with QuBit using the test script
3. Use QuBit CLI for interactive analysis
4. Integrate with your QuBit workflows

