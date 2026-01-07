"""
Initialize database - Create all tables
Run this once to set up the database
"""

import sys
from pathlib import Path

# Add app to path
sys.path.insert(0, str(Path(__file__).parent))

from app.models import Base, engine, Project, Configuration, EvolutionRun
from rich.console import Console

console = Console()


def init_database():
    """Create all database tables"""
    console.print("\n[bold cyan]🗄️  Initializing CodeDNA Database[/bold cyan]\n")
    
    try:
        # Create all tables
        console.print("[yellow]Creating tables...[/yellow]")
        Base.metadata.create_all(bind=engine)
        
        console.print("[green]✅ Tables created successfully![/green]")
        console.print("\n[bold]Tables created:[/bold]")
        console.print("  • projects")
        console.print("  • configurations")
        console.print("  • evolution_runs")
        
        console.print("\n[green]🎉 Database initialization complete![/green]\n")
        
    except Exception as e:
        console.print(f"\n[red]❌ Error initializing database:[/red] {e}\n")
        raise


if __name__ == "__main__":
    init_database()

