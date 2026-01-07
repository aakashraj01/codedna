#!/bin/bash

# CodeDNA - Complete Setup and Run Script
# This script does EVERYTHING needed to get CodeDNA running

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
MAGENTA='\033[0;35m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

clear

echo -e "${MAGENTA}"
cat << "EOF"
╔═══════════════════════════════════════════════════════════════╗
║                                                               ║
║              🧬  CodeDNA Setup & Launch  🧬                  ║
║                                                               ║
║        Self-Optimizing Backend Platform Setup Wizard          ║
║                                                               ║
╚═══════════════════════════════════════════════════════════════╝
EOF
echo -e "${NC}\n"

# Check if Docker is running
echo -e "${YELLOW}🔍 Step 1/10: Checking Docker...${NC}"
if ! docker info > /dev/null 2>&1; then
    echo -e "${RED}❌ Docker is not running!${NC}\n"
    echo -e "${YELLOW}Please start Docker Desktop and try again.${NC}"
    echo -e "${CYAN}📍 Open Docker Desktop → Wait for green 'running' status${NC}\n"
    exit 1
fi
echo -e "${GREEN}✅ Docker is running${NC}\n"

# Navigate to project root
cd ~/Documents/codedna

# Step 2: Start Infrastructure Services
echo -e "${YELLOW}🐳 Step 2/10: Starting infrastructure services...${NC}"
cd infrastructure/docker
docker-compose down 2>/dev/null || true  # Stop any existing services
docker-compose up -d postgres redis prometheus grafana ollama
cd ../..

echo -e "${GREEN}✅ Infrastructure services started${NC}\n"

# Step 3: Wait for services to be healthy
echo -e "${YELLOW}⏳ Step 3/10: Waiting for services to be healthy (30 seconds)...${NC}"
sleep 30
echo -e "${GREEN}✅ Services should be healthy now${NC}\n"

# Step 4: Check and pull Ollama model
echo -e "${YELLOW}🤖 Step 4/10: Setting up Ollama AI model...${NC}"
if docker exec codedna-ollama ollama list 2>/dev/null | grep -q "llama3.2:3b"; then
    echo -e "${GREEN}✅ Ollama model already downloaded${NC}\n"
else
    echo -e "${CYAN}📥 Downloading Llama 3.2 model (~2GB)...${NC}"
    echo -e "${YELLOW}⏰ This will take 5-10 minutes. Please wait...${NC}\n"
    docker exec codedna-ollama ollama pull llama3.2:3b
    echo -e "${GREEN}✅ Ollama model downloaded${NC}\n"
fi

# Step 5: Setup Backend Python Environment
echo -e "${YELLOW}🐍 Step 5/10: Setting up backend Python environment...${NC}"
cd backend

if [ ! -d "venv" ]; then
    echo -e "${CYAN}Creating Python virtual environment...${NC}"
    python3 -m venv venv
fi

source venv/bin/activate

echo -e "${CYAN}Installing backend dependencies...${NC}"
pip install -q --upgrade pip
pip install -q -r requirements.txt

echo -e "${GREEN}✅ Backend environment ready${NC}\n"

# Step 6: Initialize Database
echo -e "${YELLOW}🗄️  Step 6/10: Initializing database...${NC}"
python init_db.py
echo -e "${GREEN}✅ Database initialized${NC}\n"

cd ..

# Step 7: Setup Sample E-Commerce API
echo -e "${YELLOW}🛍️  Step 7/10: Setting up e-commerce sample API...${NC}"
cd sample-apps/ecommerce-api

if [ ! -d "venv" ]; then
    python3 -m venv venv
fi

source venv/bin/activate
pip install -q -r requirements.txt

echo -e "${GREEN}✅ E-commerce API ready${NC}\n"

cd ../..

# Step 8: Setup Frontend
echo -e "${YELLOW}🎨 Step 8/10: Setting up frontend...${NC}"
cd frontend

if [ ! -d "node_modules" ]; then
    echo -e "${CYAN}Installing frontend dependencies (this takes 2-3 minutes)...${NC}"
    npm install --silent
    echo -e "${GREEN}✅ Frontend dependencies installed${NC}\n"
else
    echo -e "${GREEN}✅ Frontend dependencies already installed${NC}\n"
fi

cd ..

# Step 9: Setup Python Agent
echo -e "${YELLOW}🔌 Step 9/10: Setting up Python agent...${NC}"
cd agent/python
pip install -q -e .
echo -e "${GREEN}✅ Python agent installed${NC}\n"

cd ../..

# Step 10: Verify Everything
echo -e "${YELLOW}✅ Step 10/10: Verifying installation...${NC}"

