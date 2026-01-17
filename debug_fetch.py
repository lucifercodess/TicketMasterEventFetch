#!/usr/bin/env python3
"""Debug script to test fetch_historical_events.py"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from fetch_historical_events import HistoricalEventsFetcher
from datetime import datetime, timedelta

# Create fetcher
fetcher = HistoricalEventsFetcher()

# Test date range
today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
start_date = today - timedelta(days=365)
end_date = today - timedelta(days=1)

print(f"Date range: {start_date.date()} to {end_date.date()}")
print(f"Seasons to fetch: {fetcher._get_seasons_in_range(start_date, end_date)}")

# Test TheSportsDB fetch for just NBA
print("\nTesting NBA fetch...")
print(f"NBA League ID: {fetcher.SPORTS_LEAGUES['NBA']}")
print(f"API Key: {fetcher.thesportsdb_api_key}")
print(f"Base URL: {fetcher.thesportsdb_base_url}")

# Test a specific season
seasons = fetcher._get_seasons_in_range(start_date, end_date)
print(f"\nTrying first few seasons: {seasons[:6]}")

for season in seasons[:6]:
    try:
        url = f"{fetcher.thesportsdb_base_url}/{fetcher.thesportsdb_api_key}/eventsseason.php"
        params = {'id': fetcher.SPORTS_LEAGUES['NBA'], 's': season}
        print(f"\n  Testing season '{season}': {url}?id={params['id']}&s={season}")
        
        import requests
        response = requests.get(url, params=params, timeout=30)
        print(f"    Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            league_events = data.get('events', [])
            print(f"    Events returned: {len(league_events) if league_events else 0}")
            
            if league_events:
                sample_event = league_events[0]
                print(f"    Sample event date: {sample_event.get('dateEvent')}")
                print(f"    Sample event: {sample_event.get('strEvent', 'N/A')[:50]}")
                
                # Test normalization and date filtering
                normalized = fetcher._normalize_thesportsdb_event(sample_event, 'NBA')
                if normalized:
                    print(f"    Normalized event date: {normalized.get('event_date')}")
                    in_range = fetcher._is_in_date_range(normalized['event_date'], start_date, end_date)
                    print(f"    In date range: {in_range}")
        else:
            print(f"    Error: {response.text[:100]}")
            
    except Exception as e:
        print(f"    Exception: {e}")
        import traceback
        traceback.print_exc()
