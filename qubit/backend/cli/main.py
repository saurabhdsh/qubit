"""QuBit CLI - Enhanced Interactive Command Center"""

import sys
import os
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

import typer
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.prompt import Prompt, Confirm, IntPrompt
from rich.live import Live
from rich.layout import Layout
from rich.text import Text
from rich import box
from typing import Optional, Dict, Any
import requests
import json
from datetime import datetime

from app.models import BusinessVertical
from app.data_sources.connectors import DatabricksConnector, SparkConnector, CSVConnector

app = typer.Typer(help="QuBit - Integrated Intelligence Agentic Framework CLI")
console = Console()

# Import scaffold commands
from . import scaffold
app.add_typer(scaffold.app, name="scaffold", help="Generate agents, RAG, integrations, and UI pages")

# API base URL
API_BASE_URL = os.getenv("QUBIT_API_URL", "http://localhost:8000")

# Global data source connector
current_connector = None
connector_config = {}


def welcome_screen():
    """Display professional welcome screen"""
    console.clear()
    
    welcome_text = """
    ╔═══════════════════════════════════════════════════════════════════════════╗
    ║                                                                           ║
    ║                    ⚡ QuBit Framework ⚡                                 ║
    ║                                                                           ║
    ║         Integrated Intelligence Agentic Framework                        ║
    ║              Powered by LangChain & LangGraph                           ║
    ║                                                                           ║
    ╚═══════════════════════════════════════════════════════════════════════════╝
    """
    
    console.print(welcome_text, style="bold cyan")
    console.print("\n")
    
    info_panel = Panel(
        "[bold cyan]Welcome to QuBit![/bold cyan]\n\n"
        "QuBit is an end-to-end Integrated Intelligence Agentic Framework\n"
        "that orchestrates multiple AI agents to analyze data, detect anomalies,\n"
        "generate insights, and recommend actions.\n\n"
        "[yellow]Features:[/yellow]\n"
        "  • Multi-Agent Orchestration\n"
        "  • Real-time Anomaly Detection\n"
        "  • Intelligent Signal Fusion\n"
        "  • Automated Action Generation\n"
        "  • Multiple Data Source Support",
        title="[bold green]About QuBit[/bold green]",
        border_style="green",
        box=box.ROUNDED
    )
    
    console.print(info_panel)
    console.print("\n")


def data_source_menu() -> Optional[str]:
    """Display data source selection menu"""
    console.print("\n")
    
    menu_panel = Panel(
        "[bold yellow]Select Data Source:[/bold yellow]\n\n"
        "  1. [cyan]Azure Databricks[/cyan] - Connect to Azure Databricks cluster\n"
        "  2. [cyan]Apache Spark™[/cyan] - Connect to Apache Spark cluster\n"
        "  3. [cyan]Upload CSV File[/cyan] - Upload and analyze CSV data\n"
        "  4. [dim]Skip[/dim] - Continue without data source\n",
        title="[bold magenta]Data Source Selection[/bold magenta]",
        border_style="magenta",
        box=box.ROUNDED
    )
    
    console.print(menu_panel)
    
    choice = Prompt.ask(
        "\n[bold]Enter your choice[/bold]",
        choices=["1", "2", "3", "4"],
        default="4"
    )
    
    return choice


def configure_databricks() -> bool:
    """Configure Azure Databricks connection"""
    console.print("\n[bold cyan]Azure Databricks Configuration[/bold cyan]\n")
    
    server_hostname = Prompt.ask("Server Hostname", default="")
    http_path = Prompt.ask("HTTP Path", default="")
    access_token = Prompt.ask("Access Token", password=True, default="")
    
    if not all([server_hostname, http_path, access_token]):
        console.print("[red]All fields are required![/red]")
        return False
    
    connector = DatabricksConnector()
    config = {
        "server_hostname": server_hostname,
        "http_path": http_path,
        "access_token": access_token
    }
    
    with console.status("[bold green]Connecting to Databricks...") as status:
        connected = connector.connect(config)
    
    if connected:
        global current_connector, connector_config
        current_connector = connector
        connector_config = config
        console.print("[green]✓ Successfully connected to Azure Databricks![/green]")
        return True
    else:
        console.print("[yellow]⚠ Databricks connector configured but not connected.[/yellow]")
        console.print("[dim]Note: Install 'databricks-sql-connector' for full functionality: pip install databricks-sql-connector[/dim]")
        # Store config anyway for later use
        connector_config = config
        return True


