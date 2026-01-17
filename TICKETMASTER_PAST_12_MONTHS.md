# Ticketmaster API - Past 12 Months Sports Events

## API URL

**Base URL:** `https://app.ticketmaster.com/discovery/v2/events.json`

**Full URL with Parameters:**
```
https://app.ticketmaster.com/discovery/v2/events.json?apikey=MMbuVt24GkJpW4dxsDpwWew1dKFGyE3K&countryCode=US&classificationName=Sports&startDateTime=2025-01-17T00:00:00Z&endDateTime=2026-01-17T23:59:59Z&size=200&page=0
```

## Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `apikey` | `MMbuVt24GkJpW4dxsDpwWew1dKFGyE3K` | Your Ticketmaster API key |
| `countryCode` | `US` | Two-letter country code |
| `classificationName` | `Sports` | Event classification |
| `startDateTime` | `2025-01-17T00:00:00Z` | Start date (12 months ago) - ISO 8601 format |
| `endDateTime` | `2026-01-17T23:59:59Z` | End date (today) - ISO 8601 format |
| `size` | `200` | Results per page (max 200) |
| `page` | `0` | Page number (0-indexed) |

## Date Range Calculation

**Past 12 Months:**
- **Start:** 12 months ago from today
- **End:** Today

**Example (as of January 17, 2026):**
- Start: `2025-01-17T00:00:00Z`
- End: `2026-01-17T23:59:59Z`

## Response Format

The API returns JSON with this structure:

```json
{
  "_embedded": {
    "events": [
      {
        "id": "17GZvxG62DumfGc",
        "name": "Brooklyn Nets v. Phoenix Suns",
        "url": "https://www.ticketmaster.com/...",
        "dates": {
          "start": {
            "localDate": "2026-01-19",
            "localTime": "19:30:00",
            "dateTime": "2026-01-20T00:30:00Z"
          },
          "timezone": "America/New_York"
        },
        "classifications": [
          {
            "segment": {"name": "Sports"},
            "genre": {"name": "Basketball"},
            "subGenre": {"name": "NBA"}
          }
        ],
        "_embedded": {
          "venues": [
            {
              "name": "Barclays Center",
              "city": {"name": "Brooklyn"},
              "state": {"stateCode": "NY", "name": "New York"},
              "location": {
                "latitude": "40.68285000",
                "longitude": "-73.97519000"
              }
            }
          ]
        }
      }
    ]
  },
  "page": {
    "size": 200,
    "number": 0,
    "totalPages": 13781,
    "totalElements": 275613
  }
}
```

## Normalized CSV Format

After processing, events are normalized to match `output/sportsEvents.csv` format:

| Column | Description | Example |
|--------|-------------|---------|
| `event_id` | Unique event ID (prefixed with TM_) | `TM_17GZvxG62DumfGc` |
| `event_name` | Event name | `Brooklyn Nets v. Phoenix Suns` |
| `event_type` | Sport/event type | `NBA` |
| `event_date` | Event date (YYYY-MM-DD) | `2026-01-19` |
| `event_datetime` | Full datetime (ISO format) | `2026-01-20T00:30:00+00:00` |
| `venue_name` | Venue name | `Barclays Center` |
| `city` | City name | `Brooklyn` |
| `state` | State code or name | `NY` |
| `latitude` | Venue latitude | `40.68285000` |
| `longitude` | Venue longitude | `-73.97519000` |
| `location_name` | Formatted location | `Brooklyn, NY` |
| `source` | Data source | `Ticketmaster` |
| `url` | Event URL | `https://www.ticketmaster.com/...` |

## Pagination

The API supports pagination. To get all events:

1. Start with `page=0`
2. Check `page.totalPages` in response
3. Increment `page` until you reach `totalPages - 1`

**Example:**
- Page 0: `&page=0`
- Page 1: `&page=1`
- Page 2: `&page=2`
- ... (up to page 13780 based on the example response)

## Usage in Python

```python
import requests
from datetime import datetime, timedelta

# Calculate date range (past 12 months)
end_date = datetime.now()
start_date = end_date - timedelta(days=365)

# API parameters
url = "https://app.ticketmaster.com/discovery/v2/events.json"
params = {
    'apikey': 'MMbuVt24GkJpW4dxsDpwWew1dKFGyE3K',
    'countryCode': 'US',
    'classificationName': 'Sports',
    'startDateTime': start_date.strftime('%Y-%m-%dT%H:%M:%SZ'),
    'endDateTime': end_date.strftime('%Y-%m-%dT%H:%M:%SZ'),
    'size': 200,
    'page': 0
}

# Make request
response = requests.get(url, params=params)
data = response.json()

# Access events
events = data.get('_embedded', {}).get('events', [])
page_info = data.get('page', {})
total_pages = page_info.get('totalPages', 1)
```

## Notes

- **Rate Limiting:** Add delays between requests (0.5-1 second recommended)
- **Historical Data:** Ticketmaster has limited historical data. Most events will be future events.
- **Date Format:** Always use ISO 8601 format: `YYYY-MM-DDTHH:MM:SSZ`
- **Max Page Size:** Maximum `size` parameter is 200
- **Total Results:** The example shows 275,613 total events across 13,781 pages
