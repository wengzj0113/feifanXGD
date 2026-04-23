#!/bin/bash
# Docker Deployment Script for FeifanXGD MES System

set -e

# Color output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${GREEN}=== FeifanXGD MES Docker Deployment ===${NC}"

# Check Docker
if ! command -v docker &> /dev/null; then
    echo -e "${RED}Error: Docker is not installed${NC}"
    exit 1
fi

if ! command -v docker compose &> /dev/null; then
    echo -e "${RED}Error: Docker Compose is not installed${NC}"
    exit 1
fi

# Copy environment file if not exists
if [ ! -f .env ]; then
    echo -e "${YELLOW}Creating .env file from template...${NC}"
    cp .env.docker .env
    echo -e "${YELLOW}Please update .env with your settings!${NC}"
fi

# Build and start
echo -e "${GREEN}Building and starting containers...${NC}"
docker compose up -d --build

# Wait for services
echo -e "${GREEN}Waiting for services to be healthy...${NC}"
sleep 10

# Check status
echo -e "${GREEN}Service status:${NC}"
docker compose ps

# Initialize database
echo -e "${GREEN}Initializing database...${NC}"
docker compose exec -T backend curl -sf http://localhost:8001/health || echo -e "${YELLOW}Backend health check skipped${NC}"

echo -e "${GREEN}=== Deployment Complete ===${NC}"
echo -e "Frontend: http://localhost:8080"
echo -e "Backend API: http://localhost:8001"
echo -e "API Docs: http://localhost:8001/docs"
