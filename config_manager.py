import json
import os
from typing import Dict, Optional

CONFIG_FILE = "asfam_config.json"

class ConfigManager:
    def __init__(self):
        self.config_file = CONFIG_FILE
        self.config = self._load_config()
    
    def _load_config(self) -> Dict:
        """Load configuration from file or create default"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, FileNotFoundError):
                return self._create_default_config()
        else:
            return self._create_default_config()
    
    def _create_default_config(self) -> Dict:
        """Create default configuration structure"""
        return {
            "website_url": "",
            "user_creds_a": {"username": "", "password": ""},
            "user_creds_bc": {"username": "", "password": ""},
            "is_configured": False
        }
    
    def save_config(self):
        """Save configuration to file"""
        with open(self.config_file, 'w', encoding='utf-8') as f:
            json.dump(self.config, f, indent=4, ensure_ascii=False)
    
    def get_website_url(self) -> str:
        """Get website URL"""
        return self.config.get("website_url", "")
    
    def set_website_url(self, url: str):
        """Set website URL"""
        self.config["website_url"] = url
        self.save_config()
    
    def get_user_creds_a(self) -> Dict[str, str]:
        """Get user credentials for tariff A"""
        return self.config.get("user_creds_a", {"username": "", "password": ""})
    
    def set_user_creds_a(self, username: str, password: str):
        """Set user credentials for tariff A"""
        self.config["user_creds_a"] = {"username": username, "password": password}
        self.save_config()
    
    def get_user_creds_bc(self) -> Dict[str, str]:
        """Get user credentials for tariffs B and C"""
        return self.config.get("user_creds_bc", {"username": "", "password": ""})
    
    def set_user_creds_bc(self, username: str, password: str):
        """Set user credentials for tariffs B and C"""
        self.config["user_creds_bc"] = {"username": username, "password": password}
        self.save_config()
    
    def is_configured(self) -> bool:
        """Check if all required configurations are set"""
        url = self.get_website_url()
        creds_a = self.get_user_creds_a()
        creds_bc = self.get_user_creds_bc()
        
        return (url and 
                creds_a.get("username") and creds_a.get("password") and
                creds_bc.get("username") and creds_bc.get("password"))
    
    def get_config_status(self) -> Dict:
        """Get current configuration status"""
        return {
            "website_url": bool(self.get_website_url()),
            "user_creds_a": bool(self.get_user_creds_a().get("username")),
            "user_creds_bc": bool(self.get_user_creds_bc().get("username")),
            "is_fully_configured": self.is_configured()
        }


def setup_configuration():
    """Interactive configuration setup"""
    config = ConfigManager()
    
    print("=== AsFam Automation Configuration ===")
    print()
    
    # Website URL
    current_url = config.get_website_url()
    if current_url:
        print(f"Current website URL: {current_url}")
        change = input("Do you want to change the website URL? (y/N): ").lower().strip()
        if change == 'y':
            new_url = input("Enter new website URL: ").strip()
            if new_url:
                config.set_website_url(new_url)
    else:
        url = input("Enter website URL (e.g., https://asfam.verua.ch): ").strip()
        if url:
            config.set_website_url(url)
    
    print()
    
    # User credentials for tariff A
    current_creds_a = config.get_user_creds_a()
    if current_creds_a.get("username"):
        print(f"Current user for tariff A: {current_creds_a['username']}")
        change = input("Do you want to change tariff A credentials? (y/N): ").lower().strip()
        if change == 'y':
            username = input("Enter username for tariff A: ").strip()
            password = input("Enter password for tariff A: ").strip()
            if username and password:
                config.set_user_creds_a(username, password)
    else:
        print("=== Tariff A User Credentials ===")
        username = input("Enter username for tariff A: ").strip()
        password = input("Enter password for tariff A: ").strip()
        if username and password:
            config.set_user_creds_a(username, password)
    
    print()
    
    # User credentials for tariffs B and C
    current_creds_bc = config.get_user_creds_bc()
    if current_creds_bc.get("username"):
        print(f"Current user for tariffs B/C: {current_creds_bc['username']}")
        change = input("Do you want to change tariffs B/C credentials? (y/N): ").lower().strip()
        if change == 'y':
            username = input("Enter username for tariffs B/C: ").strip()
            password = input("Enter password for tariffs B/C: ").strip()
            if username and password:
                config.set_user_creds_bc(username, password)
    else:
        print("=== Tariffs B/C User Credentials ===")
        username = input("Enter username for tariffs B/C: ").strip()
        password = input("Enter password for tariffs B/C: ").strip()
        if username and password:
            config.set_user_creds_bc(username, password)
    
    print()
    
    # Show final configuration status
    status = config.get_config_status()
    print("=== Configuration Status ===")
    print(f"Website URL: {'✓' if status['website_url'] else '✗'}")
    print(f"Tariff A credentials: {'✓' if status['user_creds_a'] else '✗'}")
    print(f"Tariffs B/C credentials: {'✓' if status['user_creds_bc'] else '✗'}")
    print(f"Fully configured: {'✓' if status['is_fully_configured'] else '✗'}")
    
    if status['is_fully_configured']:
        print("\nConfiguration is complete! You can now run the automation.")
    else:
        print("\nConfiguration is incomplete. Please run setup again to complete the configuration.")
    
    return config


if __name__ == "__main__":
    setup_configuration()
