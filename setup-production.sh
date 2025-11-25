#!/bin/bash
set -e

echo "================================================"
echo "AsFam Bot - Production Setup Script"
echo "================================================"
echo ""

# Check if running as root
if [ "$EUID" -ne 0 ]; then
    echo "Error: This script must be run with sudo"
    echo "Usage: sudo bash setup-production.sh"
    exit 1
fi

SCRIPT_DIR="/home/administrator/asfambot"
USERNAME="ZHAsFamBot"
PASSWORD="UjklOP786HZuziEQ\$DsS"
DOMAIN="zurichbot.asfam.ch"

echo "Step 1: Installing required packages..."
apt-get update
apt-get install -y apache2-utils certbot python3-certbot-nginx

echo ""
echo "Step 2: Creating HTTP Basic Auth password file..."
# Create htpasswd file
echo "$PASSWORD" | htpasswd -ci /etc/nginx/.htpasswd "$USERNAME"
chmod 640 /etc/nginx/.htpasswd
chown root:www-data /etc/nginx/.htpasswd
echo "✓ Password file created at /etc/nginx/.htpasswd"

echo ""
echo "Step 3: Installing systemd service..."
cp "$SCRIPT_DIR/asfambot.service" /etc/systemd/system/asfambot.service
chmod 644 /etc/systemd/system/asfambot.service
systemctl daemon-reload
echo "✓ Systemd service installed"

echo ""
echo "Step 4: Installing nginx configuration (HTTP only for now)..."
cp "$SCRIPT_DIR/nginx-asfambot-http-only" /etc/nginx/sites-available/asfambot
ln -sf /etc/nginx/sites-available/asfambot /etc/nginx/sites-enabled/asfambot
# Remove default site if it exists
rm -f /etc/nginx/sites-enabled/default
# Test nginx configuration
nginx -t
echo "✓ Nginx configuration installed"

echo ""
echo "Step 5: Starting Flask application service..."
systemctl enable asfambot.service
systemctl start asfambot.service
sleep 3
systemctl status asfambot.service --no-pager
echo "✓ Flask application started"

echo ""
echo "Step 6: Restarting nginx..."
systemctl restart nginx
echo "✓ Nginx restarted"

echo ""
echo "Step 7: Obtaining SSL certificate from Let's Encrypt..."
echo "Note: Make sure DNS for $DOMAIN points to this server!"
read -p "Press Enter to continue with SSL certificate setup, or Ctrl+C to abort..."

certbot --nginx -d "$DOMAIN" --non-interactive --agree-tos --email admin@asfam.ch --redirect

echo ""
echo "Step 8: Updating nginx configuration to final version with SSL..."
cp "$SCRIPT_DIR/nginx-asfambot" /etc/nginx/sites-available/asfambot
nginx -t
systemctl reload nginx
echo "✓ Nginx configuration updated with SSL"

echo ""
echo "================================================"
echo "✓ Setup Complete!"
echo "================================================"
echo ""
echo "Your Flask application is now running at:"
echo "  https://$DOMAIN"
echo ""
echo "Login credentials:"
echo "  Username: $USERNAME"
echo "  Password: (as configured)"
echo ""
echo "Useful commands:"
echo "  - Check Flask app status: sudo systemctl status asfambot"
echo "  - View Flask app logs: sudo journalctl -u asfambot -f"
echo "  - Restart Flask app: sudo systemctl restart asfambot"
echo "  - Check nginx status: sudo systemctl status nginx"
echo "  - Test nginx config: sudo nginx -t"
echo "  - Reload nginx: sudo systemctl reload nginx"
echo ""