def configure_spark() -> bool:
    """Configure Apache Spark connection"""
    global current_connector, connector_config
    
    console.print("\n[bold cyan]Apache Spark Configuration[/bold cyan]\n")

    master = Prompt.ask("Spark Master URL", default="local[*]")
    app_name = Prompt.ask("Application Name", default="QuBit")

    connector = SparkConnector()
    config = {
        "master": master,
        "app_name": app_name,
        "warehouse_dir": "/tmp/spark-warehouse"
    }
    
    with console.status("[bold green]Connecting to Spark...") as status:
        connected = connector.connect(config)
    
    if connected:
        current_connector = connector
        connector_config = config
        
        # List available tables
        console.print("[green]✓ Successfully connected to Apache Spark![/green]\n")
        
        tables = connector.list_tables()
        if tables:
            console.print(f"[bold]Available Tables ({len(tables)}):[/bold]")
            table = Table(box=box.ROUNDED, show_header=True)
            table.add_column("#", style="cyan")
            table.add_column("Table Name", style="green")
            
            for i, table_name in enumerate(tables, 1):
                table.add_row(str(i), table_name)
            
            console.print(table)
            console.print()
        else:
            console.print("[yellow]⚠ No tables found in Spark session.[/yellow]")
            console.print("[dim]Tip: Load data first with: python scripts/load_csv_to_spark_pandas.py <csv_file> -t <table_name>[/dim]")
            console.print()
        
        return True
    else:
        console.print("[yellow]⚠ Spark session could not be initialized (Java compatibility issue).[/yellow]")
        console.print("[dim]However, data can still be read from parquet files![/dim]")
        
        # Store config (global already declared at function start)
        current_connector = connector
        connector_config = config
        
        # Check for parquet files
        import os
        warehouse_dir = config.get("warehouse_dir", "/tmp/spark-warehouse")
        if os.path.exists(warehouse_dir):
            parquet_tables = []
            for item in os.listdir(warehouse_dir):
                item_path = os.path.join(warehouse_dir, item)
                if os.path.isdir(item_path):
                    parquet_file = os.path.join(item_path, "data.parquet")
                    if os.path.exists(parquet_file):
                        parquet_tables.append(item)
            
            if parquet_tables:
                console.print(f"\n[green]✓ Found {len(parquet_tables)} table(s) in parquet storage:[/green]")
                table = Table(box=box.ROUNDED, show_header=True)
                table.add_column("#", style="cyan")
                table.add_column("Table Name", style="green")
                
                for i, table_name in enumerate(parquet_tables, 1):
                    table.add_row(str(i), table_name)
                
                console.print(table)
                console.print()
                console.print("[dim]These tables can be accessed even without Spark session![/dim]")
        
        return True


def upload_csv() -> bool:
    """Upload and configure CSV file"""
    console.print("\n[bold cyan]CSV File Upload[/bold cyan]\n")
    
    file_path = Prompt.ask("CSV File Path")
    
    if not Path(file_path).exists():
        console.print(f"[red]File not found: {file_path}[/red]")
        return False
    
    connector = CSVConnector()
    config = {
        "file_path": file_path
    }
    
    with console.status("[bold green]Loading CSV file...") as status:
        connected = connector.connect(config)
    
    if connected:
        global current_connector, connector_config
        current_connector = connector
        connector_config = config
        
        # Show schema
        schema = connector.get_schema()
        console.print(f"[green]✓ Successfully loaded CSV file![/green]")
        console.print(f"[dim]Rows: {schema.get('rows', 0)}, Columns: {schema.get('columns', 0)}[/dim]")
        
        # Show column preview
        if schema.get("column_info"):
            table = Table(title="CSV Schema", box=box.ROUNDED, show_header=True)
            table.add_column("Column", style="cyan")
            table.add_column("Type", style="green")
            table.add_column("Nulls", style="yellow")
            
            for col_info in schema["column_info"][:10]:  # Show first 10 columns
                table.add_row(
                    col_info["name"],
                    col_info["type"],
                    str(col_info["nulls"])
                )
            
            console.print("\n")
            console.print(table)
        
        return True
    else:
        console.print("[red]Failed to load CSV file![/red]")
        return False


