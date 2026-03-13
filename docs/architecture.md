# Event Logistics Swarm System Architecture

Version: 1.0  
Purpose: Define the technical architecture of the **Event Logistics Swarm (ELS)** system.  
This document describes system components, how they interact, the multi-agent orchestration design, and deployment structure.

---

# 1. Architecture Overview

Event Logistics Swarm is built using a **layered multi-agent architecture** where specialized agents collaborate through a shared state managed by an orchestration engine.

The architecture has five primary layers:

1. User Interface Layer
2. API / Backend Layer
3. Orchestration Layer
4. Agent Layer
5. Memory & Storage Layer

External integrations connect the system to communication and automation services.

---

# 2. High-Level Architecture Diagram

```

```
                 ┌─────────────────────────────┐
                 │      Organizer Dashboard     │
                 │      (Next.js / React)       │
                 └───────────────┬──────────────┘
                                 │
                                 ▼
                 ┌─────────────────────────────┐
                 │          Backend API         │
                 │        FastAPI / Python      │
                 └───────────────┬──────────────┘
                                 │
                                 ▼
                 ┌─────────────────────────────┐
                 │     Agent Orchestrator       │
                 │        LangGraph             │
                 └───────┬─────────┬────────────┘
                         │         │
          ┌──────────────▼───┐ ┌───▼──────────────┐
          │ Scheduler Agent  │ │ Mailing Agent    │
          │ (The Architect)  │ │ (The Herald)     │
          └──────────────┬───┘ └───┬──────────────┘
                         │         │
                         │         │
                    ┌────▼─────────▼─────┐
                    │ Social Media Agent │
                    │   (The Hype-Man)   │
                    └─────────┬──────────┘
                              │
                              ▼
                  ┌─────────────────────────┐
                  │     Shared System State │
                  │ PostgreSQL + Vector DB  │
                  └─────────────┬───────────┘
                                │
                                ▼
                  ┌─────────────────────────┐
                  │   External Integrations │
                  │ Email / Social / APIs   │
                  └─────────────────────────┘
```

```

---

# 3. Core Architecture Layers

## 3.1 User Interface Layer

The UI provides the control panel for event organizers.

### Technology
Next.js / React + Tailwind CSS

### Responsibilities

- event creation
- participant uploads
- swarm monitoring
- action approvals
- schedule visualization

### Key UI Components

Event Setup Panel  
Participant Upload Panel  
Agent Status Monitor  
Activity Log Viewer  
Schedule Timeline (Gantt view)

---

## 3.2 Backend API Layer

The backend acts as the **gateway between UI and orchestration engine**.

### Technology
FastAPI (Python)

### Responsibilities

- API endpoints for UI
- validation of user input
- file processing (CSV uploads)
- event management
- triggering orchestration workflows

### Example Endpoints

```

POST /events/create
POST /participants/upload
POST /swarm/initialize
GET /schedule
GET /logs

```

---

## 3.3 Orchestration Layer

The orchestration layer coordinates agents and manages workflow execution.

### Technology
LangGraph (recommended)

### Responsibilities

- manage agent workflows
- route tasks between agents
- maintain shared state
- trigger downstream agents
- maintain execution checkpoints

### Orchestrator Workflow

```

Event Created
│
▼
Scheduler Agent
│
▼
Schedule Stored in DB
│
├──► Social Media Agent
│
└──► Email Agent

```

### Event Triggers

EventCreated  
ParticipantsUploaded  
ScheduleUpdated  
ConflictDetected

---

## 3.4 Agent Layer

The agent layer contains specialized agents responsible for specific operational tasks.

Each agent operates independently but reads/writes to the shared state.

---

# 4. Core Agents

## 4.1 Scheduler Agent – “The Architect”

### Responsibilities

- generate event schedule
- resolve conflicts
- maintain timeline

### Inputs

sessions  
speakers  
constraints  
room availability

### Outputs

event schedule

### Tools

- schedule builder
- conflict detector
- database writer

---

## 4.2 Communication Agent – “The Herald”

### Responsibilities

- send participant emails
- send schedule updates
- manage segmented communications

### Inputs

participants  
schedule  
email template

### Outputs

personalized email messages

### Tools

- email API integration
- participant database

---

## 4.3 Social Media Agent – “The Hype-Man”

### Responsibilities

- generate promotional content
- create campaign schedule

### Inputs

event description  
speaker list  
schedule highlights

### Outputs

social media posts

### Tools

- LLM text generation
- optional image generation

---

# 5. Innovation Agents

Optional agents that improve system capability.

## Risk Detection Agent – “The Guardian”

Scans schedules for potential operational risks.

Examples:

- speaker double booking
- insufficient buffer time
- room capacity mismatch

---

## Volunteer Coordination Agent

Assigns volunteers to operational tasks.

---

## Analytics Agent – “The Analyst”

Generates insights about:

- communication engagement
- schedule utilization
- campaign performance

---

## Real-Time Assistant – “The Concierge”

Provides participant assistance via chat.

Example queries:

- “Where is my next session?”
- “What time is the keynote?”

Uses RAG over event data.

---

# 6. Memory & Storage Layer

The system uses multiple storage systems.

---

## 6.1 Relational Database

Technology: PostgreSQL

Stores structured event data.

Tables include:

events  
participants  
sessions  
schedule  
email_logs  
social_posts  
agent_tasks

---

## 6.2 Vector Database (Optional)

Technology: ChromaDB

Stores contextual information for AI retrieval.

Used by:

Real-Time Assistant  
Knowledge queries

---

## 6.3 Task Queue

Used for asynchronous agent execution.

Possible options:

Redis Queue  
Celery  
LangGraph internal tasks

Task example:

```

task_id: 124
agent: scheduler
status: running
payload: event_id

```

---

# 7. Data Flow

Example workflow:

```

1 Organizer creates event
2 Event stored in database
3 Orchestrator triggers scheduler agent
4 Scheduler generates schedule
5 Schedule stored in DB
6 Orchestrator triggers email agent
7 Email agent sends confirmations
8 Social media agent generates campaign

```

---

# 8. Scheduling Conflict Workflow

Example scenario:

Speaker cancellation.

```

Organizer updates speaker availability
│
▼
Scheduler detects conflict
│
▼
Schedule recalculated
│
▼
Email agent notified
│
▼
Participants receive update

```

---

# 9. Deployment Architecture

Recommended deployment setup for hackathon.

```

Frontend
(Vercel)

Backend API
(Render / Railway)

Database
(PostgreSQL)

Agent Orchestrator
(Same backend service)

Vector DB
(Optional local instance)

Email Service
(SendGrid / Resend)

```

---

# 10. Security Considerations

Basic safeguards include:

CSV validation  
Email sanitization  
API rate limiting  
Authentication for organizer access

---

# 11. Scalability Considerations

Potential scaling improvements:

agent workers running in parallel  
distributed task queue  
microservice-based agents  
separate scheduling service

---

# 12. Observability

The dashboard must expose:

agent status  
task queue state  
recent activity logs

Example log:

```

[10:14] Scheduler created schedule
[10:16] Email agent sent confirmation emails
[10:20] Conflict detected
[10:21] Schedule updated

```

---

# 13. System Design Goals

The architecture prioritizes:

- modular agents
- shared system state
- observable decision making
- easy extensibility
- fast hackathon implementation

---

# 14. Future Architecture Extensions

Possible future upgrades:

- distributed agent clusters
- real-time event monitoring
- multi-event support
- automated venue resource planning
- integration with event platforms

---
