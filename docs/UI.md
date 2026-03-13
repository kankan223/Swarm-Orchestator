# UI.md — Event Logistics Swarm
### Interface Workflow, Interaction Logic & UX Specification
**Theme:** SWARM-V4-NEURAL | **Version:** 2.0

> This document defines the complete user journey, screen-by-screen interaction model, component behavior, and system feedback patterns for the ELS interface. Engineers and designers should treat this as the single source of truth for how the UI behaves — what happens on every click, hover, load, and agent event.

---

## Table of Contents

1. [Global UI Architecture](#1-global-ui-architecture)
2. [Navigation Hierarchy](#2-navigation-hierarchy)
3. [Landing Page Workflow](#3-landing-page-workflow)
4. [Authentication Flow](#4-authentication-flow)
5. [Swarm Dashboard — Layout & Structure](#5-swarm-dashboard--layout--structure)
6. [Dashboard Initialization Sequence](#6-dashboard-initialization-sequence)
7. [Agent Registry Panel (Left)](#7-agent-registry-panel-left)
8. [Swarm Graph — Center Panel](#8-swarm-graph--center-panel)
9. [Live System Logs Panel (Right)](#9-live-system-logs-panel-right)
10. [Control Rail & Command Actions](#10-control-rail--command-actions)
11. [Event Creation Workflow](#11-event-creation-workflow)
12. [Participant Upload Workflow](#12-participant-upload-workflow)
13. [Swarm Activation Workflow](#13-swarm-activation-workflow)
14. [Schedule Generation & Visualization](#14-schedule-generation--visualization)
15. [Conflict Detection & Resolution Workflow](#15-conflict-detection--resolution-workflow)
16. [Email Automation Workflow](#16-email-automation-workflow)
17. [Social Media Automation Workflow](#17-social-media-automation-workflow)
18. [Human-in-the-Loop Approval Workflow](#18-human-in-the-loop-approval-workflow)
19. [Notification & Feedback System](#19-notification--feedback-system)
20. [Agent Detail Drawer](#20-agent-detail-drawer)
21. [Risk Detection Panel](#21-risk-detection-panel)
22. [Analytics Panel](#22-analytics-panel)
23. [Settings & Preferences](#23-settings--preferences)
24. [Complete User Journey](#24-complete-user-journey)
25. [UX Principles & Interaction Rules](#25-ux-principles--interaction-rules)

---

## 1. Global UI Architecture

The ELS interface is organized into **three distinct environments**, each with its own layout, navigation logic, and purpose. Users flow through them sequentially during an event lifecycle.

```
┌─────────────────────────────────────────────────────────────────────┐
│  ENVIRONMENT 1: LANDING INTERFACE                                   │
│  Purpose: introduce the system, generate trust, drive sign-up       │
│  Route:   /                                                         │
│  State:   public, no auth required                                  │
└──────────────────────────┬──────────────────────────────────────────┘
                           │ [SIGN IN] or [INITIALIZE SWARM]
┌──────────────────────────▼──────────────────────────────────────────┐
│  ENVIRONMENT 2: SWARM COMMAND DASHBOARD                             │
│  Purpose: primary command center, swarm visualization, live ops     │
│  Route:   /dashboard                                                │
│  State:   authenticated, event selected                             │
└──────────────────────────┬──────────────────────────────────────────┘
                           │ [MANAGE EVENT] or [VIEW SCHEDULE]
┌──────────────────────────▼──────────────────────────────────────────┐
│  ENVIRONMENT 3: EVENT MANAGEMENT WORKSPACE                          │
│  Purpose: detailed views — schedule, emails, approvals, analytics   │
│  Routes:  /events/[id]/schedule                                     │
│           /events/[id]/emails                                       │
│           /events/[id]/approvals                                    │
│           /events/[id]/analytics                                    │
└─────────────────────────────────────────────────────────────────────┘
```

### Global Chrome Elements (present in all environments)

| Element | Location | Behavior |
|---|---|---|
| **Topbar** | Fixed top, 56px | Transparent on landing, frosted glass on dashboard |
| **Logo** | Top-left | Hexagon mark + "ELS" in Fira Code — click returns to dashboard |
| **System Status Pill** | Top-center | Shows active event name + swarm status dot |
| **Notification Bell** | Top-right | Badge count of pending approvals + unread alerts |
| **User Avatar** | Top-right | Dropdown: Settings, Docs, Sign Out |

---

## 2. Navigation Hierarchy

```
/                           Landing page
│
├── /sign-in                Authentication
│
└── /dashboard              Swarm Command Dashboard
    │
    ├── /events              Event list
    │   ├── /events/new      Create new event
    │   └── /events/[id]     Event overview
    │       ├── /schedule    Gantt schedule view
    │       ├── /emails      Email campaign manager
    │       ├── /social      Social media queue
    │       ├── /approvals   Pending approval queue
    │       ├── /volunteers  Volunteer assignments
    │       └── /analytics   Event analytics
    │
    ├── /agents              Agent registry + detail
    ├── /logs                Full system log viewer
    └── /settings            System preferences
```

### Tab Navigation Inside Dashboard

The dashboard has a persistent **bottom tab rail** that switches the bottom panel content without leaving the command view:

```
[ SCHEDULE ]  [ APPROVALS (2) ]  [ RISK FLAGS (1) ]  [ ANALYTICS ]  [ SOCIAL QUEUE ]
```

Tab badge counts update in real time via WebSocket.

---

## 3. Landing Page Workflow

### 3.1 Initial Load Sequence

The landing page entrance is choreographed — every element enters in a precise order to build perceived intelligence.

```
Timeline (ms)   Element                     Animation
──────────────────────────────────────────────────────────────────
0               Background grid             Fade in (opacity 0→1, 800ms)
100             WebGL mesh nodes spawn      Stagger in 30ms per node
200             Navbar                      Slide down (y: -64→0, ease-snap)
400             Hero label                  Fade + blur in ("MULTI-AGENT AI PLATFORM")
500             Hero title line 1 "THE"     Slide up (y:40→0) + blur clear
600             Hero title line 2 "SWARM"   Slide up, staggered
700             Hero title line 3 "INTELLIGENCE NETWORK." Same
900             Subtitle paragraph          Fade in
1100            CTA buttons                 Scale up from 0.9 with spring
1300            Floating dashboard card     Drift in from right (x:60→0)
1600            Stats bar counters          Begin counting up from 0
2000+           Feature cards               Stagger in on scroll trigger
```

---

### 3.2 Hero Section Interaction Map

```
┌─────────────────────────────────────────────────────────────────────┐
│  [WebGL mesh — full viewport canvas]                                │
│                                                                     │
│   ◈ MULTI-AGENT AI ORCHESTRATION PLATFORM                           │
│                                                                     │
│   THE SWARM                                                         │
│   INTELLIGENCE         ┌──────────────────────────────────┐        │
│   NETWORK.             │  ● SWARM ACTIVE    LIVE           │        │
│                        │                                   │        │
│   Automate the entire  │  [mini swarm graph, animated]    │        │
│   operational life-    │                                   │        │
│   cycle of large-scale │  10:14 Schedule generated ✓       │        │
│   technical events.    │  10:14 5 posts queued     ✓       │        │
│                        │  10:15 Conflict resolved  ✓       │        │
│   [INITIALIZE SWARM ▶] │                                   │        │
│   [DEVELOPER API  ↗]   │  ████ 50/50 emails sent           │        │
│                        └──────────────────────────────────┘        │
│                          (parallax: rotates -8°→0 on scroll)       │
│                                                                     │
│  ╱ 8 Agents Active ╲  ╱ < 2s Response ╲  ╱ 100% Automated ╲       │
└─────────────────────────────────────────────────────────────────────┘
```

**WebGL Mesh behavior:**

| Trigger | Response |
|---|---|
| Mouse move | Nodes within 120px radius drift toward cursor |
| Mouse hover node | Node glows brighter, label appears, connected edges highlight |
| Mouse click anywhere | Sends a pulse ripple from click point through nearest node cluster |
| Every 3 seconds (auto) | Random agent node brightens and fires a "task" — pulse travels to connected node |
| Scroll down | Mesh parallax shifts upward, nodes de-focus |

---

### 3.3 Feature Bento Grid Interactions

Each feature card responds to hover with a **unique inner animation** specific to its agent:

| Card | Hover Animation |
|---|---|
| **Agent Orchestration** | Mini animated graph nodes begin circulating inside card |
| **Dynamic Scheduling** | Gantt bar segments slide in from left one by one |
| **Email Automation** | Envelope icon opens, recipient count ticks up |
| **Social Media AI** | 3 post cards stack-slide in from bottom |
| **Risk Detection** | Amber warning rings pulse outward from center icon |
| **Human Override** | Approval gate dims → user clicks → turns green |

Mouse tracking: each card's radial glow follows the cursor position via CSS `--mouse-x` / `--mouse-y` custom properties updated in JavaScript.

---

### 3.4 Landing Page CTAs

```
[INITIALIZE SWARM ▶]    →  Scroll to demo section OR sign in → dashboard
[DEVELOPER API  ↗]      →  Opens /docs in new tab
[SIGN IN]  (navbar)     →  Goes to /sign-in
```

On mobile, both CTA buttons stack vertically and the floating dashboard card is hidden.

---

## 4. Authentication Flow

### 4.1 Sign-In Screen

```
┌─────────────────────────────────────────┐
│                                         │
│   ⬡ ELS                                 │
│   Event Logistics Swarm                 │
│                                         │
│   Sign in to your command center        │
│                                         │
│   [  Email address              ]       │
│   [  Password                   ]       │
│                                         │
│   [   SIGN IN   ]                       │
│                                         │
│   ─────── or continue with ─────────   │
│                                         │
│   [  Google  ]   [  GitHub  ]           │
│                                         │
│   Don't have access? Request invite     │
│                                         │
└─────────────────────────────────────────┘
```

**Background:** Same dark grid as landing, but no WebGL mesh — replaced with a single slow-pulsing hexagon node centered behind the form.

**After successful sign-in:**
- Route: `/dashboard`
- Transition: form fades out (300ms) → dashboard fades in with full `swarm-boot` animation sequence

**Failed sign-in:**
- Input fields flash red border (conflict-flash animation, 2 cycles)
- Shake animation on form (translateX -4→4→0, 300ms)
- Error message slides down below password field

---

## 5. Swarm Dashboard — Layout & Structure

### 5.1 Persistent Layout

```
┌─────────────────────────────────────────────────────────────────────┐
│  TOPBAR (56px, fixed)                                               │
│  [⬡ ELS]  TechSummit 2026  ·  ● SWARM ACTIVE  [PAUSE] [⚙] [🔔2]   │
├───────────┬──────────────────────────────────┬──────────────────────┤
│           │                                  │                      │
│  AGENT    │       SWARM GRAPH                │    SYSTEM LOGS       │
│  REGISTRY │       CENTER PANEL               │    RIGHT PANEL       │
│  (240px)  │       (fluid width)              │    (320px)           │
│           │                                  │                      │
│           │  react-force-graph-2d canvas     │  Fira Code font      │
│           │  Hexagon agent nodes             │  Auto-scroll         │
│           │  Circular task nodes             │  Color-coded         │
│           │  Animated edge packets           │  Filter dropdown     │
│           │                                  │                      │
├───────────┴──────────────────────────────────┴──────────────────────┤
│  CONTROL RAIL (48px)                                                │
│  [CREATE EVENT] [UPLOAD CSV] [RUN SWARM ▶] [ADD CONFLICT] [EXPORT] │
├─────────────────────────────────────────────────────────────────────┤
│  BOTTOM TAB PANEL (variable height, collapsible)                    │
│  [ SCHEDULE ] [ APPROVALS (2) ] [ RISK FLAGS (1) ] [ ANALYTICS ]   │
└─────────────────────────────────────────────────────────────────────┘
```

### 5.2 Panel Sizing & Responsiveness

| Viewport | Left Panel | Center | Right Panel | Bottom Tabs |
|---|---|---|---|---|
| ≥ 1440px | 240px fixed | fluid | 320px fixed | full |
| 1024–1439px | 200px fixed | fluid | 280px fixed | full |
| 768–1023px | Drawer (off-canvas) | full | Drawer | tabs only |
| < 768px | Bottom sheet | full viewport | Bottom sheet | tabs |

---

## 6. Dashboard Initialization Sequence

When the user first lands on `/dashboard` or selects an event:

```
0ms     Dashboard shell renders (topbar + empty panels)
100ms   Agent Registry panel slides in from left (panelVariants)
200ms   System Logs panel slides in from right
300ms   Swarm Graph canvas initializes — black canvas visible
500ms   Agent nodes fade into graph with node-heartbeat start stagger
        (each agent node: 80ms delay between them)
800ms   Task nodes spawn between agents (if event data exists)
1000ms  Edges draw in one by one (animated stroke-dasharray)
1200ms  Bottom tab panel rises up
1400ms  Control rail buttons fade in (stagger 60ms each)
1600ms  Metrics in any open bottom tab count up from zero
```

**Loading state** (while data fetches):
- Agent Registry shows 6 skeleton badges (pulsing opacity 0.3↔0.7)
- Graph shows 6 placeholder hex rings pulsing
- Log panel shows "Connecting to swarm..." in muted text with ellipsis animation

**Error state** (if API unreachable):
- All panels show a subtle red border flash (conflict-flash, 2 cycles)
- Center panel shows: "⚠ Swarm connection failed. [RETRY]"

---

## 7. Agent Registry Panel (Left)

### 7.1 Panel Structure

```
┌──────────────────────────────┐
│  AGENTS                   6  │  ← section label + count badge
│  ─────────────────────────   │
│                              │
│  ┌──────────────────────┐    │
│  │ ● Scheduler          │    │  ← cyan left border (2px)
│  │   ACTIVE · 3 tasks   │    │  ← status + task count
│  └──────────────────────┘    │
│                              │
│  ┌──────────────────────┐    │
│  │ ◉ Email Agent        │    │  ← violet left border, dot pulses
│  │   PROCESSING         │    │
│  └──────────────────────┘    │
│                              │
│  ┌──────────────────────┐    │
│  │ ⏸ Social Agent       │    │  ← amber border + approval-glow
│  │   AWAITING APPROVAL  │    │
│  └──────────────────────┘    │
│                              │
│  ┌──────────────────────┐    │
│  │ ○ Volunteer Agent    │    │  ← gray, no animation
│  │   IDLE               │    │
│  └──────────────────────┘    │
│                              │
│  ┌──────────────────────┐    │
│  │ ⚠ Risk Agent         │    │  ← amber, warning indicator
│  │   1 FLAG ACTIVE      │    │
│  └──────────────────────┘    │
│                              │
│  ┌──────────────────────┐    │
│  │ ○ Analytics Agent    │    │
│  │   IDLE               │    │
│  └──────────────────────┘    │
│                              │
│  [+ REQUEST AGENT]           │  ← ghost button, bottom of panel
└──────────────────────────────┘
```

### 7.2 Agent Badge Status Mapping

| Status | Left Border | Dot | Animation | Label Color |
|---|---|---|---|---|
| ACTIVE | `--agent-*` color | Solid, glowing | `node-heartbeat` 2s | `--text-accent` |
| PROCESSING | `--status-process` | Pulsing violet | `node-heartbeat` 0.8s | Violet |
| AWAITING APPROVAL | `--status-waiting` | Amber | `approval-glow` 2s | Amber |
| IDLE | `--border-dim` | Gray, no glow | None | `--text-muted` |
| ERROR | `--status-error` | Red flash | `conflict-flash` | Red |
| COMPLETED | `--status-success` | Green ripple | `ripple-out` once | Green |

### 7.3 Agent Badge Interactions

**Hover:**
- Background lifts from `--bg-surface` to `--bg-overlay` (150ms)
- Left border glow intensifies (box-shadow spreads to 8px)
- Cursor becomes pointer

**Click:**
- Badge gets `active` state — brighter border, subtle scale(1.02)
- Corresponding node in Swarm Graph brightens to full opacity
- All other nodes dim to 40% opacity
- Agent Detail Drawer opens from right edge (see Section 20)

**Right-click / long-press (mobile):**
- Context menu appears: "View Logs" | "Pause Agent" | "Reset Agent"

---

## 8. Swarm Graph — Center Panel

### 8.1 Graph Anatomy

The swarm graph is the **primary visual** of the entire product. It must always feel alive.

```
                    [⬡ SCHEDULER]
                   /     |     \
                  /      |      \
     [⬡ EMAIL] ──┼──  [TASK]    ──[⬡ SOCIAL]
                  \      |      /
                   \     |     /
               [⬡ VOLUNTEER]  [⬡ RISK]
                         |
                    [⬡ ANALYTICS]

Edges = communication links (dimly lit when idle, bright when active)
Hexagonal nodes = agents
Circular nodes = active tasks (spawn mid-edge, dissolve on completion)
```

### 8.2 Node Visual States

| State | Appearance | Animation |
|---|---|---|
| **Idle** | Dim fill (30% opacity), no glow | Gentle slow drift (physics) |
| **Active** | Full color fill + glow ring | `node-heartbeat` 2s |
| **Processing** | Violet inner glow | `node-heartbeat` 0.8s (faster) |
| **Selected** | Brightest fill, thick border ring | Static glow |
| **Conflict** | Red flash | `conflict-flash` 3 cycles |
| **Resolved** | Green ripple emanates | `ripple-out` once, then back to active |
| **Waiting** | Amber pulsing ring | `approval-glow` 2s |

### 8.3 Edge Visual States

| State | Appearance |
|---|---|
| **Idle** | Very dim line (`#1C2537`, 0.5px) |
| **Active** | Colored dashed line (agent identity color, 2px, animated dashOffset) |
| **Data transfer** | Bright colored line + glowing dot traveling source → target |
| **Conflict link** | Red pulsing line |
| **Resolved link** | Sweeps from red to green over 600ms |

### 8.4 Graph Interactions

**Hover node:**
- Node scales to 1.15 (spring animation)
- Label brightens from muted to full white
- All edges from this node illuminate
- Tooltip appears: agent name, status, last action, tasks completed

**Click node:**
- Node scales to 1.2 briefly (spring) then settles at 1.05
- `ripple-out` animation fires once
- All other nodes dim to 35% opacity
- Clicked node's edges become brighter
- Agent Detail Drawer opens (Section 20)

**Click empty space:**
- All nodes return to normal opacity (300ms transition)
- Any open drawer closes
- Deselects all

**Click task node (circular):**
- Shows mini tooltip: task name, assigned agent, status, time started

**Zoom & Pan:**
- Mouse wheel: zoom in/out
- Click + drag on empty space: pan
- Double-click: zoom to fit all nodes
- On mobile: pinch to zoom, two-finger drag to pan

**Graph toolbar (top-right corner of panel):**

```
[ ⊞ FIT VIEW ]  [ ⊡ RESET ]  [ ⊕ ZOOM+ ]  [ ⊖ ZOOM- ]
```

### 8.5 Live Graph Behavior During Swarm Run

```
Swarm activation → all agent nodes light up (80ms stagger)
                     ↓
Scheduler active → cyan node pulses fast, task nodes spawn around it
                     ↓
Task complete → task node glows green → dissolves with ripple
                     ↓
Handoff to Email → data packet dot travels edge cyan→violet
                     ↓
Email processing → violet node pulses, task nodes spawn
                     ↓
Approval gate → Email node turns amber (approval-glow)
                     ↓
Approval granted → amber → green sweep, data packet fires to next agent
                     ↓
Conflict detected → target nodes flash red, conflict edge appears
                     ↓
Resolution → nodes shift positions (physics), edge sweeps green
                     ↓
Completion → all nodes ripple green, then settle to idle
```

---

## 9. Live System Logs Panel (Right)

### 9.1 Panel Structure

```
┌────────────────────────────────────────────┐
│  SYSTEM LOGS                  [FILTER ▾]  │
│  ────────────────────────────────────────  │
│  > 10:14:32  sched  Starting run      ◌   │  spinning dot
│  > 10:14:38  sched  Schedule gen.     ✓   │  ← cyan left-rail
│  > 10:14:39  social Starting run      ◌   │
│  > 10:14:45  social 5 posts ready     ✓   │  ← blue left-rail
│  > 10:14:46  gate   Approval pause    ⏸   │  ← amber left-rail
│  > 10:17:03  gate   Resumed           ✓   │  ← green
│  > 10:17:04  email  Sending 50...     ◌   │  ← violet left-rail
│  > 10:17:29  email  50/50 sent        ✓   │
│  > 10:17:32  risk   ⚠ Low coverage        │  ← amber, bold text
│  > 10:18:00  sched  ✗ Conflict det.       │  ← red flash on entry
│  > 10:18:01  sched  ✓ Resolved        ✓   │  ← green
│                                            │
│  ─────────────────────────────────────    │
│  ↓ 3 NEW  ·  AUTO SCROLL  ·  [PAUSE]     │  ← scroll state bar
└────────────────────────────────────────────┘
```

### 9.2 Log Entry Behavior

**New entry arrival:**
1. Entry slides in from left (`log-enter` animation, 300ms)
2. If status is `ERROR` — brief red left flash before settling to red rail
3. If status is `WARNING` — amber flash
4. Panel auto-scrolls to show new entry (if user hasn't manually scrolled up)

**User scrolls up manually:**
- Auto-scroll pauses immediately
- "↓ N NEW" badge appears at bottom of panel (amber, pulsing)
- Click badge: instantly scrolls back to bottom, auto-scroll resumes

**Log entry hover:**
- Row background slides in from left (`--bg-overlay`, 150ms)
- Expands to show full details if truncated
- Shows "COPY" icon on far right

**Filter dropdown:**
```
All Agents
────────
Scheduler Agent
Email Agent
Social Agent
Risk Agent
Volunteer Agent
────────
Errors Only
Warnings Only
Approvals Only
────────
Export Logs (CSV)
```

Filter applies instantly — non-matching entries fade out (not removed from DOM, hidden with opacity + height 0 animation).

### 9.3 Log Color Coding

| Agent | Left Rail Color | Token |
|---|---|---|
| Scheduler | Cyan | `--agent-scheduler` |
| Email | Violet | `--agent-email` |
| Social | Blue | `--agent-social` |
| Volunteer | Emerald | `--agent-volunteer` |
| Risk | Amber | `--agent-risk` |
| Analytics | Pink | `--agent-analytics` |
| System / Gate | White muted | `--text-muted` |

| Status Icon | Meaning |
|---|---|
| `◌` spinning | Currently running |
| `✓` green | Completed successfully |
| `⏸` amber | Waiting for approval |
| `⚠` amber | Warning / attention needed |
| `✗` red | Error / failed |

---

## 10. Control Rail & Command Actions

### 10.1 Rail Layout

```
[+ CREATE EVENT]  [↑ UPLOAD CSV]  [▶ RUN SWARM]  [⚡ ADD CONFLICT]  [↓ EXPORT]
```

All buttons are 36px tall, text in `Syne` font, `0.8rem`, uppercase with letter-spacing.

### 10.2 Button Behaviors

**[CREATE EVENT]** — Ghost button (transparent fill, cyan border)
- Hover: border glows, text brightens
- Click: Event Creation modal slides up from bottom

**[UPLOAD CSV]** — Ghost button (transparent fill, violet border)
- Hover: violet border glow
- Click: File upload drawer opens from bottom

**[RUN SWARM ▶]** — Primary button (cyan fill, dark text)
- Disabled until event exists + participants uploaded
- Hover: lifts + shine sweep animation
- Click: Full swarm activation sequence (see Section 13)
- While running: becomes [⏸ PAUSE SWARM] (amber fill)

**[ADD CONFLICT ⚡]** — Warning button (transparent, amber border)
- Only enabled while swarm is active
- Click: Opens conflict injection dialog
- Purpose: demo tool to showcase conflict resolution

**[EXPORT]** — Ghost button (transparent, muted border)
- Click: Dropdown: "Export Schedule (CSV)" | "Export Logs" | "Export Participant Report"

---

## 11. Event Creation Workflow

### 11.1 Modal Entrance

User clicks `[CREATE EVENT]`:
- Dark overlay fades in (opacity 0→0.7, 200ms)
- Modal slides up from bottom (y: 100%→0, ease-snap, 400ms)
- First input field auto-focuses

### 11.2 Form Layout

```
┌──────────────────────────────────────────────────────────┐
│  CREATE NEW EVENT                             [✕ CLOSE]  │
│  ──────────────────────────────────────────────────────  │
│                                                          │
│  EVENT NAME                                              │
│  [                                          ]            │
│                                                          │
│  DESCRIPTION                                             │
│  [                                          ]            │
│  [                                          ]            │
│                                                          │
│  START DATE & TIME             END DATE & TIME           │
│  [  Mar 15, 2026  ] [09:00]   [  Mar 15, 2026  ] [18:00]│
│                                                          │
│  VENUE                                                   │
│  [                                          ]            │
│                                                          │
│  SESSION BUILDER                     [+ ADD SESSION]     │
│  ┌────────────────────────────────────────────────────┐  │
│  │ ⬡  Opening Keynote  │ Bob Chen  │  60 min  │  [✕]  │  │
│  │ ⬡  AI Workshop      │ —         │  45 min  │  [✕]  │  │
│  └────────────────────────────────────────────────────┘  │
│                                                          │
│  ROOMS                                     [+ ADD ROOM]  │
│  ┌─────────────────────────────┐                         │
│  │ Main Auditorium  │  350 cap │                         │
│  └─────────────────────────────┘                         │
│                                                          │
│         [ CANCEL ]            [ CREATE EVENT → ]         │
└──────────────────────────────────────────────────────────┘
```

### 11.3 Validation Behavior

**Inline validation** fires `onBlur` (not on every keystroke):
- Empty required field: red border + shake (translateX, 200ms) + error text slides down
- Valid field: green checkmark icon fades in on the right

**Submit with errors:**
- All invalid fields flash simultaneously
- Form scrolls to first error
- Submit button shakes (spring, 300ms)

### 11.4 Success State

User clicks `[CREATE EVENT →]`:
1. Button shows loading spinner (replace text, 300ms)
2. API call completes
3. Modal slides back down (400ms)
4. Overlay fades out
5. Toast notification: "TechSummit 2026 created" (green, bottom-right, 4s)
6. New event node appears in Swarm Graph (spawn animation, scale 0→1, spring)
7. System log entry: `system  →  Event created: TechSummit 2026  ✓`

---

## 12. Participant Upload Workflow

### 12.1 Upload Drawer

User clicks `[UPLOAD CSV]`:
- Bottom drawer slides up (height 0→400px, ease-snap, 350ms)

```
┌──────────────────────────────────────────────────────────┐
│  UPLOAD PARTICIPANTS                          [✕ CLOSE]  │
│  ──────────────────────────────────────────────────────  │
│                                                          │
│  ┌──────────────────────────────────────────────────┐   │
│  │                                                  │   │
│  │    ⊞                                             │   │
│  │    DRAG & DROP YOUR PARTICIPANT FILE             │   │
│  │                                                  │   │
│  │    Accepts .csv or .xlsx — max 10MB              │   │
│  │                                                  │   │
│  │    [  BROWSE FILES  ]                            │   │
│  │                                                  │   │
│  └──────────────────────────────────────────────────┘   │
│                                                          │
│  REQUIRED COLUMNS: Name · Email · Role                   │
│                                                          │
└──────────────────────────────────────────────────────────┘
```

**Drop zone states:**

| State | Visual |
|---|---|
| Default | Dashed border (`--border-dim`), icon centered |
| Drag-over | Border glows cyan, background brightens slightly, icon scales up |
| Invalid file type | Border turns red + shake animation |
| Processing | Spinner replaces icon, "Parsing..." text |

### 12.2 Post-Upload Preview State

After file processes successfully:

```
┌──────────────────────────────────────────────────────────┐
│  ✓  participants.csv  ·  342 rows  ·  4 columns          │
│                                                          │
│  PREVIEW (first 5 rows)                                  │
│  ┌──────────────────────────────────────────────────┐   │
│  │ Name          Email                Role           │   │
│  │ Alice Sharma  alice@techsummit.in  attendee        │   │
│  │ Bob Chen      bob@techsummit.in    speaker         │   │
│  │ Carol Mendes  carol@techsummit.in  speaker         │   │
│  │ David Park    david@techsummit.in  volunteer       │   │
│  │ Eva Torres    eva@techsummit.in    attendee        │   │
│  └──────────────────────────────────────────────────┘   │
│                                                          │
│  ⚠  3 invalid email addresses detected  [VIEW ERRORS]   │
│                                                          │
│  BREAKDOWN:  Attendees 280  ·  Speakers 12  ·  Volunteers 50  │
│                                                          │
│      [ REUPLOAD ]              [ CONFIRM & IMPORT → ]    │
└──────────────────────────────────────────────────────────┘
```

**[VIEW ERRORS]** expands an inline list of invalid rows with row number, value, and suggested fix.

**[CONFIRM & IMPORT →]:**
1. Button shows progress: "Importing 342 participants..."
2. Progress bar fills across button (cyan, width animates 0→100%)
3. Drawer closes
4. Metrics card in dashboard updates (counter ticks from 0→342)
5. Email Agent badge shows "READY" status
6. Toast: "342 participants imported"

---

## 13. Swarm Activation Workflow

### 13.1 Pre-Activation Checklist

`[RUN SWARM ▶]` button is disabled until:
- ✅ Event created
- ✅ Participants imported
- ✅ At least 1 session defined

If user clicks while disabled, a tooltip appears: "Complete event setup first → [VIEW CHECKLIST]"

### 13.2 Activation Sequence (full choreography)

```
0ms     User clicks [RUN SWARM ▶]
        → Button: text swaps to "INITIALIZING...", spinner appears
        → Button color transitions cyan → violet (300ms)

200ms   System log: "system  →  Swarm initialization started"

300ms   All agent nodes in graph illuminate (stagger 80ms each)
        → Each node: opacity 0.3→1, scale 0.9→1 (spring)
        → Glow rings appear

600ms   Edges begin drawing in one by one (stroke-dasharray animation)
        → Each edge: 200ms draw, 50ms stagger between edges

1000ms  System log: "scheduler  →  Generating schedule..."
        → Scheduler node pulses fast (0.8s heartbeat)
        → Task nodes spawn around Scheduler

1400ms  Schedule generated
        → Task nodes dissolve with green ripple
        → Schedule tab badge updates
        → System log: "scheduler  →  Schedule generated: 8 sessions  ✓  (1.2s)"

1600ms  Data packet travels Scheduler → Social Agent edge (cyan dot)
        → Social Agent activates (blue glow begins)

1900ms  System log: "social  →  Generating campaign posts..."

2400ms  Social Agent completes
        → 5 social post cards appear in Social Queue tab
        → System log: "social  →  5 posts ready for approval  ✓"
        → Social Agent node turns amber (awaiting approval)

2600ms  Data packet travels Scheduler → Email Agent edge
        → Email Agent activates (violet glow)

2800ms  System log: "email  →  Preparing 342 personalized emails..."
        → Email node shows spinning task nodes

3200ms  Approval gate activates
        → TOPBAR: Notification bell badge shows "2"
        → Bottom Approvals tab badge shows "(2)"
        → System log: "gate  →  ⏸  2 actions awaiting approval"
        → Social Agent + Email Agent nodes turn amber

3400ms  [RUN SWARM ▶] becomes [⏸ PAUSE SWARM] (amber fill)
        → Control rail shows active state
```

### 13.3 Swarm Running State

While swarm is active:
- Topbar system status pill: `● SWARM ACTIVE` (cyan dot, `node-heartbeat`)
- Graph continuously shows data packets moving between nodes
- Log panel auto-scrolling
- Control rail: `[⏸ PAUSE]` button is amber

---

## 14. Schedule Generation & Visualization

### 14.1 Gantt View (Schedule Tab)

```
SCHEDULE — TechSummit 2026          [+ ADD SESSION]  [EXPORT]  [⟳ REGENERATE]

          09:00   09:30   10:00   10:30   11:00   11:30   12:00
──────────────────────────────────────────────────────────────────────
Main Hall [════════ Opening Keynote ════════]        [──BREAK──]
Room A              [── AI Workshop ──]    [Cloud Talk]
Room B                       [── ML Workshop ───────────]
Seminar                 [Panel Discussion ────────────]
──────────────────────────────────────────────────────────────────────
                                           ↑ CONFLICT (red indicator)
```

**Gantt entry animations:**
- On first generation: bars slide in from left, each with 40ms stagger
- Track rows fade in top-to-bottom
- Time axis ticks count up from start time

**Session bar interactions:**

| Action | Behavior |
|---|---|
| Hover bar | Tooltip: session name, speaker, room, duration, attendees |
| Click bar | Opens session detail side panel |
| Drag bar | Bar lifts (scale 1.02 + shadow), drops to valid slot |
| Drop on conflict | Bar shakes, returns to origin, conflict flash on target |
| Drop on valid slot | Bar snaps to position, Scheduler Agent triggered |

**Conflict indicator:**
- Red vertical bar between conflicting sessions
- Amber ⚠ icon above the conflict
- Hover icon: "Speaker double-booked at 10:00. [RESOLVE AUTOMATICALLY]"
- Click [RESOLVE AUTOMATICALLY]: triggers scheduler, shows resolution animation

---

## 15. Conflict Detection & Resolution Workflow

### 15.1 Demo Conflict Injection

User clicks `[⚡ ADD CONFLICT]` in control rail:

```
┌──────────────────────────────────────────┐
│  INTRODUCE CONFLICT                      │
│  ──────────────────────────────────────  │
│                                          │
│  SELECT CONFLICT TYPE                    │
│  ○ Speaker cancellation                  │
│  ○ Room unavailability                   │
│  ○ Back-to-back speaker conflict         │
│                                          │
│  AFFECTED SESSION                        │
│  [Opening Keynote — Bob Chen  ▾]         │
│                                          │
│       [ CANCEL ]    [ INJECT ⚡ ]        │
└──────────────────────────────────────────┘
```

### 15.2 Conflict Resolution Visual Sequence

```
0ms     User confirms conflict injection
        → Modal closes

100ms   Target session bar on Gantt flashes red (conflict-flash, 3 cycles)
        → Scheduler node in graph briefly shakes
        → Red edge appears between conflicting nodes in graph

300ms   Log entry slides in: "sched  →  ✗ CONFLICT  Speaker double-booked at 14:00"
        (red left rail, red status icon, brief background flash on entry)

500ms   Log entry: "sched  →  ◌ Resolving conflict..."
        → Scheduler node pulses violet (processing)
        → Conflict spinner appears on affected Gantt bar

1200ms  Resolution computed
        → Conflicting Gantt bar slides to new position (300ms smooth transition)
        → Red edge in graph sweeps to green (color transition 400ms)
        → Conflict indicator disappears from Gantt

1400ms  Log entry: "sched  →  ✓ RESOLVED  Session moved to Room B · 15:30"
        (green left rail, `ripple-out` animation on entry)

1500ms  Green ripple emanates from Scheduler node in graph

1600ms  Email Agent activates automatically
        → Violet glow, task nodes spawn
        Log: "email  →  ◌ Notifying 12 affected participants..."

2200ms  Log: "email  →  ✓ 12 notifications sent"
        → Email node settles to idle

2400ms  Toast notification: "Conflict resolved automatically. 12 participants notified."
        (green, bottom-right, 5s duration)
```

---

## 16. Email Automation Workflow

### 16.1 Email Campaign View (`/events/[id]/emails`)

```
EMAIL CAMPAIGNS                             [+ CREATE CAMPAIGN]

  ┌─────────────────────────────────────────────────────────────┐
  │  INVITATION CAMPAIGN                          Status: SENT  │
  │  Created by Email Agent · Mar 10 · 342 recipients           │
  │                                                             │
  │  ████████████████████████████████  100%  342/342 sent       │
  │                                                             │
  │  Opens: 68%  ·  Delivered: 100%  ·  Bounced: 0             │
  │                                              [VIEW DETAILS] │
  └─────────────────────────────────────────────────────────────┘

  ┌─────────────────────────────────────────────────────────────┐
  │  SCHEDULE UPDATE NOTIFICATION          Status: QUEUED ⏸     │
  │  Triggered by conflict resolution · 12 recipients           │
  │                                                             │
  │  ░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░  Pending approval       │
  │                                                             │
  │  [PREVIEW EMAIL]    [APPROVE & SEND]    [REJECT]            │
  └─────────────────────────────────────────────────────────────┘
```

### 16.2 Email Preview Modal

`[PREVIEW EMAIL]` opens a modal showing the personalized email:

```
┌──────────────────────────────────────────────────────────────┐
│  EMAIL PREVIEW                     Recipient: Bob Chen       │
│  ────────────────────────────────────────────────────────    │
│                                                              │
│  FROM:     events@techsummit.in                              │
│  SUBJECT:  [Update] Your session has been rescheduled        │
│                                                              │
│  ─────────────────────────────────────────────              │
│  Hi Bob,                                                     │
│                                                              │
│  Your session "LLM Agents in Production" has been            │
│  rescheduled to 15:30 in Seminar Hall due to a               │
│  schedule adjustment.                                        │
│  ...                                                         │
│  ─────────────────────────────────────────────              │
│                                                              │
│  [← PREV]  Recipient 1 of 12  [NEXT →]                      │
│                                                              │
│  [EDIT TEMPLATE]    [APPROVE & SEND ALL]    [REJECT]         │
└──────────────────────────────────────────────────────────────┘
```

---

## 17. Social Media Automation Workflow

### 17.1 Social Queue Tab

```
SOCIAL MEDIA QUEUE                    [APPROVE ALL]  [SCHEDULE TOOL ↗]

  ┌─────────────────────────────────────────────────────────────┐
  │  ANNOUNCEMENT  ·  LinkedIn  ·  Mar 14 · 09:00 AM     DRAFT  │
  │  ─────────────────────────────────────────────────────────  │
  │  Excited to announce TechSummit 2026 — India's premier      │
  │  AI & cloud summit. Join 300+ engineers on March 15th...    │
  │  #TechSummit2026 #AI #CloudComputing                        │
  │                                                             │
  │  [EDIT]    [REJECT]    [APPROVE ✓]                          │
  └─────────────────────────────────────────────────────────────┘

  ┌─────────────────────────────────────────────────────────────┐
  │  SPEAKER_SPOTLIGHT  ·  Twitter/X  ·  Mar 14 · 14:00   DRAFT │
  │  ─────────────────────────────────────────────────────────  │
  │  Meet our keynote speaker: Bob Chen (@bobchen_ai) will be   │
  │  presenting "AI in 2026" — don't miss it! 🧵                │
  │  #TechSummit2026 #AIKeynote                                 │
  │                                                             │
  │  [EDIT]    [REJECT]    [APPROVE ✓]                          │
  └─────────────────────────────────────────────────────────────┘
```

**[APPROVE ✓]:**
- Card border sweeps from amber to green (400ms)
- Status badge: "DRAFT" → "APPROVED" (amber → green)
- Card slightly compresses height to indicate completion

**[REJECT]:**
- Card fades to 50% opacity, "REJECTED" stamp appears
- Card collapses after 2s

**[EDIT]:**
- Content area becomes editable inline (contenteditable)
- Character counter appears below text
- Save / Cancel buttons appear

---

## 18. Human-in-the-Loop Approval Workflow

### 18.1 Approval Queue Tab

```
PENDING APPROVALS  (2)              [APPROVE ALL]  [REJECT ALL]

  ┌─────────────────────────────────────────────────────────────┐  ← amber pulsing border
  │  ⚠  APPROVAL REQUIRED                     Email Campaign    │
  │  ─────────────────────────────────────────────────────────  │
  │  Email Agent wants to send:                                  │
  │  "Invitation — TechSummit 2026"  to  342 recipients         │
  │                                                             │
  │  Generated: Mar 10, 10:14:46 AM                             │
  │  Estimated send time: ~2 minutes                            │
  │                                                             │
  │  [PREVIEW EMAILS]    [EDIT TEMPLATE]                        │
  │                                                             │
  │  [        REJECT        ]   [      APPROVE & SEND ✓      ]  │
  └─────────────────────────────────────────────────────────────┘

  ┌─────────────────────────────────────────────────────────────┐  ← amber pulsing border
  │  ⚠  APPROVAL REQUIRED                     Social Campaign   │
  │  ─────────────────────────────────────────────────────────  │
  │  Social Agent wants to schedule:                            │
  │  5 posts across LinkedIn, Twitter/X, Instagram              │
  │                                                             │
  │  Campaign window: Mar 14 09:00 — Mar 15 08:00               │
  │                                                             │
  │  [PREVIEW POSTS]                                            │
  │                                                             │
  │  [        REJECT        ]   [  APPROVE CAMPAIGN ✓  ]        │
  └─────────────────────────────────────────────────────────────┘
```

### 18.2 Approval Interaction

**[APPROVE & SEND ✓]:**
1. Button turns green, text: "Approving..."
2. Card border sweeps green
3. `ripple-out` animation
4. Card collapses and fades out (400ms)
5. LangGraph resumes (API call to `/api/swarm/{id}/resume`)
6. Log entry: "gate  →  ✓  Organizer approved: email_campaign  ✓"
7. Email Agent node in graph: amber → violet (processing begins)
8. Badge count on Approvals tab decrements

**[REJECT]:**
1. Red border flash on card
2. Card collapses
3. Log entry: "gate  →  Organizer rejected: email_campaign"
4. Notification to Email Agent: task cancelled
5. Email Agent node: amber → idle (gray)

### 18.3 Topbar Approval Notification

When approvals are pending:
- Bell icon shows amber badge with count
- Bell icon pulses with `node-heartbeat` animation
- Click bell: dropdown shows pending items with quick approve/reject

---

## 19. Notification & Feedback System

### 19.1 Toast Notifications

Position: **bottom-right**, stacked (newest on top)
Width: 320px
Auto-dismiss: 4s (success), 6s (warning), stays until dismissed (error)

**Toast types:**

```
[✓] SUCCESS (green border-left, dark bg)
    "TechSummit 2026 created successfully"

[⚠] WARNING (amber border-left)
    "3 invalid emails in upload — check participant list"

[✗] ERROR (red border-left)
    "Email delivery failed for 4 recipients — [VIEW DETAILS]"

[◌] INFO (blue border-left, auto-dismiss 4s)
    "Schedule regenerated — 8 sessions across 3 rooms"
```

**Toast entrance:** slides in from right (x: 40→0, spring)
**Toast exit:** slides out to right (x: 0→40, ease-in, 200ms)

### 19.2 Node Pulse Notifications

When important events occur, relevant nodes in the Swarm Graph emit a **one-shot pulse**:
- Task complete: green ripple from agent node
- Conflict detected: red pulse
- Approval needed: amber slow pulse (repeating until resolved)

### 19.3 Topbar Status Updates

The system status pill in the topbar updates to reflect swarm state:

```
● SWARM ACTIVE    (cyan dot, heartbeat)
◐ AWAITING INPUT  (amber dot, approval-glow)
○ SWARM IDLE      (gray dot, no animation)
✗ SWARM ERROR     (red dot, conflict-flash)
✓ RUN COMPLETE    (green dot, ripple-out once → then idle)
```

---

## 20. Agent Detail Drawer

Opens when user clicks an agent badge or graph node.

```
┌────────────────────────────────────────────────────────────┐  ← slides from right (320px)
│  ⬡ SCHEDULER AGENT                          [✕ CLOSE]    │
│  Dynamic Scheduler & Conflict Resolver                     │
│  ──────────────────────────────────────────────────────    │
│                                                            │
│  STATUS          ● ACTIVE                                  │
│  TASKS DONE      12                                        │
│  LAST ACTION     Schedule generated  (2m ago)              │
│  CONFLICTS       1 detected · 1 resolved                   │
│                                                            │
│  CURRENT TASK                                              │
│  ┌──────────────────────────────────────────────────────┐ │
│  │ ◌ Monitoring for schedule changes...                  │ │
│  └──────────────────────────────────────────────────────┘ │
│                                                            │
│  RECENT LOG  (last 8 entries)                              │
│  ─────────────────────────────────────────────────────    │
│  > 10:18:01  ✓ Conflict resolved (Room B · 15:30)          │
│  > 10:18:00  ✗ Conflict detected (speaker overlap)         │
│  > 10:14:38  ✓ Schedule generated (8 sessions)             │
│  > 10:14:32  ◌ Starting schedule generation...             │
│                                                            │
│  GENERATED SCHEDULE PREVIEW                                │
│  ─────────────────────────────────────────────────────    │
│  [mini Gantt strip — 3 rows, read-only]                    │
│                                                            │
│  [VIEW FULL SCHEDULE ↗]   [RESET AGENT]                    │
└────────────────────────────────────────────────────────────┘
```

**Drawer entrance:** slides in from right (x: 320→0, ease-snap, 350ms)
**Overlay:** none — dashboard remains fully interactive behind drawer
**Close:** click ✕, click outside drawer, or press Escape

---

## 21. Risk Detection Panel

### 21.1 Risk Flags Tab

```
RISK FLAGS  (2 active)              [RUN RISK SCAN]  [DISMISS ALL]

  ┌─────────────────────────────────────────────────────────────┐
  │  🔴  HIGH  ·  VOLUNTEER                                     │
  │  ─────────────────────────────────────────────────────────  │
  │  Only 1 volunteer assigned to Registration Desk.            │
  │  Minimum recommended: 3                                     │
  │                                                             │
  │  RECOMMENDED ACTION:                                        │
  │  Assign 2 more volunteers from available pool               │
  │                                                             │
  │  [ASSIGN VOLUNTEERS →]              [DISMISS]               │
  └─────────────────────────────────────────────────────────────┘

  ┌─────────────────────────────────────────────────────────────┐
  │  🟡  MEDIUM  ·  SPEAKER                                     │
  │  ─────────────────────────────────────────────────────────  │
  │  Speaker confirmation rate: 8/12 (67%)                      │
  │  4 speakers have not confirmed attendance                   │
  │                                                             │
  │  RECOMMENDED ACTION:                                        │
  │  Send reminder emails to unconfirmed speakers               │
  │                                                             │
  │  [SEND REMINDERS →]                [DISMISS]                │
  └─────────────────────────────────────────────────────────────┘
```

Risk badges on the tab use the `approval-glow` animation in amber for HIGH severity.

---

## 22. Analytics Panel

### 22.1 Analytics Tab

```
ANALYTICS — TechSummit 2026

  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐
  │ PARTICIPANTS│  │  SESSIONS   │  │  EMAILS     │  │  POSTS      │
  │             │  │             │  │             │  │             │
  │     342     │  │      8      │  │    342      │  │      5      │
  │             │  │             │  │  100% sent  │  │  approved   │
  └─────────────┘  └─────────────┘  └─────────────┘  └─────────────┘

  PARTICIPANT BREAKDOWN          SCHEDULE DENSITY
  ┌─────────────────────┐        ┌─────────────────────────────┐
  │  Attendees  280 82% │        │ █████ 09:00  Main Hall      │
  │  Speakers    12  4% │        │ ███   10:00  Room A         │
  │  Volunteers  50 15% │        │ ████  10:00  Room B         │
  └─────────────────────┘        └─────────────────────────────┘
```

Metrics cards use `counter-tick` animation on mount — numbers count up from 0 over 800ms.

---

## 23. Settings & Preferences

```
SETTINGS

  APPEARANCE
  ─────────────────────────────────────────────────────────
  Theme                    Dark (SWARM-V4-NEURAL)  ▾
  Reduced Motion           [ OFF ]   ← toggle
  Graph Node Animations    [ ON  ]   ← toggle
  Auto-scroll Logs         [ ON  ]   ← toggle

  SWARM BEHAVIOR
  ─────────────────────────────────────────────────────────
  Email Mode               Sandbox  /  Live   ← segmented control
  Require Email Approval   [ ON  ]
  Require Post Approval    [ ON  ]
  Auto-resolve Conflicts   [ ON  ]
  Innovation Agents        [ ON  ]

  NOTIFICATIONS
  ─────────────────────────────────────────────────────────
  Conflict alerts          [ ON  ]
  Approval requests        [ ON  ]
  Agent errors             [ ON  ]
  Sound effects            [ OFF ]
```

**Reduced Motion toggle:**
- ON: all keyframe animations stop, graph physics freeze, log entries appear instantly
- Transition between states: 500ms fade (not instant — the toggle itself animates)

---

## 24. Complete User Journey

The following is the full end-to-end walkthrough of the primary demo scenario, with every UI event annotated.

```
1.  User opens ELS at /
    → WebGL mesh animates in, hero title stagger-reveals
    → Floating dashboard card drifts in from right

2.  User clicks [INITIALIZE SWARM]
    → Route to /sign-in
    → Sign-in form slides up

3.  User signs in
    → Form fades out
    → Dashboard loads with swarm-boot sequence (1.6s)

4.  Dashboard fully rendered
    → 6 agent badges in left panel (all idle, gray)
    → Swarm graph shows 6 dim hex nodes
    → Log panel: "Waiting for event..."

5.  User clicks [CREATE EVENT]
    → Modal slides up
    → User fills form: "TechSummit 2026", sessions, rooms
    → Clicks [CREATE EVENT →]

6.  Event created
    → Modal closes
    → Toast: "TechSummit 2026 created"
    → Event node appears in graph
    → Log: "system → Event created"

7.  User clicks [UPLOAD CSV]
    → Upload drawer slides up
    → User drags participants.csv
    → Preview shows 342 rows, breakdown
    → User clicks [CONFIRM & IMPORT]

8.  Import complete
    → Drawer closes
    → Metrics update: "342 Participants"
    → Email Agent badge: "READY"
    → Log: "system → 342 participants imported"

9.  User clicks [RUN SWARM ▶]
    → Full swarm activation sequence (Section 13.2)
    → All 6 agent nodes light up
    → Schedule generated, posts generated, emails queued

10. Approval gate triggers
    → Topbar bell: amber badge "2"
    → Bottom tab: "APPROVALS (2)"
    → Social Agent + Email Agent nodes amber
    → Toast: "2 actions awaiting your approval"

11. User clicks Approvals tab
    → 2 approval cards visible with amber pulsing borders

12. User clicks [PREVIEW EMAILS] on email campaign
    → Preview modal opens, cycles through 5 sample emails
    → User closes preview

13. User clicks [APPROVE & SEND ✓]
    → Card border sweeps green, collapses
    → LangGraph resumes email agent
    → Log: "email → Sending 342 emails..."
    → Log: "email → 342/342 sent ✓"
    → Email Agent node: violet → idle

14. User approves social campaign
    → Social Agent node: amber → idle
    → Log: "social → Campaign scheduled ✓"

15. User clicks [⚡ ADD CONFLICT]
    → Conflict dialog opens
    → User selects "Speaker cancellation: Bob Chen"
    → Clicks [INJECT ⚡]

16. Conflict detection sequence (Section 15.2)
    → Gantt flashes red
    → Scheduler resolves conflict
    → Session bar slides to new position
    → Email Agent sends 12 notifications
    → Toast: "Conflict resolved. 12 notified."

17. User clicks Risk Flags tab
    → Risk Agent has flagged: "1 volunteer at Registration Desk"
    → User clicks [ASSIGN VOLUNTEERS →]
    → Volunteer assignment modal opens

18. User reviews Analytics tab
    → Metrics count up: 342, 8, 342, 5
    → Schedule density chart visible

19. Demo complete
    → User shows full activity log
    → 22 log entries
    → 1 conflict detected + resolved
    → 0 manual interventions except approvals
```

---

## 25. UX Principles & Interaction Rules

### The Three Rules of ELS Interaction

**1. Transparency above everything**
The user must always know what the swarm is doing, has done, and why. Every automated decision surfaces in the log. No silent operations.

**2. Approval before consequence**
Any action that communicates with external parties (email send, post publish) requires explicit organizer approval. The system never acts on behalf of humans without permission.

**3. One primary action per moment**
At any point in the workflow, there is one most-important thing the user should do. The UI surfaces this through visual hierarchy — glowing approval cards, amber badges, toast notifications — so the organizer is never confused about what needs their attention.

---

### Interaction Rule Reference

| Rule | Implementation |
|---|---|
| Never show empty states without guidance | All empty panels show: icon + message + primary CTA |
| Never auto-dismiss errors | Error toasts require manual close |
| Never block the graph | Modals and drawers never cover the swarm graph entirely |
| Never surprise with data changes | All agent-generated changes surface in log before reflecting in UI |
| Always confirm destructive actions | "Reject campaign" requires a single confirmation step |
| Always show progress | Any operation > 500ms shows a loading indicator |
| Always animate state transitions | Status changes use appropriate keyframe (never instant swap) |
| Always maintain context | Navigating to sub-pages never loses swarm graph state |

---

### Animation Behavior Summary

| Trigger | Animation | Duration |
|---|---|---|
| Page / component mount | `swarm-boot` or stagger fade-in | 800–1600ms |
| Agent status change | Status dot color transition | 300ms |
| New log entry | `log-enter` slide from left | 300ms |
| Node activation | `node-heartbeat` begins | continuous |
| Task completion | `ripple-out` once | 600ms |
| Conflict detected | `conflict-flash` × 3 | 500ms × 3 |
| Approval pending | `approval-glow` | continuous |
| Modal open | Slide up from bottom | 400ms |
| Drawer open | Slide in from right | 350ms |
| Toast appear | Slide in from right | 300ms |
| Toast dismiss | Slide out to right | 200ms |
| Button hover | Lift + shine sweep | 150ms / 400ms |

---

*UI.md v2.0 — Event Logistics Swarm | Neurathon26 Grand Finale*
*Theme: SWARM-V4-NEURAL*
