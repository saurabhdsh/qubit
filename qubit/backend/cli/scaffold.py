"""QuBit Scaffolding CLI - Rapid Demo Generation Tools"""

import os
import sys
from pathlib import Path
from typing import Optional
import typer
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt, Confirm
from rich.table import Table
import json

app = typer.Typer(help="QuBit Scaffolding - Generate agents, RAG, integrations, and UI pages")
console = Console()

# Base paths
BACKEND_DIR = Path(__file__).parent.parent
APP_DIR = BACKEND_DIR / "app"
TEMPLATES_DIR = BACKEND_DIR / "cli" / "templates"


def ensure_templates_dir():
    """Ensure templates directory exists"""
    TEMPLATES_DIR.mkdir(parents=True, exist_ok=True)


@app.command()
def agent(
    name: str = typer.Argument(..., help="Agent name (e.g., 'fraud_detection')"),
    agent_type: str = typer.Option("insight", "--type", "-t", help="Agent type: insight, signal, action, feedback"),
    vertical: Optional[str] = typer.Option(None, "--vertical", "-v", help="Business vertical"),
    description: Optional[str] = typer.Option(None, "--description", "-d", help="Agent description")
):
    """Generate a new agent"""
    console.print(f"\n[bold cyan]🚀 Generating {agent_type} agent: {name}[/bold cyan]\n")
    
    # Normalize name
    agent_class = "".join(word.capitalize() for word in name.split("_")) + "Agent"
    agent_file = name.lower().replace(" ", "_")
    
    # Create agent file
    agents_dir = APP_DIR / "agents"
    agents_dir.mkdir(exist_ok=True)
    
    agent_path = agents_dir / f"{agent_file}_agent.py"
    
    if agent_path.exists():
        if not Confirm.ask(f"[yellow]Agent file {agent_path.name} already exists. Overwrite?[/yellow]"):
            console.print("[red]Cancelled.[/red]")
            return
    
    # Generate agent code - prepare variables to avoid nested f-strings
    agent_desc = description or f'{agent_type.title()} Agent: {name.replace("_", " ").title()}'
    vertical_default = vertical or 'provider_network'
    vertical_init = f'\n        self.vertical = "{vertical}"' if vertical else ''
    
    agent_code = f'''"""Generated {agent_type} agent: {agent_desc}"""

from typing import Dict, Any, List, Optional
from ..intelligence.tools import Evaluator
from ..data_governance.storage import SecurityAudit
import uuid
from datetime import datetime


class {agent_class}:
    """{agent_desc}"""
    
    def __init__(self, evaluator: Evaluator, audit: SecurityAudit):
        """Initialize {agent_class}"""
        self.agent_id = "{agent_file}"
        self.agent_type = "{agent_type}"
        self.evaluator = evaluator
        self.audit = audit{vertical_init}
    
    def execute(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Execute {agent_class} logic"""
        self.audit.log_agent_call(self.agent_id, self.agent_type, state)
        
        # Extract context from state
        scenario_text = state.get("scenario_text", "")
        vertical = state.get("vertical", "{vertical_default}")
        
        # TODO: Implement your agent logic here
        scenario_preview = scenario_text[:50] if len(scenario_text) > 50 else scenario_text
        self.evaluator.log("info", "Executing " + self.agent_id + " for scenario: " + scenario_preview)
        
        # Example: Process the scenario
        scenario_output = scenario_text[:100] if len(scenario_text) > 100 else scenario_text
        result = {{
            "agent_id": self.agent_id,
            "timestamp": datetime.now().isoformat(),
            "status": "success",
            "output": "Processed scenario: " + scenario_output
        }}
        
        # Update state based on agent type
        if self.agent_type == "insight":
            # Add insights to state
            insights = state.get("risk_signals", [])
            insights.append({{
                "signal_id": str(uuid.uuid4()),
                "signal_type": "insight",
                "severity": "medium",
                "description": result["output"],
                "confidence": 0.7,
                "metadata": result
            }})
            state["risk_signals"] = insights
            
        elif self.agent_type == "signal":
            # Add signals to state
            signals = state.get("fused_signals", [])
            signals.append({{
                "signal_id": str(uuid.uuid4()),
                "priority": "medium",
                "description": result["output"],
                "metadata": result
            }})
            state["fused_signals"] = signals
            
        elif self.agent_type == "action":
            # Add actions to state
            actions = state.get("recommended_actions", [])
            actions.append({{
                "action_id": str(uuid.uuid4()),
                "action_type": "recommendation",
                "description": result["output"],
                "metadata": result
            }})
            state["recommended_actions"] = actions
        
        self.evaluator.log("info", "✓ " + self.agent_id + " completed successfully")
        return state
'''
    
    # Write agent file
    agent_path.write_text(agent_code)
    console.print(f"[green]✓[/green] Created agent: [bold]{agent_path}[/bold]")
    
    # Update __init__.py
    init_file = agents_dir / "__init__.py"
    if init_file.exists():
        init_content = init_file.read_text()
        if f"from .{agent_file}_agent import {agent_class}" not in init_content:
            init_content += f"\nfrom .{agent_file}_agent import {agent_class}\n"
            init_file.write_text(init_content)
            console.print(f"[green]✓[/green] Updated agents/__init__.py")
    
    # Show next steps
    console.print(f"\n[bold]Next steps:[/bold]")
    console.print(f"1. Implement your logic in [cyan]{agent_path.name}[/cyan]")
    console.print(f"2. Register the agent in [cyan]app/agents/graph.py[/cyan]")
    console.print(f"3. Add API endpoint in [cyan]app/api/main.py[/cyan] if needed\n")


