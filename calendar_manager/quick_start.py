#!/usr/bin/env python3
"""
Quick Start Guide for Calendar Checker
"""

import os
import sys
from pathlib import Path


def print_header(text):
    """Print formatted header"""
    print("\n" + "="*70)
    print(f"  {text}")
    print("="*70 + "\n")


def check_prerequisites():
    """Check if setup prerequisites are met"""
    print_header("✅ Checking Prerequisites")
    
    checks = {
        "Python 3.7+": sys.version_info >= (3, 7),
        "credentials.json exists": os.path.exists('credentials.json'),
        "calendar_config.json exists": os.path.exists('calendar_config.json'),
    }
    
    all_good = True
    for check, result in checks.items():
        status = "✅" if result else "❌"
        print(f"{status} {check}")
        if not result:
            all_good = False
    
    return all_good


def main():
    """Run quick start guide"""
    
    print_header("📅 Calendar Checker - Quick Start Guide")
    
    print("""
This tool automates your Google Calendar monitoring:
- Sends daily summary at 7:00 AM with meeting insights
- Sends weekly summary every Friday at 5:00 PM
- Detects double bookings and scheduling conflicts
- Identifies your free time for deep work
""")
    
    # Step 1: Check prerequisites
    if not check_prerequisites():
        print_header("⚠️  Setup Required")
        print("""
Before running this tool, you need to:

1. Download Google Calendar API credentials:
   - Go to: https://console.cloud.google.com/
   - Create/select a project
   - Enable "Google Calendar API"
   - Create OAuth 2.0 credentials (Desktop app)
   - Download JSON and save as credentials.json

2. Run the setup script:
   python setup_calendar_checker.py

3. Get your Gmail app password:
   - Go to: https://myaccount.google.com/apppasswords
   - Generate password for "Calendar Checker"
""")
        return
    
    # Step 2: Test the system
    print_header("🧪 Test Your Setup")
    
    print("Ready to test? This will:")
    print("  1. Fetch today's meetings from Google Calendar")
    print("  2. Generate a summary email")
    print("  3. Send it to: matthew.fisher@takealot.com")
    
    response = input("\nProceed with test? (y/n): ").strip().lower()
    
    if response == 'y':
        print("\n⏳ Running test...\n")
        try:
            from calendar_checker import send_daily_summary, load_config
            config = load_config()
            send_daily_summary(config)
            print("✅ Test successful! Check your email.")
        except Exception as e:
            print(f"❌ Test failed: {e}")
            print("\nSee calendar_checker.log for details")
    
    # Step 3: Setup automation
    print_header("⏰ Setup Automation")
    
    print("""
To run this daily, choose an option:

1. Linux/Mac - Add to crontab:
   crontab -e
   # Add these lines:
   0 7 * * * python /path/to/calendar_checker.py daily
   0 17 * * 5 python /path/to/calendar_checker.py weekly

2. Windows - Use Task Scheduler:
   - Open Task Scheduler
   - Create task for 7 AM: python calendar_checker.py daily
   - Create task for Friday 5 PM: python calendar_checker.py weekly

3. Any OS - Use included scheduler:
   python scheduler.py
   # Runs in background and manages scheduling
""")
    
    use_scheduler = input("\nSetup built-in scheduler now? (y/n): ").strip().lower()
    
    if use_scheduler == 'y':
        print("""
To run the scheduler in the background:

Linux/Mac:
  nohup python scheduler.py > scheduler.log 2>&1 &

Windows (PowerShell):
  Start-Process python scheduler.py -NoNewWindow -RedirectStandardOutput scheduler.log

Or add to your startup scripts for automatic startup.
""")
    
    # Final instructions
    print_header("📋 Next Steps")
    
    print("""
1. ✅ Verify your setup is working
2. ⏰ Choose and setup your automation method
3. 📧 Check your email for the first summary
4. 📊 Customize calendar_config.json if needed:
   - Change summary times
   - Adjust double-booking threshold
   - Toggle free time blocks
5. 🔍 Monitor logs for any issues:
   tail -f calendar_checker.log
""")
    
    print_header("📊 Configuration Options")
    
    try:
        import json
        with open('calendar_config.json', 'r') as f:
            config = json.load(f)
        
        print("Current settings:")
        print(f"  Email: {config.get('email')}")
        print(f"  Daily summary: {config.get('daily_summary_time')}")
        print(f"  Weekly summary: {config.get('weekly_summary_day')} at {config.get('weekly_summary_time')}")
        print(f"  Double booking threshold: {config.get('double_booking_threshold_minutes')} minutes")
        
        modify = input("\nModify settings? (y/n): ").strip().lower()
        if modify == 'y':
            print("Edit calendar_config.json and restart")
    except:
        pass
    
    print_header("✨ All Done!")
    print("""
Your Calendar Checker is ready to keep you organized!

Questions? Check:
- CALENDAR_CHECKER_README.md for full documentation
- calendar_checker.log for error details
- calendar_config.json for settings

Happy scheduling! 📅
""")


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Exiting...")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        raise
