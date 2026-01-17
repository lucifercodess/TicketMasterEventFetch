# Postman Setup - Ticketmaster Past 12 Months Sports Events

## Quick Start URL

**Copy this complete URL into Postman:**

```
https://app.ticketmaster.com/discovery/v2/events.json?apikey=MMbuVt24GkJpW4dxsDpwWew1dKFGyE3K&countryCode=US&classificationName=Sports&startDateTime=2025-01-17T00:00:00Z&endDateTime=2026-01-17T23:59:59Z&size=200&page=0
```

---

## Step-by-Step Postman Setup

### 1. Create New Request
- Click **"New"** → **"HTTP Request"** (or press `Ctrl+N` / `Cmd+N`)

### 2. Set Method and URL
- **Method:** Select `GET` from dropdown (GET is default)
- **URL:** `https://app.ticketmaster.com/discovery/v2/events.json`

### 3. Add Parameters (Two Methods)

#### **Method A: Using Params Tab (Recommended)**

1. Click on **"Params"** tab (below the URL bar)
2. Add each parameter in the table (make sure checkbox is checked ✅):

| Key | Value | Checked? |
|-----|-------|----------|
| `apikey` | `MMbuVt24GkJpW4dxsDpwWew1dKFGyE3K` | ✅ |
| `countryCode` | `US` | ✅ |
| `classificationName` | `Sports` | ✅ |
| `startDateTime` | `2025-01-17T00:00:00Z` | ✅ |
| `endDateTime` | `2026-01-17T23:59:59Z` | ✅ |
| `size` | `200` | ✅ |
| `page` | `0` | ✅ |

**Note:** Postman will automatically build the URL with query parameters

#### **Method B: Direct URL (Alternative)**

Paste this complete URL directly in the URL field:
```
https://app.ticketmaster.com/discovery/v2/events.json?apikey=MMbuVt24GkJpW4dxsDpwWew1dKFGyE3K&countryCode=US&classificationName=Sports&startDateTime=2025-01-17T00:00:00Z&endDateTime=2026-01-17T23:59:59Z&size=200&page=0
```

### 4. Body Tab
**⚠️ IMPORTANT:** This is a **GET request**, so you do **NOT** need to add anything in the **Body** tab. Leave it empty or don't use it.

### 5. Headers (Optional)
No special headers required. Postman will automatically add:
- `Accept: */*`
- `User-Agent: PostmanRuntime/...`

### 6. Send Request
- Click the blue **"Send"** button
- Wait for response (usually takes 1-3 seconds)

---

## Expected Response Structure

You should receive a JSON response like this:

```json
{
  "_embedded": {
    "events": [
      {
        "name": "Brooklyn Nets v. Phoenix Suns",
        "type": "event",
        "id": "17GZvxG62DumfGc",
        "url": "https://www.ticketmaster.com/brooklyn-nets-v-phoenix-suns-brooklyn-new-york-01-19-2026/event/300062FECDB9432D",
        "dates": {
          "start": {
            "localDate": "2026-01-19",
            "localTime": "19:30:00",
            "dateTime": "2026-01-20T00:30:00Z"
          },
          "timezone": "America/New_York",
          "status": {
            "code": "onsale"
          }
        },
        "classifications": [
          {
            "primary": true,
            "segment": {
              "id": "KZFzniwnSyZfZ7v7nE",
              "name": "Sports"
            },
            "genre": {
              "id": "KnvZfZ7vAde",
              "name": "Basketball"
            },
            "subGenre": {
              "id": "KZazBEonSMnZfZ7vFJA",
              "name": "NBA"
            }
          }
        ],
        "_embedded": {
          "venues": [
            {
              "name": "Barclays Center",
              "type": "venue",
              "id": "KovZ917AtP3",
              "city": {
                "name": "Brooklyn"
              },
              "state": {
                "name": "New York",
                "stateCode": "NY"
              },
              "country": {
                "name": "United States Of America",
                "countryCode": "US"
              },
              "location": {
                "latitude": "40.68285000",
                "longitude": "-73.97519000"
              },
              "address": {
                "line1": "620 Atlantic Ave"
              }
            }
          ],
          "attractions": [
            {
              "name": "Brooklyn Nets",
              "type": "attraction",
              "id": "K8vZ9171o5f"
            },
            {
              "name": "Phoenix Suns",
              "type": "attraction",
              "id": "K8vZ9171oZf"
            }
          ]
        }
      }
    ]
  },
  "_links": {
    "first": {
      "href": "/discovery/v2/events.json?page=0&size=20"
    },
    "self": {
      "href": "/discovery/v2/events.json"
    },
    "next": {
      "href": "/discovery/v2/events.json?page=1&size=20"
    },
    "last": {
      "href": "/discovery/v2/events.json?page=13780&size=20"
    }
  },
  "page": {
    "size": 200,
    "totalElements": 275613,
    "totalPages": 13781,
    "number": 0
  }
}
```

