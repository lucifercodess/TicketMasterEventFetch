#!/usr/bin/env python3
"""
Combined Historical Events Fetcher
Combines League APIs (comprehensive data) + TheSportsDB (venue/location data) + Ticketmaster
"""

import requests
import json
import csv
import os
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import time


class CombinedHistoricalFetcher:
    """Combined fetcher using multiple sources for comprehensive historical data."""
    
    def __init__(self, ticketmaster_api_key: Optional[str] = None):
        """Initialize the fetcher."""
        self.ticketmaster_api_key = ticketmaster_api_key
        self.thesportsdb_base_url = "https://www.thesportsdb.com/api/v1/json/123"
        self.ticketmaster_base_url = "https://app.ticketmaster.com/discovery/v2"
        self.venue_cache = {}
        self.team_cache = {}
    
    def fetch_all_historical(self, start_date: datetime, end_date: datetime) -> List[Dict]:
        """Fetch historical events from all sources and combine."""
        print(f"Fetching HISTORICAL sports events from {start_date.date()} to {end_date.date()}")
        print("=" * 70)
        print("Using: League APIs + TheSportsDB + Ticketmaster")
        print("=" * 70)
        print()
        
        all_events = []
        
        # Source 1: League APIs (NBA, MLB, NHL, NFL) - comprehensive data
        print("[1/3] Fetching from League APIs (NBA, MLB, NHL, NFL)...")
        try:
            from fetch_historical_from_leagues import LeagueHistoricalFetcher
            league_fetcher = LeagueHistoricalFetcher()
            
            nba_events = league_fetcher.fetch_nba_historical(start_date, end_date)
            mlb_events = league_fetcher.fetch_mlb_historical(start_date, end_date)
            nhl_events = league_fetcher.fetch_nhl_historical(start_date, end_date)
            nfl_events = league_fetcher.fetch_nfl_historical(start_date, end_date)
            
            league_events = nba_events + mlb_events + nhl_events + nfl_events
            print(f"  Found {len(league_events)} events from League APIs")
            
            # Enhance venue data from TheSportsDB
            print("  Enhancing venue data with TheSportsDB...")
            enhanced_league_events = self._enhance_venue_data(league_events)
            all_events.extend(enhanced_league_events)
        except Exception as e:
            print(f"  Warning: League APIs failed: {e}")
        
        print()
        
        # Source 2: TheSportsDB - additional events with location data
        print("[2/3] Fetching from TheSportsDB...")
        tsdb_events = self._fetch_thesportsdb_comprehensive(start_date, end_date)
        print(f"  Found {len(tsdb_events)} events from TheSportsDB")
        all_events.extend(tsdb_events)
        
        print()
        
        # Source 3: Ticketmaster - if API key provided
        if self.ticketmaster_api_key:
            print("[3/3] Fetching from Ticketmaster...")
            tm_events = self._fetch_ticketmaster_historical(start_date, end_date)
            print(f"  Found {len(tm_events)} events from Ticketmaster")
            all_events.extend(tm_events)
        else:
            print("[3/3] Skipping Ticketmaster (no API key)")
        
        print()
        print(f"Total events from all sources: {len(all_events)}")
        
        return all_events
    
    def _enhance_venue_data(self, events: List[Dict]) -> List[Dict]:
        """Enhance venue data using TheSportsDB for events missing location info."""
        enhanced = []
        
        for event in events:
            # Check if venue data is missing
            if not event.get('city') or not event.get('latitude'):
                # Try to get venue data from TheSportsDB
                venue_data = self._get_venue_from_thesportsdb(
                    event.get('venue_name', ''),
                    event.get('event_type', ''),
                    event.get('event_name', '')
                )
                
                # Enhance the event with venue data
                if venue_data.get('city'):
                    event['city'] = venue_data.get('city', event.get('city', ''))
                if venue_data.get('state'):
                    event['state'] = venue_data.get('state', event.get('state', ''))
                if venue_data.get('latitude'):
                    event['latitude'] = venue_data.get('latitude', event.get('latitude', ''))
                if venue_data.get('longitude'):
                    event['longitude'] = venue_data.get('longitude', event.get('longitude', ''))
                
                # Update location_name
                if event.get('city') or event.get('state'):
                    event['location_name'] = f"{event.get('city', '')}, {event.get('state', '')}".strip(', ')
            
            enhanced.append(event)
        
        return enhanced
    
    def _get_venue_from_thesportsdb(self, venue_name: str, league: str, event_name: str = "") -> Dict:
        """Get venue information from TheSportsDB."""
        cache_key = f"{league}_{venue_name}"
        if cache_key in self.venue_cache:
            return self.venue_cache[cache_key]
        
        venue_data = {'venue_name': '', 'city': '', 'state': '', 'latitude': '', 'longitude': ''}
        
        # Try searching by venue name first
        if venue_name and venue_name != 'NBA Arena':  # Skip placeholder names
            try:
                url = f"{self.thesportsdb_base_url}/searchvenues.php"
                params = {'v': venue_name}
                
                response = requests.get(url, params=params, timeout=10)
                if response.status_code == 200:
                    data = response.json()
                    venues = data.get('venues', [])
                    
                    if venues:
                        venue = venues[0]
                        venue_data = {
                            'venue_name': venue.get('strVenue', venue_name),
                            'city': venue.get('strCity', ''),
                            'state': venue.get('strState', ''),
                            'latitude': venue.get('strVenueLatitude', ''),
                            'longitude': venue.get('strVenueLongitude', '')
                        }
            except Exception:
                pass
        
        # If no venue data, try searching by team name from event
        if (not venue_data.get('city') or not venue_data.get('latitude')) and event_name:
            # Extract team name from event (e.g., "Lakers vs Celtics" -> try "Lakers")
            try:
                parts = event_name.split(' vs ')
                if len(parts) >= 2:
                    home_team = parts[1].strip()
                    # Search for team to get venue
                    team_venue_data = self._get_venue_from_team(home_team, league)
                    if team_venue_data.get('city'):
                        venue_data.update(team_venue_data)
            except Exception:
                pass
        
        self.venue_cache[cache_key] = venue_data
        time.sleep(0.2)  # Rate limiting
        
        return venue_data
    
    def _get_venue_from_team(self, team_name: str, league: str) -> Dict:
        """Get venue from team name using TheSportsDB."""
        cache_key = f"{league}_{team_name}"
        if cache_key in self.team_cache:
            return self.team_cache[cache_key]
        
        venue_data = {'venue_name': '', 'city': '', 'state': '', 'latitude': '', 'longitude': ''}
        
        try:
            url = f"{self.thesportsdb_base_url}/searchteams.php"
            params = {'t': team_name}
            
            response = requests.get(url, params=params, timeout=10)
            if response.status_code == 200:
                data = response.json()
                teams = data.get('teams', [])
                
                if teams:
                    team = teams[0]
                    venue_id = team.get('idStadium', '')
                    
                    if venue_id:
                        venue_url = f"{self.thesportsdb_base_url}/lookupvenue.php"
                        venue_params = {'id': venue_id}
                        
                        venue_response = requests.get(venue_url, params=venue_params, timeout=10)
                        if venue_response.status_code == 200:
                            venue_data_json = venue_response.json()
                            venues = venue_data_json.get('venues', [])
                            
                            if venues:
                                venue = venues[0]
                                venue_data = {
                                    'venue_name': venue.get('strVenue', ''),
                                    'city': venue.get('strCity', ''),
                                    'state': venue.get('strState', ''),
                                    'latitude': venue.get('strVenueLatitude', ''),
                                    'longitude': venue.get('strVenueLongitude', '')
                                }
            
            self.team_cache[cache_key] = venue_data
            time.sleep(0.2)
        except Exception:
            pass
        
        return venue_data
    
    def _fetch_thesportsdb_comprehensive(self, start_date: datetime, end_date: datetime) -> List[Dict]:
        """Fetch from TheSportsDB using comprehensive strategy."""
        events = []
        seen = set()
        
        SPORTS_LEAGUES = {
            'NBA': 4387, 'NFL': 4391, 'MLB': 4424, 'NHL': 4380,
            'MLS': 4346, 'WNBA': 4399, 'NCAA Basketball': 4425, 'NCAA Football': 4426
        }
        
        # Generate seasons
        seasons = []
        for year in range(start_date.year - 1, end_date.year + 2):
            seasons.append(str(year))
            seasons.append(f"{year-1}-{year}")
        
        for league_name, league_id in SPORTS_LEAGUES.items():
            # Fetch by seasons
            for season in seasons[:6]:  # Limit to avoid too many calls
                try:
                    url = f"{self.thesportsdb_base_url}/eventsseason.php"
                    params = {'id': league_id, 's': season}
                    
                    response = requests.get(url, params=params, timeout=30)
                    if response.status_code == 200:
                        data = response.json()
                        league_events = data.get('events', [])
                        
                        for event in league_events:
                            date_str = event.get('dateEvent', '')
                            if date_str:
                                try:
                                    event_date = datetime.strptime(date_str.split()[0], '%Y-%m-%d')
                                    if start_date <= event_date <= end_date:
                                        key = (event.get('idEvent', ''), date_str.split()[0])
                                        if key not in seen:
                                            normalized = self._normalize_thesportsdb_event(event, league_name)
                                            if normalized:
                                                events.append(normalized)
                                                seen.add(key)
                                except:
                                    pass
                    
                    time.sleep(0.2)
                except Exception:
                    pass
            
            # Also try past league events
            try:
                url = f"{self.thesportsdb_base_url}/eventspastleague.php"
                params = {'id': league_id}
                
                response = requests.get(url, params=params, timeout=30)
                if response.status_code == 200:
                    data = response.json()
                    league_events = data.get('events', [])
                    
                    for event in league_events:
                        date_str = event.get('dateEvent', '')
                        if date_str:
                            try:
                                event_date = datetime.strptime(date_str.split()[0], '%Y-%m-%d')
                                if start_date <= event_date <= end_date:
                                    key = (event.get('idEvent', ''), date_str.split()[0])
                                    if key not in seen:
                                        normalized = self._normalize_thesportsdb_event(event, league_name)
                                        if normalized:
                                            events.append(normalized)
                                            seen.add(key)
                            except:
                                pass
                
                time.sleep(0.2)
            except Exception:
                pass
        
        return events
    
    def _normalize_thesportsdb_event(self, event: Dict, league_name: str) -> Optional[Dict]:
        """Normalize TheSportsDB event."""
        try:
            date_str = event.get('dateEvent', '')
            if not date_str:
                return None
            
            event_date = datetime.strptime(date_str.split()[0], '%Y-%m-%d')
            
            home_team = event.get('strHomeTeam', '')
            away_team = event.get('strAwayTeam', '')
            
            if home_team and away_team:
                event_name = f"{away_team} vs {home_team}"
            else:
                event_name = event.get('strEvent', '') or f"{league_name} Event"
            
            return {
                'event_id': f"TSDB_{event.get('idEvent', '')}",
                'event_name': event_name,
                'event_type': league_name,
                'event_date': event_date.strftime('%Y-%m-%d'),
                'event_datetime': event_date.isoformat(),
                'venue_name': event.get('strVenue', ''),
                'city': event.get('strCity', ''),
                'state': event.get('strState', ''),
                'latitude': event.get('strVenueLatitude', '') or '',
                'longitude': event.get('strVenueLongitude', '') or '',
                'location_name': f"{event.get('strCity', '')}, {event.get('strState', '')}".strip(', '),
                'source': 'TheSportsDB',
                'url': event.get('strVideo', '') or ''
            }
        except:
            return None
    
    def _fetch_ticketmaster_historical(self, start_date: datetime, end_date: datetime) -> List[Dict]:
        """Fetch from Ticketmaster (limited historical data)."""
        if not self.ticketmaster_api_key:
            return []
        
        events = []
        current_start = start_date
        
        while current_start < end_date:
            current_end = min(current_start + timedelta(days=30), end_date)
            
            try:
                url = f"{self.ticketmaster_base_url}/events.json"
                params = {
                    'apikey': self.ticketmaster_api_key,
                    'countryCode': 'US',
                    'classificationName': 'Sports',
                    'startDateTime': current_start.strftime('%Y-%m-%dT%H:%M:%SZ'),
                    'endDateTime': current_end.strftime('%Y-%m-%dT%H:%M:%SZ'),
                    'size': 200,
                    'page': 0
                }
                
                response = requests.get(url, params=params, timeout=30)
                if response.status_code == 200:
                    data = response.json()
                    page_events = data.get('_embedded', {}).get('events', [])
                    
                    for event in page_events:
                        normalized = self._normalize_ticketmaster_event(event)
                        if normalized:
                            events.append(normalized)
                
                time.sleep(0.5)
            except Exception:
                pass
            
            current_start = current_end
        
        return events
    
    def _normalize_ticketmaster_event(self, event: Dict) -> Optional[Dict]:
        """Normalize Ticketmaster event."""
        try:
            dates = event.get('dates', {}).get('start', {})
            event_date_str = dates.get('localDate') or dates.get('dateTime', '')
            if not event_date_str:
                return None
            
            event_date = datetime.fromisoformat(event_date_str.replace('Z', '+00:00')) if 'T' in event_date_str else datetime.strptime(event_date_str, '%Y-%m-%d')
            
            venues = event.get('_embedded', {}).get('venues', [])
            if not venues:
                return None
            
            venue = venues[0]
            location = venue.get('location', {})
            
            return {
                'event_id': f"TM_{event.get('id', '')}",
                'event_name': event.get('name', ''),
                'event_type': 'Sports',
                'event_date': event_date.strftime('%Y-%m-%d'),
                'event_datetime': event_date.isoformat(),
                'venue_name': venue.get('name', ''),
                'city': venue.get('city', {}).get('name', ''),
                'state': venue.get('state', {}).get('stateCode', '') or venue.get('state', {}).get('name', ''),
                'latitude': str(location.get('latitude', '')) if location.get('latitude') else '',
                'longitude': str(location.get('longitude', '')) if location.get('longitude') else '',
                'location_name': f"{venue.get('city', {}).get('name', '')}, {venue.get('state', {}).get('stateCode', '')}".strip(', '),
                'source': 'Ticketmaster',
                'url': event.get('url', '')
            }
        except:
            return None
    
    def deduplicate_events(self, events: List[Dict]) -> List[Dict]:
        """Remove duplicate events."""
        seen = set()
        unique = []
        
        for event in events:
            key = (
                event.get('event_name', '').lower().strip(),
                event.get('event_date', ''),
                event.get('venue_name', '').lower().strip()
            )
            
            if key not in seen and all(key):
                seen.add(key)
                unique.append(event)
        
        print(f"\nDeduplicated: {len(events)} -> {len(unique)} events")
        return unique
    
    def export_to_csv(self, events: List[Dict], filename: str = "output/historical_sports_events_combined.csv"):
        """Export to CSV."""
        if not events:
            return
        
        os.makedirs("output", exist_ok=True)
        
        fieldnames = list(events[0].keys())
        with open(filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(events)
        
        print(f"Created CSV file: {filename} ({len(events)} events)")
    
    def export_to_json(self, events: List[Dict], filename: str = "output/historical_sports_events_combined.json"):
        """Export to JSON."""
        if not events:
            return
        
        os.makedirs("output", exist_ok=True)
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(events, f, indent=2, ensure_ascii=False)
        
        print(f"Created JSON file: {filename} ({len(events)} events)")


def main():
    """Main entry point."""
    import sys
    
    ticketmaster_api_key = os.environ.get('TICKETMASTER_API_KEY')
    if len(sys.argv) > 1:
        ticketmaster_api_key = sys.argv[1]
    
    # Default API key
    if not ticketmaster_api_key:
        ticketmaster_api_key = 'MMbuVt24GkJpW4dxsDpwWew1dKFGyE3K'
    
    fetcher = CombinedHistoricalFetcher(ticketmaster_api_key=ticketmaster_api_key)
    
    today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    start_date = today - timedelta(days=365)
    end_date = today - timedelta(days=1)
    
    events = fetcher.fetch_all_historical(start_date, end_date)
    
    # Sort and deduplicate
    events.sort(key=lambda x: x.get('event_date', ''))
    unique_events = fetcher.deduplicate_events(events)
    
    # Export
    print("\nExporting to CSV...")
    fetcher.export_to_csv(unique_events)
    
    print("\nExporting to JSON...")
    fetcher.export_to_json(unique_events)
    
    print(f"\n{'='*70}")
    print(f"✓ Complete! Processed {len(unique_events)} unique historical sports events")
    print(f"  Date range: {start_date.date()} to {end_date.date()}")
    
    if unique_events:
        dates = [e['event_date'] for e in unique_events]
        print(f"  Actual date range: {min(dates)} to {max(dates)}")
        
        # Source breakdown
        sources = {}
        for e in unique_events:
            src = e.get('source', 'Unknown')
            sources[src] = sources.get(src, 0) + 1
        
        print(f"\n  Events by source:")
        for src, count in sorted(sources.items(), key=lambda x: -x[1]):
            print(f"    {src}: {count} events")


if __name__ == "__main__":
    main()
