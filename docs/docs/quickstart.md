# 🚀 Quick Start Guide

Get CodeDNA up and running in 5 minutes!

## Prerequisites

- Docker & Docker Compose
- Python 3.9+
- Node.js 18+ (for frontend)

## Step 1: Clone & Setup

```bash
cd ~/Documents/codedna
./run_all.sh
```

This will:
- Start all Docker services
- Download Ollama AI model
- Install dependencies
- Initialize database

**Wait 10-15 minutes** for first-time setup.

## Step 2: Start Services

You need **4 terminals**:

### Terminal 1: Backend API

```bash
cd backend
source venv/bin/activate
uvicorn app.main:app --reload
```

### Terminal 2: Celery Worker

```bash
cd backend
source venv/bin/activate
celery -A app.workers.celery_app worker --loglevel=info
```

### Terminal 3: Sample API

```bash
cd sample-apps/ecommerce-api
source venv/bin/activate
uvicorn src.main:app --reload --port 8001
```

### Terminal 4: Frontend

```bash
cd frontend
npm install  # First time only
npm run dev
```

## Step 3: Use the Dashboard

1. Open http://localhost:3000
2. Click "Create New Project"
3. Fill in:
   - Name: "My E-Commerce Backend"
   - Service Name: "ecommerce-api"
   - Service URL: "http://localhost:8001"
4. Click "Create Project"
5. Click "Start New Optimization"
6. Watch evolution in real-time! 🧬

## What You'll See

- Real-time evolution chart updating live
- Fitness scores improving over generations
- Current generation counter
- Live WebSocket connection indicator
- Best configuration when complete
- Before/after comparison

## Quick Test

Want to test the genetic algorithm without the UI?

```bash
cd backend
python test_genetic_algorithm.py
```

You'll see:
```
🧬 CodeDNA Genetic Algorithm Test
==================================

Generation 1/20 | Best Fitness: 0.6234
Generation 2/20 | Best Fitness: 0.6891
...
Generation 20/20 | Best Fitness: 0.9012

🎉 Evolution Complete!
```

## Using the Agent

For integrating with your own backend:

```bash
# Install agent
pip install ./agent/python

# Initialize
codedna init --name "My Backend" --url "http://localhost:8000"

# Start monitoring
codedna start
```

## Troubleshooting

### Services Won't Start

```bash
# Check Docker
docker ps

# Restart services
cd infrastructure/docker
docker-compose restart
```

### Port Already in Use

```bash
# Kill process on port
lsof -ti:8000 | xargs kill -9
```

### Ollama Model Missing

```bash
docker exec -it codedna-ollama ollama pull llama3.2:3b
```

## Next Steps

- [Architecture Overview](architecture/overview.md)
- [How Genetic Algorithms Work](how-it-works/evolution.md)
- [API Reference](api/projects.md)
- [Integration Guide](integration/python-agent.md)

---

**Ready to optimize! 🚀**

