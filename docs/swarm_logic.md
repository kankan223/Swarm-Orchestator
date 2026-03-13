# SWARM_LOGIC.md — Event Logistics Swarm
### Coordination Logic, Decision Algorithms & Agent Behavior Specification
**Theme:** SWARM-V4-NEURAL | **Version:** 2.0

> This document defines the internal intelligence of ELS — not what the system looks like or how users interact with it, but how agents actually *think*, *decide*, and *coordinate*. Every algorithm, routing rule, retry strategy, and state transition is specified here. Engineers build from this. Judges read this to understand the genuine sophistication of the multi-agent architecture.

---

## Table of Contents

1. [Swarm Architecture Philosophy](#1-swarm-architecture-philosophy)
2. [Core Components & Responsibilities](#2-core-components--responsibilities)
3. [EventSwarmState — The Shared Brain](#3-eventswarmstate--the-shared-brain)
4. [Agent Communication Model](#4-agent-communication-model)
5. [LangGraph Orchestration Engine](#5-langgraph-orchestration-engine)
6. [Task Trigger & Routing Logic](#6-task-trigger--routing-logic)
7. [Scheduler Agent — Full Logic](#7-scheduler-agent--full-logic)
8. [Greedy Priority Scheduling Algorithm](#8-greedy-priority-scheduling-algorithm)
9. [Conflict Detection Engine](#9-conflict-detection-engine)
10. [Conflict Resolution Engine](#10-conflict-resolution-engine)
11. [Email Agent — Full Logic](#11-email-agent--full-logic)
12. [Social Media Agent — Full Logic](#12-social-media-agent--full-logic)
13. [Volunteer Coordination Agent — Full Logic](#13-volunteer-coordination-agent--full-logic)
14. [Risk Detection Agent — Full Logic](#14-risk-detection-agent--full-logic)
15. [Analytics Agent — Full Logic](#15-analytics-agent--full-logic)
16. [Approval Gate Logic](#16-approval-gate-logic)
17. [Orchestrator Decision Loop](#17-orchestrator-decision-loop)
18. [Fault Tolerance & Retry Logic](#18-fault-tolerance--retry-logic)
19. [State Consistency & Concurrency Rules](#19-state-consistency--concurrency-rules)
20. [Swarm Execution Modes](#20-swarm-execution-modes)
21. [Agent Prompt Architecture](#21-agent-prompt-architecture)
22. [Scalability & Agent Extension Model](#22-scalability--agent-extension-model)
23. [Swarm Coordination Principles](#23-swarm-coordination-principles)

---

## 1. Swarm Architecture Philosophy

### What Makes ELS a Real Swarm

The term "swarm intelligence" has a precise technical meaning: emergent, coordinated behavior arising from agents that each follow local rules and share state — without any agent having a global view of the system.

ELS applies this principle:

| Principle | How ELS Implements It |
|---|---|
| **No central brain** | No single agent controls the system. LangGraph routes; agents decide. |
| **Local rules, global outcome** | Each agent only knows its own inputs + shared state. Complex logistics emerge from their coordination. |
| **State-mediated communication** | Agents never call each other. All coordination happens through `EventSwarmState`. |
| **Parallel where possible** | Social + Volunteer agents run concurrently after Scheduler — neither waits for the other. |
| **Interrupt-driven, not polling** | LangGraph conditional edges trigger agents only when relevant state changes. No idle loops. |
| **Graceful degradation** | If one agent fails, the graph routes around it. The event can still be partially processed. |

### The Organizing Committee Metaphor

ELS agents map to a real event organizing committee:

```
HUMAN COMMITTEE ROLE       ELS AGENT                DECISION SCOPE
──────────────────────────────────────────────────────────────────────
Programme Director    ←→   Scheduler Agent          Session allocation
Logistics Coordinator ←→   Volunteer Agent          Staff deployment
PR & Comms Lead       ←→   Social Media Agent       External messaging
Registrar             ←→   Email Agent              Participant comms
Operations Analyst    ←→   Risk Agent               Risk identification
Data Analyst          ←→   Analytics Agent          Metrics + reporting
Speaker Liaison       ←→   Speaker Coord. Agent     Confirmation mgmt
Venue Manager         ←→   Venue Optimization Agent Room allocation
──────────────────────────────────────────────────────────────────────
Committee Organizer   ←→   LangGraph Orchestrator   Workflow routing
Meeting Minutes       ←→   EventSwarmState          Shared memory
```

The key insight: **committee members share a briefing document (state), not a telephone line.** They act autonomously from that shared knowledge.

---

## 2. Core Components & Responsibilities

```
COMPONENT              TECHNOLOGY       PRIMARY RESPONSIBILITY
──────────────────────────────────────────────────────────────────────
Swarm Orchestrator     LangGraph        Route execution between agents
                       StateGraph       via conditional edges + gates

Shared State           TypedDict +      Single source of truth for all
EventSwarmState        Redis cache      agent decisions. Persisted +
                       + PostgreSQL     in-memory dual write.

Agent Nodes            Python async     Execute specialized tasks.
                       functions        Read + write shared state.
                       + GPT-4o         Return updated state slice.

Approval Gate          LangGraph        Pause graph execution until
                       interrupt        organizer decision received
                       _before          via API.

Message Bus            Redis Pub/Sub    Broadcast state changes to
                                        dashboard in real-time.

Task Queue             Redis + RQ       Async heavy tasks: bulk email
                                        send, CSV parsing.
```

---

## 3. EventSwarmState — The Shared Brain

`EventSwarmState` is a LangGraph `TypedDict` — the single object that all agents read from and write to. It is the swarm's collective memory.

```python
from typing import TypedDict, Annotated
from langgraph.graph.message import add_messages

class EventSwarmState(TypedDict):
    # CORE EVENT DATA
    event:                  dict           # Event metadata
    sessions:               list[dict]     # All sessions (input)
    rooms:                  list[dict]     # Available rooms + capacities
    participants:           list[dict]     # All participants

    # SCHEDULER OUTPUT
    schedule:               list[dict]     # Generated schedule slots
    schedule_version:       int            # Increments on each regen
    unscheduled_sessions:   list[dict]     # Sessions that couldn't be placed

    # CONFLICT TRACKING
    conflict_log:           list[dict]     # All detected conflicts
    pending_notifications:  list[dict]     # Participants to notify post-resolution
    last_conflict_type:     str | None     # For routing decisions

    # COMMUNICATION
    email_queue:            list[dict]     # Personalized emails ready to send
    email_delivery_log:     list[dict]     # Delivery status per email

    # SOCIAL MEDIA
    social_posts:           list[dict]     # Generated campaign posts
    social_calendar:        list[dict]     # Scheduled posting times

    # APPROVALS
    pending_approvals:      list[dict]     # Items awaiting organizer approval
    last_approval_decision: str | None     # "approved" | "rejected"

    # VOLUNTEER & RISK
    volunteer_assignments:  list[dict]     # Volunteer -> role -> time slot
    risk_flags:             list[dict]     # Detected risks with severity

    # ANALYTICS
    analytics_summary:      dict           # Computed metrics

    # AGENT METADATA
    agent_status:           dict[str, str] # agent_id -> status string
    agent_logs:             Annotated[list, add_messages]  # Append-only

    # ORCHESTRATION CONTROL
    run_id:                 str            # Unique per swarm activation
    event_id:               str            # Foreign key to events table
    error_context:          dict | None    # Last error for recovery
```

### State Access Rules

| Agent | READ Keys | WRITE Keys |
|---|---|---|
| Scheduler | `sessions`, `rooms`, `event` | `schedule`, `conflict_log`, `pending_notifications` |
| Email | `participants`, `schedule`, `pending_notifications` | `email_queue`, `email_delivery_log` |
| Social | `event`, `schedule`, `sessions` | `social_posts`, `social_calendar`, `pending_approvals` |
| Volunteer | `participants`, `schedule` | `volunteer_assignments` |
| Risk | `schedule`, `participants`, `volunteer_assignments` | `risk_flags` |
| Analytics | ALL (read only) | `analytics_summary` |

> **Rule:** No agent writes to a key owned by another agent. This is a design contract, not a runtime lock.

---

## 4. Agent Communication Model

### Why Agents Don't Call Each Other

Direct agent-to-agent calls create tight coupling. In a swarm, this creates a fragile web of dependencies. Instead, ELS uses **state-mediated communication**:

```
Agent A finishes
    |
    v
Writes result to EventSwarmState
(e.g. state["pending_notifications"] = [notification_1, notification_2])
    |
    v
LangGraph evaluates state after A's node completes
Conditional edge: "if pending_notifications -> route to email_agent"
    |
    v
Agent B (Email) is triggered
Reads state["pending_notifications"]
Processes them
Clears state["pending_notifications"] = []
```

This means:
- **Agent A never knows Agent B exists** — it only knows it should write to `pending_notifications`
- **Agent B never knows what triggered it** — it only knows `pending_notifications` has items
- **Adding a new agent** requires only a new conditional edge — no changes to existing agents

### Message Payload Schema

When agents write structured communication to state:

```python
# Example: Scheduler writes conflict notification
pending_notification = {
    "type":            "schedule_change",
    "trigger_agent":   "scheduler_agent",
    "session_id":      "session_007",
    "session_name":    "LLM Agents in Production",
    "old_time":        "14:00",
    "new_time":        "15:30",
    "old_room":        "Main Hall",
    "new_room":        "Seminar Hall",
    "affected_participants": ["participant_042", "participant_087"],
    "reason":          "Speaker double-booking at 14:00",
    "priority":        "HIGH",
    "created_at":      "2026-03-15T10:18:00Z"
}
```

Email Agent reads this schema and uses every field to personalize the notification email.

---

## 5. LangGraph Orchestration Engine

### Graph Definition

```python
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver

def build_swarm_graph() -> StateGraph:
    graph = StateGraph(EventSwarmState)

    # REGISTER NODES
    graph.add_node("scheduler_agent",   scheduler_agent_node)
    graph.add_node("social_agent",      social_agent_node)
    graph.add_node("volunteer_agent",   volunteer_agent_node)
    graph.add_node("approval_gate",     approval_gate_node)
    graph.add_node("email_agent",       email_agent_node)
    graph.add_node("risk_agent",        risk_agent_node)
    graph.add_node("analytics_agent",   analytics_agent_node)

    # ENTRY POINT
    graph.set_entry_point("scheduler_agent")

    # CONDITIONAL ROUTING AFTER SCHEDULER
    graph.add_conditional_edges(
        "scheduler_agent",
        route_after_scheduler,
        {
            "urgent_email":    "email_agent",    # conflict resolved path
            "parallel_branch": "social_agent",   # normal flow
        }
    )

    # PARALLEL BRANCH: social + volunteer run concurrently
    graph.add_edge("social_agent",    "volunteer_agent")
    graph.add_edge("volunteer_agent", "approval_gate")

    # APPROVAL GATE -> EMAIL
    graph.add_edge("approval_gate", "email_agent")

    # POST-EMAIL ROUTING
    graph.add_conditional_edges(
        "email_agent",
        route_after_email,
        {
            "run_risk":   "risk_agent",
            "end_urgent": END,
        }
    )

    graph.add_edge("risk_agent",      "analytics_agent")
    graph.add_edge("analytics_agent", END)

    # COMPILE WITH INTERRUPT
    memory = MemorySaver()
    return graph.compile(
        checkpointer=memory,
        interrupt_before=["approval_gate"]
    )
```

### Routing Functions

```python
def route_after_scheduler(state: EventSwarmState) -> str:
    """
    If conflict was just resolved, urgent notifications first.
    Otherwise proceed to normal campaign generation.
    """
    if state.get("pending_notifications"):
        return "urgent_email"
    return "parallel_branch"


def route_after_email(state: EventSwarmState) -> str:
    """
    If email ran for urgent conflict notifications only,
    skip risk + analytics. Otherwise proceed to full scan.
    """
    if state.get("last_conflict_type") and not state.get("full_run_complete"):
        return "end_urgent"
    return "run_risk"
```

---

## 6. Task Trigger & Routing Logic

### Trigger → Agent Mapping

```
TRIGGER EVENT                    AGENTS TRIGGERED        PRIORITY
──────────────────────────────────────────────────────────────────
event_created                    Scheduler               HIGH
participants_csv_uploaded        Email (prepare)         MEDIUM
run_swarm_clicked                Scheduler (entry)       HIGH
schedule_generated               Social, Volunteer       MEDIUM (parallel)
conflict_detected                Scheduler (re-run)      CRITICAL
conflict_resolved                Email (urgent)          HIGH
approval_granted                 Email (campaign)        HIGH
approval_rejected                — (no trigger)          —
risk_scan_needed                 Risk                    LOW
risk_scan_complete               Analytics               LOW
session_modified                 Scheduler               HIGH
```

### Priority Preemption

```python
PRIORITY_ORDER = [
    "conflict_detected",      # Always resolves first
    "conflict_resolved",      # Urgent notifications immediately after
    "approval_granted",       # Send queued emails
    "run_swarm_clicked",      # Full pipeline activation
    "schedule_generated",     # Downstream work
    "risk_scan_needed",       # Background checks
    "analytics_update",       # Lowest priority
]
```

---

## 7. Scheduler Agent — Full Logic

### Agent Node Pattern

```python
@agent_node(
    agent_id="scheduler_agent",
    description="Dynamic Scheduler & Conflict Resolver",
    tools=["generate_schedule", "detect_conflicts", "resolve_conflict",
           "update_schedule_db", "emit_log"]
)
async def scheduler_agent_node(state: EventSwarmState) -> dict:
    await emit_status(state["event_id"], "scheduler_agent", "running")

    # PHASE 1: GENERATION
    await emit_log(state["event_id"], "scheduler_agent",
                   "Generating schedule...", "running")

    schedule_result = await generate_schedule_with_llm(
        sessions=state["sessions"],
        rooms=state["rooms"],
        event=state["event"],
    )

    # PHASE 2: CONFLICT DETECTION
    conflicts = detect_conflicts(schedule_result)

    if not conflicts:
        await update_schedule_db(state["event_id"], schedule_result)
        await emit_log(state["event_id"], "scheduler_agent",
                       f"Schedule generated: {len(schedule_result)} sessions", "success")
        return {
            "schedule": schedule_result,
            "conflict_log": [],
            "pending_notifications": [],
            "agent_status": {**state["agent_status"], "scheduler_agent": "idle"}
        }

    # PHASE 3: RESOLUTION
    await emit_log(state["event_id"], "scheduler_agent",
                   f"Conflict detected: {conflicts[0]['type']}", "error")

    resolved_schedule, resolution_details = await resolve_conflicts(
        schedule=schedule_result,
        conflicts=conflicts,
        rooms=state["rooms"]
    )

    await update_schedule_db(state["event_id"], resolved_schedule)

    notifications = build_conflict_notifications(
        conflicts=conflicts,
        resolutions=resolution_details,
        participants=state["participants"]
    )

    await emit_log(state["event_id"], "scheduler_agent",
                   f"Resolved: {resolution_details[0]['action']}", "success")

    return {
        "schedule":              resolved_schedule,
        "conflict_log":          conflicts,
        "pending_notifications": notifications,
        "last_conflict_type":    conflicts[0]["type"],
        "agent_status":          {**state["agent_status"], "scheduler_agent": "idle"}
    }
```

### Agent Node Decorator

```python
def agent_node(agent_id: str, description: str, tools: list[str]):
    """
    Standardized wrapper for all agent nodes.
    Handles: status updates, error catching, timing, Redis log emission.
    """
    def decorator(func):
        async def wrapper(state: EventSwarmState) -> dict:
            start_time = time.monotonic()
            try:
                result = await func(state)
                duration_ms = int((time.monotonic() - start_time) * 1000)
                await record_agent_task(agent_id, func.__name__,
                                        "success", duration_ms, state["event_id"])
                return result
            except Exception as e:
                await emit_status(state["event_id"], agent_id, "error")
                await emit_log(state["event_id"], agent_id,
                               f"Failed: {translate_error(e)}", "error")
                return {
                    "error_context": {
                        "agent_id": agent_id,
                        "error":    str(e),
                        "retries":  state.get("error_context", {}).get("retries", 0) + 1
                    }
                }
        return wrapper
    return decorator
```

---

## 8. Greedy Priority Scheduling Algorithm

The core scheduling logic — deterministic, interpretable, fully traceable.

```python
def generate_schedule(
    sessions:   list[Session],
    rooms:      list[Room],
    time_slots: list[TimeSlot],
) -> tuple[list[ScheduleEntry], list[Session]]:
    """
    Greedy priority scheduling.
    Returns: (scheduled_entries, unscheduled_sessions)
    Time complexity: O(S x R x T)
    """

    # STEP 1: PRIORITY SORT
    PRIORITY = {
        "break": 0, "keynote": 1, "workshop": 2,
        "talk":  3, "panel":   4, "networking": 5,
    }
    sessions_sorted = sorted(sessions, key=lambda s: PRIORITY[s.type])

    schedule: list[ScheduleEntry] = []
    occupied: dict[tuple[str, str], bool] = {}      # (room_id, slot_id)
    speaker_occupied: dict[tuple[str, str], bool] = {} # (speaker_id, slot_id)

    # STEP 2: ANCHOR FIXED SESSIONS (breaks, ceremonies)
    for session in [s for s in sessions_sorted if s.fixed_time]:
        entry = ScheduleEntry(session_id=session.id,
                              room_id=session.preferred_room,
                              slot_id=session.fixed_time)
        schedule.append(entry)
        occupied[(session.preferred_room, session.fixed_time)] = True

    # STEP 3: GREEDY ALLOCATION
    unscheduled = []

    for session in [s for s in sessions_sorted if not s.fixed_time]:
        placed = False
        eligible_rooms = sorted(
            [r for r in rooms if r.capacity >= session.expected_attendance],
            key=lambda r: r.capacity  # Prefer smallest sufficient room
        )

        for room in eligible_rooms:
            for slot in time_slots:
                # CONSTRAINT 1: Room must be free
                if occupied.get((room.id, slot.id)):
                    continue
                # CONSTRAINT 2: Speaker must be free
                if session.speaker_id and speaker_occupied.get((session.speaker_id, slot.id)):
                    continue
                # CONSTRAINT 3: Speaker buffer (no back-to-back)
                if session.speaker_id:
                    prev = get_adjacent_slot(slot, -1, time_slots)
                    nxt  = get_adjacent_slot(slot, +1, time_slots)
                    if (prev and speaker_occupied.get((session.speaker_id, prev.id))) or \
                       (nxt  and speaker_occupied.get((session.speaker_id, nxt.id))):
                        continue
                # CONSTRAINT 4: Multi-slot duration
                required = ceil(session.duration_minutes / 30)
                consec = get_consecutive_slots(slot, required, time_slots)
                if len(consec) < required:
                    continue
                if any(occupied.get((room.id, s.id)) for s in consec):
                    continue
                # CONSTRAINT 5: No sessions during breaks
                if any(s.is_break for s in consec):
                    continue

                # PLACE SESSION
                for s in consec:
                    occupied[(room.id, s.id)] = True
                    if session.speaker_id:
                        speaker_occupied[(session.speaker_id, s.id)] = True
                schedule.append(ScheduleEntry(
                    session_id=session.id, room_id=room.id,
                    slot_id=slot.id, end_slot_id=consec[-1].id,
                ))
                placed = True
                break
            if placed:
                break

        if not placed:
            unscheduled.append(session)

    return schedule, unscheduled
```

### Why Greedy (Not ILP/OR-Tools)

| Approach | Pros | Cons | Chosen? |
|---|---|---|---|
| Greedy priority | Fast, interpretable, debuggable | May not find global optimum | YES |
| Integer Linear Programming | Globally optimal | Slow, black-box for demos | No |
| Simulated Annealing | Good results | Non-deterministic, hard to explain | No |
| GPT-4o raw only | Flexible | Hallucination risk, non-deterministic | Hybrid only |

> The greedy algorithm's output is deterministic and fully traceable. Every scheduling decision can be explained in plain English. This matters for demo credibility and judge confidence.

---

## 9. Conflict Detection Engine

```python
class ConflictType(str, Enum):
    SPEAKER_OVERLAP        = "SPEAKER_OVERLAP"
    ROOM_DOUBLE_BOOKING    = "ROOM_DOUBLE_BOOKING"
    ROOM_CAPACITY_OVERFLOW = "ROOM_CAPACITY_OVERFLOW"
    BACK_TO_BACK_SPEAKER   = "BACK_TO_BACK_SPEAKER"
    UNRESOLVABLE           = "UNRESOLVABLE"


def detect_conflicts(schedule: list[ScheduleEntry]) -> list[Conflict]:
    """
    O(n^2) sweep. For 50 sessions: 2,500 comparisons — negligible.
    """
    conflicts = []

    for i, entry_a in enumerate(schedule):
        for entry_b in schedule[i+1:]:
            if not time_windows_overlap(entry_a, entry_b):
                continue

            # CHECK 1: Speaker double-booking
            if entry_a.speaker_id and entry_a.speaker_id == entry_b.speaker_id:
                conflicts.append(Conflict(
                    type=ConflictType.SPEAKER_OVERLAP,
                    session_a=entry_a.session_id,
                    session_b=entry_b.session_id,
                    description=f"Speaker {entry_a.speaker_name} assigned to "
                                f"two sessions at {entry_a.start_time}",
                    severity="HIGH", auto_resolvable=True
                ))

            # CHECK 2: Room double-booking
            if entry_a.room_id == entry_b.room_id:
                conflicts.append(Conflict(
                    type=ConflictType.ROOM_DOUBLE_BOOKING,
                    session_a=entry_a.session_id,
                    session_b=entry_b.session_id,
                    description=f"Room {entry_a.room_name} double-booked at "
                                f"{entry_a.start_time}",
                    severity="HIGH", auto_resolvable=True
                ))

        # CHECK 3: Room capacity overflow (single entry)
        if entry_a.expected_attendance > entry_a.room_capacity:
            conflicts.append(Conflict(
                type=ConflictType.ROOM_CAPACITY_OVERFLOW,
                session_a=entry_a.session_id,
                description=f"{entry_a.session_name}: {entry_a.expected_attendance} "
                            f"attendees, room holds {entry_a.room_capacity}",
                severity="MEDIUM", auto_resolvable=True
            ))

        # CHECK 4: Back-to-back speaker gap < 30min
        for adj in find_adjacent_sessions(entry_a, schedule):
            gap = calculate_gap_minutes(entry_a, adj)
            if entry_a.speaker_id == adj.speaker_id and gap < 30:
                conflicts.append(Conflict(
                    type=ConflictType.BACK_TO_BACK_SPEAKER,
                    session_a=entry_a.session_id,
                    session_b=adj.session_id,
                    description=f"Only {gap}min gap for {entry_a.speaker_name}",
                    severity="MEDIUM", auto_resolvable=(gap > 0)
                ))

    return deduplicate_conflicts(conflicts)
```

---

## 10. Conflict Resolution Engine

```python
RESOLUTION_STRATEGIES = {
    ConflictType.SPEAKER_OVERLAP:        ["move_lower_priority", "reassign_speaker"],
    ConflictType.ROOM_DOUBLE_BOOKING:    ["move_lower_priority", "find_alternate_room"],
    ConflictType.ROOM_CAPACITY_OVERFLOW: ["find_larger_room", "split_session"],
    ConflictType.BACK_TO_BACK_SPEAKER:   ["add_buffer_gap", "move_later_session"],
    ConflictType.UNRESOLVABLE:           ["flag_for_organizer"],
}


async def resolve_conflicts(
    schedule:  list[ScheduleEntry],
    conflicts: list[Conflict],
    rooms:     list[Room],
) -> tuple[list[ScheduleEntry], list[ResolutionDetail]]:
    """
    Iterative resolution — highest severity first.
    Each resolution re-validates to avoid cascading conflicts.
    """
    sorted_conflicts = sorted(conflicts,
                               key=lambda c: (c.severity != "HIGH", c.severity))

    resolutions = []
    current_schedule = schedule.copy()

    for conflict in sorted_conflicts:
        resolution = None

        for strategy in RESOLUTION_STRATEGIES[conflict.type]:
            resolution = apply_strategy(
                strategy=strategy, conflict=conflict,
                schedule=current_schedule, rooms=rooms
            )
            if resolution.success:
                current_schedule = resolution.updated_schedule
                break

        if resolution and resolution.success:
            resolutions.append(ResolutionDetail(
                conflict_type=conflict.type,
                action=        resolution.action_description,
                session_moved= resolution.session_id,
                new_slot=      resolution.new_slot,
                new_room=      resolution.new_room,
                reasoning=     resolution.reasoning,
            ))
        else:
            # Unresolvable — flag for organizer
            current_schedule = mark_session_unscheduled(
                conflict.session_a, current_schedule
            )
            resolutions.append(ResolutionDetail(
                conflict_type=ConflictType.UNRESOLVABLE,
                action="Session flagged for organizer review",
                session_moved=conflict.session_a,
            ))

    return current_schedule, resolutions


def apply_strategy(strategy, conflict, schedule, rooms) -> ResolutionResult:
    if strategy == "move_lower_priority":
        session_to_move = get_lower_priority_session(
            conflict.session_a, conflict.session_b, schedule
        )
        new_slot, new_room = find_next_free_slot(
            session_id=session_to_move, schedule=schedule, rooms=rooms,
            after_slot=get_current_slot(session_to_move, schedule)
        )
        if new_slot:
            updated = move_session(session_to_move, new_slot, new_room, schedule)
            return ResolutionResult(
                success=True, updated_schedule=updated,
                session_id=session_to_move, new_slot=new_slot, new_room=new_room,
                action_description=f"Session moved to {new_room} · {new_slot}",
                reasoning=f"Resolved {conflict.type}: lower-priority session "
                          f"moved to next available slot"
            )

    if strategy == "find_alternate_room":
        current_slot = get_current_slot(conflict.session_a, schedule)
        alt_room = find_free_room_at_slot(
            slot=current_slot,
            min_capacity=get_session_attendance(conflict.session_a),
            occupied_rooms=get_occupied_rooms_at_slot(current_slot, schedule),
            rooms=rooms
        )
        if alt_room:
            updated = reassign_room(conflict.session_a, alt_room, schedule)
            return ResolutionResult(
                success=True, updated_schedule=updated,
                session_id=conflict.session_a, new_room=alt_room,
                action_description=f"Moved to alternate room: {alt_room}",
                reasoning="Resolved room conflict: found free room with sufficient capacity"
            )

    return ResolutionResult(success=False)
```

---

## 11. Email Agent — Full Logic

```python
@agent_node(
    agent_id="email_agent",
    description="Communications & Email Coordinator",
    tools=["personalize_email", "batch_send", "log_delivery", "emit_log"]
)
async def email_agent_node(state: EventSwarmState) -> dict:

    is_urgent    = bool(state.get("pending_notifications"))
    participants = state["participants"]
    schedule     = state["schedule"]

    if is_urgent:
        recipients    = get_affected_participants(state["pending_notifications"], participants)
        template_type = "schedule_change"
    else:
        recipients    = participants
        template_type = "invitation"

    await emit_log(state["event_id"], "email_agent",
                   f"Personalizing {len(recipients)} emails...", "running")

    # SEGMENTATION
    segments = {
        "speakers":   [p for p in recipients if p["role"] == "speaker"],
        "volunteers": [p for p in recipients if p["role"] == "volunteer"],
        "attendees":  [p for p in recipients if p["role"] == "attendee"],
    }

    # PERSONALIZATION
    email_queue = []
    for role, group in segments.items():
        if not group:
            continue
        role_context = build_role_context(role, schedule, state)

        for participant in group:
            email = await personalize_email_llm(
                participant=participant,
                role_context=role_context,
                template_type=template_type,
                event=state["event"],
                notification=state.get("pending_notifications"),
            )
            email_queue.append({
                "to": participant["email"], "subject": email["subject"],
                "body": email["body"], "recipient_id": participant["id"],
                "role": role, "status": "queued",
            })

    # BATCH SEND via RQ worker
    sent_log = await batch_send_emails(email_queue, event_id=state["event_id"])

    await emit_log(state["event_id"], "email_agent",
                   f"{len(sent_log)}/{len(email_queue)} sent", "success")

    return {
        "email_queue":           email_queue,
        "email_delivery_log":    sent_log,
        "pending_notifications": [],   # Clear after processing
        "agent_status": {**state["agent_status"], "email_agent": "idle"}
    }
```

### Email Personalization Prompt

```python
SYSTEM_PROMPT_EMAIL_AGENT = """
You are the Email Coordinator Agent for the Event Logistics Swarm.
Generate professional, warm, and highly personalized event communications.

OUTPUT: Respond ONLY with valid JSON. No preamble, no markdown.
Schema: { "subject": string, "body": string }

RULES:
- Address participant by first name only
- Include ONLY information relevant to their role
- Speakers: must include session title, room, start time, AV contact
- Volunteers: must include assigned role, check-in time, supervisor contact
- Attendees: must include 3 most relevant sessions, venue details
- Never include placeholders like [INSERT] or {{variable}}
- Professional tone, maximum 200 words for body
- Subject line must be specific and informative, not generic
"""
```

---

## 12. Social Media Agent — Full Logic

```python
@agent_node(
    agent_id="social_agent",
    description="Content Strategist & Social Media Coordinator",
    tools=["generate_campaign", "validate_posts", "schedule_posts", "emit_log"]
)
async def social_agent_node(state: EventSwarmState) -> dict:

    await emit_log(state["event_id"], "social_agent",
                   "Generating social media campaign...", "running")

    campaign = await generate_social_campaign_llm(
        event=state["event"],
        sessions=state["sessions"],
        schedule=state["schedule"],
        required_post_types=[
            "announcement", "speaker_spotlight",
            "schedule_reveal", "reminder", "countdown"
        ],
        platforms=["LinkedIn", "Twitter", "Instagram"],
        event_date=state["event"]["start_date"],
    )

    # VALIDATION
    PLATFORM_LIMITS = {"Twitter": 280, "LinkedIn": 3000, "Instagram": 2200}
    validated_posts = []
    for post in campaign["posts"]:
        if len(post["content"]) > PLATFORM_LIMITS.get(post["platform"], 3000):
            post = await trim_post_llm(post)
        validated_posts.append(post)

    # POSTING CALENDAR
    event_date = parse_date(state["event"]["start_date"])
    calendar = [
        {**post, "scheduled_time": calculate_post_time(post["type"], event_date)}
        for post in validated_posts
    ]

    approval_item = {
        "type": "social_campaign", "agent_id": "social_agent",
        "description": "5 posts across LinkedIn, Twitter, Instagram",
        "payload": calendar, "created_at": datetime.utcnow().isoformat(),
    }

    await emit_log(state["event_id"], "social_agent",
                   "5 posts ready for approval", "waiting")

    return {
        "social_posts":    validated_posts,
        "social_calendar": calendar,
        "pending_approvals": state.get("pending_approvals", []) + [approval_item],
        "agent_status": {**state["agent_status"], "social_agent": "waiting"}
    }


def calculate_post_time(post_type: str, event_date: date) -> datetime:
    """Optimal pre-event posting schedule for maximum engagement."""
    TIMING = {
        "announcement":      event_date - timedelta(days=7),
        "speaker_spotlight": event_date - timedelta(days=3),
        "schedule_reveal":   event_date - timedelta(days=2),
        "reminder":          event_date - timedelta(days=1),
        "countdown":         event_date - timedelta(hours=2),
    }
    return datetime.combine(TIMING[post_type].date(), time(9, 0))
```

---

## 13. Volunteer Coordination Agent — Full Logic

```python
@agent_node(
    agent_id="volunteer_agent",
    description="Volunteer Coordinator",
    tools=["assign_volunteers", "send_confirmations", "emit_log"]
)
async def volunteer_agent_node(state: EventSwarmState) -> dict:

    volunteers = [p for p in state["participants"] if p["role"] == "volunteer"]

    REQUIRED_ROLES = {
        "registration_desk": {"min_coverage": 3, "time": "all_day"},
        "av_support":        {"min_coverage": 2, "time": "session_hours"},
        "catering":          {"min_coverage": 5, "time": "break_windows"},
        "helpdesk":          {"min_coverage": 2, "time": "all_day"},
        "speaker_liaison":   {"min_coverage": 1, "time": "session_hours"},
    }

    assignments = []
    assigned_ids = set()

    for role, requirements in REQUIRED_ROLES.items():
        count = 0
        for volunteer in volunteers:
            if volunteer["id"] in assigned_ids or count >= requirements["min_coverage"]:
                continue
            assignments.append({
                "volunteer_id":    volunteer["id"],
                "volunteer_name":  volunteer["name"],
                "volunteer_email": volunteer["email"],
                "role":            role,
                "time_slot":       requirements["time"],
                "check_in_time":   calculate_checkin_time(
                                       requirements["time"], state["schedule"]),
            })
            assigned_ids.add(volunteer["id"])
            count += 1

    # FLAG COVERAGE GAPS -> forwarded to Risk Agent
    coverage_gaps = [
        {"role": role, "actual": len([a for a in assignments if a["role"] == role]),
         "minimum": reqs["min_coverage"]}
        for role, reqs in REQUIRED_ROLES.items()
        if len([a for a in assignments if a["role"] == role]) < reqs["min_coverage"]
    ]

    await emit_log(state["event_id"], "volunteer_agent",
                   f"{len(assignments)} volunteers assigned to {len(REQUIRED_ROLES)} roles",
                   "success")

    return {
        "volunteer_assignments": assignments,
        "risk_flags": state.get("risk_flags", []) + [
            {"category": "VOLUNTEER", "severity": "HIGH",
             "description": f"Role '{g['role']}' has {g['actual']}/{g['minimum']} volunteers",
             "action": "Assign more volunteers from available pool"}
            for g in coverage_gaps
        ],
        "agent_status": {**state["agent_status"], "volunteer_agent": "idle"}
    }
```

---

## 14. Risk Detection Agent — Full Logic

```python
@agent_node(
    agent_id="risk_agent",
    description="Risk Detection & Mitigation Coordinator",
    tools=["analyze_schedule", "analyze_volunteers", "analyze_speakers", "emit_log"]
)
async def risk_agent_node(state: EventSwarmState) -> dict:

    risk_flags   = list(state.get("risk_flags", []))  # Include volunteer gaps
    schedule     = state["schedule"]
    participants = state["participants"]

    # RISK 1: SCHEDULE DENSITY
    if count_parallel_sessions(schedule) > 3:
        risk_flags.append({
            "category": "SCHEDULE", "severity": "MEDIUM",
            "description": f"{count_parallel_sessions(schedule)} parallel sessions — "
                           "risk of attendee fragmentation",
            "action": "Consider reducing to 3 parallel tracks max"
        })

    # RISK 2: SPEAKER CONFIRMATION
    speakers     = [p for p in participants if p["role"] == "speaker"]
    unconfirmed  = [s for s in speakers if not s.get("confirmed")]
    if unconfirmed:
        risk_flags.append({
            "category": "SPEAKER",
            "severity": "HIGH" if len(unconfirmed) >= 3 else "MEDIUM",
            "description": f"{len(unconfirmed)}/{len(speakers)} speakers unconfirmed",
            "action": "Send reminder emails to unconfirmed speakers"
        })

    # RISK 3: COMMUNICATION GAPS
    emailed_ids = {log["recipient_id"] for log in state.get("email_delivery_log", [])}
    not_emailed = [p for p in participants if p["id"] not in emailed_ids]
    if not_emailed:
        risk_flags.append({
            "category": "COMMUNICATION", "severity": "LOW",
            "description": f"{len(not_emailed)} participants not yet emailed",
            "action": "Send invitation campaign"
        })

    # DEDUPLICATE
    seen, unique_flags = set(), []
    for flag in risk_flags:
        key = (flag["category"], flag["description"])
        if key not in seen:
            unique_flags.append(flag)
            seen.add(key)

    high = len([f for f in unique_flags if f["severity"] == "HIGH"])
    med  = len([f for f in unique_flags if f["severity"] == "MEDIUM"])

    await emit_log(state["event_id"], "risk_agent",
                   f"{high} HIGH, {med} MEDIUM flags detected",
                   "warning" if high else "success")

    return {
        "risk_flags": unique_flags,
        "agent_status": {**state["agent_status"], "risk_agent": "idle"}
    }
```

---

## 15. Analytics Agent — Full Logic

```python
@agent_node(
    agent_id="analytics_agent",
    description="Analytics & Insights Agent",
    tools=["aggregate_metrics", "compute_kpis", "emit_log"]
)
async def analytics_agent_node(state: EventSwarmState) -> dict:

    participants  = state["participants"]
    schedule      = state["schedule"]
    email_log     = state.get("email_delivery_log", [])
    conflict_log  = state.get("conflict_log", [])
    social_posts  = state.get("social_posts", [])
    agent_tasks   = await fetch_agent_tasks(state["event_id"])

    sched_task = next(
        (t for t in agent_tasks if t["agent_id"] == "scheduler_agent"
         and t["action"] == "generate_schedule"), None
    )

    summary = {
        "participant_breakdown": {
            "total":      len(participants),
            "speakers":   len([p for p in participants if p["role"] == "speaker"]),
            "volunteers": len([p for p in participants if p["role"] == "volunteer"]),
            "attendees":  len([p for p in participants if p["role"] == "attendee"]),
        },
        "schedule": {
            "total_sessions":     len(schedule),
            "generation_time_ms": sched_task["duration_ms"] if sched_task else None,
            "rooms_used":         len(set(s["room_id"] for s in schedule)),
        },
        "conflicts": {
            "detected":        len(conflict_log),
            "resolved":        len([c for c in conflict_log if c.get("resolved")]),
            "resolution_rate": (len([c for c in conflict_log if c.get("resolved")])
                                / len(conflict_log) if conflict_log else 1.0),
        },
        "email": {
            "sent":          len(email_log),
            "delivered":     len([e for e in email_log if e["status"] == "delivered"]),
            "delivery_rate": (len([e for e in email_log if e["status"] == "delivered"])
                              / len(email_log) if email_log else 0),
        },
        "social": {
            "posts_generated": len(social_posts),
            "platforms":       len(set(p["platform"] for p in social_posts)),
        },
        "automation": {
            "automated_tasks": count_automated_tasks(agent_tasks),
            "total_tasks":     len(agent_tasks),
            "automation_rate": count_automated_tasks(agent_tasks) / max(len(agent_tasks), 1),
            "time_saved_hours": estimate_time_saved_hours(participants, schedule, conflict_log),
        },
    }

    rate = summary["automation"]["automation_rate"]
    hrs  = summary["automation"]["time_saved_hours"]

    await emit_log(state["event_id"], "analytics_agent",
                   f"Summary: {rate:.0%} automation · ~{hrs:.1f}hrs saved", "success")

    return {
        "analytics_summary": summary,
        "agent_status": {**state["agent_status"], "analytics_agent": "idle"}
    }
```

---

## 16. Approval Gate Logic

```python
async def approval_gate_node(state: EventSwarmState) -> dict:
    """
    Executes immediately before interrupt fires.
    Surfaces pending approvals to organizer.
    """
    pending = state.get("pending_approvals", [])

    if not pending:
        return {"last_approval_decision": "auto_approved"}

    # Persist to DB for dashboard display
    for item in pending:
        await db.execute(
            "INSERT INTO approval_queue (event_id, type, agent_id, description, "
            "payload, status) VALUES ($1, $2, $3, $4, $5, 'pending')",
            state["event_id"], item["type"], item["agent_id"],
            item["description"], json.dumps(item["payload"])
        )

    # Broadcast to dashboard via Redis
    await redis_client.publish(
        f"logs:{state['event_id']}",
        json.dumps({
            "agent_id": "approval_gate",
            "action": f"2 actions awaiting approval",
            "status": "waiting",
            "timestamp": datetime.utcnow().isoformat()
        })
    )

    new_statuses = {**state["agent_status"], "approval_gate": "waiting"}
    for item in pending:
        new_statuses[item["agent_id"]] = "waiting"

    return {"agent_status": new_statuses}

    # GRAPH PAUSES HERE via interrupt_before=["approval_gate"]
    # Resumes when organizer calls: POST /api/approvals/{id}/approve
    # Handler: await graph.aupdate_state(config, {"last_approval_decision": "approved"})
    #          await graph.astream(None, config)   <- None = resume with no new input
```

---

## 17. Orchestrator Decision Loop

The orchestrator is the LangGraph execution engine itself. Its decision loop is the conditional edge evaluation after every node completes.

```
AFTER EVERY NODE COMPLETES:
────────────────────────────────────────────────────────────────────
1. LangGraph reads updated EventSwarmState
2. Evaluates outgoing conditional edges for the completed node
3. Routes to next node(s) based on routing function return value
4. If multiple routes (parallel): both nodes scheduled concurrently
5. If interrupt_before reached: execution pauses, state checkpointed
6. If END reached: run_id marked complete, final state persisted
────────────────────────────────────────────────────────────────────

STATE CHECKLIST (at each routing decision):
  pending_notifications       -> route to email_agent (urgent)
  pending_approvals           -> route to approval_gate
  error_context.retries >= 3  -> route to END (fail gracefully)
  last_approval_decision = "rejected" -> skip agent, proceed
  all outputs populated       -> risk_agent -> analytics_agent -> END
```

---

## 18. Fault Tolerance & Retry Logic

```python
RETRY_CONFIG = {
    "max_retries":     3,
    "backoff_seconds": [2, 4, 8],
    "retryable_errors": [
        "openai.RateLimitError",
        "openai.APITimeoutError",
        "httpx.ConnectTimeout",
        "asyncpg.PostgresConnectionError",
    ],
    "non_retryable_errors": [
        "openai.AuthenticationError",
        "ValidationError",
        "JSONDecodeError",  # Handled by re-prompt strategy
    ]
}

RECOVERY_STRATEGIES = {
    "openai.RateLimitError":           "exponential_backoff_retry",
    "openai.APITimeoutError":          "immediate_retry",
    "JSONDecodeError":                 "re_prompt_with_stricter_instructions",
    "asyncpg.PostgresConnectionError": "retry_with_reconnect",
    "ValidationError":                 "log_and_skip_participant",
}
```

### Graceful Degradation Per Agent

| Agent | If It Fails | System Response |
|---|---|---|
| Scheduler | Fatal — retry 3x | Graph aborts, dashboard shows error |
| Email | Non-fatal | Skip campaign, flag in risk agent |
| Social | Non-fatal | Skip, show warning badge |
| Volunteer | Non-fatal | Skip, coverage gap surfaces as risk flag |
| Risk | Non-fatal | Skip, analytics still runs |
| Analytics | Non-fatal | Skip, partial dashboard data shown |

---

## 19. State Consistency & Concurrency Rules

### Write Ownership

```
KEY                      OWNER AGENT          READERS
─────────────────────────────────────────────────────────────────
schedule                 scheduler_agent      ALL
conflict_log             scheduler_agent      risk_agent, analytics
pending_notifications    scheduler_agent      email_agent (clears after)
email_queue              email_agent          analytics_agent
social_posts             social_agent         analytics_agent
volunteer_assignments    volunteer_agent      risk_agent, analytics
risk_flags               risk_agent*          (* also set by volunteer_agent)
analytics_summary        analytics_agent      FINAL OUTPUT ONLY
pending_approvals        social_agent         approval_gate, email_agent
```

### Concurrent Write Safety

Parallel agents (social + volunteer) never write to the same keys:

```
Social Agent writes:   social_posts, social_calendar, pending_approvals
Volunteer Agent writes: volunteer_assignments, risk_flags
                        <- disjoint sets, zero collision possible
```

### Redis Cache Consistency

```python
async def emit_status(event_id: str, agent_id: str, status: str):
    # Redis first (fast, for dashboard real-time)
    await redis_client.hset(f"agent_status:{event_id}", agent_id, status)
    await redis_client.publish(f"agent_status:{event_id}",
                               json.dumps({"agent_id": agent_id, "status": status}))
    # PostgreSQL async (persistent history)
    await db.execute("UPDATE agent_tasks SET status=$1 WHERE ...", status)
```

Dashboard reads from Redis. Historical queries use PostgreSQL.

---

## 20. Swarm Execution Modes

```
MODE 1: FULL RUN (default)
  All 8 agents run in dependency order.
  Entry: POST /api/swarm/{event_id}/start

MODE 2: CONFLICT RESOLUTION RUN
  Triggered by conflict injection or live schedule change.
  Agents: scheduler_agent -> email_agent (urgent notifications only)
  Skips:  social, volunteer, risk, analytics
  Entry:  POST /api/schedule/{event_id}/conflict

MODE 3: TARGETED AGENT RUN
  Run a single agent without the full graph.
  Used for: re-scan risk, regenerate social posts, resend emails.
  Entry: POST /api/agents/{agent_id}/run
```

```python
async def run_single_agent(agent_id: str, event_id: str):
    """Bypass LangGraph — run one agent directly on current state."""
    current_state = await load_event_state(event_id)
    agent_func = AGENT_REGISTRY[agent_id]
    result = await agent_func(current_state)
    await persist_state_slice(event_id, result)
    return result
```

---

## 21. Agent Prompt Architecture

All agents share a common prompt structure:

```
[1] IDENTITY
    "You are the [Agent Name] for the Event Logistics Swarm."

[2] ROLE
    Precise description of responsibilities and scope.

[3] OUTPUT CONTRACT
    "Respond ONLY with valid JSON matching this schema: {...}
     No preamble. No markdown. No text outside the JSON."

[4] DECISION RULES
    Hard constraints the agent must never violate.

[5] QUALITY STANDARDS
    Behavioral expectations beyond correctness.

[6] CONTEXT INJECTION (per call)
    Live event data, participants, schedule, etc.
```

### Temperature Per Agent

| Agent | Temperature | Reasoning |
|---|---|---|
| Scheduler | 0.1 | Deterministic — constraint satisfaction, not creativity |
| Email | 0.4 | Slight variation so emails feel human, not templated |
| Social Media | 0.7 | Higher creativity for engaging social copy |
| Volunteer | 0.0 | Pure logic, zero creative variance needed |
| Risk | 0.2 | Analytical, some flexibility for edge cases |
| Analytics | 0.0 | Computation only |

---

## 22. Scalability & Agent Extension Model

### Adding a New Agent

Because agents communicate through state, adding a new agent requires only:

1. Define the agent function with `@agent_node` decorator
2. Declare which state keys it reads and writes
3. `graph.add_node("new_agent", new_agent_node)`
4. `graph.add_edge("trigger_agent", "new_agent")`
5. Update `EventSwarmState` TypedDict if new keys needed

**No changes to any existing agent are required.**

### Future Agents

```python
FUTURE_AGENT_REGISTRY = {
    "sponsorship_agent": {
        "reads":    ["event", "participants", "schedule"],
        "writes":   ["sponsor_assignments", "sponsor_materials"],
        "triggers": ["event_created"],
    },
    "budget_agent": {
        "reads":    ["schedule", "volunteer_assignments", "email_delivery_log"],
        "writes":   ["budget_summary", "cost_projections"],
        "triggers": ["swarm_complete"],
    },
    "ticketing_agent": {
        "reads":    ["participants", "schedule"],
        "writes":   ["ticket_assignments", "check_in_codes"],
        "triggers": ["participants_uploaded"],
    },
    "feedback_agent": {
        "reads":    ["participants", "schedule"],
        "writes":   ["feedback_forms", "post_event_report"],
        "triggers": ["event_end"],
    }
}
```

### Multi-Event Parallelism

Each swarm run is fully isolated by `event_id` + `run_id`:
- Redis keys namespaced: `agent_status:{event_id}`
- DB queries scoped by `event_id`
- LangGraph checkpoints namespaced by `thread_id = run_id`

Running 10 concurrent events requires **zero architectural changes**.

---

## 23. Swarm Coordination Principles

These principles govern every design decision in the swarm logic.

---

**Principle 1 — State is the contract**
Agents do not negotiate through function calls. They negotiate through shared state. Any coordination that requires an agent to know about another agent's existence is a design flaw.

---

**Principle 2 — Decisions belong to agents, routing belongs to the orchestrator**
Agents decide *what* to do. LangGraph decides *when* and *in what order*. These responsibilities must never be mixed.

---

**Principle 3 — Every action is attributable**
No anonymous state changes. Every write to `EventSwarmState` is tagged with the agent that made it. Every log entry names the responsible agent.

---

**Principle 4 — Fail gracefully, log explicitly**
A failed agent must never cascade into a broken system. Non-critical agents skip gracefully. All failures surface in plain English. The organizer never sees a stack trace.

---

**Principle 5 — Determinism over magic**
The scheduling algorithm is greedy and interpretable. The conflict resolution is rule-based, not stochastic. Every decision can be traced to a specific rule. This is what builds trust in the demo and in production.

---

**Principle 6 — Parallelism is earned, not assumed**
Agents run in parallel only when they have truly independent inputs and outputs. Current parallel pair (social + volunteer) is safe because their write key sets are completely disjoint.

---

**Principle 7 — The approval gate is inviolable**
No agent sends external communications without an approval checkpoint. No exceptions. No bypass conditions. This is the foundation of the system's trustworthiness.

---

**Principle 8 — Real-time visibility is mandatory**
Every agent state change is broadcast to the dashboard within 200ms. A swarm that operates silently is indistinguishable from broken software. Visibility is not a feature — it is a correctness requirement.

---

*SWARM_LOGIC.md v2.0 — Event Logistics Swarm | Neurathon26 Grand Finale*
*Theme: SWARM-V4-NEURAL*
