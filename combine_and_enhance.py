#!/usr/bin/env python3
"""
Combine and Enhance Historical Events
Combines existing data files and enriches with venue/location data from TheSportsDB
"""

import csv
import json
import os
import requests
from typing import List, Dict
import time


class DataCombiner:
    """Combine and enhance existing historical event data."""
    
    def __init__(self):
        self.thesportsdb_base_url = "https://www.thesportsdb.com/api/v1/json/123"
        self.venue_cache = {}
        self.team_cache = {}
    
    def load_csv(self, filename: str) -> List[Dict]:
        """Load events from CSV file."""
        events = []
        if not os.path.exists(filename):
            print(f"  Warning: {filename} not found, skipping")
            return events
        
        with open(filename, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            events = list(reader)
        
        print(f"  Loaded {len(events)} events from {filename}")
        return events
    
    def enhance_venue_data(self, events: List[Dict], max_enhance: int = 1000) -> List[Dict]:
        """Enhance venue data using TheSportsDB."""
        enhanced = []
        enhanced_count = 0
        
        print(f"  Enhancing venue data for up to {max_enhance} events...")
        
        for i, event in enumerate(events):
            if i >= max_enhance:
                enhanced.append(event)  # Keep original if not enhanced
                continue
            
            # Check if venue data is missing
            needs_enhancement = (
                not event.get('city') or 
                not event.get('latitude') or
                event.get('city') == '' or
                event.get('venue_name', '') == 'NBA Arena'  # Placeholder name
            )
            
            if needs_enhancement:
                # Try to get venue data
                venue_data = self._get_venue_from_event(event)
                
                if venue_data.get('city'):
                    event['city'] = venue_data.get('city', event.get('city', ''))
                    event['state'] = venue_data.get('state', event.get('state', ''))
                    event['latitude'] = venue_data.get('latitude', event.get('latitude', ''))
                    event['longitude'] = venue_data.get('longitude', event.get('longitude', ''))
                    
                    if event.get('city') or event.get('state'):
                        event['location_name'] = f"{event.get('city', '')}, {event.get('state', '')}".strip(', ')
                    
                    enhanced_count += 1
                
                time.sleep(0.1)  # Rate limiting
            
            enhanced.append(event)
        
        print(f"  Enhanced {enhanced_count} events with venue data")
        return enhanced
    
    def _get_venue_from_event(self, event: Dict) -> Dict:
        """Get venue data for an event using multiple strategies."""
        venue_data = {'city': '', 'state': '', 'latitude': '', 'longitude': ''}
        
        # Strategy 1: Search by venue name
        venue_name = event.get('venue_name', '')
        if venue_name and venue_name != 'NBA Arena':
            venue_data = self._search_venue_by_name(venue_name)
        
        # Strategy 2: Search by team name from event name
        if not venue_data.get('city'):
            event_name = event.get('event_name', '')
            event_type = event.get('event_type', '')
            
            if ' vs ' in event_name:
                parts = event_name.split(' vs ')
                if len(parts) >= 2:
                    home_team = parts[1].strip().replace('Team ', '')  # Remove "Team" prefix
                    venue_data = self._get_venue_from_team(home_team, event_type)
        
        return venue_data
    
    def _search_venue_by_name(self, venue_name: str) -> Dict:
        """Search venue by name in TheSportsDB."""
        cache_key = f"venue_{venue_name}"
        if cache_key in self.venue_cache:
            return self.venue_cache[cache_key]
        
        venue_data = {'city': '', 'state': '', 'latitude': '', 'longitude': ''}
        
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
                        'city': venue.get('strCity', ''),
                        'state': venue.get('strState', ''),
                        'latitude': venue.get('strVenueLatitude', ''),
                        'longitude': venue.get('strVenueLongitude', '')
                    }
        except Exception:
            pass
        
        self.venue_cache[cache_key] = venue_data
        return venue_data
    
    def _get_venue_from_team(self, team_name: str, league: str) -> Dict:
        """Get venue from team name."""
        cache_key = f"{league}_{team_name}"
        if cache_key in self.team_cache:
            return self.team_cache[cache_key]
        
        venue_data = {'city': '', 'state': '', 'latitude': '', 'longitude': ''}
        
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
                            venue_json = venue_response.json()
                            venues = venue_json.get('venues', [])
                            
                            if venues:
                                venue = venues[0]
                                venue_data = {
                                    'city': venue.get('strCity', ''),
                                    'state': venue.get('strState', ''),
                                    'latitude': venue.get('strVenueLatitude', ''),
                                    'longitude': venue.get('strVenueLongitude', '')
                                }
        except Exception:
            pass
        
        self.team_cache[cache_key] = venue_data
        return venue_data
    
    def deduplicate(self, events: List[Dict]) -> List[Dict]:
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
        
        return unique
    
    def combine_and_export(self):
        """Combine all data sources and export."""
        print("Combining and enhancing historical events data")
        print("=" * 70)
        print()
        
        all_events = []
        
        # Source 1: League API events (comprehensive but missing location data)
        print("[1/3] Loading League API events...")
        league_events = self.load_csv("output/historical_league_events_000.csv")
        print(f"  Enhancing venue data...")
        enhanced_league = self.enhance_venue_data(league_events, max_enhance=500)  # Enhance first 500
        all_events.extend(enhanced_league)
        
        print()
        
        # Source 2: TheSportsDB events (have location data)
        print("[2/3] Loading TheSportsDB events...")
        tsdb_events = self.load_csv("output/historical_thesportsdb_events.csv")
        all_events.extend(tsdb_events)
        
        print()
        
        # Source 3: Historical sports events (if exists)
        print("[3/3] Loading other historical events...")
        other_events = self.load_csv("output/historical_sports_events_000.csv")
        all_events.extend(other_events)
        
        print()
        print(f"Total events before deduplication: {len(all_events)}")
        
        # Deduplicate
        print("Deduplicating...")
        unique_events = self.deduplicate(all_events)
        print(f"Total unique events: {len(unique_events)}")
        
        # Sort by date
        unique_events.sort(key=lambda x: x.get('event_date', ''))
        
        # Export
        print("\nExporting...")
        self._export_csv(unique_events, "output/historical_sports_events_combined.csv")
        self._export_json(unique_events, "output/historical_sports_events_combined.json")
        
        # Summary
        print(f"\n{'='*70}")
        print(f"✓ Complete! Combined {len(unique_events)} unique historical sports events")
        
        # Source breakdown
        sources = {}
        for e in unique_events:
            src = e.get('source', 'Unknown')
            sources[src] = sources.get(src, 0) + 1
        
        print(f"\nEvents by source:")
        for src, count in sorted(sources.items(), key=lambda x: -x[1]):
            print(f"  {src}: {count} events")
        
        # Check venue data completeness
        with_venue = sum(1 for e in unique_events if e.get('city') and e.get('latitude'))
        print(f"\nEvents with complete venue data: {with_venue} ({with_venue*100//len(unique_events) if unique_events else 0}%)")
    
    def _export_csv(self, events: List[Dict], filename: str):
        """Export to CSV."""
        os.makedirs("output", exist_ok=True)
        
        if not events:
            return
        
        fieldnames = list(events[0].keys())
        with open(filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(events)
        
        print(f"  Created: {filename} ({len(events)} events)")
    
    def _export_json(self, events: List[Dict], filename: str):
        """Export to JSON."""
        os.makedirs("output", exist_ok=True)
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(events, f, indent=2, ensure_ascii=False)
        
        print(f"  Created: {filename} ({len(events)} events)")


def main():
    """Main entry point."""
    combiner = DataCombiner()
    combiner.combine_and_export()


if __name__ == "__main__":
    main()