@app.command()
def rag(
    name: str = typer.Argument(..., help="RAG implementation name (e.g., 'document_qa')"),
    vector_store: str = typer.Option("chroma", "--vector-store", "-v", help="Vector store: chroma, pinecone, weaviate, qdrant"),
    llm_provider: str = typer.Option("openai", "--llm", "-l", help="LLM provider: openai, anthropic, azure_openai, bedrock")
):
    """Generate a RAG implementation"""
    console.print(f"\n[bold cyan]🧠 Generating RAG implementation: {name}[/bold cyan]\n")
    
    rag_dir = APP_DIR / "intelligence" / "rag"
    rag_dir.mkdir(parents=True, exist_ok=True)
    
    rag_file = rag_dir / f"{name}_rag.py"
    
    if rag_file.exists():
        if not Confirm.ask(f"[yellow]RAG file {rag_file.name} already exists. Overwrite?[/yellow]"):
            console.print("[red]Cancelled.[/red]")
            return
    
    # Generate RAG code based on vector store
    vector_store_imports = {
        "chroma": "from langchain_community.vectorstores import Chroma",
        "pinecone": "from langchain_community.vectorstores import Pinecone",
        "weaviate": "from langchain_community.vectorstores import Weaviate",
        "qdrant": "from langchain_community.vectorstores import Qdrant"
    }
    
    llm_imports = {
        "openai": "from langchain_openai import ChatOpenAI, OpenAIEmbeddings",
        "anthropic": "from langchain_anthropic import ChatAnthropic\nfrom langchain_openai import OpenAIEmbeddings",
        "azure_openai": "from langchain_openai import AzureChatOpenAI, AzureOpenAIEmbeddings",
        "bedrock": "from langchain_aws import ChatBedrock, BedrockEmbeddings"
    }
    
    rag_code = f'''"""RAG Implementation: {name}"""

from typing import List, Dict, Any, Optional
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate
{vector_store_imports.get(vector_store, "# Add vector store import")}
{llm_imports.get(llm_provider, "# Add LLM import")}
from ..data_governance.storage import VectorStore
import os


class {name.replace("_", " ").title().replace(" ", "")}RAG:
    """RAG implementation using {vector_store} and {llm_provider}"""
    
    def __init__(self, collection_name: str = "{name}"):
        """Initialize RAG system"""
        self.collection_name = collection_name
        self.vector_store = None
        self.llm = None
        self.retriever = None
        self.qa_chain = None
        self._initialize_components()
    
    def _initialize_components(self):
        """Initialize vector store and LLM"""
        # Initialize embeddings
        embeddings = self._get_embeddings()
        
        # Initialize vector store
        self.vector_store = self._get_vector_store(embeddings)
        
        # Initialize LLM
        self.llm = self._get_llm()
        
        # Create retriever
        if self.vector_store:
            self.retriever = self.vector_store.as_retriever(
                search_type="similarity",
                search_kwargs={{"k": 5}}
            )
            
            # Create QA chain
            prompt_template = """Use the following pieces of context to answer the question.
If you don't know the answer, just say that you don't know, don't try to make up an answer.

Context: {{context}}

Question: {{question}}

Answer:"""
            
            prompt = PromptTemplate(
                template=prompt_template,
                input_variables=["context", "question"]
            )
            
            self.qa_chain = RetrievalQA.from_chain_type(
                llm=self.llm,
                chain_type="stuff",
                retriever=self.retriever,
                return_source_documents=True,
                chain_type_kwargs={{"prompt": prompt}}
            )
    
    def _get_embeddings(self):
        """Get embeddings model"""
        {"# OpenAI embeddings" if llm_provider == "openai" else ""}
        {"# Azure OpenAI embeddings" if llm_provider == "azure_openai" else ""}
        {"# Bedrock embeddings" if llm_provider == "bedrock" else ""}
        {"# Use OpenAI embeddings as default" if llm_provider == "anthropic" else ""}
        
        if "{llm_provider}" == "openai":
            return OpenAIEmbeddings(openai_api_key=os.getenv("OPENAI_API_KEY"))
        elif "{llm_provider}" == "azure_openai":
            return AzureOpenAIEmbeddings(
                azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
                api_key=os.getenv("AZURE_OPENAI_API_KEY"),
                api_version="2024-02-15-preview"
            )
        elif "{llm_provider}" == "bedrock":
            return BedrockEmbeddings()
        else:
            # Default to OpenAI for embeddings
            return OpenAIEmbeddings(openai_api_key=os.getenv("OPENAI_API_KEY"))
    
    def _get_llm(self):
        """Get LLM model"""
        if "{llm_provider}" == "openai":
            return ChatOpenAI(
                model="gpt-4",
                temperature=0,
                openai_api_key=os.getenv("OPENAI_API_KEY")
            )
        elif "{llm_provider}" == "anthropic":
            return ChatAnthropic(
                model="claude-3-opus-20240229",
                anthropic_api_key=os.getenv("ANTHROPIC_API_KEY")
            )
        elif "{llm_provider}" == "azure_openai":
            return AzureChatOpenAI(
                azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
                api_key=os.getenv("AZURE_OPENAI_API_KEY"),
                api_version="2024-02-15-preview",
                deployment_name=os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME", "gpt-4")
            )
        elif "{llm_provider}" == "bedrock":
            return ChatBedrock(
                model_id="anthropic.claude-3-opus-20240229-v1:0"
            )
        else:
            raise ValueError(f"Unsupported LLM provider: {llm_provider}")
    
    def _get_vector_store(self, embeddings):
        """Get vector store instance"""
        if "{vector_store}" == "chroma":
            return Chroma(
                collection_name=self.collection_name,
                embedding_function=embeddings,
                persist_directory="./chroma_db"
            )
        elif "{vector_store}" == "pinecone":
            import pinecone
            pinecone.init(
                api_key=os.getenv("PINECONE_API_KEY"),
                environment=os.getenv("PINECONE_ENVIRONMENT")
            )
            index = pinecone.Index(os.getenv("PINECONE_INDEX_NAME", self.collection_name))
            return Pinecone.from_existing_index(
                index_name=os.getenv("PINECONE_INDEX_NAME", self.collection_name),
                embedding=embeddings
            )
        elif "{vector_store}" == "weaviate":
            return Weaviate.from_existing_index(
                index_name=self.collection_name,
                embedding=embeddings
            )
        elif "{vector_store}" == "qdrant":
            from qdrant_client import QdrantClient
            client = QdrantClient(
                url=os.getenv("QDRANT_URL", "http://localhost:6333"),
                api_key=os.getenv("QDRANT_API_KEY")
            )
            return Qdrant(
                client=client,
                collection_name=self.collection_name,
                embeddings=embeddings
            )
        else:
            raise ValueError(f"Unsupported vector store: {vector_store}")
    
    def add_documents(self, documents: List[str], metadata: Optional[List[Dict[str, Any]]] = None):
        """Add documents to vector store"""
        if not self.vector_store:
            raise ValueError("Vector store not initialized")
        
        self.vector_store.add_texts(
            texts=documents,
            metadatas=metadata or [{{}}] * len(documents)
        )
    
    def query(self, question: str) -> Dict[str, Any]:
        """Query the RAG system"""
        if not self.qa_chain:
            raise ValueError("QA chain not initialized")
        
        result = self.qa_chain.invoke({{"query": question}})
        
        return {{
            "answer": result["result"],
            "source_documents": [
                {{
                    "content": doc.page_content,
                    "metadata": doc.metadata
                }}
                for doc in result.get("source_documents", [])
            ]
        }}
    
    def retrieve_context(self, query: str, top_k: int = 5) -> List[str]:
        """Retrieve relevant context for a query"""
        if not self.retriever:
            raise ValueError("Retriever not initialized")
        
        docs = self.retriever.get_relevant_documents(query)
        return [doc.page_content for doc in docs[:top_k]]
'''
    
    rag_file.write_text(rag_code)
    console.print(f"[green]✓[/green] Created RAG implementation: [bold]{rag_file}[/bold]")
    
    # Create requirements file snippet
    requirements = {
        "chroma": "chromadb",
        "pinecone": "pinecone-client langchain-pinecone",
        "weaviate": "weaviate-client",
        "qdrant": "qdrant-client"
    }
    
    console.print(f"\n[bold]Next steps:[/bold]")
    console.print(f"1. Install dependencies: [cyan]pip install {requirements.get(vector_store, '')} langchain langchain-{llm_provider.replace('_', '-')}[/cyan]")
    console.print(f"2. Set environment variables for API keys")
    console.print(f"3. Add documents using [cyan]add_documents()[/cyan]")
    console.print(f"4. Query using [cyan]query()[/cyan] method\n")


