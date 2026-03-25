#!/usr/bin/env python3
"""
Google Calendar Scraper - Daily and Weekly Meeting Summary Tool
Monitors meeting hours, detects double bookings, and sends email summaries
"""

import os
import json
import pickle
from datetime import datetime, timedelta, time
from pathlib import Path
import pytz

from google.auth.transport.requests import Request
from google.oauth2.service_account import Credentials
from google.oauth2 import service_account
from google.auth.oauthlib.flow import InstalledAppFlow
from google.api_client import build
from googleapiclient.errors import HttpError

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

import logging
from typing import List, Dict, Tuple, Optional

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('calendar_checker.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Configuration
CONFIG_FILE = 'calendar_config.json'
CREDENTIALS_FILE = 'credentials.json'
TOKEN_FILE = 'token.pickle'
SCOPES = ['https://www.googleapis.com/auth/calendar.readonly']

# Thresholds
DOUBLE_BOOKING_THRESHOLD_MINUTES = 15


class CalendarEvent:
    """Represents a calendar event"""
    
    def __init__(self, event_dict: Dict):
        self.event_dict = event_dict
        self.summary = event_dict.get('summary', 'No Title')
        self.start_str = event_dict.get('start', {}).get('dateTime') or event_dict.get('start', {}).get('date')
        self.end_str = event_dict.get('end', {}).get('dateTime') or event_dict.get('end', {}).get('date')
        self.organizer = event_dict.get('organizer', {}).get('email', 'Unknown')
        self.attendees = [a.get('email') for a in event_dict.get('attendees', [])]
        self.accepted = event_dict.get('attendees', [{}])[0].get('responseStatus', 'needsAction') == 'accepted'
        
    @property
    def start(self) -> datetime:
        """Parse start datetime"""
        return self._parse_datetime(self.start_str)
    
    @property
    def end(self) -> datetime:
        """Parse end datetime"""
        return self._parse_datetime(self.end_str)
    
    @property
    def duration_minutes(self) -> float:
        """Duration in minutes"""
        if self.start and self.end:
            return (self.end - self.start).total_seconds() / 60
        return 0
    
    def _parse_datetime(self, dt_str: str) -> Optional[datetime]:
        """Parse ISO format datetime string"""
        if not dt_str:
            return None
        try:
            # Handle both datetime and date formats
            if 'T' in dt_str:
                return datetime.fromisoformat(dt_str.replace('Z', '+00:00'))
            else:
                return datetime.fromisoformat(dt_str)
        except:
            return None
    
    def overlaps_with(self, other: 'CalendarEvent') -> Tuple[bool, float]:
        """
        Check if this event overlaps with another event
        Returns: (is_overlapping, overlap_minutes)
        """
        if not (self.start and self.end and other.start and other.end):
            return False, 0
        
        overlap_start = max(self.start, other.start)
        overlap_end = min(self.end, other.end)
        
        if overlap_start < overlap_end:
            overlap_minutes = (overlap_end - overlap_start).total_seconds() / 60
            return True, overlap_minutes
        return False, 0


class GoogleCalendarAPI:
    """Handles Google Calendar API interactions"""
    
    def __init__(self):
        self.service = None
        self._authenticate()
    
    def _authenticate(self):
        """Authenticate with Google Calendar API"""
        try:
            if os.path.exists(TOKEN_FILE):
                with open(TOKEN_FILE, 'rb') as token:
                    creds = pickle.load(token)
                if creds and creds.valid:
                    self.service = build('calendar', 'v3', credentials=creds)
                    logger.info("Using cached credentials")
                    return
            
            if os.path.exists(CREDENTIALS_FILE):
                flow = InstalledAppFlow.from_client_secrets_file(
                    CREDENTIALS_FILE, SCOPES)
                creds = flow.run_local_server(port=0)
                
                with open(TOKEN_FILE, 'wb') as token:
                    pickle.dump(creds, token)
                
                self.service = build('calendar', 'v3', credentials=creds)
                logger.info("Successfully authenticated with Google Calendar")
            else:
                raise FileNotFoundError(
                    f"{CREDENTIALS_FILE} not found. Download from Google Cloud Console.")
        except Exception as e:
            logger.error(f"Authentication failed: {e}")
            raise
    
    def get_events(self, date: datetime, calendar_id: str = 'primary') -> List[CalendarEvent]:
        """Get all events for a specific date"""
        try:
            start_of_day = datetime.combine(date.date(), time.min)
            end_of_day = datetime.combine(date.date(), time.max)
            
            events_result = self.service.events().list(
                calendarId=calendar_id,
                timeMin=start_of_day.isoformat() + 'Z',
                timeMax=end_of_day.isoformat() + 'Z',
                singleEvents=True,
                orderBy='startTime'
            ).execute()
            
            events = events_result.get('items', [])
            return [CalendarEvent(event) for event in events]
        except HttpError as error:
            logger.error(f"API Error: {error}")
            return []
    
    def get_events_range(self, start: datetime, end: datetime, 
                        calendar_id: str = 'primary') -> List[CalendarEvent]:
        """Get all events within a date range"""
        try:
            events_result = self.service.events().list(
                calendarId=calendar_id,
                timeMin=start.isoformat() + 'Z',
                timeMax=end.isoformat() + 'Z',
                singleEvents=True,
                orderBy='startTime'
            ).execute()
            
            events = events_result.get('items', [])
            return [CalendarEvent(event) for event in events]
        except HttpError as error:
            logger.error(f"API Error: {error}")
            return []


class MeetingSummary:
    """Analyzes meetings and generates summaries"""
    
    def __init__(self, events: List[CalendarEvent]):
        self.events = events
    
    def get_total_meeting_hours(self) -> float:
        """Calculate total meeting hours for the day"""
        total_minutes = sum(event.duration_minutes for event in self.events)
        return total_minutes / 60
    
    def get_double_bookings(self) -> List[Dict]:
        """Detect double bookings (overlapping events)"""
        double_bookings = []
        checked_pairs = set()
        
        for i, event1 in enumerate(self.events):
            for j, event2 in enumerate(self.events):
                if i < j:
                    pair_key = tuple(sorted([i, j]))
                    if pair_key not in checked_pairs:
                        overlaps, overlap_minutes = event1.overlaps_with(event2)
                        if overlaps and overlap_minutes >= DOUBLE_BOOKING_THRESHOLD_MINUTES:
                            double_bookings.append({
                                'event1': event1.summary,
                                'event2': event2.summary,
                                'overlap_minutes': overlap_minutes,
                                'time_slot': f"{event1.start.strftime('%H:%M')} - {event1.end.strftime('%H:%M')}"
                            })
                            checked_pairs.add(pair_key)
        
        return double_bookings
    
    def get_back_to_back_meetings(self) -> List[Dict]:
        """Find back-to-back meetings with minimal breaks"""
        back_to_back = []
        
        for i in range(len(self.events) - 1):
            current = self.events[i]
            next_event = self.events[i + 1]
            
            if current.end and next_event.start:
                gap_minutes = (next_event.start - current.end).total_seconds() / 60
                if 0 <= gap_minutes <= 15:
                    back_to_back.append({
                        'event1': current.summary,
                        'event2': next_event.summary,
                        'gap_minutes': gap_minutes
                    })
        
        return back_to_back
    
    def get_free_blocks(self) -> List[Dict]:
        """Find blocks of free time in the day"""
        if not self.events:
            return []
        
        free_blocks = []
        work_start = time(9, 0)  # 9 AM
        work_end = time(17, 0)   # 5 PM
        
        current_time = datetime.combine(self.events[0].start.date(), work_start)
        end_time = datetime.combine(self.events[0].start.date(), work_end)
        
        for event in sorted(self.events, key=lambda e: e.start):
            if event.start > current_time:
                free_minutes = (event.start - current_time).total_seconds() / 60
                if free_minutes >= 15:  # Only show blocks >= 15 minutes
                    free_blocks.append({
                        'start': current_time.strftime('%H:%M'),
                        'end': event.start.strftime('%H:%M'),
                        'duration_minutes': free_minutes
                    })
            current_time = max(current_time, event.end)
        
        # Check end of day
        if current_time < end_time:
            free_minutes = (end_time - current_time).total_seconds() / 60
            if free_minutes >= 15:
                free_blocks.append({
                    'start': current_time.strftime('%H:%M'),
                    'end': end_time.strftime('%H:%M'),
                    'duration_minutes': free_minutes
                })
        
        return free_blocks
    
    def get_meetings_by_organizer(self) -> Dict[str, int]:
        """Count meetings by organizer"""
        organizers = {}
        for event in self.events:
            organizer = event.organizer
            organizers[organizer] = organizers.get(organizer, 0) + 1
        return organizers


class EmailSender:
    """Handles email delivery"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.sender_email = config.get('email')
        self.app_password = config.get('gmail_app_password')
        self.smtp_server = "smtp.gmail.com"
        self.smtp_port = 587
    
    def send_email(self, recipient: str, subject: str, html_body: str):
        """Send email via Gmail SMTP"""
        try:
            message = MIMEMultipart("alternative")
            message["Subject"] = subject
            message["From"] = self.sender_email
            message["To"] = recipient
            
            # Attach HTML body
            message.attach(MIMEText(html_body, "html"))
            
            # Send via Gmail SMTP
            with smtplib.SMTP_SSL(self.smtp_server, 465) as server:
                server.login(self.sender_email, self.app_password)
                server.sendmail(self.sender_email, recipient, message.as_string())
            
            logger.info(f"Email sent to {recipient}: {subject}")
            return True
        except Exception as e:
            logger.error(f"Failed to send email: {e}")
            return False
    
    def generate_daily_html(self, date: datetime, summary: MeetingSummary) -> str:
        """Generate HTML for daily meeting summary"""
        date_str = date.strftime('%A, %B %d, %Y')
        total_hours = summary.get_total_meeting_hours()
        double_bookings = summary.get_double_bookings()
        back_to_back = summary.get_back_to_back_meetings()
        free_blocks = summary.get_free_blocks()
        meetings_by_org = summary.get_meetings_by_organizer()
        
        html = f"""
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; color: #333; }}
                .container {{ max-width: 800px; margin: 0 auto; padding: 20px; }}
                .header {{ background-color: #1f73e6; color: white; padding: 20px; border-radius: 5px; }}
                .section {{ margin-top: 20px; padding: 15px; background-color: #f5f5f5; border-radius: 5px; }}
                .section h3 {{ margin-top: 0; color: #1f73e6; }}
                .alert {{ background-color: #fff3cd; border-left: 4px solid #ffc107; padding: 12px; margin: 10px 0; }}
                .success {{ background-color: #d4edda; border-left: 4px solid #28a745; padding: 12px; margin: 10px 0; }}
                .danger {{ background-color: #f8d7da; border-left: 4px solid #dc3545; padding: 12px; margin: 10px 0; }}
                table {{ width: 100%; border-collapse: collapse; margin: 10px 0; }}
                th, td {{ padding: 10px; text-align: left; border-bottom: 1px solid #ddd; }}
                th {{ background-color: #e9ecef; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>📅 Daily Meeting Summary</h1>
                    <p>{date_str}</p>
                </div>
                
                <div class="section">
                    <h3>⏱️ Meeting Hours</h3>
                    <p><strong>{total_hours:.1f} hours</strong> in meetings today</p>
                    <p>{len(summary.events)} total meetings scheduled</p>
                </div>
        """
        
        if double_bookings:
            html += f"""
                <div class="section danger">
                    <h3>⚠️ Double Bookings Detected</h3>
                    <p>You have {len(double_bookings)} overlapping meeting(s):</p>
                    <table>
                        <tr><th>Meeting 1</th><th>Meeting 2</th><th>Overlap</th><th>Time</th></tr>
            """
            for db in double_bookings:
                html += f"""
                        <tr>
                            <td>{db['event1']}</td>
                            <td>{db['event2']}</td>
                            <td>{db['overlap_minutes']:.0f} min</td>
                            <td>{db['time_slot']}</td>
                        </tr>
                """
            html += "</table></div>"
        
        if back_to_back:
            html += f"""
                <div class="section alert">
                    <h3>🔗 Back-to-Back Meetings</h3>
                    <p>{len(back_to_back)} meeting group(s) with minimal breaks:</p>
                    <table>
                        <tr><th>Meeting 1</th><th>Meeting 2</th><th>Gap</th></tr>
            """
            for b2b in back_to_back:
                html += f"""
                        <tr>
                            <td>{b2b['event1']}</td>
                            <td>{b2b['event2']}</td>
                            <td>{b2b['gap_minutes']:.0f} min</td>
                        </tr>
                """
            html += "</table></div>"
        
        if free_blocks:
            html += f"""
                <div class="section success">
                    <h3>✨ Free Time Blocks</h3>
                    <p>Available blocks of {DOUBLE_BOOKING_THRESHOLD_MINUTES}+ minutes:</p>
                    <table>
                        <tr><th>Start</th><th>End</th><th>Duration</th></tr>
            """
            for block in free_blocks:
                html += f"""
                        <tr>
                            <td>{block['start']}</td>
                            <td>{block['end']}</td>
                            <td>{block['duration_minutes']:.0f} min</td>
                        </tr>
                """
            html += "</table></div>"
        
        html += f"""
                <div class="section">
                    <h3>📊 Meetings by Organizer</h3>
                    <table>
                        <tr><th>Organizer</th><th>Count</th></tr>
        """
        for org, count in sorted(meetings_by_org.items(), key=lambda x: x[1], reverse=True):
            html += f"""
                        <tr><td>{org}</td><td>{count}</td></tr>
            """
        html += """
                    </table>
                </div>
            </div>
        </body>
        </html>
        """
        return html
    
    def generate_weekly_html(self, start_date: datetime, summaries: Dict[str, MeetingSummary]) -> str:
        """Generate HTML for weekly summary"""
        end_date = start_date + timedelta(days=4)  # Friday
        
        total_hours = sum(s.get_total_meeting_hours() for s in summaries.values())
        total_meetings = sum(len(s.events) for s in summaries.values())
        
        html = f"""
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; color: #333; }}
                .container {{ max-width: 800px; margin: 0 auto; padding: 20px; }}
                .header {{ background-color: #1f73e6; color: white; padding: 20px; border-radius: 5px; }}
                .section {{ margin-top: 20px; padding: 15px; background-color: #f5f5f5; border-radius: 5px; }}
                .section h3 {{ margin-top: 0; color: #1f73e6; }}
                table {{ width: 100%; border-collapse: collapse; margin: 10px 0; }}
                th, td {{ padding: 10px; text-align: left; border-bottom: 1px solid #ddd; }}
                th {{ background-color: #e9ecef; }}
                .metric {{ display: inline-block; margin-right: 30px; }}
                .metric-value {{ font-size: 24px; font-weight: bold; color: #1f73e6; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>📊 Weekly Meeting Summary</h1>
                    <p>Week of {start_date.strftime('%B %d')} - {end_date.strftime('%B %d, %Y')}</p>
                </div>
                
                <div class="section">
                    <h3>📈 Weekly Statistics</h3>
                    <div class="metric">
                        <div class="metric-value">{total_hours:.1f}</div>
                        <div>Hours in Meetings</div>
                    </div>
                    <div class="metric">
                        <div class="metric-value">{total_meetings}</div>
                        <div>Total Meetings</div>
                    </div>
                    <div class="metric">
                        <div class="metric-value">{total_meetings / 5:.1f}</div>
                        <div>Avg Meetings/Day</div>
                    </div>
                </div>
                
                <div class="section">
                    <h3>📅 Daily Breakdown</h3>
                    <table>
                        <tr><th>Day</th><th>Meetings</th><th>Hours</th></tr>
        """
        
        for day_offset in range(5):  # Monday to Friday
            date = start_date + timedelta(days=day_offset)
            day_name = date.strftime('%A')
            if day_name in summaries:
                summary = summaries[day_name]
                hours = summary.get_total_meeting_hours()
                meetings = len(summary.events)
                html += f"""
                        <tr><td>{day_name}</td><td>{meetings}</td><td>{hours:.1f}</td></tr>
                """
        
        html += """
                    </table>
                </div>
            </div>
        </body>
        </html>
        """
        return html


def load_config() -> Dict:
    """Load configuration from file"""
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, 'r') as f:
            return json.load(f)
    else:
        raise FileNotFoundError(
            f"{CONFIG_FILE} not found. Run setup_calendar_checker.py first.")


def send_daily_summary(config: Dict):
    """Send daily morning summary"""
    try:
        logger.info("Generating daily summary...")
        
        api = GoogleCalendarAPI()
        today = datetime.now()
        events = api.get_events(today)
        summary = MeetingSummary(events)
        
        emailer = EmailSender(config)
        html = emailer.generate_daily_html(today, summary)
        
        recipient = config.get('email')
        subject = f"📅 Daily Meeting Summary - {today.strftime('%A, %B %d')}"
        
        emailer.send_email(recipient, subject, html)
        logger.info("Daily summary sent successfully")
    except Exception as e:
        logger.error(f"Failed to send daily summary: {e}")


def send_weekly_summary(config: Dict):
    """Send Friday weekly summary"""
    try:
        logger.info("Generating weekly summary...")
        
        api = GoogleCalendarAPI()
        today = datetime.now()
        
        # Get Monday to Friday of current week
        start_of_week = today - timedelta(days=today.weekday())
        
        summaries = {}
        days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday']
        
        for i, day_name in enumerate(days):
            date = start_of_week + timedelta(days=i)
            events = api.get_events(date)
            summaries[day_name] = MeetingSummary(events)
        
        emailer = EmailSender(config)
        html = emailer.generate_weekly_html(start_of_week, summaries)
        
        recipient = config.get('email')
        subject = f"📊 Weekly Meeting Summary - Week of {start_of_week.strftime('%B %d')}"
        
        emailer.send_email(recipient, subject, html)
        logger.info("Weekly summary sent successfully")
    except Exception as e:
        logger.error(f"Failed to send weekly summary: {e}")


if __name__ == '__main__':
    import sys
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        config = load_config()
        
        if command == 'daily':
            send_daily_summary(config)
        elif command == 'weekly':
            send_weekly_summary(config)
        else:
            print("Usage: python calendar_checker.py [daily|weekly]")
    else:
        print("Usage: python calendar_checker.py [daily|weekly]")
