# Rule-Based Pipeline Implementation

## ✅ What Was Built

### 1. **YAML Rule Engine** (`app/rules/`)
- **RuleLoader**: Loads and parses `rule.yaml`
- **RuleEngine**: Evaluates conditions and executes rules
- **FlowExecutor**: Executes Insight → Signal → Lead → Action pipeline
- **ConditionEvaluator**: Evaluates rule conditions with operators (>, <, ==, in, and, or)

### 2. **ML Models** (`app/intelligence/ml_models.py`)
- **AnomalyDetectionModel**: Isolation Forest for anomaly detection
- **AnomalyDetectorML**: Hybrid ML + rule-based detector
- **Features**: 
  - Trains on historical data
  - Detects med spend and denial anomalies
  - Falls back to rules if ML not trained

### 3. **Rule-Based Agents** (`app/agents/rule_based_agents.py`)
- **RuleBasedInsightAgent**: Executes insight rules from YAML
- **RuleBasedSignalAgent**: Executes signal rules from YAML
- **RuleBasedActionAgent**: Executes action rules from YAML

### 4. **Graph Integration** (`app/agents/graph.py`)
- Updated LangGraph to use rule-based pipeline
- Flow: `supervise → rule_insight → rule_signal → rule_action → feedback`
- Original agents still available (can be switched)

## 🎯 Pipeline Flow

```
1. Supervise
   ↓
2. Rule Insight (YAML rules + ML anomaly detection)
   - Evaluates insight_agents from rule.yaml
   - Uses ML to detect anomaly_med_spend_flag and anomaly_denial_flag
   - Generates insights based on triggers
   ↓
3. Rule Signal (YAML rules)
   - Evaluates signal_agents from rule.yaml
   - Fuses insights into signals
   - Prioritizes based on rules
   ↓
4. Rule Action (YAML rules)
   - Evaluates action_agents from rule.yaml
   - Generates actions based on leads
   - Creates recommended actions
   ↓
5. Feedback
   - Logs interventions
   - Updates policies
   - Enriches knowledge graph
```

## 📋 Rule Execution

### Insight Agents (from rule.yaml)
- `med_spend_insight`: Detects med spend changes >15%
- `denial_rate_insight`: Detects denial rate changes >25%
- `bh_clinical_insight`: Detects behavioral health patterns
- `generic_outlier_insight`: Uses ML anomaly flags

### Signal Agents (from rule.yaml)
- `cpt_shift_signal`: Detects CPT code shifts
- `remark_pattern_signal`: Detects denial patterns
- `anomaly_priority_signal`: Fuses anomaly flags
- `time_series_signal`: Forecast-based signals

### Lead Agents (from rule.yaml)
- `program_integrity_leads`: PI team recommendations
- `provider_network_leads`: Provider team recommendations
- `actuary_leads`: Actuary team recommendations

### Action Agents (from rule.yaml)
- `program_integrity_actions`: PI team actions
- `provider_team_actions`: Provider team actions
- `actuary_team_actions`: Actuary team actions

## 🔧 How It Works

### 1. Context Extraction
- Parses scenario text for provider data
- Extracts: denial_rate, spend_per_claim, volume, etc.
- Maps to rule.yaml field_schema

### 2. ML Anomaly Detection
- Uses Isolation Forest to detect anomalies
- Sets `anomaly_med_spend_flag` and `anomaly_denial_flag`
- Falls back to rule-based if ML not trained

### 3. Rule Evaluation
- Evaluates conditions from rule.yaml
- Supports: `>`, `<`, `==`, `in`, `and`, `or`
- Renders templates with context variables

### 4. Flow Execution
- Follows `flows.default_flow.sequence`
- Executes: insights → signals → leads → actions
- Passes context between stages

## 🚀 Usage

### Run a Scenario

```python
from app.agents.graph import QuBitAgentGraph
from app.models import BusinessVertical

graph = QuBitAgentGraph()
result = graph.run_scenario(
    vertical=BusinessVertical.PROVIDER_NETWORK,
    scenario_text="Provider: ABC Medical, Denial Rate: 28%, Spend per Claim: $650, Volume: 50",
    dry_run=True
)
```

### What Happens

1. **Context Extraction**: Parses provider data
2. **ML Detection**: Detects anomalies (if trained)
3. **Insight Rules**: Evaluates insight triggers
4. **Signal Rules**: Evaluates signal triggers
5. **Lead Rules**: Evaluates lead triggers
6. **Action Rules**: Generates actions

## 📊 Example Output

```json
{
  "insights": [
    {
      "agent_id": "med_spend_insight",
      "severity": "high",
      "description": "This provider's claims show a statistically significant increase in medical spending of 20% year-over-year..."
    },
    {
      "agent_id": "generic_outlier_insight",
      "severity": "high",
      "description": "Provider is flagged as an outlier by anomaly models..."
    }
  ],
  "signals": [
    {
      "agent_id": "cpt_shift_signal",
      "priority": "high",
      "description": "CPT intensity shift detected..."
    }
  ],
  "leads": [
    {
      "agent_id": "program_integrity_leads",
      "recommendation": "Assess whether higher coding intensity..."
    }
  ],
  "actions": [
    {
      "agent_id": "program_integrity_actions",
      "actions": [
        {
          "type": "create_case",
          "target_system": "ServiceNow/PI_Case",
          "payload": "Create PI audit case..."
        }
      ]
    }
  ]
}
```

## 🎯 Key Features

### ✅ Hybrid Approach
- **Rules**: For known patterns (YAML rules)
- **ML**: For anomaly detection (Isolation Forest)
- **Best of Both**: Rules for explainability, ML for complex patterns

### ✅ YAML-Driven
- All rules in `rule.yaml`
- Easy to modify without code changes
- Supports complex conditions

### ✅ Flow-Based
- Follows `flows.default_flow.sequence`
- Insight → Signal → Lead → Action
- Context passed between stages

### ✅ ML Integration
- Isolation Forest for anomalies
- Trains on historical data
- Falls back to rules if not trained

## 🔧 Configuration

### Rule File
- Location: `QuBit/rule.yaml`
- Format: YAML with agents, triggers, conditions
- Can be modified without code changes

### ML Models
- Train on historical data
- Detects anomalies automatically
- Falls back to rules if not trained

## 🎉 Ready to Use!

The rule-based pipeline is now integrated. Just run scenarios and it will:
1. Load rules from `rule.yaml`
2. Execute ML anomaly detection
3. Fire Insight → Signal → Lead → Action pipeline
4. Generate results based on your rules!