def main_menu():
    """Display main menu"""
    console.print("\n")
    
    menu_options = """
    [bold yellow]Main Menu:[/bold yellow]

    1. [cyan]Run Scenario[/cyan] - Execute agentic workflow
    2. [cyan]List Agents[/cyan] - View all available agents
    3. [cyan]View Outcomes[/cyan] - Check recent interventions
    4. [cyan]Data Source[/cyan] - Configure data source
    5. [cyan]Analyze Data[/cyan] - Analyze connected data source
    6. [red]Exit[/red] - Quit QuBit CLI
    """
    
    menu_panel = Panel(
        menu_options,
        title="[bold green]QuBit Main Menu[/bold green]",
        border_style="green",
        box=box.ROUNDED
    )
    
    console.print(menu_panel)
    
    choice = Prompt.ask(
        "\n[bold]Select an option[/bold]",
        choices=["1", "2", "3", "4", "5", "6"],
        default="1"
    )
    
    return choice


def analyze_data_source():
    """Analyze data from connected data source"""
    global current_connector
    
    if not current_connector:
        console.print("[red]No data source connected![/red]")
        console.print("[yellow]Please configure a data source first.[/yellow]")
        return
    
    console.print("\n[bold cyan]Data Source Analysis[/bold cyan]\n")
    
    # Get schema
    schema = current_connector.get_schema()
    
    if isinstance(current_connector, CSVConnector):
        # For CSV, show preview
        console.print("[bold]Loading data preview...[/bold]")
        try:
            df = current_connector.read_data(limit=10)
            
            table = Table(title="Data Preview (First 10 rows)", box=box.ROUNDED, show_header=True)
            
            # Add columns
            for col in df.columns:
                table.add_column(col, style="cyan")
            
            # Add rows
            for _, row in df.iterrows():
                table.add_row(*[str(val)[:30] for val in row.values])
            
            console.print("\n")
            console.print(table)
            
            # Now run QuBit analysis
            console.print("\n[bold yellow]Running QuBit analysis on data...[/bold yellow]\n")
            
            # Create scenario from data summary
            summary = f"Analyzing CSV data: {len(df)} rows, {len(df.columns)} columns. "
            summary += f"Columns: {', '.join(df.columns[:5])}"
            
            run_scenario_interactive("provider_network", summary, dry_run=False)
            
        except Exception as e:
            console.print(f"[red]Error analyzing data: {e}[/red]")
    
    elif isinstance(current_connector, DatabricksConnector):
        table_name = Prompt.ask("Enter table name to analyze")
        if table_name:
            try:
                df = current_connector.read_data(table=table_name, limit=100)
                console.print(f"[green]✓ Loaded {len(df)} rows from {table_name}[/green]")
                
                summary = f"Analyzing Databricks table {table_name}: {len(df)} rows, {len(df.columns)} columns"
                run_scenario_interactive("provider_network", summary, dry_run=False)
            except Exception as e:
                console.print(f"[red]Error: {e}[/red]")
    
    elif isinstance(current_connector, SparkConnector):
        # List available tables first
        tables = current_connector.list_tables()
        
        if tables:
            console.print("\n[bold]Available Tables:[/bold]")
            table_list = Table(box=box.ROUNDED, show_header=True)
            table_list.add_column("#", style="cyan")
            table_list.add_column("Table Name", style="green")
            
            for i, tbl in enumerate(tables, 1):
                table_list.add_row(str(i), tbl)
            
            console.print(table_list)
            console.print()
            
            # Let user select table
            if len(tables) == 1:
                table_name = tables[0]
                console.print(f"[dim]Using table: {table_name}[/dim]")
            else:
                choice = IntPrompt.ask("Select table number", default=1)
                if 1 <= choice <= len(tables):
                    table_name = tables[choice - 1]
                else:
                    table_name = Prompt.ask("Enter table name")
        else:
            console.print("[yellow]⚠ No tables found in Spark session.[/yellow]")
            console.print("[dim]Load data first with: python scripts/load_csv_to_spark.py <csv_file> -t <table_name> -k[/dim]")
            table_name = Prompt.ask("\nEnter table name (or press Enter to skip)", default="")
        
        if table_name:
            try:
                # Get schema first
                schema = current_connector.get_schema(table_name)
                if schema and "error" not in schema:
                    console.print(f"\n[bold]Table Schema:[/bold]")
                    console.print(f"  Rows: {schema.get('row_count', 'N/A'):,}")
                    console.print(f"  Columns: {len(schema.get('columns', []))}")
                
                # Load sample data
                console.print(f"\n[bold]Loading data from '{table_name}'...[/bold]")
                df = current_connector.read_data(table=table_name, limit=100)
                console.print(f"[green]✓ Loaded {len(df)} sample rows[/green]")
                
                # Show preview
                if len(df) > 0:
                    preview_table = Table(title=f"Data Preview - {table_name}", box=box.ROUNDED, show_header=True)
                    for col in df.columns[:5]:  # Show first 5 columns
                        preview_table.add_column(col, style="cyan")
                    
                    for _, row in df.head(5).iterrows():
                        preview_table.add_row(*[str(val)[:30] for val in row.values[:5]])
                    
                    console.print("\n")
                    console.print(preview_table)
                
                # Ask how many rows to process
                max_rows = len(df)
                limit = IntPrompt.ask(
                    f"\n[bold]How many rows to analyze?[/bold]",
                    default=min(10, max_rows)
                )
                limit = min(limit, max_rows)
                
                # Convert DataFrame to list of dicts for API
                df_subset = df.head(limit)
                data_rows = df_subset.to_dict('records')
                
                console.print(f"\n[bold yellow]Running QuBit rule-based analysis on {limit} rows...[/bold yellow]\n")
                
                # Call Spark analysis API
                with console.status("[bold green]Processing rows through rule engine...") as status:
                    try:
                        response = requests.post(
                            f"{API_BASE_URL}/api/spark-analysis/analyze",
                            json={
                                "data": data_rows,
                                "vertical": "provider_network",
                                "limit": limit,
                                "dry_run": False
                            },
                            timeout=300  # Longer timeout for batch processing
                        )
                        response.raise_for_status()
                        result = response.json()
                    except requests.exceptions.RequestException as e:
                        console.print(f"[red]Error analyzing data: {e}[/red]")
                        console.print(f"[yellow]Make sure the backend is running at {API_BASE_URL}[/yellow]")
                        return
                
                # Display results
                from .spark_results import display_spark_analysis_results
                display_spark_analysis_results(result)
            except Exception as e:
                console.print(f"[red]Error: {e}[/red]")
                console.print(f"[dim]Make sure the table exists and Spark session is running.[/dim]")


