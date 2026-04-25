"""Command-line interface for archigen"""

import typer
from pathlib import Path
from typing import Optional
from rich import print as rprint
from rich.table import Table
from rich.console import Console

from .parser import scan_directory
from .graph import DependencyGraph

app = typer.Typer(help="Generate architecture diagrams from Python code")
console = Console()

@app.command()
def scan(
    path: str = typer.Argument(".", help="Directory to scan"),
    output: Optional[str] = typer.Option(None, "--output", "-o", help="Output file (default: dependencies.md)"),
    format: str = typer.Option("mermaid", "--format", "-f", help="Output format: mermaid or json"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Show detailed output")
):
    """
    Scan Python files and generate dependency diagram
    """
    # Set default output filename if not provided
    if output is None:
        output = "dependencies.md" if format == "mermaid" else "dependencies.json"
    
    # Validate format
    if format not in ["mermaid", "json"]:
        rprint("[red]Error: Format must be 'mermaid' or 'json'[/red]")
        raise typer.Exit(1)
    
    # Scan directory
    scan_path = Path(path)
    if not scan_path.exists():
        rprint(f"[red]Error: Path '{path}' does not exist[/red]")
        raise typer.Exit(1)
    
    rprint(f"[bold green]🔍 Scanning: {scan_path.absolute()}[/bold green]")
    
    # Build dependency graph
    graph = DependencyGraph()
    results, graph = scan_directory(scan_path, graph)
    
    # Display statistics
    stats = graph.summary()
    
    # Create nice table for stats
    table = Table(title="📊 Dependency Statistics")
    table.add_column("Metric", style="cyan")
    table.add_column("Value", style="green")
    
    table.add_row("📄 Python Files", str(stats['total_files']))
    table.add_row("📦 External Modules", str(stats['total_modules']))
    table.add_row("🔗 Dependencies", str(stats['total_dependencies']))
    
    console.print(table)
    
    if verbose:
        rprint("\n[bold]📁 Files with imports:[/bold]")
        for file, imports in results.items():
            if imports:
                rprint(f"  [cyan]{file}[/cyan]")
                for imp in imports:
                    rprint(f"    └── imports: [yellow]{imp}[/yellow]")
    
    # Generate output based on format
    output_path = Path(output)
    
    if format == "mermaid":
        # Save as markdown with mermaid diagram
        with open(output_path, "w", encoding="utf-8") as f:
            f.write("# Dependency Graph\n\n")
            f.write(graph.to_mermaid())
            f.write(f"\n\n## Statistics\n\n```\n{stats}\n```\n")
        rprint(f"[green]✅ Diagram saved to {output_path}[/green]")
    
    elif format == "json":
        # Save as JSON
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(graph.to_json())
        rprint(f"[green]✅ JSON data saved to {output_path}[/green]")
    
    # Show next steps
    if format == "mermaid":
        rprint("\n[bold]💡 Next steps:[/bold]")
        rprint("  1. Open the .md file in VS Code")
        rprint("  2. Install 'Markdown Preview Mermaid Support' extension")
        rprint("  3. Right-click → Open Preview")
        rprint(f"  4. Or paste the mermaid code into [link]https://mermaid.live[/link]")

@app.command()
def check(
    path: str = typer.Argument(".", help="Directory to scan"),
    config: Optional[str] = typer.Option(None, "--config", "-c", help="Config file for custom rules"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Show detailed violations")
):
    """
    Check for architecture rule violations
    """
    from .rules import RulesEngine
    
    scan_path = Path(path)
    if not scan_path.exists():
        rprint(f"[red]Error: Path '{path}' does not exist[/red]")
        raise typer.Exit(1)
    
    rprint(f"[bold green]🔍 Checking architecture rules in: {scan_path.absolute()}[/bold green]")
    
    # Scan dependencies
    graph = DependencyGraph()
    results, graph = scan_directory(scan_path, graph)
    
    # Setup rules engine
    engine = RulesEngine()
    
    # Try to load config file
    config_loaded = False
    if config and Path(config).exists():
        engine.load_from_yaml(config)
        config_loaded = True
    else:
        # Try to find .archigen.yml in current or target directory
        for config_path in [Path(".archigen.yml"), scan_path / ".archigen.yml"]:
            if config_path.exists():
                engine.load_from_yaml(str(config_path))
                config_loaded = True
                break
    
    if not config_loaded:
        engine.load_default_config()
        rprint("[dim]Using default layer configuration[/dim]")
    
    # Check for violations
    violations = engine.scan_all_dependencies(results)
    
    if not violations:
        rprint("[bold green]✅ No architecture violations found![/bold green]")
        return
    
    # Display violations
    rprint(f"[bold red]❌ Found {len(violations)} architecture violations:[/bold red]\n")
    
    # Count by level
    errors = [v for v in violations if v['level'] == 'error']
    warnings = [v for v in violations if v['level'] == 'warning']
    
    if errors:
        rprint(f"[bold red]🚨 Errors ({len(errors)}):[/bold red]")
        for v in errors:
            rprint(f"  [red]✗ {v['source']}[/red]")
            rprint(f"    └── {v['source_layer']} → {v['target_layer']}: imports [yellow]{v['target']}[/yellow]")
    
    if warnings:
        rprint(f"\n[bold yellow]⚠️  Warnings ({len(warnings)}):[/bold yellow]")
        for v in warnings:
            rprint(f"  [yellow]! {v['source']}[/yellow]")
            rprint(f"    └── {v['source_layer']} → {v['target_layer']}: imports [yellow]{v['target']}[/yellow]")
    
    # Summary
    rprint(f"\n[bold]Summary:[/bold] {len(errors)} errors, {len(warnings)} warnings")
    
    # Exit with error code if violations found
    if errors:
        raise typer.Exit(1)

@app.command()
def layers(
    path: str = typer.Argument(".", help="Directory to scan"),
    config: Optional[str] = typer.Option(None, "--config", "-c", help="Config file for custom rules")
):
    """
    Show which layer each file belongs to
    """
    from .rules import RulesEngine
    
    scan_path = Path(path)
    if not scan_path.exists():
        rprint(f"[red]Error: Path '{path}' does not exist[/red]")
        raise typer.Exit(1)
    
    engine = RulesEngine()
    
    # Try to load config file
    config_loaded = False
    if config and Path(config).exists():
        engine.load_from_yaml(config)
        config_loaded = True
    else:
        # Try to find .archigen.yml in current or target directory
        for config_path in [Path(".archigen.yml"), scan_path / ".archigen.yml"]:
            if config_path.exists():
                engine.load_from_yaml(str(config_path))
                config_loaded = True
                break
    
    if not config_loaded:
        engine.load_default_config()
        rprint("[dim]Using default layer configuration[/dim]")
    
    rprint("[bold cyan]📂 Layer classification:[/bold cyan]\n")
    
    # Find all Python files
    py_files = list(scan_path.rglob("*.py"))
    
    # Filter out venv and cache
    py_files = [f for f in py_files if "venv" not in str(f) and "__pycache__" not in str(f)]
    
    layer_counts = {}
    
    for py_file in py_files:
        rel_path = str(py_file.relative_to(scan_path))
        layer = engine.get_layer_for_file(rel_path)
        
        if layer is None:
            layer = "unclassified"
        
        if layer not in layer_counts:
            layer_counts[layer] = 0
        layer_counts[layer] += 1
        
        if layer == "unclassified":
            color = "dim"
        elif layer in ["cli", "presentation"]:
            color = "cyan"
        elif layer in ["core", "domain", "application"]:
            color = "green"
        elif layer in ["utils", "infrastructure"]:
            color = "yellow"
        else:
            color = "white"
        
        rprint(f"  [{color}]{layer:15}[/{color}] {rel_path}")
    
    rprint(f"\n[bold]Summary:[/bold]")
    for layer, count in sorted(layer_counts.items()):
        rprint(f"  {layer}: {count} files")

@app.command()
def info():
    """Show information about archigen"""
    rprint("[bold cyan]🏗️  archigen[/bold cyan] - Auto architecture diagrams from Python code")
    rprint("\n[bold]Features:[/bold]")
    rprint("  • Automatically detects imports and dependencies")
    rprint("  • Generates Mermaid diagrams")
    rprint("  • Shows dependency statistics")
    rprint("  • Export to JSON for custom processing")
    rprint("  • Architecture layer detection")
    rprint("  • Rule violation checking")
    rprint("\n[bold]Usage:[/bold]")
    rprint("  archigen scan .                    # Scan current directory")
    rprint("  archigen scan ./src --output dia.md  # Scan specific folder")
    rprint("  archigen scan . --format json      # Export as JSON")
    rprint("  archigen scan . --verbose          # Show detailed imports")
    rprint("  archigen layers                    # Show layer classification")
    rprint("  archigen check                     # Check for violations")
    rprint("  archigen check --config custom.yml # Use custom rules")

@app.command()
def version():
    """Show version information"""
    rprint("archigen version [bold green]0.1.0[/bold green]")

if __name__ == "__main__":
    app()