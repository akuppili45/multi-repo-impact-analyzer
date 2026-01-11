#!/usr/bin/env python3
"""
Multi-Repository Impact Analyzer - CLI Interface

Command-line tool for analyzing GitHub pull requests.
"""

import os
import sys
import json
import logging
from pathlib import Path
from datetime import datetime
from typing import Optional

import click
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.panel import Panel
from rich.table import Table
from rich import box

from src.workflows.analysis_workflow import create_workflow_from_clients
from src.models.state import AnalysisState


# Initialize rich console for beautiful output
console = Console()

# Configure logging
def setup_logging(verbose: bool = False):
    """Configure logging based on verbosity"""
    level = logging.DEBUG if verbose else logging.INFO
    
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('analysis.log'),
            logging.StreamHandler(sys.stdout) if verbose else logging.NullHandler()
        ]
    )


@click.group()
@click.version_option(version="0.1.0")
def cli():
    """
    Multi-Repository Impact Analyzer
    
    Automated impact analysis for multi-repo systems using LLMs.
    """
    pass


@cli.command()
@click.option(
    '--pr-url',
    required=True,
    help='GitHub PR URL (e.g., https://github.com/owner/repo/pull/123)'
)
@click.option(
    '--output',
    '-o',
    default='output',
    help='Output directory for reports (default: output/)'
)
@click.option(
    '--format',
    '-f',
    type=click.Choice(['console', 'json', 'both']),
    default='both',
    help='Output format (default: both)'
)
@click.option(
    '--verbose',
    '-v',
    is_flag=True,
    help='Enable verbose logging'
)
@click.option(
    '--github-token',
    envvar='GITHUB_TOKEN',
    help='GitHub API token (or set GITHUB_TOKEN env var)'
)
@click.option(
    '--openai-key',
    envvar='OPENAI_API_KEY',
    help='OpenAI API key (or set OPENAI_API_KEY env var)'
)
def analyze(
    pr_url: str,
    output: str,
    format: str,
    verbose: bool,
    github_token: Optional[str],
    openai_key: Optional[str]
):
    """
    Analyze a GitHub pull request for cross-repository impact.
    
    Example:
        python -m src.main analyze --pr-url https://github.com/owner/repo/pull/123
    """
    setup_logging(verbose)
    
    # Check for required API keys
    if not openai_key:
        console.print("[red]❌ Error: OPENAI_API_KEY not set[/red]")
        console.print("Set it via environment variable or --openai-key flag")
        sys.exit(1)
    
    # Welcome message
    console.print()
    console.print(Panel.fit(
        "[bold cyan]Multi-Repository Impact Analyzer[/bold cyan]\n"
        "Powered by GPT-4 and LangGraph",
        border_style="cyan"
    ))
    console.print()
    
    # Display configuration
    console.print(f"🔗 PR URL: [cyan]{pr_url}[/cyan]")
    console.print(f"📁 Output: [cyan]{output}/[/cyan]")
    console.print(f"🔑 GitHub Token: [cyan]{'✓ Set' if github_token else '⚠ Not set (rate limited)'}[/cyan]")
    console.print()
    
    try:
        # Create workflow
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            
            task = progress.add_task("Initializing workflow...", total=None)
            workflow = create_workflow_from_clients(github_token, openai_key)
            progress.update(task, completed=True)
        
        console.print("[green]✓[/green] Workflow initialized")
        console.print()
        
        # Run analysis with progress indicators
        console.print("[bold]Running Analysis:[/bold]")
        console.print()
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            
            # Task 1: Change Analysis
            task1 = progress.add_task("🔍 Analyzing code changes...", total=None)
            
            # Task 2: Dependency Mapping
            task2 = progress.add_task("🔗 Mapping dependencies...", total=None)
            
            # Task 3: Impact Assessment
            task3 = progress.add_task("📊 Assessing impact...", total=None)
            
            # Run the workflow
            final_state = workflow.run(pr_url)
            
            # Update progress
            if "change_analyzer" in final_state.agents_completed:
                progress.update(task1, description="[green]✓[/green] Code changes analyzed")
            
            if "dependency_mapper" in final_state.agents_completed:
                progress.update(task2, description="[green]✓[/green] Dependencies mapped")
            
            if "impact_assessor" in final_state.agents_completed:
                progress.update(task3, description="[green]✓[/green] Impact assessed")
        
        console.print()
        
        # Check if analysis completed
        if not final_state.is_complete():
            console.print("[yellow]⚠ Warning: Analysis incomplete[/yellow]")
            if final_state.errors:
                console.print("\n[red]Errors:[/red]")
                for error in final_state.errors:
                    console.print(f"  • {error}")
            console.print()
        
        # Display results
        if format in ['console', 'both']:
            display_results_console(final_state)
        
        # Save to file
        if format in ['json', 'both']:
            save_results_json(final_state, output)
        
        console.print()
        console.print("[green]✓ Analysis complete![/green]")
        console.print()
        
    except Exception as e:
        console.print(f"\n[red]❌ Error: {e}[/red]")
        if verbose:
            import traceback
            console.print(traceback.format_exc())
        sys.exit(1)


