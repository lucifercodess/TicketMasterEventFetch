#!/bin/bash
# Quick setup script for Ticketmaster API Key

# Set your API key here (from Ticketmaster Developer Portal)
# Get your API key from: https://developer.ticketmaster.com/
export TICKETMASTER_API_KEY="YOUR_API_KEY_HERE"

# Verify it's set
echo "✅ API Key set: $TICKETMASTER_API_KEY"

# Run the script
echo "🚀 Starting sports events fetcher..."
python fetch_sports_events.py
