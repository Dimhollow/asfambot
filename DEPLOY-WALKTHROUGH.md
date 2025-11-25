# 🚀 Deploy AsFamBot to Ubuntu Server - Step by Step Guide

This guide will walk you through deploying your Flask application to your Ubuntu server at **185.178.195.50**.

---

## 📋 Prerequisites Checklist

Before starting, ensure you have:

- ✅ SSH access to your Ubuntu server (administrator@185.178.195.50)
- ✅ Your local machine has this project ready
- ✅ Ubuntu server has internet connection
- ✅ At least 2GB RAM on the server (4GB recommended)

---

## 🎯 Step 1: Transfer Files to Server

Open your terminal on your **local machine** (macOS in this case) and run:

```bash
# Navigate to your project directory
cd /Users/davuddemic/Repositories/AsFam/AsFamBot

# Transfer files using rsync (recommended - faster, excludes unnecessary files)
rsync -avz --exclude 'asfam_venv' --exclude '__pycache__' --exclude '*.pyc' --exclude '.DS_Store' \
  ./ administrator@185.178.195.50:~/asfambot/
```

**Alternative:** If rsync doesn't work, use SCP:

```bash
scp -r ./* administrator@185.178.195.50:~/asfambot/
```

**What this does:** Copies all your project files to the server's `~/asfambot/` directory.

**Expected output:** You'll see files being transferred. Enter your SSH password when prompted.

---

## 🖥️ Step 2: Connect to Your Server

```bash
ssh administrator@185.178.195.50
```

Enter your password when prompted. You should now be logged into your Ubuntu server.

---

## ⚙️ Step 3: Navigate to Project and Run Deployment

```bash
# Navigate to the project directory
cd ~/asfambot

# Make the deployment script executable
chmod +x deploy-flask-server.sh

# Run the deployment script
./deploy-flask-server.sh
```

**What this script does:**

1. ✅ Updates system packages
2. ✅ Installs Python 3, pip, and virtual environment
3. ✅ Installs Nginx web server
4. ✅ Installs Chromium browser (for Selenium automation)
5. ✅ Creates Python virtual environment
6. ✅ Installs all dependencies from requirements.txt
7. ✅ Sets up systemd service (auto-starts on boot)
8. ✅ Configures Nginx as reverse proxy
9. ✅ Starts all services

**Time required:** 5-10 minutes depending on your server's speed.

**During installation:** You may be prompted to confirm package installations. Type `Y` and press Enter.

---

## ✅ Step 4: Verify Installation

After the script completes, verify everything is running:

```bash
# Check if the Flask app is running
sudo systemctl status asfambot

# Check if Nginx is running
sudo systemctl status nginx

# View recent app logs
sudo journalctl -u asfambot -n 50
```

**Expected status:** You should see "active (running)" in green.

---

## 🌐 Step 5: Access Your Application

Open your web browser and navigate to:

**http://185.178.195.50**

You should see your AsFamBot web interface! 🎉

---

## 📊 Important Information

### File Locations on Server

- **Application Directory:** `/opt/asfambot/`
- **Configuration File:** `/opt/asfambot/asfam_config.json`
- **Uploaded Files:** `/opt/asfambot/uploads/`
- **Virtual Environment:** `/opt/asfambot/venv/`
- **Service File:** `/etc/systemd/system/asfambot.service`
- **Nginx Config:** `/etc/nginx/sites-available/asfambot`

### Service Details

- **Service Name:** `asfambot`
- **Flask Port:** 5000 (internal)
- **Public Port:** 80 (via Nginx)
- **Auto-start:** Enabled (starts on server boot)
- **Auto-restart:** On failure

---

## 🛠️ Common Operations

### View Real-Time Logs

```bash
sudo journalctl -u asfambot -f
```

Press `Ctrl+C` to stop viewing logs.

### Restart the Application

```bash
sudo systemctl restart asfambot
```

### Stop the Application

```bash
sudo systemctl stop asfambot
```

### Start the Application

```bash
sudo systemctl start asfambot
```

### Check Application Status

```bash
sudo systemctl status asfambot
```

### Restart Nginx

```bash
sudo systemctl restart nginx
```

---

## 🔄 How to Update Your Application

When you make changes to your code locally:

### 1. Transfer Updated Files

From your **local machine**:

```bash
cd /Users/davuddemic/Repositories/AsFam/AsFamBot

# Transfer updated files
rsync -avz --exclude 'asfam_venv' --exclude '__pycache__' --exclude '*.pyc' --exclude '.DS_Store' \
  ./ administrator@185.178.195.50:/opt/asfambot/
```

