#!/usr/bin/env python3
"""
Historical Sports Events Fetcher - Past 12 Months Only
Fetches historical sports events from the past 12 months in the US.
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


class HistoricalEventsFetcher:
    """Fetcher for historical sports events (past 12 months only)."""
    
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
    
    def __init__(self, ticketmaster_api_key: Optional[str] = None, thesportsdb_api_key: Optional[str] = None):
        """Initialize the fetcher."""
        self.ticketmaster_api_key = ticketmaster_api_key
        self.thesportsdb_api_key = thesportsdb_api_key or "123"  # Free API key
        self.ticketmaster_base_url = "https://app.ticketmaster.com/discovery/v2"
        self.thesportsdb_base_url = "https://www.thesportsdb.com/api/v1/json"
        
        # League API endpoints (free, no API key needed)
        self.nba_base_url = "https://stats.nba.com/stats"
        self.mlb_base_url = "https://statsapi.mlb.com/api/v1"
        self.nhl_base_url = "https://api-web.nhl.com/v1"
        self.nfl_api_url = "https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard"
        
        # Cache for team/venue lookups
        self.team_cache = {}
        self.venue_cache = {}
    
    def fetch_ticketmaster_historical(self, start_date: datetime, end_date: datetime) -> List[Dict]:
        """Fetch historical events from Ticketmaster API."""
        if not self.ticketmaster_api_key:
            print("Warning: No Ticketmaster API key provided. Skipping Ticketmaster events.")
            return []
        
        events = []
        current_start = start_date
        total_chunks = 0
        chunks_with_events = 0
        
        # Use 30-day chunks for historical data
        while current_start < end_date:
            current_end = min(current_start + timedelta(days=30), end_date)
            page = 0
            page_size = 200
            max_pages = 10  # Increased from 5 to get more events
            chunk_events = 0
            
            print(f"Fetching Ticketmaster historical events from {current_start.date()} to {current_end.date()}...")
            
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
                    
                    # Check for API errors
                    if response.status_code != 200:
                        error_data = response.json() if response.content else {}
                        error_msg = error_data.get('fault', {}).get('faultstring', f'HTTP {response.status_code}')
                        print(f"  Error: {error_msg}")
                        if response.status_code == 403:
                            print("  Note: This might indicate Ticketmaster doesn't allow historical data access")
                        break
                    
                    data = response.json()
                    
                    # Check for errors in response
                    if 'fault' in data:
                        print(f"  API Error: {data.get('fault', {}).get('faultstring', 'Unknown error')}")
                        break
                    
                    embedded = data.get('_embedded', {})
                    page_events = embedded.get('events', [])
                    
                    if not page_events:
                        break
                    
                    page_count = len(page_events)
                    chunk_events += page_count
                    
                    for event in page_events:
                        normalized_event = self._normalize_ticketmaster_event(event)
                        if normalized_event:
                            events.append(normalized_event)
                    
                    # Check if there are more pages
                    page_info = data.get('page', {})
                    total_pages = page_info.get('totalPages', 1)
                    current_page = page_info.get('number', 0)
                    
                    if current_page >= total_pages - 1:
                        break
                    
                    page += 1
                    time.sleep(0.5)  # Rate limiting
                    
                except requests.exceptions.RequestException as e:
                    print(f"  Error fetching (page {page}): {e}")
                    break
                except Exception as e:
                    print(f"  Unexpected error (page {page}): {e}")
                    break
            
            total_chunks += 1
            if chunk_events > 0:
                chunks_with_events += 1
                print(f"  Found {chunk_events} events in this chunk")
            else:
                print(f"  No events found in this date range")
            
            current_start = current_end
            time.sleep(0.5)  # Small delay between chunks
        
        print(f"  Found {len(events)} total historical events from Ticketmaster ({chunks_with_events}/{total_chunks} chunks had events)")
        return events
    
    def fetch_thesportsdb_historical(self, start_date: datetime, end_date: datetime) -> List[Dict]:
        """Fetch historical events from TheSportsDB API using multiple strategies for comprehensive coverage."""
        events = []
        
        print(f"Fetching historical events from TheSportsDB (leagues: {list(self.SPORTS_LEAGUES.keys())})")
        
        # Strategy 1: Generate more season combinations for better coverage
        seasons_to_fetch = self._get_seasons_in_range(start_date, end_date)
        
        # Add more season formats (e.g., current year, previous year, etc.)
        current_year = start_date.year
        prev_year = current_year - 1
        next_year = current_year + 1
        
        # Add additional season formats
        additional_seasons = [
            str(prev_year), str(current_year), str(next_year),
            f"{prev_year-1}-{prev_year}", f"{prev_year}-{current_year}",
            f"{current_year}-{next_year}", f"{next_year}-{next_year+1}"
        ]
        for season in additional_seasons:
            if season not in seasons_to_fetch:
                seasons_to_fetch.append(season)
        
        for league_name, league_id in self.SPORTS_LEAGUES.items():
            # Method 1: Try eventsseason.php for each relevant season
            for season in seasons_to_fetch:
                try:
                    url = f"{self.thesportsdb_base_url}/{self.thesportsdb_api_key}/eventsseason.php"
                    params = {'id': league_id, 's': season}
                    
                    response = requests.get(url, params=params, timeout=30)
                    if response.status_code == 200:
                        data = response.json()
                        league_events = data.get('events', [])
                        
                        if league_events:
                            season_events_in_range = 0
                            normalization_errors = 0
                            date_filter_errors = 0
                            
                            for event in league_events:
                                try:
                                    normalized_event = self._normalize_thesportsdb_event(event, league_name)
                                    if normalized_event:
                                        if self._is_in_date_range(normalized_event['event_date'], start_date, end_date):
                                            events.append(normalized_event)
                                            season_events_in_range += 1
                                        else:
                                            date_filter_errors += 1
                                    else:
                                        normalization_errors += 1
                                except Exception as e:
                                    normalization_errors += 1
                                    # Continue processing other events
                            
                            if season_events_in_range > 0:
                                print(f"  {league_name} ({season}): {len(league_events)} total events, {season_events_in_range} in date range")
                            elif len(league_events) > 0:
                                # Show debug info if we got events but none were in range
                                print(f"  {league_name} ({season}): {len(league_events)} events found, but none in date range ({start_date.date()} to {end_date.date()})")
                                # Show sample dates to help debug
                                sample_dates = []
                                for event in league_events[:3]:
                                    try:
                                        date_str = event.get('dateEvent', '')
                                        if date_str:
                                            sample_dates.append(date_str)
                                    except:
                                        pass
                                if sample_dates:
                                    print(f"    Sample event dates: {', '.join(sample_dates)}")
                                if normalization_errors > 0:
                                    print(f"    ({normalization_errors} normalization errors)")
                            # Note: silently skip seasons with 0 events (they may not exist)
                        elif response.status_code != 200:
                            # Log non-200 responses for debugging (but only for first league to reduce noise)
                            if league_name == list(self.SPORTS_LEAGUES.keys())[0] and season in ['2025-2026', '2024-2025']:
                                print(f"  {league_name} ({season}): HTTP {response.status_code}")
                    
                    time.sleep(0.5)  # Rate limiting
                except Exception as e:
                    # Log the error instead of silently continuing
                    print(f"  Error fetching {league_name} season {season}: {e}")
                    continue
            
            # Method 2: Also try eventspastleague.php as fallback (for very recent past events)
            try:
                url = f"{self.thesportsdb_base_url}/{self.thesportsdb_api_key}/eventspastleague.php"
                params = {'id': league_id}
                
                response = requests.get(url, params=params, timeout=30)
                if response.status_code == 200:
                    data = response.json()
                    league_events = data.get('events', [])
                    
                    if league_events:
                        past_events_in_range = 0
                        for event in league_events:
                            normalized_event = self._normalize_thesportsdb_event(event, league_name)
                            if normalized_event and self._is_in_date_range(normalized_event['event_date'], start_date, end_date):
                                # Check if already added from season endpoint
                                event_key = (normalized_event['event_id'], normalized_event['event_date'])
                                if not any((e['event_id'], e['event_date']) == event_key for e in events):
                                    events.append(normalized_event)
                                    past_events_in_range += 1
                        
                        if past_events_in_range > 0:
                            print(f"  {league_name} (past league): {past_events_in_range} additional events in date range")
                
                time.sleep(0.5)  # Rate limiting
            except Exception as e:
                pass  # Continue to next league
            
            time.sleep(0.5)  # Rate limiting between leagues
        
        print(f"  Found {len(events)} historical events from TheSportsDB")
        return events
    
    def _get_seasons_in_range(self, start_date: datetime, end_date: datetime) -> List[str]:
        """Get list of season strings that overlap with the date range."""
        seasons = []
        
        # Generate season strings for the date range
        # Format: "2024-2025" for multi-year seasons, "2024" for single-year seasons
        current_year = start_date.year
        end_year = end_date.year
        
        for year in range(current_year, end_year + 2):  # +2 to include next season start
            # Add both formats
            seasons.append(str(year))  # Single year format: "2024"
            seasons.append(f"{year-1}-{year}")  # Multi-year format: "2023-2024"
        
        return seasons
    
    def _normalize_ticketmaster_event(self, event: Dict) -> Optional[Dict]:
        """Normalize a Ticketmaster event to our standard format."""
        try:
            dates = event.get('dates', {}).get('start', {})
            event_date_str = dates.get('localDate') or dates.get('dateTime', '')
            if not event_date_str:
                return None
            
            try:
                if 'T' in event_date_str:
                    event_date = datetime.fromisoformat(event_date_str.replace('Z', '+00:00'))
                else:
                    event_date = datetime.strptime(event_date_str, '%Y-%m-%d')
            except ValueError:
                return None
            
            venues = event.get('_embedded', {}).get('venues', [])
            if not venues:
                return None
            
            venue = venues[0]
            location = venue.get('location', {})
            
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
            
            city = venue.get('city', {}).get('name', '')
            state = venue.get('state', {}).get('stateCode', '') or venue.get('state', {}).get('name', '')
            latitude = location.get('latitude')
            longitude = location.get('longitude')
            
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
            return None
    
    def _normalize_thesportsdb_event(self, event: Dict, league_name: str) -> Optional[Dict]:
        """Normalize a TheSportsDB event to our standard format."""
        try:
            date_str = event.get('dateEvent', '')
            if not date_str:
                return None
            
            try:
                event_date = datetime.strptime(date_str, '%Y-%m-%d')
            except ValueError:
                try:
                    event_date = datetime.strptime(date_str, '%Y-%m-%d %H:%M:%S')
                except ValueError:
                    return None
            
            # Try to get venue info from event first
            str_venue = event.get('strVenue', '')
            str_city = event.get('strCity', '')
            str_state = event.get('strState', '')
            latitude = event.get('strVenueLatitude', '') or ''
            longitude = event.get('strVenueLongitude', '') or ''
            
            # If venue ID is available, try to fetch venue details
            id_venue = event.get('idVenue', '')
            if id_venue and (not str_city or not latitude):
                venue_details = self._get_venue_details(id_venue)
                if venue_details:
                    str_venue = venue_details.get('strVenue', str_venue)
                    str_city = venue_details.get('strCity', str_city)
                    str_state = venue_details.get('strState', str_state)
                    latitude = venue_details.get('strVenueLatitude', latitude)
                    longitude = venue_details.get('strVenueLongitude', longitude)
            
            # If still missing location data and we have venue name, try searching by name
            if str_venue and (not str_city or not latitude):
                venue_details = self._search_venue_by_name(str_venue)
                if venue_details:
                    # Parse strLocation if available (format: "City, State, Country")
                    str_location = venue_details.get('strLocation', '')
                    if str_location and not str_city:
                        city_state = self._parse_location(str_location)
                        if city_state:
                            str_city = city_state.get('city', str_city) or str_city
                            str_state = city_state.get('state', str_state) or str_state
                    str_city = venue_details.get('strCity', str_city) or str_city
                    str_state = venue_details.get('strState', str_state) or str_state
                    latitude = venue_details.get('strVenueLatitude', latitude) or latitude
                    longitude = venue_details.get('strVenueLongitude', longitude) or longitude
            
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
            return None
    
    def _get_venue_details(self, venue_id: str) -> Optional[Dict]:
        """Fetch venue details from TheSportsDB using venue ID."""
        try:
            url = f"{self.thesportsdb_base_url}/{self.thesportsdb_api_key}/lookupvenue.php"
            params = {'id': venue_id}
            
            response = requests.get(url, params=params, timeout=10)
            if response.status_code == 200:
                data = response.json()
                venues = data.get('venues', [])
                if venues:
                    return venues[0]
            return None
        except Exception as e:
            return None
    
    def _search_venue_by_name(self, venue_name: str) -> Optional[Dict]:
        """Search for venue details by name from TheSportsDB."""
        if not venue_name:
            return None
        
        try:
            url = f"{self.thesportsdb_base_url}/{self.thesportsdb_api_key}/searchvenues.php"
            params = {'v': venue_name}
            
            response = requests.get(url, params=params, timeout=10)
            if response.status_code == 200:
                data = response.json()
                venues = data.get('venues', [])
                # Return first match (could be improved with better matching logic)
                if venues:
                    return venues[0]
            return None
        except Exception as e:
            return None
    
    def _parse_location(self, location_str: str) -> Optional[Dict]:
        """Parse location string like 'Los Angeles, CA, USA' into city and state."""
        if not location_str:
            return None
        
        try:
            # Format is typically "City, State, Country" or "City, State"
            parts = [p.strip() for p in location_str.split(',')]
            
            city = ''
            state = ''
            
            if len(parts) >= 1:
                city = parts[0]
            if len(parts) >= 2:
                state = parts[1]
            
            # If state is 2 letters (like "CA"), keep it, otherwise might be country
            if len(state) == 2 and state.isupper():
                return {'city': city, 'state': state}
            elif city:
                return {'city': city, 'state': ''}
            
            return None
        except Exception:
            return None
    
    def _is_in_date_range(self, date_str: str, start_date: datetime, end_date: datetime) -> bool:
        """Check if a date string is within the specified range."""
        try:
            if isinstance(date_str, dict):
                date_str = date_str.get('dateEvent', '')
            event_date = datetime.strptime(date_str, '%Y-%m-%d')
            return start_date <= event_date <= end_date
        except (ValueError, TypeError):
            try:
                event_date = datetime.strptime(date_str, '%Y-%m-%d %H:%M:%S')
                return start_date <= event_date <= end_date
            except (ValueError, TypeError):
                return False
    
    def deduplicate_events(self, events: List[Dict]) -> List[Dict]:
        """Remove duplicate events based on event name, date, and venue."""
        seen = set()
        unique_events = []
        
        for event in events:
            key = (
                event.get('event_name', '').lower().strip(),
                event.get('event_date', ''),
                event.get('venue_name', '').lower().strip()
            )
            
            if key not in seen and all(key):
                seen.add(key)
                unique_events.append(event)
        
        print(f"\nDeduplicated: {len(events)} -> {len(unique_events)} events")
        return unique_events
    
    def export_to_json(self, events: List[Dict], base_filename: str = "historical_sports_events"):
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
                filename = f"{output_dir}/{base_filename}_{file_index:03d}.json"
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(current_batch, f, indent=2, ensure_ascii=False)
                print(f"Created JSON file: {filename} ({len(current_batch)} events, {current_size / 1024 / 1024:.2f} MB)")
                
                current_batch = []
                current_size = 0
                file_index += 1
            
            current_batch.append(event)
            current_size += event_size
        
        if current_batch:
            filename = f"{output_dir}/{base_filename}_{file_index:03d}.json"
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(current_batch, f, indent=2, ensure_ascii=False)
            print(f"Created JSON file: {filename} ({len(current_batch)} events, {current_size / 1024 / 1024:.2f} MB)")
    
    def export_to_csv(self, events: List[Dict], base_filename: str = "historical_sports_events"):
        """Export events to CSV files with 100MB size limit per file."""
        if not events:
            return
        
        output_dir = "output"
        os.makedirs(output_dir, exist_ok=True)
        
        fieldnames = list(events[0].keys())
        file_index = 0
        current_batch = []
        current_size = 0
        header = ','.join(fieldnames) + '\n'
        header_size = len(header.encode('utf-8'))
        
        for event in events:
            row_dict = {field: str(event.get(field, '')) for field in fieldnames}
            row_size = sum(len(str(v).encode('utf-8')) for v in row_dict.values()) + len(fieldnames)
            
            if current_size + row_size + header_size > self.MAX_FILE_SIZE_BYTES and current_batch:
                filename = f"{output_dir}/{base_filename}_{file_index:03d}.csv"
                with open(filename, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.DictWriter(f, fieldnames=fieldnames)
                    writer.writeheader()
                    writer.writerows(current_batch)
                
                file_size = os.path.getsize(filename)
                print(f"Created CSV file: {filename} ({len(current_batch)} events, {file_size / 1024 / 1024:.2f} MB)")
                
                current_batch = []
                current_size = 0
                file_index += 1
            
            current_batch.append(row_dict)
            current_size += row_size
        
        if current_batch:
            filename = f"{output_dir}/{base_filename}_{file_index:03d}.csv"
            with open(filename, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(current_batch)
            
            file_size = os.path.getsize(filename)
            print(f"Created CSV file: {filename} ({len(current_batch)} events, {file_size / 1024 / 1024:.2f} MB)")
    
    def _fetch_league_apis_historical(self, start_date: datetime, end_date: datetime) -> List[Dict]:
        """Fetch historical events from league APIs (NBA, MLB, NHL, NFL)."""
        # Import and use LeagueHistoricalFetcher methods
        try:
            from fetch_historical_from_leagues import LeagueHistoricalFetcher
            league_fetcher = LeagueHistoricalFetcher()
            
            # Fetch from each league
            nba_events = league_fetcher.fetch_nba_historical(start_date, end_date)
            mlb_events = league_fetcher.fetch_mlb_historical(start_date, end_date)
            nhl_events = league_fetcher.fetch_nhl_historical(start_date, end_date)
            nfl_events = league_fetcher.fetch_nfl_historical(start_date, end_date)
            
            all_league_events = nba_events + mlb_events + nhl_events + nfl_events
            print(f"  Found {len(all_league_events)} events from League APIs")
            return all_league_events
        except Exception as e:
            print(f"  Warning: Could not fetch from League APIs: {e}")
            return []
    
    def fetch_past_12_months(self):
        """Fetch sports events from the past 12 months only."""
        today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        start_date = today - timedelta(days=365)  # Past 12 months
        end_date = today - timedelta(days=1)  # Up to yesterday (no future events)
        
        print(f"Fetching HISTORICAL sports events from {start_date.date()} to {end_date.date()}")
        print("=" * 70)
        print()
        
        # Fetch from Ticketmaster API
        tm_events = self.fetch_ticketmaster_historical(start_date, end_date)
        
        # Fetch from TheSportsDB
        tsdb_events = self.fetch_thesportsdb_historical(start_date, end_date)
        
        # Skip League APIs for now (they're timing out) - focus on TheSportsDB only
        # print("\nFetching from League APIs (NBA, MLB, NHL, NFL)...")
        # league_events = self._fetch_league_apis_historical(start_date, end_date)
        league_events = []  # Temporarily disabled due to timeout issues
        
        # Combine all sources
        all_events = tm_events + tsdb_events + league_events
        print(f"\nTotal events fetched: {len(all_events)}")
        print(f"  - Ticketmaster: {len(tm_events)} events")
        print(f"  - TheSportsDB: {len(tsdb_events)} events")
        print(f"  - League APIs: {len(league_events)} events (disabled)")
        
        # Sort by date (oldest first)
        all_events.sort(key=lambda x: x.get('event_date', ''))
        
        # Deduplicate
        unique_events = self.deduplicate_events(all_events)
        
        # Export to both formats
        print("\nExporting to JSON...")
        self.export_to_json(unique_events)
        
        print("\nExporting to CSV...")
        self.export_to_csv(unique_events)
        
        # Summary
        print(f"\n" + "=" * 70)
        print(f"✓ Complete! Processed {len(unique_events)} unique historical sports events")
        print(f"  Date range: {start_date.date()} to {end_date.date()}")
        
        if unique_events:
            dates = [e['event_date'] for e in unique_events]
            print(f"  Actual date range: {min(dates)} to {max(dates)}")
        
        return unique_events


def main():
    """Main entry point."""
    import sys
    
    ticketmaster_api_key = os.environ.get('TICKETMASTER_API_KEY')
    if len(sys.argv) > 1:
        ticketmaster_api_key = sys.argv[1]
    
    # If no API key provided, try the default one
    if not ticketmaster_api_key:
        ticketmaster_api_key = "MMbuVt24GkJpW4dxsDpwWew1dKFGyE3K"
        print("Using provided Ticketmaster API key")
    
    fetcher = HistoricalEventsFetcher(ticketmaster_api_key=ticketmaster_api_key)
    fetcher.fetch_past_12_months()


if __name__ == "__main__":
    main()
