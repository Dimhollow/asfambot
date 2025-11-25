#!/bin/bash

# Deploy AsFamBot to Ubuntu server WITHOUT Docker
# Run this script ON the server at 185.178.195.50
# Usage: ssh administrator@185.178.195.50
# Then: chmod +x deploy-flask-server.sh && ./deploy-flask-server.sh

set -e  # Exit on any error

echo "🚀 Setting up AsFamBot with Python Flask + Nginx..."
echo ""

# Update system
echo "📦 Updating system packages..."
sudo apt update && sudo apt upgrade -y

# Install Python and dependencies
echo "🐍 Installing Python and required packages..."
sudo apt install -y python3 python3-pip python3-venv nginx

# Install Chromium for Selenium
echo "🌐 Installing Chromium browser..."
sudo apt install -y chromium-browser chromium-chromedriver

# Create application directory
APP_DIR="/opt/asfambot"
echo "📁 Creating application directory at $APP_DIR..."
sudo mkdir -p $APP_DIR
sudo chown -R $USER:$USER $APP_DIR

# Copy application files (assumes you're running from the project directory)
echo "📋 Copying application files..."
cp -r . $APP_DIR/
cd $APP_DIR

# Create virtual environment
echo "🔧 Creating Python virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Install Python dependencies
echo "📦 Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Create necessary directories
echo "📁 Creating upload and log directories..."
mkdir -p uploads logs

# Create systemd service file
echo "⚙️  Creating systemd service..."
sudo tee /etc/systemd/system/asfambot.service > /dev/null <<EOF
[Unit]
Description=AsFamBot Flask Application
After=network.target

[Service]
Type=simple
User=$USER
WorkingDirectory=$APP_DIR
Environment="PATH=$APP_DIR/venv/bin"
ExecStart=$APP_DIR/venv/bin/python app.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# Configure Nginx
echo "🌐 Configuring Nginx..."
sudo tee /etc/nginx/sites-available/asfambot > /dev/null <<'EOF'
server {
    listen 80;
    server_name 185.178.195.50;

    # Increase max upload size
    client_max_body_size 50M;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        
        # WebSocket support (if needed)
        proxy_http_version 1.1;
        proxy_set_header Upgrade \$http_upgrade;
        proxy_set_header Connection "upgrade";
        
        # Timeouts for long-running automation
        proxy_connect_timeout 600;
        proxy_send_timeout 600;
        proxy_read_timeout 600;
        send_timeout 600;
    }

    location /static {
        alias $APP_DIR/static;
        expires 30d;
    }
}
EOF

# Enable nginx site
echo "✅ Enabling Nginx site..."
sudo ln -sf /etc/nginx/sites-available/asfambot /etc/nginx/sites-enabled/
sudo rm -f /etc/nginx/sites-enabled/default

# Test nginx configuration
echo "🔍 Testing Nginx configuration..."
sudo nginx -t

# Reload systemd and start services
echo "🚀 Starting services..."
sudo systemctl daemon-reload
sudo systemctl enable asfambot
sudo systemctl start asfambot
sudo systemctl restart nginx

# Check status
echo ""
echo "✅ Deployment complete!"
echo ""
echo "📊 Service Status:"
sudo systemctl status asfambot --no-pager -l
echo ""
echo "🌐 Access your application at: http://185.178.195.50"
echo ""
echo "📝 Useful commands:"
echo "  View logs:           sudo journalctl -u asfambot -f"
echo "  Restart app:         sudo systemctl restart asfambot"
echo "  Stop app:            sudo systemctl stop asfambot"
echo "  Check status:        sudo systemctl status asfambot"
echo "  Restart nginx:       sudo systemctl restart nginx"
echo ""