@app.command()
def hyperscaler(
    provider: str = typer.Argument(..., help="Hyperscaler: aws, azure, gcp"),
    service: str = typer.Argument(..., help="Service name (e.g., 's3_storage', 'blob_storage', 'gcs_storage')")
):
    """Generate hyperscaler integration"""
    console.print(f"\n[bold cyan]☁️  Generating {provider.upper()} integration: {service}[/bold cyan]\n")
    
    integrations_dir = APP_DIR / "integrations" / provider
    integrations_dir.mkdir(parents=True, exist_ok=True)
    
    service_file = integrations_dir / f"{service}.py"
    
    if service_file.exists():
        if not Confirm.ask(f"[yellow]Integration file {service_file.name} already exists. Overwrite?[/yellow]"):
            console.print("[red]Cancelled.[/red]")
            return
    
    # Generate integration code based on provider
    if provider == "aws":
        integration_code = f'''"""AWS Integration: {service}"""

from typing import Dict, Any, Optional, List
import boto3
from botocore.exceptions import ClientError
import os
import json


class {service.replace("_", " ").title().replace(" ", "")}:
    """AWS {service.replace("_", " ").title()} Integration"""
    
    def __init__(self, region: str = "us-east-1"):
        """Initialize AWS service"""
        self.region = region
        self.client = None
        self._initialize_client()
    
    def _initialize_client(self):
        """Initialize AWS client"""
        # Configure credentials from environment or IAM role
        aws_access_key = os.getenv("AWS_ACCESS_KEY_ID")
        aws_secret_key = os.getenv("AWS_SECRET_ACCESS_KEY")
        
        if aws_access_key and aws_secret_key:
            self.client = boto3.client(
                "{service.split('_')[0]}",  # e.g., 's3' from 's3_storage'
                region_name=self.region,
                aws_access_key_id=aws_access_key,
                aws_secret_access_key=aws_secret_key
            )
        else:
            # Use IAM role or default credentials
            self.client = boto3.client(
                "{service.split('_')[0]}",
                region_name=self.region
            )
    
    def connect(self) -> bool:
        """Test connection to AWS service"""
        try:
            # TODO: Add connection test logic
            return True
        except ClientError as e:
            print(f"Error connecting to AWS: {{e}}")
            return False
    
    def read_data(self, **kwargs) -> Any:
        """Read data from AWS service"""
        # TODO: Implement read logic
        pass
    
    def write_data(self, data: Any, **kwargs) -> bool:
        """Write data to AWS service"""
        # TODO: Implement write logic
        pass
'''
    
    elif provider == "azure":
        integration_code = f'''"""Azure Integration: {service}"""

from typing import Dict, Any, Optional, List
from azure.identity import DefaultAzureCredential
from azure.core.exceptions import AzureError
import os
import json


class {service.replace("_", " ").title().replace(" ", "")}:
    """Azure {service.replace("_", " ").title()} Integration"""
    
    def __init__(self, connection_string: Optional[str] = None):
        """Initialize Azure service"""
        self.connection_string = connection_string or os.getenv("AZURE_STORAGE_CONNECTION_STRING")
        self.client = None
        self._initialize_client()
    
    def _initialize_client(self):
        """Initialize Azure client"""
        # TODO: Initialize Azure client based on service type
        # Example for Blob Storage:
        # from azure.storage.blob import BlobServiceClient
        # if self.connection_string:
        #     self.client = BlobServiceClient.from_connection_string(self.connection_string)
        # else:
        #     credential = DefaultAzureCredential()
        #     self.client = BlobServiceClient(
        #         account_url=os.getenv("AZURE_STORAGE_ACCOUNT_URL"),
        #         credential=credential
        #     )
        pass
    
    def connect(self) -> bool:
        """Test connection to Azure service"""
        try:
            # TODO: Add connection test logic
            return True
        except AzureError as e:
            print(f"Error connecting to Azure: {{e}}")
            return False
    
    def read_data(self, **kwargs) -> Any:
        """Read data from Azure service"""
        # TODO: Implement read logic
        pass
    
    def write_data(self, data: Any, **kwargs) -> bool:
        """Write data to Azure service"""
        # TODO: Implement write logic
        pass
'''
    
    elif provider == "gcp":
        integration_code = f'''"""GCP Integration: {service}"""

from typing import Dict, Any, Optional, List
from google.cloud import storage  # or other GCP client
from google.auth.exceptions import DefaultCredentialsError
import os
import json


class {service.replace("_", " ").title().replace(" ", "")}:
    """GCP {service.replace("_", " ").title()} Integration"""
    
    def __init__(self, project_id: Optional[str] = None):
        """Initialize GCP service"""
        self.project_id = project_id or os.getenv("GCP_PROJECT_ID")
        self.client = None
        self._initialize_client()
    
    def _initialize_client(self):
        """Initialize GCP client"""
        # TODO: Initialize GCP client based on service type
        # Example for Cloud Storage:
        # self.client = storage.Client(project=self.project_id)
        pass
    
    def connect(self) -> bool:
        """Test connection to GCP service"""
        try:
            # TODO: Add connection test logic
            return True
        except DefaultCredentialsError as e:
            print(f"Error connecting to GCP: {{e}}")
            print("Make sure GOOGLE_APPLICATION_CREDENTIALS is set or use gcloud auth")
            return False
    
    def read_data(self, **kwargs) -> Any:
        """Read data from GCP service"""
        # TODO: Implement read logic
        pass
    
    def write_data(self, data: Any, **kwargs) -> bool:
        """Write data to GCP service"""
        # TODO: Implement write logic
        pass
'''
    
    service_file.write_text(integration_code)
    console.print(f"[green]✓[/green] Created {provider.upper()} integration: [bold]{service_file}[/bold]")
    
    # Create __init__.py
    init_file = integrations_dir / "__init__.py"
    if not init_file.exists():
        init_file.write_text(f'"""{provider.upper()} integrations"""\n')
    
    console.print(f"\n[bold]Next steps:[/bold]")
    console.print(f"1. Install SDK: [cyan]pip install boto3[/cyan] (AWS) or [cyan]pip install azure-storage-blob[/cyan] (Azure) or [cyan]pip install google-cloud-storage[/cyan] (GCP)")
    console.print(f"2. Configure credentials (environment variables or IAM)")
    console.print(f"3. Implement read_data() and write_data() methods")
    console.print(f"4. Test connection using connect() method\n")


