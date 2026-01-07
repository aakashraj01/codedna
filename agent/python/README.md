# 🧬 CodeDNA Agent

Lightweight Python agent for integrating CodeDNA with your backend.

## Installation

```bash
pip install codedna-agent
```

Or install from source:

```bash
cd agent/python
pip install -e .
```

## Quick Start

### 1. Initialize Project

```bash
codedna init --name "My Backend" --url "http://localhost:8000"
```

This will:
- Auto-detect your stack (Python/Node/Go/Java)
- Create project in CodeDNA
- Save project ID to `.env.codedna`

### 2. Start Monitoring

```bash
codedna start
```

This will:
- Collect performance metrics every 60 seconds
- Send metrics to CodeDNA backend
- Wait for optimization recommendations

### 3. Check Status

```bash
codedna status
```

## Commands

### `codedna detect`
Auto-detect your backend stack

### `codedna init`
Initialize a new CodeDNA project

Options:
- `--name` - Project name
- `--url` - Service URL
- `--api-key` - CodeDNA API key (optional)
- `--backend` - CodeDNA backend URL (default: http://localhost:8000)

### `codedna start`
Start continuous monitoring

Options:
- `--interval` - Collection interval in seconds (default: 60)

### `codedna status`
Get current optimization status

## What Gets Detected

The agent automatically detects:

- **Language**: Python, Node.js, Go, Java
- **Framework**: FastAPI, Flask, Django, Express, Fastify, Gin, Fiber, Spring Boot
- **Database**: PostgreSQL, MySQL, MongoDB
- **Cache**: Redis

## Metrics Collected

- CPU usage
- Memory usage
- Disk usage
- Process count
- Network I/O

## Environment Variables

Create `.env.codedna`:

```env
CODEDNA_PROJECT_ID=your-project-uuid
CODEDNA_API_KEY=your-api-key
CODEDNA_BACKEND_URL=http://localhost:8000
```

## Python API

```python
from codedna_agent import CodeDNAAgent

# Initialize agent
agent = CodeDNAAgent(
    api_key="your-key",
    backend_url="http://localhost:8000",
    project_id="your-project-id"
)

# Detect stack
stack = agent.detect_stack()
print(f"Detected: {stack}")

# Collect metrics once
metrics = agent.collect_metrics()
agent.send_metrics(metrics)

# Start continuous monitoring
agent.start_monitoring(interval=60)
```

## Use Cases

### Integrate with Existing Backend

```bash
cd /path/to/your/backend
codedna init --name "Production API" --url "http://api.yourcompany.com"
codedna start
```

### Monitor Multiple Services

```bash
# Service 1
cd /app/api && codedna init --name "API Service" --url "http://localhost:8000"

# Service 2  
cd /app/worker && codedna init --name "Worker Service" --url "http://localhost:8001"

# Start both
codedna start &
```

## Requirements

- Python 3.9+
- Network access to CodeDNA backend
- Read access to project files (for stack detection)

## License

MIT License

---

**Built with ❤️ for easy backend optimization**

