# SentryMesh Backend Design Document

## 1. Overview
SentryMesh is a resilient disaster response system designed for the ASEAN region. This backend serves as the core processing engine, integrating LoRaWAN sensor data, AI-driven hazard prediction, and responder coordination.

## 2. Tech Stack
- **Framework:** FastAPI (Python 3.11+)
- **Database:** PostgreSQL + PostGIS (Geospatial data support)
- **ORM:** SQLAlchemy (Async)
- **Authentication:** JWT-based OAuth2
- **AI/ML:** PyTorch (Spatial-Temporal GNN), HuggingFace (DistilBERT for NLP)
- **Task Queue:** Celery + Redis (Background processing for AI and Alerts)
- **External APIs:** Twilio (SMS/Voice), Mapbox (Routing), Copernicus/OSM (Geospatial)
- **Containerization:** Docker & Docker Compose

## 3. Data Models

### 3.1 Users & Auth
- `User`: id, email, hashed_password, role (responder, admin, citizen), region_id

### 3.2 Nodes & Sensors (LoRaWAN)
- `Node`: id, hardware_id, location (Point), battery_level, status, last_seen
- `SensorReading`: id, node_id, water_level, soil_moisture, rainfall, timestamp

### 3.3 Rescue & Alerts
- `RescueRequest`: id, user_id (optional), location (Point), emergency_type, people_needing_help, description, status (pending, active, completed), created_at
- `Alert`: id, severity, hazard_type, message, location_area (Polygon), created_at
- `SafeRoute`: id, start_point, end_point, path (LineString), risk_score

### 3.4 Community Pulse (NLP)
- `CommunityReport`: id, raw_text, location, sentiment_score, validated (bool), timestamp

## 4. API Endpoints (v1)

### Auth
- `POST /api/v1/auth/login`: Authenticate and return JWT token.

### Alerts
- `GET /api/v1/alerts`: List active alerts in the user's vicinity.
- `POST /api/v1/alerts`: (Admin/AI) Create a new alert.

### Rescue Requests
- `GET /api/v1/rescue-requests`: List requests (filtered by status/region).
- `POST /api/v1/rescue-requests`: Create a new rescue request.
- `PATCH /api/v1/rescue-requests/{id}`: Update request status.

### Safe Routes
- `GET /api/v1/safe-routes`: Get recommended routes based on current hazard data.

### Dashboard
- `GET /api/v1/dashboard`: Aggregated stats (active alerts, pending rescues, node status).

## 5. System Architecture
1. **Data Ingestion:** Receives LoRaWAN distress pings and sensor readings via Webhooks/MQTT.
2. **AI Engine (VigilantPath):**
   - **ST-GNN:** Predicts hazard spread across nodes.
   - **Equity-First Logic:** Ranks rescue priorities based on threat severity.
   - **NLP Engine:** Processes Community Pulse reports via DistilBERT.
3. **Notification Service:** Dispatches Twilio Voice/SMS alerts when connectivity is available.
4. **Geospatial Processor:** Calculates safe routes avoiding high-risk zones.

## 6. Implementation Phases

### Phase 1: Foundation
- Project structure setup.
- Database schema and migrations.
- Basic Auth and Rescue Request endpoints.

### Phase 2: Sensor & LoRaWAN Integration
- Ingestion pipeline for sensor data.
- Dashboard stats aggregation.

### Phase 3: AI & Geospatial
- Integration of ST-GNN models (placeholders initially).
- Safe route calculation using PostGIS.
- NLP for Community Pulse reports.

### Phase 4: Scaling & Resilience
- Dockerization.
- Stress testing.
- Federated Learning hooks.
