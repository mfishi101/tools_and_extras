# 🚀 Calendar Checker - Getting Started Guide

A complete step-by-step guide to set up and use the Calendar Checker tool.

## What You'll Get

✅ **Daily morning summary (7:00 AM)** with:
- Total meeting hours for the day
- List of all scheduled meetings
- Double booking detection
- Free time blocks for deep work
- Meeting organizer breakdown

✅ **Weekly Friday summary (5:00 PM)** with:
- Total meeting hours for the week
- Daily breakdown
- Trend analysis
- Average meetings per day

## Prerequisites

- **Python 3.7 or higher** - [Download here](https://www.python.org/downloads/)
- **Google Account** with Calendar
- **Gmail account** (for sending email summaries)
- **Internet connection**

## Step-by-Step Setup

### Step 1: Install Dependencies (5 minutes)

```bash
cd /path/to/workTools
pip install -r requirements.txt
```

This installs:
- `google-api-python-client` - Google Calendar API
- `google-auth-oauthlib` - Google authentication
- `schedule` - Task scheduling
- `pytz` - Timezone support

### Step 2: Set Up Google Calendar API (10 minutes)

This gives your script permission to read your calendar.

**Option A: Automatic Setup**
```bash
python setup_calendar_checker.py
```

The setup script will guide you through:
1. Creating Google Cloud credentials
2. Downloading the credentials file
3. Configuring email settings

**Option B: Manual Setup**

1. Go to [Google Cloud Console](https://console.cloud.google.com/)

2. **Create a new project:**
   - Click "Select a Project" → "New Project"
   - Name it "Calendar Checker"
   - Click "Create"

3. **Enable Google Calendar API:**
   - Search for "Google Calendar API"
   - Click on it
   - Click "Enable"

4. **Create OAuth 2.0 Credentials:**
   - Go to "Credentials" in left menu
   - Click "Create Credentials" → "OAuth 2.0 Client ID"
   - When prompted, click "Create OAuth Consent Screen"
   - Fill in:
     - App name: "Calendar Checker"
     - User support email: your email
     - Developer contact: your email
     - Click "Save and Continue"
   - Skip optional scopes, click "Save and Continue"
   - Click "Back to Dashboard"
   - Click "Create Credentials" again
   - Choose "Desktop application"
   - Click "Create"
   - Click "Download" to save `credentials.json`

5. **Save credentials file:**
   - Place `credentials.json` in the `workTools` directory

### Step 3: Configure Gmail App Password (5 minutes)

Create a password specifically for this app.

1. Go to [Google Account Security](https://myaccount.google.com/security)

2. **Enable 2-Step Verification** (if not already on):
   - Click "2-Step Verification"
   - Follow the prompts

3. **Create App Password:**
   - Go to [App Passwords](https://myaccount.google.com/apppasswords)
   - Select "Mail" and "Windows Computer" (or your device)
   - Google generates a 16-character password
   - Copy this password (you'll use it in step 4)

### Step 4: Run the Setup Wizard (5 minutes)

```bash
python setup_calendar_checker.py
```

You'll be prompted for:

```
Email Configuration
Enter your email address: matthew.fisher@takealot.com
Enter your Gmail App Password: xxxxxxxxxxxxxxxx

Scheduling Configuration
Daily summary time (HH:MM, default 07:00): 07:00
Weekly summary day (default Friday): Friday
Weekly summary time (HH:MM, default 17:00): 17:00

Additional Preferences
Include free time blocks in summary? (y/n, default y): y
Double booking threshold in minutes (default 15): 15
```

This creates `calendar_config.json` with your settings.

### Step 5: Test Your Setup (2 minutes)

```bash
python calendar_checker.py daily
```

This will:
1. Fetch today's meetings from Google Calendar
2. Generate a summary email
3. Send it to your email address

**Check your email** (including spam folder) for the test summary!

If you get an error:
- Make sure `credentials.json` is in the right place
- Check `calendar_checker.log` for details
- Run `python quick_start.py` for troubleshooting

### Step 6: Set Up Automation (Choose One)

#### Option A: Linux/Mac - Cron (Recommended)

```bash
crontab -e
```

Add these lines:
```cron
# Daily summary at 7:00 AM
0 7 * * * /usr/bin/python3 /path/to/calendar_checker.py daily

# Weekly summary Friday at 5:00 PM
0 17 * * 5 /usr/bin/python3 /path/to/calendar_checker.py weekly
```

Replace `/path/to` with the actual path (you can find it with `pwd`).

**Save and exit:**
- Press `Ctrl+X`
- Type `y` and press Enter

#### Option B: Windows - Task Scheduler

1. **Open Task Scheduler:**
   - Press `Win+R`
   - Type `taskschd.msc`
   - Click OK

2. **Create Daily Task:**
   - Click "Create Task..."
   - Name: "Calendar Checker Daily"
   - Check "Run whether user is logged on or not"
   - Go to "Triggers" tab
   - Click "New..."
   - Set "Daily" at 7:00 AM
   - Click OK
   - Go to "Actions" tab
   - Click "New..."
   - Program: `C:\Python310\python.exe` (or your Python path)
   - Arguments: `C:\path\to\calendar_checker.py daily`
   - Click OK

3. **Create Weekly Task:**
   - Repeat steps 2-3
   - Name: "Calendar Checker Weekly"
   - Set "Weekly" on Friday at 5:00 PM
   - Arguments: `C:\path\to\calendar_checker.py weekly`

#### Option C: Any OS - Built-in Scheduler

```bash
python scheduler.py
```

This runs continuously in the foreground. To run in background:

**Linux/Mac:**
```bash
nohup python scheduler.py > scheduler.log 2>&1 &
```

**Windows (PowerShell):**
```powershell
Start-Process python -ArgumentList "scheduler.py" -NoNewWindow
```

## Verify Your Setup

Run the test suite:

```bash
python test_calendar_checker.py
```

Expected output:
```
✅ All Tests Passed!
```

## Check Logs

```bash
# View application logs
tail -f calendar_checker.log

# View scheduler logs (if using scheduler.py)
tail -f scheduler.log
```

## Customize Your Settings

Edit `calendar_config.json`:

```json
{
    "email": "matthew.fisher@takealot.com",
    "gmail_app_password": "your_app_password",
    "daily_summary_time": "07:00",
    "weekly_summary_day": "Friday",
    "weekly_summary_time": "17:00",
    "include_free_blocks": true,
    "double_booking_threshold_minutes": 15
}
```

After changes, restart your scheduler:

```bash
# If using cron, no restart needed
# If using Task Scheduler, restart the tasks
# If using scheduler.py, restart the process
```

## Manual Runs

Test at any time:

```bash
# Send today's summary
python calendar_checker.py daily

# Send this week's summary
python calendar_checker.py weekly
```

## Troubleshooting

### "credentials.json not found"
- Ensure you downloaded it from Google Cloud Console
- Place it in the `workTools` directory
- Filename must be exactly `credentials.json`

### "Authentication failed" or "Invalid credentials"
- Delete `token.pickle` file
- Run again to re-authenticate

### "No meetings found"
- Your calendar might not be shared
- Check that your Google Calendar is accessible
- Verify you're using the correct Google account

### "Failed to send email"
- Gmail app password is incorrect
- Email address in config doesn't match Gmail
- Check Gmail 2-Step Verification is enabled
- Make sure 16-character app password was used (not your Google password)

### Emails not arriving
- Check spam/junk folder
- Verify recipient email in `calendar_config.json`
- Check `calendar_checker.log` for send errors

## Features Explained

### Daily Summary

**Meeting Hours**
- Total time spent in meetings
- How many meetings today

**Double Bookings** ⚠️
- Overlapping meetings (15+ minutes conflict)
- Times and meeting names
- Overlap duration

**Back-to-Back Meetings** 🔗
- Meetings with less than 15 minutes between them
- Can cause stress and reduce productivity

**Free Time Blocks** ✨
- Uninterrupted time for focused work
- Shown in 15+ minute blocks
- Helps identify when you can do deep work

**Meetings by Organizer** 📊
- Who's booking your time
- Can identify over-scheduling by one person

### Weekly Summary

**Total Meeting Hours**
- Overall time commitment for the week
- Helps identify if you're over-scheduled

**Daily Breakdown**
- Shows which days are busiest
- Helps plan light days for focused work

**Weekly Trends**
- Average meetings per day
- Total meeting count

## Next Steps

1. ✅ Complete the setup steps above
2. 📧 Verify you receive the test email
3. ⏰ Set up your preferred automation method
4. 📊 Review the daily summaries and adjust thresholds if needed
5. 🔍 Monitor logs for any issues

## Need Help?

1. **Check the logs:**
   ```bash
   cat calendar_checker.log
   tail -f calendar_checker.log  # Watch in real-time
   ```

2. **Run diagnostics:**
   ```bash
   python quick_start.py  # Interactive troubleshooting
   python test_calendar_checker.py  # Run tests
   ```

3. **Review documentation:**
   - [CALENDAR_CHECKER_README.md](CALENDAR_CHECKER_README.md) - Full reference
   - [calendar_config.json](calendar_config.json) - Your settings

## Key Files

| File | Purpose |
|------|---------|
| `calendar_checker.py` | Main application |
| `scheduler.py` | Automated scheduling (optional) |
| `setup_calendar_checker.py` | Initial setup |
| `quick_start.py` | Interactive getting started |
| `test_calendar_checker.py` | Test suite |
| `calendar_config.json` | Your configuration |
| `credentials.json` | Google API credentials (keep secret!) |
| `token.pickle` | OAuth token (auto-generated) |
| `calendar_checker.log` | Application logs |

## Tips for Success

1. **Start simple** - Run `python calendar_checker.py daily` manually first
2. **Check logs** - Always look at `calendar_checker.log` for errors
3. **Review emails** - Adjust thresholds based on your actual usage
4. **Secure your files** - Don't commit `calendar_config.json` or `credentials.json` to git
5. **Monitor regularly** - Check that summaries are being sent

## Security Notes

🔒 **Important:**
- Never share your `calendar_config.json` (contains API credentials)
- Never share your `credentials.json` (has Google API access)
- Use app passwords, not your main Google password
- Keep these files out of version control (add to `.gitignore`)

## What's Next?

Once you're comfortable with the basic setup, consider:

1. **Customizing email templates** - Modify the HTML generation in `calendar_checker.py`
2. **Adding more analyses** - Extend `MeetingSummary` class with custom metrics
3. **Integrating with other tools** - Use the data programmatically
4. **Monitoring trends** - Track weekly metrics over time

Enjoy your organized calendar! 📅