def run_scenario_interactive(vertical: Optional[str] = None, scenario: Optional[str] = None, dry_run: bool = False):
    """Run scenario interactively"""
    if not vertical:
        console.print("\n[bold cyan]Select Business Vertical:[/bold cyan]\n")
        verticals = [v.value for v in BusinessVertical]
        
        table = Table(box=box.ROUNDED, show_header=True)
        table.add_column("#", style="cyan")
        table.add_column("Vertical", style="green")
        
        for i, v in enumerate(verticals, 1):
            table.add_row(str(i), v.replace("_", " ").title())
        
        console.print(table)
        
        choice = IntPrompt.ask("\nSelect vertical", default=1)
        if 1 <= choice <= len(verticals):
            vertical = verticals[choice - 1]
        else:
            console.print("[red]Invalid selection![/red]")
            return
    
    if not scenario:
        scenario = Prompt.ask("\n[bold]Enter scenario text[/bold]")
    
    # Validate vertical
    try:
        vertical_enum = BusinessVertical(vertical.lower())
    except ValueError:
        console.print(f"[red]Invalid vertical: {vertical}[/red]")
        return
    
    console.print(f"\n[bold]Running scenario in {vertical_enum.value.replace('_', ' ').title()} vertical...[/bold]")
    console.print(f"[dim]Scenario: {scenario[:100]}{'...' if len(scenario) > 100 else ''}[/dim]\n")
    
    # Show spinner while processing
    with console.status("[bold green]Processing scenario through agent graph...") as status:
        try:
            response = requests.post(
                f"{API_BASE_URL}/api/qubit/run-scenario",
                json={
                    "vertical": vertical_enum.value,
                    "scenario_text": scenario,
                    "dry_run": dry_run
                },
                timeout=60
            )
            response.raise_for_status()
            result = response.json()
        except requests.exceptions.RequestException as e:
            console.print(f"[red]Error running scenario: {e}[/red]")
            console.print(f"[yellow]Make sure the backend is running at {API_BASE_URL}[/yellow]")
            return
    
    # Display results (reuse existing display logic)
    display_scenario_results(result)


