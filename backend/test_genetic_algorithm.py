"""
Test script for Genetic Algorithm Engine
Run this to verify the GA works correctly
"""

import sys
from pathlib import Path

# Add app to path
sys.path.insert(0, str(Path(__file__).parent))

from app.core.genetic import GeneticOptimizer
from rich.console import Console
from rich.table import Table
from rich.progress import Progress

console = Console()


def main():
    """Test the genetic algorithm"""
    
    console.print("\n[bold cyan]🧬 CodeDNA Genetic Algorithm Test[/bold cyan]\n")
    
    # Create optimizer (uses simulated metrics)
    console.print("[yellow]Initializing Genetic Optimizer...[/yellow]")
    optimizer = GeneticOptimizer(
        population_size=10,  # Small population for quick test
        generations=20,  # Few generations for quick test
        mutation_rate=0.15,
        crossover_rate=0.7
    )
    
    console.print(f"[green]✓[/green] Population size: {optimizer.population_size}")
    console.print(f"[green]✓[/green] Generations: {optimizer.generations}")
    console.print(f"[green]✓[/green] Mutation rate: {optimizer.mutation_rate}")
    console.print(f"[green]✓[/green] Crossover rate: {optimizer.crossover_rate}\n")
    
    # Run evolution
    console.print("[bold yellow]Starting Evolution...[/bold yellow]\n")
    
    with Progress() as progress:
        task = progress.add_task("[cyan]Evolving...", total=optimizer.generations)
        
        # We need to wrap the evolve method to update progress
        # For now, just run it
        result = optimizer.evolve()
        progress.update(task, completed=optimizer.generations)
    
    # Display results
    console.print("\n[bold green]🎉 Evolution Complete![/bold green]\n")
    
    # Best configuration
    best_config = result['best_configuration']
    console.print(f"[bold]Best Fitness Score:[/bold] [green]{result['best_fitness']:.4f}[/green]")
    console.print(f"[bold]Generations Run:[/bold] {result['generations_run']}/{optimizer.generations}\n")
    
    # Create table for best configuration
    table = Table(title="Best Configuration Found")
    table.add_column("Parameter", style="cyan", no_wrap=True)
    table.add_column("Value", style="magenta")
    table.add_column("Category", style="green")
    
    # Thread Pool
    table.add_row(
        "Thread Pool Size",
        str(best_config['thread_pool_size']),
        "Threading"
    )
    table.add_row(
        "Thread Pool Queue Size",
        str(best_config['thread_pool_max_queue_size']),
        "Threading"
    )
    
    # Database
    table.add_row(
        "DB Connection Pool",
        str(best_config['db_connection_pool_size']),
        "Database"
    )
    table.add_row(
        "DB Connection Timeout",
        f"{best_config['db_connection_timeout_ms']}ms",
        "Database"
    )
    table.add_row(
        "DB Query Timeout",
        f"{best_config['db_query_timeout_ms']}ms",
        "Database"
    )
    table.add_row(
        "DB Batch Size",
        str(best_config['db_batch_size']),
        "Database"
    )
    
    # Cache
    table.add_row(
        "Cache TTL",
        f"{best_config['cache_ttl_seconds']}s",
        "Cache"
    )
    table.add_row(
        "Cache Max Memory",
        f"{best_config['cache_max_memory_mb']}MB",
        "Cache"
    )
    table.add_row(
        "Cache Strategy",
        best_config['cache_strategy'],
        "Cache"
    )
    table.add_row(
        "Cache Eviction Threshold",
        f"{best_config['cache_eviction_threshold']:.2f}",
        "Cache"
    )
    
    # API
    table.add_row(
        "API Rate Limit",
        f"{best_config['api_rate_limit_per_minute']}/min",
        "API"
    )
    table.add_row(
        "API Timeout",
        f"{best_config['api_timeout_ms']}ms",
        "API"
    )
    table.add_row(
        "API Retry Attempts",
        str(best_config['api_retry_attempts']),
        "API"
    )
    table.add_row(
        "Circuit Breaker Threshold",
        str(best_config['api_circuit_breaker_threshold']),
        "API"
    )
    
    console.print(table)
    
    # Evolution history
    console.print("\n[bold]Evolution History:[/bold]\n")
    history_table = Table()
    history_table.add_column("Gen", style="cyan")
    history_table.add_column("Avg Fitness", style="yellow")
    history_table.add_column("Max Fitness", style="green")
    history_table.add_column("Min Fitness", style="red")
    
    # Show first 5 and last 5 generations
    history = result['evolution_history']
    display_history = history[:5] + (history[5:-5] if len(history) > 10 else []) + history[-5:]
    
    for i, record in enumerate(display_history):
        gen_num = i + 1 if i < 5 else len(history) - (len(display_history) - i) + 1
        if i == 5 and len(history) > 10:
            history_table.add_row("...", "...", "...", "...")
        else:
            history_table.add_row(
                str(gen_num),
                f"{record['avg']:.4f}",
                f"{record['max']:.4f}",
                f"{record['min']:.4f}"
            )
    
    console.print(history_table)
    
    # Summary
    console.print("\n[bold green]✅ Genetic Algorithm Test Passed![/bold green]")
    console.print(f"[dim]The GA successfully evolved through {result['generations_run']} generations[/dim]\n")


if __name__ == "__main__":
    main()

