#!/bin/bash

# Complete AsFamBot Installation and Setup Script
# Run this ON the Ubuntu server with: bash install-and-run.sh

set -e  # Exit on any error

echo "🚀 AsFamBot Complete Installation"
echo "=================================="
echo ""

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "📦 Installing Docker..."
    curl -fsSL https://get.docker.com -o get-docker.sh
    sudo sh get-docker.sh
    echo "✅ Docker installed"
else
    echo "✅ Docker already installed"
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo "📦 Installing Docker Compose..."
    sudo apt update
    sudo apt install docker-compose -y
    echo "✅ Docker Compose installed"
else
    echo "✅ Docker Compose already installed"
fi

# Add user to docker group
echo "👤 Adding user to docker group..."
sudo usermod -aG docker $USER

# Navigate to project directory
cd ~/asfambot

# Run setup to create directories
echo "📁 Creating directory structure..."
chmod +x setup.sh
./setup.sh

echo ""
echo "🏗️  Building Docker containers (this may take a few minutes)..."
sudo docker-compose build

echo ""
echo "🚀 Starting all services..."
sudo docker-compose up -d

echo ""
echo "✅ Installation complete!"
echo ""
echo "📊 Container Status:"
sudo docker-compose ps

echo ""
echo "=================================="
echo "✅ ALL DONE!"
echo "=================================="
echo ""
echo "📝 Next steps:"
echo "   1. Configure credentials for each location:"
echo "      nano ~/asfambot/data/location1/asfam_config.json"
echo "      (repeat for location2-7)"
echo ""
echo "   2. Update nginx config with your domain:"
echo "      nano ~/asfambot/nginx/nginx.conf"
echo "      (replace 'domain.ch' with your actual domain)"
echo ""
echo "   3. Restart services after config changes:"
echo "      cd ~/asfambot && sudo docker-compose restart"
echo ""
echo "   4. View logs:"
echo "      cd ~/asfambot && sudo docker-compose logs -f"
echo ""
echo "   5. Access at: http://your-server-ip:5001 through :5007"
echo "      (or via domain names once DNS is configured)"
echo ""
