# 🏗️ Architecture Overview

CodeDNA is built as a distributed, microservices-based platform optimized for scalability and performance.

## System Architecture

```
┌───────────────────────────────────────────────────────────────┐
│                     CodeDNA Platform                           │
└───────────────────────────────────────────────────────────────┘

┌─────────────┐                    ┌─────────────┐
│   Browser   │◀──── WebSocket ───▶│   FastAPI   │
│  (Next.js)  │◀──── REST API ─────│   Backend   │
└─────────────┘                    └──────┬──────┘
                                          │
                    ┌─────────────────────┼─────────────────┐
                    │                     │                 │
            ┌───────▼────────┐    ┌──────▼──────┐   ┌─────▼─────┐
            │   Genetic      │    │   Celery    │   │  Ollama   │
            │   Algorithm    │    │   Workers   │   │   LLM     │
            │    Engine      │    │             │   │           │
            └────────────────┘    └──────┬──────┘   └───────────┘
                    │                     │
                    └──────────┬──────────┘
                               │
                    ┌──────────┴──────────────┐
                    │                         │
            ┌───────▼────────┐        ┌──────▼──────┐
            │  PostgreSQL    │        │    Redis    │
            │ + TimescaleDB  │        │  (Cache +   │
            │                │        │   Broker)   │
            └────────────────┘        └─────────────┘
                    │
            ┌───────▼────────┐
            │  Prometheus    │
            │  + Grafana     │
            └────────────────┘
```

## Components

### Frontend (Next.js 14)

**Purpose:** User interface for managing optimizations

**Technologies:**
- Next.js 14 with App Router
- TypeScript for type safety
- Tailwind CSS for CRED-style UI
- Recharts for evolution visualization
- WebSocket for real-time updates
- TanStack Query for server state

**Features:**
- Project management (CRUD)
- Optimization controls (start/stop/deploy)
- Real-time evolution charts
- Configuration comparison
- Deployment controls

### Backend (FastAPI)

**Purpose:** REST API and coordination layer

**Technologies:**
- FastAPI for high-performance async API
- SQLAlchemy ORM for database
- Pydantic for validation
- Prometheus client for metrics
- WebSocket for real-time updates

**Endpoints:**
- `/api/v1/projects` - Project management
- `/api/v1/optimization` - Optimization control
- `/api/v1/metrics` - Performance metrics
- `/api/v1/ai` - AI-powered suggestions
- `/ws/optimization/{id}` - Real-time updates

### Genetic Algorithm Engine

**Purpose:** Core optimization logic

**Technologies:**
- DEAP library for GA foundation
- NumPy/SciPy for numerical computation
- Custom operators for backend configs

**Features:**
- Population initialization (random configs)
- Fitness evaluation (multi-objective)
- Tournament selection with elitism
- Config-aware crossover
- Safe mutation (±30% bounds)
- Convergence detection

### Celery Workers

**Purpose:** Background task processing

**Technologies:**
- Celery for distributed task queue
- Redis as message broker
- Background optimization execution

**Tasks:**
- `run_optimization` - Execute genetic algorithm
- `deploy_configuration` - Deploy configs to containers
- Periodic metric collection

### Database (PostgreSQL + TimescaleDB)

**Purpose:** Data persistence and time-series storage

**Tables:**
- `projects` - Optimization projects
- `configurations` - Backend configurations (chromosomes)
- `evolution_runs` - GA optimization sessions

**Features:**
- Full ACID compliance
- Time-series for metrics history
- Relationships and cascading deletes

### Cache & Queue (Redis)

**Purpose:** Caching and message brokering

**Uses:**
- Celery message broker
- Celery result backend
- Hot data caching
- Real-time pub/sub

### Monitoring (Prometheus + Grafana)

**Purpose:** Metrics collection and visualization

**Features:**
- Scrape metrics from all services
- Store time-series data
- Grafana dashboards for visualization
- Alert rules (future)

### AI (Ollama)

**Purpose:** LLM-powered optimization suggestions

**Model:** Llama 3.2 (3B parameters)

**Features:**
- SQL query optimization
- Configuration suggestions
- Root cause analysis
- Natural language explanations

## Data Flow

### Optimization Flow:

```
1. User clicks "Start Optimization" (Frontend)
   ↓
2. POST /api/v1/optimization/start (Backend API)
   ↓
3. Create EvolutionRun in database
   ↓
4. Queue run_optimization task (Celery)
   ↓
5. Celery worker picks up task
   ↓
6. Genetic Algorithm runs:
   - Generate population
   - For each generation:
     - Deploy configs to Docker
     - Collect metrics from Prometheus
     - Calculate fitness
     - Select/Crossover/Mutate
     - Update database
     - Send WebSocket update to frontend
   ↓
7. Best configuration saved to database
   ↓
8. Frontend shows results with chart
   ↓
9. User clicks "Deploy"
   ↓
10. Configuration applied to production
```

## Security

### Current (Development):
- No authentication (local only)
- Open CORS (for dev)

### Production (Future):
- JWT authentication
- API key management
- Role-based access control (RBAC)
- Rate limiting per user
- Encrypted secrets

## Scalability

### Current Capacity:
- Single backend instance
- 1-4 Celery workers
- Handles ~10 concurrent optimizations

### Future Scaling:
- Horizontal scaling (multiple backend instances)
- Celery autoscaling (10-100 workers)
- Database read replicas
- Redis cluster
- Multi-region deployment

## Technology Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| Frontend | Next.js 14 | UI framework |
| Frontend | TypeScript | Type safety |
| Frontend | Tailwind CSS | Styling |
| Backend | FastAPI | REST API |
| Backend | SQLAlchemy | ORM |
| Backend | Celery | Background tasks |
| Algorithm | DEAP | Genetic algorithms |
| Database | PostgreSQL | Data storage |
| Database | TimescaleDB | Time-series |
| Cache | Redis | Caching & queue |
| Monitoring | Prometheus | Metrics |
| Monitoring | Grafana | Dashboards |
| AI | Ollama | Local LLM |
| Container | Docker | Deployment |

## Design Principles

1. **Safety First** - Never make destructive changes
2. **Gradual Rollout** - Canary deployments (5% → 100%)
3. **Auto-Rollback** - Revert if metrics degrade
4. **Real-time Feedback** - WebSocket updates
5. **Multi-Objective** - Balance latency, cost, reliability
6. **Explainable** - AI provides natural language explanations

---

**Next:** [Quick Start Guide](../quickstart.md)