def display_scenario_results(result: Dict[str, Any]):
    """Display scenario results beautifully"""
    console.print("\n")
    
    # Execution Trace
    execution_trace = result.get('metadata', {}).get('execution_trace', [])
    if execution_trace:
        console.print("[bold cyan]═══════════════════════════════════════════════════════════[/bold cyan]")
        console.print("[bold cyan]Agent Execution Flow[/bold cyan]")
        console.print("[bold cyan]═══════════════════════════════════════════════════════════[/bold cyan]\n")
        
        agent_type_colors = {
            "supervising": "bold magenta",
            "insight": "bold yellow",
            "signal": "bold blue",
            "action": "bold green",
            "feedback": "bold cyan"
        }
        
        for trace in execution_trace:
            agent_type = trace.get("agent_type", "unknown")
            agent_id = trace.get("agent_id", "")
            step = trace.get("step", 0)
            signals = trace.get("signals_extracted", 0)
            fused = trace.get("fused_signals", 0)
            actions = trace.get("actions_generated", 0)
            
            agent_name = agent_id.replace("_", " ").title()
            type_color = agent_type_colors.get(agent_type, "white")
            
            status_parts = []
            if signals > 0:
                status_parts.append(f"[green]📊 {signals} signal(s) extracted[/green]")
            if fused > 0:
                status_parts.append(f"[blue]🔗 {fused} fused signal(s)[/blue]")
            if actions > 0:
                status_parts.append(f"[yellow]⚡ {actions} action(s) generated[/yellow]")
            
            status = " • ".join(status_parts) if status_parts else "[dim]Processing...[/dim]"
            
            console.print(f"  [{type_color}]Step {step}: {agent_name}[/{type_color}]")
            console.print(f"    {status}\n")
        
        console.print()
    
    # Summary panel
    summary_text = f"""
[bold]Scenario ID:[/bold] {result.get('scenario_id', 'N/A')}
[bold]Vertical:[/bold] {result.get('vertical', 'N/A').replace('_', ' ').title()}
[bold]Timestamp:[/bold] {result.get('timestamp', 'N/A')}
[bold]Dry Run:[/bold] {'Yes' if result.get('dry_run', False) else 'No'}

[bold]Summary:[/bold]
{result.get('explanation', 'No explanation available')}
    """
    
    console.print(Panel(summary_text, title="[bold cyan]Scenario Result[/bold cyan]", border_style="cyan"))
    console.print("\n")
    
    # Risk Signals
    risk_signals = result.get("risk_signals", [])
    if risk_signals:
        console.print("[bold yellow]═══════════════════════════════════════════════════════════[/bold yellow]")
        console.print("[bold yellow]📊 Risk Signals Extracted by Insight Agents[/bold yellow]")
        console.print("[bold yellow]═══════════════════════════════════════════════════════════[/bold yellow]\n")
        
        signals_table = Table(
            title=f"Total Signals: {len(risk_signals)}",
            box=box.ROUNDED,
            show_header=True,
            header_style="bold red"
        )
        signals_table.add_column("Signal ID", style="cyan", no_wrap=True)
        signals_table.add_column("Type", style="white")
        signals_table.add_column("Severity", style="yellow")
        signals_table.add_column("Confidence", style="green")
        signals_table.add_column("Description", style="white")
        
        for signal in risk_signals:
            severity = signal.get("severity", "unknown")
            severity_style = {
                "low": "green",
                "medium": "yellow",
                "high": "red",
                "critical": "bold red"
            }.get(severity.lower(), "white")
            
            signals_table.add_row(
                signal.get("signal_id", "")[:8] + "...",
                signal.get("signal_type", ""),
                f"[{severity_style}]{severity}[/{severity_style}]",
                f"{signal.get('confidence', 0):.2f}",
                signal.get("description", "")[:50] + ("..." if len(signal.get("description", "")) > 50 else "")
            )
        
        console.print(signals_table)
        console.print("\n")
    
    # Fused Signals
    fused_signals = result.get("fused_signals", [])
    if fused_signals:
        console.print("[bold blue]═══════════════════════════════════════════════════════════[/bold blue]")
        console.print("[bold blue]🔗 Fused Signals Processed by Signal Agents[/bold blue]")
        console.print("[bold blue]═══════════════════════════════════════════════════════════[/bold blue]\n")
        
        fused_table = Table(
            title=f"Total Fused Signals: {len(fused_signals)}",
            box=box.ROUNDED,
            show_header=True,
            header_style="bold blue"
        )
        fused_table.add_column("Signal ID", style="cyan", no_wrap=True)
        fused_table.add_column("Priority", style="yellow")
        fused_table.add_column("Risk Score", style="red")
        fused_table.add_column("Source Signals", style="white")
        
        for signal in fused_signals:
            fused_table.add_row(
                signal.get("signal_id", "")[:8] + "...",
                str(signal.get("priority", 0)),
                f"{signal.get('risk_score', 0):.2f}",
                str(len(signal.get("source_signals", [])))
            )
        
        console.print(fused_table)
        console.print("\n")
    
    # Recommended Actions
    actions = result.get("recommended_actions", [])
    if actions:
        console.print("[bold green]═══════════════════════════════════════════════════════════[/bold green]")
        console.print("[bold green]⚡ Recommended Actions Generated by Action Agents[/bold green]")
        console.print("[bold green]═══════════════════════════════════════════════════════════[/bold green]\n")
        
        actions_table = Table(
            title=f"Total Actions: {len(actions)}",
            box=box.ROUNDED,
            show_header=True,
            header_style="bold green"
        )
        actions_table.add_column("Action ID", style="cyan", no_wrap=True)
        actions_table.add_column("Type", style="white")
        actions_table.add_column("Channel", style="yellow")
        actions_table.add_column("Tool", style="green")
        actions_table.add_column("Priority", style="red")
        actions_table.add_column("Impact", style="blue")
        
        for action in actions:
            actions_table.add_row(
                action.get("action_id", "")[:8] + "...",
                action.get("action_type", ""),
                action.get("channel", ""),
                action.get("tool", ""),
                str(action.get("priority", 0)),
                action.get("estimated_impact", "N/A") or "N/A"
            )
        
        console.print(actions_table)
        console.print("\n")


