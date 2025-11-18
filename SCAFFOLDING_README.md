# QuBit Scaffolding System 🚀

**Rapid Demo Generation Tools for QuBit Framework**

The QuBit Scaffolding System enables you to quickly generate agents, RAG implementations, hyperscaler integrations, and UI components with a single command. Build production-ready demos in minutes, not hours.

---

## 📋 Table of Contents

- [Quick Start](#quick-start)
- [Features](#features)
- [Commands](#commands)
- [Examples](#examples)
- [Architecture](#architecture)
- [Best Practices](#best-practices)
- [Troubleshooting](#troubleshooting)

---

## 🚀 Quick Start

### Installation

The scaffolding system is built into the QuBit CLI. No additional installation required!

```bash
cd qubit/backend
source venv/bin/activate
```

### Your First Scaffold

```bash
# Generate an agent
python -m cli.main scaffold agent my_agent --type insight

# Generate a RAG implementation
python -m cli.main scaffold rag my_rag --vector-store chroma --llm openai

# Generate a UI page
python -m cli.main scaffold ui my_dashboard --type page
```

---

## ✨ Features

### 1. **Agent Generator** 🤖

Generate production-ready agent classes with:
- Proper state management
- Evaluator and audit integration
- Type-specific logic (insight, signal, action, feedback)
- Automatic `__init__.py` updates

**Supported Agent Types:**
- `insight` - Detect patterns and generate insights
- `signal` - Process and prioritize signals
- `action` - Generate and execute actions
- `feedback` - Capture outcomes and learnings

### 2. **RAG Implementation Generator** 🧠

Generate complete RAG systems with:
- Vector store integration (Chroma, Pinecone, Weaviate, Qdrant)
- LLM provider support (OpenAI, Anthropic, Azure OpenAI, AWS Bedrock)
- Document ingestion and query methods
- LangChain integration

**Supported Vector Stores:**
- `chroma` - ChromaDB (local or cloud)
- `pinecone` - Pinecone vector database
- `weaviate` - Weaviate vector database
- `qdrant` - Qdrant vector database

**Supported LLM Providers:**
- `openai` - OpenAI GPT models
- `anthropic` - Anthropic Claude models
- `azure_openai` - Azure OpenAI Service
- `bedrock` - AWS Bedrock

### 3. **Hyperscaler Integration Generator** ☁️

Generate cloud service integrations for:
- AWS (S3, DynamoDB, SQS, etc.)
- Azure (Blob Storage, Cosmos DB, etc.)
- GCP (Cloud Storage, BigQuery, etc.)

**Features:**
- Credential management (environment variables or IAM)
- Connection testing
- Read/write data methods (template)
- Error handling structure

### 4. **UI Page/Component Generator** 🎨

Generate React/TypeScript components with:
- Material-UI integration
- API service hooks
- Loading and error states
- Responsive layouts

**Supported Types:**
- `page` - Full page component (routed)
- `component` - Reusable component
- `panel` - Panel/section component

---

## 📖 Commands

### Agent Generation

```bash
python -m cli.main scaffold agent <name> [options]
```

**Options:**
- `--type` / `-t`: Agent type (insight, signal, action, feedback) [default: insight]
- `--vertical` / `-v`: Business vertical (optional)
- `--description` / `-d`: Agent description (optional)

**Example:**
```bash
python -m cli.main scaffold agent fraud_detection \
  --type insight \
  --vertical provider_network \
  --description "Detects fraudulent provider patterns"
```

**Output:**
- Creates `app/agents/fraud_detection_agent.py`
- Updates `app/agents/__init__.py`
- Generates `FraudDetectionAgent` class

---

### RAG Implementation

```bash
python -m cli.main scaffold rag <name> [options]
```

**Options:**
- `--vector-store` / `-v`: Vector store (chroma, pinecone, weaviate, qdrant) [default: chroma]
- `--llm` / `-l`: LLM provider (openai, anthropic, azure_openai, bedrock) [default: openai]

**Example:**
```bash
python -m cli.main scaffold rag document_qa \
  --vector-store chroma \
  --llm openai
```

**Output:**
- Creates `app/intelligence/rag/document_qa_rag.py`
- Generates complete RAG chain with retrieval and QA
- Includes document ingestion and query methods

**Required Environment Variables:**
```bash
# OpenAI
export OPENAI_API_KEY="your-key"

# Anthropic
export ANTHROPIC_API_KEY="your-key"

# Azure OpenAI
export AZURE_OPENAI_ENDPOINT="https://your-resource.openai.azure.com"
export AZURE_OPENAI_API_KEY="your-key"
export AZURE_OPENAI_DEPLOYMENT_NAME="gpt-4"

# AWS Bedrock (uses AWS credentials)
export AWS_ACCESS_KEY_ID="your-key"
export AWS_SECRET_ACCESS_KEY="your-secret"

# Vector Stores
export PINECONE_API_KEY="your-key"
export PINECONE_ENVIRONMENT="your-env"
export PINECONE_INDEX_NAME="your-index"
export QDRANT_URL="http://localhost:6333"
export QDRANT_API_KEY="your-key"
```

---

### Hyperscaler Integration

```bash
python -m cli.main scaffold hyperscaler <provider> <service>
```

**Providers:**
- `aws` - Amazon Web Services
- `azure` - Microsoft Azure
- `gcp` - Google Cloud Platform

**Example:**
```bash
# AWS S3 Storage
python -m cli.main scaffold hyperscaler aws s3_storage

# Azure Blob Storage
python -m cli.main scaffold hyperscaler azure blob_storage

# GCP Cloud Storage
python -m cli.main scaffold hyperscaler gcp gcs_storage
```

**Output:**
- Creates `app/integrations/<provider>/<service>.py`
- Generates integration class with connection, read, and write methods

**Required Dependencies:**
```bash
# AWS
pip install boto3

# Azure
pip install azure-storage-blob azure-identity

# GCP
pip install google-cloud-storage google-auth
```

**Required Environment Variables:**
```bash
# AWS
export AWS_ACCESS_KEY_ID="your-key"
export AWS_SECRET_ACCESS_KEY="your-secret"
export AWS_DEFAULT_REGION="us-east-1"

# Azure
export AZURE_STORAGE_CONNECTION_STRING="your-connection-string"
export AZURE_STORAGE_ACCOUNT_URL="https://your-account.blob.core.windows.net"

# GCP
export GOOGLE_APPLICATION_CREDENTIALS="/path/to/credentials.json"
export GCP_PROJECT_ID="your-project-id"
```

---

### UI Page/Component

```bash
python -m cli.main scaffold ui <name> [options]
```

**Options:**
- `--type` / `-t`: Type (page, component, panel) [default: page]

**Example:**
```bash
# Generate a page
python -m cli.main scaffold ui analytics_dashboard --type page

# Generate a component
python -m cli.main scaffold ui data_table --type component
```

**Output:**
- Creates `occ-dashboard/src/pages/<Name>.tsx` (for pages)
- Creates `occ-dashboard/src/components/<Name>.tsx` (for components/panels)
- Generates React component with Material-UI integration

**Next Steps:**
1. Add routing in `App.tsx` if it's a page:
```typescript
import AnalyticsDashboard from './pages/AnalyticsDashboard';

<Route path="/analytics" element={<AnalyticsDashboard />} />
```

2. Implement your UI logic
3. Add API calls using `apiService`

---

### List Generated Components

```bash
python -m cli.main scaffold list
```

Lists all generated:
- Agents
- RAG implementations
- Hyperscaler integrations
- UI pages and components

---

## 🎯 Examples

### Example 1: Complete Fraud Detection System

```bash
# 1. Create fraud detection agent
python -m cli.main scaffold agent fraud_detection \
  --type insight \
  --description "Detects fraudulent provider patterns"

# 2. Add RAG for policy context
python -m cli.main scaffold rag policy_rag \
  --vector-store chroma \
  --llm openai

# 3. Add AWS S3 for data storage
python -m cli.main scaffold hyperscaler aws s3_storage

# 4. Create fraud dashboard UI
python -m cli.main scaffold ui fraud_dashboard --type page
```

**Integration Example:**
```python
# In fraud_detection_agent.py
from ..intelligence.rag.policy_rag_rag import PolicyRagRAG
from ..integrations.aws.s3_storage import S3Storage

class FraudDetectionAgent:
    def __init__(self, evaluator, audit):
        # ... existing code ...
        self.rag = PolicyRagRAG()
        self.storage = S3Storage()
    
    def execute(self, state):
        # Get policy context from RAG
        context = self.rag.retrieve_context("fraud patterns")
        
        # Load historical data from S3
        data = self.storage.read_data(bucket="fraud-data", key="patterns.json")
        
        # Your fraud detection logic here
        # ...
```

---

### Example 2: Multi-Cloud Data Pipeline

```bash
# AWS S3 for raw data
python -m cli.main scaffold hyperscaler aws s3_storage

# Azure Blob for processed data
python -m cli.main scaffold hyperscaler azure blob_storage

# GCP BigQuery for analytics
python -m cli.main scaffold hyperscaler gcp bigquery_analytics
```

**Usage:**
```python
from ..integrations.aws.s3_storage import S3Storage
from ..integrations.azure.blob_storage import BlobStorage
from ..integrations.gcp.bigquery_analytics import BigqueryAnalytics

# Read from AWS S3
s3 = S3Storage()
raw_data = s3.read_data(bucket="raw-data", key="input.csv")

# Process data...
processed_data = process(raw_data)

# Write to Azure Blob
blob = BlobStorage()
blob.write_data(container="processed", data=processed_data)

# Query analytics in BigQuery
bq = BigqueryAnalytics()
results = bq.read_data(query="SELECT * FROM analytics.fraud_patterns")
```

---

### Example 3: Complete Analytics Dashboard

```bash
# Create dashboard page
python -m cli.main scaffold ui analytics_dashboard --type page

# Create data table component
python -m cli.main scaffold ui data_table --type component

# Create chart panel
python -m cli.main scaffold ui metrics_chart --type panel
```

**Integration:**
```typescript
// In AnalyticsDashboard.tsx
import DataTable from '../components/DataTable';
import MetricsChart from '../components/MetricsChart';

const AnalyticsDashboard = () => {
  // ... existing code ...
  
  return (
    <Box>
      <MetricsChart data={chartData} />
      <DataTable rows={tableData} />
    </Box>
  );
};
```

---

## 🏗️ Architecture

### Generated File Structure

```
qubit/backend/
├── app/
│   ├── agents/
│   │   ├── <name>_agent.py          # Generated agent
│   │   └── __init__.py              # Auto-updated
│   ├── intelligence/
│   │   └── rag/
│   │       └── <name>_rag.py        # Generated RAG
│   └── integrations/
│       ├── aws/
│       │   └── <service>.py         # AWS integration
│       ├── azure/
│       │   └── <service>.py         # Azure integration
│       └── gcp/
│           └── <service>.py          # GCP integration
│
qubit/occ-dashboard/src/
├── pages/
│   └── <Name>.tsx                   # Generated page
└── components/
    └── <Name>.tsx                   # Generated component
```

### Agent Template Structure

```python
class GeneratedAgent:
    def __init__(self, evaluator, audit):
        # Initialization with dependencies
        pass
    
    def execute(self, state):
        # Main execution logic
        # - Extract context from state
        # - Process scenario
        # - Update state based on agent type
        # - Return updated state
        pass
```

### RAG Template Structure

```python
class GeneratedRAG:
    def __init__(self, collection_name):
        # Initialize vector store and LLM
        pass
    
    def add_documents(self, documents, metadata):
        # Add documents to vector store
        pass
    
    def query(self, question):
        # Query RAG system
        # Returns: answer and source documents
        pass
    
    def retrieve_context(self, query, top_k):
        # Retrieve relevant context
        pass
```

---

## 💡 Best Practices

### 1. **Naming Conventions**
- Use `snake_case` for file names: `fraud_detection_agent.py`
- Use `PascalCase` for class names: `FraudDetectionAgent`
- Use descriptive names that indicate purpose

### 2. **Agent Development**
- Keep agents focused on single responsibility
- Use `self.evaluator.log()` for logging
- Use `self.audit.log_agent_call()` for audit trails
- Handle errors gracefully with try-except blocks

### 3. **RAG Implementation**
- Start with small document sets for testing
- Tune `top_k` parameter based on your use case
- Customize prompt templates for your domain
- Monitor token usage for cost optimization

### 4. **Cloud Integrations**
- Never hardcode credentials
- Use environment variables or IAM roles
- Implement retry logic for network operations
- Add connection pooling for high-throughput scenarios

### 5. **UI Components**
- Keep components small and focused
- Use TypeScript for type safety
- Leverage Material-UI theme for consistency
- Implement proper loading and error states

### 6. **Testing**
- Test each component independently
- Use mock data for development
- Test error scenarios
- Verify integration points

---

## 🔧 Troubleshooting

### Agent Not Appearing in List

**Problem:** Generated agent doesn't show up in `scaffold list`

**Solution:**
1. Check that `app/agents/__init__.py` was updated
2. Verify the agent file exists and has correct class name
3. Ensure the agent class is properly imported

### RAG Connection Errors

**Problem:** RAG system fails to connect to vector store or LLM

**Solution:**
1. Verify API keys are set correctly:
   ```bash
   echo $OPENAI_API_KEY  # or appropriate key
   ```
2. Check vector store is running (for local stores like Chroma)
3. Verify network connectivity for cloud services
4. Check service quotas and limits

### Integration Connection Failures

**Problem:** Cloud service integration fails to connect

**Solution:**
1. Verify credentials (environment variables or IAM roles)
2. Check service permissions
3. Verify region/endpoint configuration
4. Test credentials independently:
   ```bash
   # AWS
   aws s3 ls
   
   # Azure
   az storage account list
   
   # GCP
   gcloud storage ls
   ```

### UI Component Not Rendering

**Problem:** React component doesn't appear or has errors

**Solution:**
1. Check routing in `App.tsx` (for pages)
2. Verify imports are correct
3. Check browser console for errors
4. Ensure API endpoints are accessible
5. Verify Material-UI is installed:
   ```bash
   cd occ-dashboard
   npm install @mui/material @emotion/react @emotion/styled
   ```

### Import Errors

**Problem:** `ModuleNotFoundError` or import errors

**Solution:**
1. Verify dependencies are installed:
   ```bash
   pip install -r requirements.txt
   ```
2. Check Python path is correct
3. Verify virtual environment is activated
4. For RAG: Install specific vector store packages:
   ```bash
   pip install chromadb  # or pinecone-client, etc.
   ```

---

## 📚 Related Documentation

- [Scaffolding Guide](../SCAFFOLDING_GUIDE.md) - Detailed usage guide
- [CLI Enhanced Guide](../CLI_ENHANCED_GUIDE.md) - CLI features
- [Agent Implementation Status](../AGENT_IMPLEMENTATION_STATUS.md) - Agent architecture
- [Rule-Based Pipeline](../RULE_BASED_PIPELINE.md) - Rule engine guide

---

## 🤝 Contributing

To add new templates or improve existing ones:

1. Edit `cli/scaffold.py`
2. Add your template code
3. Test with `python -m cli.main scaffold <command>`
4. Update this README with new features

---

## 📝 License

Part of the QuBit Framework. See main project license.

---

## 🎉 Quick Reference

```bash
# Agents
python -m cli.main scaffold agent <name> --type <type>

# RAG
python -m cli.main scaffold rag <name> --vector-store <store> --llm <provider>

# Integrations
python -m cli.main scaffold hyperscaler <provider> <service>

# UI
python -m cli.main scaffold ui <name> --type <type>

# List all
python -m cli.main scaffold list
```

---

**Happy Scaffolding! 🚀**

Build amazing demos faster with QuBit Scaffolding System.

