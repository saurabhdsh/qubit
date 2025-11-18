# Quick Start: Spark Integration with QuBit

## 🚀 Quick Setup

### 1. Load Your CSV into Spark

```bash
cd qubit/backend
source venv/bin/activate

# Load the CSV file
python scripts/load_csv_to_spark.py \
  /Users/saurabhdubey/QuBit/qubit_signals_leads_actions_20k.csv \
  -t qubit_data \
  -k
```

This will:
- Load your CSV into Spark
- Create a table named `qubit_data`
- Save it to parquet for persistence (`-k` flag)

### 2. Start the Backend

```bash
cd qubit/backend
source venv/bin/activate
uvicorn app.api.main:app --reload --port 8000
```

Keep this running in a terminal.

### 3. Run the CLI

In a **new terminal**:

```bash
cd qubit/backend
source venv/bin/activate
qubit-start
```

### 4. Use the CLI

1. **Main Menu** → Select `5` (Analyze Data)
2. **Data Source Menu** → Select `2` (Apache Spark)
3. **Spark Configuration**:
   - Master URL: `local[*]` (press Enter for default)
   - Application Name: `QuBit` (press Enter for default)
4. **Select Table**: Choose `qubit_data` (or enter the table name)
5. **Enter Rows**: How many rows to analyze (e.g., `10` for testing)
6. **View Results**: See insights, signals, leads, and actions!

## 📊 What Happens

For each row in your CSV:

1. **Context Extraction**: 
   - `med_spend_change_pct` → Rule context
   - `denial_rate_change_pct` → Rule context
   - `cpt_pattern` → Rule context
   - `remark_pattern` → Rule context
   - `anomaly_med_spend_flag` → Rule context
   - `anomaly_denial_flag` → Rule context

2. **ML Anomaly Detection** (if flags not set):
   - Isolation Forest detects anomalies
   - Sets `anomaly_med_spend_flag` and `anomaly_denial_flag`

3. **Rule Execution**:
   - **Insights**: `med_spend_insight`, `denial_rate_insight`, `bh_clinical_insight`, `generic_outlier_insight`
   - **Signals**: `cpt_shift_signal`, `remark_pattern_signal`, `anomaly_priority_signal`, `time_series_signal`
   - **Leads**: `program_integrity_leads`, `provider_network_leads`, `actuary_leads`
   - **Actions**: `program_integrity_actions`, `provider_team_actions`, `actuary_team_actions`

4. **Results Display**:
   - Summary statistics
   - Detailed results table
   - Sample insights/signals/leads/actions

## ✅ Expected Output

```
Analysis Summary
─────────────────────────────────────────
Rows Processed: 10
Total Insights: 15
Total Signals: 8
Total Leads: 5
Total Actions: 3

Records with Insights: 8
Records with Signals: 6
Records with Leads: 4
Records with Actions: 2

Detailed Results (First 10 records)
─────────────────────────────────────────
Record ID | Provider TIN | Category | Insights | Signals | Leads | Actions
1         | UK9E1V2ISQ   | Claims   | 2        | 1       | 1     | 1
2         | ZPEAL2W37D   | Clinical | 1        | 1       | 0     | 0
...
```

## 🎯 Key Features

- ✅ **No Hardcoded Data**: Everything comes from Spark
- ✅ **Rule-Based**: Uses your `rule.yaml` file
- ✅ **ML Integration**: Hybrid approach (rules + ML)
- ✅ **Batch Processing**: Process multiple rows efficiently
- ✅ **Beautiful Output**: Rich console formatting

## 🔧 Troubleshooting

### Table Not Found
```bash
# Make sure you loaded the CSV
python scripts/load_csv_to_spark.py <csv_file> -t <table_name> -k
```

### Backend Not Running
```bash
# Start the backend
uvicorn app.api.main:app --reload --port 8000
```

### Import Errors
```bash
# Make sure pandas is installed
pip install pandas
```

## 🎉 You're Ready!

The system is now fully integrated with Spark. Just:
1. Load your CSV
2. Start the backend
3. Run the CLI
4. Analyze your data!

No more hardcoded data - everything comes from your Spark tables! 🚀

