"""
WebSocket endpoints for real-time updates
"""

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from typing import Dict, Set
import structlog
import asyncio
import json

logger = structlog.get_logger()
router = APIRouter()

# Store active WebSocket connections
# Format: {optimization_id: Set[WebSocket]}
active_connections: Dict[str, Set[WebSocket]] = {}


class ConnectionManager:
    """Manage WebSocket connections for optimization updates"""
    
    def __init__(self):
        self.active_connections: Dict[str, Set[WebSocket]] = {}
    
    async def connect(self, websocket: WebSocket, optimization_id: str):
        """Connect a client to an optimization room"""
        await websocket.accept()
        
        if optimization_id not in self.active_connections:
            self.active_connections[optimization_id] = set()
        
        self.active_connections[optimization_id].add(websocket)
        
        logger.info(
            "WebSocket connected",
            optimization_id=optimization_id,
            total_connections=len(self.active_connections[optimization_id])
        )
    
    def disconnect(self, websocket: WebSocket, optimization_id: str):
        """Disconnect a client"""
        if optimization_id in self.active_connections:
            self.active_connections[optimization_id].discard(websocket)
            
            if not self.active_connections[optimization_id]:
                del self.active_connections[optimization_id]
        
        logger.info(
            "WebSocket disconnected",
            optimization_id=optimization_id
        )
    
    async def broadcast(self, optimization_id: str, message: dict):
        """Broadcast message to all clients watching this optimization"""
        if optimization_id not in self.active_connections:
            return
        
        disconnected = set()
        
        for connection in self.active_connections[optimization_id]:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.error("Failed to send message", error=str(e))
                disconnected.add(connection)
        
        # Remove disconnected clients
        for connection in disconnected:
            self.active_connections[optimization_id].discard(connection)


# Global connection manager
manager = ConnectionManager()


@router.websocket("/ws/optimization/{optimization_id}")
async def optimization_websocket(websocket: WebSocket, optimization_id: str):
    """
    WebSocket endpoint for real-time optimization updates
    
    Clients connect to receive live updates about:
    - Generation progress
    - Fitness scores
    - Status changes
    - Completion notifications
    """
    
    await manager.connect(websocket, optimization_id)
    
    try:
        # Send initial connection confirmation
        await websocket.send_json({
            "type": "connected",
            "optimization_id": optimization_id,
            "message": "Connected to optimization updates"
        })
        
        # Keep connection alive and handle incoming messages
        while True:
            try:
                data = await websocket.receive_text()
                message = json.loads(data)
                
                # Handle different message types
                if message.get("type") == "ping":
                    await websocket.send_json({"type": "pong"})
                
                elif message.get("type") == "subscribe":
                    logger.info(f"Client subscribed to {optimization_id}")
                
            except WebSocketDisconnect:
                break
            except Exception as e:
                logger.error("WebSocket error", error=str(e))
                break
    
    finally:
        manager.disconnect(websocket, optimization_id)


async def send_generation_update(
    optimization_id: str,
    generation: int,
    stats: dict
):
    """
    Send generation complete update to all connected clients
    Called from Celery task
    """
    message = {
        "type": "generation_complete",
        "optimization_id": optimization_id,
        "generation": generation,
        "stats": stats,
        "timestamp": asyncio.get_event_loop().time()
    }
    
    await manager.broadcast(optimization_id, message)


async def send_optimization_complete(
    optimization_id: str,
    result: dict
):
    """
    Send optimization complete notification
    """
    message = {
        "type": "optimization_complete",
        "optimization_id": optimization_id,
        "result": result,
        "timestamp": asyncio.get_event_loop().time()
    }
    
    await manager.broadcast(optimization_id, message)


@router.websocket("/ws/live-metrics/{project_id}")
async def live_metrics_websocket(websocket: WebSocket, project_id: str):
    """
    WebSocket endpoint for REAL-TIME performance metrics
    Streams live data from Prometheus every 5 seconds
    """
    await websocket.accept()
    
    try:
        from app.core.metrics.prometheus_client import PrometheusMetricsCollector
        from app.models import SessionLocal, Project
        
        # Get project details
        db = SessionLocal()
        project = db.query(Project).filter(Project.id == project_id).first()
        db.close()
        
        if not project:
            await websocket.send_json({"error": "Project not found"})
            return
        
        # Create metrics collector
        collector = PrometheusMetricsCollector(
            target_service_url=project.target_service_url,
            job_name=project.target_service_name
        )
        
        logger.info(f"Live metrics stream started for project {project_id}")
        
        # Stream metrics every 5 seconds
        while True:
            try:
                # Collect REAL metrics from Prometheus
                metrics = collector.collect_metrics(duration=60)  # Last 1 minute
                
                # Calculate estimated cost (simple formula)
                cpu_cost = metrics.get("cpu_usage", 0.5) * 0.05  # $0.05/hour per CPU
                memory_cost = metrics.get("memory_usage", 0.6) * 0.02  # $0.02/hour per GB
                daily_cost = (cpu_cost + memory_cost) * 24
                
                # Send live data
                await websocket.send_json({
                    "type": "live_metrics",
                    "timestamp": asyncio.get_event_loop().time(),
                    "metrics": {
                        "latency_p95": metrics.get("latency_p95", 0),
                        "latency_p50": metrics.get("latency_p50", 0),
                        "throughput": metrics.get("requests_per_second", 0),
                        "error_rate": metrics.get("error_rate", 0) * 100,  # Convert to percentage
                        "cpu_usage": metrics.get("cpu_usage", 0) * 100,
                        "memory_usage": metrics.get("memory_usage", 0) * 100,
                        "daily_cost": round(daily_cost, 2)
                    }
                })
                
                # Wait 5 seconds before next update
                await asyncio.sleep(5)
                
            except Exception as e:
                logger.error(f"Error collecting metrics: {e}")
                await asyncio.sleep(5)
                
    except WebSocketDisconnect:
        logger.info(f"Live metrics stream disconnected for project {project_id}")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
    finally:
        try:
            await websocket.close()
        except:
            pass