echo -e "\n${CYAN}Checking Docker containers:${NC}"
cd infrastructure/docker
docker-compose ps
cd ../..

echo -e "\n${GREEN}"
cat << "EOF"
╔═══════════════════════════════════════════════════════════════╗
║                                                               ║
║                 ✨  SETUP COMPLETE!  ✨                       ║
║                                                               ║
╚═══════════════════════════════════════════════════════════════╝
EOF
echo -e "${NC}\n"

echo -e "${BLUE}═══════════════════════════════════════════════════════════════${NC}"
echo -e "${BLUE}                    📡 ACCESS POINTS                           ${NC}"
echo -e "${BLUE}═══════════════════════════════════════════════════════════════${NC}"
echo ""
echo -e "  ${CYAN}🔹 PostgreSQL:${NC}    localhost:5432"
echo -e "     User: codedna, Password: codedna_dev_password"
echo ""
echo -e "  ${CYAN}🔹 Redis:${NC}         localhost:6379"
echo ""
echo -e "  ${CYAN}🔹 Prometheus:${NC}    http://localhost:9090"
echo ""
echo -e "  ${CYAN}🔹 Grafana:${NC}       http://localhost:3001"
echo -e "     Login: admin / admin"
echo ""
echo -e "  ${CYAN}🔹 Ollama AI:${NC}     http://localhost:11434"
echo ""
echo -e "${BLUE}═══════════════════════════════════════════════════════════════${NC}\n"

echo -e "${MAGENTA}🚀 NOW START THE APPLICATION SERVICES:${NC}\n"

echo -e "${GREEN}Open 4 NEW terminal windows and run these commands:${NC}\n"

echo -e "${YELLOW}═══════════════════════════════════════════════════════════════${NC}"
echo -e "${YELLOW}TERMINAL 1: Backend API${NC}"
echo -e "${YELLOW}═══════════════════════════════════════════════════════════════${NC}"
echo -e "${CYAN}cd ~/Documents/codedna/backend${NC}"
echo -e "${CYAN}source venv/bin/activate${NC}"
echo -e "${CYAN}uvicorn app.main:app --reload${NC}"
echo ""

echo -e "${YELLOW}═══════════════════════════════════════════════════════════════${NC}"
echo -e "${YELLOW}TERMINAL 2: Celery Worker${NC}"
echo -e "${YELLOW}═══════════════════════════════════════════════════════════════${NC}"
echo -e "${CYAN}cd ~/Documents/codedna/backend${NC}"
echo -e "${CYAN}source venv/bin/activate${NC}"
echo -e "${CYAN}celery -A app.workers.celery_app worker --loglevel=info${NC}"
echo ""

echo -e "${YELLOW}═══════════════════════════════════════════════════════════════${NC}"
echo -e "${YELLOW}TERMINAL 3: E-Commerce Sample API${NC}"
echo -e "${YELLOW}═══════════════════════════════════════════════════════════════${NC}"
echo -e "${CYAN}cd ~/Documents/codedna/sample-apps/ecommerce-api${NC}"
echo -e "${CYAN}source venv/bin/activate${NC}"
echo -e "${CYAN}uvicorn src.main:app --reload --port 8001${NC}"
echo ""

echo -e "${YELLOW}═══════════════════════════════════════════════════════════════${NC}"
echo -e "${YELLOW}TERMINAL 4: Frontend Dashboard${NC}"
echo -e "${YELLOW}═══════════════════════════════════════════════════════════════${NC}"
echo -e "${CYAN}cd ~/Documents/codedna/frontend${NC}"
echo -e "${CYAN}npm run dev${NC}"
echo ""

echo -e "${BLUE}═══════════════════════════════════════════════════════════════${NC}"
echo -e "${BLUE}             🎯 AFTER STARTING ALL 4 TERMINALS:               ${NC}"
echo -e "${BLUE}═══════════════════════════════════════════════════════════════${NC}"
echo ""
echo -e "  ${GREEN}🌐 Open your browser:${NC}"
echo -e "     ${CYAN}http://localhost:3000${NC} ${YELLOW}← Frontend Dashboard${NC}"
echo ""
echo -e "  ${GREEN}📖 API Documentation:${NC}"
echo -e "     ${CYAN}http://localhost:8000/docs${NC} ${YELLOW}← Backend API${NC}"
echo -e "     ${CYAN}http://localhost:8001/docs${NC} ${YELLOW}← Sample E-Commerce API${NC}"
echo ""
echo -e "${BLUE}═══════════════════════════════════════════════════════════════${NC}\n"

echo -e "${MAGENTA}🎉 Setup complete! Follow the terminal instructions above.${NC}\n"

