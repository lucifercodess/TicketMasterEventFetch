#!/usr/bin/env python3
"""
Enhance and Merge Historical Sports Events
- Enhances league events with missing data (team names, city, state, lat/long)
- Merges with TheSportsDB/Ticketmaster events
- Exports combined CSV
"""

import csv
import json
import os
import requests
import time
from typing import Dict, List, Optional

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


class HistoricalEventEnhancer:
    """Enhance and merge historical sports events."""
    
    def __init__(self):
        self.thesportsdb_base_url = "https://www.thesportsdb.com/api/v1/json/123"
        self.venue_cache = {}
        self.team_cache = {}
    
    def load_csv(self, filepath: str) -> List[Dict]:
        """Load events from CSV file."""
        events = []
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                events = list(reader)
            print(f"Loaded {len(events)} events from {filepath}")
        except Exception as e:
            print(f"Error loading {filepath}: {e}")
        return events
    
    def enhance_nba_event_name(self, event_name: str) -> str:
        """Convert 'Team 1610612754 vs Team 1610612765' to proper team names."""
        if not event_name.startswith("Team "):
            return event_name
        
        # Extract team IDs
        try:
            parts = event_name.replace("Team ", "").split(" vs Team ")
            if len(parts) == 2:
                team1_id = int(parts[0])
                team2_id = int(parts[1])
                
                team1_name = NBA_TEAM_MAPPING.get(team1_id, f"Team {team1_id}")
                team2_name = NBA_TEAM_MAPPING.get(team2_id, f"Team {team2_id}")
                
                return f"{team1_name} vs {team2_name}"
        except:
            pass
        
        return event_name
    
    def get_venue_from_team(self, team_name: str, league: str) -> Dict:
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
                    team = teams[0]
                    venue_id = team.get('idStadium', '')
                    
                    if venue_id:
                        # Look up venue details
                        venue_url = f"{self.thesportsdb_base_url}/lookupvenue.php"
                        venue_params = {'id': venue_id}
                        
                        venue_response = requests.get(venue_url, params=venue_params, timeout=10)
                        if venue_response.status_code == 200:
                            venue_json = venue_response.json()
                            venues = venue_json.get('venues', [])
                            
                            if venues:
                                venue = venues[0]
                                venue_data = {
                                    'venue_name': venue.get('strVenue', ''),
                                    'city': venue.get('strCity', ''),
                                    'state': venue.get('strState', ''),
                                    'latitude': venue.get('strVenueLatitude', ''),
                                    'longitude': venue.get('strVenueLongitude', '')
                                }
            
            self.venue_cache[cache_key] = venue_data
            time.sleep(0.3)  # Rate limiting
        except Exception as e:
            pass
        
        return venue_data
    
    def enhance_event(self, event: Dict) -> Dict:
        """Enhance an event with missing data."""
        event_type = event.get('event_type', '')
        event_name = event.get('event_name', '')
        
        # Enhance NBA event names
        if event_type == 'NBA' and event_name.startswith("Team "):
            event['event_name'] = self.enhance_nba_event_name(event_name)
            event_name = event['event_name']
        
        # Get venue data if missing
        if not event.get('city') or not event.get('venue_name'):
            # Try to extract team name from event name
            if ' vs ' in event_name:
                # Get home team (usually second team)
                teams = event_name.split(' vs ')
                if len(teams) >= 2:
                    home_team = teams[1].strip()
                    venue_data = self.get_venue_from_team(home_team, event_type)
                    
                    # Only update if we don't already have data
                    if not event.get('city') and venue_data.get('city'):
                        event['city'] = venue_data['city']
                    if not event.get('state') and venue_data.get('state'):
                        event['state'] = venue_data['state']
                    if not event.get('latitude') and venue_data.get('latitude'):
                        event['latitude'] = venue_data['latitude']
                    if not event.get('longitude') and venue_data.get('longitude'):
                        event['longitude'] = venue_data['longitude']
                    if not event.get('venue_name') or event.get('venue_name') == 'NBA Arena':
                        if venue_data.get('venue_name'):
                            event['venue_name'] = venue_data['venue_name']
        
        # Update location_name if we have city/state
        if event.get('city') or event.get('state'):
            location_parts = [p for p in [event.get('city', ''), event.get('state', '')] if p]
            if location_parts:
                event['location_name'] = ", ".join(location_parts)
        
        return event
    
    def deduplicate_events(self, events: List[Dict]) -> List[Dict]:
        """Remove duplicate events."""
        seen = set()
        unique_events = []
        
        for event in events:
            # Create key from event name, date, and venue
            key = (
                event.get('event_name', '').lower().strip(),
                event.get('event_date', ''),
                event.get('venue_name', '').lower().strip()
            )
            
            if key not in seen and all(key):
                seen.add(key)
                unique_events.append(event)
        
        print(f"Deduplicated: {len(events)} -> {len(unique_events)} events")
        return unique_events
    
    def merge_and_enhance(self, league_csv: str, sports_csv: str, output_csv: str):
        """Merge and enhance historical events from both CSVs."""
        print("=" * 70)
        print("Enhancing and Merging Historical Sports Events")
        print("=" * 70)
        print()
        
        # Load both CSVs
        league_events = self.load_csv(league_csv)
        sports_events = self.load_csv(sports_csv)
        
        if not league_events and not sports_events:
            print("No events to process!")
            return
        
        all_events = []
        
        # Enhance league events
        if league_events:
            print(f"\nEnhancing {len(league_events)} league events...")
            enhanced_count = 0
            
            for i, event in enumerate(league_events):
                original_name = event.get('event_name', '')
                enhanced_event = self.enhance_event(event)
                
                if enhanced_event.get('event_name') != original_name:
                    enhanced_count += 1
                
                all_events.append(enhanced_event)
                
                # Progress indicator
                if (i + 1) % 100 == 0:
                    print(f"  Processed {i + 1}/{len(league_events)} events...")
            
            print(f"  Enhanced {enhanced_count} event names")
            print(f"  Added venue data where available")
        
        # Add sports events (already have better data)
        if sports_events:
            print(f"\nAdding {len(sports_events)} events from TheSportsDB/Ticketmaster...")
            all_events.extend(sports_events)
        
        # Deduplicate
        print(f"\nDeduplicating {len(all_events)} total events...")
        unique_events = self.deduplicate_events(all_events)
        
        # Sort by date
        unique_events.sort(key=lambda x: x.get('event_date', ''))
        
        # Export to CSV
        output_dir = "output"
        os.makedirs(output_dir, exist_ok=True)
        
        filepath = os.path.join(output_dir, output_csv)
        
        fieldnames = [
            'event_id', 'event_name', 'event_type', 'event_date', 'event_datetime',
            'venue_name', 'city', 'state', 'latitude', 'longitude', 
            'location_name', 'source', 'url'
        ]
        
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            
            for event in unique_events:
                row = {field: event.get(field, '') for field in fieldnames}
                writer.writerow(row)
        
        file_size = os.path.getsize(filepath) / 1024 / 1024
        print(f"\n✅ Exported {len(unique_events)} events to {filepath} ({file_size:.2f} MB)")
        
        # Summary statistics
        print("\n" + "=" * 70)
        print("Summary:")
        print(f"  Total events: {len(unique_events)}")
        
        # Count by source
        sources = {}
        for event in unique_events:
            source = event.get('source', 'Unknown')
            sources[source] = sources.get(source, 0) + 1
        
        for source, count in sorted(sources.items()):
            print(f"  - {source}: {count} events")
        
        # Count by type
        types = {}
        for event in unique_events:
            event_type = event.get('event_type', 'Unknown')
            types[event_type] = types.get(event_type, 0) + 1
        
        print(f"\n  By Event Type:")
        for event_type, count in sorted(types.items()):
            print(f"    - {event_type}: {count} events")
        
        # Count events with complete data
        complete = sum(1 for e in unique_events 
                      if e.get('event_name') and e.get('city') and e.get('state'))
        print(f"\n  Events with complete data (name + city + state): {complete}/{len(unique_events)}")
        print("=" * 70)


def main():
    """Main function."""
    enhancer = HistoricalEventEnhancer()
    
    # File paths
    league_csv = "output/historical_league_events_000.csv"
    sports_csv = "output/historical_sports_events_000.csv"
    output_csv = "historical_events_enhanced_merged.csv"
    
    # Check if files exist
    if not os.path.exists(league_csv):
        print(f"Error: {league_csv} not found!")
        return
    
    if not os.path.exists(sports_csv):
        print(f"Warning: {sports_csv} not found. Proceeding with league events only.")
        sports_csv = None
    
    enhancer.merge_and_enhance(league_csv, sports_csv or "", output_csv)


if __name__ == "__main__":
    main()
