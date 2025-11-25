# Quick Start - Deploy from MacBook to Ubuntu Server

Follow these steps to deploy AsFamBot to your Ubuntu server.

## Step 1: Deploy from Your MacBook

Open Terminal on your MacBook and run:

```bash
# Make the deployment script executable
chmod +x deploy-to-server.sh

# Run the deployment script
./deploy-to-server.sh
```

**When prompted for password, enter:** `LKP3ys4Q$`

The script will:

1. Copy all project files to your Ubuntu server
2. Connect you to the server automatically

## Step 2: On the Ubuntu Server

Once connected to the server, run these commands:

```bash
# Navigate to project directory
cd /home/administrator/asfambot

# Install Docker (if not already installed)
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo apt install docker-compose -y
sudo usermod -aG docker $USER

# You may need to logout and login again for docker group to take effect
# If so, run: exit
# Then reconnect: ssh administrator@185.178.195.50
# Then cd back: cd /home/administrator/asfambot

# Run setup script to create directories
chmod +x setup.sh
./setup.sh

# Edit nginx config with your actual domain
nano nginx/nginx.conf
# Replace all instances of "domain.ch" with your actual domain
# Press Ctrl+X, then Y, then Enter to save

# Build and start all services
docker-compose build
docker-compose up -d

# Check if everything is running
docker-compose ps

# View logs
docker-compose logs -f
```

## Step 3: Configure Each Location

You need to edit the configuration file for each location with their specific credentials:

```bash
# Edit location 1 config
nano data/location1/asfam_config.json

# Add credentials like:
# {
#     "website_url": "https://your-asfam-website.com",
#     "user_creds_a": {
#         "username": "user_a_for_location1",
#         "password": "password_here"
#     },
#     "user_creds_bc": {
#         "username": "user_bc_for_location1",
#         "password": "password_here"
#     }
# }

# Repeat for all 7 locations:
nano data/location2/asfam_config.json
nano data/location3/asfam_config.json
nano data/location4/asfam_config.json
nano data/location5/asfam_config.json
nano data/location6/asfam_config.json
nano data/location7/asfam_config.json

# After editing configs, restart services
docker-compose restart
```

## Step 4: Setup DNS

Point your domain names to your server IP (185.178.195.50):

- location1.yourdomain.ch → 185.178.195.50
- location2.yourdomain.ch → 185.178.195.50
- location3.yourdomain.ch → 185.178.195.50
- location4.yourdomain.ch → 185.178.195.50
- location5.yourdomain.ch → 185.178.195.50
- location6.yourdomain.ch → 185.178.195.50
- location7.yourdomain.ch → 185.178.195.50

## Step 5: Access Your Applications

Once DNS is configured, access each location at:

- http://location1.yourdomain.ch
- http://location2.yourdomain.ch
- http://location3.yourdomain.ch
- etc.

## Useful Commands

```bash
# View logs for all services
docker-compose logs -f

# View logs for specific location
docker-compose logs -f location1

# Restart all services
docker-compose restart

# Restart specific location
docker-compose restart location1

# Stop all services
docker-compose down

# Update application (after making changes)
docker-compose build
docker-compose up -d

# Check running containers
docker-compose ps

# Check system resources
docker stats
```

## Troubleshooting

### If deployment script fails

Run manually:

```bash
# From your MacBook
rsync -avz --exclude 'asfam_venv' --exclude '__pycache__' --exclude '*.pyc' ./ administrator@185.178.195.50:/home/administrator/asfambot/
ssh administrator@185.178.195.50
```

### If Docker commands require sudo

```bash
# Add your user to docker group
sudo usermod -aG docker $USER
# Then logout and login again
exit
ssh administrator@185.178.195.50
```

### To check if services are accessible

```bash
# Test from server
curl http://localhost:5001
curl http://localhost:5002
# etc.
```

## Need Help?

See DEPLOYMENT.md for detailed documentation.
