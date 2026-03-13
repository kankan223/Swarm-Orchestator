# Event Logistics Swarm — Extended Technical Specification
### Neurathon26 Grand Finale | Version 2.0

> **Purpose:** Deep engineering reference for implementing the ELS multi-agent system. Covers orchestration internals, agent prompt design, scheduling algorithms, database schema, memory architecture, error handling, and demo preparation. Read alongside the main PRD.

---

## Table of Contents

1. [System Scope & Design Principles](#1-system-scope--design-principles)
2. [Agent Swarm Architecture](#2-agent-swarm-architecture)
3. [Agent Identity Design](#3-agent-identity-design)
4. [Agent Prompt Engineering](#4-agent-prompt-engineering)
5. [Scheduling Algorithm](#5-scheduling-algorithm)
6. [Conflict Detection & Resolution Engine](#6-conflict-detection--resolution-engine)
7. [Complete Database Schema](#7-complete-database-schema)
8. [Task Queue Architecture](#8-task-queue-architecture)
9. [Shared Memory Strategy](#9-shared-memory-strategy)
10. [LangGraph Orchestration Design](#10-langgraph-orchestration-design)
11. [Activity Logging & Audit Trail](#11-activity-logging--audit-trail)
12. [Error Handling & Validation](#12-error-handling--validation)
13. [Security Considerations](#13-security-considerations)
14. [Monitoring & Observability](#14-monitoring--observability)
15. [Performance Considerations](#15-performance-considerations)
16. [Extensibility Design](#16-extensibility-design)
17. [Demo Data & Preparation](#17-demo-data--preparation)
18. [API Contract Reference](#18-api-contract-reference)
19. [Development Guidelines](#19-development-guidelines)
20. [Build Priority & Time Allocation](#20-build-priority--time-allocation)

---

## 1. System Scope & Design Principles

### What ELS Is

The Event Logistics Swarm is an **autonomous multi-agent AI system** that replaces manual event operations with a swarm of specialized, collaborating agents. Each agent owns a distinct domain of responsibility and communicates with peers through a shared state layer orchestrated by LangGraph.

### Core Design Principles

| Principle | Implementation |
|---|---|
| **Centralized State** | All agents read/write to a single shared `EventSwarmState` object |
| **Decentralized Execution** | Each agent runs independently, triggered by conditions in the graph |
| **Observable Operations** | Every agent action emits a structured log event captured in real time |
| **Human Override** | Critical actions pause at approval nodes before execution |
| **Fail-Safe** | Failed agent tasks retry up to 3x before escalating to dashboard |
| **Modular Expansion** | New agents are added as graph nodes without modifying existing agents |

### High-Level System Flow

```
Organizer Dashboard
        │
        ▼ (REST / WebSocket)
  FastAPI Backend
        │
        ▼
  LangGraph Orchestrator  ◄──── Shared EventSwarmState
        │
   ┌────┼─────────────┬──────────────┐
   ▼    ▼             ▼              ▼
Scheduler  Email    Social Media   Innovation
Agent      Agent    Agent          Agents (5x)
   │         ▲          │
   │  triggers│          ▼
   └──────────┘     Marketing Queue
   (on conflict)
        │
        ▼
  PostgreSQL + Redis + ChromaDB
        │
        ▼
  External Services (Email API, LLM)
```

---

## 2. Agent Swarm Architecture

### Component Responsibilities

#### Organizer Dashboard (Next.js)
- Event creation and configuration input
- Participant CSV upload and preview
- Agent swarm trigger and monitoring
- Approval queue for human-in-the-loop decisions
- Real-time log streaming via WebSocket

#### Orchestrator (LangGraph + FastAPI)
- Defines the agent execution graph
- Routes tasks between agents based on state conditions
- Manages shared state updates atomically
- Handles approval interrupt nodes
- Emits log events to dashboard

#### Agent Layer
Each agent is a standalone Python class or LangGraph node that:
- Accepts the current `EventSwarmState` as input
- Performs its domain operation (LLM call, DB query, email send)
- Returns an updated state diff
- Emits a structured log entry

#### Memory & Persistence Layer
- **PostgreSQL** — structured event, participant, schedule, and log data
- **Redis** — task queue, agent status flags, short-term state cache
- **ChromaDB** — optional vector store for semantic retrieval (FAQs, bios)

#### External Integrations
- **Anthropic Claude API** — LLM backbone for all content generation tasks
- **Resend / SendGrid** — transactional email delivery
- **CSV Parser** — participant and session data ingestion

---

## 3. Agent Identity Design

Every agent in the swarm follows a standardized identity schema. This ensures consistent orchestration and makes adding new agents predictable.

### Agent Identity Schema

```python
@dataclass
class AgentIdentity:
    name: str                        # Human-readable agent name
    agent_id: str                    # Unique snake_case identifier
    purpose: str                     # One-line description of domain
    tools: List[str]                 # Tools/functions this agent can call
    memory_access: List[str]         # DB tables / state keys it reads/writes
    trigger_conditions: List[str]    # State conditions that activate this agent
    outputs: List[str]               # What this agent produces
    requires_approval: bool          # Whether outputs need human sign-off
```

### Defined Agents

```python
SCHEDULER_AGENT = AgentIdentity(
    name="Dynamic Scheduler & Conflict Resolver",
    agent_id="scheduler_agent",
    purpose="Generate a conflict-free event schedule and resolve timeline clashes",
    tools=["schedule_builder", "conflict_checker", "slot_finder", "db_writer"],
    memory_access=["sessions", "schedule", "participants"],
    trigger_conditions=["event_created", "session_added", "constraint_changed", "speaker_cancelled"],
    outputs=["schedule", "conflict_report"],
    requires_approval=False
)

EMAIL_AGENT = AgentIdentity(
    name="Communications & Targeted Mailing Agent",
    agent_id="email_agent",
    purpose="Send personalized bulk emails to segmented participant groups",
    tools=["csv_parser", "email_personalizer", "email_sender", "delivery_logger"],
    memory_access=["participants", "email_campaigns", "email_logs"],
    trigger_conditions=["participants_uploaded", "schedule_updated", "organizer_triggered"],
    outputs=["sent_emails", "delivery_logs"],
    requires_approval=True
)

SOCIAL_AGENT = AgentIdentity(
    name="Content Strategist & Social Media Agent",
    agent_id="social_agent",
    purpose="Generate promotional content and an optimized social media campaign",
    tools=["content_generator", "schedule_analyzer", "post_scheduler"],
    memory_access=["event", "schedule", "social_posts"],
    trigger_conditions=["event_created", "schedule_finalized", "organizer_triggered"],
    outputs=["social_posts", "campaign_calendar"],
    requires_approval=True
)

VOLUNTEER_AGENT = AgentIdentity(
    name="Volunteer Coordination Agent",
    agent_id="volunteer_agent",
    purpose="Assign volunteers to event roles based on availability and skills",
    tools=["volunteer_matcher", "task_assigner", "confirmation_emailer"],
    memory_access=["participants", "schedule", "volunteer_assignments"],
    trigger_conditions=["schedule_finalized", "volunteer_list_uploaded"],
    outputs=["volunteer_schedule", "assignment_confirmations"],
    requires_approval=False
)

RISK_AGENT = AgentIdentity(
    name="Risk Detection Agent",
    agent_id="risk_agent",
    purpose="Proactively identify operational risks before they escalate",
    tools=["coverage_analyzer", "confirmation_tracker", "risk_scorer"],
    memory_access=["schedule", "participants", "volunteer_assignments"],
    trigger_conditions=["schedule_finalized", "periodic_check"],
    outputs=["risk_flags", "dashboard_alerts"],
    requires_approval=False
)
```

---

## 4. Agent Prompt Engineering

All agents use structured, role-scoped prompts with explicit input/output contracts. This ensures deterministic, parseable LLM outputs.

---

### 4.1 Scheduler Agent System Prompt

```
You are an expert event scheduling assistant for large-scale technical conferences.

Your task is to produce a complete, conflict-free event schedule.

## INPUTS PROVIDED
- sessions: list of sessions with title, speaker, and duration in minutes
- rooms: list of available rooms with capacity
- time_slots: available time windows for the event day(s)
- constraints: hard rules provided by the organizer (e.g., "Keynote must be first")

## SCHEDULING RULES (apply strictly)
1. No speaker may be assigned to two concurrent sessions.
2. Keynote and plenary sessions must be placed in the largest available room.
3. Sessions with the same speaker must have at least 30 minutes between them.
4. Do not schedule sessions during break windows.
5. Room capacity must not be exceeded by expected attendance.
6. Prioritize session order: keynote → workshops → talks → networking.

## OUTPUT FORMAT
Respond ONLY with a valid JSON array. No explanation, no markdown.

[
  {
    "session_id": "<id>",
    "session_name": "<name>",
    "speaker": "<speaker_name>",
    "room": "<room_name>",
    "start_time": "YYYY-MM-DDTHH:MM:SS",
    "end_time": "YYYY-MM-DDTHH:MM:SS",
    "track": "<track_name>"
  }
]
```

---

### 4.2 Conflict Resolver Sub-Prompt

```
A scheduling conflict has been detected in the current event schedule.

## CONFLICT DETAILS
{{conflict_description}}

## CURRENT SCHEDULE
{{current_schedule_json}}

## AVAILABLE ALTERNATIVES
{{available_slots_json}}

## YOUR TASK
1. Identify which sessions are affected by this conflict.
2. Find the best alternative time slot or room assignment.
3. Minimize disruption — change the fewest sessions possible.
4. Return the revised affected sessions only.

Output ONLY the updated session objects as a JSON array.
```

---

### 4.3 Email Agent System Prompt

```
You are a professional event communications assistant.

Your task is to write a personalized email for an event participant.

## PARTICIPANT DETAILS
Name: {{participant_name}}
Role: {{participant_role}}
Registered Sessions: {{sessions_list}}

## EVENT DETAILS
Event Name: {{event_name}}
Date: {{event_date}}
Venue: {{venue_name}}
Organizer Contact: {{organizer_email}}

## BASE TEMPLATE PROVIDED BY ORGANIZER
{{base_template}}

## INSTRUCTIONS
- Address the participant by their first name.
- If the participant is a speaker, include a reminder of their session title, room, and time.
- If the participant is a volunteer, include their assigned task and check-in time.
- If the participant is an attendee, include schedule highlights relevant to their registered sessions.
- Keep the tone professional, warm, and concise.
- Do not invent details not provided in the inputs.

## OUTPUT FORMAT
Respond ONLY with JSON. No markdown, no explanation.

{
  "subject": "<email subject line>",
  "body": "<full email body as plain text with line breaks as \\n>"
}
```

---

### 4.4 Social Media Agent System Prompt

```
You are a tech event marketing specialist.

Your task is to generate a complete social media campaign for a technical event.

## EVENT DETAILS
{{event_details_json}}

## KEY SPEAKERS
{{speakers_list}}

## SCHEDULE HIGHLIGHTS
{{top_sessions_list}}

## TARGET AUDIENCE
Tech professionals, students, developers, and AI enthusiasts.

## DELIVERABLES
Generate exactly these 5 post types:

1. ANNOUNCEMENT — introduce the event, generate hype
2. SPEAKER_SPOTLIGHT — highlight the most prominent speaker
3. SCHEDULE_REVEAL — tease the event agenda
4. REMINDER — post 24 hours before the event
5. COUNTDOWN — post 1 hour before the event

For each post, determine the optimal platform (Twitter/X, LinkedIn, or Instagram).
Suggest a scheduled posting time relative to the event date.

## TONE
Energetic, informative, professional. Use relevant hashtags. No emojis in LinkedIn posts.

## OUTPUT FORMAT
Respond ONLY with a valid JSON array.

[
  {
    "post_type": "ANNOUNCEMENT",
    "platform": "LinkedIn",
    "content": "<post text>",
    "hashtags": ["#TechEvent", "#AI"],
    "suggested_post_time": "YYYY-MM-DDTHH:MM:SS",
    "character_count": <integer>
  }
]
```

---

### 4.5 Risk Detection Agent System Prompt

```
You are an event operations risk analyst.

Review the current event state and identify operational risks.

## EVENT STATE
{{event_state_json}}

## RISK CATEGORIES TO EVALUATE
1. SCHEDULE — Are any time slots dangerously over-packed?
2. SPEAKER — Are any confirmed speakers missing session assignments?
3. VOLUNTEER — Is volunteer coverage sufficient for all roles?
4. COMMUNICATION — Have all participants received required emails?
5. CAPACITY — Are any sessions assigned to undersized rooms?

## OUTPUT FORMAT
Respond ONLY with a JSON array of risk flags.

[
  {
    "risk_id": "<uuid>",
    "category": "<SCHEDULE|SPEAKER|VOLUNTEER|COMMUNICATION|CAPACITY>",
    "severity": "<HIGH|MEDIUM|LOW>",
    "description": "<plain English description of the risk>",
    "recommended_action": "<suggested mitigation step>"
  }
]

Return an empty array [] if no risks are detected.
```

---

## 5. Scheduling Algorithm

### Algorithm Design: Greedy Priority Scheduling

For hackathon scope, the scheduler uses a **greedy heuristic** rather than full constraint programming (no OR-Tools dependency required). This is fast, demonstrable, and extensible.

### Pseudocode

```python
def generate_schedule(sessions, rooms, time_slots, constraints):

    # Step 1: Sort sessions by priority tier
    priority_order = ["keynote", "workshop", "talk", "panel", "networking"]
    sessions_sorted = sort_by_priority(sessions, priority_order)

    schedule = []
    allocated_slots = {}     # room -> [occupied intervals]
    speaker_slots = {}        # speaker_id -> [occupied intervals]

    for session in sessions_sorted:

        # Step 2: Find valid room (capacity + availability)
        candidate_rooms = filter_rooms_by_capacity(rooms, session.expected_attendance)

        # Step 3: Find earliest valid time slot
        for slot in time_slots:
            for room in candidate_rooms:

                # Check room availability
                if is_room_free(allocated_slots, room, slot, session.duration):

                    # Check speaker availability
                    if is_speaker_free(speaker_slots, session.speaker_id, slot, session.duration):

                        # Assign
                        schedule.append(ScheduleEntry(
                            session=session,
                            room=room,
                            start=slot.start,
                            end=slot.start + timedelta(minutes=session.duration)
                        ))

                        mark_room_occupied(allocated_slots, room, slot, session.duration)
                        mark_speaker_occupied(speaker_slots, session.speaker_id, slot, session.duration)
                        break

            else:
                continue
            break

        else:
            # No valid slot found — flag as unscheduled conflict
            flag_unresolvable(session)

    return schedule
```

### Priority Tier Mapping

| Tier | Session Types | Scheduling Priority |
|---|---|---|
| 1 | Keynote, Opening Ceremony | First — largest room, prime time |
| 2 | Workshops | Second — multi-hour blocks |
| 3 | Technical Talks | Third — parallel tracks |
| 4 | Panel Discussions | Fourth — mid-day slots |
| 5 | Networking, Breaks | Last — fixed anchor points |

---

## 6. Conflict Detection & Resolution Engine

### Conflict Types

| Conflict Type | Detection Condition | Resolution Strategy |
|---|---|---|
| Speaker Double-Booking | `sessionA.speaker == sessionB.speaker AND time_overlap(A, B)` | Move lower-priority session to next free slot |
| Room Over-Capacity | `session.expected_attendance > room.capacity` | Reassign to next larger available room |
| Room Double-Booking | `sessionA.room == sessionB.room AND time_overlap(A, B)` | Move one session to equivalent free room |
| Back-to-Back Speaker | `gap between speaker sessions < 30 min` | Insert buffer by shifting second session |
| Unscheduled Session | `session has no schedule entry` | Assign to first available valid slot |

### Conflict Resolution Logic

```python
def resolve_conflict(conflict, schedule, rooms, time_slots):

    if conflict.type == "SPEAKER_DOUBLE_BOOKING":
        # Keep higher priority session, reschedule the other
        session_to_move = get_lower_priority(conflict.sessions)
        new_slot = find_next_free_slot(
            speaker_id=session_to_move.speaker_id,
            duration=session_to_move.duration,
            after=conflict.time,
            schedule=schedule
        )
        update_schedule(session_to_move, new_slot)
        notify_email_agent(session_to_move, "schedule_change")

    elif conflict.type == "ROOM_CAPACITY":
        larger_rooms = filter_rooms(rooms, min_capacity=conflict.session.expected_attendance)
        free_room = find_free_room(larger_rooms, conflict.slot, schedule)
        update_session_room(conflict.session, free_room)

    elif conflict.type == "ROOM_DOUBLE_BOOKING":
        session_to_move = get_lower_priority(conflict.sessions)
        equivalent_rooms = filter_rooms_by_type(rooms, conflict.room.type)
        free_room = find_free_room(equivalent_rooms, conflict.slot, schedule)
        update_session_room(session_to_move, free_room)

    log_resolution(conflict, resolution_applied=True)
```

### Triggering Email Agent on Resolution

```python
def notify_email_agent(session, reason):
    # Write to shared state — Email Agent reads this on its next tick
    swarm_state["pending_notifications"].append({
        "type": "SCHEDULE_CHANGE",
        "session_id": session.id,
        "reason": reason,
        "affected_participants": get_session_registrants(session.id)
    })
```

---

## 7. Complete Database Schema

### PostgreSQL DDL

```sql
-- Events
CREATE TABLE events (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name        VARCHAR(255) NOT NULL,
    description TEXT,
    start_date  TIMESTAMPTZ NOT NULL,
    end_date    TIMESTAMPTZ NOT NULL,
    venue       VARCHAR(255),
    status      VARCHAR(20) DEFAULT 'draft' CHECK (status IN ('draft','active','completed')),
    created_at  TIMESTAMPTZ DEFAULT NOW()
);

-- Rooms
CREATE TABLE rooms (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    event_id    UUID REFERENCES events(id) ON DELETE CASCADE,
    name        VARCHAR(100) NOT NULL,
    capacity    INTEGER NOT NULL,
    floor       VARCHAR(50),
    equipment   TEXT[]
);

-- Participants
CREATE TABLE participants (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    event_id    UUID REFERENCES events(id) ON DELETE CASCADE,
    name        VARCHAR(255) NOT NULL,
    email       VARCHAR(255) NOT NULL,
    role        VARCHAR(20) CHECK (role IN ('attendee','speaker','volunteer','organizer')),
    confirmed   BOOLEAN DEFAULT FALSE,
    created_at  TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE (event_id, email)
);

-- Sessions
CREATE TABLE sessions (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    event_id            UUID REFERENCES events(id) ON DELETE CASCADE,
    title               VARCHAR(255) NOT NULL,
    speaker_id          UUID REFERENCES participants(id),
    duration_minutes    INTEGER NOT NULL,
    track               VARCHAR(100),
    session_type        VARCHAR(20) CHECK (session_type IN ('keynote','workshop','talk','panel','networking')),
    expected_attendance INTEGER DEFAULT 0
);

-- Schedule
CREATE TABLE schedule (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id  UUID REFERENCES sessions(id) ON DELETE CASCADE,
    room_id     UUID REFERENCES rooms(id),
    start_time  TIMESTAMPTZ NOT NULL,
    end_time    TIMESTAMPTZ NOT NULL,
    version     INTEGER DEFAULT 1,
    created_at  TIMESTAMPTZ DEFAULT NOW()
);

-- Email Campaigns
CREATE TABLE email_campaigns (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    event_id    UUID REFERENCES events(id) ON DELETE CASCADE,
    name        VARCHAR(255),
    template    TEXT NOT NULL,
    status      VARCHAR(20) DEFAULT 'draft' CHECK (status IN ('draft','approved','sending','sent')),
    created_at  TIMESTAMPTZ DEFAULT NOW()
);

-- Email Logs
CREATE TABLE email_logs (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    campaign_id     UUID REFERENCES email_campaigns(id),
    recipient_id    UUID REFERENCES participants(id),
    subject         VARCHAR(255),
    sent_at         TIMESTAMPTZ,
    status          VARCHAR(20) CHECK (status IN ('queued','sent','failed','bounced')),
    error_message   TEXT
);

-- Social Media Posts
CREATE TABLE social_posts (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    event_id        UUID REFERENCES events(id) ON DELETE CASCADE,
    post_type       VARCHAR(50),
    platform        VARCHAR(30) CHECK (platform IN ('Twitter','LinkedIn','Instagram')),
    content         TEXT NOT NULL,
    hashtags        TEXT[],
    scheduled_time  TIMESTAMPTZ,
    status          VARCHAR(20) DEFAULT 'draft' CHECK (status IN ('draft','approved','published')),
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

-- Agent Tasks
CREATE TABLE agent_tasks (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    agent_id        VARCHAR(50) NOT NULL,
    action          VARCHAR(255) NOT NULL,
    payload         JSONB,
    status          VARCHAR(20) DEFAULT 'pending' CHECK (status IN ('pending','running','completed','failed')),
    retries         INTEGER DEFAULT 0,
    error_message   TEXT,
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    completed_at    TIMESTAMPTZ
);

-- Conflict Log
CREATE TABLE conflict_log (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    event_id        UUID REFERENCES events(id),
    conflict_type   VARCHAR(50),
    description     TEXT,
    resolution      TEXT,
    resolved        BOOLEAN DEFAULT FALSE,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

-- Approval Queue
CREATE TABLE approval_queue (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    agent_id        VARCHAR(50),
    action_type     VARCHAR(50),
    payload         JSONB,
    status          VARCHAR(20) DEFAULT 'pending' CHECK (status IN ('pending','approved','rejected')),
    reviewed_at     TIMESTAMPTZ,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);
```

---

## 8. Task Queue Architecture

### Why a Task Queue?

Agents run asynchronously. A task queue decouples agent triggering from execution, prevents race conditions on shared state, and provides retry logic.

### Implementation: Redis + Celery (or LangGraph Nodes)

```python
# Task object structure
class AgentTask(BaseModel):
    task_id:    str       # UUID
    agent_id:   str       # e.g. "scheduler_agent"
    action:     str       # e.g. "generate_schedule"
    payload:    dict      # Input data for this task
    priority:   int       # 1 (high) to 5 (low)
    status:     str       # pending | running | completed | failed
    retries:    int       # Current retry count
    max_retries: int = 3
    created_at: datetime
```

### Task State Machine

```
[pending]
    │
    ▼ (worker picks up)
[running]
    │
    ├──► [completed]  → emit log event, update shared state
    │
    └──► [failed]     → retry if retries < max_retries
                           │
                           └──► [failed permanently] → surface alert on dashboard
```

### Priority Queue Rules

| Priority | Trigger | Examples |
|---|---|---|
| 1 — Critical | User-initiated or conflict detected | Schedule rebuild, urgent re-notification |
| 2 — High | Orchestrator-triggered handoffs | Email send after approval |
| 3 — Normal | Scheduled operations | Social media post generation |
| 4 — Background | Periodic checks | Risk detection, analytics update |
| 5 — Deferred | Non-urgent enrichment | Venue optimization, bio indexing |

---

## 9. Shared Memory Strategy

### Two-Layer Memory Model

```
┌──────────────────────────────────────┐
│         LAYER 1: Structured Memory   │
│         PostgreSQL                   │
│                                      │
│  events | participants | schedule    │
│  sessions | email_logs | tasks       │
│                                      │
│  READ: all agents                    │
│  WRITE: agent-specific tables only   │
└──────────────────────────────────────┘

┌──────────────────────────────────────┐
│         LAYER 2: Working State       │
│         Redis (in-memory)            │
│                                      │
│  swarm_state:{event_id}              │
│  agent_status:{agent_id}             │
│  pending_approvals:{event_id}        │
│  risk_flags:{event_id}               │
│                                      │
│  TTL: 24 hours per event session     │
└──────────────────────────────────────┘

┌──────────────────────────────────────┐
│         LAYER 3: Vector Memory       │
│         ChromaDB (optional)          │
│                                      │
│  event_docs | speaker_bios | FAQs    │
│                                      │
│  READ: Real-Time Assistant Agent     │
│  WRITE: on document upload           │
└──────────────────────────────────────┘
```

### Shared EventSwarmState (LangGraph)

```python
class EventSwarmState(TypedDict):
    # Core data
    event_id:               str
    event:                  dict                   # Event metadata
    participants:           List[dict]             # All participants
    sessions:               List[dict]             # All sessions
    rooms:                  List[dict]             # All rooms

    # Agent outputs
    schedule:               List[dict]             # Current schedule
    social_posts:           List[dict]             # Generated posts
    email_queue:            List[dict]             # Emails pending send

    # System state
    pending_approvals:      List[dict]             # Awaiting organizer sign-off
    pending_notifications:  List[dict]             # Schedule changes to notify
    conflict_log:           List[dict]             # Detected + resolved conflicts
    risk_flags:             List[dict]             # Active risk alerts

    # Observability
    agent_logs:             List[dict]             # Chronological action log
    agent_status:           Dict[str, str]         # agent_id -> status
```

---

## 10. LangGraph Orchestration Design

### Graph Definition

```python
from langgraph.graph import StateGraph, END

def build_swarm_graph():
    graph = StateGraph(EventSwarmState)

    # Register agent nodes
    graph.add_node("scheduler_agent",  scheduler_agent_node)
    graph.add_node("email_agent",      email_agent_node)
    graph.add_node("social_agent",     social_agent_node)
    graph.add_node("volunteer_agent",  volunteer_agent_node)
    graph.add_node("risk_agent",       risk_agent_node)
    graph.add_node("approval_gate",    approval_gate_node)

    # Entry point
    graph.set_entry_point("scheduler_agent")

    # Edges — sequential and conditional
    graph.add_edge("scheduler_agent", "social_agent")
    graph.add_edge("scheduler_agent", "volunteer_agent")
    graph.add_edge("social_agent",    "approval_gate")
    graph.add_edge("volunteer_agent", "email_agent")

    # Conditional: only trigger email agent if notifications are pending
    graph.add_conditional_edges(
        "scheduler_agent",
        lambda state: "email_agent" if state["pending_notifications"] else "risk_agent",
        {"email_agent": "email_agent", "risk_agent": "risk_agent"}
    )

    graph.add_edge("email_agent",     "risk_agent")
    graph.add_edge("risk_agent",      END)

    return graph.compile(checkpointer=MemorySaver(), interrupt_before=["approval_gate"])
```

### Approval Gate Node

```python
def approval_gate_node(state: EventSwarmState) -> EventSwarmState:
    """
    Pauses execution and surfaces pending items to the dashboard.
    The graph is interrupted here — resumption requires organizer action via API.
    """
    pending = state.get("pending_approvals", [])
    if not pending:
        return state  # Nothing to approve, pass through

    # Mark agent as waiting
    state["agent_status"]["approval_gate"] = "waiting_for_approval"
    state["agent_logs"].append({
        "timestamp": now_iso(),
        "agent": "approval_gate",
        "action": f"Paused. {len(pending)} items awaiting organizer approval.",
        "status": "waiting"
    })

    return state  # Graph pauses here via interrupt_before
```

---

## 11. Activity Logging & Audit Trail

### Log Entry Schema

```python
class AgentLogEntry(BaseModel):
    log_id:     str       # UUID
    timestamp:  str       # ISO 8601
    agent_id:   str       # Which agent
    action:     str       # What it did
    status:     str       # success | warning | error
    details:    dict      # Optional metadata
    duration_ms: int      # Execution time
```

### Example Log Output

```
[2026-03-10T10:14:32Z] scheduler_agent   | STARTED   | Generating schedule for TechSummit 2026
[2026-03-10T10:14:38Z] scheduler_agent   | SUCCESS   | Schedule generated: 8 sessions across 3 rooms (6.2s)
[2026-03-10T10:14:39Z] social_agent      | STARTED   | Generating social media campaign
[2026-03-10T10:14:45Z] social_agent      | SUCCESS   | 5 posts generated, queued for approval (5.8s)
[2026-03-10T10:14:46Z] approval_gate     | WAITING   | 2 items pending organizer approval
[2026-03-10T10:17:03Z] approval_gate     | RESUMED   | Organizer approved: email_campaign_001, social_post_batch_001
[2026-03-10T10:17:04Z] email_agent       | STARTED   | Sending 50 personalized invitations
[2026-03-10T10:17:29Z] email_agent       | SUCCESS   | 50 sent, 0 failed (25.1s)
[2026-03-10T10:17:30Z] risk_agent        | STARTED   | Running risk scan
[2026-03-10T10:17:32Z] risk_agent        | WARNING   | Low volunteer coverage: Registration Desk (2.1s)
[2026-03-10T10:18:00Z] scheduler_agent   | CONFLICT  | Speaker double-booking detected: Bob Chen at 14:00
[2026-03-10T10:18:01Z] scheduler_agent   | RESOLVED  | Session moved to Room B at 15:30
[2026-03-10T10:18:02Z] email_agent       | TRIGGERED | Schedule change notification queued for 12 participants
```

---

## 12. Error Handling & Validation

### CSV Upload Validation

```python
def validate_participant_csv(df: pd.DataFrame) -> ValidationResult:
    errors = []

    required_columns = ["Name", "Email", "Role"]
    for col in required_columns:
        if col not in df.columns:
            errors.append(f"Missing required column: {col}")

    valid_roles = {"attendee", "speaker", "volunteer", "organizer"}
    invalid_roles = df[~df["Role"].str.lower().isin(valid_roles)]
    if not invalid_roles.empty:
        errors.append(f"{len(invalid_roles)} rows have invalid role values")

    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    invalid_emails = df[~df["Email"].str.match(email_pattern)]
    if not invalid_emails.empty:
        errors.append(f"{len(invalid_emails)} rows have invalid email addresses")

    duplicates = df[df.duplicated(subset=["Email"], keep=False)]
    if not duplicates.empty:
        errors.append(f"{len(duplicates)} duplicate emails detected")

    return ValidationResult(
        valid=len(errors) == 0,
        row_count=len(df),
        error_count=len(errors),
        errors=errors
    )
```

### Agent Error Handling Strategy

| Error Type | Detection | Response |
|---|---|---|
| LLM API Timeout | `requests.Timeout` | Retry up to 3x with exponential backoff |
| LLM Invalid JSON Output | `json.JSONDecodeError` | Re-prompt with stricter instructions, log warning |
| Email Send Failure | API 4xx/5xx | Mark as failed in `email_logs`, surface to dashboard |
| Scheduling Dead-End | No valid slot found | Flag session as `unscheduled`, raise dashboard alert |
| DB Write Failure | `SQLAlchemy` exception | Rollback transaction, retry once, then alert |
| CSV Parse Error | Column mismatch | Return validation error report to organizer |

### Retry Pattern

```python
import time

def with_retry(fn, max_retries=3, backoff_base=2):
    for attempt in range(max_retries):
        try:
            return fn()
        except Exception as e:
            if attempt == max_retries - 1:
                raise
            wait = backoff_base ** attempt
            log_warning(f"Retry {attempt + 1}/{max_retries} after {wait}s — {str(e)}")
            time.sleep(wait)
```

---

## 13. Security Considerations

| Concern | Mitigation |
|---|---|
| API Key Exposure | All API keys stored in environment variables, never hardcoded or logged |
| CSV Injection | Strip leading `=`, `+`, `-`, `@` characters from all CSV cell values |
| Email Header Injection | Sanitize `To`, `Subject`, and `From` fields before API call |
| Bulk Email Abuse | Rate limit email sends to 50/minute; sandbox mode enabled for demo |
| LLM Prompt Injection | User-supplied content passed as data, never injected directly into system prompt role |
| Unauthorized Approvals | Approval endpoints require session token; all approval actions logged with timestamp |

---

## 14. Monitoring & Observability

### Dashboard Status Panel

```
┌─────────────────────────────────────────────────────────────┐
│  ELS SWARM STATUS — TechSummit 2026          ●  RUNNING     │
├────────────────────┬──────────────┬──────────┬──────────────┤
│  Agent             │  Status      │  Tasks   │  Last Action │
├────────────────────┼──────────────┼──────────┼──────────────┤
│  Scheduler         │  ✅ Complete │  3/3     │  2m ago      │
│  Email Agent       │  ✅ Complete │  50/50   │  1m ago      │
│  Social Agent      │  ⏳ Waiting  │  5/5     │  Approval    │
│  Volunteer Agent   │  🔄 Running  │  2/8     │  Now         │
│  Risk Agent        │  ⚠️ Alert   │  1/1     │  30s ago     │
│  Analytics Agent   │  💤 Idle     │  0/0     │  —           │
└────────────────────┴──────────────┴──────────┴──────────────┘

  PENDING APPROVALS: 2     RISK FLAGS: 1 HIGH     CONFLICTS RESOLVED: 1
```

### WebSocket Real-Time Feed

```python
# Backend — FastAPI WebSocket endpoint
@app.websocket("/ws/swarm/{event_id}")
async def swarm_feed(websocket: WebSocket, event_id: str):
    await websocket.accept()
    while True:
        logs = fetch_latest_logs(event_id, since=last_sent)
        if logs:
            await websocket.send_json({"logs": logs})
        await asyncio.sleep(1)
```

---

## 15. Performance Considerations

| Bottleneck | Scenario | Mitigation |
|---|---|---|
| Large CSV uploads | 500+ participant files | Stream parse with `pandas` chunking; async processing |
| Bulk email sending | 500+ recipients | Batch into groups of 50; send asynchronously via Celery |
| LLM latency | Multiple agents calling Claude | Parallelize independent agent calls; cache demo outputs |
| Schedule computation | 50+ sessions | Greedy heuristic completes in < 2s; no NP-hard solver needed |
| Dashboard real-time updates | Frequent log events | Debounce WebSocket pushes to 1s intervals |
| DB concurrent writes | Multiple agents writing simultaneously | Use DB transactions with row-level locking on schedule table |

---

## 16. Extensibility Design

New agents are added by implementing a standard node interface and registering them in the LangGraph graph. No existing agent code is modified.

### Agent Node Interface

```python
def new_agent_node(state: EventSwarmState) -> EventSwarmState:
    """
    Every agent follows this contract:
    - Input:  current EventSwarmState
    - Output: updated EventSwarmState (only modify your domain's keys)
    - Side effects: external API calls, DB writes, email sends
    """
    # 1. Read relevant state
    # 2. Perform domain operation
    # 3. Write outputs back to state
    # 4. Append log entry
    return updated_state
```

### Planned Expansion Agents

| Agent | Domain | Trigger |
|---|---|---|
| Sponsorship Manager | Sponsor communication & logo placement | Event created |
| Budget Planner | Cost estimation and tracking | Sessions finalized |
| Ticketing Integration | Sync with Eventbrite / Unstop | Participant upload |
| Catering Coordinator | Headcount-based catering orders | Schedule finalized |
| Post-Event Surveyor | Sends feedback forms after event | Event end date reached |
| Live Q&A Moderator | Real-time query routing during event | Event active |

### Future SaaS Expansion

```
ELS Core (Hackathon Prototype)
        │
        ▼
ELS Platform (SaaS)
  ├── Multi-tenant event management
  ├── Integrations: Zoom, Slack, Discord, Eventbrite
  ├── Custom agent marketplace
  ├── White-label organizer portals
  └── Post-event analytics dashboards
```

---

## 17. Demo Data & Preparation

### Sample CSV Files

**participants.csv**
```csv
Name,Email,Role,Track_Preference
Alice Sharma,alice@techsummit.in,attendee,AI/ML
Bob Chen,bob@techsummit.in,speaker,AI/ML
Carol Mendes,carol@techsummit.in,speaker,Web Dev
David Park,david@techsummit.in,volunteer,Registration
Eva Torres,eva@techsummit.in,attendee,Cloud
Frank Liu,frank@techsummit.in,attendee,AI/ML
```

**sessions.csv**
```csv
Session_Title,Speaker,Duration_Minutes,Type,Expected_Attendance
Opening Keynote: AI in 2026,Bob Chen,60,keynote,300
Building Scalable Web Apps,Carol Mendes,45,workshop,80
LLM Agents in Production,Bob Chen,45,talk,150
Cloud Cost Optimization,Eva Torres,30,talk,60
Networking Lunch,,60,networking,300
```

**rooms.csv**
```csv
Room_Name,Capacity,Floor,Equipment
Main Auditorium,350,Ground,projector|mic|livestream
Workshop Room A,100,1st,projector|whiteboard
Workshop Room B,60,1st,projector|whiteboard
Seminar Hall,200,Ground,projector|mic
```

### Demo Scenario Script

```
STEP 1 — Setup (30 seconds)
  → Create event: "TechSummit 2026", March 15, 2026, IIT Convention Centre
  → Upload participants.csv (6 records), sessions.csv (5 sessions), rooms.csv (4 rooms)

STEP 2 — Schedule Generation (45 seconds)
  → Click "Run Swarm"
  → Scheduler Agent generates schedule
  → Dashboard shows Gantt chart: 5 sessions across 3 rooms

STEP 3 — Marketing (30 seconds)
  → Social Media Agent generates 5 posts (LinkedIn, Twitter, Instagram)
  → Organizer views campaign calendar
  → Approves posts → status changes to "approved"

STEP 4 — Communication (45 seconds)
  → Email Agent personalizes 6 invitations (speakers get session time, volunteers get task)
  → Organizer approves → emails sent (sandbox)
  → Delivery log shows 6/6 sent

STEP 5 — Conflict Introduction (30 seconds)
  → Organizer clicks "Cancel Speaker: Bob Chen" on Opening Keynote
  → Scheduler Agent detects conflict: Bob Chen double-booked at 10:00

STEP 6 — Autonomous Resolution (45 seconds)
  → Scheduler moves "LLM Agents in Production" to 15:30 in Seminar Hall
  → Email Agent automatically sends 3 update notifications to affected attendees
  → Conflict resolution log entry visible on dashboard

STEP 7 — Risk Detection (20 seconds)
  → Risk Agent flags: "Only 1 volunteer assigned to Registration Desk — recommend minimum 3"
  → Dashboard shows HIGH severity alert with recommended action

STEP 8 — Wrap-Up (15 seconds)
  → Show full activity log: 22 events, 3 agents, 1 conflict resolved
  → Highlight: zero manual interventions required after initial setup
```

---

## 18. API Contract Reference

### Core Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/events` | Create new event |
| `GET` | `/api/events/{id}` | Get event details |
| `POST` | `/api/events/{id}/participants/upload` | Upload participant CSV |
| `POST` | `/api/events/{id}/swarm/run` | Trigger full swarm execution |
| `GET` | `/api/events/{id}/schedule` | Get generated schedule |
| `GET` | `/api/events/{id}/social-posts` | Get generated social posts |
| `GET` | `/api/events/{id}/approvals` | Get pending approvals |
| `POST` | `/api/approvals/{id}/approve` | Approve an action |
| `POST` | `/api/approvals/{id}/reject` | Reject an action |
| `GET` | `/api/events/{id}/logs` | Get activity log |
| `GET` | `/api/events/{id}/risks` | Get risk flags |
| `WS` | `/ws/swarm/{event_id}` | Real-time log stream |

### Sample Request — Create Event

```json
POST /api/events
{
  "name": "TechSummit 2026",
  "description": "Annual AI and cloud technology summit",
  "start_date": "2026-03-15T09:00:00Z",
  "end_date": "2026-03-15T18:00:00Z",
  "venue": "IIT Convention Centre, Mumbai"
}
```

### Sample Response — Schedule

```json
GET /api/events/{id}/schedule

{
  "schedule": [
    {
      "session_id": "abc-123",
      "session_name": "Opening Keynote: AI in 2026",
      "speaker": "Bob Chen",
      "room": "Main Auditorium",
      "start_time": "2026-03-15T10:00:00Z",
      "end_time": "2026-03-15T11:00:00Z",
      "track": "AI/ML"
    }
  ],
  "version": 2,
  "conflicts_resolved": 1,
  "generated_at": "2026-03-10T10:14:38Z"
}
```

---

## 19. Development Guidelines

### Code Architecture

```
els-backend/
├── main.py                    # FastAPI app entry point
├── agents/
│   ├── base.py                # AgentIdentity + base node interface
│   ├── scheduler_agent.py
│   ├── email_agent.py
│   ├── social_agent.py
│   ├── volunteer_agent.py
│   └── risk_agent.py
├── orchestrator/
│   ├── graph.py               # LangGraph graph definition
│   ├── state.py               # EventSwarmState TypedDict
│   └── approval.py            # Approval gate logic
├── api/
│   ├── events.py
│   ├── participants.py
│   ├── approvals.py
│   └── logs.py
├── db/
│   ├── models.py              # SQLAlchemy models
│   ├── schemas.py             # Pydantic schemas
│   └── crud.py                # DB operations
├── services/
│   ├── email_service.py       # Resend/SendGrid wrapper
│   ├── csv_service.py         # CSV parsing + validation
│   └── llm_service.py         # Claude API wrapper
└── utils/
    ├── logging.py             # Structured log emitter
    └── retry.py               # Retry decorator
```

### Engineering Practices

- All agent nodes must be **pure functions** (state in → state out) to enable LangGraph's checkpointing
- Never mutate shared state directly — always return a new state dict or use `state.copy(update={...})`
- All LLM calls must include a `max_tokens` cap and a JSON-output validation step
- Log every agent action before and after execution using the `AgentLogEntry` schema
- All DB writes use transactions — never write partial state

---

## 20. Build Priority & Time Allocation

### Recommended Hackathon Schedule (2 days)

| Focus | Deliverable |
|---|---|---|
| DB schema + FastAPI skeleton + LangGraph graph stub | Backend boots, graph defined |
| Scheduler Agent + conflict resolution logic | Schedule generates, conflicts resolve |
| Email Agent + CSV parsing + personalization | Emails send in sandbox |
| Social Media Agent + campaign generation | Posts generated from event prompt |
| Dashboard skeleton: event setup + agent panel | UI boots, connects to backend |
| Approval queue + human-in-the-loop gate | Organizer can approve/reject |
| Agent-to-agent communication + shared state wiring | Scheduler triggers Email Agent |
| Innovation agents: Risk + Volunteer + Analytics | 3 extra agents working |
| Dashboard polish: Gantt chart, logs, risk panel | Full UI complete |
| Demo data load + end-to-end test + bug fixes | Demo scenario runs clean |
| Pitch narrative + slide prep | Ready to present |

### If Time Is Short — Cut In This Order

1. Venue Optimization Agent (lowest demo impact)
2. ChromaDB vector memory (only needed for Real-Time Assistant)
3. Analytics Agent (nice-to-have panel)
4. Multi-platform social post differentiation (post same content to all platforms)
5. Real email delivery (keep sandbox mode, show logs as proof)

**Never cut:** Scheduler conflict resolution + Email Agent trigger + Dashboard approvals — these are the core demo moments judges will watch.

---

*Extended Technical Specification v2.0 | Event Logistics Swarm | Neurathon26 Grand Finale*
