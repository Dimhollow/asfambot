# AsFamBot Non-Docker Deployment Guide

Deploy AsFamBot to Ubuntu server **185.178.195.50** using Python Flask + Nginx (without Docker).

## Prerequisites

- Ubuntu Server 20.04 or later
- SSH access to the server (administrator@185.178.195.50)
- At least 2GB RAM (4GB recommended)
- Python 3.8 or later

## Quick Deployment

### Step 1: Transfer Files to Server

From your local machine:

```bash
# Copy all files to the server
rsync -avz --exclude 'asfam_venv' --exclude '__pycache__' --exclude '*.pyc' \
  ./ administrator@185.178.195.50:~/asfambot/
```

Or use SCP:

```bash
scp -r ./* administrator@185.178.195.50:~/asfambot/
```

### Step 2: Connect to Server

```bash
ssh administrator@185.178.195.50
```

### Step 3: Run Deployment Script

```bash
cd ~/asfambot
chmod +x deploy-flask-server.sh
./deploy-flask-server.sh
```

This script will:

- ✅ Update system packages
- ✅ Install Python 3, pip, and virtual environment
- ✅ Install Nginx web server
- ✅ Install Chromium browser for Selenium automation
- ✅ Create virtual environment and install Python dependencies
- ✅ Set up systemd service for automatic startup
- ✅ Configure Nginx as reverse proxy
- ✅ Start all services

### Step 4: Verify Installation

After deployment completes, check:

```bash
# Check if app is running
sudo systemctl status asfambot

# Check nginx status
sudo systemctl status nginx

# View app logs
sudo journalctl -u asfambot -f
```

### Step 5: Access Application

Open your browser and go to:

**http://185.178.195.50**

## Application Details

- **App Location:** `/opt/asfambot/`
- **Service Name:** `asfambot`
- **Port:** Flask runs on 5000, Nginx proxies on port 80
- **Logs:** `sudo journalctl -u asfambot -f`

## Useful Commands

### Managing the Application

```bash
# Start the app
sudo systemctl start asfambot

# Stop the app
sudo systemctl stop asfambot

# Restart the app
sudo systemctl restart asfambot

# View real-time logs
sudo journalctl -u asfambot -f

# View last 100 log lines
sudo journalctl -u asfambot -n 100

# Check app status
sudo systemctl status asfambot
```

### Managing Nginx

```bash
# Restart nginx
sudo systemctl restart nginx

# View nginx logs
sudo tail -f /var/log/nginx/access.log
sudo tail -f /var/log/nginx/error.log

# Test nginx configuration
sudo nginx -t
```

### Updating the Application

```bash
# 1. Transfer updated files from your local machine
rsync -avz --exclude 'asfam_venv' ./ administrator@185.178.195.50:/opt/asfambot/

# 2. On the server, restart the service
ssh administrator@185.178.195.50
sudo systemctl restart asfambot
```

Or if dependencies changed:

```bash
cd /opt/asfambot
source venv/bin/activate
pip install -r requirements.txt
sudo systemctl restart asfambot
```

## File Structure on Server

```
/opt/asfambot/
├── app.py                          # Main Flask application
├── asfam_automation.py             # Automation logic
├── config_manager.py               # Configuration management
├── excel_processor.py              # Excel file processing
├── requirements.txt                # Python dependencies
├── asfam_config.json              # Application configuration
├── venv/                          # Python virtual environment
├── uploads/                       # Uploaded Excel files
├── logs/                          # Application logs
├── static/                        # Static files (CSS, JS, images)
└── templates/                     # HTML templates
```

## Nginx Configuration

The nginx configuration is at: `/etc/nginx/sites-available/asfambot`

Key features:

- Reverse proxy to Flask app on port 5000
- 50MB max upload size
- Long timeouts (600s) for automation tasks
- Static file caching

## Systemd Service Configuration

