#!/usr/bin/env python3
"""Test script to debug TheSportsDB API calls"""

import requests
from datetime import datetime, timedelta

# Test TheSportsDB API
base_url = "https://www.thesportsdb.com/api/v1/json/123"

# Test 1: Check if API is responding
print("Test 1: Checking API status...")
try:
    test_url = f"{base_url}/eventsseason.php"
    params = {'id': 4387, 's': '2024-2025'}  # NBA, 2024-2025 season
    resp = requests.get(test_url, params=params, timeout=10)
    print(f"Status: {resp.status_code}")
    if resp.status_code == 200:
        data = resp.json()
        print(f"Response keys: {list(data.keys())}")
        events = data.get('events')
        print(f"Events type: {type(events)}")
        if events:
            print(f"Number of events: {len(events)}")
            if len(events) > 0:
                sample = events[0]
                print(f"Sample event date: {sample.get('dateEvent')}")
                print(f"Sample event: {sample.get('strEvent', 'N/A')[:50]}")
        else:
            print("Events is None or empty")
    else:
        print(f"Error response: {resp.text[:200]}")
except Exception as e:
    print(f"Error: {e}")

print("\n" + "="*70 + "\n")

# Test 2: Check date range logic
print("Test 2: Checking date range calculation...")
today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
start_date = today - timedelta(days=365)
end_date = today - timedelta(days=1)
print(f"Today: {today.date()}")
print(f"Start date: {start_date.date()}")
print(f"End date: {end_date.date()}")

# Generate seasons
current_year = start_date.year
end_year = end_date.year
seasons = []
for year in range(current_year, end_year + 2):
    seasons.append(str(year))
    seasons.append(f"{year-1}-{year}")

print(f"Seasons to check: {seasons[:10]}")

print("\n" + "="*70 + "\n")

# Test 3: Try different season formats
print("Test 3: Testing different season formats for NBA (4387)...")
test_seasons = ['2024', '2024-2025', '2025', '2025-2026']
for season in test_seasons:
    try:
        url = f"{base_url}/eventsseason.php"
        params = {'id': 4387, 's': season}
        resp = requests.get(url, params=params, timeout=10)
        if resp.status_code == 200:
            data = resp.json()
            events = data.get('events')
            event_count = len(events) if events else 0
            if event_count > 0:
                sample_date = events[0].get('dateEvent', 'N/A')
                print(f"  Season {season}: {event_count} events (sample date: {sample_date})")
            else:
                print(f"  Season {season}: 0 events")
        else:
            print(f"  Season {season}: HTTP {resp.status_code}")
    except Exception as e:
        print(f"  Season {season}: Error - {e}")

print("\n" + "="*70 + "\n")

# Test 4: Check date filtering
print("Test 4: Testing date filtering...")
if resp.status_code == 200:
    data = resp.json()
    events = data.get('events', [])
    if events:
        print(f"Total events from API: {len(events)}")
        events_in_range = 0
        for event in events[:5]:  # Check first 5
            date_str = event.get('dateEvent', '')
            print(f"  Event date: {date_str}, Event: {event.get('strEvent', 'N/A')[:50]}")
            try:
                event_date = datetime.strptime(date_str, '%Y-%m-%d')
                if start_date <= event_date <= end_date:
                    events_in_range += 1
                    print(f"    -> IN RANGE")
                else:
                    print(f"    -> OUT OF RANGE (date is {event_date.date()})")
            except Exception as e:
                print(f"    -> Error parsing date: {e}")
