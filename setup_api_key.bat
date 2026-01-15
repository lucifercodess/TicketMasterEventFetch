@echo off
REM Quick setup script for Ticketmaster API Key (Windows)

REM Set your API key here (from Ticketmaster Developer Portal)
REM Get your API key from: https://developer.ticketmaster.com/
set TICKETMASTER_API_KEY=YOUR_API_KEY_HERE

REM Verify it's set
echo API Key set: %TICKETMASTER_API_KEY%

REM Run the script
echo Starting sports events fetcher...
python fetch_sports_events.py
