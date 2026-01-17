# TheSportsDB Historical Data Improvements

## Overview

Updated `fetch_historical_events.py` to use TheSportsDB's `eventsseason.php` endpoint for better historical data coverage.

## What Changed

### Previous Implementation (Limited)
- Used `eventspastleague.php` which only returns **last ~15 events** per league
- Limited historical coverage

### New Implementation (Enhanced)
- Uses `eventsseason.php` which returns **all events for a specific season**
- Fetches multiple seasons that overlap with the date range
- Still uses `eventspastleague.php` as a fallback for recent events

## Endpoints Used

### 1. `eventsseason.php` (Primary Method)
- **Endpoint**: `https://www.thesportsdb.com/api/v1/json/{APIKEY}/eventsseason.php`
- **Parameters**: 
  - `id`: League ID (required)
  - `s`: Season string (required) - Format: "2024-2025" or "2024"
- **Returns**: All events for that season (includes historical data)

### 2. `eventspastleague.php` (Fallback Method)
- **Endpoint**: `https://www.thesportsdb.com/api/v1/json/{APIKEY}/eventspastleague.php`
- **Parameters**: 
  - `id`: League ID (required)
- **Returns**: Last ~15 past events for the league

## How It Works

1. **Determine Seasons**: Calculates which seasons overlap with the date range
   - For date range Jan 2025 - Jan 2026, it will fetch:
     - "2024-2025" season
     - "2025" season
     - "2025-2026" season
     - "2026" season

2. **Fetch by Season**: For each league, fetches events for all relevant seasons
   - Filters events to only include those in the date range
   - Combines events from multiple seasons

3. **Fallback**: Also fetches from `eventspastleague.php` to catch any recent events not in season data

4. **Deduplication**: Removes duplicate events (same event ID + date)

## Expected Results

### Before (Using only `eventspastleague.php`):
- ~15 events per league = ~120 events total (for 8 leagues)
- Limited to very recent past events

### After (Using `eventsseason.php`):
- **Hundreds to thousands of events per league** (depending on season length)
- Complete season coverage (e.g., 82 games for NBA regular season)
- Much better historical data coverage

## Usage

No changes needed in usage:

```bash
python fetch_historical_events.py
```

Or with API key:

```bash
export TICKETMASTER_API_KEY="your_key"
python fetch_historical_events.py
```

## API Key

TheSportsDB is free and uses API key `123` for testing. The script defaults to this if no API key is provided.

## Limitations

1. **Season Format**: Different leagues may use different season formats
   - Some use "2024-2025" (multi-year)
   - Some use "2024" (single year)
   - The script tries both formats

2. **Data Availability**: Historical data depends on what TheSportsDB has stored
   - Some older seasons may not have complete data
   - Some leagues may have gaps

3. **Rate Limiting**: The script includes delays (0.5s) between requests to avoid rate limiting

## Testing

To test the new implementation:

```bash
# Run the historical events fetcher
python fetch_historical_events.py

# Check the output CSV files
cat output/historical_sports_events_000.csv | head -20
```

You should see significantly more events than before, especially for leagues with full seasons (NBA, NFL, MLB, NHL).
