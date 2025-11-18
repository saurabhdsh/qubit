"""Display Spark analysis results"""

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import box
from typing import Dict, Any

console = Console()


def display_spark_analysis_results(result: Dict[str, Any]):
    """Display Spark analysis results beautifully"""
    console.print("\n")
    
    # ML Analysis Panel (always show)
    ml_analysis = result.get("ml_analysis", {})
    # Always show ML panel - check if it exists in response
    show_ml_panel = "ml_analysis" in result or ml_analysis
    
    if show_ml_panel:
        ml_trained = ml_analysis.get("ml_trained", False)
        ml_status = "[green]✓ Active[/green]" if ml_trained else "[yellow]⚠ Rule-Based Only[/yellow]"
        
        ml_text = f"""
        [bold]ML Models Status:[/bold] {ml_status}
        
        [bold cyan]Anomaly Detection:[/bold cyan]
        [bold]Med Spend Anomalies:[/bold] {ml_analysis.get('med_spend_anomalies', 0):,}
        [bold]Denial Anomalies:[/bold] {ml_analysis.get('denial_anomalies', 0):,}
        [bold]Both Anomalies:[/bold] {ml_analysis.get('both_anomalies', 0):,}
        
        [bold cyan]Detection Method:[/bold cyan]
        [bold]ML-Based Detections:[/bold] {ml_analysis.get('total_ml_detections', 0):,}
        [bold]Rule-Based Detections:[/bold] {ml_analysis.get('total_rule_detections', 0):,}
        
        [bold cyan]Anomaly Scores (avg):[/bold cyan]
        [bold]Med Spend Score:[/bold] {ml_analysis.get('avg_med_spend_score', 0.0):.3f}
        [bold]Denial Score:[/bold] {ml_analysis.get('avg_denial_score', 0.0):.3f}
        """ if ml_analysis else """
        [bold]ML Models Status:[/bold] [yellow]⚠ Not Available[/yellow]
        [dim]ML analysis data not found in response[/dim]
        """
        
        ml_panel = Panel(
            ml_text,
            title="[bold cyan]🤖 ML-Based Analysis[/bold cyan]",
            border_style="cyan",
            box=box.ROUNDED
        )
        console.print(ml_panel)
        console.print()
    
    # Summary Panel
    summary = result.get("summary", {})
    summary_text = f"""
    [bold]Rows Processed:[/bold] {result.get('rows_processed', 0):,}
    [bold]Total Insights:[/bold] {result.get('total_insights', 0):,}
    [bold]Total Signals:[/bold] {result.get('total_signals', 0):,}
    [bold]Total Leads:[/bold] {result.get('total_leads', 0):,}
    [bold]Total Actions:[/bold] {result.get('total_actions', 0):,}
    
    [bold]Records with Insights:[/bold] {summary.get('records_with_insights', 0):,}
    [bold]Records with Signals:[/bold] {summary.get('records_with_signals', 0):,}
    [bold]Records with Leads:[/bold] {summary.get('records_with_leads', 0):,}
    [bold]Records with Actions:[/bold] {summary.get('records_with_actions', 0):,}
    """
    
    summary_panel = Panel(
        summary_text,
        title="[bold green]📊 Analysis Summary[/bold green]",
        border_style="green",
        box=box.ROUNDED
    )
    console.print(summary_panel)
    
    # Results Table
    results = result.get("results", [])
    if results:
        console.print("\n[bold cyan]═══════════════════════════════════════════════════════════[/bold cyan]")
        console.print("[bold cyan]Detailed Results (First 10 records)[/bold cyan]")
        console.print("[bold cyan]═══════════════════════════════════════════════════════════[/bold cyan]\n")
        
        results_table = Table(box=box.ROUNDED, show_header=True, padding=(0, 1))
        results_table.add_column("Record ID", style="cyan", width=10, justify="center")
        results_table.add_column("Provider TIN", style="green", width=12, justify="left")
        results_table.add_column("Category", style="yellow", width=18, justify="left")
        results_table.add_column("🔴 Anomalies", style="red", width=18, justify="center", no_wrap=True)
        results_table.add_column("📊 Insights", style="magenta", width=10, justify="center")
        results_table.add_column("🔗 Signals", style="blue", width=10, justify="center")
        results_table.add_column("💡 Leads", style="yellow", width=10, justify="center")
        results_table.add_column("⚡ Actions", style="red", width=10, justify="center")
        
        for r in results[:10]:
            anomaly_flags = r.get("anomaly_flags", {})
            anomalies = []
            if anomaly_flags.get("med_spend"):
                anomalies.append("[red]💰 Med[/red]")
            if anomaly_flags.get("denial"):
                anomalies.append("[red]🚫 Denial[/red]")
            if anomalies:
                anomaly_str = " + ".join(anomalies)
            else:
                anomaly_str = "[green]✓ None[/green]"
            
            # Truncate category if too long
            category = r.get("business_category", "N/A")
            if len(category) > 17:
                category = category[:14] + "..."
            
            results_table.add_row(
                str(r.get("record_id", "N/A")),
                r.get("provider_tin", "N/A")[:11],
                category,
                anomaly_str,
                str(len(r.get("insights", []))),
                str(len(r.get("signals", []))),
                str(len(r.get("leads", []))),
                str(len(r.get("actions", [])))
            )
        
        console.print(results_table)
        
        # Show sample insights/signals/actions for first record
        if results:
            first_result = results[0]
            console.print("\n[bold cyan]═══════════════════════════════════════════════════════════[/bold cyan]")
            console.print(f"[bold cyan]Sample Results for Record {first_result.get('record_id', 'N/A')}[/bold cyan]")
            console.print("[bold cyan]═══════════════════════════════════════════════════════════[/bold cyan]\n")
            
            # ML Analysis for this record
            ml_analysis = first_result.get("ml_analysis", {})
            if ml_analysis:
                console.print(f"[bold cyan]🤖 ML Analysis:[/bold cyan]")
                method = ml_analysis.get("ml_detection_method", "rule_based")
                method_display = "[green]ML-Based[/green]" if method == "ml_based" else "[yellow]Rule-Based[/yellow]"
                console.print(f"  Detection Method: {method_display}")
                
                anomaly_flags = first_result.get("anomaly_flags", {})
                if anomaly_flags.get("med_spend"):
                    score = ml_analysis.get("med_spend_anomaly_score")
                    score_str = f" (score: {score:.3f})" if score is not None else ""
                    console.print(f"  [red]💰 Med Spend Anomaly Detected{score_str}[/red]")
                if anomaly_flags.get("denial"):
                    score = ml_analysis.get("denial_anomaly_score")
                    score_str = f" (score: {score:.3f})" if score is not None else ""
                    console.print(f"  [red]🚫 Denial Anomaly Detected{score_str}[/red]")
                if not anomaly_flags.get("med_spend") and not anomaly_flags.get("denial"):
                    console.print(f"  [green]✓ No anomalies detected[/green]")
                console.print()
            
            # Insights
            insights = first_result.get("insights", [])
            if insights:
                console.print(f"[bold yellow]📊 Insights ({len(insights)}):[/bold yellow]")
                for i, insight in enumerate(insights[:3], 1):
                    severity = insight.get('severity', 'medium').upper()
                    if severity == "HIGH":
                        severity_tag = "[red]"
                        severity_close = "[/red]"
                    elif severity == "MEDIUM":
                        severity_tag = "[yellow]"
                        severity_close = "[/yellow]"
                    else:
                        severity_tag = "[green]"
                        severity_close = "[/green]"
                    console.print(f"  {i}. {severity_tag}[{severity}]{severity_close} {insight.get('description', '')[:80]}...")
                console.print()
            
            # Signals
            signals = first_result.get("signals", [])
            if signals:
                console.print(f"[bold blue]🔗 Signals ({len(signals)}):[/bold blue]")
                for i, signal in enumerate(signals[:3], 1):
                    priority = signal.get('priority', 'medium')
                    # Handle both numeric and string priorities
                    if isinstance(priority, (int, float)):
                        priority_num = priority
                    elif isinstance(priority, str):
                        priority_map = {'high': 8, 'medium': 5, 'low': 2}
                        priority_num = priority_map.get(priority.lower(), 5)
                    else:
                        priority_num = 5
                    
                    if priority_num >= 8:
                        priority_tag = "[red]"
                        priority_close = "[/red]"
                    elif priority_num >= 5:
                        priority_tag = "[yellow]"
                        priority_close = "[/yellow]"
                    else:
                        priority_tag = "[green]"
                        priority_close = "[/green]"
                    console.print(f"  {i}. {priority_tag}Priority {priority}{priority_close} - {signal.get('description', '')[:80]}...")
                console.print()
            
            # Leads
            leads = first_result.get("leads", [])
            if leads:
                console.print(f"[bold yellow]💡 Leads ({len(leads)}):[/bold yellow]")
                for i, lead in enumerate(leads[:3], 1):
                    console.print(f"  {i}. [cyan]{lead.get('persona', 'Unknown')}[/cyan] - {lead.get('recommendation', '')[:80]}...")
                    console.print(f"     Reason: {lead.get('reason', '')[:70]}...")
                console.print()
            
            # Actions
            actions = first_result.get("actions", [])
            if actions:
                console.print(f"[bold red]⚡ Actions ({len(actions)}):[/bold red]")
                for i, action_group in enumerate(actions[:2], 1):
                    action_items = action_group.get("actions", [])
                    console.print(f"  {i}. [cyan]{action_group.get('persona', 'Unknown')}[/cyan] - {len(action_items)} action(s)")
                    for action in action_items[:2]:
                        console.print(f"     - [green]{action.get('type', 'unknown')}[/green]: {action.get('payload', '')[:60]}...")
                console.print()
    
    console.print("\n[bold green]✅ Analysis completed![/bold green]\n")

