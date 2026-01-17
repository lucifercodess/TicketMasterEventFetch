# Postman Setup for Ticketmaster API

## Parameters Object (JSON)

```json
{
  "apikey": "MMbuVt24GkJpW4dxsDpwWew1dKFGyE3K",
  "countryCode": "US",
  "classificationName": "Sports",
  "startDateTime": "2025-01-17T00:00:00Z",
  "endDateTime": "2026-01-16T23:59:59Z",
  "size": "200",
  "page": "0"
}
```

## Step-by-Step Postman Setup

### 1. Create New Request
- Click **"New"** → **"HTTP Request"** (or press `Ctrl+N` / `Cmd+N`)

### 2. Set Method and URL
- **Method:** Select `GET` from dropdown
- **URL:** Enter: `https://app.ticketmaster.com/discovery/v2/events.json`

### 3. Add Parameters (Two Ways)

#### **Method A: Using Params Tab (Recommended)**
1. Click on **"Params"** tab (below the URL bar)
2. Add each parameter in the table:

| Key | Value |
|-----|-------|
| `apikey` | `MMbuVt24GkJpW4dxsDpwWew1dKFGyE3K` |
| `countryCode` | `US` |
| `classificationName` | `Sports` |
| `startDateTime` | `2025-01-17T00:00:00Z` |
| `endDateTime` | `2026-01-16T23:59:59Z` |
| `size` | `200` |
| `page` | `0` |

**Note:** Postman will automatically build the URL with query parameters

#### **Method B: Direct URL (Alternative)**
Paste this complete URL directly in the URL field:
```
https://app.ticketmaster.com/discovery/v2/events.json?apikey=MMbuVt24GkJpW4dxsDpwWew1dKFGyE3K&countryCode=US&classificationName=Sports&startDateTime=2025-01-17T00:00:00Z&endDateTime=2026-01-16T23:59:59Z&size=200&page=0
```

### 4. Send Request
- Click the blue **"Send"** button
- Wait for response (usually takes 1-3 seconds)

### 5. View Response
- Response will appear in the **"Body"** tab below
- You can also check **"Headers"** and **"Status"** tabs

---

## Parameter Descriptions

| Parameter | Required | Description | Example |
|-----------|----------|-------------|---------|
| `apikey` | ✅ Yes | Your Ticketmaster API key | `MMbuVt24GkJpW4dxsDpwWew1dKFGyE3K` |
| `countryCode` | ✅ Yes | Two-letter country code | `US` |
| `classificationName` | ✅ Yes | Event classification | `Sports` |
| `startDateTime` | ✅ Yes | Start date (ISO 8601) | `2025-01-17T00:00:00Z` |
| `endDateTime` | ✅ Yes | End date (ISO 8601) | `2026-01-16T23:59:59Z` |
| `size` | No | Results per page (max 200) | `200` |
| `page` | No | Page number (0-indexed) | `0` |

---

## Example Date Ranges (Past 12 Months)

### Full Year Range:
```
startDateTime: 2025-01-17T00:00:00Z
endDateTime: 2026-01-16T23:59:59Z
```

### Month by Month (30-day chunks):

**Month 1 (Jan 17 - Feb 16, 2025):**
```
startDateTime: 2025-01-17T00:00:00Z
endDateTime: 2025-02-16T23:59:59Z
```

**Month 2 (Feb 16 - Mar 18, 2025):**
```
startDateTime: 2025-02-16T00:00:00Z
endDateTime: 2025-03-18T23:59:59Z
```

**Month 3 (Mar 18 - Apr 17, 2025):**
```
startDateTime: 2025-03-18T00:00:00Z
endDateTime: 2025-04-17T23:59:59Z
```

*(Continue pattern for all 12 months)*

---

## Expected Response Format

```json
{
  "_embedded": {
    "events": [
      {
        "id": "event_id_here",
        "name": "Event Name",
        "url": "https://www.ticketmaster.com/event/...",
        "dates": {
          "start": {
            "localDate": "2025-01-20",
            "localTime": "19:00:00",
            "dateTime": "2025-01-20T19:00:00Z"
          }
        },
        "_embedded": {
          "venues": [
            {
              "name": "Venue Name",
              "city": {
                "name": "Los Angeles"
              },
              "state": {
                "stateCode": "CA",
                "name": "California"
              },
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

## Troubleshooting

### ❌ Error: "Failed to resolve API Key variable request.queryparam.apikey"

This error means Ticketmaster can't find your API key. Try these fixes:

**Fix 1: Verify API Key in Postman Params Tab**
1. Make sure you're in the **"Params"** tab (not Headers)
2. Check the parameter is named exactly: `apikey` (lowercase, no spaces)
3. Make sure the value is exactly: `MMbuVt24GkJpW4dxsDpwWew1dKFGyE3K` (no quotes, no spaces)
4. Check the checkbox next to the parameter is **checked** ✅

**Fix 2: Test with Simpler URL First**
Try this minimal test URL to verify your key works:
```
https://app.ticketmaster.com/discovery/v2/events.json?apikey=MMbuVt24GkJpW4dxsDpwWew1dKFGyE3K
```
If this works, your key is valid. The problem is with other parameters.

**Fix 3: Check API Key is Active**
1. Go to: https://developer.ticketmaster.com/
2. Log in to your account
3. Check if the API key `MMbuVt24GkJpW4dxsDpwWew1dKFGyE3K` is active
4. Make sure it has access to "Discovery API v2"
5. Regenerate if needed

**Fix 4: Use Direct URL (Bypass Params Tab)**
Instead of using the Params tab, paste the full URL directly:
```
https://app.ticketmaster.com/discovery/v2/events.json?apikey=MMbuVt24GkJpW4dxsDpwWew1dKFGyE3K&countryCode=US&classificationName=Sports&startDateTime=2025-01-17T00:00:00Z&endDateTime=2026-01-16T23:59:59Z&size=200&page=0
```

**Fix 5: Check for URL Encoding Issues**
In Postman Params tab, make sure "Encode" is checked, but the value itself should not be double-encoded.

### No Results Returned?
- **Check date range** - Ticketmaster may not have historical data for those dates
- **Try future dates** - Ticketmaster works better for upcoming events
- **Check API key** - Make sure the key is correct and active

### Error 401 (Unauthorized)?
- Your API key might be invalid or expired
- Double-check the `apikey` parameter value

### Error 400 (Bad Request)?
- Check date format - must be ISO 8601: `YYYY-MM-DDTHH:MM:SSZ`
- Make sure `countryCode` is exactly `US` (uppercase)
- Verify `classificationName` is exactly `Sports` (case-sensitive)

---

## Quick Copy-Paste URL

For quick testing, paste this into Postman URL field:

```
https://app.ticketmaster.com/discovery/v2/events.json?apikey=MMbuVt24GkJpW4dxsDpwWew1dKFGyE3K&countryCode=US&classificationName=Sports&startDateTime=2025-01-17T00:00:00Z&endDateTime=2026-01-16T23:59:59Z&size=200&page=0
```
