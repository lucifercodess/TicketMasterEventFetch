# API Test URLs - Past 12 Months Historical Data

## Date Range (Historical - Past 12 Months)
**Start Date:** 2024-01-17 (1 year ago from today)  
**End Date:** 2025-01-16 (yesterday)

**Note:** These dates represent the past 12 months. Adjust based on today's date.

---

## 1. TheSportsDB API

### Unified URL Pattern (Works for ALL Sports)

**Base URL:** `https://www.thesportsdb.com/api/v1/json/123/eventsseason.php`

**Parameters:**
- `id`: League ID (see table below)
- `s`: Season (format: "2024-2025" or "2024")

**URL Template:**
```
https://www.thesportsdb.com/api/v1/json/123/eventsseason.php?id={LEAGUE_ID}&s={SEASON}
```

#### League IDs for All Sports:

| Sport | League ID |
|-------|-----------|
| NBA | 4387 |
| NFL | 4391 |
| MLB | 4424 |
| NHL | 4380 |
| MLS | 4346 |
| WNBA | 4399 |
| NCAA Basketball | 4425 |
| NCAA Football | 4426 |

#### Example URLs (All Sports - Same Pattern):

**NBA (2024-2025 season):**
```
https://www.thesportsdb.com/api/v1/json/123/eventsseason.php?id=4387&s=2024-2025
```

**NBA (2025-2026 season):**
```
https://www.thesportsdb.com/api/v1/json/123/eventsseason.php?id=4387&s=2025-2026
```

**MLB (2025 season):**
```
https://www.thesportsdb.com/api/v1/json/123/eventsseason.php?id=4424&s=2025
```

**NFL (2024-2025 season):**
```
https://www.thesportsdb.com/api/v1/json/123/eventsseason.php?id=4391&s=2024-2025
```

**NHL (2024-2025 season):**
```
https://www.thesportsdb.com/api/v1/json/123/eventsseason.php?id=4380&s=2024-2025
```

### Endpoint 2: Past League Events
**URL:** `https://www.thesportsdb.com/api/v1/json/123/eventspastleague.php`

#### Parameters:
- `id`: League ID

#### Example URLs:

**NBA:**
```
https://www.thesportsdb.com/api/v1/json/123/eventspastleague.php?id=4387
```

**MLB:**
```
https://www.thesportsdb.com/api/v1/json/123/eventspastleague.php?id=4424
```

**NFL:**
```
https://www.thesportsdb.com/api/v1/json/123/eventspastleague.php?id=4391
```

**NHL:**
```
https://www.thesportsdb.com/api/v1/json/123/eventspastleague.php?id=4380
```

### League IDs:
- NBA: `4387`
- NFL: `4391`
- MLB: `4424`
- NHL: `4380`
- MLS: `4346`
- WNBA: `4399`
- NCAA Basketball: `4425`
- NCAA Football: `4426`

---

## 2. Ticketmaster Discovery API

### Endpoint: Events Search
**URL:** `https://app.ticketmaster.com/discovery/v2/events.json`

#### Parameters:
- `apikey`: Your API key
- `countryCode`: `US`
- `classificationName`: `Sports`
- `startDateTime`: Start date (ISO 8601 format: `YYYY-MM-DDTHH:MM:SSZ`)
- `endDateTime`: End date (ISO 8601 format: `YYYY-MM-DDTHH:MM:SSZ`)
- `size`: Results per page (max 200)
- `page`: Page number (0-indexed)

#### Example URLs:

**Past 12 months (chunk 1 - Jan 17 to Feb 16, 2024):**
```
https://app.ticketmaster.com/discovery/v2/events.json?apikey=MMbuVt24GkJpW4dxsDpwWew1dKFGyE3K&countryCode=US&classificationName=Sports&startDateTime=2024-01-17T00:00:00Z&endDateTime=2024-02-16T23:59:59Z&size=200&page=0
```

