#!/usr/bin/env python3
"""
Setup script for Calendar Checker
Configures Google Calendar API credentials and email settings
"""

import os
import json
import subprocess
from pathlib import Path

CONFIG_FILE = 'calendar_config.json'
CREDENTIALS_FILE = 'credentials.json'


def create_config():
    """Create configuration file"""
    print("\n" + "="*60)
    print("📅 Calendar Checker Setup")
    print("="*60 + "\n")
    
    config = {}
    
    # Email configuration
    print("📧 Email Configuration")
    config['email'] = input("Enter your email address: ").strip()
    config['gmail_app_password'] = input("Enter your Gmail App Password: ").strip()
    
    # Scheduling
    print("\n⏰ Scheduling Configuration")
    config['daily_summary_time'] = input("Daily summary time (HH:MM, default 07:00): ").strip() or "07:00"
    config['weekly_summary_day'] = input("Weekly summary day (default Friday): ").strip() or "Friday"
    config['weekly_summary_time'] = input("Weekly summary time (HH:MM, default 17:00): ").strip() or "17:00"
    
    # Email preferences
    print("\n📌 Additional Preferences")
    config['include_free_blocks'] = input("Include free time blocks in summary? (y/n, default y): ").strip().lower() != 'n'
    config['double_booking_threshold_minutes'] = int(
        input("Double booking threshold in minutes (default 15): ").strip() or "15"
    )
    
    # Save configuration
    with open(CONFIG_FILE, 'w') as f:
        json.dump(config, f, indent=4)
    
    print(f"\n✅ Configuration saved to {CONFIG_FILE}")
    return config


def setup_google_credentials():
    """Guide user to set up Google Calendar API credentials"""
    print("\n" + "="*60)
    print("🔐 Google Calendar API Setup")
    print("="*60 + "\n")
    
    print("""
This tool requires Google Calendar API credentials. Follow these steps:

1. Go to Google Cloud Console: https://console.cloud.google.com/
2. Create a new project or select an existing one
3. Enable the Google Calendar API (search for "Calendar API" in APIs)
4. Create OAuth 2.0 credentials:
   - Click "Create Credentials" → "OAuth 2.0 Client ID"
   - Choose "Desktop application"
   - Download the JSON file and save it as 'credentials.json' in this directory
5. The tool will request access when you first run it

Or enter the path to your credentials file:
    """)
    
    credentials_path = input("Path to credentials.json (press Enter if in current directory): ").strip()
    
    if credentials_path:
        if os.path.exists(credentials_path):
            # Copy to current directory
            with open(credentials_path, 'r') as src:
                with open(CREDENTIALS_FILE, 'w') as dst:
                    dst.write(src.read())
            print(f"✅ Credentials file copied to {CREDENTIALS_FILE}")
        else:
            print(f"❌ File not found: {credentials_path}")
            return False
    else:
        if os.path.exists(CREDENTIALS_FILE):
            print(f"✅ Found {CREDENTIALS_FILE}")
        else:
            print(f"❌ {CREDENTIALS_FILE} not found in current directory")
            print("   Please download it from Google Cloud Console first")
            return False
    
    return True


def install_dependencies():
    """Install required Python packages"""
    print("\n" + "="*60)
    print("📦 Installing Dependencies")
    print("="*60 + "\n")
    
    requirements = [
        'google-auth-oauthlib',
        'google-auth-httplib2',
        'google-api-python-client',
        'pytz',
        'schedule'
    ]
    
    try:
        for package in requirements:
            print(f"Installing {package}...")
            subprocess.check_call(['pip', 'install', package])
        
        print("\n✅ All dependencies installed")
        return True
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Failed to install dependencies: {e}")
        return False


def setup_scheduler():
    """Guide user to set up automated scheduling"""
    print("\n" + "="*60)
    print("⏰ Automated Scheduling Setup")
    print("="*60 + "\n")
    
    print("""
To automate daily and weekly summaries, you have two options:

Option 1: Linux/Mac - Use cron:
  Run 'crontab -e' and add:
  0 7 * * * /path/to/python /path/to/calendar_checker.py daily
  0 17 * * 5 /path/to/python /path/to/calendar_checker.py weekly

Option 2: Windows - Use Task Scheduler:
  1. Open Task Scheduler
  2. Create new task
  3. Set triggers:
     - Daily at 7:00 AM: python calendar_checker.py daily
     - Friday at 5:00 PM: python calendar_checker.py weekly
  4. Action: Start program → python.exe with arguments

Option 3: Use the included scheduler script:
  Run 'python scheduler.py' in the background
    """)
    
    input("Press Enter when you've set up your scheduler or plan to do it later...")


def main():
    """Run setup"""
    try:
        # Install dependencies
        if not install_dependencies():
            return
        
        # Setup Google credentials
        if not setup_google_credentials():
            return
        
        # Create configuration
        create_config()
        
        # Setup scheduler
        setup_scheduler()
        
        print("\n" + "="*60)
        print("✅ Setup Complete!")
        print("="*60)
        print("""
Next steps:
1. Run 'python calendar_checker.py daily' to test daily summary
2. Run 'python calendar_checker.py weekly' to test weekly summary
3. Set up automated scheduling (see instructions above)
4. Check calendar_checker.log for any issues
        """)
        
    except KeyboardInterrupt:
        print("\n\n❌ Setup cancelled")
    except Exception as e:
        print(f"\n❌ Setup failed: {e}")
        raise


if __name__ == '__main__':
    main()
