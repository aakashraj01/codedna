#!/bin/bash

# CodeDNA Startup Script
# Starts all services and provides helpful information

set -e

echo "🧬 CodeDNA - Self-Optimizing Backend Platform"
echo "=============================================="
echo ""

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker Desktop first."
    exit 1
fi

echo -e "${GREEN}✅ Docker is running${NC}"
echo ""

# Start infrastructure services
echo -e "${YELLOW}📦 Starting infrastructure services...${NC}"
cd infrastructure/docker
docker-compose up -d postgres redis prometheus grafana ollama
cd ../..

echo -e "${GREEN}✅ Infrastructure services starting${NC}"
echo ""

# Wait for services to be healthy
echo -e "${YELLOW}⏳ Waiting for services to be healthy...${NC}"
sleep 10

# Check service status
echo ""
echo -e "${BLUE}📊 Service Status:${NC}"
cd infrastructure/docker
docker-compose ps
cd ../..

echo ""
echo -e "${GREEN}🎉 CodeDNA Infrastructure is Ready!${NC}"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo -e "${BLUE}📡 Access Points:${NC}"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "  🔷 PostgreSQL:    localhost:5432"
echo "     └─ User: codedna, Password: codedna_dev_password"
echo ""
echo "  🔷 Redis:         localhost:6379"
echo ""
echo "  🔷 Prometheus:    http://localhost:9090"
echo ""
echo "  🔷 Grafana:       http://localhost:3001"
echo "     └─ Login: admin/admin"
echo ""
echo "  🔷 Ollama (AI):   http://localhost:11434"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Check if Ollama model is downloaded
echo -e "${YELLOW}🤖 Checking Ollama AI model...${NC}"
if docker exec codedna-ollama ollama list 2>/dev/null | grep -q "llama3.2:3b"; then
    echo -e "${GREEN}✅ Ollama model (llama3.2:3b) is ready${NC}"
else
    echo -e "${YELLOW}⚠️  Ollama model not found. Downloading (this may take a few minutes)...${NC}"
    docker exec codedna-ollama ollama pull llama3.2:3b
    echo -e "${GREEN}✅ Model downloaded successfully${NC}"
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo -e "${BLUE}🚀 Next Steps:${NC}"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "1. Test the Genetic Algorithm:"
echo -e "   ${GREEN}cd backend && python test_genetic_algorithm.py${NC}"
echo ""
echo "2. Start the Backend API:"
echo -e "   ${GREEN}cd backend && uvicorn app.main:app --reload${NC}"
echo -e "   ${BLUE}Access: http://localhost:8000/docs${NC}"
echo ""
echo "3. Start the E-Commerce Sample API:"
echo -e "   ${GREEN}cd sample-apps/ecommerce-api && uvicorn src.main:app --reload --port 8001${NC}"
echo -e "   ${BLUE}Access: http://localhost:8001/docs${NC}"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo -e "${GREEN}✨ All systems ready! Happy coding! ✨${NC}"
echo ""

