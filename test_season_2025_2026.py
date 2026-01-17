#!/usr/bin/env python3
"""Test specifically for 2025-2026 season"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from fetch_historical_events import HistoricalEventsFetcher
from datetime import datetime, timedelta
import requests

fetcher = HistoricalEventsFetcher()

# Get actual date range
today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
start_date = today - timedelta(days=365)
end_date = today - timedelta(days=1)

print(f"Date range: {start_date.date()} to {end_date.date()}")

# Test 2025-2026 season directly
print("\nTesting 2025-2026 season for NBA...")
url = f"{fetcher.thesportsdb_base_url}/{fetcher.thesportsdb_api_key}/eventsseason.php"
params = {'id': 4387, 's': '2025-2026'}

response = requests.get(url, params=params, timeout=30)
if response.status_code == 200:
    data = response.json()
    league_events = data.get('events', [])
    print(f"Events returned: {len(league_events) if league_events else 0}")
    
    if league_events:
        events_in_range = 0
        events_out_of_range = 0
        
        for event in league_events:
            normalized = fetcher._normalize_thesportsdb_event(event, 'NBA')
            if normalized:
                event_date_str = normalized['event_date']
                in_range = fetcher._is_in_date_range(event_date_str, start_date, end_date)
                
                if in_range:
                    events_in_range += 1
                    if events_in_range <= 3:  # Show first 3
                        print(f"  IN RANGE: {event_date_str} - {normalized['event_name'][:50]}")
                else:
                    events_out_of_range += 1
                    if events_out_of_range <= 3:  # Show first 3
                        print(f"  OUT OF RANGE: {event_date_str} - {normalized['event_name'][:50]}")
        
        print(f"\nSummary: {events_in_range} in range, {events_out_of_range} out of range")
        print(f"Total events: {len(league_events)}")
    else:
        print("No events returned")
else:
    print(f"HTTP {response.status_code}: {response.text[:200]}")
