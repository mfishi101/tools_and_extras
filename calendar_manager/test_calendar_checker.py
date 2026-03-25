#!/usr/bin/env python3
"""
Test Suite for Calendar Checker
Run tests to verify setup and functionality
"""

import os
import json
import unittest
from datetime import datetime, timedelta
from unittest.mock import Mock, patch, MagicMock

# Import classes to test
from calendar_checker import (
    CalendarEvent,
    MeetingSummary,
    GoogleCalendarAPI,
    EmailSender,
    load_config
)


class TestCalendarEvent(unittest.TestCase):
    """Test CalendarEvent class"""
    
    def setUp(self):
        """Create sample event"""
        self.event_dict = {
            'summary': 'Team Meeting',
            'start': {'dateTime': '2026-03-18T10:00:00+00:00'},
            'end': {'dateTime': '2026-03-18T11:00:00+00:00'},
            'organizer': {'email': 'boss@example.com'},
            'attendees': [{'email': 'you@example.com', 'responseStatus': 'accepted'}]
        }
    
    def test_event_parsing(self):
        """Test event property parsing"""
        event = CalendarEvent(self.event_dict)
        self.assertEqual(event.summary, 'Team Meeting')
        self.assertIsNotNone(event.start)
        self.assertIsNotNone(event.end)
    
    def test_duration_calculation(self):
        """Test meeting duration calculation"""
        event = CalendarEvent(self.event_dict)
        self.assertEqual(event.duration_minutes, 60)
    
    def test_overlap_detection(self):
        """Test overlap detection between events"""
        event1 = CalendarEvent(self.event_dict)
        
        # Create overlapping event
        event2_dict = {
            'summary': 'Another Meeting',
            'start': {'dateTime': '2026-03-18T10:30:00+00:00'},
            'end': {'dateTime': '2026-03-18T11:30:00+00:00'},
            'organizer': {'email': 'colleague@example.com'},
            'attendees': []
        }
        event2 = CalendarEvent(event2_dict)
        
        overlaps, overlap_minutes = event1.overlaps_with(event2)
        self.assertTrue(overlaps)
        self.assertEqual(overlap_minutes, 30)
    
    def test_no_overlap(self):
        """Test non-overlapping events"""
        event1 = CalendarEvent(self.event_dict)
        
        # Create non-overlapping event
        event2_dict = {
            'summary': 'Later Meeting',
            'start': {'dateTime': '2026-03-18T14:00:00+00:00'},
            'end': {'dateTime': '2026-03-18T15:00:00+00:00'},
            'organizer': {'email': 'colleague@example.com'},
            'attendees': []
        }
        event2 = CalendarEvent(event2_dict)
        
        overlaps, overlap_minutes = event1.overlaps_with(event2)
        self.assertFalse(overlaps)
        self.assertEqual(overlap_minutes, 0)


class TestMeetingSummary(unittest.TestCase):
    """Test MeetingSummary class"""
    
    def setUp(self):
        """Create sample events"""
        self.events = []
        
        # Event 1: 10:00-11:00 (1 hour)
        event1_dict = {
            'summary': 'Meeting 1',
            'start': {'dateTime': '2026-03-18T10:00:00+00:00'},
            'end': {'dateTime': '2026-03-18T11:00:00+00:00'},
            'organizer': {'email': 'organizer1@example.com'},
            'attendees': []
        }
        self.events.append(CalendarEvent(event1_dict))
        
        # Event 2: 11:00-12:00 (1 hour)
        event2_dict = {
            'summary': 'Meeting 2',
            'start': {'dateTime': '2026-03-18T11:00:00+00:00'},
            'end': {'dateTime': '2026-03-18T12:00:00+00:00'},
            'organizer': {'email': 'organizer2@example.com'},
            'attendees': []
        }
        self.events.append(CalendarEvent(event2_dict))
    
    def test_total_meeting_hours(self):
        """Test total meeting hours calculation"""
        summary = MeetingSummary(self.events)
        self.assertEqual(summary.get_total_meeting_hours(), 2.0)
    
    def test_back_to_back_detection(self):
        """Test back-to-back meeting detection"""
        summary = MeetingSummary(self.events)
        back_to_back = summary.get_back_to_back_meetings()
        self.assertEqual(len(back_to_back), 1)
    
    def test_meetings_by_organizer(self):
        """Test meetings grouped by organizer"""
        summary = MeetingSummary(self.events)
        by_org = summary.get_meetings_by_organizer()
        self.assertEqual(len(by_org), 2)
        self.assertEqual(by_org.get('organizer1@example.com'), 1)
        self.assertEqual(by_org.get('organizer2@example.com'), 1)


