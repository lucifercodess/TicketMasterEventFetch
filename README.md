# Sports Events Data Fetcher

A Python script to fetch historical (past 12 months) and scheduled (next 90 days) sports events in the US from multiple APIs.

## Features

- Fetches sports events from:
  - **Ticketmaster Discovery API v2** - Comprehensive sports event data
  - **TheSportsDB API** (Free) - Major US sports leagues (NBA, NFL, MLB, NHL, MLS, WNBA, NCAA)
- Extracts data fields:
  - Event name
  - Event type (NBA, NFL, etc.)
  - Location (city, state)
  - Latitude/Longitude
  - Venue name
  - Event date/time
- Exports to both CSV and JSON formats
- Automatically splits files to stay under 100MB limit per file
- Deduplicates events from multiple sources

## Prerequisites

- Python 3.7 or higher
- Ticketmaster API key (optional, but recommended for comprehensive data)
  - Get your API key at: https://developer.ticketmaster.com/
  - TheSportsDB API is free and doesn't require an API key

## Installation

1. Clone or download this repository

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. **Set up API Keys** (Optional but recommended):
   - See **[SETUP.md](SETUP.md)** for detailed instructions
   - **Quick setup**: Get Ticketmaster API key from https://developer.ticketmaster.com/
   - TheSportsDB is free and doesn't require an API key

## Usage

### Option 1: Using Environment Variable

Set your Ticketmaster API key as an environment variable:

```bash
export TICKETMASTER_API_KEY="your_api_key_here"
python fetch_sports_events.py
```

### Option 2: Using Command Line Argument

```bash
python fetch_sports_events.py your_ticketmaster_api_key
```

### Option 3: Without Ticketmaster API Key

The script will work with just TheSportsDB (free API) if you don't provide a Ticketmaster API key:

```bash
python fetch_sports_events.py
```

Note: You'll get more comprehensive data with a Ticketmaster API key.

## Output

The script creates an `output/` directory with the following files:

- `sports_events_000.json`, `sports_events_001.json`, ... - JSON format files (max 100MB each)
- `sports_events_000.csv`, `sports_events_001.csv`, ... - CSV format files (max 100MB each)

### Data Schema

Each event record contains:

- `event_id` - Unique identifier (prefixed with source: TM_ or TSDB_)
- `event_name` - Name of the event
- `event_type` - Sport/league type (e.g., "NBA", "NFL", "Sports")
- `event_date` - Event date (YYYY-MM-DD)
- `event_datetime` - Full datetime (ISO format)
- `venue_name` - Name of the venue
- `city` - City name
- `state` - State code or name
- `latitude` - Venue latitude (if available)
- `longitude` - Venue longitude (if available)
- `location_name` - Formatted "City, State"
- `source` - API source ("Ticketmaster" or "TheSportsDB")
- `url` - Event URL (if available)

## Configuration

You can modify the time period in the script by editing the `fetch_all_events()` call:

```python
# Default: 12 months historical, 90 days upcoming
fetcher.fetch_all_events(historical_months=12, upcoming_days=90)
```

Or modify the supported sports leagues by editing the `SPORTS_LEAGUES` dictionary in the `SportsEventsFetcher` class.

## Rate Limiting

The script includes rate limiting delays:
- Ticketmaster: 0.5 seconds between requests
- TheSportsDB: 1 second between requests (free tier)

## Notes

- Some events may not have latitude/longitude coordinates if the API doesn't provide them
- The script deduplicates events based on event name, date, and venue
- Ticketmaster API has pagination limits (max ~1000 items per query), so the script splits date ranges into 30-day chunks
- TheSportsDB free tier may have rate limits and coverage limitations

## API References

- Ticketmaster Discovery API: https://developer.ticketmaster.com/products-and-docs/apis/discovery-api/v2/
- TheSportsDB API: https://www.thesportsdb.com/documentation

## License

This script is provided as-is for data collection purposes.
