#!/bin/bash

# Run this script ON the Ubuntu server
# Usage: ssh administrator@185.178.195.50
# Then: cd asfambot && chmod +x server-setup.sh && ./server-setup.sh

echo "🚀 Installing Docker and setting up AsFamBot..."
echo ""

# Install Docker
echo "📦 Installing Docker..."
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Install Docker Compose
echo "📦 Installing Docker Compose..."
sudo apt install docker-compose -y

# Add user to docker group
echo "👤 Adding user to docker group..."
sudo usermod -aG docker $USER

echo ""
echo "✅ Docker installation complete!"
echo ""
echo "⚠️  IMPORTANT: You need to logout and login again for docker group to take effect"
echo ""
echo "After logout/login, run:"
echo "  cd ~/asfambot"
echo "  docker-compose build"
echo "  docker-compose up -d"
echo ""