@app.command()
def start():
    """Start QuBit CLI with interactive menu"""
    welcome_screen()
    
    # Data source selection
    data_choice = data_source_menu()
    
    if data_choice == "1":
        configure_databricks()
    elif data_choice == "2":
        configure_spark()
    elif data_choice == "3":
        upload_csv()
    else:
        console.print("[dim]Skipping data source configuration...[/dim]")
    
    # Main menu loop
    while True:
        choice = main_menu()
        
        if choice == "1":
            run_scenario_interactive()
            Prompt.ask("\n[dim]Press Enter to continue...[/dim]", default="")
        elif choice == "2":
            list_agents()
            Prompt.ask("\n[dim]Press Enter to continue...[/dim]", default="")
        elif choice == "3":
            view_outcomes()
            Prompt.ask("\n[dim]Press Enter to continue...[/dim]", default="")
        elif choice == "4":
            data_choice = data_source_menu()
            if data_choice == "1":
                configure_databricks()
            elif data_choice == "2":
                configure_spark()
            elif data_choice == "3":
                upload_csv()
        elif choice == "5":
            analyze_data_source()
            Prompt.ask("\n[dim]Press Enter to continue...[/dim]", default="")
        elif choice == "6":
            console.print("\n[bold green]Thank you for using QuBit! Goodbye! 👋[/bold green]\n")
            break


