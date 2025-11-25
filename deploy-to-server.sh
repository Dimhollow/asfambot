#!/bin/bash

# Deploy AsFamBot to Ubuntu Server
# Run this script from your MacBook

SERVER_IP="185.178.195.50"
SERVER_USER="administrator"
SERVER_PATH="/home/administrator/asfambot"

echo "🚀 Deploying AsFamBot to Ubuntu Server"
echo "Server: $SERVER_IP"
echo ""

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}Step 1: Creating directory on server...${NC}"
ssh ${SERVER_USER}@${SERVER_IP} "mkdir -p ${SERVER_PATH}"

echo -e "${BLUE}Step 2: Copying project files...${NC}"
rsync -avz --progress \
    --exclude 'asfam_venv' \
    --exclude '__pycache__' \
    --exclude '*.pyc' \
    --exclude '.DS_Store' \
    --exclude 'uploads/*.xlsx' \
    --exclude 'data' \
    ./ ${SERVER_USER}@${SERVER_IP}:${SERVER_PATH}/

echo -e "${GREEN}✅ Files copied successfully!${NC}"
echo ""
echo -e "${BLUE}Step 3: Connecting to server to complete setup...${NC}"
echo ""
echo "You will now be connected to your Ubuntu server."
echo "Once connected, run these commands:"
echo ""
echo "  cd ${SERVER_PATH}"
echo "  chmod +x setup.sh"
echo "  ./setup.sh"
echo ""
echo "Press Enter to connect to the server..."
read

ssh ${SERVER_USER}@${SERVER_IP}
