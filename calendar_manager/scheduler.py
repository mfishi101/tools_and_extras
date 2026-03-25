#!/usr/bin/env python3
"""
Scheduler for Calendar Checker
Runs daily and weekly summaries on a schedule
"""

import schedule
import time
import logging
import json
import os
from datetime import datetime
from calendar_checker import send_daily_summary, send_weekly_summary, load_config

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('scheduler.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class CalendarScheduler:
    """Manages scheduled calendar tasks"""
    
    def __init__(self):
        self.config = load_config()
        self.setup_schedule()
    
    def setup_schedule(self):
        """Setup scheduled tasks"""
        daily_time = self.config.get('daily_summary_time', '07:00')
        weekly_day = self.config.get('weekly_summary_day', 'Friday')
        weekly_time = self.config.get('weekly_summary_time', '17:00')
        
        # Schedule daily summary
        schedule.every().day.at(daily_time).do(self.run_daily_summary)
        logger.info(f"Daily summary scheduled at {daily_time}")
        
        # Schedule weekly summary
        schedule.every().week(weekly_day.lower()).at(weekly_time).do(self.run_weekly_summary)
        logger.info(f"Weekly summary scheduled for {weekly_day} at {weekly_time}")
    
    def run_daily_summary(self):
        """Run daily summary task"""
        logger.info("Running daily summary...")
        try:
            send_daily_summary(self.config)
            logger.info("Daily summary completed successfully")
        except Exception as e:
            logger.error(f"Failed to run daily summary: {e}")
    
    def run_weekly_summary(self):
        """Run weekly summary task"""
        logger.info("Running weekly summary...")
        try:
            send_weekly_summary(self.config)
            logger.info("Weekly summary completed successfully")
        except Exception as e:
            logger.error(f"Failed to run weekly summary: {e}")
    
    def start(self):
        """Start the scheduler"""
        logger.info("Calendar Scheduler started")
        print("\n📅 Calendar Scheduler is running...")
        print(f"Daily summary: {self.config.get('daily_summary_time', '07:00')}")
        print(f"Weekly summary: {self.config.get('weekly_summary_day', 'Friday')} at {self.config.get('weekly_summary_time', '17:00')}")
        print("\nPress Ctrl+C to stop\n")
        
        try:
            while True:
                schedule.run_pending()
                time.sleep(60)  # Check every minute
        except KeyboardInterrupt:
            logger.info("Scheduler stopped")
            print("\n\n📅 Scheduler stopped")


if __name__ == '__main__':
    try:
        scheduler = CalendarScheduler()
        scheduler.start()
    except FileNotFoundError as e:
        print(f"Error: {e}")
        print("Please run setup_calendar_checker.py first")
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        raise
