---

````markdown
# Event Logistics Swarm API Specification

Version: 1.0  
Backend Framework: FastAPI  
Base URL: `/api/v1`

Purpose: Define the API endpoints used by the Event Logistics Swarm platform.

These APIs allow the frontend dashboard, orchestrator, and external systems to interact with the backend services.

---

# 1. Authentication APIs

These endpoints manage user authentication.

---

## POST /auth/login

Authenticate a user.

### Request

```json
{
  "email": "user@example.com",
  "password": "password"
}
````

### Response

```json
{
  "access_token": "jwt_token",
  "user_id": "user_123"
}
```

---

## POST /auth/register

Register a new user.

### Request

```json
{
  "name": "John Doe",
  "email": "john@example.com",
  "password": "securepassword"
}
```

### Response

```json
{
  "message": "User created successfully"
}
```

---

# 2. Event Management APIs

---

## POST /events/create

Create a new event.

### Request

```json
{
  "name": "AI Dev Summit",
  "location": "Main Hall",
  "start_date": "2026-06-12",
  "end_date": "2026-06-12"
}
```

### Response

```json
{
  "event_id": "evt_001",
  "status": "created"
}
```

---

## GET /events

Retrieve all events.

### Response

```json
[
  {
    "event_id": "evt_001",
    "name": "AI Dev Summit",
    "location": "Main Hall"
  }
]
```

---

## GET /events/{event_id}

Retrieve event details.

### Response

```json
{
  "event_id": "evt_001",
  "name": "AI Dev Summit",
  "start_date": "2026-06-12",
  "location": "Main Hall"
}
```

---

## DELETE /events/{event_id}

Delete an event.

### Response

```json
{
  "message": "Event deleted successfully"
}
```

---

# 3. Participant Management APIs

---

## POST /participants/upload

Upload participant CSV file.

### Request

```
multipart/form-data
file: participants.csv
```

CSV format example:

```
Name,Email,Role
Alice,alice@email.com,attendee
Bob,bob@email.com,speaker
```

### Response

```json
{
  "participants_added": 120
}
```

---

## GET /participants/{event_id}

Retrieve participants for an event.

### Response

```json
[
  {
    "name": "Alice",
    "email": "alice@email.com",
    "role": "attendee"
  }
]
```

---

# 4. Session Management APIs

---

## POST /sessions/create

Create a session.

### Request

```json
{
  "event_id": "evt_001",
  "title": "AI Systems",
  "speaker": "Bob",
  "duration": 45
}
```

### Response

```json
{
  "session_id": "sess_001",
  "status": "created"
}
```

---

## GET /sessions/{event_id}

Retrieve sessions for event.

### Response

```json
[
  {
    "session_id": "sess_001",
    "title": "AI Systems",
    "speaker": "Bob",
    "duration": 45
  }
]
```

---

# 5. Schedule APIs

---

## POST /schedule/generate

Trigger the Scheduler Agent.

### Request

```json
{
  "event_id": "evt_001"
}
```

### Response

```json
{
  "status": "schedule_generation_started"
}
```

---

## GET /schedule/{event_id}

Retrieve generated schedule.

### Response

```json
[
  {
    "session": "AI Systems",
    "room": "Hall A",
    "start_time": "10:00",
    "end_time": "10:45"
  }
]
```

---

## POST /schedule/update

Update schedule manually.

### Request

```json
{
  "session_id": "sess_001",
  "start_time": "11:00"
}
```

### Response

```json
{
  "status": "schedule_updated"
}
```

---

# 6. Agent Control APIs

These APIs interact with the AI swarm.

---

## POST /agents/start

Initialize the swarm orchestrator.

### Request

```json
{
  "event_id": "evt_001"
}
```

### Response

```json
{
  "status": "swarm_initialized"
}
```

---

## GET /agents/status

Retrieve agent states.

### Response

```json
[
  {
    "agent": "Scheduler Agent",
    "status": "active"
  },
  {
    "agent": "Email Agent",
    "status": "idle"
  }
]
```

---

## POST /agents/trigger

Trigger specific agent manually.

### Request

```json
{
  "agent": "scheduler",
  "event_id": "evt_001"
}
```

### Response

```json
{
  "status": "agent_triggered"
}
```

---

# 7. Communication APIs

---

## POST /emails/send

Send emails to participants.

### Request

```json
{
  "event_id": "evt_001",
  "template": "schedule_update"
}
```

### Response

```json
{
  "emails_sent": 120
}
```

---

# 8. Social Media APIs

---

## POST /social/generate

Generate promotional posts.

### Request

```json
{
  "event_id": "evt_001"
}
```

### Response

```json
{
  "posts_generated": 5
}
```

---

## GET /social/posts/{event_id}

Retrieve generated posts.

### Response

```json
[
  {
    "platform": "Twitter",
    "content": "Join us at AI Dev Summit!"
  }
]
```

---

# 9. System Logs APIs

---

## GET /logs

Retrieve system activity logs.

### Response

```json
[
  {
    "timestamp": "10:05",
    "agent": "Scheduler Agent",
    "message": "Schedule generated"
  }
]
```

---

# 10. Analytics APIs

---

## GET /analytics/{event_id}

Retrieve event insights.

### Response

```json
{
  "total_participants": 120,
  "emails_sent": 120,
  "sessions": 10
}
```

---

# 11. WebSocket APIs (Optional)

For real-time updates.

---

## WS /ws/swarm

Streams:

• agent activity
• system logs
• swarm graph updates

Example message:

```json
{
  "agent": "Scheduler Agent",
  "status": "processing"
}
```

---

# 12. Error Handling

Standard error response:

```json
{
  "error": "Invalid request",
  "status_code": 400
}
```

---

# 13. API Versioning

Current version:

```
/api/v1
```

Future versions may introduce:

```
/api/v2
```

---