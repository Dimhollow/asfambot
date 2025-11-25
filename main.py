#!/usr/bin/env python3
"""
AsFam Automation System
Main launcher script for the AsFam data entry automation
"""

import os
import sys
from config_manager import setup_configuration, ConfigManager
from excel_processor import ExcelProcessor, select_excel_file
from asfam_automation import run_automation


def print_banner():
    """Print the application banner"""
    banner = """
╔══════════════════════════════════════════════════════════════╗
║                   AsFam Automation System                    ║
║                    Automated Data Entry                     ║
╚══════════════════════════════════════════════════════════════╝
    """
    print(banner)


def main_menu():
    """Display the main menu and handle user choices"""
    while True:
        print("\n" + "="*50)
        print("MAIN MENU")
        print("="*50)
        print("1. Configure Settings")
        print("2. Test Excel Processing")
        print("3. Run Automation")
        print("4. Check Configuration Status")
        print("5. Exit")
        print("="*50)
        
        choice = input("\nSelect an option (1-5): ").strip()
        
        if choice == "1":
            configure_settings()
        elif choice == "2":
            test_excel_processing()
        elif choice == "3":
            run_full_automation()
        elif choice == "4":
            check_configuration_status()
        elif choice == "5":
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Please select 1-5.")


def configure_settings():
    """Configure website URL and user credentials"""
    print("\n" + "="*50)
    print("CONFIGURATION SETUP")
    print("="*50)
    setup_configuration()


def test_excel_processing():
    """Test Excel file processing without running automation"""
    print("\n" + "="*50)
    print("EXCEL PROCESSING TEST")
    print("="*50)
    
    processor = ExcelProcessor()
    file_path = select_excel_file()
    
    if file_path:
        if processor.load_excel_file(file_path):
            processor.print_summary()
            
            # Show detailed patient information
            show_details = input("\nShow detailed patient information? (y/N): ").lower().strip()
            if show_details == 'y':
                print("\n" + "-"*30)
                print("DETAILED PATIENT DATA")
                print("-"*30)
                for i, patient in enumerate(processor.get_all_patients(), 1):
                    print(f"\n{i}. {patient['name']} (Tariff: {patient['tariff'].upper()})")
                    print(f"   Patient Number: {patient['patient_number']}")
                    print(f"   Days with data: {len(patient['daily_data'])}")
                    if patient['daily_data']:
                        print(f"   Data: {patient['daily_data']}")
        else:
            print("Failed to load Excel file.")
    else:
        print("No file selected.")


def run_full_automation():
    """Run the complete automation process"""
    print("\n" + "="*50)
    print("RUNNING AUTOMATION")
    print("="*50)
    
    # Check configuration
    config = ConfigManager()
    if not config.is_configured():
        print("Configuration is incomplete. Please run 'Configure Settings' first.")
        return
    
    # Confirm with user
    print("\nWARNING: This will start the automation process.")
    print("Make sure:")
    print("  - You have a stable internet connection")
    print("  - The website is accessible")
    print("  - You have the correct Excel file ready")
    
    confirm = input("\nDo you want to continue? (y/N): ").lower().strip()
    if confirm != 'y':
        print("Automation cancelled.")
        return
    
    # Run automation
    try:
        run_automation()
    except KeyboardInterrupt:
        print("\nAutomation interrupted by user.")
    except Exception as e:
        print(f"\nAutomation failed with error: {e}")
        print("Check the log file 'asfam_automation.log' for details.")


def check_configuration_status():
    """Display current configuration status"""
    print("\n" + "="*50)
    print("CONFIGURATION STATUS")
    print("="*50)
    
    config = ConfigManager()
    status = config.get_config_status()
    
    print(f"Website URL: {'✓ SET' if status['website_url'] else '✗ NOT SET'}")
    if status['website_url']:
        print(f"  URL: {config.get_website_url()}")
    
    print(f"Tariff A Credentials: {'✓ SET' if status['user_creds_a'] else '✗ NOT SET'}")
    if status['user_creds_a']:
        creds_a = config.get_user_creds_a()
        print(f"  Username: {creds_a['username']}")
    
    print(f"Tariffs B/C Credentials: {'✓ SET' if status['user_creds_bc'] else '✗ NOT SET'}")
    if status['user_creds_bc']:
        creds_bc = config.get_user_creds_bc()
        print(f"  Username: {creds_bc['username']}")
    
    print(f"\nOverall Status: {'✓ FULLY CONFIGURED' if status['is_fully_configured'] else '✗ INCOMPLETE'}")
    
    if not status['is_fully_configured']:
        print("\nTo complete configuration, select option 1 from the main menu.")


def check_environment():
    """Check if the virtual environment is activated"""
    if not hasattr(sys, 'real_prefix') and not (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
        print("WARNING: Virtual environment may not be activated.")
        print("Please activate the virtual environment with:")
        print("  source asfam_venv/bin/activate")
        print("Or run the script using:")
        print("  ./asfam_venv/bin/python main.py")
        print()
        
        continue_anyway = input("Continue anyway? (y/N): ").lower().strip()
        if continue_anyway != 'y':
            print("Exiting...")
            sys.exit(1)


if __name__ == "__main__":
    # Check if we're in the virtual environment
    check_environment()
    
    # Print banner and start main menu
    print_banner()
    main_menu()