@app.command()
def ui(
    name: str = typer.Argument(..., help="UI page name (e.g., 'analytics_dashboard')"),
    page_type: str = typer.Option("page", "--type", "-t", help="Type: page, component, panel")
):
    """Generate a React UI page/component"""
    console.print(f"\n[bold cyan]🎨 Generating React UI: {name}[/bold cyan]\n")
    
    ui_dir = Path(BACKEND_DIR.parent) / "occ-dashboard" / "src"
    
    if not ui_dir.exists():
        console.print(f"[red]❌ UI directory not found at {ui_dir}[/red]")
        console.print("Make sure you're in the QuBit project root")
        return
    
    # Determine target directory
    if page_type == "page":
        target_dir = ui_dir / "pages"
    elif page_type == "component":
        target_dir = ui_dir / "components"
    else:  # panel
        target_dir = ui_dir / "components"
    
    target_dir.mkdir(parents=True, exist_ok=True)
    
    component_name = "".join(word.capitalize() for word in name.split("_"))
    component_file = target_dir / f"{component_name}.tsx"
    
    if component_file.exists():
        if not Confirm.ask(f"[yellow]Component {component_file.name} already exists. Overwrite?[/yellow]"):
            console.print("[red]Cancelled.[/red]")
            return
    
    # Generate React component
    component_code = f'''import React, {{ useState, useEffect }} from 'react';
import {{ Box, Typography, Paper, Grid }} from '@mui/material';
import {{ apiService }} from '../services/api';

interface {component_name}Props {{
  // Add your props here
}}

const {component_name}: React.FC<{component_name}Props> = () => {{
  const [loading, setLoading] = useState(false);
  const [data, setData] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {{
    // Load data on mount
    loadData();
  }}, []);

  const loadData = async () => {{
    setLoading(true);
    setError(null);
    try {{
      // TODO: Replace with your API call
      // const result = await apiService.getData();
      // setData(result);
    }} catch (err) {{
      setError(err instanceof Error ? err.message : 'An error occurred');
    }} finally {{
      setLoading(false);
    }}
  }};

  if (loading) {{
    return (
      <Box sx={{ p: 3 }}>
        <Typography>Loading...</Typography>
      </Box>
    );
  }}

  if (error) {{
    return (
      <Box sx={{ p: 3 }}>
        <Typography color="error">{{error}}</Typography>
      </Box>
    );
  }}

  return (
    <Box sx={{ p: 3 }}>
      <Typography variant="h4" gutterBottom>
        {component_name}
      </Typography>
      
      <Grid container spacing={3}>
        <Grid item xs={12}>
          <Paper sx={{ p: 2 }}>
            <Typography variant="h6">Content</Typography>
            {{/* TODO: Add your UI components here */}}
          </Paper>
        </Grid>
      </Grid>
    </Box>
  );
}};

export default {component_name};
'''
    
    component_file.write_text(component_code)
    console.print(f"[green]✓[/green] Created React component: [bold]{component_file}[/bold]")
    
    # If it's a page, update App.tsx routing
    if page_type == "page":
        app_file = ui_dir / "App.tsx"
        if app_file.exists():
            console.print(f"\n[yellow]⚠[/yellow]  Don't forget to add the route in [cyan]App.tsx[/cyan]:")
            console.print(f'  <Route path="/{name}" element={{<{component_name} />}} />')
    
    console.print(f"\n[bold]Next steps:[/bold]")
    console.print(f"1. Implement your UI logic in [cyan]{component_file.name}[/cyan]")
    console.print(f"2. Add API calls using [cyan]apiService[/cyan]")
    console.print(f"3. Add routing in [cyan]App.tsx[/cyan] if it's a page")
    console.print(f"4. Style with Material-UI components\n")