class TestConfiguration(unittest.TestCase):
    """Test configuration loading"""
    
    def test_config_file_exists(self):
        """Check if config file exists"""
        self.assertTrue(os.path.exists('calendar_config.json') or 
                       os.path.exists('calendar_config.example.json'),
                       "Configuration file not found")
    
    def test_config_format(self):
        """Test configuration file format"""
        config_file = 'calendar_config.json' if os.path.exists('calendar_config.json') else 'calendar_config.example.json'
        
        try:
            with open(config_file, 'r') as f:
                config = json.load(f)
            
            # Check required fields
            self.assertIn('email', config)
            self.assertIn('gmail_app_password', config)
            self.assertIn('daily_summary_time', config)
            
        except json.JSONDecodeError:
            self.fail("Config file is not valid JSON")


class TestEmailSender(unittest.TestCase):
    """Test EmailSender class"""
    
    def setUp(self):
        """Setup mock config"""
        self.config = {
            'email': 'test@gmail.com',
            'gmail_app_password': 'test_password'
        }
    
    def test_html_generation(self):
        """Test HTML email generation"""
        sender = EmailSender(self.config)
        
        events = []
        event_dict = {
            'summary': 'Test Meeting',
            'start': {'dateTime': '2026-03-18T10:00:00+00:00'},
            'end': {'dateTime': '2026-03-18T11:00:00+00:00'},
            'organizer': {'email': 'test@example.com'},
            'attendees': []
        }
        events.append(CalendarEvent(event_dict))
        
        summary = MeetingSummary(events)
        html = sender.generate_daily_html(datetime.now(), summary)
        
        self.assertIn('Daily Meeting Summary', html)
        self.assertIn('Test Meeting', html)
        self.assertTrue(html.startswith('<html>'))
        self.assertTrue(html.strip().endswith('</html>'))


class TestGoogleCalendarAPI(unittest.TestCase):
    """Test GoogleCalendarAPI class"""
    
    @patch('calendar_checker.build')
    @patch('builtins.open', create=True)
    @patch('os.path.exists')
    def test_api_initialization(self, mock_exists, mock_open, mock_build):
        """Test API initialization"""
        mock_exists.return_value = True
        
        with patch('pickle.load') as mock_pickle:
            mock_creds = MagicMock()
            mock_creds.valid = True
            mock_pickle.return_value = mock_creds
            
            # Should not raise an exception
            api = GoogleCalendarAPI()
            self.assertIsNotNone(api.service)


def run_tests():
    """Run all tests"""
    print("\n" + "="*70)
    print("  🧪 Calendar Checker Test Suite")
    print("="*70 + "\n")
    
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add test classes
    suite.addTests(loader.loadTestsFromTestCase(TestCalendarEvent))
    suite.addTests(loader.loadTestsFromTestCase(TestMeetingSummary))
    suite.addTests(loader.loadTestsFromTestCase(TestConfiguration))
    suite.addTests(loader.loadTestsFromTestCase(TestEmailSender))
    suite.addTests(loader.loadTestsFromTestCase(TestGoogleCalendarAPI))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print summary
    print("\n" + "="*70)
    if result.wasSuccessful():
        print("  ✅ All Tests Passed!")
    else:
        print(f"  ❌ {len(result.failures)} failures, {len(result.errors)} errors")
    print("="*70 + "\n")
    
    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_tests()
    exit(0 if success else 1)
