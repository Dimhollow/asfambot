# AsFam Bot - Production Setup Guide

This guide covers setting up the AsFam Bot Flask application as a production service with nginx reverse proxy, HTTP basic authentication, and SSL/HTTPS support.

## Overview

The production setup includes:
- **Flask application** running as a systemd service (always on)
- **Nginx** as a reverse proxy
- **HTTP Basic Authentication** to protect access
- **SSL/HTTPS** with Let's Encrypt certificate
- **Domain**: zurichbot.asfam.ch

## Prerequisites

1. Domain `zurichbot.asfam.ch` must point to this server's IP address
2. Port 80 and 443 must be open in firewall
3. Python virtual environment with all dependencies installed
4. Root/sudo access to the server

## Quick Setup

Run the automated setup script:

```bash
sudo bash setup-production.sh
```

The script will:
1. Install required packages (apache2-utils, certbot)
2. Create HTTP Basic Auth password file
3. Install and enable the Flask systemd service
4. Configure nginx with reverse proxy and authentication
5. Start the Flask application
6. Obtain SSL certificate from Let's Encrypt
7. Update nginx to use HTTPS

## Login Credentials

- **URL**: https://zurichbot.asfam.ch
- **Username**: ZHAsFamBot
- **Password**: UjklOP786HZuziEQ$DsS

## Architecture

```
Internet → HTTPS (443) → Nginx (with Basic Auth) → Flask App (localhost:5000)
```

1. User accesses https://zurichbot.asfam.ch
2. Nginx prompts for username/password (HTTP Basic Auth)
3. Nginx forwards authenticated requests to Flask app on localhost:5000
4. Flask app processes the request and returns response
5. Nginx forwards response back to user

## Manual Setup Steps

If you need to set up manually or troubleshoot:

### 1. Create Password File

```bash
sudo apt-get install -y apache2-utils
echo 'UjklOP786HZuziEQ$DsS' | sudo htpasswd -ci /etc/nginx/.htpasswd ZHAsFamBot
sudo chmod 640 /etc/nginx/.htpasswd
sudo chown root:www-data /etc/nginx/.htpasswd
```

### 2. Install Systemd Service

```bash
sudo cp asfambot.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable asfambot
sudo systemctl start asfambot
```

### 3. Configure Nginx

```bash
sudo cp nginx-asfambot-http-only /etc/nginx/sites-available/asfambot
sudo ln -s /etc/nginx/sites-available/asfambot /etc/nginx/sites-enabled/
sudo rm -f /etc/nginx/sites-enabled/default
sudo nginx -t
sudo systemctl restart nginx
```

### 4. Obtain SSL Certificate

```bash
sudo apt-get install -y certbot python3-certbot-nginx
sudo certbot --nginx -d zurichbot.asfam.ch --non-interactive --agree-tos --email admin@asfam.ch --redirect
```

### 5. Update to Final Nginx Config

```bash
sudo cp nginx-asfambot /etc/nginx/sites-available/asfambot
sudo nginx -t
sudo systemctl reload nginx
```

## Service Management

### Flask Application Service

```bash
# Check status
sudo systemctl status asfambot

# View logs
sudo journalctl -u asfambot -f

# Restart service
sudo systemctl restart asfambot

# Stop service
sudo systemctl stop asfambot

# Start service
sudo systemctl start asfambot

# Disable auto-start on boot
sudo systemctl disable asfambot

# Enable auto-start on boot
sudo systemctl enable asfambot
```

### Nginx Service

```bash
# Check status
sudo systemctl status nginx

# Test configuration
sudo nginx -t

# Reload configuration (no downtime)
sudo systemctl reload nginx

# Restart nginx
sudo systemctl restart nginx

# View error logs
sudo tail -f /var/log/nginx/error.log

# View access logs
sudo tail -f /var/log/nginx/access.log
```

## SSL Certificate Management

Certificates from Let's Encrypt expire after 90 days. Certbot automatically sets up a renewal cron job.

```bash
# Test renewal (dry run)
sudo certbot renew --dry-run

# Force renewal
sudo certbot renew --force-renewal

# Check certificate expiration
sudo certbot certificates
```

## Firewall Configuration

Make sure ports 80 and 443 are open:

```bash
# If using ufw
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw status

# If using iptables
sudo iptables -A INPUT -p tcp --dport 80 -j ACCEPT
sudo iptables -A INPUT -p tcp --dport 443 -j ACCEPT
```

## Troubleshooting

### Flask App Won't Start

```bash
# Check if virtual environment is correct
ls -la /home/administrator/asfambot/venv/bin/python3

# Check service logs
sudo journalctl -u asfambot -n 50

# Test Flask app manually
cd /home/administrator/asfambot
source venv/bin/activate
python3 app.py
```

### Nginx 502 Bad Gateway

This usually means Flask app is not running:

```bash
# Check if Flask is running
sudo systemctl status asfambot

# Check if Flask is listening on port 5000
sudo netstat -tulpn | grep 5000

# Restart Flask
sudo systemctl restart asfambot
```

### SSL Certificate Issues

```bash
# Check certificate validity
sudo certbot certificates

# Check nginx SSL configuration
sudo nginx -t

# Renew certificate manually
sudo certbot renew --nginx
```

### Authentication Not Working

```bash
# Verify password file exists
ls -la /etc/nginx/.htpasswd

# Recreate password file
echo 'UjklOP786HZuziEQ$DsS' | sudo htpasswd -ci /etc/nginx/.htpasswd ZHAsFamBot
```

## File Locations

- **Flask App**: `/home/administrator/asfambot/app.py`
- **Virtual Environment**: `/home/administrator/asfambot/venv/`
- **Systemd Service**: `/etc/systemd/system/asfambot.service`
- **Nginx Config**: `/etc/nginx/sites-available/asfambot`
- **Password File**: `/etc/nginx/.htpasswd`
- **SSL Certificates**: `/etc/letsencrypt/live/zurichbot.asfam.ch/`
- **Flask Logs**: `sudo journalctl -u asfambot`
- **Nginx Logs**: `/var/log/nginx/`

## Security Notes

1. **HTTPS Only**: All HTTP traffic is redirected to HTTPS
2. **Basic Authentication**: All requests require username/password
3. **Local Binding**: Flask app only listens on localhost (127.0.0.1), not exposed directly
4. **File Upload Limit**: 20MB maximum (configurable in nginx config)
5. **Auto-restart**: Flask app automatically restarts if it crashes

## Updating the Application

When you update the Flask app code:

```bash
cd /home/administrator/asfambot
# Make your changes
sudo systemctl restart asfambot
```

## Backing Up

Important files to backup:
- `/home/administrator/asfambot/` (entire application directory)
- `/etc/nginx/sites-available/asfambot` (nginx config)
- `/etc/nginx/.htpasswd` (password file)
- `/home/administrator/asfambot/asfam_config.json` (application config)

## Monitoring

### Check if Everything is Running

```bash
# Flask app
sudo systemctl is-active asfambot

# Nginx
sudo systemctl is-active nginx

# Test HTTPS endpoint
curl -I https://zurichbot.asfam.ch

# Test with authentication
curl -u ZHAsFamBot:UjklOP786HZuziEQ\$DsS https://zurichbot.asfam.ch
```

## Support

For issues, check:
1. Flask application logs: `sudo journalctl -u asfambot -f`
2. Nginx error logs: `sudo tail -f /var/log/nginx/error.log`
3. Systemd service status: `sudo systemctl status asfambot nginx`