@app.command()
def list():
    """List all generated components"""
    console.print("\n[bold cyan]📋 QuBit Generated Components[/bold cyan]\n")
    
    # List agents
    agents_dir = APP_DIR / "agents"
    if agents_dir.exists():
        agents = [f.stem for f in agents_dir.glob("*_agent.py") if f.stem != "__init__"]
        if agents:
            console.print("[bold]🤖 Agents:[/bold]")
            for agent in sorted(agents):
                console.print(f"  • {agent}")
    
    # List RAG implementations
    rag_dir = APP_DIR / "intelligence" / "rag"
    if rag_dir.exists():
        rag_impls = [f.stem for f in rag_dir.glob("*_rag.py")]
        if rag_impls:
            console.print("\n[bold]🧠 RAG Implementations:[/bold]")
            for rag in sorted(rag_impls):
                console.print(f"  • {rag}")
    
    # List integrations
    integrations_dir = APP_DIR / "integrations"
    if integrations_dir.exists():
        for provider_dir in integrations_dir.iterdir():
            if provider_dir.is_dir():
                integrations = [f.stem for f in provider_dir.glob("*.py") if f.stem != "__init__"]
                if integrations:
                    console.print(f"\n[bold]☁️  {provider_dir.name.upper()} Integrations:[/bold]")
                    for integration in sorted(integrations):
                        console.print(f"  • {integration}")
    
    # List UI components
    ui_dir = Path(BACKEND_DIR.parent) / "occ-dashboard" / "src"
    if ui_dir.exists():
        pages = [f.stem for f in (ui_dir / "pages").glob("*.tsx")] if (ui_dir / "pages").exists() else []
        components = [f.stem for f in (ui_dir / "components").glob("*.tsx")] if (ui_dir / "components").exists() else []
        
        if pages:
            console.print("\n[bold]📄 UI Pages:[/bold]")
            for page in sorted(pages):
                console.print(f"  • {page}")
        
        if components:
            console.print("\n[bold]🧩 UI Components:[/bold]")
            for comp in sorted(components):
                console.print(f"  • {comp}")
    
    console.print()


if __name__ == "__main__":
    app()

