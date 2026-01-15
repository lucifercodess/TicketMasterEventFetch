# Quick Start Guide

## Environment Variables Needed

### ✅ Required: None! (Script works without any API keys)

### 🔑 Optional but Recommended:

**`TICKETMASTER_API_KEY`** - Get it from https://developer.ticketmaster.com/

---

## Quick Setup (3 Steps)

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Get Ticketmaster API Key (Optional)

1. Visit: https://developer.ticketmaster.com/
2. Sign up / Log in
3. Create a new app
4. Copy your API Key

### Step 3: Set Environment Variable

**macOS/Linux:**
```bash
export TICKETMASTER_API_KEY="your_api_key_here"
```

**Windows (PowerShell):**
```powershell
$env:TICKETMASTER_API_KEY="your_api_key_here"
```

**Or use .env file:**
```bash
# Create .env file in project root
echo "TICKETMASTER_API_KEY=your_api_key_here" > .env
```

### Step 4: Run the Script
```bash
python fetch_sports_events.py
```

---

## That's It! 🎉

The script will:
1. Fetch sports events from APIs
2. Process and deduplicate data
3. Export to `output/` directory as CSV and JSON files

---

## Full Documentation

- **Detailed Setup**: See [SETUP.md](SETUP.md)
- **Usage Guide**: See [README.md](README.md)
