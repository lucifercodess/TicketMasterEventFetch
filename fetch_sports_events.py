#!/usr/bin/env python3
"""
Sports Events Data Fetcher
Fetches historical (past 12 months) and scheduled (next 90 days) sports events in the US
from Ticketmaster Discovery API and TheSportsDB API.
Exports data to CSV and JSON files with 100MB size limit per file.
"""

import requests
import json
import csv
import os
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import time

# Try to load python-dotenv for .env file support (optional)
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # python-dotenv not installed, skip .env loading


class SportsEventsFetcher:
    """Main class to fetch and process sports events data."""
    
    # TheSportsDB league IDs for major US sports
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
    
    MAX_FILE_SIZE_MB = 100
    MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024
    
    def __init__(self, ticketmaster_api_key: Optional[str] = None):
        """
        Initialize the fetcher.
        
        Args:
            ticketmaster_api_key: API key for Ticketmaster Discovery API
        """
        self.ticketmaster_api_key = ticketmaster_api_key
        self.ticketmaster_base_url = "https://app.ticketmaster.com/discovery/v2"
        self.thesportsdb_base_url = "https://www.thesportsdb.com/api/v1/json"
        self.events: List[Dict] = []
        
    def fetch_ticketmaster_events(self, start_date: datetime, end_date: datetime) -> List[Dict]:
        """
        Fetch sports events from Ticketmaster Discovery API.
        
        Args:
            start_date: Start date for events
            end_date: End date for events
            
        Returns:
            List of normalized event dictionaries
        """
        if not self.ticketmaster_api_key:
            print("Warning: No Ticketmaster API key provided. Skipping Ticketmaster events.")
            return []
        
        events = []
        # Split into 30-day chunks to avoid paging limits
        current_start = start_date
        
        while current_start < end_date:
            current_end = min(current_start + timedelta(days=30), end_date)
            page = 0
            page_size = 200
            max_pages = 5  # Limit to avoid hitting 1000 item limit
            
            print(f"Fetching Ticketmaster events from {current_start.date()} to {current_end.date()}")
            
            while page < max_pages:
                try:
                    url = f"{self.ticketmaster_base_url}/events.json"
                    params = {
                        'apikey': self.ticketmaster_api_key,
                        'countryCode': 'US',
                        'classificationName': 'Sports',
                        'startDateTime': current_start.strftime('%Y-%m-%dT%H:%M:%SZ'),
                        'endDateTime': current_end.strftime('%Y-%m-%dT%H:%M:%SZ'),
                        'size': page_size,
                        'page': page
                    }
                    
                    response = requests.get(url, params=params, timeout=30)
                    response.raise_for_status()
                    data = response.json()
                    
                    embedded = data.get('_embedded', {})
                    page_events = embedded.get('events', [])
                    
                    if not page_events:
                        break
                    
                    for event in page_events:
                        normalized_event = self._normalize_ticketmaster_event(event)
                        if normalized_event:
                            events.append(normalized_event)
                    
                    # Check if there are more pages
                    page_info = data.get('page', {})
                    if page_info.get('number') >= page_info.get('totalPages', 1) - 1:
                        break
                    
                    page += 1
                    time.sleep(0.5)  # Rate limiting
                    
                except requests.exceptions.RequestException as e:
                    print(f"Error fetching Ticketmaster events (page {page}): {e}")
                    break
            
            current_start = current_end
        
        print(f"Fetched {len(events)} events from Ticketmaster")
        return events
    
    def _normalize_ticketmaster_event(self, event: Dict) -> Optional[Dict]:
        """Normalize a Ticketmaster event to our standard format."""
        try:
            # Get event date
            dates = event.get('dates', {}).get('start', {})
            event_date_str = dates.get('localDate') or dates.get('dateTime', '')
            if not event_date_str:
                return None
            
            # Parse date
            try:
                if 'T' in event_date_str:
                    event_date = datetime.fromisoformat(event_date_str.replace('Z', '+00:00'))
                else:
                    event_date = datetime.strptime(event_date_str, '%Y-%m-%d')
            except ValueError:
                return None
            
            # Get venue information
            venues = event.get('_embedded', {}).get('venues', [])
            if not venues:
                return None
            
            venue = venues[0]
            location = venue.get('location', {})
            
            # Extract event type from classifications
            event_type = 'Sports'
            classifications = event.get('classifications', [])
            if classifications:
                segment = classifications[0].get('segment', {})
                genre = classifications[0].get('genre', {})
                sub_genre = classifications[0].get('subGenre', {})
                
                if sub_genre.get('name'):
                    event_type = sub_genre.get('name')
                elif genre.get('name'):
                    event_type = genre.get('name')
                elif segment.get('name'):
                    event_type = segment.get('name')
            
            # Get city and state
            city = venue.get('city', {}).get('name', '')
            state = venue.get('state', {}).get('stateCode', '') or venue.get('state', {}).get('name', '')
            
            # Get coordinates
            latitude = location.get('latitude')
            longitude = location.get('longitude')
            
            # Try to get coordinates from address if not in location
            if not latitude or not longitude:
                address = venue.get('address', {})
                if 'line1' in address:
                    # Could geocode here, but for now we'll skip
                    pass
            
            normalized = {
                'event_id': f"TM_{event.get('id', '')}",
                'event_name': event.get('name', ''),
                'event_type': event_type,
                'event_date': event_date.strftime('%Y-%m-%d'),
                'event_datetime': event_date.isoformat(),
                'venue_name': venue.get('name', ''),
                'city': city,
                'state': state,
                'latitude': str(latitude) if latitude else '',
                'longitude': str(longitude) if longitude else '',
                'location_name': f"{city}, {state}".strip(', '),
                'source': 'Ticketmaster',
                'url': event.get('url', '')
            }
            
            return normalized
            
        except Exception as e:
            print(f"Error normalizing Ticketmaster event: {e}")
            return None
    
    def fetch_thesportsdb_events(self, start_date: datetime, end_date: datetime) -> List[Dict]:
        """
        Fetch sports events from TheSportsDB API.
        
        Args:
            start_date: Start date for events
            end_date: End date for events
            
        Returns:
            List of normalized event dictionaries
        """
        events = []
        today = datetime.now()
        
        # Fetch past events for each league
        if start_date < today:
            print(f"Fetching past events from TheSportsDB (leagues: {list(self.SPORTS_LEAGUES.keys())})")
            for league_name, league_id in self.SPORTS_LEAGUES.items():
                try:
                    # TheSportsDB past events endpoint
                    url = f"{self.thesportsdb_base_url}/1/eventspastleague.php"
                    params = {'id': league_id}
                    
                    response = requests.get(url, params=params, timeout=30)
                    response.raise_for_status()
                    data = response.json()
                    
                    league_events = data.get('events', [])
                    if league_events:
                        for event in league_events:
                            normalized_event = self._normalize_thesportsdb_event(event, league_name)
                            if normalized_event and self._is_in_date_range(normalized_event['event_date'], start_date, end_date):
                                events.append(normalized_event)
                    
                    time.sleep(1)  # Rate limiting for free API
                    
                except Exception as e:
                    print(f"Error fetching past events for {league_name}: {e}")
        
        # Fetch upcoming events for each league
        if end_date > today:
            print(f"Fetching upcoming events from TheSportsDB (leagues: {list(self.SPORTS_LEAGUES.keys())})")
            for league_name, league_id in self.SPORTS_LEAGUES.items():
                try:
                    # TheSportsDB upcoming events endpoint
                    url = f"{self.thesportsdb_base_url}/1/eventsnextleague.php"
                    params = {'id': league_id}
                    
                    response = requests.get(url, params=params, timeout=30)
                    response.raise_for_status()
                    data = response.json()
                    
                    league_events = data.get('events', [])
                    if league_events:
                        for event in league_events:
                            normalized_event = self._normalize_thesportsdb_event(event, league_name)
                            if normalized_event and self._is_in_date_range(normalized_event['event_date'], start_date, end_date):
                                events.append(normalized_event)
                    
                    time.sleep(1)  # Rate limiting for free API
                    
                except Exception as e:
                    print(f"Error fetching upcoming events for {league_name}: {e}")
        
        print(f"Fetched {len(events)} events from TheSportsDB")
        return events
    
    def _normalize_thesportsdb_event(self, event: Dict, league_name: str) -> Optional[Dict]:
        """Normalize a TheSportsDB event to our standard format."""
        try:
            # Get event date
            date_str = event.get('dateEvent', '')
            if not date_str:
                return None
            
            try:
                event_date = datetime.strptime(date_str, '%Y-%m-%d')
            except ValueError:
                # Try with time
                try:
                    event_date = datetime.strptime(date_str, '%Y-%m-%d %H:%M:%S')
                except ValueError:
                    return None
            
            # Get venue information
            str_venue = event.get('strVenue', '')
            str_city = event.get('strCity', '')
            str_state = event.get('strState', '')
            
            # TheSportsDB doesn't always provide lat/long directly
            # We'll leave these empty - could geocode if needed
            latitude = event.get('strVenueLatitude', '') or ''
            longitude = event.get('strVenueLongitude', '') or ''
            
            # Create event name from teams
            str_home_team = event.get('strHomeTeam', '')
            str_away_team = event.get('strAwayTeam', '')
            if str_home_team and str_away_team:
                event_name = f"{str_away_team} vs {str_home_team}"
            else:
                event_name = event.get('strEvent', '') or event.get('strEventAlternate', '') or f"{league_name} Event"
            
            normalized = {
                'event_id': f"TSDB_{event.get('idEvent', '')}",
                'event_name': event_name,
                'event_type': league_name,
                'event_date': event_date.strftime('%Y-%m-%d'),
                'event_datetime': event_date.isoformat(),
                'venue_name': str_venue,
                'city': str_city,
                'state': str_state,
                'latitude': latitude,
                'longitude': longitude,
                'location_name': f"{str_city}, {str_state}".strip(', '),
                'source': 'TheSportsDB',
                'url': event.get('strVideo', '') or ''
            }
            
            return normalized
            
        except Exception as e:
            print(f"Error normalizing TheSportsDB event: {e}")
            return None
    
    def _is_in_date_range(self, date_str: str, start_date: datetime, end_date: datetime) -> bool:
        """Check if a date string is within the specified range."""
        try:
            event_date = datetime.strptime(date_str, '%Y-%m-%d')
            return start_date <= event_date <= end_date
        except ValueError:
            return False
    
    def deduplicate_events(self, events: List[Dict]) -> List[Dict]:
        """Remove duplicate events based on event name, date, and venue."""
        seen = set()
        unique_events = []
        
        for event in events:
            # Create a unique key from event name, date, and venue
            key = (
                event.get('event_name', '').lower().strip(),
                event.get('event_date', ''),
                event.get('venue_name', '').lower().strip()
            )
            
            if key not in seen and all(key):  # Skip if key components are empty
                seen.add(key)
                unique_events.append(event)
        
        print(f"Deduplicated: {len(events)} -> {len(unique_events)} events")
        return unique_events
    
    def export_to_json(self, events: List[Dict], base_filename: str = "sports_events"):
        """Export events to JSON files with 100MB size limit per file."""
        output_dir = "output"
        os.makedirs(output_dir, exist_ok=True)
        
        file_index = 0
        current_batch = []
        current_size = 0
        
        for event in events:
            event_json = json.dumps(event) + '\n'
            event_size = len(event_json.encode('utf-8'))
            
            if current_size + event_size > self.MAX_FILE_SIZE_BYTES and current_batch:
                # Write current batch
                filename = f"{output_dir}/{base_filename}_{file_index:03d}.json"
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(current_batch, f, indent=2, ensure_ascii=False)
                print(f"Created JSON file: {filename} ({len(current_batch)} events, {current_size / 1024 / 1024:.2f} MB)")
                
                # Reset for next batch
                current_batch = []
                current_size = 0
                file_index += 1
            
            current_batch.append(event)
            current_size += event_size
        
        # Write remaining batch
        if current_batch:
            filename = f"{output_dir}/{base_filename}_{file_index:03d}.json"
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(current_batch, f, indent=2, ensure_ascii=False)
            print(f"Created JSON file: {filename} ({len(current_batch)} events, {current_size / 1024 / 1024:.2f} MB)")
    
    def export_to_csv(self, events: List[Dict], base_filename: str = "sports_events"):
        """Export events to CSV files with 100MB size limit per file."""
        if not events:
            return
        
        output_dir = "output"
        os.makedirs(output_dir, exist_ok=True)
        
        # Get all fieldnames from first event
        fieldnames = list(events[0].keys())
        
        file_index = 0
        current_batch = []
        current_size = 0
        
        # Estimate header size
        header = ','.join(fieldnames) + '\n'
        header_size = len(header.encode('utf-8'))
        
        for event in events:
            # Create CSV row
            row_dict = {field: str(event.get(field, '')) for field in fieldnames}
            
            # Estimate row size (approximate)
            row_size = sum(len(str(v).encode('utf-8')) for v in row_dict.values()) + len(fieldnames)
            
            if current_size + row_size + header_size > self.MAX_FILE_SIZE_BYTES and current_batch:
                # Write current batch
                filename = f"{output_dir}/{base_filename}_{file_index:03d}.csv"
                with open(filename, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.DictWriter(f, fieldnames=fieldnames)
                    writer.writeheader()
                    writer.writerows(current_batch)
                
                file_size = os.path.getsize(filename)
                print(f"Created CSV file: {filename} ({len(current_batch)} events, {file_size / 1024 / 1024:.2f} MB)")
                
                # Reset for next batch
                current_batch = []
                current_size = 0
                file_index += 1
            
            current_batch.append(row_dict)
            current_size += row_size
        
        # Write remaining batch
        if current_batch:
            filename = f"{output_dir}/{base_filename}_{file_index:03d}.csv"
            with open(filename, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(current_batch)
            
            file_size = os.path.getsize(filename)
            print(f"Created CSV file: {filename} ({len(current_batch)} events, {file_size / 1024 / 1024:.2f} MB)")
    
    def fetch_all_events(self, historical_months: int = 12, upcoming_days: int = 90):
        """
        Fetch all sports events for the specified time period.
        
        Args:
            historical_months: Number of months of historical data (default: 12)
            upcoming_days: Number of days of upcoming data (default: 90)
        """
        today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        start_date = today - timedelta(days=historical_months * 30)
        end_date = today + timedelta(days=upcoming_days)
        
        print(f"Fetching sports events from {start_date.date()} to {end_date.date()}")
        print("=" * 60)
        
        # Fetch from both APIs
        tm_events = self.fetch_ticketmaster_events(start_date, end_date)
        tsdb_events = self.fetch_thesportsdb_events(start_date, end_date)
        
        # Combine and deduplicate
        all_events = tm_events + tsdb_events
        print(f"\nTotal events fetched: {len(all_events)}")
        
        # Sort by date
        all_events.sort(key=lambda x: x.get('event_date', ''))
        
        # Deduplicate
        unique_events = self.deduplicate_events(all_events)
        
        # Export to both formats
        print("\nExporting to JSON...")
        self.export_to_json(unique_events)
        
        print("\nExporting to CSV...")
        self.export_to_csv(unique_events)
        
        print(f"\n✓ Complete! Processed {len(unique_events)} unique sports events")
        return unique_events


def main():
    """Main entry point."""
    import sys
    
    # Get API key from environment variable or command line
    ticketmaster_api_key = os.environ.get('TICKETMASTER_API_KEY')
    
    if len(sys.argv) > 1:
        ticketmaster_api_key = sys.argv[1]
    
    fetcher = SportsEventsFetcher(ticketmaster_api_key=ticketmaster_api_key)
    fetcher.fetch_all_events(historical_months=12, upcoming_days=90)


if __name__ == "__main__":
    main()