def list_agents():
    """List all available agents"""
    console.print("\n[bold]Fetching agents...[/bold]\n")
    
    try:
        response = requests.get(f"{API_BASE_URL}/api/qubit/agents", timeout=10)
        response.raise_for_status()
        agents_data = response.json()
    except requests.exceptions.RequestException as e:
        console.print(f"[red]Error connecting to API: {e}[/red]")
        console.print(f"[yellow]Make sure the backend is running at {API_BASE_URL}[/yellow]")
        return
    
    # Group agents by type
    agents_by_type = {}
    for agent in agents_data:
        agent_type = agent.get("agent_type", "unknown")
        if agent_type not in agents_by_type:
            agents_by_type[agent_type] = []
        agents_by_type[agent_type].append(agent)
    
    # Create tables for each agent type
    for agent_type, agents_list in agents_by_type.items():
        table = Table(
            title=f"{agent_type.replace('_', ' ').title()} Agents",
            box=box.ROUNDED,
            show_header=True,
            header_style="bold magenta"
        )
        table.add_column("Agent ID", style="cyan", no_wrap=True)
        table.add_column("Vertical", style="green")
        table.add_column("Description", style="white")
        table.add_column("Capabilities", style="yellow")
        
        for agent in agents_list:
            vertical = agent.get("vertical", "N/A")
            capabilities = ", ".join(agent.get("capabilities", []))
            table.add_row(
                agent.get("agent_id", ""),
                vertical,
                agent.get("description", ""),
                capabilities
            )
        
        console.print(table)
        console.print()


def view_outcomes(limit: int = 50):
    """Show recent interventions and outcomes"""
    console.print(f"\n[bold]Fetching recent outcomes (limit: {limit})...[/bold]\n")
    
    try:
        response = requests.get(
            f"{API_BASE_URL}/api/qubit/outcomes",
            params={"limit": limit},
            timeout=10
        )
        response.raise_for_status()
        outcomes_data = response.json()
    except requests.exceptions.RequestException as e:
        console.print(f"[red]Error connecting to API: {e}[/red]")
        console.print(f"[yellow]Make sure the backend is running at {API_BASE_URL}[/yellow]")
        return
    
    if not outcomes_data:
        console.print("[yellow]No outcomes found.[/yellow]")
        return
    
    # Create outcomes table
    outcomes_table = Table(
        title="Recent Interventions & Outcomes",
        box=box.ROUNDED,
        show_header=True,
        header_style="bold magenta"
    )
    outcomes_table.add_column("Intervention ID", style="cyan", no_wrap=True)
    outcomes_table.add_column("Vertical", style="green")
    outcomes_table.add_column("Timestamp", style="white")
    outcomes_table.add_column("Outcome", style="yellow")
    outcomes_table.add_column("Success", style="green")
    
    for outcome in outcomes_data:
        success = outcome.get("success", False)
        success_text = "[green]✓[/green]" if success else "[red]✗[/red]"
        
        timestamp = outcome.get("timestamp", "")
        if timestamp:
            try:
                dt = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
                timestamp = dt.strftime("%Y-%m-%d %H:%M:%S")
            except:
                pass
        
        outcomes_table.add_row(
            outcome.get("intervention_id", "")[:12] + "...",
            outcome.get("vertical", "unknown").replace("_", " ").title(),
            timestamp,
            outcome.get("outcome", "unknown"),
            success_text
        )
    
    console.print(outcomes_table)
    console.print("\n")


# Keep existing commands for backward compatibility
@app.command()
def agents():
    """List all available agents"""
    list_agents()


@app.command()
def run(
    vertical: str = typer.Option(..., "--vertical", "-v", help="Business vertical"),
    scenario: str = typer.Argument(..., help="Scenario text to process"),
    dry_run: bool = typer.Option(False, "--dry-run", help="Run in dry-run mode")
):
    """Run an agentic workflow for a scenario"""
    run_scenario_interactive(vertical, scenario, dry_run)


@app.command()
def outcomes(
    limit: int = typer.Option(50, "--limit", "-l", help="Number of outcomes to display")
):
    """Show recent interventions and outcomes"""
    view_outcomes(limit)


if __name__ == "__main__":
    app()
