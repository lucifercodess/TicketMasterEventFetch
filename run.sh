#!/bin/bash
# Quick run script - activates venv and runs the fetcher

# Activate virtual environment
source venv/bin/activate

# Set API key if not already set
# Get your API key from: https://developer.ticketmaster.com/
if [ -z "$TICKETMASTER_API_KEY" ]; then
    echo "Warning: TICKETMASTER_API_KEY not set. Using TheSportsDB only."
    echo "To use Ticketmaster API, set: export TICKETMASTER_API_KEY='your_key'"
fi

# Run the script
python3 fetch_sports_events.py
