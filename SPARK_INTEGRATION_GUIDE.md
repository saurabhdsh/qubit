# Spark Integration with QuBit Rule Engine

## ✅ What Was Built

### 1. **Spark Rule Agent** (`app/agents/spark_rule_agent.py`)
- Processes Spark DataFrame rows through the rule engine
- Extracts context from DataFrame columns
- Runs ML anomaly detection
- Executes Insight → Signal → Lead → Action pipeline for each row

### 2. **Spark Analysis API** (`app/api/spark_analysis.py`)
- `/api/spark-analysis/analyze` - Analyze DataFrame rows
- `/api/spark-analysis/analyze-batch` - Analyze Spark table in batch

### 3. **CLI Integration** (`cli/main.py`)
- Updated `analyze_data_source()` to process Spark tables
- Converts DataFrame to API format
- Displays results beautifully

### 4. **Results Display** (`cli/spark_results.py`)
- Beautiful Rich console output
- Summary statistics
- Detailed results table
- Sample insights/signals/leads/actions

## 🚀 How to Use

### Step 1: Load CSV into Spark

```bash
cd qubit/backend
source venv/bin/activate
python scripts/load_csv_to_spark.py /path/to/qubit_signals_leads_actions_20k.csv -t qubit_data -k
```

### Step 2: Start QuBit Backend

```bash
cd qubit/backend
source venv/bin/activate
uvicorn app.api.main:app --reload --port 8000
```

### Step 3: Run CLI

```bash
cd qubit/backend
source venv/bin/activate
qubit-start
```

### Step 4: Select Options

1. **Main Menu** → Select `5. Analyze Data`
2. **Data Source** → Select `2. Apache Spark`
3. **Configure Spark** → Enter Spark Master (default: `local[*]`)
4. **Select Table** → Choose your table (e.g., `qubit_data`)
5. **Enter Rows** → How many rows to analyze (e.g., `10`)
6. **View Results** → See insights, signals, leads, and actions!

## 📊 Data Flow

```
CSV File
   ↓
Spark Table (via load_csv_to_spark.py)
   ↓
CLI reads from Spark
   ↓
Convert to DataFrame
   ↓
For each row:
   ├─ Extract context (med_spend_change_pct, denial_rate_change_pct, etc.)
   ├─ Run ML anomaly detection
   ├─ Execute Insight rules (YAML)
   ├─ Execute Signal rules (YAML)
   ├─ Execute Lead rules (YAML)
   └─ Execute Action rules (YAML)
   ↓
Aggregate results
   ↓
Display in CLI
```

## 📋 CSV Column Mapping

The CSV columns are automatically mapped to rule context:

| CSV Column | Rule Context Key | Type |
|------------|------------------|------|
| `record_id` | `record_id` | string |
| `provider_tin` | `provider_tin` | string |
| `business_category` | `business_category` | string |
| `med_spend_change_pct` | `med_spend_change_pct` | number |
| `denial_rate_change_pct` | `denial_rate_change_pct` | number |
| `cpt_pattern` | `cpt_pattern` | string |
| `remark_pattern` | `remark_pattern` | string |
| `anomaly_med_spend_flag` | `anomaly_med_spend_flag` | boolean |
| `anomaly_denial_flag` | `anomaly_denial_flag` | boolean |
| `anomaly_summary` | `anomaly_summary` | string |
| `signal_summary` | `signal_summary` | string |
| `signal_impact_med_spend_dollars` | `signal_impact_med_spend_dollars` | number |

## 🎯 Rule Execution

For each row, the system:

1. **Extracts Context**: Maps CSV columns to rule context
2. **ML Detection**: Runs Isolation Forest (if flags not already set)
3. **Insight Rules**: Evaluates `med_spend_insight`, `denial_rate_insight`, etc.
4. **Signal Rules**: Evaluates `cpt_shift_signal`, `remark_pattern_signal`, etc.
5. **Lead Rules**: Evaluates `program_integrity_leads`, `provider_network_leads`, etc.
6. **Action Rules**: Evaluates `program_integrity_actions`, `provider_team_actions`, etc.

## 📊 Example Output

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

## 🔧 API Endpoints

### POST `/api/spark-analysis/analyze`

```json
{
  "data": [
    {
      "record_id": "1",
      "provider_tin": "UK9E1V2ISQ",
      "med_spend_change_pct": 37.04,
      "denial_rate_change_pct": 7.89,
      "cpt_pattern": "A0421-A0600",
      "remark_pattern": "Bundled service",
      "anomaly_med_spend_flag": true,
      "anomaly_denial_flag": false
    }
  ],
  "vertical": "provider_network",
  "limit": 10,
  "dry_run": false
}
```

### POST `/api/spark-analysis/analyze-batch`

```
?table_name=qubit_data&vertical=provider_network&limit=100&dry_run=false
```

## ✅ Features

- ✅ **Automatic Column Mapping**: CSV columns → Rule context
- ✅ **ML Anomaly Detection**: Isolation Forest for flags
- ✅ **Rule-Based Pipeline**: YAML rules for all phases
- ✅ **Batch Processing**: Process multiple rows efficiently
- ✅ **Beautiful CLI Output**: Rich console formatting
- ✅ **Error Handling**: Graceful handling of missing data

## 🎉 Ready to Use!

The system is now fully integrated:
1. ✅ Load CSV into Spark
2. ✅ Connect via CLI
3. ✅ Analyze data through rule engine
4. ✅ View insights, signals, leads, and actions!

No more hardcoded data - everything comes from your Spark tables! 🚀

