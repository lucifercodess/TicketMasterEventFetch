#!/usr/bin/env python3
"""
TheSportsDB-only Historical Events Fetcher
Focuses exclusively on TheSportsDB with aggressive querying strategies
"""

import requests
import json
import csv
import os
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import time

class TheSportsDBFetcher:
    """Fetcher for historical sports events using only TheSportsDB."""
    
    SPORTS_LEAGUES = {
        'NBA': 4387,
        'NFL': 4391,
        'MLB': 4424,
        'NHL': 4380,
        'MLS': 4346,
        'WNBA': 4399,
        'NCAA Basketball': 4425,
        'NCAA Football': 4426
    }
    
    def __init__(self, api_key: str = "123"):
        """Initialize the fetcher."""
        self.api_key = api_key
        self.base_url = "https://www.thesportsdb.com/api/v1/json"
        self.events = []
        self.seen_events = set()
    
    def fetch_all_historical(self, start_date: datetime, end_date: datetime) -> List[Dict]:
        """Fetch all historical events using multiple strategies."""
        print(f"Fetching historical events from TheSportsDB")
        print(f"Date range: {start_date.date()} to {end_date.date()}")
        print("=" * 70)
        
        # Strategy 1: Fetch by seasons
        print("\n[Strategy 1] Fetching by seasons...")
        self._fetch_by_seasons(start_date, end_date)
        
        # Strategy 2: Fetch past league events
        print("\n[Strategy 2] Fetching past league events...")
        self._fetch_past_league_events(start_date, end_date)
        
        # Strategy 3: Try eventslast.php for each league
        print("\n[Strategy 3] Fetching last events...")
        self._fetch_last_events(start_date, end_date)
        
        # Strategy 4: Try eventsnext.php and filter for past
        print("\n[Strategy 4] Fetching upcoming events (may include some in range)...")
        self._fetch_next_events(start_date, end_date)
        
        print(f"\n{'='*70}")
        print(f"Total unique events found: {len(self.events)}")
        return self.events
    
    def _fetch_by_seasons(self, start_date: datetime, end_date: datetime):
        """Fetch events by season for each league."""
        # Generate comprehensive season list
        seasons = []
        current_year = start_date.year
        end_year = end_date.year
        
        # Add seasons for 2 years before to 1 year after
        for year in range(current_year - 2, end_year + 2):
            seasons.append(str(year))
            seasons.append(f"{year-1}-{year}")
            seasons.append(f"{year}-{year+1}")
        
        # Remove duplicates while preserving order
        seasons = list(dict.fromkeys(seasons))
        
        total_season_events = 0
        
        for league_name, league_id in self.SPORTS_LEAGUES.items():
            league_count = 0
            
            for season in seasons:
                try:
                    url = f"{self.base_url}/{self.api_key}/eventsseason.php"
                    params = {'id': league_id, 's': season}
                    
                    response = requests.get(url, params=params, timeout=30)
                    if response.status_code == 200:
                        data = response.json()
                        league_events = data.get('events', [])
                        
                        if league_events:
                            added = 0
                            for event in league_events:
                                event_id = event.get('idEvent', '')
                                date_str = event.get('dateEvent', '')
                                
                                if event_id and date_str:
                                    try:
                                        event_date = datetime.strptime(date_str.split()[0], '%Y-%m-%d')
                                        if start_date <= event_date <= end_date:
                                            key = (event_id, date_str.split()[0])
                                            if key not in self.seen_events:
                                                normalized = self._normalize_event(event, league_name)
                                                if normalized:
                                                    self.events.append(normalized)
                                                    self.seen_events.add(key)
                                                    added += 1
                                                    league_count += 1
                                    except:
                                        pass
                    
                    time.sleep(0.2)  # Rate limiting
                except Exception as e:
                    pass
            
            if league_count > 0:
                print(f"  {league_name}: {league_count} events")
                total_season_events += league_count
        
        print(f"  Strategy 1 total: {total_season_events} events")
    
    def _fetch_past_league_events(self, start_date: datetime, end_date: datetime):
        """Fetch past league events."""
        total_past_events = 0
        
        for league_name, league_id in self.SPORTS_LEAGUES.items():
            try:
                url = f"{self.base_url}/{self.api_key}/eventspastleague.php"
                params = {'id': league_id}
                
                response = requests.get(url, params=params, timeout=30)
                if response.status_code == 200:
                    data = response.json()
                    league_events = data.get('events', [])
                    
                    if league_events:
                        added = 0
                        for event in league_events:
                            event_id = event.get('idEvent', '')
                            date_str = event.get('dateEvent', '')
                            
                            if event_id and date_str:
                                try:
                                    event_date = datetime.strptime(date_str.split()[0], '%Y-%m-%d')
                                    if start_date <= event_date <= end_date:
                                        key = (event_id, date_str.split()[0])
                                        if key not in self.seen_events:
                                            normalized = self._normalize_event(event, league_name)
                                            if normalized:
                                                self.events.append(normalized)
                                                self.seen_events.add(key)
                                                added += 1
                                except:
                                    pass
                        
                        if added > 0:
                            print(f"  {league_name}: {added} events")
                            total_past_events += added
                
                time.sleep(0.2)
            except Exception:
                pass
        
        print(f"  Strategy 2 total: {total_past_events} events")
    
    def _fetch_last_events(self, start_date: datetime, end_date: datetime):
        """Try eventslast.php endpoint if available."""
        # Note: This endpoint may not exist, but we'll try
        pass  # Skip for now as endpoint may not exist
    
    def _fetch_next_events(self, start_date: datetime, end_date: datetime):
        """Fetch upcoming events that might fall in our range."""
        total_next_events = 0
        
        for league_name, league_id in self.SPORTS_LEAGUES.items():
            try:
                url = f"{self.base_url}/{self.api_key}/eventsnextleague.php"
                params = {'id': league_id}
                
                response = requests.get(url, params=params, timeout=30)
                if response.status_code == 200:
                    data = response.json()
                    league_events = data.get('events', [])
                    
                    if league_events:
                        added = 0
                        for event in league_events:
                            event_id = event.get('idEvent', '')
                            date_str = event.get('dateEvent', '')
                            
                            if event_id and date_str:
                                try:
                                    event_date = datetime.strptime(date_str.split()[0], '%Y-%m-%d')
                                    if start_date <= event_date <= end_date:
                                        key = (event_id, date_str.split()[0])
                                        if key not in self.seen_events:
                                            normalized = self._normalize_event(event, league_name)
                                            if normalized:
                                                self.events.append(normalized)
                                                self.seen_events.add(key)
                                                added += 1
                                except:
                                    pass
                        
                        if added > 0:
                            print(f"  {league_name}: {added} events")
                            total_next_events += added
                
                time.sleep(0.2)
            except Exception:
                pass
        
        print(f"  Strategy 4 total: {total_next_events} events")
    
    def _normalize_event(self, event: Dict, league_name: str) -> Optional[Dict]:
        """Normalize event to standard format."""
        try:
            date_str = event.get('dateEvent', '')
            if not date_str:
                return None
            
            try:
                event_date = datetime.strptime(date_str.split()[0], '%Y-%m-%d')
            except:
                return None
            
            venue_name = event.get('strVenue', '')
            city = event.get('strCity', '')
            state = event.get('strState', '')
            latitude = event.get('strVenueLatitude', '') or ''
            longitude = event.get('strVenueLongitude', '') or ''
            
            home_team = event.get('strHomeTeam', '')
            away_team = event.get('strAwayTeam', '')
            
            if home_team and away_team:
                event_name = f"{away_team} vs {home_team}"
            else:
                event_name = event.get('strEvent', '') or event.get('strEventAlternate', '') or f"{league_name} Event"
            
            return {
                'event_id': f"TSDB_{event.get('idEvent', '')}",
                'event_name': event_name,
                'event_type': league_name,
                'event_date': event_date.strftime('%Y-%m-%d'),
                'event_datetime': event_date.isoformat(),
                'venue_name': venue_name,
                'city': city,
                'state': state,
                'latitude': latitude,
                'longitude': longitude,
                'location_name': f"{city}, {state}".strip(', '),
                'source': 'TheSportsDB',
                'url': event.get('strVideo', '') or ''
            }
        except:
            return None
    
    def export_to_csv(self, events: List[Dict], filename: str = "output/historical_thesportsdb_events.csv"):
        """Export events to CSV."""
        if not events:
            print("No events to export")
            return
        
        os.makedirs("output", exist_ok=True)
        
        fieldnames = list(events[0].keys())
        with open(filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(events)
        
        print(f"\nExported {len(events)} events to {filename}")


def main():
    """Main entry point."""
    fetcher = TheSportsDBFetcher()
    
    today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    start_date = today - timedelta(days=365)
    end_date = today - timedelta(days=1)
    
    events = fetcher.fetch_all_historical(start_date, end_date)
    
    # Sort by date
    events.sort(key=lambda x: x.get('event_date', ''))
    
    # Export
    fetcher.export_to_csv(events)
    
    print(f"\n✓ Complete! Found {len(events)} unique historical events")


if __name__ == "__main__":
    main()
