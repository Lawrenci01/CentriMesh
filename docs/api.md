# SentryMesh Backend API

This document is the frontend integration contract for the SentryMesh FastAPI backend.

## Base URL

Local backend:

```txt
http://localhost:8000/api/v1
```

Render backend:

```txt
https://centrimeshx.onrender.com/api/v1
```

Android emulator:

```txt
http://10.0.2.2:8000/api/v1
```

Flutter run example:

```sh
flutter run --dart-define=SENTRYMESH_API_BASE_URL=http://10.0.2.2:8000/api/v1
```

Render Flutter/web example:

```sh
flutter run --dart-define=SENTRYMESH_API_BASE_URL=https://centrimeshx.onrender.com/api/v1
```

All request and response bodies use JSON unless noted.

## Current Auth Status

Auth is currently demo auth for frontend integration. It returns a bearer token, but protected-route enforcement is not implemented yet.

Seeded demo accounts:

```txt
Resident:  user123@gmail.com / 12345678
Responder: responder123@gmail.com / 12345678
```

## Enum Values

Hazard types:

```txt
flood
landslide
typhoon
medical
distress
infrastructure
```

Alert severities:

```txt
low
medium
high
critical
```

Rescue statuses:

```txt
pending
acknowledged
inProgress
resolved
cancelled
```

## Endpoints

### `POST /auth/login`

Purpose: Login a resident or responder demo account and return user details plus a bearer token.

Request:

```json
{
  "email": "user123@gmail.com",
  "password": "12345678"
}
```

Response `200`:

```json
{
  "access_token": "demo-citizen-10000000-0000-0000-0000-000000000001",
  "token_type": "bearer",
  "user": {
    "id": "10000000-0000-0000-0000-000000000001",
    "name": "Sentry User",
    "email": "user123@gmail.com",
    "role": "citizen"
  }
}
```

Errors:

```txt
401 Incorrect username or password
```

Notes:

- Accepts JSON body.
- Also accepts form-style `username`/`password` for compatibility.
- Production password hashing/JWT validation is not yet implemented.

### `POST /auth/register`

Purpose: Create a new resident account.

Request:

```json
{
  "first_name": "Juan",
  "last_name": "Dela Cruz",
  "email": "juan@example.com",
  "address": "Naga City, Camarines Sur",
  "password": "12345678"
}
```

Response `201`:

```json
{
  "user": {
    "id": "generated-user-uuid",
    "name": "Juan Dela Cruz",
    "email": "juan@example.com",
    "role": "citizen"
  }
}
```

Errors:

```txt
409 An account already exists for this email
```

Notes:

- Registered users are created with role `citizen`.
- Passwords are stored as PBKDF2-SHA256 hashes.

### `GET /alerts`

Purpose: Return active disaster alerts for the resident app and responder dashboard.

Query parameters:

```txt
skip: integer, optional, default 0
limit: integer, optional, default 100
```

Response `200`:

```json
{
  "items": [
    {
      "id": "20000000-0000-0000-0000-000000000001",
      "title": "Flash Flood Warning",
      "location": "San Felipe, Naga City",
      "message": "Water level is rising near low-lying streets. Evacuate toward higher ground.",
      "severity": "high",
      "hazard_type": "flood",
      "issued_at": "2026-06-08T14:24:00Z"
    }
  ]
}
```

Frontend model match:

```txt
AlertModel
```

### `GET /dashboard`

Purpose: Return aggregated responder dashboard statistics.

Response `200`:

```json
{
  "active_alerts": 3,
  "pending_rescues": 2,
  "online_nodes": 3,
  "total_nodes": 4,
  "recent_hazard_level": "high"
}
```

Field purpose:

```txt
active_alerts: total current alerts
pending_rescues: rescue requests waiting or acknowledged
online_nodes: sensor nodes with online status
total_nodes: total registered sensor nodes
recent_hazard_level: highest/recent hazard summary for dashboard display
```

### `GET /family/members`

Purpose: Return family safety status records for the demo resident account.

Response `200`:

```json
{
  "items": [
    {
      "id": "50000000-0000-0000-0000-000000000001",
      "name": "John Paul Cambiado",
      "relationship": "Self",
      "status": "needsHelp",
      "updated_at": "2026-06-08T14:38:00Z",
      "avatar_url": null
    }
  ]
}
```

Frontend model match:

```txt
FamilyMemberModel
```

Current note:

- This currently returns seeded demo resident family members.
- User-specific auth filtering will be added when real auth is implemented.

### `GET /safe-routes`

Purpose: Return the recommended safe route for the map screen.

Query parameters:

