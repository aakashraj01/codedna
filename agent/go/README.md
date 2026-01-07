# 🧬 CodeDNA Agent (Go)

High-performance agent written in Go for CodeDNA platform.

## Why Go Agent?

- ⚡ **Fast** - Minimal resource footprint
- 📦 **Single Binary** - No dependencies to install
- 🌐 **Cross-platform** - Works on Linux, macOS, Windows
- 🚀 **Production-ready** - Lightweight and efficient

## Installation

### Download Binary (Coming Soon)

```bash
# Linux
curl -L https://github.com/yourusername/codedna/releases/download/v0.1.0/codedna-agent-linux -o codedna-agent
chmod +x codedna-agent

# macOS
curl -L https://github.com/yourusername/codedna/releases/download/v0.1.0/codedna-agent-darwin -o codedna-agent
chmod +x codedna-agent

# Move to PATH
sudo mv codedna-agent /usr/local/bin/
```

### Build from Source

```bash
cd agent/go
go build -o codedna-agent
./codedna-agent
```

## Usage

### Detect Stack

```bash
codedna-agent detect
```

### Start Monitoring

```bash
# Set environment variables
export CODEDNA_PROJECT_ID=your-project-uuid
export CODEDNA_BACKEND_URL=http://localhost:8000

# Start monitoring
codedna-agent start --interval 60
```

## Environment Variables

```bash
CODEDNA_API_KEY        # Optional: API key for authentication
CODEDNA_BACKEND_URL    # CodeDNA backend URL (default: http://localhost:8000)
CODEDNA_PROJECT_ID     # Project UUID
```

## Building for All Platforms

```bash
# Linux
GOOS=linux GOARCH=amd64 go build -o codedna-agent-linux

# macOS (Intel)
GOOS=darwin GOARCH=amd64 go build -o codedna-agent-darwin-amd64

# macOS (Apple Silicon)
GOOS=darwin GOARCH=arm64 go build -o codedna-agent-darwin-arm64

# Windows
GOOS=windows GOARCH=amd64 go build -o codedna-agent.exe
```

## Metrics Collected

- CPU usage percentage
- Memory usage percentage
- Disk usage percentage
- Network I/O (bytes sent/received, packets)

## Performance

- **Memory footprint:** ~10MB
- **CPU overhead:** <0.1%
- **Binary size:** ~8MB

---

**Fast, lightweight, production-ready** ⚡