---

## Response Fields Explained

### Main Response Structure:
- `_embedded.events[]` - Array of event objects
- `page` - Pagination information
- `_links` - Links for pagination

### Each Event Contains:
- `id` - Unique event ID
- `name` - Event name (e.g., "Brooklyn Nets v. Phoenix Suns")
- `url` - Ticketmaster event URL
- `dates.start.localDate` - Event date (YYYY-MM-DD)
- `dates.start.localTime` - Event time (HH:MM:SS)
- `dates.start.dateTime` - Full datetime (ISO 8601)
- `classifications[]` - Event categories (Sports > Basketball > NBA)
- `_embedded.venues[]` - Venue information
- `_embedded.attractions[]` - Teams/performers

### Venue Information:
- `name` - Venue name
- `city.name` - City name
- `state.stateCode` - State code (e.g., "NY")
- `location.latitude` - Latitude coordinate
- `location.longitude` - Longitude coordinate

---

## Testing Different Pages

To test pagination, change the `page` parameter:

**Page 0 (First page):**
```
&page=0
```

**Page 1 (Second page):**
```
&page=1
```

**Page 2 (Third page):**
```
&page=2
```

Check the `page.totalPages` value in the response to see how many pages are available.

---

## Testing Different Date Ranges

### Past 6 Months:
```
startDateTime=2025-07-17T00:00:00Z
endDateTime=2026-01-17T23:59:59Z
```

### Past 3 Months:
```
startDateTime=2025-10-17T00:00:00Z
endDateTime=2026-01-17T23:59:59Z
```

### Specific Month (January 2026):
```
startDateTime=2026-01-01T00:00:00Z
endDateTime=2026-01-31T23:59:59Z
```

---

## Troubleshooting

### ❌ Error: "Failed to resolve API Key"
**Fix:** 
- Make sure `apikey` parameter is spelled exactly (lowercase, no spaces)
- Check the checkbox is checked ✅ in Params tab
- Verify the API key value is correct

### ❌ Error 401 (Unauthorized)
**Fix:**
- API key might be invalid or expired
- Double-check the `apikey` parameter value

### ❌ Error 400 (Bad Request)
**Fix:**
- Check date format - must be ISO 8601: `YYYY-MM-DDTHH:MM:SSZ`
- Make sure `countryCode` is exactly `US` (uppercase)
- Verify `classificationName` is exactly `Sports` (case-sensitive)

### ❌ No Results Returned
**Possible Reasons:**
- Date range might not have events
- Try a future date range (Ticketmaster has more future events)
- Check if `_embedded.events` array exists in response

### ✅ Success Indicators:
- Status code: `200 OK`
- Response has `_embedded.events` array
- `page.totalElements` shows number of events found

---

## Quick Copy-Paste URLs

### Full Range (Past 12 Months) - Page 0:
```
https://app.ticketmaster.com/discovery/v2/events.json?apikey=MMbuVt24GkJpW4dxsDpwWew1dKFGyE3K&countryCode=US&classificationName=Sports&startDateTime=2025-01-17T00:00:00Z&endDateTime=2026-01-17T23:59:59Z&size=200&page=0
```

### Full Range - Page 1:
```
https://app.ticketmaster.com/discovery/v2/events.json?apikey=MMbuVt24GkJpW4dxsDpwWew1dKFGyE3K&countryCode=US&classificationName=Sports&startDateTime=2025-01-17T00:00:00Z&endDateTime=2026-01-17T23:59:59Z&size=200&page=1
```

### Smaller Date Range (Last 3 Months) - Page 0:
```
https://app.ticketmaster.com/discovery/v2/events.json?apikey=MMbuVt24GkJpW4dxsDpwWew1dKFGyE3K&countryCode=US&classificationName=Sports&startDateTime=2025-10-17T00:00:00Z&endDateTime=2026-01-17T23:59:59Z&size=200&page=0
```

---

## Summary

**Request Type:** GET (no body needed)

**URL:** `https://app.ticketmaster.com/discovery/v2/events.json`

**Parameters (in Params tab):**
- `apikey`: `MMbuVt24GkJpW4dxsDpwWew1dKFGyE3K`
- `countryCode`: `US`
- `classificationName`: `Sports`
- `startDateTime`: `2025-01-17T00:00:00Z`
- `endDateTime`: `2026-01-17T23:59:59Z`
- `size`: `200`
- `page`: `0`

**Body:** None (leave empty)

**Expected Response:** JSON with `_embedded.events[]` array containing event data