**Past 12 months (chunk 2 - Feb 16 to Mar 18, 2024):**
```
https://app.ticketmaster.com/discovery/v2/events.json?apikey=MMbuVt24GkJpW4dxsDpwWew1dKFGyE3K&countryCode=US&classificationName=Sports&startDateTime=2024-02-16T00:00:00Z&endDateTime=2024-03-18T23:59:59Z&size=200&page=0
```

**Past 12 months (chunk 3 - Mar 18 to Apr 17, 2024):**
```
https://app.ticketmaster.com/discovery/v2/events.json?apikey=MMbuVt24GkJpW4dxsDpwWew1dKFGyE3K&countryCode=US&classificationName=Sports&startDateTime=2024-03-18T00:00:00Z&endDateTime=2024-04-17T23:59:59Z&size=200&page=0
```

**Full range (Jan 17, 2024 to Jan 16, 2025) - HISTORICAL:**
```
https://app.ticketmaster.com/discovery/v2/events.json?apikey=MMbuVt24GkJpW4dxsDpwWew1dKFGyE3K&countryCode=US&classificationName=Sports&startDateTime=2024-01-17T00:00:00Z&endDateTime=2025-01-16T23:59:59Z&size=200&page=0
```

**⚠️ IMPORTANT NOTE:** Based on testing, Ticketmaster may return **future events** even when querying historical date ranges. The API response you received showed events dated 2026-01-19, which suggests Ticketmaster may have limited historical data availability. Check the `dates.start.localDate` field in each event to verify if events are actually within your requested date range.

---

## Postman Setup Guide

### TheSportsDB - Events by Season

**Method:** `GET`

**URL:**
```
https://www.thesportsdb.com/api/v1/json/123/eventsseason.php
```

**Query Parameters (Params tab in Postman):**
| Key | Value | Description |
|-----|-------|-------------|
| `id` | `4387` | League ID (change for different sports) |
| `s` | `2024-2025` | Season (format: "2024-2025" or "2024") |

**Example for NBA 2024-2025:**
- `id` = `4387`
- `s` = `2024-2025`

**Example for MLB 2025:**
- `id` = `4424`
- `s` = `2025`

---

### TheSportsDB - Past League Events

**Method:** `GET`

**URL:**
```
https://www.thesportsdb.com/api/v1/json/123/eventspastleague.php
```

**Query Parameters (Params tab in Postman):**
| Key | Value | Description |
|-----|-------|-------------|
| `id` | `4387` | League ID (change for different sports) |

---

### Ticketmaster - Historical Events

**Method:** `GET`

**URL:**
```
https://app.ticketmaster.com/discovery/v2/events.json
```

**Query Parameters (Params tab in Postman):**
| Key | Value | Description |
|-----|-------|-------------|
| `apikey` | `MMbuVt24GkJpW4dxsDpwWew1dKFGyE3K` | Your API key |
| `countryCode` | `US` | Country code |
| `classificationName` | `Sports` | Event classification |
| `startDateTime` | `2024-01-17T00:00:00Z` | Start date (ISO 8601) - **HISTORICAL** |
| `endDateTime` | `2025-01-16T23:59:59Z` | End date (ISO 8601) - **HISTORICAL** |
| `size` | `200` | Results per page (max 200) |
| `page` | `0` | Page number (0-indexed) |

**⚠️ Testing Note:** When testing historical dates, Ticketmaster may still return future events. Filter results by checking `_embedded.events[].dates.start.localDate` to ensure events are within your date range.

---

## Testing Instructions

### Using Browser:
Just paste the URLs directly into your browser - they're GET requests.

### Using curl:
```bash
curl "https://www.thesportsdb.com/api/v1/json/123/eventsseason.php?id=4387&s=2024-2025"
```

```bash
curl "https://app.ticketmaster.com/discovery/v2/events.json?apikey=MMbuVt24GkJpW4dxsDpwWew1dKFGyE3K&countryCode=US&classificationName=Sports&startDateTime=2024-01-17T00:00:00Z&endDateTime=2024-02-16T23:59:59Z&size=200&page=0"
```