def display_results_console(state: AnalysisState):
    """Display analysis results in console"""
    
    if not state.is_complete():
        return
    
    console.print()
    console.print("=" * 70)
    console.print()
    
    # Header
    risk_color = {
        'low': 'green',
        'medium': 'yellow',
        'high': 'red',
        'critical': 'bold red'
    }
    
    risk = state.impact_assessment.risk_level.value
    color = risk_color.get(risk, 'white')
    
    console.print(Panel.fit(
        f"[bold]IMPACT ANALYSIS REPORT[/bold]\n\n"
        f"[{color}]Risk Level: {risk.upper()}[/{color}]\n"
        f"Impact Score: {state.impact_assessment.impact_score:.1f}/10",
        border_style=color,
        box=box.DOUBLE
    ))
    
    console.print()
    
    # PR Information
    table = Table(title="PR Information", box=box.SIMPLE)
    table.add_column("Field", style="cyan")
    table.add_column("Value")
    
    table.add_row("Repository", f"{state.repo_owner}/{state.repo_name}")
    table.add_row("PR Number", f"#{state.pr_number}")
    table.add_row("Title", state.pr_title)
    table.add_row("Author", state.pr_author)
    
    console.print(table)
    console.print()
    
    # Changed Components
    if state.change_info.changed_components:
        table = Table(title="Changed Components", box=box.SIMPLE)
        table.add_column("Type", style="cyan")
        table.add_column("Name", style="bold")
        table.add_column("Breaking", style="red")
        
        for comp in state.change_info.changed_components[:10]:
            table.add_row(
                comp.type.value,
                comp.name,
                "⚠️ Yes" if comp.is_breaking else "No"
            )
        
        console.print(table)
        console.print()
    
    # Affected Repositories
    if state.dependency_info.reverse_dependencies:
        table = Table(title=f"Affected Repositories ({state.dependency_info.total_affected_repos})", box=box.SIMPLE)
        table.add_column("Repository", style="cyan")
        table.add_column("Type", style="yellow")
        table.add_column("Confidence", justify="right")
        
        for dep in state.dependency_info.reverse_dependencies[:10]:
            table.add_row(
                dep.repo_name,
                dep.dependency_type.value,
                f"{dep.confidence:.0%}"
            )
        
        console.print(table)
        console.print()
    
    # Recommendations
    if state.impact_assessment.recommendations:
        console.print("[bold]💡 Recommendations:[/bold]\n")
        for i, rec in enumerate(state.impact_assessment.recommendations, 1):
            console.print(f"  {i}. {rec}")
        console.print()
    
    # Potential Failure Modes
    if state.impact_assessment.potential_failure_modes:
        console.print("[bold]⚠️  Potential Failure Modes:[/bold]\n")
        for mode in state.impact_assessment.potential_failure_modes:
            console.print(f"  • {mode}")
        console.print()
    
    console.print("=" * 70)


def save_results_json(state: AnalysisState, output_dir: str):
    """Save analysis results to JSON file"""
    
    # Create output directory
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    # Generate filename
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    repo_name = state.repo_name.replace("/", "_") if state.repo_name else "unknown"
    filename = f"analysis_{repo_name}_pr{state.pr_number}_{timestamp}.json"
    filepath = Path(output_dir) / filename
    
    # Convert state to report
    report = state.to_report()
    
    if report:
        # Save as JSON
        with open(filepath, 'w') as f:
            json.dump(report.dict(), f, indent=2, default=str)
        
        console.print(f"[green]✓[/green] Report saved: [cyan]{filepath}[/cyan]")
    else:
        console.print("[yellow]⚠[/yellow] Could not generate report (analysis incomplete)")


@cli.command()
def version():
    """Show version information"""
    console.print("\n[bold cyan]Multi-Repository Impact Analyzer[/bold cyan]")
    console.print("Version: 0.1.0 (POC)")
    console.print("Powered by: GPT-4, LangGraph, Python")
    console.print()


@cli.command()
def check():
    """Check if environment is properly configured"""
    console.print("\n[bold]Environment Check:[/bold]\n")
    
    checks = []
    
    # Check Python version
    py_version = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
    checks.append(("Python Version", py_version, True))
    
    # Check API keys
    github_token = os.getenv("GITHUB_TOKEN")
    openai_key = os.getenv("OPENAI_API_KEY")
    
    checks.append(("GitHub Token", "Set" if github_token else "Not set", bool(github_token)))
    checks.append(("OpenAI API Key", "Set" if openai_key else "Not set", bool(openai_key)))
    
    # Check dependencies
    try:
        import langgraph
        checks.append(("LangGraph", "✓ Installed", True))
    except ImportError:
        checks.append(("LangGraph", "✗ Not installed", False))
    
    try:
        import langchain
        checks.append(("LangChain", "✓ Installed", True))
    except ImportError:
        checks.append(("LangChain", "✗ Not installed", False))
    
    try:
        import openai
        checks.append(("OpenAI SDK", "✓ Installed", True))
    except ImportError:
        checks.append(("OpenAI SDK", "✗ Not installed", False))
    
    try:
        import github
        checks.append(("PyGithub", "✓ Installed", True))
    except ImportError:
        checks.append(("PyGithub", "✗ Not installed", False))
    
    # Display results
    for name, value, success in checks:
        color = "green" if success else "red"
        symbol = "✓" if success else "✗"
        console.print(f"  [{color}]{symbol}[/{color}] {name}: {value}")
    
    console.print()
    
    # Overall status
    all_good = all(check[2] for check in checks)
    if all_good:
        console.print("[green]✓ Environment is properly configured![/green]\n")
    else:
        console.print("[yellow]⚠ Some components are missing. Run: pip install -r requirements.txt[/yellow]\n")


if __name__ == "__main__":
    cli()