The service file is at: `/etc/systemd/system/asfambot.service`

Features:

- Automatic restart on failure
- Runs as your user account
- Uses virtual environment Python

## Security Considerations

### 1. Add Firewall Rules

```bash
# Allow only HTTP and SSH
sudo ufw allow 22/tcp    # SSH
sudo ufw allow 80/tcp    # HTTP
sudo ufw enable
```

### 2. Set Up SSL/HTTPS (Recommended)

If you have a domain name, add SSL with Let's Encrypt:

```bash
# Install certbot
sudo apt install certbot python3-certbot-nginx -y

# Get SSL certificate (replace with your domain)
sudo certbot --nginx -d yourdomain.com

# Auto-renewal is set up automatically
```

### 3. Secure Configuration File

```bash
# Protect configuration file
sudo chmod 600 /opt/asfambot/asfam_config.json
```

## Troubleshooting

### Application Won't Start

```bash
# Check logs for errors
sudo journalctl -u asfambot -n 50

# Check if port 5000 is in use
sudo netstat -tulpn | grep :5000

# Try running manually to see errors
cd /opt/asfambot
source venv/bin/activate
python app.py
```

### Can't Access via Browser

```bash
# Check if nginx is running
sudo systemctl status nginx

# Check nginx error log
sudo tail -f /var/log/nginx/error.log

# Verify app is listening
curl http://localhost:5000
```

### Chromium/Selenium Issues

```bash
# Reinstall chromium
sudo apt remove chromium-browser chromium-chromedriver
sudo apt install chromium-browser chromium-chromedriver

# Check chromium path
which chromium-browser
which chromedriver
```

### Permission Issues

```bash
# Fix ownership
sudo chown -R $USER:$USER /opt/asfambot

# Fix permissions
chmod -R 755 /opt/asfambot
chmod -R 777 /opt/asfambot/uploads
```

## Monitoring

### Check Resource Usage

```bash
# Memory usage
free -h

# CPU usage
top

# Disk space
df -h

# App memory usage
ps aux | grep python
```

### Log Monitoring

```bash
# Watch app logs in real-time
sudo journalctl -u asfambot -f

# Watch nginx access log
sudo tail -f /var/log/nginx/access.log
```

## Backup Strategy

Important files to backup regularly:

```bash
# Configuration
/opt/asfambot/asfam_config.json

# Uploaded files
/opt/asfambot/uploads/

# Create backup
tar -czf asfambot-backup-$(date +%Y%m%d).tar.gz \
  /opt/asfambot/asfam_config.json \
  /opt/asfambot/uploads/
```

## Uninstall

To completely remove the application:

```bash
# Stop and disable service
sudo systemctl stop asfambot
sudo systemctl disable asfambot

# Remove service file
sudo rm /etc/systemd/system/asfambot.service
sudo systemctl daemon-reload

# Remove nginx config
sudo rm /etc/nginx/sites-enabled/asfambot
sudo rm /etc/nginx/sites-available/asfambot
sudo systemctl restart nginx

# Remove application files
sudo rm -rf /opt/asfambot
```

## Support

For issues or questions:

1. Check the logs: `sudo journalctl -u asfambot -f`
2. Verify all services are running
3. Check nginx configuration: `sudo nginx -t`

## Comparison: Docker vs Non-Docker

| Feature            | Docker                | Non-Docker (This Setup) |
| ------------------ | --------------------- | ----------------------- |
| Setup Time         | Longer (image build)  | Faster                  |
| Isolation          | High                  | Low                     |
| Resource Usage     | Higher                | Lower                   |
| Updates            | Rebuild image         | Just restart service    |
| Multiple Instances | Easy (docker-compose) | Need separate configs   |
| Debugging          | More complex          | Easier                  |
| Production Ready   | Yes                   | Yes                     |

This non-Docker setup is simpler, uses fewer resources, and is easier to debug. Perfect for a single-instance deployment.
