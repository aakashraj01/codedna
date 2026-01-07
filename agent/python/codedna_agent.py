"""
CodeDNA Agent - Lightweight Python Agent
Install: pip install codedna-agent
Usage: codedna init && codedna start
"""

import os
import sys
import time
import json
import psutil
import requests
from datetime import datetime
from typing import Dict, Optional
import subprocess


class CodeDNAAgent:
    """
    Lightweight agent for integrating CodeDNA with any backend
    
    Features:
    - Auto-detects backend stack (Python, Node.js, Go, Java)
    - Collects performance metrics
    - Sends metrics to CodeDNA backend
    - Applies optimized configurations
    - Minimal resource footprint
    """
    
    def __init__(
        self, 
        api_key: Optional[str] = None,
        backend_url: str = "http://localhost:8000",
        project_id: Optional[str] = None
    ):
        self.api_key = api_key or os.getenv("CODEDNA_API_KEY")
        self.backend_url = backend_url or os.getenv("CODEDNA_BACKEND_URL", "http://localhost:8000")
        self.project_id = project_id or os.getenv("CODEDNA_PROJECT_ID")
        
        self.stack = None
        self.service_name = None
        
        print("🧬 CodeDNA Agent Initializing...")
    
    def detect_stack(self) -> Dict[str, str]:
        """
        Auto-detect the backend stack
        
        Returns:
            Dict with detected stack information
        """
        print("🔍 Detecting stack...")
        
        stack_info = {
            "language": "unknown",
            "framework": "unknown",
            "database": "unknown",
            "cache": "unknown"
        }
        
        # Detect language and framework
        if os.path.exists("package.json"):
            with open("package.json", "r") as f:
                pkg = json.load(f)
                deps = pkg.get("dependencies", {})
                
                stack_info["language"] = "node.js"
                
                if "express" in deps:
                    stack_info["framework"] = "express"
                elif "fastify" in deps:
                    stack_info["framework"] = "fastify"
                elif "koa" in deps:
                    stack_info["framework"] = "koa"
                elif "next" in deps:
                    stack_info["framework"] = "next.js"
        
        elif os.path.exists("requirements.txt"):
            with open("requirements.txt", "r") as f:
                reqs = f.read().lower()
                
                stack_info["language"] = "python"
                
                if "fastapi" in reqs:
                    stack_info["framework"] = "fastapi"
                elif "flask" in reqs:
                    stack_info["framework"] = "flask"
                elif "django" in reqs:
                    stack_info["framework"] = "django"
        
        elif os.path.exists("go.mod"):
            stack_info["language"] = "go"
            
            with open("go.mod", "r") as f:
                content = f.read()
                if "gin" in content:
                    stack_info["framework"] = "gin"
                elif "fiber" in content:
                    stack_info["framework"] = "fiber"
                elif "echo" in content:
                    stack_info["framework"] = "echo"
        
        elif os.path.exists("pom.xml") or os.path.exists("build.gradle"):
            stack_info["language"] = "java"
            stack_info["framework"] = "spring-boot"  # Assume Spring Boot
        
        # Detect database
        if os.path.exists("docker-compose.yml"):
            with open("docker-compose.yml", "r") as f:
                content = f.read().lower()
                
                if "postgres" in content:
                    stack_info["database"] = "postgresql"
                elif "mysql" in content:
                    stack_info["database"] = "mysql"
                elif "mongodb" in content:
                    stack_info["database"] = "mongodb"
                
                if "redis" in content:
                    stack_info["cache"] = "redis"
        
        self.stack = stack_info
        
        print("✅ Stack detected:")
        for key, value in stack_info.items():
            print(f"   • {key.capitalize()}: {value}")
        
        return stack_info
    
    def collect_metrics(self) -> Dict:
        """
        Collect performance metrics from the system
        
        Returns:
            Dict with collected metrics
        """
        metrics = {
            "timestamp": datetime.utcnow().isoformat(),
            "cpu_usage": psutil.cpu_percent(interval=1),
            "memory_usage": psutil.virtual_memory().percent,
            "disk_usage": psutil.disk_usage('/').percent,
            "process_count": len(psutil.pids()),
        }
        
        # Try to get network stats
        try:
            net_io = psutil.net_io_counters()
            metrics["network"] = {
                "bytes_sent": net_io.bytes_sent,
                "bytes_recv": net_io.bytes_recv,
                "packets_sent": net_io.packets_sent,
                "packets_recv": net_io.packets_recv
            }
        except:
            pass
        
        return metrics
    
    def send_metrics(self, metrics: Dict) -> bool:
        """
        Send metrics to CodeDNA backend
        
        Returns:
            True if successful
        """
        try:
            headers = {}
            if self.api_key:
                headers["Authorization"] = f"Bearer {self.api_key}"
            
            response = requests.post(
                f"{self.backend_url}/api/v1/metrics",
                json=metrics,
                headers=headers,
                timeout=10
            )
            
            return response.status_code in [200, 201, 202]
        
        except Exception as e:
            print(f"⚠️  Failed to send metrics: {e}")
            return False
    
    def apply_configuration(self, config: Dict) -> bool:
        """
        Apply an optimized configuration
        
        Args:
            config: Configuration dict from CodeDNA
            
        Returns:
            True if applied successfully
        """
        print("🔧 Applying optimized configuration...")
        
        try:
            # Convert config to environment variables
            env_file = ".env.codedna"
            
            with open(env_file, "w") as f:
                f.write("# Generated by CodeDNA Agent\n")
                f.write(f"# Applied at: {datetime.utcnow().isoformat()}\n\n")
                
                for key, value in config.items():
                    f.write(f"{key}={value}\n")
            
            print(f"✅ Configuration written to {env_file}")
            print("⚠️  Restart your application to apply changes")
            
            return True
        
        except Exception as e:
            print(f"❌ Failed to apply configuration: {e}")
            return False
    
    def start_monitoring(self, interval: int = 60):
        """
        Start continuous monitoring
        
        Args:
            interval: Seconds between metric collections
        """
        print(f"📊 Starting continuous monitoring (interval: {interval}s)")
        print("Press Ctrl+C to stop")
        
        try:
            while True:
                # Collect metrics
                metrics = self.collect_metrics()
                
                # Add agent metadata
                metrics["agent_version"] = "0.1.0"
                metrics["stack"] = self.stack
                metrics["project_id"] = self.project_id
                
                # Send to backend
                success = self.send_metrics(metrics)
                
                if success:
                    print(f"✅ Metrics sent | CPU: {metrics['cpu_usage']:.1f}% | Memory: {metrics['memory_usage']:.1f}%")
                else:
                    print("⚠️  Failed to send metrics")
                
                # Wait
                time.sleep(interval)
        
        except KeyboardInterrupt:
            print("\n🛑 Monitoring stopped")
    
    def get_optimization_status(self) -> Optional[Dict]:
        """
        Get current optimization status for this project
        
        Returns:
            Optimization status dict or None
        """
        if not self.project_id:
            print("❌ No project ID configured")
            return None
        
        try:
            headers = {}
            if self.api_key:
                headers["Authorization"] = f"Bearer {self.api_key}"
            
            response = requests.get(
                f"{self.backend_url}/api/v1/projects/{self.project_id}",
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                print(f"⚠️  Failed to get project status: {response.status_code}")
                return None
        
        except Exception as e:
            print(f"❌ Error getting status: {e}")
            return None
    
    def init_project(self, name: str, service_url: str) -> Optional[str]:
        """
        Initialize a new project in CodeDNA
        
        Returns:
            Project ID if successful
        """
        # Auto-detect stack first
        self.detect_stack()
        
        project_data = {
            "name": name,
            "description": f"Auto-detected {self.stack['framework']} application",
            "target_service_name": name,
            "target_service_url": service_url,
            "optimization_config": {
                "stack": self.stack
            }
        }
        
        try:
            headers = {}
            if self.api_key:
                headers["Authorization"] = f"Bearer {self.api_key}"
            
            response = requests.post(
                f"{self.backend_url}/api/v1/projects",
                json=project_data,
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 201:
                project = response.json()
                self.project_id = project["id"]
                
                # Save to .env
                with open(".env.codedna", "w") as f:
                    f.write(f"CODEDNA_PROJECT_ID={self.project_id}\n")
                
                print(f"✅ Project created: {project['id']}")
                print(f"   Saved to .env.codedna")
                
                return project["id"]
            else:
                print(f"❌ Failed to create project: {response.status_code}")
                return None
        
        except Exception as e:
            print(f"❌ Error creating project: {e}")
            return None


def main():
    """Main CLI entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description="CodeDNA Agent - Lightweight backend optimizer")
    subparsers = parser.add_subparsers(dest="command", help="Commands")
    
    # init command
    init_parser = subparsers.add_parser("init", help="Initialize CodeDNA project")
    init_parser.add_argument("--name", required=True, help="Project name")
    init_parser.add_argument("--url", required=True, help="Service URL")
    init_parser.add_argument("--api-key", help="CodeDNA API key")
    init_parser.add_argument("--backend", default="http://localhost:8000", help="CodeDNA backend URL")
    
    # start command
    start_parser = subparsers.add_parser("start", help="Start monitoring")
    start_parser.add_argument("--interval", type=int, default=60, help="Collection interval (seconds)")
    
    # detect command
    detect_parser = subparsers.add_parser("detect", help="Detect stack")
    
    # status command
    status_parser = subparsers.add_parser("status", help="Get optimization status")
    
    args = parser.parse_args()
    
    if args.command == "init":
        agent = CodeDNAAgent(api_key=args.api_key, backend_url=args.backend)
        agent.init_project(args.name, args.url)
    
    elif args.command == "start":
        # Load project ID from .env
        project_id = None
        if os.path.exists(".env.codedna"):
            with open(".env.codedna", "r") as f:
                for line in f:
                    if line.startswith("CODEDNA_PROJECT_ID="):
                        project_id = line.split("=")[1].strip()
        
        if not project_id:
            print("❌ No project found. Run 'codedna init' first")
            sys.exit(1)
        
        agent = CodeDNAAgent(project_id=project_id)
        agent.detect_stack()
        agent.start_monitoring(interval=args.interval)
    
    elif args.command == "detect":
        agent = CodeDNAAgent()
        agent.detect_stack()
    
    elif args.command == "status":
        project_id = None
        if os.path.exists(".env.codedna"):
            with open(".env.codedna", "r") as f:
                for line in f:
                    if line.startswith("CODEDNA_PROJECT_ID="):
                        project_id = line.split("=")[1].strip()
        
        if not project_id:
            print("❌ No project found")
            sys.exit(1)
        
        agent = CodeDNAAgent(project_id=project_id)
        status = agent.get_optimization_status()
        
        if status:
            print(json.dumps(status, indent=2))
    
    else:
        parser.print_help()


if __name__ == "__main__":
    main()

