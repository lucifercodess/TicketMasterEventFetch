# Setup Guide - API Keys and Environment Variables

## Required Environment Variables

### Ticketmaster API Key (Optional but Recommended)

**Variable Name:** `TICKETMASTER_API_KEY`

**Why it's needed:**
- Provides comprehensive sports event data
- Better venue location data (latitude/longitude)
- More complete event coverage

**TheSportsDB API:**
- ✅ **No API key needed** - It's completely free and doesn't require authentication

---

## How to Get Ticketmaster API Key

### Step 1: Sign Up for Ticketmaster Developer Account

1. Go to: **https://developer.ticketmaster.com/**
2. Click **"Sign Up"** or **"Get API Keys"**
3. Create an account using:
   - Your email address
   - Password
   - Basic company/organization information

### Step 2: Create an Application

1. After signing up, log in to the developer portal
2. Go to **"My Apps"** or **"Applications"**
3. Click **"Create New App"** or **"Register Application"**
4. Fill in the application details:
   - **App Name**: e.g., "Sports Events Data Fetcher"
   - **App Type**: Choose "Public App" (for basic usage)
   - **Description**: Brief description of what you're building
   - **Website URL**: Your website (or placeholder URL)
   - **Platform**: Web

### Step 3: Get Your API Key

1. After creating the app, you'll see your **API Key** (Consumer Key)
2. It looks like: `xxxxxxxxxxxxxxxxxxxxxxxxxx`
3. **Save this key** - you'll need it to set up the environment variable

### Step 4: API Limits

- **Free Tier**: Typically 5,000 requests per day
- **Rate Limit**: Usually around 10 requests per second
- For this script, the free tier should be sufficient

---

## Setting Up Environment Variables

### Option 1: Using `.env` File (Recommended)

1. **Create a `.env` file** in the project root directory:
   ```bash
   touch .env
   ```

2. **Add your API key** to the `.env` file:
   ```env
   TICKETMASTER_API_KEY=your_actual_api_key_here
   ```

3. **Install python-dotenv** (if you want to use .env files):
   ```bash
   pip install python-dotenv
   ```

   Note: The current script doesn't automatically load .env files, but you can modify it or use the methods below.

### Option 2: macOS / Linux (Terminal)

#### Temporary (Current Session Only):
```bash
export TICKETMASTER_API_KEY="your_actual_api_key_here"
python fetch_sports_events.py
```

#### Permanent (Add to Shell Profile):
```bash
# Open your shell profile file
nano ~/.zshrc          # For Zsh (macOS default)
# or
nano ~/.bashrc         # For Bash (Linux)

# Add this line at the end:
export TICKETMASTER_API_KEY="your_actual_api_key_here"

# Save and reload:
source ~/.zshrc        # or source ~/.bashrc
```

### Option 3: Windows

#### Command Prompt (Temporary):
```cmd
set TICKETMASTER_API_KEY=your_actual_api_key_here
python fetch_sports_events.py
```

#### PowerShell (Temporary):
```powershell
$env:TICKETMASTER_API_KEY="your_actual_api_key_here"
python fetch_sports_events.py
```

#### Windows (Permanent - System Properties):
1. Open **System Properties** → **Environment Variables**
2. Click **"New"** under User variables
3. Variable name: `TICKETMASTER_API_KEY`
4. Variable value: `your_actual_api_key_here`
5. Click **OK** and restart your terminal

### Option 4: Pass as Command Line Argument

You can also pass the API key directly as a command line argument:

```bash
python fetch_sports_events.py your_actual_api_key_here
```

---

## Verification

### Check if Environment Variable is Set:

**macOS/Linux:**
```bash
echo $TICKETMASTER_API_KEY
```

**Windows (Command Prompt):**
```cmd
echo %TICKETMASTER_API_KEY%
```

**Windows (PowerShell):**
```powershell
echo $env:TICKETMASTER_API_KEY
```

### Test the Script:

```bash
python fetch_sports_events.py
```

If the API key is set correctly, you should see:
```
Fetching sports events from 2024-01-15 to 2025-04-15
============================================================
Fetching Ticketmaster events from 2024-01-15 to 2024-02-14
...
```

If not set, you'll see:
```
Warning: No Ticketmaster API key provided. Skipping Ticketmaster events.
Fetching past events from TheSportsDB (leagues: ['NBA', 'NFL', ...])
...
```

---

## Summary

### What You Need:

1. **Ticketmaster API Key** (Optional but recommended)
   - Get it from: https://developer.ticketmaster.com/
   - Set as: `TICKETMASTER_API_KEY`
   
2. **TheSportsDB** - Nothing needed! ✅
   - Free API, no registration required

### Quick Start:

```bash
# Set the environment variable
export TICKETMASTER_API_KEY="your_key_here"

# Run the script
python fetch_sports_events.py
```

### Without Ticketmaster Key:

The script will still work using only TheSportsDB (free), but you'll get:
- ✅ Data from major US sports leagues (NBA, NFL, MLB, NHL, MLS, etc.)
- ⚠️ Potentially less comprehensive coverage
- ⚠️ Some events may have incomplete location data

---

## Troubleshooting

### "Warning: No Ticketmaster API key provided"
- **Solution**: Set the `TICKETMASTER_API_KEY` environment variable or pass it as command line argument

### "Error fetching Ticketmaster events: 401 Unauthorized"
- **Solution**: Your API key is invalid. Double-check you copied it correctly

### "Error fetching Ticketmaster events: 429 Too Many Requests"
- **Solution**: You've hit the rate limit. The script includes delays, but you may need to wait and try again later

### API Key Not Working?
- Make sure there are no extra spaces around the key
- Ensure the API key is active in your Ticketmaster developer account
- Check if you've exceeded your daily request limit

---

## Security Note

⚠️ **Never commit your API key to version control!**

- The `.gitignore` file already includes `.env` to prevent accidental commits
- Always use environment variables or `.env` files (never hardcode in scripts)
- If you accidentally commit a key, regenerate it immediately from the Ticketmaster developer portal
