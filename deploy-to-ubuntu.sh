#!/bin/bash

# Quick deployment script to transfer files to Ubuntu server
# Run this on your local Mac

set -e

SERVER="administrator@185.178.195.50"
REMOTE_DIR="~/asfambot"

echo "🚀 Deploying AsFamBot to Ubuntu Server..."
echo "Server: $SERVER"
echo ""

# Check if we can reach the server
echo "📡 Testing connection to server..."
if ! ssh -o ConnectTimeout=5 "$SERVER" "echo 'Connection successful'" 2>/dev/null; then
    echo "❌ Cannot connect to server. Please check:"
    echo "   - Server is online"
    echo "   - You have SSH access"
    echo "   - Network connection is working"
    exit 1
fi

echo "✅ Connection successful!"
echo ""

# Transfer files
echo "📦 Transferring files to server..."
rsync -avz --progress \
    --exclude 'asfam_venv' \
    --exclude '__pycache__' \
    --exclude '*.pyc' \
    --exclude '.DS_Store' \
    --exclude '.git' \
    --exclude 'uploads/*.xlsx' \
    ./ "$SERVER:$REMOTE_DIR/"

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Files transferred successfully!"
    echo ""
    echo "📝 Next steps:"
    echo ""
    echo "1. Connect to your server:"
    echo "   ssh $SERVER"
    echo ""
    echo "2. Navigate to the project:"
    echo "   cd ~/asfambot"
    echo ""
    echo "3. Run the deployment script:"
    echo "   chmod +x deploy-flask-server.sh"
    echo "   ./deploy-flask-server.sh"
    echo ""
    echo "4. After deployment, access your app at:"
    echo "   http://185.178.195.50"
    echo ""
else
    echo "❌ File transfer failed. Please check the error messages above."
    exit 1
fi
