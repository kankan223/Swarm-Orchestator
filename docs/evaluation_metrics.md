# EVALUATION_METRICS.md — Event Logistics Swarm
### Performance Measurement, Success Benchmarks & Demo Validation Framework
**Theme:** SWARM-V4-NEURAL | **Version:** 2.0

> This document defines every measurable signal used to evaluate whether the Event Logistics Swarm is working correctly, performing efficiently, and demonstrating genuine intelligence. Metrics are organized by system layer, with formulas, targets, collection methods, and dashboard visualization references.

---

## Table of Contents

1. [Evaluation Philosophy](#1-evaluation-philosophy)
2. [Metric Dimensions Overview](#2-metric-dimensions-overview)
3. [Scheduling Efficiency Metrics](#3-scheduling-efficiency-metrics)
4. [Conflict Detection & Resolution Metrics](#4-conflict-detection--resolution-metrics)
5. [Agent Coordination & Orchestration Metrics](#5-agent-coordination--orchestration-metrics)
6. [Automation Effectiveness Metrics](#6-automation-effectiveness-metrics)
7. [Communication Accuracy Metrics](#7-communication-accuracy-metrics)
8. [Social Media Content Metrics](#8-social-media-content-metrics)
9. [System Reliability Metrics](#9-system-reliability-metrics)
10. [User Experience Metrics](#10-user-experience-metrics)
11. [Swarm Intelligence Metrics](#11-swarm-intelligence-metrics)
12. [LLM Output Quality Metrics](#12-llm-output-quality-metrics)
13. [Hackathon Demo Evaluation Metrics](#13-hackathon-demo-evaluation-metrics)
14. [Judging Criteria Score Mapping](#14-judging-criteria-score-mapping)
15. [Metric Collection Implementation](#15-metric-collection-implementation)
16. [Dashboard Visualization Reference](#16-dashboard-visualization-reference)
17. [Long-Term Scaling Targets](#17-long-term-scaling-targets)
18. [Metrics Summary Table](#18-metrics-summary-table)

---

## 1. Evaluation Philosophy

### Why Metrics Matter for a Hackathon System

ELS is not just measured by "does it work" — it is measured by *how well it works*, *how visibly it works*, and *how convincingly it demonstrates multi-agent intelligence*. Each metric serves one of three purposes:

| Metric Purpose | What It Validates | Primary Audience |
|---|---|---|
| **Correctness** | The system produces accurate outputs | Engineering team |
| **Performance** | The system runs within acceptable speed and reliability bounds | Engineering + judges |
| **Intelligence** | The system demonstrates genuine autonomous coordination | Judges + organizers |

### The Three Evaluation Tiers

```
TIER 1 — CRITICAL (must pass)
  System cannot demo without these passing.
  Failure = broken prototype.

TIER 2 — COMPETITIVE (differentiators)
  These separate a good submission from a winning submission.
  Failure = reduced score, not disqualification.

TIER 3 — ASPIRATIONAL (innovation signals)
  These signal production-readiness and long-term vision.
  Passing = bonus impression on judges.
```

Every metric in this document is tagged with its tier.

---

## 2. Metric Dimensions Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│                    ELS EVALUATION DIMENSIONS                        │
│                                                                     │
│  ┌──────────────────┐   ┌──────────────────┐   ┌────────────────┐  │
│  │  SCHEDULING      │   │  AGENT COORD.    │   │  AUTOMATION    │  │
│  │  EFFICIENCY      │   │  & ORCHESTRATION │   │  EFFECTIVENESS │  │
│  │                  │   │                  │   │                │  │
│  │  • Gen. time     │   │  • Task latency  │   │  • Autom. rate │  │
│  │  • Optimality    │   │  • Handoff speed │   │  • Human freq. │  │
│  │  • Room util.    │   │  • Success rate  │   │  • Task coverage│  │
│  └──────────────────┘   └──────────────────┘   └────────────────┘  │
│                                                                     │
│  ┌──────────────────┐   ┌──────────────────┐   ┌────────────────┐  │
│  │  COMMUNICATION   │   │  SYSTEM          │   │  UX & DEMO     │  │
│  │  ACCURACY        │   │  RELIABILITY     │   │  PERFORMANCE   │  │
│  │                  │   │                  │   │                │  │
│  │  • Delivery rate │   │  • Uptime        │   │  • Setup time  │  │
│  │  • Personalizat. │   │  • Error rate    │   │  • Observ.     │  │
│  │  • Notif. delay  │   │  • Recovery time │   │  • Demo flow   │  │
│  └──────────────────┘   └──────────────────┘   └────────────────┘  │
│                                                                     │
│  ┌──────────────────┐   ┌──────────────────┐                       │
│  │  LLM OUTPUT      │   │  SWARM           │                       │
│  │  QUALITY         │   │  INTELLIGENCE    │                       │
│  │                  │   │                  │                       │
│  │  • Validity rate │   │  • Utilization   │                       │
│  │  • Coherence     │   │  • Parallelism   │                       │
│  │  • JSON accuracy │   │  • State sync    │                       │
│  └──────────────────┘   └──────────────────┘                       │
└─────────────────────────────────────────────────────────────────────┘
```

### Scoring Overview

| Dimension | Weight | Tier | Judging Criteria Mapping |
|---|---|---|---|
| Scheduling Efficiency | 12% | 1 | Baseline Functionality (25pts) |
| Conflict Detection & Resolution | 13% | 1 | Baseline Functionality (25pts) |
| Agent Coordination | 15% | 1 | Core Multi-Agent Implementation (25pts) |
| Automation Effectiveness | 10% | 1–2 | Core + Baseline (50pts) |
| Communication Accuracy | 10% | 1 | Baseline Functionality (25pts) |
| Social Media Content | 8% | 2 | Baseline + Innovation (45pts) |
| System Reliability | 10% | 1 | All categories |
| UX & Demo Performance | 12% | 2 | UI/UX (20pts) + Viability (10pts) |
| Swarm Intelligence | 10% | 2 | Core Multi-Agent (25pts) |
| LLM Output Quality | 10% | 2–3 | Innovation (20pts) |

---

## 3. Scheduling Efficiency Metrics

### 3.1 Schedule Generation Time

**Definition:** Elapsed time from when the Scheduler Agent receives event data to when a complete, valid schedule is written to the database.

**Formula:**
```
T_schedule = time(schedule_written_to_db) - time(scheduler_agent_triggered)
```

**Targets:**

| Sessions | Target | Acceptable | Failing |
|---|---|---|---|
| ≤ 10 sessions | < 1.5s | < 3s | > 5s |
| 11–30 sessions | < 3s | < 5s | > 8s |
| 31–50 sessions | < 5s | < 8s | > 12s |

**Tier:** 1 — Critical

**Collection:** `agent_tasks` table — `completed_at - created_at` where `agent_id = 'scheduler_agent'` and `action = 'generate_schedule'`

**Dashboard display:** Metric card in Agent Detail Drawer for Scheduler Agent — "Last schedule generated in X.Xs"

---

### 3.2 Schedule Optimality Score

**Definition:** Composite score measuring how well the generated schedule uses available resources.

**Sub-metrics:**

```
room_utilization    = assigned_sessions / (rooms × available_slots)
speaker_idle_time   = total_speaker_gap_minutes / total_session_minutes
priority_adherence  = correctly_prioritized_sessions / total_sessions
```

**Composite formula:**
```
optimality_score = (
    0.4 × room_utilization +
    0.3 × (1 - speaker_idle_time) +
    0.3 × priority_adherence
) × 100
```

**Target:** `≥ 80 / 100`

**Tier:** 2 — Competitive

---

### 3.3 Room Utilization Rate

**Definition:** Percentage of available room-hours that are filled with sessions.

**Formula:**
```
room_utilization = Σ(session_duration_per_room) / Σ(available_room_hours) × 100
```

**Target:** `≥ 70%` (leaving 30% buffer for breaks and transitions)

**Tier:** 2 — Competitive

---

### 3.4 Schedule Version Count

**Definition:** Number of times the schedule is regenerated per event (lower = better initial quality).

**Formula:**
```
version_count = COUNT(schedule_id) WHERE event_id = X
```

**Target:** `≤ 3 full regenerations per event`

**Tier:** 3 — Aspirational

---

## 4. Conflict Detection & Resolution Metrics

### 4.1 Conflict Detection Rate

**Definition:** Percentage of real conflicts that the system correctly identifies.

**Formula:**
```
detection_rate = conflicts_correctly_flagged / total_actual_conflicts × 100
```

**Target:** `100%` — every injected conflict must be detected during demo

**Tier:** 1 — Critical
> A missed conflict during the demo is a catastrophic failure. This metric must be 100% in demo conditions.

---

### 4.2 Conflict Resolution Success Rate

**Definition:** Percentage of detected conflicts that the system resolves automatically without human input.

**Formula:**
```
resolution_rate = conflicts_auto_resolved / conflicts_detected × 100
```

**Targets:**

| Conflict Type | Target |
|---|---|
| Speaker double-booking | 100% |
| Room capacity overflow | 100% |
| Room double-booking | 100% |
| Back-to-back speaker (<30min gap) | ≥ 90% |
| No valid slot found (unresolvable) | Flagged correctly, 100% |

**Overall target:** `≥ 90%`

**Tier:** 1 — Critical

---

### 4.3 Conflict Resolution Time

**Definition:** Elapsed time from conflict detection to revised schedule written to database.

**Formula:**
```
T_resolution = time(schedule_updated) - time(conflict_detected)
```

**Targets:**

| Severity | Target | Acceptable |
|---|---|---|
| Simple (room swap) | < 1.5s | < 3s |
| Moderate (time slot move) | < 3s | < 5s |
| Complex (cascading conflicts) | < 8s | < 12s |

**Demo target:** The visible "resolving..." pause should be **800ms–1500ms** — long enough to feel like genuine reasoning, fast enough to maintain demo momentum.

**Tier:** 1 — Critical

---

### 4.4 Downstream Notification Trigger Rate

**Definition:** Percentage of resolved conflicts that automatically trigger the Email Agent to notify affected participants.

**Formula:**
```
trigger_rate = conflicts_that_triggered_email / conflicts_resolved × 100
```

**Target:** `100%` — every resolution must trigger notifications

**Tier:** 1 — Critical
> This is the agent-to-agent communication that judges are specifically evaluating. It must work every time.

---

### 4.5 Schedule Stability Index

**Definition:** Measures how much the schedule changes after initial generation (lower disruption = better initial scheduling).

**Formula:**
```
stability = 1 - (sessions_moved / total_sessions)
```

**Target:** `≥ 0.85` (no more than 15% of sessions moved after initial generation)

**Tier:** 2 — Competitive

---

## 5. Agent Coordination & Orchestration Metrics

### 5.1 Agent-to-Agent Handoff Latency

**Definition:** Time elapsed between one agent completing its task and the next agent beginning its triggered task.

**Formula:**
```
handoff_latency = time(agent_B.task_started) - time(agent_A.task_completed)
```

**Key handoffs to measure:**

| Handoff | Target | Why It Matters |
|---|---|---|
| Scheduler → Email (on conflict) | < 500ms | Judges must see fast autonomous response |
| Scheduler → Social Agent | < 500ms | Parallel execution visible in graph |
| Approval Gate → Email Agent | < 200ms | Must feel instant after organizer approves |
| Risk Agent → Dashboard | < 300ms | Alert must appear in real-time |

**Overall target:** `< 1 second` for all handoffs

**Tier:** 1 — Critical

---

### 5.2 Shared State Synchronization Latency

**Definition:** Time between one agent updating the shared `EventSwarmState` and another agent reading the updated value.

**Formula:**
```
sync_latency = time(agent_B.reads_state) - time(agent_A.writes_state)
```

**Target:** `< 100ms` (Redis in-memory read/write)

**Tier:** 1 — Critical
> State synchronization is the foundation of multi-agent coordination. If this is slow, agents operate on stale data — producing the single most common class of multi-agent bugs.

---

### 5.3 Agent Task Success Rate

**Definition:** Percentage of agent tasks that complete without error.

**Formula:**
```
success_rate = successful_tasks / total_tasks × 100
```

**Per-agent targets:**

| Agent | Target | Notes |
|---|---|---|
| Scheduler Agent | ≥ 98% | Core system — must be highly reliable |
| Email Agent | ≥ 97% | LLM generation + API send — two failure points |
| Social Agent | ≥ 95% | LLM generation — occasional retry expected |
| Risk Agent | ≥ 99% | Read-only analysis — rarely fails |
| Volunteer Agent | ≥ 95% | Assignment logic |
| Analytics Agent | ≥ 98% | Read-only computation |

**Overall system target:** `≥ 95%`

**Tier:** 1 — Critical

---

### 5.4 Parallel Agent Execution Rate

**Definition:** Percentage of swarm runs where ≥ 2 agents are executing simultaneously.

**Formula:**
```
parallel_rate = runs_with_simultaneous_agents / total_runs × 100
```

**Target:** `≥ 80%` of runs should show ≥ 3 agents active simultaneously at some point

**Tier:** 2 — Competitive
> This is directly visible in the Swarm Graph — judges will observe whether multiple nodes are pulsing at once or if agents execute strictly sequentially.

---

### 5.5 Orchestration Graph Traversal Completeness

**Definition:** Percentage of LangGraph runs that reach the END node without aborting mid-graph.

**Formula:**
```
traversal_rate = complete_runs / total_runs × 100
```

**Target:** `≥ 99%`

**Tier:** 1 — Critical

---

### 5.6 Agent Retry Efficiency

**Definition:** Of tasks that require retries, what percentage succeed within the 3-retry budget.

**Formula:**
```
retry_success = tasks_recovered_within_3_retries / tasks_that_required_retry × 100
```

**Target:** `≥ 85%`

**Tier:** 2 — Competitive

---

## 6. Automation Effectiveness Metrics

### 6.1 Task Automation Rate

**Definition:** Percentage of total event management tasks completed by agents without human-initiated action.

**Categorized tasks:**

| Task | Automated By | Counts as Automated? |
|---|---|---|
| Schedule generation | Scheduler Agent | ✅ Yes |
| Conflict detection | Scheduler Agent | ✅ Yes |
| Conflict resolution | Scheduler Agent | ✅ Yes |
| Email drafting | Email Agent | ✅ Yes |
| Email personalization | Email Agent | ✅ Yes |
| Email sending (post-approval) | Email Agent | ✅ Yes |
| Social post generation | Social Agent | ✅ Yes |
| Risk flag generation | Risk Agent | ✅ Yes |
| Volunteer assignment | Volunteer Agent | ✅ Yes |
| Event creation | Organizer | ❌ Manual |
| CSV upload | Organizer | ❌ Manual |
| Email approval | Organizer | ❌ Manual (by design) |
| Social approval | Organizer | ❌ Manual (by design) |

**Formula:**
```
automation_rate = automated_tasks / (automated_tasks + manual_tasks) × 100
```

**Target:** `≥ 80%`

**Demo target:** For the 10-step demo scenario — 8 of 10 primary actions should be agent-executed.

**Tier:** 1 — Critical

---

### 6.2 Human Intervention Frequency

**Definition:** Number of unplanned human interventions per event workflow (excludes designed approval gates).

**Clarification:** Approval gates are NOT interventions — they are designed touch points. Interventions are: manual schedule edits, rejected AI outputs requiring redo, errors requiring organizer resolution.

**Formula:**
```
intervention_rate = unplanned_manual_actions / total_workflow_steps × 100
```

**Target:** `< 5%` (ideally 0% for a clean demo run)

**Tier:** 1 — Critical

---

### 6.3 Workflow End-to-End Completion Rate

**Definition:** Percentage of initiated event workflows that reach full completion (schedule + emails + social + notifications).

**Formula:**
```
completion_rate = fully_completed_workflows / initiated_workflows × 100
```

**Target:** `100%` for demo scenarios

**Tier:** 1 — Critical

---

### 6.4 Time Saved vs Manual Baseline

**Definition:** Estimated time an organizer would spend doing all ELS-automated tasks manually, versus actual time with ELS.

**Baseline estimates (manual):**

| Task | Manual Time |
|---|---|
| Building schedule for 8 sessions | ~45 minutes |
| Writing 342 personalized emails | ~3 hours |
| Resolving one speaker conflict + re-notifying | ~60 minutes |
| Creating social media campaign (5 posts) | ~30 minutes |
| **Total manual baseline** | **~5 hours** |

**ELS automated time (demo scenario):**

| Task | ELS Time |
|---|---|
| Schedule generation | ~2 seconds |
| Email batch generation + send | ~30 seconds |
| Conflict resolution + notification | ~3 seconds |
| Social media campaign | ~6 seconds |
| **Total with ELS** | **~45 seconds active time** |

**Formula:**
```
time_saved = manual_baseline_minutes - els_active_minutes
time_saved_percentage = time_saved / manual_baseline_minutes × 100
```

**Target:** `≥ 95% time reduction` for core tasks

**Tier:** 2 — Competitive (powerful demo talking point)

---

## 7. Communication Accuracy Metrics

### 7.1 Email Delivery Success Rate

**Definition:** Percentage of queued emails successfully delivered by the email API.

**Formula:**
```
delivery_rate = emails_delivered / emails_queued × 100
```

**Target:** `≥ 98%` (in sandbox mode: 100%)

**Tier:** 1 — Critical

---

### 7.2 Email Personalization Accuracy

**Definition:** Percentage of generated emails that correctly include participant-specific data.

**Validation checks per email:**
- Correct participant first name used (not "Dear Participant")
- Correct role-specific content (speaker gets session time, volunteer gets task)
- Correct session details for speakers (title, room, time)
- No placeholder text visible (`{{name}}`, `[INSERT]`, etc.)

**Formula:**
```
personalization_accuracy = emails_passing_all_checks / total_emails × 100
```

**Target:** `≥ 98%`

**Tier:** 1 — Critical

---

### 7.3 Schedule Change Notification Latency

**Definition:** Time between a schedule update being written to the database and the Email Agent beginning to send notifications to affected participants.

**Formula:**
```
notification_latency = time(email_agent_triggered) - time(schedule_updated_in_db)
```

**Target:** `< 2 seconds`

**Tier:** 1 — Critical
> This is the most visible agent-to-agent handoff in the demo. Judges watch the log panel. The entry "email → Notifying 12 participants" must appear within seconds of "scheduler → Conflict resolved."

---

### 7.4 Email Segmentation Accuracy

**Definition:** Percentage of participants who receive the correct email type for their role.

**Expected segmentation:**
- Speakers → session-specific email with room + time + AV requirements
- Attendees → general schedule highlights
- Volunteers → task assignment + check-in time

**Formula:**
```
segmentation_accuracy = correctly_segmented / total_recipients × 100
```

**Target:** `100%`

**Tier:** 1 — Critical

---

### 7.5 Email Template Coherence Score

**Definition:** LLM-evaluated quality of generated email body — measures whether it reads as professional and contextually accurate.

**Evaluation dimensions (scored 1–5 each):**
- Tone appropriateness (professional, warm, not robotic)
- Factual accuracy (all dates/times/venues correct)
- Completeness (all required information present)
- Personalization quality (feels addressed to individual, not mass)

**Formula:**
```
coherence_score = (tone + accuracy + completeness + personalization) / 20 × 100
```

**Target:** `≥ 80 / 100`

**Tier:** 2 — Competitive

---

## 8. Social Media Content Metrics

### 8.1 Content Generation Time

**Definition:** Elapsed time from Social Agent trigger to all 5 posts written to database.

**Formula:**
```
T_social = time(all_posts_written) - time(social_agent_triggered)
```

**Target:** `< 6 seconds` for full 5-post campaign

**Tier:** 1 — Critical

---

### 8.2 Post Type Coverage Rate

**Definition:** Percentage of required post types generated (announcement, speaker spotlight, schedule reveal, reminder, countdown).

**Formula:**
```
coverage_rate = post_types_generated / required_post_types × 100
```

**Target:** `100%` — all 5 required types present

**Tier:** 1 — Critical

---

### 8.3 Platform Distribution Score

**Definition:** Whether generated posts are distributed across multiple platforms (Twitter/X, LinkedIn, Instagram) rather than all targeting one platform.

**Formula:**
```
distribution_score = unique_platforms_used / 3 × 100
```

**Target:** `≥ 3 platforms used across 5 posts (100%)`

**Tier:** 2 — Competitive

---

### 8.4 Content Uniqueness Score

**Definition:** Percentage of posts that are meaningfully distinct from each other (no near-duplicates).

**Measurement:** Cosine similarity between post embeddings — posts with similarity > 0.85 are flagged as duplicates.

**Formula:**
```
uniqueness = posts_below_similarity_threshold / total_posts × 100
```

**Target:** `≥ 90%` (at most 1 near-duplicate pair in a 5-post campaign)

**Tier:** 2 — Competitive

---

### 8.5 Character Count Compliance

**Definition:** Percentage of posts that fall within platform character limits.

| Platform | Limit |
|---|---|
| Twitter/X | 280 characters |
| LinkedIn | 3,000 characters (target: < 1,500 for engagement) |
| Instagram | 2,200 characters |

**Formula:**
```
compliance_rate = posts_within_limit / total_posts × 100
```

**Target:** `100%`

**Tier:** 1 — Critical

---

## 9. System Reliability Metrics

### 9.1 System Uptime

**Definition:** Percentage of time during demo window that all system components (FastAPI, PostgreSQL, Redis, LangGraph) are operational.

**Formula:**
```
uptime = operational_time / total_demo_window × 100
```

**Target:** `100%` during demo (≥ 99.5% in general)

**Tier:** 1 — Critical

---

### 9.2 Agent Failure Rate

**Definition:** Percentage of agent tasks that fail after exhausting retries.

**Formula:**
```
failure_rate = permanently_failed_tasks / total_tasks × 100
```

**Target:** `< 2%` (≤ 1 failure per 50 tasks)

**Tier:** 1 — Critical

---

### 9.3 Error Recovery Time

**Definition:** Time from error detection to system returning to operational state (either via retry success or graceful degradation).

**Formula:**
```
T_recovery = time(system_operational) - time(error_detected)
```

**Targets:**

| Error Type | Target | Max Acceptable |
|---|---|---|
| LLM API timeout (retry) | < 3s | < 8s |
| Database write failure | < 2s | < 5s |
| Email API failure | < 5s | < 12s |
| Redis connection drop | < 1s | < 3s |
| LangGraph state corruption | Restart graph from checkpoint, < 10s | < 20s |

**Overall target:** `< 5 seconds` average recovery time

**Tier:** 1 — Critical

---

### 9.4 API Response Time

**Definition:** Latency for key FastAPI endpoints.

| Endpoint | Target P50 | Target P95 |
|---|---|---|
| `POST /api/swarm/{id}/start` | < 300ms | < 800ms |
| `GET /api/schedule/{id}` | < 100ms | < 250ms |
| `GET /api/logs/{id}` | < 80ms | < 200ms |
| `POST /api/approvals/{id}/approve` | < 150ms | < 400ms |
| WebSocket message delivery | < 100ms | < 250ms |

**Tier:** 1 — Critical

---

### 9.5 Database Query Performance

**Definition:** Response time for common database operations.

| Query | Target |
|---|---|
| Fetch all participants for event | < 50ms (up to 1,000 rows) |
| Insert schedule (8 sessions) | < 100ms |
| Fetch logs (last 50 entries) | < 30ms |
| Update agent task status | < 20ms |

**Tier:** 2 — Competitive

---

### 9.6 WebSocket Connection Stability

**Definition:** Percentage of WebSocket connections that remain stable throughout a demo session.

**Formula:**
```
stability = connections_without_drop / total_connections × 100
```

**Target:** `100%` during demo (no disconnect/reconnect visible in log panel)

**Tier:** 1 — Critical

---

## 10. User Experience Metrics

### 10.1 Event Setup Time

**Definition:** Time from first click to event created with participants uploaded and sessions defined.

**Measured steps:**
1. Click "Create Event" → form appears
2. Fill form (name, dates, venue, sessions)
3. Submit event
4. Upload participants CSV
5. Confirm import

**Formula:**
```
T_setup = time(participants_confirmed) - time(create_event_clicked)
```

**Target:** `< 3 minutes` for a first-time user (demo: < 90 seconds with prepared data)

**Tier:** 2 — Competitive

---

### 10.2 Full Demo Workflow Time

**Definition:** Total time to run the complete 10-step demo scenario from event creation to conflict resolution complete.

**Steps timed:**
1. Create event
2. Upload participants
3. Click Run Swarm
4. Schedule generated
5. Posts generated
6. Emails approved and sent
7. Conflict injected
8. Conflict auto-resolved
9. Notifications sent
10. Logs reviewed

**Target:** `< 5 minutes total` (optimal demo: 4 minutes)

**Tier:** 1 — Critical

---

### 10.3 Approval Response Time

**Definition:** How quickly the approval queue surfaces to the organizer after an agent requests it.

**Formula:**
```
T_approval_surface = time(approval_card_visible) - time(agent_requested_approval)
```

**Target:** `< 500ms` — must feel instantaneous after agent completes

**Tier:** 1 — Critical

---

### 10.4 Swarm Graph Render Performance

**Definition:** Frame rate of the swarm graph during active swarm execution.

**Target:** `≥ 60fps` at all times during demo (measured with Chrome DevTools Performance panel)

**Additional targets:**
- Initial graph load: `< 500ms` from dashboard mount
- Node addition animation: smooth, no frame drops
- Edge animation: continuous without stutter

**Tier:** 1 — Critical
> A janky graph directly contradicts the "intelligent AI command center" narrative. This must be smooth.

---

### 10.5 Dashboard Information Scan Time

**Definition:** Time for a first-time observer to correctly identify: (1) which agents are active, (2) the most recent action, (3) any pending approvals.

**Target:**
- Active agents: identified in `< 10 seconds`
- Most recent action: identified in `< 5 seconds`
- Pending approvals: identified in `< 5 seconds`

**Measurement:** Informal user test during demo rehearsal.

**Tier:** 2 — Competitive

---

### 10.6 Log Panel Readability Score

**Definition:** Percentage of log entries that are understandable to a non-technical observer.

**Validation:** Each log entry is rated: "Clear" / "Requires context" / "Technical jargon"

**Target:** `≥ 90% rated "Clear"`

**Tier:** 2 — Competitive

---

## 11. Swarm Intelligence Metrics

### 11.1 Agent Utilization Rate

**Definition:** Percentage of total swarm runtime during which at least one agent is actively executing a task.

**Formula:**
```
utilization = Σ(agent_active_time) / (n_agents × total_runtime) × 100
```

**Target:** `≥ 60%` of runtime has at least one agent active

**Tier:** 2 — Competitive

---

### 11.2 Concurrent Agent Execution Count

**Definition:** Maximum number of agents executing simultaneously at any point during a swarm run.

**Formula:**
```
max_parallel = MAX(COUNT(agents_with_status='running') sampled at 100ms intervals)
```

**Target:** `≥ 3 agents concurrent` at peak

**Demo requirement:** Judges must be able to see 3+ nodes pulsing simultaneously in the Swarm Graph.

**Tier:** 1 — Critical
> This is the most visible indicator of true multi-agent parallelism. If only one node ever pulses at a time, the system looks sequential, not swarm-like.

---

### 11.3 Autonomous Decision Rate

**Definition:** Percentage of system decisions made autonomously by agents (without organizer input).

**Categorized decisions:**

| Decision | Autonomous? |
|---|---|
| Which time slot to assign a session | ✅ Agent |
| Which room to assign based on capacity | ✅ Agent |
| Which session to reschedule on conflict | ✅ Agent |
| Which participants to notify after conflict | ✅ Agent |
| Email subject line and personalization | ✅ Agent |
| Optimal social media posting time | ✅ Agent |
| Risk severity level | ✅ Agent |
| Which volunteers to assign to which task | ✅ Agent |
| Whether to send emails (approval gate) | ❌ Organizer |
| Event name and dates | ❌ Organizer |

**Formula:**
```
autonomy_rate = autonomous_decisions / total_decisions × 100
```

**Target:** `≥ 80%`

**Tier:** 2 — Competitive

---

### 11.4 Shared State Coherence

**Definition:** Percentage of agent reads from shared state that return values written by other agents (as opposed to stale or default values).

**Formula:**
```
coherence = cross_agent_state_reads_with_fresh_data / total_cross_agent_reads × 100
```

**Target:** `≥ 99%`

**Tier:** 1 — Critical

---

### 11.5 Novel Agent Count

**Definition:** Number of agents implemented beyond the 3 required baseline agents.

**Required baseline:** 3 (Scheduler, Email, Social)
**Innovation agents built:** Volunteer, Risk, Analytics, Speaker Coord., Venue Optimization = 5

**Formula:**
```
innovation_agent_count = total_agents - 3
```

**Target:** `≥ 5 innovation agents`

**Tier:** 2 — Competitive
> Direct input into the "Open Innovation" judging category (20pts).

---

## 12. LLM Output Quality Metrics

### 12.1 JSON Validity Rate

**Definition:** Percentage of LLM responses that are valid, parseable JSON on the first attempt (without retry).

**Formula:**
```
json_validity = valid_json_responses / total_llm_responses × 100
```

**Target:** `≥ 95%` (GPT-4o with `response_format: json_object` should achieve ~99%)

**Tier:** 1 — Critical

---

### 12.2 Schedule JSON Completeness

**Definition:** Percentage of generated schedule JSON objects that include all required fields without null values.

**Required fields per session:**
`session_id`, `session_name`, `speaker`, `room`, `start_time`, `end_time`, `track`

**Formula:**
```
completeness = fully_complete_session_objects / total_session_objects × 100
```

**Target:** `100%`

**Tier:** 1 — Critical

---

### 12.3 LLM Response Latency

**Definition:** Time from LLM API call to first byte of response received.

**Targets by task:**

| Task | Target P50 | Target P95 |
|---|---|---|
| Schedule generation (10 sessions) | < 2s | < 4s |
| Email personalization (single) | < 1.5s | < 3s |
| Social media campaign (5 posts) | < 3s | < 5s |
| Conflict resolution reasoning | < 2s | < 4s |
| Risk analysis | < 1s | < 2s |

**Tier:** 1 — Critical

---

### 12.4 Content Hallucination Rate

**Definition:** Percentage of LLM-generated content that includes invented facts not present in the input data (wrong speaker names, incorrect dates, fabricated session titles).

**Formula:**
```
hallucination_rate = outputs_with_invented_facts / total_outputs × 100
```

**Target:** `< 2%`

**Measurement:** Cross-reference all generated content against source data post-generation.

**Tier:** 1 — Critical

---

### 12.5 Prompt Token Efficiency

**Definition:** Average tokens consumed per LLM call, as a proxy for cost efficiency.

**Targets:**

| Agent | Max Tokens/Call |
|---|---|
| Scheduler Agent | 2,000 |
| Email Agent (per email) | 800 |
| Social Media Agent (5 posts) | 1,500 |
| Risk Agent | 1,000 |

**Tier:** 3 — Aspirational

---

## 13. Hackathon Demo Evaluation Metrics

### 13.1 Core Demo Completion Score

**Definition:** Percentage of the 10-step demo scenario that executes without failure or manual intervention.

**Step checklist:**

| Step | Points | Pass Criteria |
|---|---|---|
| 1. Event created successfully | 1 | Event record in DB, toast appears |
| 2. CSV imported (342 participants) | 1 | All records stored, validation report shown |
| 3. Swarm activates cleanly | 2 | All 6 nodes light up, graph animates |
| 4. Schedule generated + Gantt visible | 2 | Valid schedule, bars in Gantt, < 5s |
| 5. Social posts generated | 1 | 5 posts in Social Queue, correct types |
| 6. Emails approved + sent | 1 | Approval flow works, delivery log shows sent |
| 7. Conflict injected + detected | 3 | Red flash, log entry, graph reaction |
| 8. Conflict auto-resolved | 3 | Schedule updates, resolution log entry |
| 9. Email notifications auto-sent | 3 | Email Agent triggers, 12 notifications sent |
| 10. Full log + metrics visible | 1 | Log shows full history, metrics correct |

**Total: 18 points**
**Target: 18/18 for a clean demo run**

**Tier:** 1 — Critical

---

### 13.2 Agent Visibility Score

**Definition:** Number of agents that are visibly active (pulsing in graph) during the demo at some point.

**Target:** All 6 (or more) agents visible at some point

**Minimum acceptable:** 5 agents (Scheduler, Email, Social, Risk, one innovation agent)

**Tier:** 1 — Critical

---

### 13.3 Judge Question Answerability

**Definition:** Percentage of anticipated judge questions that the dashboard can answer without verbal explanation.

**Anticipated judge questions:**

| Question | Dashboard Answer |
|---|---|
| "Which agents are running?" | Agent Registry panel, left |
| "What did it just do?" | Log panel, last entry |
| "How did it resolve the conflict?" | Log entry with reasoning |
| "Can I see what email it sent?" | Preview button in email campaign |
| "Is it really sending emails or faking?" | Email log with delivery status |
| "How many agents are communicating?" | Swarm graph edge animations |
| "Can the organizer override the AI?" | Approval queue, visible + amber |
| "How many tasks did the AI complete?" | Agent task count in Detail Drawer |

**Target:** `100%` answerable from dashboard

**Tier:** 1 — Critical

---

### 13.4 Wow Moment Delivery

**Definition:** Whether the three designed "wow moments" execute cleanly during demo.

**The Three Wow Moments:**

| Moment | What Must Happen | Success Signal |
|---|---|---|
| **Swarm Boot** | All 6 nodes light up in stagger | Graph animates smoothly, all nodes visible |
| **Conflict Auto-Resolution** | Red flash → thinking → green resolution | Both log entries appear, Gantt bar moves |
| **Auto-Notification** | Email Agent triggers without organizer click | Log: "email → Notifying 12 participants..." appears automatically |

**Target:** All 3 moments execute cleanly

**Tier:** 1 — Critical

---

## 14. Judging Criteria Score Mapping

### How Metrics Map to 100-Point Judging Rubric

| Judging Category | Points | Key Metrics That Win This |
|---|---|---|
| **Core Multi-Agent Implementation** | 25 | Agent coordination (5.1, 5.2), Parallel execution (5.4), Shared state (11.4), Agent count (11.5) |
| **Baseline Functionality** | 25 | Schedule generation (3.1), Conflict resolution (4.2, 4.3, 4.4), Email delivery (7.1), Automation rate (6.1) |
| **UI/UX & Experience** | 20 | Graph render FPS (10.4), Dashboard scan time (10.5), Log readability (10.6), Demo flow time (10.2) |
| **Open Innovation** | 20 | Innovation agent count (11.5), Autonomous decision rate (11.3), Content quality (12.4) |
| **Viability & Pitch** | 10 | Time saved vs manual (6.4), Demo completion score (13.1), Wow moment delivery (13.4) |

### Score Estimation Matrix

| Metric Tier | All Tier-1 Pass | All Tier-1 + 70% Tier-2 Pass | All Tiers Pass |
|---|---|---|---|
| Estimated judging score | 70–80 / 100 | 85–92 / 100 | 93–100 / 100 |

---

## 15. Metric Collection Implementation

### Data Collection Architecture

```python
# app/services/metrics_service.py
from datetime import datetime, timezone
from app.db.models import AgentTask, ConflictLog, EmailLog
from app.services.redis_service import redis_client
import time

class MetricsCollector:

    @staticmethod
    async def record_agent_task(agent_id: str, action: str,
                                 status: str, duration_ms: int,
                                 event_id: str):
        """Write agent task metric to DB and Redis."""
        # DB write (persistent)
        await db.execute(
            "INSERT INTO agent_tasks (agent_id, action, status, duration_ms, event_id, created_at) "
            "VALUES ($1, $2, $3, $4, $5, $6)",
            agent_id, action, status, duration_ms, event_id, datetime.now(timezone.utc)
        )
        # Redis write (real-time dashboard)
        await redis_client.hset(
            f"metrics:{event_id}",
            mapping={
                f"{agent_id}_last_duration_ms": duration_ms,
                f"{agent_id}_task_count": await redis_client.hincrby(
                    f"metrics:{event_id}", f"{agent_id}_task_count", 1
                )
            }
        )

    @staticmethod
    async def record_conflict(event_id: str, conflict_type: str,
                               detected_at: datetime, resolved_at: datetime | None):
        """Track conflict detection and resolution metrics."""
        resolution_time_ms = None
        if resolved_at:
            resolution_time_ms = int((resolved_at - detected_at).total_seconds() * 1000)

        await db.execute(
            "INSERT INTO conflict_log (event_id, conflict_type, detected_at, resolved_at, "
            "resolution_time_ms) VALUES ($1, $2, $3, $4, $5)",
            event_id, conflict_type, detected_at, resolved_at, resolution_time_ms
        )

    @staticmethod
    async def get_dashboard_metrics(event_id: str) -> dict:
        """Compile all metrics for the Analytics tab."""
        return {
            "schedule_generation_time_ms": await get_metric(event_id, "scheduler_agent_last_duration_ms"),
            "conflict_resolution_rate":    await calculate_resolution_rate(event_id),
            "email_delivery_rate":         await calculate_email_delivery_rate(event_id),
            "automation_rate":             await calculate_automation_rate(event_id),
            "agent_task_success_rate":     await calculate_agent_success_rate(event_id),
            "parallel_execution_peak":     await get_metric(event_id, "peak_parallel_agents"),
            "total_tasks_completed":       await get_metric(event_id, "total_task_count"),
            "time_saved_minutes":          await estimate_time_saved(event_id),
        }
```

---

## 16. Dashboard Visualization Reference

### Analytics Tab Metric Cards

```
┌─────────────────────────────────────────────────────────────────────┐
│  SWARM PERFORMANCE — TechSummit 2026                                │
├─────────────────┬─────────────────┬─────────────────┬──────────────┤
│  SCHEDULE GEN   │  CONFLICT RES.  │  AUTOMATION     │  EMAILS SENT │
│                 │                 │                 │              │
│    1.2s         │    100%         │    87%          │    342/342   │
│                 │                 │                 │              │
│  Target: < 5s ✓ │ Target: > 90% ✓ │ Target: > 80% ✓ │  100% del. ✓ │
├─────────────────┴─────────────────┴─────────────────┴──────────────┤
│  AGENT PERFORMANCE SPARKLINES                                       │
│                                                                     │
│  Scheduler  [▁▂▄█▄▂▁] 12 tasks · 100% success · avg 1.1s           │
│  Email      [▁▁▂▄█▄▂] 8 tasks  · 100% success · avg 2.3s           │
│  Social     [▁▁▁▂▄█▄] 3 tasks  · 100% success · avg 4.1s           │
│  Risk       [▁▂▄▂▁▁▁] 6 tasks  · 100% success · avg 0.8s           │
│                                                                     │
│  SWARM STATS                                                        │
│  Peak parallel agents: 4    Total tasks: 31    Conflicts: 1/1 res.  │
│  Time saved vs manual: ~4.8 hours                                   │
└─────────────────────────────────────────────────────────────────────┘
```

All metric values use `counter-tick` animation on mount — numbers animate from 0 to final value over 800ms (per DESIGN.md animation token).

---

## 17. Long-Term Scaling Targets

| Metric | Hackathon Target | 3-Month SaaS Target | 12-Month Enterprise Target |
|---|---|---|---|
| Max participants per event | 1,000 | 10,000 | 100,000 |
| Max sessions per event | 50 | 200 | 1,000 |
| Schedule generation time | < 5s | < 10s | < 30s |
| Concurrent events supported | 1 | 10 | 100 |
| Agent task success rate | ≥ 95% | ≥ 98% | ≥ 99.5% |
| Email delivery rate | ≥ 98% | ≥ 99.5% | ≥ 99.9% |
| System uptime | ≥ 99% | ≥ 99.5% | ≥ 99.9% (SLA) |
| API response P95 | < 800ms | < 400ms | < 200ms |
| Innovation agents | 5 | 8 | 15+ |

---

## 18. Metrics Summary Table

| # | Metric | Formula (short) | Target | Tier |
|---|---|---|---|---|
| 3.1 | Schedule Generation Time | `T_completed - T_triggered` | < 5s (≤50 sessions) | 1 |
| 3.2 | Schedule Optimality Score | Composite (room util + speaker idle + priority) | ≥ 80/100 | 2 |
| 3.3 | Room Utilization Rate | `session_hours / available_room_hours` | ≥ 70% | 2 |
| 4.1 | Conflict Detection Rate | `detected / actual × 100` | 100% | 1 |
| 4.2 | Conflict Resolution Rate | `resolved / detected × 100` | ≥ 90% | 1 |
| 4.3 | Conflict Resolution Time | `T_resolved - T_detected` | < 3s | 1 |
| 4.4 | Downstream Notification Trigger | `triggered / resolved × 100` | 100% | 1 |
| 5.1 | Handoff Latency | `T_B_start - T_A_end` | < 500ms | 1 |
| 5.2 | State Sync Latency | `T_read - T_write` | < 100ms | 1 |
| 5.3 | Agent Task Success Rate | `success / total × 100` | ≥ 95% | 1 |
| 5.4 | Parallel Execution Rate | `runs_with_3+_concurrent / total` | ≥ 80% | 2 |
| 6.1 | Task Automation Rate | `automated / total × 100` | ≥ 80% | 1 |
| 6.2 | Human Intervention Rate | `unplanned_manual / steps × 100` | < 5% | 1 |
| 6.4 | Time Saved vs Manual | `manual_mins - els_mins` | ≥ 95% reduction | 2 |
| 7.1 | Email Delivery Rate | `delivered / queued × 100` | ≥ 98% | 1 |
| 7.2 | Email Personalization Accuracy | `passing_checks / total × 100` | ≥ 98% | 1 |
| 7.3 | Notification Latency | `T_email_triggered - T_schedule_updated` | < 2s | 1 |
| 8.1 | Social Content Gen Time | `T_all_posts - T_triggered` | < 6s | 1 |
| 8.2 | Post Type Coverage | `types_generated / required × 100` | 100% | 1 |
| 9.1 | System Uptime | `operational / total × 100` | 100% demo | 1 |
| 9.2 | Agent Failure Rate | `failed / total × 100` | < 2% | 1 |
| 9.3 | Error Recovery Time | `T_operational - T_error` | < 5s avg | 1 |
| 10.2 | Full Demo Workflow Time | End-to-end 10-step scenario | < 5 min | 1 |
| 10.4 | Graph Render FPS | DevTools performance panel | ≥ 60fps | 1 |
| 11.2 | Concurrent Agent Peak | MAX(agents running simultaneously) | ≥ 3 | 1 |
| 11.3 | Autonomous Decision Rate | `autonomous / total × 100` | ≥ 80% | 2 |
| 11.5 | Innovation Agent Count | `total_agents - 3` | ≥ 5 | 2 |
| 12.1 | LLM JSON Validity Rate | `valid_json / total × 100` | ≥ 95% | 1 |
| 12.4 | Hallucination Rate | `invented_facts / total × 100` | < 2% | 1 |
| 13.1 | Demo Completion Score | 18-point checklist | 18/18 | 1 |
| 13.4 | Wow Moment Delivery | 3 moments checklist | 3/3 | 1 |

**Tier 1 metrics count: 24** → must all pass for a competitive submission
**Tier 2 metrics count: 8** → differentiate from other teams
**Tier 3 metrics count: 1** → signal production readiness

---

*EVALUATION_METRICS.md v2.0 — Event Logistics Swarm | Neurathon26 Grand Finale*
*Theme: SWARM-V4-NEURAL*
