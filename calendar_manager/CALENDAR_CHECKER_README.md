# 📅 Calendar Checker - Meeting Summary Tool

A Python-based Google Calendar scraper that monitors your daily meetings and sends intelligent email summaries to help you manage your schedule effectively.

## Features

### 🌅 Daily Morning Summary (7:00 AM)
- Total meeting hours for the day
- List of all scheduled meetings
- **Double booking detection** - Overlapping meetings (15+ minute conflicts)
- **Back-to-back meeting alerts** - Meetings with minimal breaks
- **Free time blocks** - Available time slots for focused work
- **Meetings by organizer** - Track who's booking your time

### 📊 Weekly Friday Summary (5:00 PM)
- Total meeting hours for the week
- Total meetings count
- Average meetings per day
- Daily breakdown (Monday-Friday)
- Weekly statistics and trends

### ⚙️ Additional Features
- Automatic email delivery via Gmail
- Customizable meeting thresholds
- Detailed logging for troubleshooting
- Support for automated scheduling (cron, Task Scheduler, or built-in scheduler)
- Color-coded email alerts (red for conflicts, yellow for warnings, green for free time)

## Setup Instructions

### 1. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Google Calendar API

Run the setup script:

```bash
python setup_calendar_checker.py
```

This will guide you through:
- Creating Google Cloud credentials
- Configuring your email settings
- Setting up your preferred summary times
- Installing dependencies

**Manual Google API Setup:**

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project
3. Enable "Google Calendar API"
4. Create OAuth 2.0 credentials (Desktop application)
5. Download the JSON file and save as `credentials.json` in this directory

### 3. Get Gmail App Password

If using Gmail for sending emails:

1. Enable 2-Step Verification on your Google Account
2. Go to [App Passwords](https://myaccount.google.com/apppasswords)
3. Generate a new app password for "Calendar Checker"
4. Use this password (not your Google password) in the configuration

## Usage

### One-Time Runs

```bash
# Send daily summary manually
python calendar_checker.py daily

# Send weekly summary manually
python calendar_checker.py weekly
```

### Automated Scheduling

#### Option 1: Linux/Mac - Cron

Edit your crontab:
```bash
crontab -e
```

Add these lines:
```cron
0 7 * * * /path/to/python /path/to/calendar_checker.py daily
0 17 * * 5 /path/to/python /path/to/calendar_checker.py weekly
```

#### Option 2: Windows - Task Scheduler

1. Open Task Scheduler
2. Create Task → Set trigger (daily at 7:00 AM for daily summary)
3. Add Action → Start Program → `python.exe`
4. Arguments: `/path/to/calendar_checker.py daily`
5. Repeat for weekly at 5:00 PM Friday

#### Option 3: Built-in Scheduler

```bash
python scheduler.py
```

Runs in the foreground and executes tasks based on `calendar_config.json` times.

## Configuration

Edit `calendar_config.json` to customize:

```json
{
    "email": "your.email@gmail.com",
    "gmail_app_password": "your_app_password",
    "daily_summary_time": "07:00",
    "weekly_summary_day": "Friday",
    "weekly_summary_time": "17:00",
    "include_free_blocks": true,
    "double_booking_threshold_minutes": 15
}
```

| Setting | Description | Default |
|---------|-------------|---------|
| `email` | Email address to send to | Required |
| `gmail_app_password` | Gmail app password | Required |
| `daily_summary_time` | Time for daily summary (HH:MM) | 07:00 |
| `weekly_summary_day` | Day for weekly summary | Friday |
| `weekly_summary_time` | Time for weekly summary (HH:MM) | 17:00 |
| `include_free_blocks` | Show free time in summary | true |
| `double_booking_threshold_minutes` | Min overlap to flag (minutes) | 15 |

## Email Summary Details

### Daily Summary Sections

1. **Meeting Hours** - Total hours and count for the day
2. **Double Bookings** ⚠️ - Any overlapping meetings (15+ minutes)
3. **Back-to-Back Meetings** 🔗 - Meetings with <15 minute gaps
4. **Free Time Blocks** ✨ - Available slots for deep work
5. **Meetings by Organizer** 📊 - Who's booking your time

### Weekly Summary Sections

1. **Weekly Statistics** - Total hours, meetings, and averages
2. **Daily Breakdown** - Meeting count and hours for each day

## Troubleshooting

### Check Logs

```bash
# View recent logs
tail -f calendar_checker.log

# View scheduler logs
tail -f scheduler.log
```

### Common Issues

**"credentials.json not found"**
- Download from Google Cloud Console and save in the same directory as calendar_checker.py

**"Authentication failed"**
- Delete `token.pickle` and run the daily/weekly command again to re-authenticate

**"Failed to send email"**
- Verify Gmail app password is correct (not your Google password)
- Check that your email address matches the configured email
- Ensure "Less secure app access" is disabled (using app passwords instead)

**"No meetings found"**
- Verify your calendar is shared with the service account email
- Check that events are visible in Google Calendar

## Files

| File | Purpose |
|------|---------|
| `calendar_checker.py` | Main application logic |
| `scheduler.py` | Automated scheduler (optional) |
| `setup_calendar_checker.py` | Setup and configuration wizard |
| `calendar_config.json` | Configuration (generated by setup) |
| `credentials.json` | Google API credentials (download from Google Cloud) |
| `token.pickle` | OAuth token (auto-generated) |
| `calendar_checker.log` | Application logs |
| `scheduler.log` | Scheduler logs (if using scheduler.py) |

## API Classes

### `CalendarEvent`
Represents a single calendar event with overlap detection

**Methods:**
- `overlaps_with(other)` - Check for overlap with another event

### `GoogleCalendarAPI`
Handles Google Calendar API interactions

**Methods:**
- `get_events(date)` - Get all events for a specific date
- `get_events_range(start, end)` - Get events within a date range

### `MeetingSummary`
Analyzes events and generates insights

**Methods:**
- `get_total_meeting_hours()` - Total meeting duration
- `get_double_bookings()` - Overlapping meetings
- `get_back_to_back_meetings()` - Meetings with small gaps
- `get_free_blocks()` - Available time slots
- `get_meetings_by_organizer()` - Organize by organizer email

### `EmailSender`
Sends HTML-formatted email summaries

**Methods:**
- `send_email(recipient, subject, html_body)` - Send email via Gmail
- `generate_daily_html(date, summary)` - Create daily summary HTML
- `generate_weekly_html(start_date, summaries)` - Create weekly summary HTML

## Example Output

### Daily Summary Email Subject
```
📅 Daily Meeting Summary - Monday, March 18, 2026
```

**Contains:**
- ⏱️ 6.5 hours in 8 meetings
- ⚠️ 1 double booking (Meeting A overlaps with Meeting B by 30 minutes)
- 🔗 2 back-to-back meeting groups
- ✨ 2 free time blocks (9:00-10:00 AM, 3:00-5:00 PM)
- 📊 Organizer breakdown

## Requirements

- Python 3.7+
- Google Account with Calendar
- Gmail for sending emails (or alternative SMTP server)
- Internet connection

## License

MIT License - Feel free to modify and share

## Support

For issues or feature requests, check the logs in `calendar_checker.log` or `scheduler.log`.