```txt
origin_lat: float, optional
origin_lng: float, optional
destination_lat: float, optional
destination_lng: float, optional
```

Current behavior:

- Query parameters are accepted for frontend compatibility.
- Current implementation returns the best seeded route.
- Full route calculation from origin/destination is not implemented yet.

Response `200`:

```json
{
  "id": "60000000-0000-0000-0000-000000000001",
  "label": "Route to Naga City Science High Evacuation Center",
  "distance_km": 3.8,
  "estimated_minutes": 14,
  "risk_level": "Low",
  "waypoints": [
    {
      "latitude": 13.6428,
      "longitude": 123.1955
    },
    {
      "latitude": 13.639,
      "longitude": 123.1988
    }
  ]
}
```

Errors:

```txt
404 No safe route is available
```

Frontend model match:

```txt
RouteModel
```

### `GET /safe-routes/items`

Purpose: Return all seeded safe routes. Useful for responder map views or route selection.

Response `200`:

```json
{
  "items": [
    {
      "id": "60000000-0000-0000-0000-000000000001",
      "label": "Route to Naga City Science High Evacuation Center",
      "distance_km": 3.8,
      "estimated_minutes": 14,
      "risk_level": "Low",
      "waypoints": [
        {
          "latitude": 13.6428,
          "longitude": 123.1955
        }
      ]
    }
  ]
}
```

### `GET /rescue-requests`

Purpose: Return rescue requests for responder queue/dashboard.

Query parameters:

```txt
skip: integer, optional, default 0
limit: integer, optional, default 100
```

Response `200`:

```json
{
  "items": [
    {
      "id": "30000000-0000-0000-0000-000000000001",
      "emergency_type": "distress",
      "people_needing_help": 1,
      "description": "Resident SOS received. Caller reports rising water near home entrance.",
      "status": "pending",
      "created_at": "2026-06-08T14:38:00Z",
      "photo_url": null
    }
  ]
}
```

Frontend model match:

```txt
RescueRequestModel
```

### `POST /rescue-requests`

Purpose: Create a rescue request from the resident app.

Request:

```json
{
  "id": "optional-client-generated-uuid",
  "emergency_type": "distress",
  "people_needing_help": 1,
  "description": "Water is rising outside our home. Need evacuation assistance.",
  "status": "pending",
  "created_at": "2026-06-08T14:40:00Z",
  "photo_url": null
}
```

Required fields:

```txt
emergency_type
people_needing_help
description
```

Optional fields:

```txt
id
status
created_at
photo_url
```

Response `201`:

```json
{
  "id": "generated-or-client-provided-uuid",
  "emergency_type": "distress",
  "people_needing_help": 1,
  "description": "Water is rising outside our home. Need evacuation assistance.",
  "status": "pending",
  "created_at": "2026-06-08T14:40:00Z",
  "photo_url": null
}
```

Errors:

```txt
400 Unable to create rescue request
```

## Frontend Integration Notes

The Flutter frontend zip currently has endpoint constants matching these routes, but its `ApiClient` is still a stub. The frontend team needs to implement real HTTP calls in:

```txt
lib/core/network/api_client.dart
```

The Flutter base URL should include `/api/v1`:

```sh
flutter run --dart-define=SENTRYMESH_API_BASE_URL=http://10.0.2.2:8000/api/v1
```

For the live Render backend, use:

```sh
flutter run --dart-define=SENTRYMESH_API_BASE_URL=https://centrimeshx.onrender.com/api/v1
```

## Implemented Now

```txt
POST /api/v1/auth/login
POST /api/v1/auth/register
GET  /api/v1/alerts
GET  /api/v1/dashboard
GET  /api/v1/family/members
GET  /api/v1/safe-routes
GET  /api/v1/safe-routes/items
GET  /api/v1/rescue-requests
POST /api/v1/rescue-requests
```

## Planned Next APIs

These are not implemented yet, but they are recommended for the responder map and roadmap features:

```txt
PATCH /api/v1/rescue-requests/{id}
GET   /api/v1/sensor-nodes
GET   /api/v1/community-reports
GET   /api/v1/evacuation-centers
GET   /api/v1/blocked-roads
POST  /api/v1/community-reports
POST  /api/v1/sensor-readings
```

Purpose of planned APIs:

```txt
PATCH /rescue-requests/{id}: responder status updates
GET /sensor-nodes: live LoRa node map
GET /community-reports: SMS/USSD pulse reports
GET /evacuation-centers: shelter markers
GET /blocked-roads: map hazard overlays
POST /community-reports: submit resident report
POST /sensor-readings: ingest LoRa/sensor data
```
