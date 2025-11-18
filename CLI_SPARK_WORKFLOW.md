# QuBit CLI - Apache Spark Workflow Guide

## 🎯 Complete Workflow: CSV → Spark → QuBit CLI

### Step 1: Load CSV Data into Spark

```bash
cd qubit/backend
source venv/bin/activate

# Load your CSV file into Spark
python scripts/load_csv_to_spark.py your_data.csv -t provider_data -k
```

**What happens:**
- CSV is loaded into Spark DataFrame
- Registered as temporary table: `provider_data`
- Saved to parquet: `/tmp/spark-warehouse/provider_data`
- Spark session stays alive (with `-k` flag)

**Output:**
```
✓ Loaded CSV into Spark:
  Table: provider_data
  Rows: 1,234
  Columns: 15
  Saved to parquet: /tmp/spark-warehouse/provider_data
```

### Step 2: Start QuBit CLI

**In the SAME terminal (or new terminal with same Spark session):**

```bash
python -m cli start
```

### Step 3: Select Apache Spark (Option 2)

When prompted for data source:
```
Select Data Source:
  1. Azure Databricks
  2. Apache Spark™  ← Select this
  3. Upload CSV File
  4. Skip
```

### Step 4: Configure Spark Connection

```
Apache Spark Configuration

Spark Master URL [local[*]]: ← Press Enter (or enter your Spark master)
Application Name [QuBit]: ← Press Enter
```

**What happens:**
- CLI connects to Spark (reuses existing session if available)
- Lists all available tables
- Shows table names in a nice table

**Output:**
```
✓ Successfully connected to Apache Spark!

Available Tables (1):
┌───┬──────────────────┐
│ # │ Table Name       │
├───┼──────────────────┤
│ 1 │ provider_data    │
└───┴──────────────────┘
```

### Step 5: Analyze Data (Option 5)

From main menu, select:
```
5. Analyze Data - Analyze connected data source
```

**What happens:**
- CLI shows available tables
- You select a table (or it auto-selects if only one)
- Shows table schema (rows, columns)
- Loads sample data (100 rows)
- Shows data preview
- Runs QuBit analysis automatically

**Output:**
```
Available Tables:
┌───┬──────────────────┐
│ # │ Table Name       │
├───┼──────────────────┤
│ 1 │ provider_data    │
└───┴──────────────────┘

Select table number [1]: ← Press Enter

Table Schema:
  Rows: 1,234
  Columns: 15

Loading data from 'provider_data'...
✓ Loaded 100 sample rows

Data Preview - provider_data:
┌─────────────┬─────────────┬─────────────┐
│ Column1     │ Column2     │ Column3     │
├─────────────┼─────────────┼─────────────┤
│ Value1      │ Value2      │ Value3      │
└─────────────┴─────────────┴─────────────┘

Running QuBit analysis...

[Agent Execution Flow]
[Risk Signals]
[Fused Signals]
[Recommended Actions]
```

## 🔧 How It Works

### Session Reuse
- When you load data with `-k` flag, Spark session stays alive
- CLI's `getOrCreate()` tries to reuse the existing session
- If session exists, tables are accessible immediately

### Persistent Storage
- Tables are saved to parquet: `/tmp/spark-warehouse/{table_name}`
- Even if Spark session is restarted, CLI can load from parquet
- Tables are automatically registered when loaded from parquet

### Table Discovery
- CLI automatically lists all tables in Spark session
- Shows them in a nice formatted table
- Lets you select which table to analyze

## 📋 Complete Example

```bash
# Terminal 1: Load data
cd qubit/backend
source venv/bin/activate
python scripts/load_csv_to_spark.py data/provider_proforma.csv -t provider_data -k

# Terminal 2: Use CLI (or same terminal after stopping loader)
python -m cli start
# Select: 2 (Apache Spark)
# Enter: local[*] (or press Enter)
# Enter: QuBit (or press Enter)
# See tables listed
# Select: 5 (Analyze Data)
# Select: 1 (provider_data)
# View results!
```

## 🎯 Key Features

### ✅ Automatic Table Discovery
- CLI automatically finds all tables in Spark
- Shows them in a formatted table
- Easy selection

### ✅ Data Preview
- Shows schema (rows, columns)
- Displays sample data (first 5 rows)
- Shows column names and types

### ✅ Seamless Integration
- Tables loaded by scripts are immediately available
- No manual configuration needed
- Works with persistent storage (parquet)

### ✅ Error Handling
- Clear error messages if table not found
- Helpful tips on how to load data
- Graceful fallback to parquet storage

## 🐛 Troubleshooting

### "No tables found"
**Solution:** Make sure you've loaded data first:
```bash
python scripts/load_csv_to_spark.py <csv_file> -t <table_name> -k
```

### "Table not found"
**Solution:** 
1. Check table name is correct
2. Make sure Spark session is running (if using `-k` flag)
3. Check parquet storage: `/tmp/spark-warehouse/{table_name}`

### "Connection failed"
**Solution:**
1. Install PySpark: `pip install pyspark`
2. Make sure Spark master URL is correct
3. Check if Spark session is accessible

## 💡 Tips

1. **Use `-k` flag** when loading to keep session alive
2. **Use same terminal** or ensure Spark session is accessible
3. **Check table names** - they're case-sensitive
4. **Parquet storage** - tables persist even after session ends
5. **Multiple tables** - load multiple CSVs with different table names

## 🎉 Ready to Use!

Your workflow is now:
1. Load CSV → Spark (with `-k` flag)
2. Start CLI → Select Apache Spark
3. Analyze Data → Select table
4. View QuBit results!

Enjoy analyzing your data with QuBit! 🚀

