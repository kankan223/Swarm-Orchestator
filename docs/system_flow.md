# SYSTEM_FLOW.md — Event Logistics Swarm
### Architecture Diagrams, Flow Maps & Orchestration Reference
**Theme:** SWARM-V4-NEURAL | **Version:** 2.0

> This document provides the complete visual and annotated system flow reference for ELS. Every diagram is designed to serve two audiences simultaneously: engineers building the system, and judges/stakeholders evaluating it during a demo presentation. Each section includes a flow diagram, a plain-English narrative, and implementation notes.

---

## Table of Contents

1. [High-Level System Architecture](#1-high-level-system-architecture)
2. [Technology Layer Breakdown](#2-technology-layer-breakdown)
3. [Multi-Agent Communication Architecture](#3-multi-agent-communication-architecture)
4. [LangGraph Orchestration Graph](#4-langgraph-orchestration-graph)
5. [Shared State Data Flow](#5-shared-state-data-flow)
6. [Full Event Lifecycle Pipeline](#6-full-event-lifecycle-pipeline)
7. [Swarm Activation Sequence](#7-swarm-activation-sequence)
8. [Scheduling & Conflict Resolution Flow](#8-scheduling--conflict-resolution-flow)
9. [Email Automation Flow](#9-email-automation-flow)
10. [Social Media Automation Flow](#10-social-media-automation-flow)
11. [Human-in-the-Loop Approval Flow](#11-human-in-the-loop-approval-flow)
12. [Conflict Detection & Auto-Resolution Flow](#12-conflict-detection--auto-resolution-flow)
13. [Real-Time Dashboard Data Flow](#13-real-time-dashboard-data-flow)
14. [WebSocket Log Stream Flow](#14-websocket-log-stream-flow)
15. [Innovation Agent Flows](#15-innovation-agent-flows)
16. [Error Handling & Recovery Flow](#16-error-handling--recovery-flow)
17. [Demo Scenario Flow](#17-demo-scenario-flow)
18. [Agent Identity & Responsibility Map](#18-agent-identity--responsibility-map)

---

## 1. High-Level System Architecture

The complete system organized into five horizontal layers. Data flows top-to-bottom during execution and bottom-to-top for real-time dashboard updates.

```
╔══════════════════════════════════════════════════════════════════════╗
║                     LAYER 1 — PRESENTATION                          ║
║                                                                      ║
║   ┌─────────────────────────────────────────────────────────────┐   ║
║   │              Next.js 14 — Organizer Dashboard               │   ║
║   │                                                             │   ║
║   │  [Agent Registry]  [Swarm Graph]  [Live Logs]  [Approvals]  │   ║
║   └──────────────────────────┬──────────────────────────────────┘   ║
╚═════════════════════════════╪════════════════════════════════════════╝
                              │ REST  /  WebSocket
╔═════════════════════════════╪════════════════════════════════════════╗
║                     LAYER 2 — API GATEWAY                           ║
║                                                                      ║
║   ┌──────────────────────────▼──────────────────────────────────┐   ║
║   │                   FastAPI (Python 3.11)                      │   ║
║   │   /events  /participants  /swarm  /approvals  /logs  /ws     │   ║
║   └──────────────────────────┬──────────────────────────────────┘   ║
╚═════════════════════════════╪════════════════════════════════════════╝
                              │
╔═════════════════════════════╪════════════════════════════════════════╗
║                  LAYER 3 — ORCHESTRATION                            ║
║                                                                      ║
║   ┌──────────────────────────▼──────────────────────────────────┐   ║
║   │               LangGraph Swarm Orchestrator                   │   ║
║   │                                                             │   ║
║   │   EventSwarmState ◄────────────────────────────────────┐    │   ║
║   │         │                                              │    │   ║
║   │         ▼                                              │    │   ║
║   │   [Graph Execution Engine]  [Approval Gate]  [Checkpoint]   │   ║
║   └──────────────────────────┬──────────────────────────────────┘   ║
╚═════════════════════════════╪════════════════════════════════════════╝
                              │
╔═════════════════════════════╪════════════════════════════════════════╗
║                     LAYER 4 — AGENT SWARM                           ║
║                                                                      ║
║   ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌─────────┐  ║
║   │Scheduler │ │  Email   │ │  Social  │ │Volunteer │ │  Risk   │  ║
║   │  Agent   │ │  Agent   │ │  Agent   │ │  Agent   │ │  Agent  │  ║
║   │  #00E5FF │ │  #A855F7 │ │  #3B82F6 │ │  #10B981 │ │  #F59E0B│  ║
║   └────┬─────┘ └────┬─────┘ └────┬─────┘ └────┬─────┘ └────┬────┘  ║
║        │            │            │            │            │        ║
║        └────────────┴────────────┴────────────┴────────────┘        ║
║                            │  All read/write EventSwarmState         ║
╚════════════════════════════╪═════════════════════════════════════════╝
                             │
╔════════════════════════════╪═════════════════════════════════════════╗
║                   LAYER 5 — DATA & SERVICES                         ║
║                                                                      ║
║   ┌──────────────┐  ┌──────────────┐  ┌──────────────┐             ║
║   │  PostgreSQL  │  │    Redis     │  │   ChromaDB   │             ║
║   │  (primary DB)│  │(queue+cache) │  │(vector store)│             ║
║   └──────────────┘  └──────────────┘  └──────────────┘             ║
║                                                                      ║
║   ┌──────────────┐  ┌──────────────┐                                ║
║   │  OpenAI API  │  │  Resend API  │                                ║
║   │  (GPT-4o)    │  │   (Email)    │                                ║
║   └──────────────┘  └──────────────┘                                ║
╚══════════════════════════════════════════════════════════════════════╝
```

**Key principle:** Data flows downward during execution (organizer action → API → Orchestrator → Agents → DB). Real-time updates flow back up via WebSocket (Redis Pub/Sub → FastAPI WS → Dashboard).

---

## 2. Technology Layer Breakdown

How each technology maps to its system role:

```
WHAT THE ORGANIZER SEES          WHAT RUNS BEHIND IT
─────────────────────────────────────────────────────────────────
Dashboard & Swarm Graph     ◄──  Next.js + react-force-graph-2d
Agent status badges         ◄──  Redis (agent_status:{id} keys)
Live scrolling logs         ◄──  WebSocket + Redis Pub/Sub
Schedule Gantt chart        ◄──  PostgreSQL schedule table
Approval queue cards        ◄──  PostgreSQL approval_queue table
Metric counters             ◄──  PostgreSQL + Redis aggregates

"Run Swarm" click           ──►  FastAPI POST /api/swarm/{id}/start
File upload                 ──►  FastAPI POST /participants/upload
Approve button              ──►  FastAPI POST /approvals/{id}/approve

Agent execution             ──►  LangGraph StateGraph nodes
Agent communication         ──►  EventSwarmState shared TypedDict
Approval pause              ──►  LangGraph interrupt_before=["approval"]
Graph resume                ──►  LangGraph aupdate_state + astream

Content generation          ──►  OpenAI GPT-4o via LangChain
Schedule logic              ──►  Python greedy scheduler + GPT-4o
Email sending               ──►  Resend API
CSV parsing                 ──►  Pandas + validation layer
Semantic search             ──►  ChromaDB + text-embedding-3-small
```

---

## 3. Multi-Agent Communication Architecture

How agents communicate — not directly with each other, but through the shared `EventSwarmState` object managed by LangGraph.

```
┌─────────────────────────────────────────────────────────────────────┐
│                  AGENT COMMUNICATION MODEL                          │
│                                                                     │
│   IMPORTANT: Agents do NOT call each other directly.               │
│   All communication is mediated through:                            │
│   (1) Shared EventSwarmState  (2) LangGraph conditional edges       │
│                                                                     │
│                                                                     │
│  Agent A completes task                                             │
│        │                                                            │
│        ▼                                                            │
│  Writes output to EventSwarmState                                   │
│  e.g. state["pending_notifications"] = [...]                        │
│        │                                                            │
│        ▼                                                            │
│  LangGraph reads state after A completes                            │
│        │                                                            │
│        ▼                                                            │
│  Conditional edge evaluates:                                        │
│  "if state['pending_notifications']: route to email_agent"          │
│        │                                                            │
│        ▼                                                            │
│  Agent B (Email) is triggered                                       │
│  Reads state["pending_notifications"]                               │
│  Executes task                                                      │
│  Writes state["email_queue"] = []  (clears notifications)           │
│        │                                                            │
│        ▼                                                            │
│  Redis Pub/Sub broadcasts state change to dashboard                 │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
```

### Agent Communication Matrix

Who triggers whom, and under what condition:

```
TRIGGER SOURCE       CONDITION                    TARGET AGENT
──────────────────────────────────────────────────────────────────────
Organizer            Clicks "Run Swarm"           Scheduler Agent (entry)
Scheduler Agent      Schedule generated           Social Agent (parallel)
Scheduler Agent      Schedule generated           Volunteer Agent (parallel)
Scheduler Agent      pending_notifications > 0   Email Agent (urgent)
Scheduler Agent      conflict_resolved = true     Email Agent (notification)
Approval Gate        Organizer approves email     Email Agent (resume)
Approval Gate        Organizer approves social    Social Agent (mark published)
Email Agent          tasks complete               Risk Agent
Risk Agent           scan complete                Analytics Agent
Analytics Agent      complete                     END
──────────────────────────────────────────────────────────────────────
```

---

## 4. LangGraph Orchestration Graph

The exact graph structure used in `build_swarm_graph()`:

```
                    ┌─────────────────┐
                    │   ENTRY POINT   │
                    └────────┬────────┘
                             │
                    ┌────────▼────────┐
                    │  scheduler      │  ── generates schedule
                    │  _agent         │  ── detects conflicts
                    │  [cyan #00E5FF] │  ── resolves conflicts
                    └────┬──────┬─────┘
                         │      │
             ┌───────────┘      └────────────────────────────┐
             │                                               │
    notifications?                                    no notifications
    (conflict resolved)                               (normal flow)
             │                                               │
    ┌────────▼────────┐                           ┌──────────▼──────────┐
    │  email_agent    │                           │  social_agent       │
    │  (urgent notif) │                           │  [blue  #3B82F6]    │
    │  [violet #A855F7│                           └──────────┬──────────┘
    └────────┬────────┘                                      │
             │                                      ┌────────▼────────┐
             │                                      │  volunteer      │
             │                                      │  _agent         │
             │                                      │  [green #10B981]│
             │                                      └────────┬────────┘
             │                                               │
             │                              ┌────────────────┘
             │                              │
             │                   ┌──────────▼──────────┐
             │                   │  approval_gate      │  ◄── INTERRUPT
             │                   │  (PAUSES GRAPH)     │      BEFORE
             │                   └──────────┬──────────┘      HERE
             │                              │
             │                   Organizer approves
             │                              │
             │                   ┌──────────▼──────────┐
             └──────────────────►│  email_agent        │
                                 │  (send campaign)    │
                                 │  [violet #A855F7]   │
                                 └──────────┬──────────┘
                                            │
                                 ┌──────────▼──────────┐
                                 │  risk_agent         │
                                 │  [amber #F59E0B]    │
                                 └──────────┬──────────┘
                                            │
                                 ┌──────────▼──────────┐
                                 │  analytics_agent    │
                                 │  [pink  #F472B6]    │
                                 └──────────┬──────────┘
                                            │
                                 ┌──────────▼──────────┐
                                 │        END          │
                                 └─────────────────────┘
```

### Conditional Edge Logic

```python
# The critical routing decision after scheduler completes
def route_after_scheduler(state: EventSwarmState) -> str:
    if state.get("pending_notifications"):
        # Conflict was just resolved — urgent email needed
        return "email_urgent"
    else:
        # Normal flow — proceed to social + volunteer in parallel
        return "social_and_volunteer"

# After approval gate — resumes email agent
# (LangGraph handles this automatically via interrupt_before + astream resume)
```

---

## 5. Shared State Data Flow

How `EventSwarmState` is populated, read, and updated across the full agent lifecycle:

```
╔══════════════════════════════════════════════════════════════════════╗
║                    EventSwarmState LIFECYCLE                        ║
╠══════════════════════════════════════════════════════════════════════╣
║                                                                      ║
║  INITIALIZATION (Organizer creates event + uploads CSV)             ║
║  ─────────────────────────────────────────────────────              ║
║  state["event"]         ← set from /api/events POST                 ║
║  state["participants"]  ← set from CSV upload + Pandas parse        ║
║  state["sessions"]      ← set from session builder form             ║
║  state["rooms"]         ← set from room configuration               ║
║  state["agent_status"]  ← all set to "idle"                         ║
║                                                                      ║
║  SCHEDULER AGENT EXECUTION                                          ║
║  ─────────────────────────────────────────────────────              ║
║  READ:   state["sessions"], state["rooms"], state["event"]          ║
║  WRITE:  state["schedule"]           ← generated schedule           ║
║  WRITE:  state["conflict_log"]       ← any conflicts found          ║
║  WRITE:  state["pending_notifications"] ← participants to notify    ║
║  WRITE:  state["agent_status"]["scheduler_agent"] = "idle"          ║
║                                                                      ║
║  SOCIAL AGENT EXECUTION (parallel with Volunteer)                   ║
║  ─────────────────────────────────────────────────────              ║
║  READ:   state["event"], state["schedule"], state["sessions"]       ║
║  WRITE:  state["social_posts"]       ← generated campaign           ║
║  WRITE:  state["pending_approvals"]  ← social approval item         ║
║                                                                      ║
║  VOLUNTEER AGENT EXECUTION (parallel with Social)                   ║
║  ─────────────────────────────────────────────────────              ║
║  READ:   state["participants"] (filter: role=volunteer)             ║
║  READ:   state["schedule"]                                          ║
║  WRITE:  state["volunteer_assignments"] ← task assignments          ║
║                                                                      ║
║  APPROVAL GATE (GRAPH PAUSES HERE)                                  ║
║  ─────────────────────────────────────────────────────              ║
║  READ:   state["pending_approvals"]                                 ║
║  WRITE:  state["agent_status"]["approval_gate"] = "waiting"         ║
║  → Graph interrupts. Organizer sees amber cards on dashboard.       ║
║  → On approval: state updated via aupdate_state(), graph resumes.   ║
║                                                                      ║
║  EMAIL AGENT EXECUTION                                              ║
║  ─────────────────────────────────────────────────────              ║
║  READ:   state["participants"], state["schedule"]                   ║
║  READ:   state["pending_notifications"] (if conflict flow)          ║
║  WRITE:  state["email_queue"]        ← personalized emails          ║
║  WRITE:  state["agent_logs"]         ← delivery records             ║
║  CLEAR:  state["pending_notifications"] ← set to []                 ║
║                                                                      ║
║  RISK AGENT EXECUTION                                               ║
║  ─────────────────────────────────────────────────────              ║
║  READ:   state["schedule"], state["participants"]                   ║
║  READ:   state["volunteer_assignments"]                             ║
║  WRITE:  state["risk_flags"]         ← detected risks               ║
║                                                                      ║
║  ANALYTICS AGENT EXECUTION                                          ║
║  ─────────────────────────────────────────────────────              ║
║  READ:   all state keys (read-only aggregation)                     ║
║  WRITE:  state["analytics_summary"]  ← metrics summary              ║
║                                                                      ║
╚══════════════════════════════════════════════════════════════════════╝
```

---

## 6. Full Event Lifecycle Pipeline

The complete journey from organizer opening the app to event completion:

```
┌─────────────────────────────────────────────────────────────────────┐
│                  PHASE 0: SETUP                                     │
│                                                                     │
│  Organizer signs in                                                 │
│       │                                                             │
│       ▼                                                             │
│  Creates event (name, dates, venue, sessions, rooms)               │
│       │                                                             │
│       ▼                                                             │
│  Uploads participant CSV (attendees, speakers, volunteers)          │
│       │                                                             │
│       ▼                                                             │
│  System: validates, parses, stores 342 participants                 │
│       │                                                             │
│       ▼                                                             │
│  Dashboard: all agent nodes visible (dim, idle)                     │
└──────────────────────────┬──────────────────────────────────────────┘
                           │
                    [CLICK: RUN SWARM ▶]
                           │
┌──────────────────────────▼──────────────────────────────────────────┐
│                  PHASE 1: SCHEDULE GENERATION                       │
│                                                                     │
│  LangGraph activates → Scheduler Agent node                         │
│       │                                                             │
│       ▼                                                             │
│  Scheduler reads: sessions (8), rooms (4), constraints             │
│       │                                                             │
│       ▼                                                             │
│  GPT-4o generates conflict-free schedule JSON                       │
│       │                                                             │
│       ▼                                                             │
│  Scheduler validates: no speaker overlaps, no room double-booking  │
│       │                                                             │
│       ▼                                                             │
│  Schedule written to PostgreSQL + state["schedule"]                │
│       │                                                             │
│       ▼                                                             │
│  Dashboard: Gantt chart populates, bars animate in                 │
│  Log: "scheduler → Schedule generated: 8 sessions ✓ (1.2s)"       │
└──────────────────────────┬──────────────────────────────────────────┘
                           │
                    PARALLEL BRANCH
                    ┌──────┴──────┐
                    │             │
┌───────────────────▼──┐   ┌──────▼──────────────────────────────────┐
│  PHASE 2A: MARKETING │   │  PHASE 2B: VOLUNTEER COORDINATION        │
│                      │   │                                          │
│  Social Agent        │   │  Volunteer Agent                         │
│  reads schedule,     │   │  reads volunteer list (50),              │
│  event details       │   │  reads session schedule                  │
│       │              │   │       │                                  │
│       ▼              │   │       ▼                                  │
│  GPT-4o generates    │   │  Assigns volunteers to:                  │
│  5 posts:            │   │  Registration (3), AV (2),               │
│  • Announcement      │   │  Catering (5), Helpdesk (2)              │
│  • Speaker spotlight │   │       │                                  │
│  • Schedule reveal   │   │       ▼                                  │
│  • Reminder          │   │  state["volunteer_assignments"] set      │
│  • Countdown         │   │  Log: "volunteer → 12 assigned ✓"        │
│       │              │   └──────────────────────────────────────────┘
│       ▼              │
│  state["social_posts"] set
│  state["pending_approvals"] += social_approval
│  Log: "social → 5 posts ready ✓"
└───────────────────┬──┘
                   │
┌──────────────────▼──────────────────────────────────────────────────┐
│                  PHASE 3: APPROVAL GATE                             │
│                                                                     │
│  LangGraph pauses at interrupt_before=["approval"]                 │
│       │                                                             │
│       ▼                                                             │
│  Dashboard: Amber approval cards appear (social + email)            │
│  Topbar: bell badge = "2"                                           │
│  Log: "gate → ⏸ 2 actions awaiting approval"                       │
│       │                                                             │
│       ▼                                                             │
│  Organizer reviews → previews emails → clicks [APPROVE & SEND ✓]  │
│       │                                                             │
│       ▼                                                             │
│  FastAPI POST /approvals/{id}/approve                               │
│  LangGraph aupdate_state() + graph resumes                          │
└──────────────────┬──────────────────────────────────────────────────┘
                   │
┌──────────────────▼──────────────────────────────────────────────────┐
│                  PHASE 4: COMMUNICATION                             │
│                                                                     │
│  Email Agent activates (violet node pulses)                         │
│       │                                                             │
│       ▼                                                             │
│  Reads 342 participants, segments by role                           │
│  GPT-4o personalizes each email                                     │
│       │                                                             │
│       ├── Speakers (12): session title, room, time, AV requirements │
│       ├── Volunteers (50): task, check-in time, contact             │
│       └── Attendees (280): schedule highlights, venue info          │
│       │                                                             │
│       ▼                                                             │
│  Resend API: batch send 342 emails                                  │
│  state["email_queue"] populated, logged                             │
│  Log: "email → 342/342 sent ✓ (27s)"                               │
└──────────────────┬──────────────────────────────────────────────────┘
                   │
┌──────────────────▼──────────────────────────────────────────────────┐
│                  PHASE 5: RISK SCAN                                 │
│                                                                     │
│  Risk Agent activates (amber node scan)                             │
│  Checks: volunteer coverage, speaker confirmations, room capacity   │
│       │                                                             │
│       ▼                                                             │
│  Finds: "Registration Desk — only 1 volunteer (min: 3)"            │
│  state["risk_flags"] populated                                      │
│  Dashboard: Risk Flags tab badge = "(1)"                            │
│  Log: "risk → ⚠ 1 HIGH flag: low volunteer coverage"               │
└──────────────────┬──────────────────────────────────────────────────┘
                   │
┌──────────────────▼──────────────────────────────────────────────────┐
│                  PHASE 6: ANALYTICS                                 │
│                                                                     │
│  Analytics Agent aggregates all metrics                             │
│  Updates state["analytics_summary"]                                 │
│  Dashboard analytics tab populated                                  │
│  Log: "analytics → Summary complete ✓"                              │
└──────────────────┬──────────────────────────────────────────────────┘
                   │
                [END NODE]
                   │
            Swarm run complete.
            All nodes settle to idle (gray).
            Topbar pill: "✓ RUN COMPLETE"
```

---

## 7. Swarm Activation Sequence

The millisecond-level choreography from button click to all agents running:

```
T+0ms       Organizer clicks [RUN SWARM ▶]
            ├── Button: text → "INITIALIZING..." + spinner
            └── POST /api/swarm/{event_id}/start called

T+50ms      FastAPI validates event state, builds EventSwarmState
            └── LangGraph astream() begins

T+100ms     Entry node fires → Scheduler Agent node status = "running"
            ├── Dashboard: cyan left border on Scheduler badge
            ├── Graph: Scheduler hex node brightens (opacity 0.3→1)
            └── Log: "scheduler → Starting schedule generation..."

T+200ms     Agent nodes stagger in (80ms each):
            ├── T+200ms: Scheduler node full brightness
            ├── T+280ms: Email node brightens (dim — waiting)
            ├── T+360ms: Social node brightens (dim — waiting)
            ├── T+440ms: Volunteer node brightens
            ├── T+520ms: Risk node brightens
            └── T+600ms: Analytics node brightens

T+400ms     Edges begin drawing in (stroke-dasharray animation):
            ├── Scheduler → Email  (200ms draw)
            ├── Scheduler → Social (200ms draw, 50ms stagger)
            ├── Scheduler → Risk   (200ms draw, 100ms stagger)
            └── All other edges (sequential, 50ms stagger each)

T+700ms     Scheduler Agent GPT-4o call fires
            └── Log: "scheduler → ◌ Generating schedule (GPT-4o)..."

T+1900ms    GPT-4o returns schedule JSON (avg ~1.2s)
            ├── Scheduler validates + writes to DB
            └── Log: "scheduler → ✓ Schedule generated: 8 sessions (1.2s)"

T+2000ms    Gantt chart animates in:
            └── Session bars slide in from left (40ms stagger per bar)

T+2100ms    Parallel branch fires:
            ├── Social Agent node: dim→bright (blue)
            └── Volunteer Agent node: dim→bright (green)

T+2100ms    Data packet #1: travels Scheduler→Social edge (cyan dot)
T+2200ms    Data packet #2: travels Scheduler→Volunteer edge

T+2500ms    Social Agent GPT-4o call fires
            └── Log: "social → ◌ Generating 5 posts (GPT-4o)..."

T+5500ms    Social Agent complete
            ├── 5 post cards in Social Queue tab
            └── Log: "social → ✓ 5 posts ready for approval"

T+5600ms    Approval gate triggers:
            ├── Social Agent node: blue→amber (approval-glow begins)
            ├── Topbar bell: badge "2" appears (amber)
            ├── Bottom tab: "APPROVALS (2)"
            └── Log: "gate → ⏸ 2 actions awaiting organizer approval"

T+5700ms    [RUN SWARM ▶] → [⏸ AWAITING APPROVAL] (amber fill)

────────────────────────────────────────────────────────────────────
  SWARM PAUSED. WAITING FOR ORGANIZER.
────────────────────────────────────────────────────────────────────

T+Nms       Organizer clicks [APPROVE & SEND ✓]
            └── POST /api/approvals/{id}/approve

T+N+200ms   LangGraph resumes via aupdate_state() + astream(None, config)
            └── Email Agent activates (violet node pulses fast)

T+N+300ms   Data packet: Approval Gate → Email Agent edge (amber→violet)
T+N+400ms   Email Agent begins personalization + batch send
            └── Log: "email → ◌ Sending 342 personalized emails..."

T+N+28s     All emails sent
            ├── Email node: violet→idle (gray)
            └── Log: "email → ✓ 342/342 sent (27.1s)"

T+N+28.2s   Risk Agent fires
T+N+29s     Analytics Agent fires
T+N+29.5s   END node reached

            Topbar: "✓ SWARM RUN COMPLETE"
            All nodes: settle to idle
            Graph: gentle ambient breathe continues
```

---

## 8. Scheduling & Conflict Resolution Flow

```
┌─────────────────────────────────────────────────────────────────────┐
│                   SCHEDULE GENERATION                               │
│                                                                     │
│  INPUT                                                              │
│  ──────                                                             │
│  sessions[]     → title, speaker_id, duration, type, attendance    │
│  rooms[]        → name, capacity, equipment                         │
│  time_slots[]   → start, end, break_windows                         │
│  constraints[]  → organizer-defined hard rules                      │
│                                                                     │
│  ALGORITHM (greedy priority scheduler)                              │
│  ──────────────────────────────────────────                         │
│  1. Sort sessions by priority tier                                  │
│     Tier 1: keynotes  → assign first, largest room, prime time     │
│     Tier 2: workshops → multi-hour blocks                           │
│     Tier 3: talks     → parallel track slots                        │
│     Tier 4: panels    → mid-day                                     │
│     Tier 5: networking→ fixed anchor points                         │
│                                                                     │
│  2. For each session (priority order):                              │
│     a. Filter rooms by capacity ≥ expected_attendance              │
│     b. Find earliest valid time slot where:                         │
│        → room is free                                               │
│        → speaker is free                                            │
│        → speaker has ≥ 30min gap from other sessions               │
│        → not during break windows                                   │
│     c. Assign + mark room + speaker occupied                        │
│     d. If no valid slot: flag as UNSCHEDULED_CONFLICT              │
│                                                                     │
│  OUTPUT                                                             │
│  ──────                                                             │
│  schedule[]     → session_id, room, start_time, end_time           │
│  conflicts[]    → unresolvable sessions (if any)                   │
└──────────────────────────┬──────────────────────────────────────────┘
                           │
                    Conflict found?
                    ┌──────┴──────┐
                   YES            NO
                    │              │
┌───────────────────▼──┐    ┌──────▼──────────────────────────────────┐
│  CONFLICT RESOLUTION │    │  Schedule finalized                     │
│                      │    │  Written to DB                          │
│  Detect type:        │    │  Gantt updates                          │
│  ┌─────────────────┐ │    └─────────────────────────────────────────┘
│  │ SPEAKER_OVERLAP │ │
│  │ ROOM_OVER_CAP   │ │
│  │ ROOM_CONFLICT   │ │
│  │ BACK_TO_BACK    │ │
│  └────────┬────────┘ │
│           │          │
│  Resolution logic:   │
│  1. Identify lower-  │
│     priority session │
│  2. Find next free   │
│     valid slot       │
│  3. Move session     │
│  4. Log resolution   │
│           │          │
│           ▼          │
│  state["pending_     │
│    notifications"]   │
│  populated           │
│           │          │
│           ▼          │
│  Email Agent         │
│  TRIGGERED AUTO-     │
│  MATICALLY           │
└───────────────────┬──┘
                   │
                   ▼
         Affected participants notified
         within < 2 seconds of resolution
```

---

## 9. Email Automation Flow

```
┌─────────────────────────────────────────────────────────────────────┐
│                    EMAIL AGENT FLOW                                 │
│                                                                     │
│  TRIGGER A: Organizer approves campaign (normal flow)              │
│  TRIGGER B: Scheduler resolves conflict (urgent notification)       │
│                                                                     │
│                          │                                          │
│                          ▼                                          │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │ STEP 1 — READ PARTICIPANTS                                    │   │
│  │ Reads state["participants"] (342 records)                     │   │
│  │ Segments by role:                                             │   │
│  │   speakers   → 12 participants                               │   │
│  │   volunteers → 50 participants                               │   │
│  │   attendees  → 280 participants                              │   │
│  └──────────────────────────┬───────────────────────────────────┘   │
│                             │                                        │
│  ┌──────────────────────────▼───────────────────────────────────┐   │
│  │ STEP 2 — PERSONALIZE (per participant)                        │   │
│  │ GPT-4o prompt includes:                                       │   │
│  │   • participant name, role                                    │   │
│  │   • session details (for speakers)                           │   │
│  │   • task + check-in time (for volunteers)                    │   │
│  │   • schedule highlights (for attendees)                      │   │
│  │   • event details: name, date, venue                         │   │
│  │ Returns: { subject, body } JSON                               │   │
│  └──────────────────────────┬───────────────────────────────────┘   │
│                             │                                        │
│  ┌──────────────────────────▼───────────────────────────────────┐   │
│  │ STEP 3 — QUEUE                                                │   │
│  │ All personalized emails pushed to Redis email queue          │   │
│  │ RQ worker picks up batches of 50                              │   │
│  │ Each batch: sent via Resend API                               │   │
│  └──────────────────────────┬───────────────────────────────────┘   │
│                             │                                        │
│  ┌──────────────────────────▼───────────────────────────────────┐   │
│  │ STEP 4 — SEND + LOG                                           │   │
│  │ Resend API sends each email                                   │   │
│  │ Response: { status, id }                                      │   │
│  │ Written to email_logs table: recipient, status, sent_at      │   │
│  │ state["agent_logs"] updated per email batch                   │   │
│  └──────────────────────────┬───────────────────────────────────┘   │
│                             │                                        │
│  ┌──────────────────────────▼───────────────────────────────────┐   │
│  │ STEP 5 — REPORT                                               │   │
│  │ Final log entry: "342/342 sent · 0 failed"                   │   │
│  │ Email campaign status → "SENT"                                │   │
│  │ Dashboard email campaign card updates                         │   │
│  └──────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 10. Social Media Automation Flow

```
┌─────────────────────────────────────────────────────────────────────┐
│                  SOCIAL MEDIA AGENT FLOW                            │
│                                                                     │
│  TRIGGER: Scheduler Agent completes (parallel branch)               │
│                                                                     │
│           │                                                         │
│           ▼                                                         │
│  READ: state["event"] + state["schedule"] + state["sessions"]       │
│                                                                     │
│           │                                                         │
│           ▼                                                         │
│  ┌────────────────────────────────────────────────────────────┐     │
│  │  GPT-4o — CAMPAIGN GENERATION                              │     │
│  │  System prompt: social_media_agent_prompt                  │     │
│  │                                                            │     │
│  │  Generates 5 posts in one API call:                        │     │
│  │  ┌─────────────────────────────────────────────────────┐   │     │
│  │  │ 1. ANNOUNCEMENT  → LinkedIn  → Mar 14, 09:00 AM     │   │     │
│  │  │ 2. SPEAKER_SPOT  → Twitter   → Mar 14, 02:00 PM     │   │     │
│  │  │ 3. SCHEDULE_REV  → Instagram → Mar 14, 06:00 PM     │   │     │
│  │  │ 4. REMINDER      → LinkedIn  → Mar 15, 07:00 AM     │   │     │
│  │  │ 5. COUNTDOWN     → Twitter   → Mar 15, 08:30 AM     │   │     │
│  │  └─────────────────────────────────────────────────────┘   │     │
│  │                                                            │     │
│  │  Each post includes: content, platform, hashtags,          │     │
│  │                       scheduled_time, character_count      │     │
│  └────────────────────────────────────────────────────────────┘     │
│                                                                     │
│           │                                                         │
│           ▼                                                         │
│  Validate: character limits per platform                            │
│  Validate: all 5 post types present                                 │
│  Validate: minimum 3 platforms used                                 │
│                                                                     │
│           │                                                         │
│           ▼                                                         │
│  Write to state["social_posts"] + PostgreSQL                        │
│  Push to state["pending_approvals"]                                 │
│                                                                     │
│           │                                                         │
│           ▼                                                         │
│  Dashboard: Social Queue tab populates with 5 cards                 │
│  Approval Gate triggers                                             │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 11. Human-in-the-Loop Approval Flow

```
┌─────────────────────────────────────────────────────────────────────┐
│                   APPROVAL GATE FLOW                                │
│                                                                     │
│  LangGraph graph hits interrupt_before=["approval_gate"]           │
│                                                                     │
│           │                                                         │
│           ▼                                                         │
│  state["agent_status"]["approval_gate"] = "waiting"                 │
│                                                                     │
│           │                                                         │
│           ▼                                                         │
│  state["pending_approvals"] read                                    │
│  Redis: push each item to approvals:{event_id} queue                │
│  Redis: publish to logs:{event_id}: "gate → ⏸ Approval required"   │
│                                                                     │
│           │                                                         │
│           ▼                                                         │
│  Dashboard:                                                         │
│  ┌─────────────────────────────────────────┐                        │
│  │  ⚠ APPROVAL REQUIRED  (amber glow)      │  ← approval card      │
│  │  Email Agent → Send 342 emails           │                        │
│  │  [PREVIEW] [APPROVE & SEND ✓] [REJECT]  │                        │
│  └─────────────────────────────────────────┘                        │
│                                                                     │
│           │                          │                              │
│       [APPROVE]                  [REJECT]                           │
│           │                          │                              │
│           ▼                          ▼                              │
│  POST /approvals/{id}/approve    POST /approvals/{id}/reject        │
│           │                          │                              │
│           ▼                          ▼                              │
│  LangGraph                       LangGraph                          │
│  aupdate_state({                 aupdate_state({                    │
│    last_approval: "approved"       last_approval: "rejected"        │
│  })                              })                                 │
│           │                          │                              │
│           ▼                          ▼                              │
│  Graph resumes                   Agent skips execution              │
│  Next agent activates            state["pending_approvals"] cleared  │
│                                  Log: "Organizer rejected: X"       │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 12. Conflict Detection & Auto-Resolution Flow

The most critical demo flow — must execute flawlessly.

```
┌─────────────────────────────────────────────────────────────────────┐
│              CONFLICT INJECTION & RESOLUTION                        │
│                      (Demo Flow)                                    │
│                                                                     │
│  Organizer clicks [⚡ ADD CONFLICT]                                  │
│  Selects: "Speaker cancellation — Bob Chen — Opening Keynote"       │
│  Clicks [INJECT ⚡]                                                   │
│                                                                     │
│           │                                                         │
│           ▼                                                         │
│  POST /api/schedule/{event_id}/conflict                             │
│  Backend: updates session.speaker_id = NULL for Opening Keynote    │
│  Triggers: scheduler_agent re-evaluation                            │
│                                                                     │
│           │                                                         │
│    ┌──────▼──────────────────────────────────────────────────────┐  │
│    │  CONFLICT DETECTION                                         │  │
│    │  Scheduler reads current schedule                           │  │
│    │  Detects: Speaker "Bob Chen" still assigned to              │  │
│    │           "LLM Agents in Production" at 14:00               │  │
│    │           while now also cancelled from Keynote             │  │
│    │           → SPEAKER_DOUBLE_BOOKING detected                 │  │
│    │                                                             │  │
│    │  Dashboard reactions (simultaneously):                      │  │
│    │  ┌───────────────────────────────────────────────────────┐  │  │
│    │  │ Gantt: Keynote bar → red flash (conflict-flash × 3)   │  │  │
│    │  │ Graph: Scheduler node → brief shake animation         │  │  │
│    │  │ Graph: Red edge appears between conflicting sessions  │  │  │
│    │  │ Log:  "scheduler → ✗ CONFLICT: Speaker overlap 14:00" │  │  │
│    │  └───────────────────────────────────────────────────────┘  │  │
│    └──────┬──────────────────────────────────────────────────────┘  │
│           │                                                         │
│           ▼                                                         │
│    ┌──────────────────────────────────────────────────────────────┐ │
│    │  800ms DELIBERATE PAUSE                                      │ │
│    │  Scheduler node pulses violet (processing)                   │ │
│    │  Log: "scheduler → ◌ Resolving conflict..."                  │ │
│    └──────┬───────────────────────────────────────────────────────┘ │
│           │                                                         │
│           ▼                                                         │
│    ┌──────────────────────────────────────────────────────────────┐ │
│    │  RESOLUTION LOGIC                                            │ │
│    │                                                              │ │
│    │  Conflict type: SPEAKER_DOUBLE_BOOKING                       │ │
│    │  Lower priority session: "LLM Agents in Production"          │ │
│    │                                                              │ │
│    │  find_next_free_slot(                                        │ │
│    │    speaker_id = bob_chen,                                    │ │
│    │    duration = 45min,                                         │ │
│    │    after = "14:00",                                          │ │
│    │    current_schedule = state["schedule"]                      │ │
│    │  ) → returns "15:30 · Seminar Hall"                          │ │
│    │                                                              │ │
│    │  update_schedule(session="LLM Agents", slot="15:30",         │ │
│    │                  room="Seminar Hall")                         │ │
│    └──────┬───────────────────────────────────────────────────────┘ │
│           │                                                         │
│           ▼                                                         │
│    Dashboard reactions (simultaneously):                            │
│    ┌───────────────────────────────────────────────────────────┐    │
│    │ Gantt: "LLM Agents" bar slides from 14:00 → 15:30 (300ms) │    │
│    │ Graph: Red edge sweeps to green (400ms color transition)   │    │
│    │ Scheduler node: green ripple (ripple-out animation)        │    │
│    │ Log: "scheduler → ✓ RESOLVED: Session → Room B · 15:30"   │    │
│    └───────────────────────────────────────────────────────────┘    │
│           │                                                         │
│           ▼                                                         │
│    state["pending_notifications"] = [                               │
│      { session: "LLM Agents", affected: 12_participants }           │
│    ]                                                                │
│                                                                     │
│           │                                                         │
│           ▼   ← AUTOMATIC TRIGGER — no organizer action needed      │
│                                                                     │
│    EMAIL AGENT ACTIVATES                                            │
│    ┌───────────────────────────────────────────────────────────┐    │
│    │ Graph: data packet travels Scheduler→Email edge           │    │
│    │ Email node: gray→violet (activates)                       │    │
│    │ Log: "email → ◌ Notifying 12 affected participants..."    │    │
│    │                                                           │    │
│    │ Sends 12 personalized schedule change notifications       │    │
│    │                                                           │    │
│    │ Log: "email → ✓ 12/12 notifications sent (3.1s)"          │    │
│    │ Toast: "Conflict resolved. 12 participants notified." ✓   │    │
│    └───────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 13. Real-Time Dashboard Data Flow

How data reaches the browser in real time:

```
BACKEND (Python)                    FRONTEND (React)
─────────────────────────────────────────────────────────────────────
Agent executes action
      │
      ▼
emit_log(agent_id, action, status)
      │
      ├──► PostgreSQL INSERT         ──► (persisted history)
      │    agent_tasks table
      │
      └──► Redis PUBLISH             ──► channel: "logs:{event_id}"
           { type: "log",                       │
             entry: { ... } }                  │
                                         FastAPI WebSocket
                                         subscriber reads
                                         Redis channel
                                               │
                                               ▼
                                    ws.send(JSON.stringify(entry))
                                               │
                                               ▼
                                    React useSwarmSocket hook
                                    receives message
                                               │
                                               ▼
                                    setLogs(prev => [entry, ...prev])
                                               │
                                               ▼
                                    New <LogEntry> renders
                                    with log-enter animation
                                    (slide from left, 300ms)
```

### Agent Status Update Path

```
Agent changes status
      │
      ▼
await redis_client.hset(
  f"agent_status:{event_id}",
  {agent_id: new_status}
)
      │
      ▼
Redis PUBLISH agent_status_update
      │
      ▼
FastAPI WebSocket sends:
{ type: "agent_status",
  agent_id: "scheduler_agent",
  status: "running" }
      │
      ▼
React: setAgentStatus(prev => ({...prev, [agent_id]: status}))
      │
      ▼
AgentBadge component re-renders
Status dot changes color + animation
```

---

## 14. WebSocket Log Stream Flow

```
┌──────────────────────────────────────────────────────────────────┐
│                  WEBSOCKET ARCHITECTURE                          │
│                                                                  │
│  Browser                FastAPI               Redis              │
│  ──────────            ──────────            ──────────          │
│  connect WS    ──────► accept()                                  │
│  ws://api/             subscribe to                              │
│  logs/ws/{id}          channel:              SUBSCRIBE           │
│                        logs:{id}   ──────►   logs:{id}          │
│                                                                  │
│  [Agent runs]                                                    │
│                                              PUBLISH             │
│                                              logs:{id}           │
│                        receive     ◄──────   {log_entry}         │
│                        message                                   │
│  receive msg  ◄──────  ws.send()                                 │
│  {log_entry}           forward                                   │
│                                                                  │
│  setLogs()                                                       │
│  animate entry                                                   │
│  (log-enter)                                                     │
│                                                                  │
│  ──────────────────────────────────────────────────────────      │
│  KEEP-ALIVE: Browser sends "ping" every 30s                      │
│  RECONNECT:  Auto-reconnect with 1s backoff on disconnect        │
│  BATCH:      Agent emits are debounced to max 10/second          │
└──────────────────────────────────────────────────────────────────┘
```

---

## 15. Innovation Agent Flows

### Risk Detection Agent

```
Reads:  schedule, participants, volunteer_assignments
        speaker confirmation statuses, room assignments
        │
        ▼
Analyzes 5 risk categories:
  SCHEDULE   → time slot density, parallel session conflicts
  SPEAKER    → unconfirmed speakers, back-to-back sessions
  VOLUNTEER  → coverage gaps per role per time slot
  COMMUNICATION → participants not yet emailed
  CAPACITY   → sessions vs room capacity ratios
        │
        ▼
GPT-4o evaluates and scores each finding
Returns: [ { category, severity, description, action } ]
        │
        ▼
Writes: state["risk_flags"]
Dashboard: Risk Flags tab badge updates
Log: "risk → ⚠ 1 HIGH, 1 MEDIUM flags detected"
```

### Volunteer Coordination Agent

```
Reads:  participants (role=volunteer), schedule, event
        │
        ▼
Identifies required volunteer roles from event type:
  → Registration Desk, AV Support, Catering, Helpdesk
        │
        ▼
Matches volunteers to roles (greedy, by availability):
  → Assign by time slot coverage
  → Ensure each role has minimum coverage
        │
        ▼
Writes: state["volunteer_assignments"]
Queues: confirmation emails for each volunteer via Email Agent
Log: "volunteer → 12 volunteers assigned to 4 roles ✓"
```

### Analytics Agent

```
Reads:  all state keys (read-only)
        │
        ▼
Computes:
  schedule_generation_time_ms   ← from agent_tasks table
  conflict_resolution_rate      ← conflicts_resolved / detected
  email_delivery_rate           ← delivered / sent
  automation_rate               ← automated_tasks / total_tasks
  peak_parallel_agents          ← from Redis agent status history
  time_saved_vs_manual          ← formula from EVAL_METRICS.md
        │
        ▼
Writes: state["analytics_summary"]
Dashboard: Analytics tab metric cards animate in
Log: "analytics → Summary: 87% automation, ~4.8hrs saved ✓"
```

---

## 16. Error Handling & Recovery Flow

```
AGENT TASK FAILS (e.g., LLM API timeout)
        │
        ▼
Exception caught in agent_node() decorator
        │
        ├── Log: "agent_id → ✗ Failed: [plain English reason]"
        ├── state["agent_status"][agent_id] = "error"
        ├── Graph node: active color → red flash (conflict-flash)
        └── Retry counter: retries += 1
        │
        ▼
retries < max_retries (3)?
        │
       YES ──────────────────────────► Exponential backoff:
        │                               retry 1: wait 2s
        │                               retry 2: wait 4s
        │                               retry 3: wait 8s
       NO                                     │
        │                                     ▼
        ▼                              Log: "◌ Retrying (N/3)..."
permanently_failed                     Re-execute task
        │
        ├── Log: "✗ Agent failed after 3 retries — [reason]"
        ├── state["agent_status"][agent_id] = "error"
        ├── Dashboard: Red toast (stays until dismissed)
        ├── Topbar bell: red badge
        └── Agent Detail Drawer: error state + retry button

ORGANIZER SEES: "Email Agent failed: API rate limit.
                 Retry in 60s. [RETRY NOW] [VIEW DETAILS]"
```

---

## 17. Demo Scenario Flow

The exact 10-step flow designed for the Neurathon26 presentation:

```
STEP 1 ─ Event Creation (0:00–0:30)
  Organizer opens dashboard → clicks [CREATE EVENT]
  Fills: "TechSummit 2026", Mar 15, IIT Convention Centre
  Adds 5 sessions, 4 rooms → clicks [CREATE EVENT →]
  → Toast: "TechSummit 2026 created" ✓

STEP 2 ─ Participant Upload (0:30–1:00)
  Organizer clicks [UPLOAD CSV]
  Drags participants.csv (342 rows)
  Preview shows: 280 attendees, 12 speakers, 50 volunteers
  Clicks [CONFIRM & IMPORT →]
  → Metrics: "342 Participants" counter animates

STEP 3 ─ Swarm Activation (1:00–1:30)
  Organizer clicks [RUN SWARM ▶]
  → All 6 nodes light up (80ms stagger)
  → Edges draw in one by one

STEP 4 ─ Schedule Generated (1:30–2:00)
  Scheduler node pulses fast → Gantt populates
  → Log: "scheduler → ✓ Schedule: 8 sessions (1.2s)"
  → Schedule tab shows Gantt with all sessions

STEP 5 ─ Social + Volunteer (2:00–2:30)
  Social node + Volunteer node activate simultaneously
  → 5 post cards appear in Social Queue
  → Volunteer assignments logged

STEP 6 ─ Approval + Email Send (2:30–3:15)
  Amber approval cards appear
  Organizer previews email → approves
  → Email Agent: "342/342 sent ✓"

STEP 7 ─ Conflict Introduction (3:15–3:30)
  Organizer clicks [⚡ ADD CONFLICT]
  Selects: "Speaker cancellation — Bob Chen"
  Clicks [INJECT ⚡]
  → Gantt flashes red, graph node shakes

STEP 8 ─ Auto-Resolution (3:30–3:50)
  800ms pause → "Resolving..."
  → Gantt bar slides to new position
  → Log: "scheduler → ✓ RESOLVED: Session → Room B · 15:30"
  → Green ripple from Scheduler node

STEP 9 ─ Auto-Notification (3:50–4:05)
  Email Agent activates automatically (no organizer action)
  → Log: "email → ◌ Notifying 12 participants..."
  → Log: "email → ✓ 12/12 sent"
  → Toast: "Conflict resolved. 12 participants notified." ✓

STEP 10 ─ Full Review (4:05–4:30)
  Organizer opens Activity Log
  → 25+ entries visible
  → Analytics tab: "87% automation · ~4.8hrs saved"
  → Risk flag: "1 HIGH: volunteer coverage"
  → All nodes idle

TOTAL DEMO TIME: ~4:30
KEY HIGHLIGHT: Steps 7–9 required ZERO organizer action after
               conflict injection — pure autonomous resolution.
```

---

## 18. Agent Identity & Responsibility Map

Complete reference of all 8 agents with their flows and colors:

```
┌─────────────────────────────────────────────────────────────────────┐
│  AGENT              COLOR      PRIMARY FLOW         TRIGGERS        │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  ⬡ Scheduler        #00E5FF   Generate schedule     Event created   │
│    Agent            CYAN      Detect conflicts      Session changed │
│                               Resolve conflicts      Constraint mod  │
│                               Trigger Email Agent                   │
│                                                                     │
├─────────────────────────────────────────────────────────────────────┤
│  ⬡ Email            #A855F7   Personalize emails    Approval gate   │
│    Agent            VIOLET    Segment recipients    Conflict resolved│
│                               Send via Resend        Schedule change │
│                               Log delivery                          │
│                                                                     │
├─────────────────────────────────────────────────────────────────────┤
│  ⬡ Social           #3B82F6   Generate 5 posts      Schedule done   │
│    Media Agent      BLUE      Optimize post times   Organizer prompt│
│                               Create campaign cal.                  │
│                               Queue for approval                    │
│                                                                     │
├─────────────────────────────────────────────────────────────────────┤
│  ⬡ Volunteer        #10B981   Assign volunteers     Schedule done   │
│    Agent            EMERALD   Match to roles        CSV uploaded     │
│                               Send confirmations                    │
│                                                                     │
├─────────────────────────────────────────────────────────────────────┤
│  ⬡ Risk             #F59E0B   Scan 5 risk types     After email     │
│    Agent            AMBER     Score severity         Periodic check  │
│                               Surface to dashboard                  │
│                               Suggest actions                       │
│                                                                     │
├─────────────────────────────────────────────────────────────────────┤
│  ⬡ Analytics        #F472B6   Aggregate metrics     After risk      │
│    Agent            PINK      Compute time saved    Swarm complete  │
│                               Populate analytics tab               │
│                                                                     │
├─────────────────────────────────────────────────────────────────────┤
│  ⬡ Speaker Coord.   #94A3B8   Send reminders        Schedule done   │
│    Agent            SLATE     Track confirmations   48hrs before    │
│                               Flag unconfirmed                      │
│                                                                     │
├─────────────────────────────────────────────────────────────────────┤
│  ⬡ Venue Optim.     #818CF8   Allocate rooms        Sessions defined│
│    Agent            INDIGO    Check overflow        Attendance upd.  │
│                               Suggest reallocation                  │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘

TOTAL AGENTS: 8  (3 required baseline + 5 innovation)
JUDGING IMPACT: +20pts Open Innovation category
```

---

*SYSTEM_FLOW.md v2.0 — Event Logistics Swarm | Neurathon26 Grand Finale*
*Theme: SWARM-V4-NEURAL*
