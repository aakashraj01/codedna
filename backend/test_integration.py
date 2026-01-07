"""
Integration test script
Tests the complete end-to-end optimization flow
"""

import sys
from pathlib import Path
import httpx
import asyncio
from rich.console import Console
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn
import time

# Add app to path
sys.path.insert(0, str(Path(__file__).parent))

console = Console()

API_BASE = "http://localhost:8000"


async def test_health_check():
    """Test health check endpoint"""
    console.print("\n[bold cyan]Testing Health Check...[/bold cyan]")
    
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{API_BASE}/health")
        
        if response.status_code == 200:
            console.print("[green]✅ Health check passed[/green]")
            return True
        else:
            console.print(f"[red]❌ Health check failed: {response.status_code}[/red]")
            return False


async def test_create_project():
    """Test project creation"""
    console.print("\n[bold cyan]Creating Test Project...[/bold cyan]")
    
    project_data = {
        "name": "Test E-Commerce Optimization",
        "description": "Integration test project",
        "target_service_name": "ecommerce-api",
        "target_service_url": "http://localhost:8001",
        "optimization_config": {
            "fitness_weights": {
                "latency": 0.4,
                "cost": 0.3,
                "reliability": 0.3
            }
        }
    }
    
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{API_BASE}/api/v1/projects",
            json=project_data
        )
        
        if response.status_code == 201:
            project = response.json()
            console.print(f"[green]✅ Project created: {project['id']}[/green]")
            console.print(f"   Name: {project['name']}")
            console.print(f"   Status: {project['status']}")
            return project['id']
        else:
            console.print(f"[red]❌ Project creation failed: {response.text}[/red]")
            return None


async def test_start_optimization(project_id):
    """Test starting optimization"""
    console.print("\n[bold cyan]Starting Optimization...[/bold cyan]")
    
    optimization_data = {
        "project_id": project_id,
        "population_size": 5,  # Small for quick test
        "max_generations": 10,
        "mutation_rate": 0.15,
        "crossover_rate": 0.7
    }
    
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{API_BASE}/api/v1/optimization/start",
            json=optimization_data
        )
        
        if response.status_code == 202:
            optimization = response.json()
            console.print(f"[green]✅ Optimization started: {optimization['optimization_id']}[/green]")
            console.print(f"   Celery Task ID: {optimization['celery_task_id']}")
            console.print(f"   Status: {optimization['status']}")
            return optimization['optimization_id']
        else:
            console.print(f"[red]❌ Optimization start failed: {response.text}[/red]")
            return None


async def monitor_optimization(optimization_id, max_wait=120):
    """Monitor optimization progress"""
    console.print("\n[bold cyan]Monitoring Optimization Progress...[/bold cyan]")
    
    start_time = time.time()
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console
    ) as progress:
        task = progress.add_task("Running genetic algorithm...", total=None)
        
        while time.time() - start_time < max_wait:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{API_BASE}/api/v1/optimization/{optimization_id}"
                )
                
                if response.status_code == 200:
                    status = response.json()
                    
                    current_gen = status.get('current_generation', 0)
                    max_gen = status.get('max_generations', 10)
                    opt_status = status.get('status')
                    best_fitness = status.get('best_fitness_score')
                    
                    progress.update(
                        task,
                        description=f"Gen {current_gen}/{max_gen} | Fitness: {best_fitness:.4f if best_fitness else 'N/A'} | Status: {opt_status}"
                    )
                    
                    if opt_status == 'completed':
                        console.print(f"\n[green]✅ Optimization completed![/green]")
                        console.print(f"   Best Fitness: {best_fitness:.4f}")
                        console.print(f"   Generations: {current_gen}/{max_gen}")
                        return status
                    
                    elif opt_status == 'failed':
                        error = status.get('error_message', 'Unknown error')
                        console.print(f"\n[red]❌ Optimization failed: {error}[/red]")
                        return status
                    
                    elif opt_status == 'cancelled':
                        console.print(f"\n[yellow]⚠️  Optimization cancelled[/yellow]")
                        return status
            
            await asyncio.sleep(5)  # Check every 5 seconds
        
        console.print(f"\n[yellow]⚠️  Timeout waiting for optimization[/yellow]")
        return None


async def test_get_history(optimization_id):
    """Test getting evolution history"""
    console.print("\n[bold cyan]Getting Evolution History...[/bold cyan]")
    
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{API_BASE}/api/v1/optimization/{optimization_id}/history"
        )
        
        if response.status_code == 200:
            history = response.json()
            generations = history.get('generations', [])
            
            console.print(f"[green]✅ Retrieved {len(generations)} generations[/green]")
            
            # Display history table
            if generations:
                table = Table(title="Evolution History")
                table.add_column("Generation", style="cyan")
                table.add_column("Avg Fitness", style="yellow")
                table.add_column("Max Fitness", style="green")
                table.add_column("Min Fitness", style="red")
                
                for gen in generations[:10]:  # Show first 10
                    table.add_row(
                        str(gen['generation']),
                        f"{gen['avg']:.4f}",
                        f"{gen['max']:.4f}",
                        f"{gen['min']:.4f}"
                    )
                
                console.print(table)
            
            return history
        else:
            console.print(f"[red]❌ Failed to get history: {response.text}[/red]")
            return None


async def main():
    """Run all integration tests"""
    
    console.print("\n[bold magenta]╔═══════════════════════════════════════════╗[/bold magenta]")
    console.print("[bold magenta]║   CodeDNA Integration Test Suite        ║[/bold magenta]")
    console.print("[bold magenta]╚═══════════════════════════════════════════╝[/bold magenta]\n")
    
    # Test 1: Health Check
    if not await test_health_check():
        console.print("\n[red]❌ Backend is not running. Start it with:[/red]")
        console.print("   cd backend && uvicorn app.main:app --reload")
        return
    
    # Test 2: Create Project
    project_id = await test_create_project()
    if not project_id:
        console.print("\n[red]❌ Cannot proceed without project[/red]")
        return
    
    # Test 3: Start Optimization
    optimization_id = await test_start_optimization(project_id)
    if not optimization_id:
        console.print("\n[red]❌ Cannot proceed without optimization[/red]")
        return
    
    # Test 4: Monitor Progress
    result = await monitor_optimization(optimization_id, max_wait=300)  # 5 min timeout
    
    # Test 5: Get History
    if result and result.get('status') == 'completed':
        await test_get_history(optimization_id)
    
    # Summary
    console.print("\n[bold green]═══════════════════════════════════════════[/bold green]")
    console.print("[bold green]   Integration Test Complete!              [/bold green]")
    console.print("[bold green]═══════════════════════════════════════════[/bold green]\n")
    
    console.print("[bold]Next Steps:[/bold]")
    console.print("1. Check the project in database")
    console.print("2. View evolution history via API")
    console.print("3. Deploy the best configuration")
    console.print("4. Build the frontend dashboard! 🎨\n")


if __name__ == "__main__":
    asyncio.run(main())