### 2. Restart the Service

On your **server**:

```bash
ssh administrator@185.178.195.50
sudo systemctl restart asfambot
```

### 3. If Dependencies Changed

If you updated `requirements.txt`:

```bash
ssh administrator@185.178.195.50
cd /opt/asfambot
source venv/bin/activate
pip install -r requirements.txt
sudo systemctl restart asfambot
```

---

## 🐛 Troubleshooting

### Problem: Can't access the website

**Solution 1:** Check if services are running:

```bash
sudo systemctl status asfambot
sudo systemctl status nginx
```

If not running, start them:

```bash
sudo systemctl start asfambot
sudo systemctl start nginx
```

**Solution 2:** Check firewall:

```bash
sudo ufw status
```

If active, ensure port 80 is allowed:

```bash
sudo ufw allow 80/tcp
```

### Problem: Application crashes or won't start

**Check the logs:**

```bash
sudo journalctl -u asfambot -n 100
```

Look for error messages. Common issues:

- Missing dependencies: Re-run pip install
- Port already in use: Check what's using port 5000
- Permission errors: Check file ownership

**Try running manually to see errors:**

```bash
cd /opt/asfambot
source venv/bin/activate
python app.py
```

### Problem: Chromium/Selenium errors

**Reinstall Chromium:**

```bash
sudo apt remove chromium-browser chromium-chromedriver
sudo apt install chromium-browser chromium-chromedriver
```

### Problem: Upload fails

**Check permissions:**

```bash
sudo chmod -R 775 /opt/asfambot/uploads
sudo chown -R $USER:$USER /opt/asfambot/uploads
```

---

## 🔒 Security Recommendations (Optional but Recommended)

### 1. Set Up Firewall

```bash
# Allow only SSH and HTTP
sudo ufw allow 22/tcp    # SSH
sudo ufw allow 80/tcp    # HTTP
sudo ufw enable
```

### 2. Add HTTPS/SSL (If you have a domain name)

```bash
# Install certbot
sudo apt install certbot python3-certbot-nginx -y

# Get SSL certificate (replace yourdomain.com)
sudo certbot --nginx -d yourdomain.com
```

### 3. Secure Configuration

```bash
sudo chmod 600 /opt/asfambot/asfam_config.json
```

---

## 📞 Quick Command Reference

```bash
# View logs (real-time)
sudo journalctl -u asfambot -f

# View last 50 log lines
sudo journalctl -u asfambot -n 50

# Restart app
sudo systemctl restart asfambot

# Check app status
sudo systemctl status asfambot

# Restart Nginx
sudo systemctl restart nginx

# Check Nginx status
sudo systemctl status nginx

# View Nginx access log
sudo tail -f /var/log/nginx/access.log

# View Nginx error log
sudo tail -f /var/log/nginx/error.log

# Check server resources
free -h              # Memory
df -h               # Disk space
top                 # CPU and processes
```

---

## 🎓 Understanding the Setup

**How it works:**

1. **Flask App** runs on port 5000 (internal only)
2. **Nginx** listens on port 80 (public) and forwards requests to Flask
3. **Systemd** manages the Flask app (auto-start, auto-restart)
4. **Selenium** uses Chromium browser for web automation

**Benefits of this setup:**

- ✅ Automatic startup on server boot
- ✅ Automatic restart if application crashes
- ✅ Nginx handles SSL, compression, and static files
- ✅ Production-ready and reliable
- ✅ Easy to monitor and maintain

---

## 📚 Additional Resources

- Full documentation: `NON-DOCKER-DEPLOYMENT.md`
- Deployment script: `deploy-flask-server.sh`
- Application config: `asfam_config.json`

---

## ✅ Success Checklist

After deployment, verify:

- [ ] Can access http://185.178.195.50 in browser
- [ ] Web interface loads correctly
- [ ] Can upload an Excel file
- [ ] Automation runs successfully
- [ ] Logs show no errors: `sudo journalctl -u asfambot -n 50`
- [ ] Services are active: `sudo systemctl status asfambot nginx`

---

## 🆘 Need Help?

If you encounter issues:

1. **Check logs first:** `sudo journalctl -u asfambot -f`
2. **Verify services:** `sudo systemctl status asfambot nginx`
3. **Test Nginx config:** `sudo nginx -t`
4. **Check application manually:**
   ```bash
   cd /opt/asfambot
   source venv/bin/activate
   python app.py
   ```

---

**Happy Deploying! 🚀**
