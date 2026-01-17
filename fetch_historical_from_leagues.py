#!/usr/bin/env python3
"""
Historical Sports Events Fetcher - Using Free League APIs
Fetches historical sports events (past 12 months) from official league APIs:
- NBA Stats API (free, no key needed)
- NFL API (free endpoints)
- MLB Stats API (free, no key needed)
- NHL API (free, no key needed)
"""

import requests
import json
import csv
import os
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import time


class LeagueHistoricalFetcher:
    """Fetcher for historical sports events using free league APIs."""
    
    MAX_FILE_SIZE_MB = 100
    MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024
    
    # NBA Team ID to Team Name Mapping
    NBA_TEAM_MAPPING = {
        1610612737: "Atlanta Hawks",
        1610612738: "Boston Celtics",
        1610612739: "Cleveland Cavaliers",
        1610612740: "New Orleans Pelicans",
        1610612741: "Chicago Bulls",
        1610612742: "Dallas Mavericks",
        1610612743: "Denver Nuggets",
        1610612744: "Golden State Warriors",
        1610612745: "Houston Rockets",
        1610612746: "LA Clippers",
        1610612747: "Los Angeles Lakers",
        1610612748: "Miami Heat",
        1610612749: "Milwaukee Bucks",
        1610612750: "Minnesota Timberwolves",
        1610612751: "Brooklyn Nets",
        1610612752: "New York Knicks",
        1610612753: "Orlando Magic",
        1610612754: "Indiana Pacers",
        1610612755: "Philadelphia 76ers",
        1610612756: "Phoenix Suns",
        1610612757: "Portland Trail Blazers",
        1610612758: "Sacramento Kings",
        1610612759: "San Antonio Spurs",
        1610612760: "Oklahoma City Thunder",
        1610612761: "Toronto Raptors",
        1610612762: "Utah Jazz",
        1610612763: "Memphis Grizzlies",
        1610612764: "Washington Wizards",
        1610612765: "Detroit Pistons",
        1610612766: "Charlotte Hornets"
    }
    
    def __init__(self):
        """Initialize the fetcher with league API endpoints."""
        # NBA Stats API (free, no API key needed)
        self.nba_base_url = "https://stats.nba.com/stats"
        
        # MLB Stats API (free, no API key needed)
        self.mlb_base_url = "https://statsapi.mlb.com/api/v1"
        
        # NHL API (free, no API key needed)
        self.nhl_base_url = "https://api-web.nhl.com/v1"
        
        # NFL - using ESPN or NFL.com (may require scraping or different approach)
        self.nfl_api_url = "https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard"
        
        # TheSportsDB for venue lookups (free, no API key needed)
        self.thesportsdb_base_url = "https://www.thesportsdb.com/api/v1/json/123"
        
        # Cache for team/venue lookups to avoid repeated API calls
        self.team_cache = {}
        self.venue_cache = {}
    
    def fetch_nba_historical(self, start_date: datetime, end_date: datetime) -> List[Dict]:
        """Fetch historical NBA games."""
        print("Fetching NBA historical games...")
        events = []
        
        try:
            # NBA Stats API - Get games by date range
            # Note: NBA API requires browser-like headers
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                'Accept': 'application/json',
                'Referer': 'https://www.nba.com/',
            }
            
            current_date = start_date
            while current_date <= end_date:
                date_str = current_date.strftime('%m/%d/%Y')
                
                try:
                    # NBA Scoreboard API (historical games)
                    url = f"{self.nba_base_url}/scoreboardV2"
                    params = {
                        'GameDate': current_date.strftime('%m/%d/%Y'),
                        'LeagueID': '00',
                        'DayOffset': '0'
                    }
                    
                    response = requests.get(url, params=params, headers=headers, timeout=30)
                    if response.status_code == 200:
                        data = response.json()
                        
                        # Parse NBA game data
                        game_header = data.get('resultSets', [{}])[0] if data.get('resultSets') else {}
                        games = game_header.get('rowSet', [])
                        
                        for game in games:
                            event = self._normalize_nba_game(game, current_date)
                            if event:
                                events.append(event)
                    
                    time.sleep(0.5)  # Rate limiting
                    
                except Exception as e:
                    print(f"  Error fetching NBA games for {date_str}: {e}")
                
                current_date += timedelta(days=1)
            
            print(f"  Found {len(events)} NBA games")
            
        except Exception as e:
            print(f"Error fetching NBA historical data: {e}")
        
        return events
    
    def _normalize_nba_game(self, game: List, game_date: datetime) -> Optional[Dict]:
        """Normalize NBA game data to standard format."""
        try:
            # NBA game structure: [GAME_ID, GAME_DATE_EST, GAME_SEQUENCE, GAME_STATUS_ID, 
            # GAME_STATUS_TEXT, GAME_CODE, HOME_TEAM_ID, VISITOR_TEAM_ID, SEASON, LIVE_PERIOD, ...]
            
            if len(game) < 10:
                return None
            
            game_id = str(game[0]) if game[0] else ''
            home_team_id = game[6] if len(game) > 6 else ''
            visitor_team_id = game[7] if len(game) > 7 else ''
            
            # Get team names from mapping (primary) or API lookup (fallback)
            home_team = self.NBA_TEAM_MAPPING.get(home_team_id, None)
            visitor_team = self.NBA_TEAM_MAPPING.get(visitor_team_id, None)
            
            # Fallback to API lookup if not in mapping
            if not home_team:
                home_team_info = self._get_nba_team_info(home_team_id)
                home_team = home_team_info.get('name', f"Team {home_team_id}") if home_team_info else f"Team {home_team_id}"
            if not visitor_team:
                visitor_team_info = self._get_nba_team_info(visitor_team_id)
                visitor_team = visitor_team_info.get('name', f"Team {visitor_team_id}") if visitor_team_info else f"Team {visitor_team_id}"
            
            # Get venue info from TheSportsDB using home team name
            venue_data = self._get_venue_from_team(home_team, 'NBA')
            venue_name = venue_data.get('venue_name', 'NBA Arena')
            city = venue_data.get('city', '')
            state = venue_data.get('state', '')
            latitude = venue_data.get('latitude', '')
            longitude = venue_data.get('longitude', '')
            
            normalized = {
                'event_id': f"NBA_{game_id}",
                'event_name': f"{visitor_team} vs {home_team}",
                'event_type': 'NBA',
                'event_date': game_date.strftime('%Y-%m-%d'),
                'event_datetime': game_date.strftime('%Y-%m-%dT%H:%M:%S'),
                'venue_name': venue_name,
                'city': city,
                'state': state,
                'latitude': latitude,
                'longitude': longitude,
                'location_name': f"{city}, {state}".strip(', '),
                'source': 'NBA Stats API',
                'url': f"https://www.nba.com/game/{visitor_team_id}-vs-{home_team_id}-{game_id}"
            }
            
            return normalized
            
        except Exception as e:
            return None
    
    def fetch_mlb_historical(self, start_date: datetime, end_date: datetime) -> List[Dict]:
        """Fetch historical MLB games."""
        print("Fetching MLB historical games...")
        events = []
        
        try:
            current_date = start_date
            while current_date <= end_date:
                date_str = current_date.strftime('%Y-%m-%d')
                
                try:
                    # MLB Stats API - Get schedule by date
                    url = f"{self.mlb_base_url}/schedule"
                    params = {
                        'sportId': 1,  # MLB
                        'date': date_str,
                        'hydrate': 'venue,linescore'
                    }
                    
                    response = requests.get(url, params=params, timeout=30)
                    if response.status_code == 200:
                        data = response.json()
                        
                        dates = data.get('dates', [])
                        for date_info in dates:
                            games = date_info.get('games', [])
                            for game in games:
                                event = self._normalize_mlb_game(game)
                                if event:
                                    events.append(event)
                    
                    time.sleep(0.3)  # Rate limiting
                    
                except Exception as e:
                    print(f"  Error fetching MLB games for {date_str}: {e}")
                
                current_date += timedelta(days=1)
            
            print(f"  Found {len(events)} MLB games")
            
        except Exception as e:
            print(f"Error fetching MLB historical data: {e}")
        
        return events
    
    def _normalize_mlb_game(self, game: Dict) -> Optional[Dict]:
        """Normalize MLB game data to standard format."""
        try:
            game_date_str = game.get('gameDate', '')
            if not game_date_str:
                return None
            
            # Parse date
            game_date = datetime.fromisoformat(game_date_str.replace('Z', '+00:00'))
            
            # Get teams
            away_team = game.get('teams', {}).get('away', {}).get('team', {}).get('name', '')
            home_team = game.get('teams', {}).get('home', {}).get('team', {}).get('name', '')
            
            if not away_team or not home_team:
                return None
            
            # Get venue
            venue = game.get('venue', {})
            venue_name = venue.get('name', '')
            
            # Get location (MLB API sometimes includes location)
            location = venue.get('location', {})
            city = location.get('city', '')
            state = location.get('state', '')
            
            # Get coordinates if available
            default_coordinates = venue.get('defaultCoordinates', {})
            latitude = default_coordinates.get('latitude', '') or ''
            longitude = default_coordinates.get('longitude', '') or ''
            
            # Enhance with TheSportsDB if location data is missing
            if not city or not state or not latitude:
                venue_data = self._get_venue_from_team(home_team, 'MLB')
                if not city:
                    city = venue_data.get('city', '')
                if not state:
                    state = venue_data.get('state', '')
                if not latitude:
                    latitude = venue_data.get('latitude', '')
                if not longitude:
                    longitude = venue_data.get('longitude', '')
                if not venue_name:
                    venue_name = venue_data.get('venue_name', venue_name)
            
            game_pk = game.get('gamePk', '')
            
            normalized = {
                'event_id': f"MLB_{game_pk}",
                'event_name': f"{away_team} vs {home_team}",
                'event_type': 'MLB',
                'event_date': game_date.strftime('%Y-%m-%d'),
                'event_datetime': game_date.strftime('%Y-%m-%dT%H:%M:%S'),
                'venue_name': venue_name,
                'city': city,
                'state': state,
                'latitude': str(latitude) if latitude else '',
                'longitude': str(longitude) if longitude else '',
                'location_name': f"{city}, {state}".strip(', '),
                'source': 'MLB Stats API',
                'url': f"https://www.mlb.com/gameday/{game_pk}"
            }
            
            return normalized
            
        except Exception as e:
            return None
    
    def fetch_nhl_historical(self, start_date: datetime, end_date: datetime) -> List[Dict]:
        """Fetch historical NHL games."""
        print("Fetching NHL historical games...")
        events = []
        
        try:
            # NHL API - Get schedule by date range
            # Note: NHL API uses season-based approach
            season_year = start_date.year
            season_end_year = season_year + 1 if start_date.month >= 10 else season_year
            season_str = f"{season_year}{season_end_year}"
            
            # NHL schedule endpoint
            url = f"https://api-web.nhl.com/v1/schedule"
            
            current_date = start_date
            while current_date <= end_date:
                date_str = current_date.strftime('%Y-%m-%d')
                
                try:
                    params = {'date': date_str}
                    
                    headers = {
                        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                    }
                    
                    response = requests.get(url, params=params, headers=headers, timeout=30)
                    if response.status_code == 200:
                        data = response.json()
                        
                        dates = data.get('dates', [])
                        for date_info in dates:
                            games = date_info.get('games', [])
                            for game in games:
                                # Only NHL games
                                if game.get('gameType', '').startswith('02') or game.get('gameType') == 'R':
                                    event = self._normalize_nhl_game(game)
                                    if event:
                                        events.append(event)
                    
                    time.sleep(0.3)  # Rate limiting
                    
                except Exception as e:
                    print(f"  Error fetching NHL games for {date_str}: {e}")
                
                current_date += timedelta(days=1)
            
            print(f"  Found {len(events)} NHL games")
            
        except Exception as e:
            print(f"Error fetching NHL historical data: {e}")
        
        return events
    
    def _normalize_nhl_game(self, game: Dict) -> Optional[Dict]:
        """Normalize NHL game data to standard format."""
        try:
            game_date_str = game.get('gameDate', '')
            if not game_date_str:
                return None
            
            game_date = datetime.fromisoformat(game_date_str.replace('Z', '+00:00'))
            
            # Get teams
            away_team = game.get('teams', {}).get('away', {}).get('team', {}).get('name', '')
            home_team = game.get('teams', {}).get('home', {}).get('team', {}).get('name', '')
            
            if not away_team or not home_team:
                return None
            
            # Get venue
            venue = game.get('venue', {})
            venue_name = venue.get('name', '')
            
            # Get location
            location = venue.get('location', {})
            city = location.get('city', '')
            state = location.get('state', '')
            
            # Get lat/long from TheSportsDB (always try to enhance)
            latitude = ''
            longitude = ''
            venue_data = self._get_venue_from_team(home_team, 'NHL')
            
            # Use TheSportsDB data if API data is missing
            if not city:
                city = venue_data.get('city', '')
            if not state:
                state = venue_data.get('state', '')
            if not venue_name or venue_name == 'NHL Arena':
                venue_name = venue_data.get('venue_name', venue_name)
            latitude = venue_data.get('latitude', '')
            longitude = venue_data.get('longitude', '')
            
            game_pk = game.get('gamePk', '')
            
            normalized = {
                'event_id': f"NHL_{game_pk}",
                'event_name': f"{away_team} vs {home_team}",
                'event_type': 'NHL',
                'event_date': game_date.strftime('%Y-%m-%d'),
                'event_datetime': game_date.strftime('%Y-%m-%dT%H:%M:%S'),
                'venue_name': venue_name,
                'city': city,
                'state': state,
                'latitude': latitude,
                'longitude': longitude,
                'location_name': f"{city}, {state}".strip(', '),
                'source': 'NHL API',
                'url': f"https://www.nhl.com/gamecenter/{game_pk}"
            }
            
            return normalized
            
        except Exception as e:
            return None
    
    def fetch_nfl_historical(self, start_date: datetime, end_date: datetime) -> List[Dict]:
        """Fetch historical NFL games using ESPN API."""
        print("Fetching NFL historical games...")
        events = []
        
        try:
            # ESPN API for NFL scores/schedule
            current_date = start_date
            
            while current_date <= end_date:
                # NFL games are typically on Thursday, Sunday, Monday
                # Skip weekdays that don't have games (except Thu, Mon)
                if current_date.weekday() not in [3, 6, 0]:  # Thu, Sun, Mon
                    current_date += timedelta(days=1)
                    continue
                
                date_str = current_date.strftime('%Y%m%d')
                
                try:
                    url = self.nfl_api_url
                    params = {'dates': date_str}
                    
                    headers = {
                        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                    }
                    
                    response = requests.get(url, params=params, headers=headers, timeout=30)
                    if response.status_code == 200:
                        data = response.json()
                        
                        events_data = data.get('events', [])
                        for event_data in events_data:
                            event = self._normalize_nfl_game(event_data, current_date)
                            if event:
                                events.append(event)
                    
                    time.sleep(0.5)  # Rate limiting
                    
                except Exception as e:
                    print(f"  Error fetching NFL games for {date_str}: {e}")
                
                current_date += timedelta(days=1)
            
            print(f"  Found {len(events)} NFL games")
            
        except Exception as e:
            print(f"Error fetching NFL historical data: {e}")
        
        return events
    
    def _normalize_nfl_game(self, game: Dict, game_date: datetime) -> Optional[Dict]:
        """Normalize NFL game data to standard format."""
        try:
            competitions = game.get('competitions', [])
            if not competitions:
                return None
            
            competition = competitions[0]
            
            # Get teams
            competitors = competition.get('competitors', [])
            if len(competitors) < 2:
                return None
            
            away_team = next((c.get('team', {}).get('displayName', '') for c in competitors if c.get('homeAway') == 'away'), '')
            home_team = next((c.get('team', {}).get('displayName', '') for c in competitors if c.get('homeAway') == 'home'), '')
            
            if not away_team or not home_team:
                return None
            
            # Get venue
            venue = competition.get('venue', {})
            venue_name = venue.get('fullName', '')
            
            # Get location
            address = venue.get('address', {})
            city = address.get('city', '')
            state = address.get('state', '')
            
            # Get lat/long from TheSportsDB (always try to enhance)
            latitude = ''
            longitude = ''
            venue_data = self._get_venue_from_team(home_team, 'NFL')
            
            # Use TheSportsDB data if API data is missing
            if not city:
                city = venue_data.get('city', '')
            if not state:
                state = venue_data.get('state', '')
            if not venue_name:
                venue_name = venue_data.get('venue_name', venue_name)
            latitude = venue_data.get('latitude', '')
            longitude = venue_data.get('longitude', '')
            
            event_id = game.get('id', '')
            
            normalized = {
                'event_id': f"NFL_{event_id}",
                'event_name': f"{away_team} vs {home_team}",
                'event_type': 'NFL',
                'event_date': game_date.strftime('%Y-%m-%d'),
                'event_datetime': game_date.strftime('%Y-%m-%dT%H:%M:%S'),
                'venue_name': venue_name,
                'city': city,
                'state': state,
                'latitude': latitude,
                'longitude': longitude,
                'location_name': f"{city}, {state}".strip(', '),
                'source': 'ESPN NFL API',
                'url': game.get('links', [{}])[0].get('href', '') if game.get('links') else ''
            }
            
            return normalized
            
        except Exception as e:
            return None
    
    def _get_nba_team_info(self, team_id: int) -> Optional[Dict]:
        """Get NBA team information from team ID."""
        if team_id in self.team_cache:
            return self.team_cache[team_id]
        
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                'Accept': 'application/json',
                'Referer': 'https://www.nba.com/',
            }
            
            url = f"{self.nba_base_url}/commonTeamYears"
            params = {'LeagueID': '00'}
            
            response = requests.get(url, params=params, headers=headers, timeout=10)
            if response.status_code == 200:
                data = response.json()
                result_sets = data.get('resultSets', [])
                if result_sets:
                    teams = result_sets[0].get('rowSet', [])
                    for team in teams:
                        if len(team) > 0 and team[0] == team_id:
                            # Team structure: [TEAM_ID, MIN_YEAR, MAX_YEAR, ABBREVIATION, ...]
                            team_name = team[4] if len(team) > 4 else f"Team {team_id}"
                            self.team_cache[team_id] = {'name': team_name, 'id': team_id}
                            return self.team_cache[team_id]
        except Exception:
            pass
        
        return None
    
    def _get_venue_from_team(self, team_name: str, league: str) -> Dict:
        """Get venue information from TheSportsDB using team name."""
        cache_key = f"{league}_{team_name}"
        if cache_key in self.venue_cache:
            return self.venue_cache[cache_key]
        
        venue_data = {
            'venue_name': '',
            'city': '',
            'state': '',
            'latitude': '',
            'longitude': ''
        }
        
        try:
            # Search for team in TheSportsDB
            url = f"{self.thesportsdb_base_url}/searchteams.php"
            params = {'t': team_name}
            
            response = requests.get(url, params=params, timeout=10)
            if response.status_code == 200:
                data = response.json()
                teams = data.get('teams', [])
                
                if teams:
                    # Get first matching team
                    team = teams[0]
                    str_team = team.get('strTeam', '')
                    
                    # Get venue ID from team
                    id_venue = team.get('idStadium', '')
                    
                    if id_venue:
                        # Look up venue details
                        venue_url = f"{self.thesportsdb_base_url}/lookupvenue.php"
                        venue_params = {'id': id_venue}
                        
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
                                
                                # Parse strLocation if available
                                str_location = venue.get('strLocation', '')
                                if str_location and not venue_data['city']:
                                    parts = [p.strip() for p in str_location.split(',')]
                                    if len(parts) >= 1:
                                        venue_data['city'] = parts[0]
                                    if len(parts) >= 2 and len(parts[1]) == 2:
                                        venue_data['state'] = parts[1]
            
            self.venue_cache[cache_key] = venue_data
            time.sleep(0.3)  # Rate limiting
            
        except Exception:
            pass
        
        return venue_data
    
    def deduplicate_events(self, events: List[Dict]) -> List[Dict]:
        """Remove duplicate events."""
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
    
    def export_to_json(self, events: List[Dict], base_filename: str = "historical_league_events"):
        """Export events to JSON files with 100MB size limit."""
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
    
    def export_to_csv(self, events: List[Dict], base_filename: str = "historical_league_events"):
        """Export events to CSV files with 100MB size limit."""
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
    
    def fetch_past_12_months(self):
        """Fetch sports events from the past 12 months using league APIs."""
        today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        start_date = today - timedelta(days=365)  # Past 12 months
        end_date = today - timedelta(days=1)  # Up to yesterday
        
        print(f"Fetching HISTORICAL sports events from {start_date.date()} to {end_date.date()}")
        print("=" * 70)
        print("Using FREE league APIs (NBA, NFL, MLB, NHL)")
        print("=" * 70)
        print()
        
        # Fetch from all leagues
        nba_events = self.fetch_nba_historical(start_date, end_date)
        mlb_events = self.fetch_mlb_historical(start_date, end_date)
        nhl_events = self.fetch_nhl_historical(start_date, end_date)
        nfl_events = self.fetch_nfl_historical(start_date, end_date)
        
        # Combine all events
        all_events = nba_events + mlb_events + nhl_events + nfl_events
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
        
        # Summary
        print(f"\n" + "=" * 70)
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
        
        return unique_events


def main():
    """Main entry point."""
    fetcher = LeagueHistoricalFetcher()
    fetcher.fetch_past_12_months()


if __name__ == "__main__":
    main()