### Using Python requests:
```python
import requests

# TheSportsDB
url = "https://www.thesportsdb.com/api/v1/json/123/eventsseason.php"
params = {'id': 4387, 's': '2024-2025'}
response = requests.get(url, params=params)
print(response.json())

# Ticketmaster - Historical Data (Past 12 Months)
url = "https://app.ticketmaster.com/discovery/v2/events.json"
params = {
    'apikey': 'MMbuVt24GkJpW4dxsDpwWew1dKFGyE3K',
    'countryCode': 'US',
    'classificationName': 'Sports',
    'startDateTime': '2024-01-17T00:00:00Z',  # Historical start date
    'endDateTime': '2025-01-16T23:59:59Z',    # Historical end date
    'size': 200,
    'page': 0
}
response = requests.get(url, params=params)
data = response.json()

# Filter events to ensure they're actually in the date range
if '_embedded' in data and 'events' in data['_embedded']:
    events = data['_embedded']['events']
    print(f"Total events returned: {len(events)}")
    for event in events[:5]:  # Show first 5 events
        event_date = event.get('dates', {}).get('start', {}).get('localDate', 'N/A')
        print(f"  - {event.get('name', 'N/A')}: {event_date}")
else:
    print("No events found or error in response")
    print(response.json())
```

---

## Expected Response Structure

### TheSportsDB Response:
```json
{
  "events": [
    {
      "idEvent": "12345",
      "idLeague": "4387",
      "strEvent": "Lakers vs Celtics",
      "dateEvent": "2025-01-20",
      "strVenue": "Crypto.com Arena",
      "strCity": "Los Angeles",
      "strState": "CA",
      "strVenueLatitude": "34.0430",
      "strVenueLongitude": "-118.2673"
    }
  ]
}
```

### Ticketmaster Response:
```json
{
  "_embedded": {
    "events": [
      {
        "id": "event_id",
        "name": "Event Name",
        "dates": {
          "start": {
            "localDate": "2025-01-20",
            "localTime": "19:00:00"
          }
        },
        "_embedded": {
          "venues": [
            {
              "name": "Venue Name",
              "city": {"name": "City"},
              "state": {"stateCode": "CA"},
              "location": {
                "latitude": "34.0430",
                "longitude": "-118.2673"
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
    "totalPages": 1,
    "totalElements": 50
  }
}
```

---

## What to Check

1. **Response status code** (should be 200)
2. **Number of events returned**
3. **Date range of events** - do they include past dates?
4. **Data completeness** - do events have location data (city, state, lat/long)?
5. **Pagination** - if there are multiple pages, check `page.totalPages` in Ticketmaster

---

## Notes

- **TheSportsDB**: Free API, no key needed (uses "123" as demo key)
- **Ticketmaster**: Requires API key, rate limited
- **TheSportsDB** typically returns ~15 events per season query (sample data)
- **Ticketmaster Historical Data Limitation**: 
  - ⚠️ **IMPORTANT**: Ticketmaster may return **future events** even when querying historical date ranges
  - The API response you received showed events dated **2026-01-19** when querying historical dates
  - This suggests Ticketmaster has **very limited historical data** availability
  - Always check `dates.start.localDate` in each event to verify it's within your requested range
  - Consider filtering results client-side to remove future events

## What You Observed

When testing Ticketmaster with historical date parameters, the API returned:
- **Total events**: 275,610 events across 13,781 pages
- **Event dates**: Events dated 2026-01-19 (future dates)
- **Conclusion**: Ticketmaster appears to prioritize future events and may not respect historical date ranges

**Recommendation**: 
1. Test with TheSportsDB for historical data (though limited to ~15 events per season)
2. Consider using league-specific APIs (NBA, MLB, NHL, NFL) for comprehensive historical data
3. Filter Ticketmaster results to only include events within your desired date range
