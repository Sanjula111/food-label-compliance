#!/bin/bash
# ============================================================
# LabelScan - Quick Setup Script
# Usage: chmod +x setup.sh && ./setup.sh
# ============================================================

set -e
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m'

echo -e "${BLUE}"
echo "  _          _          _  _____                  "
echo " | |        | |        | |/ ____|                 "
echo " | |    __ _| |__   ___| | (___   ___ __ _ _ __  "
echo " | |   / _\` | '_ \\ / _ \\ |\\___ \\ / __/ _\` | '_ \\ "
echo " | |__| (_| | |_) |  __/ |____) | (_| (_| | | | |"
echo " |_____\\__,_|_.__/ \\___|_|_____/ \\___\\__,_|_| |_|"
echo -e "${NC}"
echo -e "${GREEN}Food Label Compliance System — Setup${NC}"
echo "=================================================="

# Check prerequisites
echo -e "\n${YELLOW}Checking prerequisites...${NC}"
command -v python3 >/dev/null 2>&1 || { echo -e "${RED}Python 3.11+ required${NC}"; exit 1; }
command -v node >/dev/null 2>&1 || { echo -e "${RED}Node.js 20+ required${NC}"; exit 1; }
command -v psql >/dev/null 2>&1 || { echo -e "${RED}PostgreSQL required${NC}"; exit 1; }
echo -e "${GREEN}✓ Prerequisites OK${NC}"

# Backend setup
echo -e "\n${YELLOW}Setting up backend...${NC}"
cd backend
python3 -m venv venv
source venv/bin/activate
pip install --quiet -r requirements.txt

# Create .env if not exists
if [ ! -f .env ]; then
    cp .env.template .env
    echo -e "${YELLOW}⚠  Created backend/.env — please add your ANTHROPIC_API_KEY${NC}"
fi

# Create uploads directory
mkdir -p uploads reports

echo -e "${GREEN}✓ Backend ready${NC}"

# Frontend setup
echo -e "\n${YELLOW}Setting up frontend...${NC}"
cd ../frontend
npm install --silent
echo -e "${GREEN}✓ Frontend ready${NC}"

cd ..

echo -e "\n${GREEN}=================================================="
echo "Setup complete!"
echo "=================================================="
echo -e "${NC}"
echo "Start the system:"
echo ""
echo -e "  ${BLUE}Terminal 1 (Backend):${NC}"
echo "    cd backend && source venv/bin/activate"
echo "    uvicorn main:app --reload --port 8000"
echo ""
echo -e "  ${BLUE}Terminal 2 (Frontend):${NC}"
echo "    cd frontend && npm run dev"
echo ""
echo -e "  ${BLUE}Then open:${NC} http://localhost:3000"
echo ""
echo -e "  ${YELLOW}Demo login:${NC} Click 'Try Demo Account' on the login page"
echo ""
echo -e "  ${YELLOW}API Docs:${NC}   http://localhost:8000/docs"
echo ""
echo "Or use Docker: docker-compose up --build -d"
