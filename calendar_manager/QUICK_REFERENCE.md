# 📅 Calendar Checker - Quick Reference Card

## What You Just Installed

A complete **Google Calendar monitoring system** that sends you:
- ✅ **Daily emails at 7:00 AM** - Today's meetings, conflicts, and free time
- ✅ **Weekly emails Friday at 5:00 PM** - Week summary and trends
- ✅ **Intelligent insights** - Double booking detection, free time blocks, organizer breakdown

## 📁 Files Created

### **Essential Files** (Start Here)
- `GETTING_STARTED.md` — Complete setup guide (READ THIS FIRST!)
- `setup_calendar_checker.py` — Run this for initial setup
- `calendar_checker.py` — Main application
- `calendar_config.json` — Your configuration (created by setup)

### **Bonus Files**
- `scheduler.py` — Optional background scheduler
- `quick_start.py` — Interactive getting started helper
- `test_calendar_checker.py` — Verify everything works
- `CALENDAR_CHECKER_README.md` — Full documentation
- `SYSTEM_SUMMARY.md` — System overview
- `FILE_MANIFEST.md` — Complete file listing

## 🚀 Get Started in 3 Steps

### Step 1: Install Dependencies (1 minute)
```bash
cd /path/to/workTools
pip install -r requirements.txt
```

### Step 2: Run Setup Wizard (5 minutes)
```bash
python setup_calendar_checker.py
```

Guides you through:
- Google Calendar API credentials
- Gmail app password setup
- Email configuration
- Preferred summary times

### Step 3: Test It (1 minute)
```bash
python calendar_checker.py daily
```

Check your email for a test summary!

## ⏰ Automate It (Choose One)

### Option 1: Linux/Mac - Cron (Recommended)
```bash
crontab -e
# Add these two lines:
0 7 * * * python /path/to/calendar_checker.py daily
0 17 * * 5 python /path/to/calendar_checker.py weekly
```

### Option 2: Windows - Task Scheduler
1. Open Task Scheduler
2. Create task: "Calendar Checker Daily"
   - Trigger: Daily at 7:00 AM
   - Action: `python C:\path\to\calendar_checker.py daily`
3. Create task: "Calendar Checker Weekly"
   - Trigger: Friday at 5:00 PM
   - Action: `python C:\path\to\calendar_checker.py weekly`

### Option 3: Any OS - Built-in Scheduler
```bash
python scheduler.py  # Runs in background
```

## 📧 What You'll Receive

### Daily Summary (7:00 AM)
```
📅 Daily Meeting Summary - Monday, March 18, 2026

⏱️ Meeting Hours: 6.5 hours in 8 meetings

⚠️ Double Bookings (1):
Meeting A ↔ Meeting B (30 min overlap, 2:00-2:30 PM)

🔗 Back-to-Back (2 groups):
No breaks between consecutive meetings

✨ Free Time Blocks:
9:00-10:00 AM (60 min)
12:30-1:30 PM (60 min)

📊 By Organizer:
Manager (3 meetings)
Client A (2 meetings)
HR Team (2 meetings)
Project Lead (1 meeting)
```

### Weekly Summary (Friday 5:00 PM)
```
📊 Weekly Meeting Summary - Week of March 14, 2026

📈 Weekly Statistics:
30.5 hours in meetings
42 total meetings
8.4 meetings/day average

📅 Daily Breakdown:
Monday: 8 meetings, 6.5 hours
Tuesday: 9 meetings, 7.0 hours
Wednesday: 7 meetings, 5.5 hours
Thursday: 10 meetings, 8.0 hours
Friday: 8 meetings, 3.5 hours
```

## 🔧 Configure (Optional)

Edit `calendar_config.json` to customize:

```json
{
    "email": "your.email@gmail.com",
    "gmail_app_password": "your_16_char_app_password",
    "daily_summary_time": "07:00",          // Change daily time
    "weekly_summary_day": "Friday",         // Change day
    "weekly_summary_time": "17:00",         // Change time
    "include_free_blocks": true,            // Show free time?
    "double_booking_threshold_minutes": 15  // Min overlap to flag
}
```

## ✋ Troubleshooting

### "credentials.json not found"
1. Go to https://console.cloud.google.com/
2. Enable Google Calendar API
3. Create OAuth credentials (Desktop app)
4. Download JSON file
5. Save as `credentials.json` in workTools/

### Test your setup:
```bash
python test_calendar_checker.py     # Run tests
tail -f calendar_checker.log        # Check logs
python quick_start.py               # Interactive help
```

## 🔒 Security

⚠️ **IMPORTANT:**
- Never commit `calendar_config.json` to git
- Never commit `credentials.json` to git
- Never share these files
- Use app passwords, not your Google password
- Add to `.gitignore` (already done)

## 📞 Need Help?

1. **Check logs:** `tail -f calendar_checker.log`
2. **Run tests:** `python test_calendar_checker.py`
3. **Get help:** `python quick_start.py`
4. **Read docs:** Open `GETTING_STARTED.md`

## 🎯 What's Unique About This Tool

✨ **Smart Detection**
- Double booking detection (15+ min conflicts)
- Back-to-back meeting alerts
- Free time block identification
- Meeting organizer tracking

✨ **Beautiful Emails**
- Professional HTML formatting
- Color-coded alerts
- Mobile-friendly design
- Clear, actionable insights

✨ **Easy Setup**
- Interactive setup wizard
- Works on Windows, Mac, Linux
- Multiple scheduling options
- Simple JSON configuration

✨ **Production Ready**
- Comprehensive error handling
- Detailed logging
- Full test suite
- Security best practices

## 📚 Documentation Files

| File | Purpose | When to Read |
|------|---------|---|
| GETTING_STARTED.md | Complete setup guide | First time setup |
| CALENDAR_CHECKER_README.md | Full feature docs | Learn all features |
| SYSTEM_SUMMARY.md | System overview | Understand architecture |
| FILE_MANIFEST.md | File listing | Find specific files |
| Quick Reference (this) | Quick lookup | Check commands/config |

## ⏱️ Timeline to First Email

- **0 min:** Run setup wizard
- **5 min:** Download Google credentials
- **10 min:** Complete setup
- **15 min:** Test with `python calendar_checker.py daily`
- **16 min:** Check email for test summary
- **20 min:** Set up automation
- **25 min:** Receive automatic daily summary at 7:00 AM next day!

## 🎓 Example Usage

```bash
# Quick test
python calendar_checker.py daily

# Send weekly summary manually
python calendar_checker.py weekly

# Run continuous scheduler
python scheduler.py

# Run full test suite
python test_calendar_checker.py

# Interactive setup help
python quick_start.py
```

## 🌟 Key Features at a Glance

| Feature | Benefit |
|---------|---------|
| Double booking detection | Avoid scheduling conflicts |
| Free time blocks | Find focus time |
| Back-to-back alerts | Plan break time |
| Organizer tracking | Identify over-schedulers |
| Automated scheduling | Set and forget |
| Beautiful emails | Easy to read and act on |
| Detailed logging | Troubleshoot easily |
| Test suite | Verify setup works |

## ✅ Next Steps

1. **Read:** [GETTING_STARTED.md](GETTING_STARTED.md)
2. **Run:** `python setup_calendar_checker.py`
3. **Test:** `python calendar_checker.py daily`
4. **Automate:** Set up cron/Task Scheduler/scheduler.py
5. **Enjoy:** Receive summary emails automatically!

---

**Your calendar monitoring system is ready to go! 🚀📅**

Start with GETTING_STARTED.md and you'll be receiving insights within the hour.
