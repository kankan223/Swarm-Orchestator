# UX.md — Event Logistics Swarm
### User Experience Specification, Cognitive Design & Interaction Psychology
**Theme:** SWARM-V4-NEURAL | **Version:** 2.0

> This document defines how users *feel*, *think*, and *trust* while using ELS. Where UI.md answers "what happens when you click," UX.md answers "why it was designed that way." Every design decision in DESIGN.md and UI.md traces back to a principle in this document.

---

## Table of Contents

1. [UX Vision & Core Concept](#1-ux-vision--core-concept)
2. [Emotional Design Goals](#2-emotional-design-goals)
3. [User Personas — Deep Profiles](#3-user-personas--deep-profiles)
4. [Cognitive Load Strategy](#4-cognitive-load-strategy)
5. [Trust Architecture](#5-trust-architecture)
6. [The Interaction Model: Observe → Understand → Intervene]         (#6-the-interaction-model-observe--understand--intervene)
7. [Landing Experience Psychology](#7-landing-experience-psychology)
8. [Dashboard Experience Design](#8-dashboard-experience-design)
9. [Agent Perception Design](#9-agent-perception-design)
10. [Swarm Visualization as Communication](#10-swarm-visualization-as-communication)
11. [Automation Disclosure UX](#11-automation-disclosure-ux)
12. [Human-in-the-Loop Psychology](#12-human-in-the-loop-psychology)
13. [Conflict Resolution UX](#13-conflict-resolution-ux)
14. [Notification & Alert Psychology](#14-notification--alert-psychology)
15. [Error Handling UX](#15-error-handling-ux)
16. [Motion as a Communication Layer](#16-motion-as-a-communication-layer)
17. [Information Hierarchy & Scanning Patterns](#17-information-hierarchy--scanning-patterns)
18. [Accessibility & Inclusive Design](#18-accessibility--inclusive-design)
19. [Performance as UX](#19-performance-as-ux)
20. [UX Anti-Patterns to Avoid](#20-ux-anti-patterns-to-avoid)
21. [Success Metrics & Validation](#21-success-metrics--validation)
22. [UX Principles Master Reference](#22-ux-principles-master-reference)

---

## 1. UX Vision & Core Concept

### The Central Metaphor: *Mission Control*

ELS is not a dashboard. It is not a form-based tool. It is a **mission control center** — the same cognitive model as an air traffic control room, a NASA launch center, or a military command post.

This metaphor drives every UX decision:

| Mission Control Behavior | ELS Equivalent |
|---|---|
| Operators see the full picture at all times | Swarm graph + logs + agent panel always visible simultaneously |
| Automated systems handle routine decisions | Agents generate schedules, emails, posts without input |
| Operators intervene only for judgment calls | Human-in-the-loop approvals for high-consequence actions |
| Status is always visible, never hidden | Agent status dots, system pill, real-time log — always present |
| Alerts are prioritized, not equal | HIGH risk flags > approval gates > info logs |
| The room feels alive even during quiet periods | Agent nodes pulse, graph breathes, ambient log activity continues |

### The UX Promise

> *"You set the intent. The swarm handles the execution. You stay in control without touching every detail."*

The user's cognitive role shifts from **operator** (doing every task) to **commander** (setting direction and approving key decisions). This shift is the central UX achievement of ELS.

---

## 2. Emotional Design Goals

### The Emotional Arc of a User Session

A well-designed UX session takes the user through a deliberate emotional journey:

```
ARRIVAL                     SETUP                    EXECUTION
────────                    ─────                    ─────────
Curiosity                   Confidence               Fascination
"What is this?"             "I understand            "Watch it go"
"It looks powerful"          what to do"
    │                           │                        │
    ▼                           ▼                        ▼
CONFLICT                    RESOLUTION               COMPLETION
────────                    ──────────               ──────────
Tension                     Relief                   Pride
"Something went wrong"      "It fixed itself"        "That was elegant"
"Can the AI handle it?"     "And told me why"        "I want to use this again"
```

### Emotional Design Decisions

**Curiosity on arrival:**
The WebGL mesh on the landing page is not decoration. It is designed to make the user ask "what are those nodes doing?" — a question that pulls them toward reading the hero copy to find out.

**Confidence during setup:**
Form validation is inline and immediate (`onBlur`, not `onSubmit`). Users never hit a wall of errors. Each valid field shows a subtle green checkmark — micro-affirmations that build momentum.

**Fascination during execution:**
The swarm activation sequence (0ms–3400ms) is a choreographed show. It is designed to be slightly longer than technically necessary because the visual demonstration of agents activating, edges drawing, and task nodes spawning is the product's most powerful trust-building moment.

**Tension during conflict:**
The conflict detection animation is deliberately jarring — red flashes, node shake, alarm-like log entry. This contrast makes the resolution feel more satisfying.

**Relief during resolution:**
The green sweep animation on conflict resolution, the gentle ripple from the Scheduler node, and the reassuring log entry ("✓ RESOLVED") are designed to release the tension built during detection. The emotional payoff validates the user's trust in automation.

**Pride at completion:**
The full activity log showing 22+ entries, all agent completions, zero manual interventions (except approvals) is the final frame of the demo. It is engineered to make the user feel like they accomplished something sophisticated with minimal effort.

---

## 3. User Personas — Deep Profiles

### 3.1 The Event Organizer (Primary)

**Name:** Priya, 34
**Role:** Tech conference director, manages 3–4 events per year
**Technical comfort:** High — uses Notion, Airtable, Slack fluently. Not a developer.

**Current workflow pain:**
```
Day before event:
  8:00 AM  — Speaker confirms cancellation
  8:05 AM  — Manually updates schedule in Google Sheets
  8:20 AM  — Sends "schedule change" email to 300 attendees
  8:45 AM  — Realizes the updated room assignment conflicts with another session
  9:00 AM  — Fixes that. Resends email. Apologies for confusion.
  9:15 AM  — Repeats this for 3 more last-minute changes
```

**What ELS changes for Priya:**
- Speaker cancellation → single click "Introduce Conflict" → AI resolves → AI notifies → done in 2 minutes, not 90.
- She approves emails before send — she's still in control, just not manually crafting each one.

**What Priya needs from the UX:**
- Never feel like she's lost control to the AI
- See exactly what the AI decided and why (log panel)
- Be able to override any decision instantly
- Never be surprised by an automated action (approval gates)

**UX design implications:**
- Approval gates are always visible in the topbar notification bell
- Agent logs explain reasoning, not just actions
- Every automated email is previewable before send
- "Override" options are always one click away, never buried

---

### 3.2 The Operations Team Member (Secondary)

**Name:** Karan, 28
**Role:** Event coordinator supporting Priya
**Technical comfort:** Medium — uses spreadsheets, email tools

**What Karan needs from the UX:**
- Quickly understand current system state (who's doing what)
- Track which participants have been notified
- Spot problems before they escalate

**UX design implications:**
- Agent registry panel gives instant overview without reading logs
- Email delivery status visible at a glance
- Risk flags surface proactively, not buried in menus

---

### 3.3 The Event Participant (Indirect / Passive)

**Name:** Alice, 26
**Role:** Conference attendee
**Touchpoint:** Only receives emails and schedule updates

**What Alice needs from the UX (email experience):**
- Clear, professional, personally addressed emails
- Accurate schedule information (not "we'll update you later")
- Immediate notification of any changes

**UX design implications:**
- Email personalization is not optional — it is the minimum standard
- Schedule change notifications are triggered automatically on conflict resolution
- Email preview ensures Priya (organizer) sees what Alice will receive

---

## 4. Cognitive Load Strategy

### The Four Types of Cognitive Load in ELS

**Intrinsic load** (complexity of the task itself):
Managing 8+ agents, 300+ participants, 10+ sessions is genuinely complex. ELS cannot eliminate this — but it can hide it behind automation.

**Extraneous load** (poor interface design making things harder than they need to be):
ELS eliminates this through consistent layouts, predictable animations, and a single-panel-per-function design.

**Germane load** (mental effort that builds understanding):
ELS deliberately adds this — the swarm graph visualization requires a few seconds to understand, but once understood, it communicates 10x more information than a status table.

**Emotional load** (anxiety, stress from uncertainty):
ELS reduces this through constant transparency. The user always knows what's happening. There is no silent background processing.

### Load Reduction Techniques

**Chunking:** The dashboard splits into exactly three simultaneous information streams — agents (left), graph (center), logs (right). Users learn to read these three streams the same way air traffic controllers read their displays.

**Progressive disclosure:** The primary view shows agent name + status only. Clicking reveals the detail drawer. The detail drawer shows recent logs only. Clicking "View Full Logs" shows everything. Information expands only when the user asks for it.

**Automation as cognitive offloading:** Schedule generation, email drafting, conflict resolution, and social media creation are removed from the user's mental to-do list. They become *review tasks* rather than *creation tasks* — significantly lower cognitive cost.

**Visual anchoring:** The swarm graph is always in the center, always the same layout. Users build a spatial memory of where each agent lives. After 2 minutes, they stop reading agent names and navigate by position.

**Status color as instant parsing:** Green = done, amber = needs me, red = problem, gray = idle. This 4-color system means the user can assess system health in under 500ms without reading a single word.

---

## 5. Trust Architecture

Building user trust in an AI system requires engineering trust at every interaction layer. Trust is not built in one moment — it is accumulated through dozens of small correct predictions.

### The Five Pillars of AI Trust in ELS

---

#### Pillar 1: Visibility (I can see what it's doing)

The live log panel and swarm graph together ensure the user never wonders "what is the AI doing right now?" This is the most fundamental trust requirement — an AI that operates silently will always feel suspicious.

**Implementation:**
- Every agent action emits a log entry with timestamp, action, duration, and status
- No background processing — if an agent is working, the graph node animates
- Logs are written *before* execution begins ("◌ Generating schedule...") and *after* ("✓ Schedule generated in 1.2s") — the user sees the beginning and the end

---

#### Pillar 2: Explainability (I understand why it decided that)

When the scheduler moves a session to resolve a conflict, the log says more than "Session moved." It says "Session moved to Room B at 15:30 — Speaker conflict at 14:00 in Main Hall." The *reason* is always part of the output.

**Implementation:**
- Log entries include structured reasoning, not just action summaries
- Conflict resolution reports show the conflict type, affected sessions, and resolution chosen
- Risk flags include "Recommended Action" — the agent's reasoning made explicit

---

#### Pillar 3: Predictability (It does what I expect)

Trust collapses when systems surprise users negatively. ELS is designed to be boring in the best sense — every automated action is preceded by a notification ("◌ Starting..."), completed with confirmation ("✓ Done"), and surfaced in the log in real time.

**Implementation:**
- The approval gate is always triggered for consequential actions — users learn to expect it
- The conflict resolution sequence follows the same visual pattern every time
- Agent behavior is consistent — the Email Agent always asks for approval, always sends in batches

---

#### Pillar 4: Controllability (I can override anything)

The moment a user feels trapped by automation, trust breaks. ELS ensures every AI decision can be reversed or overridden in one click.

**Override paths for every automated action:**

| Automated Action | Override Available |
|---|---|
| Schedule generated | Drag-to-reschedule any session on Gantt |
| Conflict auto-resolved | Click session → "Move manually" |
| Email campaign queued | Reject in approval queue |
| Email template generated | Edit inline in preview modal |
| Social post generated | Edit inline or reject individually |
| Conflict detected | Dismiss and handle manually |

---

#### Pillar 5: Accountability (Someone is responsible)

Users must never feel like the AI is an anonymous black box. In ELS, every action is attributed to a named agent with a defined role. "Email Agent sent 342 emails" is more trustworthy than "342 emails were sent."

**Implementation:**
- All log entries are attributed to a specific agent by name
- Agent Detail Drawer shows the agent's purpose, tools, and full action history
- Approval queue shows "Email Agent wants to send..." not just "Send email?"

---

## 6. The Interaction Model: Observe → Understand → Intervene

ELS uses a three-phase interaction model that mirrors how experienced operators work in real-world control environments.

```
┌────────────────────────────────────────────────────────────────┐
│                                                                │
│  PHASE 1: OBSERVE                                              │
│  ─────────────────                                             │
│  The user passively monitors the system state.                 │
│  No action required.                                           │
│                                                                │
│  Interface elements active:                                    │
│  • Swarm graph pulsing with agent activity                     │
│  • Log panel auto-scrolling                                    │
│  • Status dots on agent badges                                 │
│  • Data packets traveling between nodes                        │
│                                                                │
│  User cognitive state: low effort, ambient awareness           │
│                                                                │
├────────────────────────────────────────────────────────────────┤
│                                                                │
│  PHASE 2: UNDERSTAND                                           │
│  ──────────────────                                            │
│  Something notable happens — the user reads details.           │
│  Triggered by: amber glow, red flash, notification bell.       │
│                                                                │
│  Interface elements active:                                    │
│  • Log entry detail (hover to expand)                          │
│  • Agent Detail Drawer (click agent node)                      │
│  • Approval card preview (click "Preview Emails")              │
│  • Risk flag description + recommended action                  │
│                                                                │
│  User cognitive state: focused reading, decision evaluation    │
│                                                                │
├────────────────────────────────────────────────────────────────┤
│                                                                │
│  PHASE 3: INTERVENE                                            │
│  ─────────────────                                             │
│  The user takes a deliberate action.                           │
│  Always optional — the system can run without intervention.    │
│                                                                │
│  Interface elements active:                                    │
│  • Approval buttons (Approve / Edit / Reject)                  │
│  • Gantt drag-to-reschedule                                    │
│  • [ASSIGN VOLUNTEERS →] from risk flag                        │
│  • [SEND REMINDERS →] from speaker flag                        │
│  • Manual conflict override                                    │
│                                                                │
│  User cognitive state: intentional action, high agency         │
│                                                                │
└────────────────────────────────────────────────────────────────┘
```

### Why This Model Works

Most software assumes users are always in Phase 3 — always actively doing something. ELS inverts this. The default mode is Phase 1. The AI keeps the system moving. The user intervenes only when their judgment is genuinely needed.

This dramatically reduces task fatigue for event organizers who are managing hundreds of other details simultaneously. They can glance at the dashboard, confirm everything is green, and return to hosting the event.

---

## 7. Landing Experience Psychology

### First 5 Seconds: The Intelligent First Impression

The landing page must answer one question before the user reads a single word:

> *"Is this system alive and working right now?"*

The WebGL mesh answers YES immediately. Nodes are moving. Edges are lighting up. Data is flowing. The system is not a static screenshot — it is demonstrably active.

This is the **existence proof** — before any copy is read, the user has already seen evidence that the system does something real.

### The Floating Dashboard Card: The Proof of Concept

The parallax dashboard card on the hero's right side serves a specific psychological function — it shows a real interface with real-looking data (log entries ticking in, agent statuses, a partial Gantt) and a "● LIVE" badge.

This is **social proof for technology** — if the demo looks real and populated, the underlying system feels production-ready.

### Hero Copy Hierarchy: Benefit Before Feature

```
Line 1:  "THE SWARM INTELLIGENCE NETWORK."     ← Identity (who are we)
Line 2:  "Revolutionize event logistics..."     ← Benefit (what's in it for you)
Line 3:  "Eight specialized AI agents..."       ← Feature (how it works)
```

The order is deliberate. Benefit before feature. Identity before mechanics. This matches how real purchasing decisions are made.

### Feature Grid: Emotion Before Function

Each Bento card leads with a visual animation (the unique hover behavior) before the functional description. The animation communicates the *feeling* of using the feature before the user reads what it does.

---

## 8. Dashboard Experience Design

### The Three-Panel Mental Model

The dashboard's three-panel layout is not arbitrary — it maps to three distinct cognitive tasks:

| Panel | Cognitive Task | Time Horizon |
|---|---|---|
| **Left: Agent Registry** | "Who is active right now?" | Present moment |
| **Center: Swarm Graph** | "How are agents communicating?" | Present moment + relationships |
| **Right: System Logs** | "What has the system done?" | Past (last 30 minutes) |

Together they answer: current state + current relationships + recent history. This is everything an operator needs.

### Attention Flow

Eye movement on the dashboard follows a predictable pattern:

```
1. Topbar status pill     — first check: is the swarm running?
2. Agent panel            — second check: who is active/waiting?
3. Swarm graph center     — third: what is the visual story?
4. Log panel (peripheral) — ambient: new entries register in peripheral vision
5. Bottom tab badge       — fourth: do I need to approve anything?
```

The layout is designed so that the most urgent information (approval badge, error status) appears in the zones where eyes naturally land first (topbar, agent panel).

### Preventing Dashboard Overwhelm

ELS shows a lot of information simultaneously. Three techniques prevent this from feeling overwhelming:

**Color scarcity:** Only five colors carry meaning — cyan, violet, amber, green, red. Everything else is dark neutral. This means any colored element immediately draws attention because color itself is scarce.

**Animation hierarchy:** Not everything moves at the same speed. Active agent nodes pulse at 2s. Processing nodes pulse at 0.8s. The log panel adds one entry at a time. Different speeds create natural attention priority.

**The empty state as calm:** When nothing is running, the graph shows dim static nodes. The log panel shows only past entries. The dashboard is quiet. This "idle mode" is intentionally calm — it contrasts with the active mode, making the activation sequence feel more dramatic.

---

## 9. Agent Perception Design

### Agents as Colleagues, Not Software

The critical UX decision in ELS is treating agents as *team members* rather than *functions*. This is not cosmetic — it fundamentally changes how users relate to automation.

**Software perception:** "The system generated the schedule."
**Colleague perception:** "The Scheduler Agent generated the schedule."

The second framing creates:
- Accountability (a specific agent is responsible)
- Personality (the agent has a defined role and expertise)
- Predictability (the same agent always handles the same task)
- Trust (I know who to "ask" when something goes wrong)

### Agent Identity Reinforcement

Every agent has:
- A consistent name used in every log entry, every badge, every drawer
- A dedicated color that appears on their node, badge border, log rail, and graph edges
- A defined purpose statement in their detail drawer
- A history of actions that builds their "track record"

After 15 minutes of use, the organizer has developed a mental model of each agent's personality and reliability. This is intentional.

### Agent Status as Emotional Signal

| Status | Emotional Signal | Design Response |
|---|---|---|
| ACTIVE | "The team is working" | Reassurance — green/cyan, gentle pulse |
| PROCESSING | "Something complex is being computed" | Interest — violet, faster pulse |
| AWAITING APPROVAL | "Your attention is needed" | Urgency without alarm — amber, slow glow |
| IDLE | "Standing by, ready" | Background calm — gray, static |
| ERROR | "Something needs attention now" | Alarm — red, flash, immediate visibility |
| COMPLETED | "Task done successfully" | Satisfaction — green ripple, then idle |

---

## 10. Swarm Visualization as Communication

### The Graph is Not Decoration

The swarm graph must earn its 60% of dashboard real estate by communicating information that cannot be communicated as efficiently in any other format.

**What the graph communicates that a table cannot:**
- *Topology* — which agents are connected, which operate independently
- *Activity intensity* — how busy each agent is (node pulse rate, task node density)
- *Flow direction* — which agent triggered which (edge direction + data packet travel)
- *Conflict location* — which specific agents/tasks are in conflict (red edges, node flash)
- *System health at a glance* — one look tells you if the system is healthy (all cyan/green) or stressed (amber/red)

### Reading the Graph: Progressive Fluency

Users develop graph literacy over time. ELS is designed to support three levels:

**Level 1 — First session (0–5 min):** User understands that glowing nodes = active agents. Reads labels to identify each.

**Level 2 — Second session (5–20 min):** User recognizes agent positions without reading labels. Understands that edge illumination = agents communicating. Recognizes amber = needs approval.

**Level 3 — Expert (20+ min):** User can read the entire system state from the graph in under 2 seconds. Sees a conflict flash and immediately knows which sessions are affected by tracking the red edge.

The graph is designed to be intuitive for Level 1 but reward fluency at Levels 2 and 3. This is characteristic of good information-dense interfaces (Bloomberg terminal, air traffic radar).

### The Ambient Graph State

When the swarm is idle between tasks, the graph should never look completely dead. A subtle ambient behavior continues:
- Nodes have very slow, gentle drift (minimal physics)
- Every 8–10 seconds, a random pair of agent nodes briefly exchange a dim pulse
- The graph "breathes" — `graph-breathe` animation: 1.4s opacity cycle, very subtle

This ambient activity communicates: *the system is not broken, it is watching and waiting.* It is the AI equivalent of a colleague tapping their fingers at a desk — present but not active.

---

## 11. Automation Disclosure UX

### The Transparency Obligation

Every time the system takes an automated action, the user must be informed. This is not just good UX practice — for a system managing hundreds of people's communications and schedules, it is an ethical requirement.

**The disclosure hierarchy:**

```
LEVEL 1 — Ambient disclosure
          Log entry appears (always)
          Graph node pulses (visual confirmation)
          → For: all automated actions, no exception

LEVEL 2 — Proactive disclosure
          Toast notification appears
          Log entry highlights (colored left rail)
          → For: actions that change external state
            (schedule modified, email sent, conflict detected)

LEVEL 3 — Gated disclosure (requires approval)
          Approval card appears in queue
          System pauses until decision made
          → For: consequential external communications
            (bulk email send, social media publish)
```

### What ELS Never Does Without Disclosure

- Send an email without approval
- Publish a social post without approval
- Modify the schedule without logging the change and why
- Detect a conflict without surfacing it in the log and graph
- Complete a task without marking it done in the log

---

## 12. Human-in-the-Loop Psychology

### Why Approval Gates Build Trust

The approval gate is counterintuitive — it *slows down* the automation. Why is this good UX?

**Because trust requires the ability to say no.**

An automation system that never pauses for human input is not a collaborative tool — it is an autonomous agent outside the user's control. By building in mandatory approval moments, ELS makes the following implicit contract with the organizer:

> *"We will never send your participants an email they didn't see. You are always the last line of approval."*

This contract is what allows the rest of the automation to feel trustworthy. The organizer can let the AI generate the schedule and drafts freely *because they know nothing goes out without their sign-off.*

### The Approval Card Design Psychology

The approval card's amber pulsing border is designed to be:

**Urgent but not alarming.** Amber (not red) communicates "your attention is needed" without "something is broken." The pulsing glow maintains visibility without being aggressive.

**Scannable.** The card hierarchy: action type → affected data → scope → action buttons. The most important information (what will happen if you click Approve) is stated in plain language at the top.

**Low-friction to approve, higher-friction to reject.** "Approve & Send ✓" is the primary (green, prominent) button. "Reject" is secondary (transparent, requires confirmation). This is intentional — the agent's output is expected to be good. Rejection should be possible but not the path of least resistance.

### The "Edit" Option: The Trust Builder

The ability to edit generated content before approval is the most underrated feature in the approval flow. It communicates:

> *"The AI did 90% of the work. You just need to make it yours."*

This is cognitively very different from "the AI did 100% of the work, take it or leave it." The edit option gives the organizer ownership of the final output while benefiting from automated generation. It is the UX design equivalent of autocomplete — the AI starts the sentence, the human finishes it.

---

## 13. Conflict Resolution UX

### Conflict as a Trust Test

Every conflict detection-and-resolution cycle is a micro trust test. The user observes:

1. Did the system correctly identify the conflict? (accuracy)
2. Did it solve it in a reasonable way? (judgment)
3. Did it tell me what it did and why? (transparency)
4. Did it handle the downstream notifications? (thoroughness)

Each of these four checks is a trust point. ELS is designed to pass all four on every cycle.

### The Deliberate Pause

Between conflict detection and resolution, there is a deliberate 800ms pause during which the log shows "◌ Resolving conflict..." and the scheduler node pulses violet (processing).

This pause is intentional. It serves two purposes:

**Perceived effort:** A conflict resolved in 50ms looks like a lucky guess. A conflict resolved after a visible "thinking" period looks like genuine reasoning. The 800ms pause makes the resolution feel *earned.*

**User comprehension:** The pause gives the user time to read the conflict detection log entry before the resolution appears. Without the pause, both entries appear too quickly to register.

### Showing the Work

The conflict resolution log entry deliberately states the reasoning:
```
"Session moved to Room B · 15:30 — Speaker overlap at 14:00 in Main Hall"
```

Not just: `"Session rescheduled"`

This is the AI equivalent of showing your work in mathematics. The user who reads the reasoning cannot only verify the outcome — they understand the logic well enough to predict how the system will behave next time.

---

## 14. Notification & Alert Psychology

### The Notification Priority Stack

Not all notifications are equal. ELS enforces a strict priority hierarchy:

```
PRIORITY 1 — System-threatening (immediate, prominent)
  → Agent ERROR state
  → Email delivery failure
  Delivery: RED toast (stays until dismissed) + log highlight + node flash

PRIORITY 2 — Action required (prominent, but not alarming)
  → Approval gate triggered
  → Risk flag at HIGH severity
  Delivery: AMBER bell badge + amber toast (6s) + approval card glow

PRIORITY 3 — Notable completion (informational, positive)
  → Swarm run completed
  → Conflict resolved
  → Email batch sent
  Delivery: GREEN toast (4s) + ripple animation on graph

PRIORITY 4 — Background activity (ambient, low-attention)
  → Agent task started
  → Schedule regenerated
  → Post generated
  Delivery: Log entry only (no toast)
```

### The "Zero Notification Fatigue" Principle

Systems that alert users for everything teach users to ignore alerts for everything. ELS applies a strict filter:

**Toast notifications fire only for Priority 1–3 events.** Priority 4 events appear only in the log panel. This means when a toast appears, it is worth reading. Users develop the habit of attending to toasts because they are never trivial.

### The Notification Bell Strategy

The bell badge shows the count of pending approvals — not all notifications. This is a deliberate scope limitation. The bell means *"something requires your decision,"* not *"something happened."* The log panel is where *"something happened"* lives. Mixing the two would dilute the urgency of approval requests.

---

## 15. Error Handling UX

### The Error Disclosure Principle

Errors in ELS fall into two categories with different UX responses:

**User-recoverable errors** (bad CSV format, invalid email, form missing field):
- Explained in plain language, not technical jargon
- Appear inline next to the problem, not in a separate error page
- Include a specific action: "Remove 3 invalid emails → [VIEW ROWS]"
- Never clear the user's work (form stays populated)

**System errors** (API timeout, email delivery failure, LLM error):
- Displayed as red toast (stays until dismissed)
- Logged in system logs with technical details
- Agent node shows ERROR state (red, conflict-flash)
- Include a retry action when possible
- Never blame the user

**Example error message design:**

| ❌ Don't say | ✅ Say instead |
|---|---|
| "Error 422: Unprocessable entity" | "3 participants have invalid email formats. [VIEW AND FIX →]" |
| "Email send failed" | "4 emails failed to deliver. Likely cause: invalid addresses. [RETRY] [VIEW FAILED]" |
| "Scheduling error" | "Scheduler couldn't find a valid slot for 'ML Workshop'. [ADD MORE TIME SLOTS →]" |
| "Unknown error" | "Something went wrong with the Email Agent. [RETRY] If this continues, [CONTACT SUPPORT]" |

### The Agent Error Recovery Pattern

When an agent errors, the system does not quietly fail. The sequence:

1. Agent node: active color → red flash → red static
2. Log entry: `"agent_id → ✗ Failed: [plain English reason] · Retry 1/3"`
3. Toast: red, stays until dismissed
4. Auto-retry with exponential backoff (max 3 attempts)
5. If still failing after 3: "⚠ Email Agent requires attention. [VIEW DETAILS]" in topbar

The user is informed at every retry. They are never watching a spinner wonder if the system has frozen.

---

## 16. Motion as a Communication Layer

### The Principle: Every Animation Carries Meaning

SWARM-V4-NEURAL's animation system (defined in DESIGN.md) is built on a single constraint: **motion must communicate state, not merely decorate.**

| Animation | What It Communicates |
|---|---|
| `node-heartbeat` (2s, gentle) | "This agent is active and healthy" |
| `node-heartbeat` (0.8s, faster) | "This agent is working hard right now" |
| `edge-fire` (data packet) | "Data is moving from Agent A to Agent B" |
| `ripple-out` (single pulse, green) | "This task just completed" |
| `conflict-flash` (red, 3 cycles) | "A problem was detected here" |
| `approval-glow` (amber, continuous) | "I am waiting for your input" |
| `log-enter` (slide from left) | "New information just arrived" |
| `swarm-boot` (fade + unblur) | "The system is coming to life" |
| `scan-line` (background, ambient) | "The system is vigilant and monitoring" |

### The Animation Hierarchy

Not all animations compete for attention. They are layered:

**Background layer (barely perceptible):**
`scan-line` on background, `graph-breathe` on idle nodes

**Ambient layer (peripheral vision):**
`node-heartbeat` on active agents, edge drift on idle connections

**Event layer (requires glance):**
`log-enter` on new log entries, data packets on active edges

**Alert layer (demands attention):**
`conflict-flash`, `approval-glow`, `ripple-out` on completion

**Transition layer (full attention moment):**
`swarm-boot` sequence, conflict resolution choreography

Each layer operates at a different temporal scale. Background is continuous. Ambient is every 2 seconds. Event is triggered by new data. Alert is triggered by state changes. Transition is triggered by user action.

### The 60fps Commitment

The swarm graph must never drop below 60fps. A janky graph destroys the "living intelligence" metaphor — it makes the system look like a slow web app rather than a real-time intelligence platform. This is why `react-force-graph-2d` uses a canvas renderer (not SVG) and node count is capped at 120.

---

## 17. Information Hierarchy & Scanning Patterns

### The F-Pattern Override

Traditional web interfaces follow F-pattern scanning (top-heavy, left-dominant). ELS intentionally breaks this because the dashboard is a command view, not a reading view.

ELS uses a **radial attention model** centered on the Swarm Graph:

```
         [TOPBAR — global health]
                   │
    ┌──────────────┼──────────────┐
    │              │              │
[AGENTS]     [SWARM GRAPH]    [LOGS]
 quick           primary       context
 status         narrative      detail
    │              │              │
    └──────────────┼──────────────┘
                   │
         [BOTTOM TABS — detail work]
```

The eye starts at the topbar (global status), drops to the graph center (primary story), then checks left panel (agent specifics) or right panel (log details) depending on what the graph suggested looking at.

### Data-to-Ink Ratio

Every visible element must justify its presence. ELS applies a strict density discipline:

**High information density (always visible):**
- Agent status dots (color = status = one bit of info per pixel)
- Log timestamps (compact, monospace, left-aligned)
- Graph node positions (spatial memory = zero reading cost)

**Medium density (visible on need):**
- Log entry action text
- Agent badge status text
- Risk flag descriptions

**Low density (on demand only):**
- Full email content (behind preview modal)
- Agent detail history (behind drawer)
- Full analytics (behind tab)

This layering means the primary view is never cluttered, but full detail is always one click away.

---

## 18. Accessibility & Inclusive Design

### The Reduced Motion Philosophy

Reduced motion in ELS is not simply "turn off animations." It creates an **alternative communication system** for users who cannot process rapid motion.

**With reduced motion enabled:**
- Node status is communicated by color + text label (not pulse animation)
- Log entries appear instantly (not slide-in animation)
- Conflict is indicated by permanent red border (not flash animation)
- Approval pending is indicated by amber border + text (not glow pulse)
- Graph is frozen (no physics drift) — positions maintained

The information is identical. Only the delivery mechanism changes.

### Color + Non-Color Redundancy

Color is never the sole indicator of state. Every color state has a corresponding:
- Text label (ACTIVE, PROCESSING, ERROR)
- Icon (✓, ◌, ✗, ⚠, ⏸)
- Border treatment (thickness and style change, not just color)

A user with full achromatopsia (no color vision) can still read every agent state, every log entry status, and every risk flag severity from text and icons alone.

### Typography Accessibility

- Minimum body text: `0.875rem` (14px)
- Line height: `1.65` for body, `1.8` for logs — both above WCAG minimum
- Fira Code for logs: monospaced ensures alignment, easier to scan for time patterns
- All interactive elements have `focus-visible` ring (2px, `--agent-scheduler` cyan, 4px offset)
- No text-on-gradient — all text sits on solid dark backgrounds

---

## 19. Performance as UX

### Why Latency is a Trust Issue

In ELS, slow responses do not just feel bad — they actively undermine the "intelligent swarm" narrative. A system that takes 5 seconds to respond to a button click does not feel like an AI command center. It feels like a slow web form.

**Target performance benchmarks and their UX reasons:**

| Interaction | Target | UX Reason |
|---|---|---|
| Dashboard initial load | < 2s | First impression — slower = less competent |
| Agent status update (WebSocket) | < 200ms | Real-time requires feeling instantaneous |
| Log new entry animation | < 300ms total | Longer = user misses the entry appearing |
| LLM response (schedule, email) | < 5s | User's "willing to wait" threshold for AI generation |
| Conflict resolution response | < 2s | Dramatic effect depends on "fast" resolution |
| Gantt drag + drop | 60fps | Physics lag breaks the Gantt as an interface |

### Perceived Performance Techniques

**Loading skeletons:** When the dashboard first loads, agent badges show animated skeleton placeholders (pulsing opacity) rather than empty space or a spinner. The layout is stable immediately — only the data populates progressively.

**Optimistic UI:** When the organizer clicks "Approve," the approval card immediately collapses (optimistic) before the API response confirms. If the API fails, the card reappears with an error state. This makes approvals feel instant.

**LLM caching during demo:** The most critical LLM calls (schedule generation, email drafting) are cached after the first run during a demo session. Subsequent runs use cached outputs. This ensures the demo never stalls on an LLM response during a presentation.

**Streaming log entries:** Rather than waiting for all logs to load, the log panel streams entries via WebSocket as they are generated. The user sees the system working in real time rather than waiting for a complete response.

---

## 20. UX Anti-Patterns to Avoid

These are specific design choices that would undermine ELS's UX goals. They are listed here to prevent well-intentioned but damaging additions.

---

**❌ Modal overuse**
Don't put information in modals that could live in a panel or drawer. Modals block the swarm graph — the most important UI element. Reserve modals for: event creation, file upload, conflict injection. Everything else uses drawers or in-panel UI.

---

**❌ Success theater without substance**
Don't play a big confetti animation when an email sends. The user is managing a technical event, not winning a lottery. Success feedback should be professional: green ripple + green toast + log entry. Proportionate to the action.

---

**❌ Auto-sending anything without approval**
Never bypass the approval gate "just this once" even for small batches. Once users discover the system can send without approval, they lose trust in the gate entirely. The gate must be 100% reliable.

---

**❌ Exposing technical errors raw**
"LLM rate limit exceeded — 429 error" should never reach the user interface. Translate every technical error to plain English with a human action. The user should never see HTTP status codes, stack traces, or API error messages.

---

**❌ Overanimating**
More animation is not better. Every animation must justify its existence. Background particle effects, non-functional motion, decorative transitions — all of these tax the user's attention budget. If the graph is already animated, the log panel doesn't also need animated background gradients.

---

**❌ Making idle state look broken**
When no swarm is running, the dashboard should look calm, not empty. Idle nodes should still have the ambient `graph-breathe` animation. The log panel should show historical entries. Agents should show IDLE status with neutral styling. Empty ≠ broken.

---

**❌ Hiding the AI's reasoning**
"Schedule updated" is not enough. "Session moved to Room B · 15:30 — Speaker conflict resolved" is the minimum. The AI must show its work. Hiding reasoning to appear more magical backfires — it removes the explainability that builds trust.

---

**❌ Giving agents identical visual treatment**
If all agents look the same (same color, same icon, same treatment), users cannot build the spatial memory of the agent registry. Each agent must be visually distinctive enough to be recognized at a glance without reading its name.

---

## 21. Success Metrics & Validation

### Quantitative UX Metrics (Demo Performance)

| Metric | Target |
|---|---|
| Time from sign-in to swarm running | < 3 minutes |
| Time to understand agent status panel | < 30 seconds (first use) |
| Time to find and approve pending actions | < 15 seconds |
| Time for conflict demo (inject → resolved → notified) | < 45 seconds observable |
| Number of judge questions answered by the graph alone | ≥ 3 (no verbal explanation needed) |

### Qualitative UX Signals (What a Successful Demo Looks Like)

The following reactions from judges/evaluators indicate UX success:

- "I can see exactly what each agent is doing" → Transparency achieved
- "It fixed the conflict by itself?" → Automation trust achieved
- "And it notified the attendees automatically?" → Thoroughness perceived
- "Can I see what email it's going to send?" → Controllability accessible
- Unprompted mouse click on graph node → Graph intuitiveness confirmed
- "What does this amber glow mean?" → Attention hierarchy working

### The Three-Question Test

After a 5-minute demo, the UX passes if a first-time observer can answer:

1. **"Which agents are active right now?"** → They should point to the graph or left panel without hesitation.
2. **"What did the AI just do?"** → They should read the last 3 log entries.
3. **"What do I need to do?"** → They should identify the amber approval card or notification bell.

If all three answers come without guidance, the information hierarchy is working.

---

## 22. UX Principles Master Reference

The following is the complete, prioritized governing ruleset for all future UX decisions in ELS. When a design choice is unclear, apply these principles in order.

---

### Principle 1 — Transparency is non-negotiable
Every automated action must be visible in the interface before, during, and after execution. Silent automation is not allowed. If the AI does something the user didn't see, trust has been violated.

### Principle 2 — Control before automation
The user must always be able to override any AI decision. If an override path doesn't exist, it must be added before the feature ships. Automation that cannot be reversed is not a feature — it is a liability.

### Principle 3 — State must always be legible
At any moment, a user should be able to answer "what is the system doing right now" by looking at the interface for 5 seconds. If they cannot, the information hierarchy has failed.

### Principle 4 — Errors must educate, not alarm
Error messages are not alerts for the system's benefit. They are instructions for the user's benefit. Every error message must answer: what happened, why, and what to do next.

### Principle 5 — Motion earns attention, not commands it
Animations communicate meaning. They are not decorations. Any animation that does not convey state change, task progress, or system event should be removed.

### Principle 6 — Approval gates are inviolable
The system never sends emails, publishes posts, or makes external communications without explicit organizer approval. This rule has no exceptions. It is the foundation of AI trust in ELS.

### Principle 7 — The graph tells the story
The swarm graph is the primary communication vehicle. Any information that can be communicated visually in the graph should be. Text and logs are supplementary, not primary.

### Principle 8 — Cognitive load belongs on the AI, not the user
Every manual task that can be automated should be automated. Every decision the AI can make should be made by the AI (with disclosure). The user's cognitive budget is for judgment, approval, and oversight — not for scheduling, drafting, and formatting.

### Principle 9 — Performance is design
A slow response is a broken experience. Latency targets are design requirements, not engineering suggestions. If a feature cannot meet its latency target, the feature should be redesigned before it ships.

### Principle 10 — Consistency builds fluency
The same state must always look the same. Active agents are always cyan. Errors are always red. Approvals are always amber. A system that uses color, animation, or typography inconsistently forces the user to re-learn the interface on every session.

---

*UX.md v2.0 — Event Logistics Swarm | Neurathon26 Grand Finale*
*Theme: SWARM-V4-NEURAL*
