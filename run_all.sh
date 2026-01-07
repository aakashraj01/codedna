#!/bin/bash

# CodeDNA - Complete Startup Script
# Starts ALL services and sets up everything

set -e

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
RED='\033[0;31m'
MAGENTA='\033[0;35m'
NC='\033[0m' # No Color

echo -e "${MAGENTA}"
echo "╔═══════════════════════════════════════════════════╗"
echo "║                                                   ║"
echo "║          🧬 CodeDNA Complete Setup 🧬            ║"
echo "║                                                   ║"
echo "╚═══════════════════════════════════════════════════╝"
echo -e "${NC}"

# Check Docker
if ! docker info > /dev/null 2>&1; then
    echo -e "${RED}❌ Docker is not running${NC}"
    exit 1
fi
echo -e "${GREEN}✅ Docker is running${NC}"

# Start infrastructure
echo -e "\n${YELLOW}📦 Starting infrastructure services...${NC}"
cd infrastructure/docker
docker-compose up -d postgres redis prometheus grafana ollama
cd ../..

# Wait for services
echo -e "${YELLOW}⏳ Waiting for services to be healthy...${NC}"
sleep 15

# Check Ollama model
echo -e "\n${YELLOW}🤖 Checking Ollama model...${NC}"
if docker exec codedna-ollama ollama list 2>/dev/null | grep -q "llama3.2:3b"; then
    echo -e "${GREEN}✅ Ollama model ready${NC}"
else
    echo -e "${YELLOW}⚠️  Downloading Ollama model (this takes a few minutes)...${NC}"
    docker exec codedna-ollama ollama pull llama3.2:3b
fi

# Setup backend
echo -e "\n${YELLOW}🔧 Setting up backend...${NC}"
cd backend

if [ ! -d "venv" ]; then
    echo -e "${YELLOW}Creating virtual environment...${NC}"
    python3 -m venv venv
fi

source venv/bin/activate
pip install -q -r requirements.txt

# Initialize database
echo -e "${YELLOW}🗄️  Initializing database...${NC}"
python init_db.py

cd ..

# Setup e-commerce API
echo -e "\n${YELLOW}🛍️  Setting up e-commerce API...${NC}"
cd sample-apps/ecommerce-api

if [ ! -d "venv" ]; then
    python3 -m venv venv
fi

source venv/bin/activate
pip install -q -r requirements.txt

cd ../..

# Setup frontend (if exists)
if [ -d "frontend/package.json" ]; then
    echo -e "\n${YELLOW}🎨 Setting up frontend...${NC}"
    cd frontend
    npm install
    cd ..
fi

# All done!
echo -e "\n${MAGENTA}"
echo "╔═══════════════════════════════════════════════════╗"
echo "║                                                   ║"
echo "║              ✨ Setup Complete! ✨                ║"
echo "║                                                   ║"
echo "╚═══════════════════════════════════════════════════╝"
echo -e "${NC}"

echo -e "\n${BLUE}📡 Services Running:${NC}"
echo "  • PostgreSQL:    localhost:5432"
echo "  • Redis:         localhost:6379"
echo "  • Prometheus:    http://localhost:9090"
echo "  • Grafana:       http://localhost:3001"
echo "  • Ollama:        http://localhost:11434"

echo -e "\n${BLUE}🚀 Start Application Services:${NC}"
echo ""
echo -e "${GREEN}Terminal 1:${NC} Backend API"
echo "  cd backend && source venv/bin/activate"
echo "  uvicorn app.main:app --reload"
echo ""
echo -e "${GREEN}Terminal 2:${NC} Celery Worker"
echo "  cd backend && source venv/bin/activate"
echo "  celery -A app.workers.celery_app worker --loglevel=info"
echo ""
echo -e "${GREEN}Terminal 3:${NC} E-Commerce API"
echo "  cd sample-apps/ecommerce-api && source venv/bin/activate"
echo "  uvicorn src.main:app --reload --port 8001"
echo ""
echo -e "${GREEN}Terminal 4:${NC} Frontend (when ready)"
echo "  cd frontend && npm run dev"
echo ""

echo -e "${BLUE}🧪 Test Everything:${NC}"
echo "  cd backend && python test_integration.py"
echo ""

echo -e "${MAGENTA}Ready to rock! 🚀${NC}\n"

