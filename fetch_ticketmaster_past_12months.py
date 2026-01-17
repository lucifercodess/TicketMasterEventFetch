#!/usr/bin/env python3
"""
Fetch Ticketmaster Sports Events for Past 12 Months
Exports data to CSV and JSON files matching sportsEvents.csv format.
"""

import os
import sys
import json
import csv
import time
import requests
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class TicketmasterPastEventsFetcher:
    """Fetch and export Ticketmaster events for past 12 months."""
    
    def __init__(self, ticketmaster_api_key: Optional[str] = None):
        """
        Initialize the fetcher.
        
        Args:
            ticketmaster_api_key: Ticketmaster API key (or from env var)
        """
        self.ticketmaster_api_key = ticketmaster_api_key or os.getenv('TICKETMASTER_API_KEY')
        if not self.ticketmaster_api_key:
            print("Warning: No Ticketmaster API key provided.")
            print("Set TICKETMASTER_API_KEY environment variable or pass as argument.")
            sys.exit(1)
        
        self.ticketmaster_base_url = "https://app.ticketmaster.com/discovery/v2"
        self.events: List[Dict] = []
    
    def fetch_ticketmaster_events(self, start_date: datetime, end_date: datetime) -> List[Dict]:
        """
        Fetch Ticketmaster events for the specified date range.
        
        Args:
            start_date: Start date for events
            end_date: End date for events
            
        Returns:
            List of normalized event dictionaries
        """
        events = []
        page_size = 200
        max_pages = 1000  # Safety limit
        today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        
        print(f"Fetching Ticketmaster events from {start_date.date()} to {end_date.date()}")
        print(f"Note: Only including events that occurred BEFORE today ({today.date()})")
        
        page = 0
        while page < max_pages:
            try:
                url = f"{self.ticketmaster_base_url}/events.json"
                params = {
                    'apikey': self.ticketmaster_api_key,
                    'countryCode': 'US',
                    'classificationName': 'Sports',
                    'startDateTime': start_date.strftime('%Y-%m-%dT%H:%M:%SZ'),
                    'endDateTime': end_date.strftime('%Y-%m-%dT%H:%M:%SZ'),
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
                
                print(f"  Page {page + 1}: Found {len(page_events)} events (filtering for past events only)")
                
                for event in page_events:
                    normalized_event = self._normalize_ticketmaster_event(event, today)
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
        
        print(f"Fetched {len(events)} total events from Ticketmaster")
        return events
    
    def _normalize_ticketmaster_event(self, event: Dict, today: Optional[datetime] = None) -> Optional[Dict]:
        """Normalize a Ticketmaster event to match sportsEvents.csv format."""
        if today is None:
            today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
            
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
            
            # Only include events that are in the PAST (before today)
            # Compare dates only (ignore time)
            if event_date.date() >= today.date():
                return None  # Skip future events or events from today
            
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
            
            # Format datetime to match CSV format (YYYY-MM-DDTHH:MM:SS)
            # Use localTime if available, otherwise use dateTime, otherwise default to 00:00:00
            local_time = dates.get('localTime', '')
            if local_time:
                # Combine date with local time
                event_datetime_str = f"{event_date.strftime('%Y-%m-%d')}T{local_time}"
            elif dates.get('dateTime'):
                # Parse ISO datetime and format it
                dt_str = dates.get('dateTime', '')
                try:
                    dt = datetime.fromisoformat(dt_str.replace('Z', '+00:00'))
                    event_datetime_str = dt.strftime('%Y-%m-%dT%H:%M:%S')
                except:
                    event_datetime_str = event_date.strftime('%Y-%m-%dT%H:%M:%S')
            else:
                # Default to midnight if no time specified
                event_datetime_str = event_date.strftime('%Y-%m-%dT%H:%M:%S')
            
            normalized = {
                'event_id': f"TM_{event.get('id', '')}",
                'event_name': event.get('name', ''),
                'event_type': event_type,
                'event_date': event_date.strftime('%Y-%m-%d'),
                'event_datetime': event_datetime_str,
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
            
            if key not in seen and all(key):
                seen.add(key)
                unique_events.append(event)
        
        print(f"Deduplicated: {len(events)} -> {len(unique_events)} events")
        return unique_events
    
    def export_to_csv(self, events: List[Dict], filename: str = "ticketmaster_past_12months.csv"):
        """Export events to CSV file matching sportsEvents.csv format."""
        if not events:
            print("No events to export.")
            return
        
        output_dir = "output"
        os.makedirs(output_dir, exist_ok=True)
        
        filepath = os.path.join(output_dir, filename)
        
        # Define fieldnames in exact order as sportsEvents.csv
        fieldnames = [
            'event_id',
            'event_name',
            'event_type',
            'event_date',
            'event_datetime',
            'venue_name',
            'city',
            'state',
            'latitude',
            'longitude',
            'location_name',
            'source',
            'url'
        ]
        
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            
            for event in events:
                row = {field: event.get(field, '') for field in fieldnames}
                writer.writerow(row)
        
        file_size = os.path.getsize(filepath)
        print(f"Created CSV file: {filepath} ({len(events)} events, {file_size / 1024 / 1024:.2f} MB)")
    
    def export_to_json(self, events: List[Dict], filename: str = "ticketmaster_past_12months.json"):
        """Export events to JSON file."""
        if not events:
            print("No events to export.")
            return
        
        output_dir = "output"
        os.makedirs(output_dir, exist_ok=True)
        
        filepath = os.path.join(output_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(events, f, indent=2, ensure_ascii=False)
        
        file_size = os.path.getsize(filepath)
        print(f"Created JSON file: {filepath} ({len(events)} events, {file_size / 1024 / 1024:.2f} MB)")
    
    def fetch_past_12_months(self):
        """Fetch events for the past 12 months."""
        today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        yesterday = today - timedelta(days=1)
        yesterday_end = yesterday.replace(hour=23, minute=59, second=59)
        start_date = today - timedelta(days=365)  # 12 months ago
        
        print("=" * 60)
        print(f"Fetching Ticketmaster Sports Events")
        print(f"Date Range: {start_date.date()} to {yesterday.date()} (Past 12 Months - Excluding Today)")
        print("=" * 60)
        print()
        
        # Fetch events (only up to yesterday, excluding today and future)
        events = self.fetch_ticketmaster_events(start_date, yesterday_end)
        
        if not events:
            print("No events found.")
            return
        
        # Deduplicate
        unique_events = self.deduplicate_events(events)
        
        if not unique_events:
            print("No unique events after deduplication.")
            return
        
        # Export to CSV and JSON
        print("\nExporting to CSV...")
        self.export_to_csv(unique_events)
        
        print("\nExporting to JSON...")
        self.export_to_json(unique_events)
        
        print("\n" + "=" * 60)
        print(f"✅ Successfully exported {len(unique_events)} events")
        print("=" * 60)


def main():
    """Main function."""
    # Get API key from command line argument or environment variable
    api_key = None
    if len(sys.argv) > 1:
        api_key = sys.argv[1]
    
    fetcher = TicketmasterPastEventsFetcher(ticketmaster_api_key=api_key)
    fetcher.fetch_past_12_months()


if __name__ == "__main__":
    main()
