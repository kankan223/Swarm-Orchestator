# DESIGN.md — Event Logistics Swarm
### Visual Design System & Implementation Guide
**Theme Code:** SWARM-V4-NEURAL | **Version:** 2.0

---

## Table of Contents

1. [Design Philosophy & Concept](#1-design-philosophy--concept)
2. [Visual Identity](#2-visual-identity)
3. [Color System](#3-color-system)
4. [Typography System](#4-typography-system)
5. [Animation System](#5-animation-system)
6. [Component Library](#6-component-library)
7. [Landing Page Design](#7-landing-page-design)
8. [Swarm Dashboard Design](#8-swarm-dashboard-design)
9. [Event Management Interface](#9-event-management-interface)
10. [Motion & Interaction Design](#10-motion--interaction-design)
11. [Iconography & Data Visualization](#11-iconography--data-visualization)
12. [Responsive Design System](#12-responsive-design-system)
13. [Accessibility & Performance](#13-accessibility--performance)
14. [Implementation Stack](#14-implementation-stack)
15. [Asset References & File Structure](#15-asset-references--file-structure)

---

## 1. Design Philosophy & Concept

### The Concept: *Neural Cartography*

The ELS interface is built around a single unforgettable idea — **you are watching a mind work in real time.**

Not a dashboard. Not a control panel. A living neural map where each agent is a node with its own pulse, and every action sends a ripple through the network. The organizer isn't managing a system — they're *commanding a swarm*.

### Three Core Experiences the UI Must Deliver

| Experience | What the User Feels | How We Achieve It |
|---|---|---|
| **Intelligence** | "This system is smarter than me" | Real-time graph with autonomous node behavior |
| **Control** | "I am still in charge" | Glowing approval gates, human-override rail |
| **Clarity** | "I know exactly what's happening" | Layered transparency — macro → micro drill-down |

### Design Aesthetic: *Dark Analytical Maximalism*

This is NOT minimalism. It is **controlled maximalism** — dense with information but organized with military precision. Every pixel earns its place. The interface should feel like an F-35 cockpit designed by a typographer.

**Unforgettable element:** When the swarm activates, the entire graph breathes — nodes pulse in sequence, edges ignite from source to destination like neural firing patterns. The user *sees the swarm think.*

---

## 2. Visual Identity

### Interface Personality

```
Dense but navigable    ←──────────────────────► Sparse
Technical              ←──────────────────────► Consumer
Dark                   ←──────────────────────► Light
Animated               ←──────────────────────► Static
Commanding             ←──────────────────────► Friendly
```

ELS sits at: **Dense | Technical | Dark | Animated | Commanding**

### Logo & Brand Mark

```
  ⬡ ELS
  ──────
  EVENT LOGISTICS SWARM
```

- Hexagonal node mark (SVG) — represents the swarm cell
- Monospace wordmark in `Syne Mono`
- Animated: on hover, the hexagon pulses with a cyan ring
- Color: `#00E5FF` on `#0A0E17`

### Brand Motion Language

All animations follow **bio-electrical metaphors:**
- Data = electrical impulses (fast, directional)
- Processing = slow breathing (oscillating opacity)
- Completion = ripple emanation (expanding ring)
- Warning = amber flicker (irregular pulse)
- Error = red flash + shake (urgent, physical)

---

## 3. Color System

### Base Palette — CSS Variables

```css
:root {
  /* ── Backgrounds ─────────────────────────────── */
  --bg-void:       #060912;   /* Deepest background — space */
  --bg-base:       #0A0E17;   /* Primary page background */
  --bg-surface:    #0F1623;   /* Card / panel background */
  --bg-elevated:   #151D2E;   /* Dropdowns, modals */
  --bg-overlay:    #1A2336;   /* Hover states, active rows */

  /* ── Borders ─────────────────────────────────── */
  --border-subtle: #1C2537;   /* Faint dividers */
  --border-dim:    #243044;   /* Standard borders */
  --border-accent: #2A3F5F;   /* Highlighted borders */

  /* ── Agent Identity Colors ───────────────────── */
  --agent-scheduler:  #00E5FF;   /* Cyan — Scheduler Agent */
  --agent-email:      #A855F7;   /* Violet — Email Agent */
  --agent-social:     #3B82F6;   /* Blue — Social Agent */
  --agent-volunteer:  #10B981;   /* Emerald — Volunteer Agent */
  --agent-risk:       #F59E0B;   /* Amber — Risk Agent */
  --agent-analytics:  #F472B6;   /* Pink — Analytics Agent */

  /* ── Semantic / Status Colors ────────────────── */
  --status-active:    #00E5FF;
  --status-process:   #8A2BE2;
  --status-success:   #00FFA3;
  --status-warning:   #FFB020;
  --status-error:     #FF4D4D;
  --status-idle:      #374151;
  --status-waiting:   #F59E0B;

  /* ── Typography ──────────────────────────────── */
  --text-primary:     #F0F4FF;
  --text-secondary:   #8B9AB8;
  --text-muted:       #4B5A72;
  --text-accent:      #00E5FF;
  --text-code:        #7DD3FC;

  /* ── Glow Effects ────────────────────────────── */
  --glow-cyan:    0 0 20px rgba(0, 229, 255, 0.35),
                  0 0 60px rgba(0, 229, 255, 0.15);
  --glow-violet:  0 0 20px rgba(138, 43, 226, 0.35),
                  0 0 60px rgba(138, 43, 226, 0.15);
  --glow-success: 0 0 20px rgba(0, 255, 163, 0.35);
  --glow-warning: 0 0 20px rgba(255, 176, 32, 0.35);
  --glow-error:   0 0 20px rgba(255, 77, 77, 0.35);
}
```

### Color Usage Rules

| Context | Color | Usage |
|---|---|---|
| Active agent nodes | `--agent-*` per identity | Node fill + glow |
| Processing state | `--status-process` (#8A2BE2) | Pulsing ring |
| Approved / success | `--status-success` (#00FFA3) | Completion ripple |
| Pending approval | `--status-waiting` (#F59E0B) | Amber border pulse |
| Conflict detected | `--status-error` (#FF4D4D) | Node flash + edge highlight |
| Resolved conflict | `--status-success` (#00FFA3) | Resolution sweep |
| Idle / off agents | `--status-idle` (#374151) | Dim fill, no glow |

### Gradient Definitions

```css
/* ── Primary gradient — used on hero & key CTAs */
.gradient-primary {
  background: linear-gradient(135deg, #00E5FF 0%, #8A2BE2 50%, #3B82F6 100%);
}

/* ── Surface glow — card hover states */
.gradient-surface-glow {
  background: radial-gradient(
    ellipse at top left,
    rgba(0, 229, 255, 0.08) 0%,
    transparent 60%
  );
}

/* ── Grid overlay — adds depth to backgrounds */
.gradient-grid {
  background-image:
    linear-gradient(rgba(0, 229, 255, 0.03) 1px, transparent 1px),
    linear-gradient(90deg, rgba(0, 229, 255, 0.03) 1px, transparent 1px);
  background-size: 40px 40px;
}

/* ── Node pulse ring */
@keyframes node-pulse {
  0%   { box-shadow: 0 0 0 0 rgba(0, 229, 255, 0.6); }
  70%  { box-shadow: 0 0 0 16px rgba(0, 229, 255, 0); }
  100% { box-shadow: 0 0 0 0 rgba(0, 229, 255, 0); }
}
```

---

## 4. Typography System

### Font Stack

```css
/* ── Display / Headers — architectural, geometric */
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&display=swap');

/* ── Body / UI Labels — engineered, neutral precision */
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600&display=swap');

/* ── Monospace / Code / Logs — terminal clarity */
@import url('https://fonts.googleapis.com/css2?family=Fira+Code:wght@300;400;500&display=swap');

:root {
  --font-display: 'Syne', sans-serif;
  --font-body:    'DM Sans', sans-serif;
  --font-mono:    'Fira Code', monospace;
}
```

### Type Scale

```css
/* ── Hero Title */
.text-hero {
  font-family: var(--font-display);
  font-size: clamp(2.8rem, 7vw, 6rem);
  font-weight: 800;
  line-height: 0.95;
  letter-spacing: -0.04em;
  text-transform: uppercase;
}

/* ── Section Header */
.text-h1 {
  font-family: var(--font-display);
  font-size: clamp(1.8rem, 4vw, 3.2rem);
  font-weight: 700;
  letter-spacing: -0.03em;
}

/* ── Card / Panel Header */
.text-h2 {
  font-family: var(--font-display);
  font-size: 1.25rem;
  font-weight: 600;
  letter-spacing: -0.01em;
}

/* ── UI Label */
.text-label {
  font-family: var(--font-body);
  font-size: 0.75rem;
  font-weight: 500;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: var(--text-muted);
}

/* ── Body */
.text-body {
  font-family: var(--font-body);
  font-size: 0.9375rem;
  font-weight: 400;
  line-height: 1.65;
  color: var(--text-secondary);
}

/* ── Log / Terminal */
.text-log {
  font-family: var(--font-mono);
  font-size: 0.8125rem;
  font-weight: 400;
  line-height: 1.8;
  color: var(--text-code);
}

/* ── Metric / Number */
.text-metric {
  font-family: var(--font-display);
  font-size: 2.5rem;
  font-weight: 800;
  letter-spacing: -0.05em;
  color: var(--text-primary);
}
```

---

## 5. Animation System

### Animation Tokens

```css
:root {
  /* ── Easing ────────────────────────────────── */
  --ease-snap:    cubic-bezier(0.16, 1, 0.3, 1);     /* Fast out — UI panels */
  --ease-smooth:  cubic-bezier(0.4, 0, 0.2, 1);       /* Material standard */
  --ease-spring:  cubic-bezier(0.34, 1.56, 0.64, 1);  /* Spring — nodes, buttons */
  --ease-linear:  linear;                              /* Continuous — rotations */

  /* ── Duration ──────────────────────────────── */
  --dur-instant:  80ms;   /* Micro — cursor, hover fill */
  --dur-fast:     150ms;  /* Quick — icon swap, badge */
  --dur-normal:   300ms;  /* Standard — panel open */
  --dur-slow:     600ms;  /* Deliberate — page transition */
  --dur-crawl:    1200ms; /* Ambient — background breathe */

  /* ── Stagger ───────────────────────────────── */
  --stagger-sm:   50ms;
  --stagger-md:   80ms;
  --stagger-lg:   120ms;
}
```

### Keyframe Library

```css
/* ── 1. Node Pulse — active agent heartbeat */
@keyframes node-heartbeat {
  0%, 100% { transform: scale(1);    opacity: 1; }
  50%       { transform: scale(1.08); opacity: 0.85; }
}

/* ── 2. Edge Fire — data packet travelling along edge */
@keyframes edge-fire {
  0%   { stroke-dashoffset: 100; opacity: 0; }
  10%  { opacity: 1; }
  90%  { opacity: 1; }
  100% { stroke-dashoffset: 0; opacity: 0; }
}

/* ── 3. Ripple Emanate — task completion signal */
@keyframes ripple-out {
  0%   { transform: scale(0.8); opacity: 0.8; }
  100% { transform: scale(2.5); opacity: 0; }
}

/* ── 4. Log Line Slide — new log entry appears */
@keyframes log-enter {
  0%   { transform: translateX(-12px); opacity: 0; }
  100% { transform: translateX(0);     opacity: 1; }
}

/* ── 5. Conflict Flash — schedule conflict detected */
@keyframes conflict-flash {
  0%, 100% { border-color: var(--border-dim); }
  25%, 75% { border-color: var(--status-error);
              box-shadow: var(--glow-error); }
  50%       { border-color: var(--status-error); }
}

/* ── 6. Scan Line — background ambient effect */
@keyframes scan-line {
  0%   { top: -5%; }
  100% { top: 105%; }
}

/* ── 7. Graph Breathe — idle swarm ambient state */
@keyframes graph-breathe {
  0%, 100% { opacity: 0.7; filter: brightness(0.9); }
  50%       { opacity: 1.0; filter: brightness(1.1); }
}

/* ── 8. Approval Gate Glow — waiting for organizer */
@keyframes approval-glow {
  0%, 100% { box-shadow: 0 0 10px rgba(255, 176, 32, 0.3); }
  50%       { box-shadow: 0 0 30px rgba(255, 176, 32, 0.7),
                           0 0 60px rgba(255, 176, 32, 0.3); }
}

/* ── 9. Counter Tick — metric number update */
@keyframes counter-tick {
  0%   { transform: translateY(20px); opacity: 0; }
  100% { transform: translateY(0);    opacity: 1; }
}

/* ── 10. Swarm Boot — initial system activation */
@keyframes swarm-boot {
  0%   { opacity: 0; transform: scale(0.95); filter: blur(8px); }
  60%  { filter: blur(0); }
  100% { opacity: 1; transform: scale(1); }
}
```

### Framer Motion Variants (React)

```javascript
// ── Page load stagger container
export const containerVariants = {
  hidden: { opacity: 0 },
  visible: {
    opacity: 1,
    transition: {
      staggerChildren: 0.08,
      delayChildren: 0.2
    }
  }
};

// ── Individual item reveal
export const itemVariants = {
  hidden: { opacity: 0, y: 24, filter: 'blur(4px)' },
  visible: {
    opacity: 1,
    y: 0,
    filter: 'blur(0px)',
    transition: { duration: 0.5, ease: [0.16, 1, 0.3, 1] }
  }
};

// ── Agent node mount
export const nodeVariants = {
  hidden:  { scale: 0, opacity: 0 },
  visible: {
    scale: 1,
    opacity: 1,
    transition: { type: 'spring', stiffness: 260, damping: 20 }
  },
  pulse: {
    scale: [1, 1.08, 1],
    transition: { duration: 2, repeat: Infinity, ease: 'easeInOut' }
  }
};

// ── Panel slide-in
export const panelVariants = {
  hidden:  { x: -24, opacity: 0 },
  visible: {
    x: 0,
    opacity: 1,
    transition: { duration: 0.4, ease: [0.16, 1, 0.3, 1] }
  }
};

// ── Log entry entrance
export const logEntryVariants = {
  hidden:  { x: -12, opacity: 0, height: 0 },
  visible: {
    x: 0,
    opacity: 1,
    height: 'auto',
    transition: { duration: 0.25, ease: [0.16, 1, 0.3, 1] }
  }
};
```

---

## 6. Component Library

### 6.1 Agent Status Badge

```
Visual anatomy:
  ┌──────────────────────────────────┐
  │  ● [pulsing dot]  Agent Name     │
  │                   STATUS LABEL   │
  └──────────────────────────────────┘

States:
  Active    → cyan dot + node-heartbeat animation (2s loop)
  Processing → violet dot + faster heartbeat (0.8s loop)
  Waiting   → amber dot + approval-glow animation
  Idle      → gray dot, no animation
  Error     → red dot + conflict-flash animation
```

```css
.agent-badge {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 14px;
  background: var(--bg-surface);
  border: 1px solid var(--border-dim);
  border-radius: 8px;
  transition: border-color var(--dur-normal) var(--ease-smooth),
              background  var(--dur-normal) var(--ease-smooth);
}

.agent-badge:hover {
  background: var(--bg-overlay);
  border-color: var(--border-accent);
}

.agent-badge[data-status="active"] {
  border-left: 2px solid var(--status-active);
  box-shadow: -4px 0 12px rgba(0, 229, 255, 0.2);
}

.agent-badge[data-status="processing"] {
  border-left: 2px solid var(--status-process);
}

.status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  flex-shrink: 0;
}

.status-dot[data-active] {
  background: var(--status-active);
  animation: node-heartbeat 2s ease-in-out infinite;
  box-shadow: 0 0 8px var(--status-active);
}
```

---

### 6.2 Glassmorphism Panel

```css
.glass-panel {
  background: rgba(15, 22, 35, 0.7);
  backdrop-filter: blur(20px) saturate(1.4);
  -webkit-backdrop-filter: blur(20px) saturate(1.4);
  border: 1px solid rgba(42, 63, 95, 0.5);
  border-radius: 12px;
  box-shadow:
    0 4px 24px rgba(0, 0, 0, 0.4),
    inset 0 1px 0 rgba(255, 255, 255, 0.04);
  position: relative;
  overflow: hidden;
}

/* Top edge light — subtle illumination */
.glass-panel::before {
  content: '';
  position: absolute;
  top: 0; left: 0; right: 0;
  height: 1px;
  background: linear-gradient(
    90deg,
    transparent,
    rgba(0, 229, 255, 0.3),
    transparent
  );
}
```

---

### 6.3 Primary CTA Button

```css
.btn-primary {
  position: relative;
  padding: 12px 28px;
  font-family: var(--font-display);
  font-size: 0.875rem;
  font-weight: 600;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--bg-void);
  background: var(--agent-scheduler);
  border: none;
  border-radius: 6px;
  cursor: pointer;
  overflow: hidden;
  transition: transform var(--dur-fast) var(--ease-spring),
              box-shadow var(--dur-normal) var(--ease-smooth);
}

/* Sweep shine on hover */
.btn-primary::after {
  content: '';
  position: absolute;
  top: 0; left: -100%;
  width: 100%; height: 100%;
  background: linear-gradient(
    90deg,
    transparent,
    rgba(255, 255, 255, 0.25),
    transparent
  );
  transition: left var(--dur-slow) var(--ease-smooth);
}

.btn-primary:hover {
  transform: translateY(-2px) scale(1.02);
  box-shadow: var(--glow-cyan);
}

.btn-primary:hover::after {
  left: 100%;
}

.btn-primary:active {
  transform: translateY(0) scale(0.98);
}
```

---

### 6.4 Live Log Entry

```
Visual:
  ┌────────────────────────────────────────────────────────┐
  │  10:14:38  scheduler_agent  ──  Schedule generated     │
  │            ████████████████████  SUCCESS   6.2s        │
  └────────────────────────────────────────────────────────┘

  Monospace font | Left-border colored by agent identity
  New entries slide in from left with log-enter animation
```

```css
.log-entry {
  display: grid;
  grid-template-columns: 80px 140px 1fr 80px 48px;
  gap: 12px;
  align-items: center;
  padding: 8px 14px;
  border-left: 2px solid transparent;
  font-family: var(--font-mono);
  font-size: 0.8125rem;
  animation: log-enter var(--dur-normal) var(--ease-snap);
  transition: background var(--dur-fast);
}

.log-entry:hover {
  background: var(--bg-overlay);
}

.log-entry[data-agent="scheduler_agent"] { border-left-color: var(--agent-scheduler); }
.log-entry[data-agent="email_agent"]     { border-left-color: var(--agent-email); }
.log-entry[data-agent="social_agent"]    { border-left-color: var(--agent-social); }
.log-entry[data-agent="risk_agent"]      { border-left-color: var(--agent-risk); }

.log-timestamp { color: var(--text-muted); }
.log-agent     { color: var(--text-accent); }
.log-action    { color: var(--text-secondary); }
.log-status[data-value="SUCCESS"]  { color: var(--status-success); }
.log-status[data-value="WARNING"]  { color: var(--status-warning); }
.log-status[data-value="ERROR"]    { color: var(--status-error); }
```

---

### 6.5 Metric Card

```
Visual:
  ┌──────────────────────────┐
  │  PARTICIPANTS            │
  │                          │
  │        342               │  ← counter ticks up on load
  │                          │
  │  ↑ 12 since last hour    │
  └──────────────────────────┘

  Hover: card lifts + surface glow appears
```

```css
.metric-card {
  padding: 24px;
  background: var(--bg-surface);
  border: 1px solid var(--border-dim);
  border-radius: 12px;
  cursor: default;
  transition:
    transform var(--dur-normal) var(--ease-spring),
    border-color var(--dur-normal),
    box-shadow var(--dur-normal);
}

.metric-card:hover {
  transform: translateY(-4px);
  border-color: var(--border-accent);
  box-shadow: 0 12px 40px rgba(0, 0, 0, 0.4),
              0 0 0 1px rgba(0, 229, 255, 0.1);
}

.metric-value {
  font-family: var(--font-display);
  font-size: 2.75rem;
  font-weight: 800;
  letter-spacing: -0.05em;
  color: var(--text-primary);
  animation: counter-tick var(--dur-slow) var(--ease-snap);
}
```

---

### 6.6 Approval Gate Card

```
Visual (pending state):
  ╔══════════════════════════════════════╗  ← amber pulsing border
  ║  ⚠  PENDING APPROVAL                ║
  ║                                      ║
  ║  Email Campaign — 50 recipients      ║
  ║  Generated by Email Agent            ║
  ║                                      ║
  ║  [  APPROVE  ]   [  REJECT  ]        ║
  ╚══════════════════════════════════════╝
```

```css
.approval-card[data-status="pending"] {
  border: 1px solid var(--status-waiting);
  animation: approval-glow 2s ease-in-out infinite;
}

.approval-card .btn-approve {
  background: transparent;
  border: 1px solid var(--status-success);
  color: var(--status-success);
  transition: background var(--dur-fast);
}
.approval-card .btn-approve:hover {
  background: rgba(0, 255, 163, 0.1);
}

.approval-card .btn-reject {
  background: transparent;
  border: 1px solid var(--status-error);
  color: var(--status-error);
  transition: background var(--dur-fast);
}
.approval-card .btn-reject:hover {
  background: rgba(255, 77, 77, 0.1);
}
```

---

## 7. Landing Page Design

### 7.1 Full Layout Map

```
┌──────────────────────────────────────────────────────────┐
│  NAVBAR (fixed, transparent → frosted on scroll)        │
├──────────────────────────────────────────────────────────┤
│                                                          │
│  HERO — Living Neural Mesh                               │
│  [Full viewport, WebGL canvas bg]                        │
│                                                          │
│  Left column:                                            │
│    Label: "MULTI-AGENT AI PLATFORM"                      │
│    Title: "THE SWARM INTELLIGENCE NETWORK."              │
│    Sub:   "Revolutionize event logistics through         │
│            distributed AI agents."                       │
│    CTAs:  [INITIALIZE SWARM]  [DEVELOPER API]            │
│                                                          │
│  Right: floating dashboard preview card (parallax)      │
│                                                          │
├──────────────────────────────────────────────────────────┤
│  STATS BAR — animated counters on scroll                 │
│  [ 8 AI Agents ]  [ <2s Response ]  [ 100% Automated ]  │
├──────────────────────────────────────────────────────────┤
│                                                          │
│  FEATURES — Bento Grid (asymmetric)                      │
│                                                          │
│  ┌─────────────┬──────────┬──────────┐                  │
│  │ Agent Sync  │ Schd     │          │                  │
│  │ (wide)      │          │ Email AI │                  │
│  ├─────────────┴──────────┤          │                  │
│  │ Social Media AI        │          │                  │
│  │                        ├──────────┤                  │
│  │                        │ Risk Det │                  │
│  └────────────────────────┴──────────┘                  │
│                                                          │
├──────────────────────────────────────────────────────────┤
│  ARCHITECTURE — Node graph diagram (static SVG)          │
├──────────────────────────────────────────────────────────┤
│  DEMO PREVIEW — 3-tab mockup with animations             │
├──────────────────────────────────────────────────────────┤
│  FOOTER                                                  │
└──────────────────────────────────────────────────────────┘
```

---

### 7.2 Navbar

```
[⬡ ELS]    Dashboard    Architecture    Agents    API    [LAUNCH SWARM →]
```

```css
.navbar {
  position: fixed;
  top: 0; left: 0; right: 0;
  z-index: 100;
  padding: 0 48px;
  height: 64px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  transition: background var(--dur-slow), backdrop-filter var(--dur-slow);
}

/* Pre-scroll: fully transparent */
.navbar[data-scrolled="false"] {
  background: transparent;
}

/* Post-scroll: frosted */
.navbar[data-scrolled="true"] {
  background: rgba(10, 14, 23, 0.85);
  backdrop-filter: blur(20px);
  border-bottom: 1px solid var(--border-subtle);
}

.navbar-logo {
  font-family: var(--font-mono);
  font-size: 1rem;
  font-weight: 500;
  color: var(--agent-scheduler);
  display: flex;
  align-items: center;
  gap: 8px;
  letter-spacing: 0.05em;
}

.navbar-cta {
  background: var(--agent-scheduler);
  color: var(--bg-void);
  padding: 8px 20px;
  border-radius: 5px;
  font-family: var(--font-display);
  font-size: 0.8rem;
  font-weight: 700;
  letter-spacing: 0.1em;
  text-transform: uppercase;
}
```

---

### 7.3 Hero Section — Living Neural Mesh

**Background:** Three.js / WebGL canvas with an animated node graph that fills the entire viewport.

**Node behavior:**
- 40–60 hexagonal nodes float with slow drift physics
- Nodes glow in agent identity colors (cyan, violet, blue, emerald)
- Edges draw between nearby nodes with animated `stroke-dasharray`
- Mouse proximity warps nearby nodes toward cursor
- Every 3 seconds, a random "task pulse" fires — one node brightens and sends a ripple to connected nodes

**Hero content:**

```
[floating label] ◈ MULTI-AGENT AI ORCHESTRATION PLATFORM

THE SWARM
INTELLIGENCE
NETWORK.

Automate the entire operational lifecycle of large-scale
technical events. Eight specialized AI agents, one unified
command center.

[INITIALIZE SWARM ▶]          [DEVELOPER API ↗]

   ╱ 8 Agents ╲    ╱ Real-time ╲    ╱ Human in Loop ╲
```

**Floating Dashboard Preview Card (right side):**
- A mini replica of the swarm dashboard — real animated nodes, fake but plausible log entries auto-ticking in, a Gantt chart strip
- Rotates subtly on parallax scroll (Framer Motion `useScroll` + `useTransform`)
- Has a "LIVE" badge pulsing in top corner

---

### 7.4 Features Bento Grid

Each card uses a unique icon treatment and micro-animation on hover.

| Card | Size | Hover Animation | Agent Color |
|---|---|---|---|
| **Agent Orchestration** | 2×2 | Mini swarm graph animates | Cyan |
| **Dynamic Scheduling** | 1×2 | Gantt bars slide into place | Blue |
| **Email Automation** | 1×1 | Email envelope opens, count ticks | Violet |
| **Social Media AI** | 2×1 | Posts slide in stacked | Blue |
| **Risk Detection** | 1×1 | Warning rings pulse outward | Amber |
| **Human Override** | 1×1 | Approval gate glows, then green | Green |

```css
.bento-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  grid-template-rows: auto;
  gap: 16px;
}

.feature-card {
  /* Glassmorphism base */
  background: rgba(15, 22, 35, 0.6);
  border: 1px solid var(--border-dim);
  border-radius: 16px;
  padding: 28px;
  overflow: hidden;
  position: relative;
  transition:
    transform var(--dur-normal) var(--ease-spring),
    border-color var(--dur-normal),
    box-shadow var(--dur-slow);
}

.feature-card::after {
  content: '';
  position: absolute;
  inset: 0;
  background: radial-gradient(
    circle at var(--mouse-x, 50%) var(--mouse-y, 50%),
    rgba(0, 229, 255, 0.06),
    transparent 60%
  );
  opacity: 0;
  transition: opacity var(--dur-normal);
}

.feature-card:hover {
  transform: translateY(-6px);
  border-color: rgba(0, 229, 255, 0.2);
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.5);
}

.feature-card:hover::after {
  opacity: 1;
}
```

---

## 8. Swarm Dashboard Design

### 8.1 Dashboard Layout

```
┌─────────────────────────────────────────────────────────────────────┐
│  TOPBAR: [⬡ ELS]  TechSummit 2026  ▸  ● SWARM ACTIVE  [PAUSE] [⚙]  │
├───────────┬──────────────────────────────────┬──────────────────────┤
│           │                                  │                      │
│  AGENTS   │      SWARM GRAPH CENTER          │   LIVE SYSTEM LOGS   │
│  PANEL    │                                  │                      │
│  (240px)  │   (force-directed node graph)    │   (320px)            │
│           │                                  │                      │
│  ─────    │   Nodes: agents + tasks          │   Auto-scrolling     │
│  Sched.  ●│   Edges: communication flows     │   Fira Code font     │
│  Email   ●│   Click node: detail drawer      │   Color-coded        │
│  Social  ◐│   Zoom / pan enabled             │   by agent           │
│  Voluntr ○│                                  │                      │
│  Risk    ⚠│                                  │                      │
│  Analyt. ○│                                  │                      │
│           │                                  │                      │
├───────────┴──────────────────────────────────┴──────────────────────┤
│  CONTROL RAIL: [CREATE EVENT] [UPLOAD CSV] [RUN SWARM] [ADD CONFLICT]│
├─────────────────────────────────────────────────────────────────────┤
│  BOTTOM TABS: [ Schedule ]  [ Approvals (2) ]  [ Risk Flags ]       │
└─────────────────────────────────────────────────────────────────────┘
```

---

### 8.2 Top Bar

```css
.topbar {
  height: 56px;
  background: var(--bg-surface);
  border-bottom: 1px solid var(--border-dim);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;
  gap: 16px;
}

.swarm-status-pill {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 5px 14px;
  background: rgba(0, 229, 255, 0.08);
  border: 1px solid rgba(0, 229, 255, 0.3);
  border-radius: 20px;
  font-family: var(--font-mono);
  font-size: 0.75rem;
  color: var(--agent-scheduler);
}

.swarm-status-dot {
  width: 6px;
  height: 6px;
  background: var(--status-active);
  border-radius: 50%;
  animation: node-heartbeat 1.5s ease-in-out infinite;
}
```

---

### 8.3 Agent Registry Panel (Left)

```
┌──────────────────────────┐
│  AGENTS (6)              │  ← Syne font header
│                          │
│  ┌────────────────────┐  │
│  │ ● Scheduler        │  │  cyan left border
│  │   ACTIVE • 3 tasks │  │  secondary text
│  └────────────────────┘  │
│                          │
│  ┌────────────────────┐  │
│  │ ◉ Email Agent      │  │  violet left border
│  │   PROCESSING       │  │  pulsing violet dot
│  └────────────────────┘  │
│                          │
│  ┌────────────────────┐  │
│  │ ○ Social Agent     │  │
│  │   WAITING APPROVAL │  │  amber border pulse
│  └────────────────────┘  │
│                          │
│  [+ ADD AGENT]           │  ← ghost button
└──────────────────────────┘
```

Clicking an agent card:
- Highlights corresponding node in the Swarm Graph (glows brighter, others dim)
- Opens a right-side detail drawer with: agent purpose, current task, last 10 log entries, output preview

---

### 8.4 Swarm Graph (Center — Primary Visual)

**Library:** `react-force-graph-2d` (2D canvas, high performance)

**Node Design:**

```javascript
// Node renderer — custom canvas drawing
const nodeCanvasObject = (node, ctx, globalScale) => {
  const agentColors = {
    scheduler_agent:  '#00E5FF',
    email_agent:      '#A855F7',
    social_agent:     '#3B82F6',
    volunteer_agent:  '#10B981',
    risk_agent:       '#F59E0B',
    analytics_agent:  '#F472B6',
    task_node:        '#374151',
    event_node:       '#1F2937',
  };

  const color = agentColors[node.type] || '#374151';
  const radius = node.isAgent ? 18 : 10;

  // Glow effect
  const grd = ctx.createRadialGradient(node.x, node.y, 0, node.x, node.y, radius * 2.5);
  grd.addColorStop(0, color + '40');
  grd.addColorStop(1, 'transparent');
  ctx.fillStyle = grd;
  ctx.beginPath();
  ctx.arc(node.x, node.y, radius * 2.5, 0, 2 * Math.PI);
  ctx.fill();

  // Hexagon body for agent nodes
  if (node.isAgent) {
    drawHexagon(ctx, node.x, node.y, radius, color);
  } else {
    // Circle for task nodes
    ctx.beginPath();
    ctx.arc(node.x, node.y, radius, 0, 2 * Math.PI);
    ctx.fillStyle = color + '20';
    ctx.strokeStyle = color;
    ctx.lineWidth = 1;
    ctx.fill();
    ctx.stroke();
  }

  // Label
  ctx.font = `${11 / globalScale}px 'Fira Code'`;
  ctx.fillStyle = '#F0F4FF';
  ctx.textAlign = 'center';
  ctx.fillText(node.label, node.x, node.y + radius + 14 / globalScale);
};
```

**Edge Animations:**

- Active communication: bright colored dashed line with animated `dashOffset`
- Idle connection: very dim `#1C2537` line
- Data packet: small glowing dot travels from source to target node at 1–2s intervals
- Conflict edge: red pulsing line

**Graph behaviors:**

- Agent nodes have fixed positions (no physics drift) — locked to corners/areas
- Task nodes spawn between agents and drift slightly
- On swarm boot: nodes fade in sequentially with stagger, edges draw in one by one
- Collision animation when conflict detected: both nodes shake briefly

---

### 8.5 Live System Logs Panel (Right)

```
┌────────────────────────────────────────┐
│  SYSTEM LOGS              [FILTER ▾]  │
├────────────────────────────────────────┤
│ > 10:14:38  sched  Schedule gen.  ✓   │  ← cyan border-left
│ > 10:14:45  social 5 posts ready  ✓   │  ← blue border-left
│ > 10:14:46  gate   Approval pause ⏸   │  ← amber border-left
│ > 10:17:03  gate   Resumed        ✓   │  ← green
│ > 10:17:04  email  Sending 50     ◌   │  ← violet, spinner
│ > 10:17:29  email  50/50 sent     ✓   │
│ > 10:17:32  risk   ⚠ Low coverage     │  ← amber, bold
│ > 10:18:00  sched  ✗ Conflict det.    │  ← red flash
│ > 10:18:01  sched  ✓ Resolved     ✓   │  ← green
│                                        │
│  ████████████████████ AUTO SCROLL ↓   │
└────────────────────────────────────────┘
```

- New entries use `log-enter` animation — slide in from left
- Auto-scrolls to latest; pauses if user manually scrolls up (shows "↓ Jump to latest" button)
- Filter dropdown: All / by agent / Errors only / Approvals only

---

### 8.6 Schedule Gantt View (Bottom Tab)

```
SCHEDULE — TechSummit 2026  [Export]  [Add Session]

Rooms         09:00    10:00    11:00    12:00    13:00
─────────────────────────────────────────────────────────
Main Hall     [════ Opening Keynote ════]  [ Break ]
Room A        [ AI Workshop    ]  [Networks Talk]
Room B                  [Cloud Talk]  [ML Workshop  ]
Seminar                        [Panel ─────────────]
─────────────────────────────────────────────────────────
                                         ↑ CONFLICT
```

- Built with `react-calendar-timeline` or custom SVG/Canvas
- Conflict sessions shown with red hatched fill + warning icon
- Drag-to-reschedule supported (triggers conflict check on drop)
- Sessions colored by track using agent color palette
- Hover tooltip: session title, speaker, room, duration, registered count

---

## 9. Event Management Interface

### 9.1 Event Creation Form

```
CREATE NEW EVENT                          ← Syne, H1 size

Event Name         [                          ]
Description        [                          ]
                   [        textarea          ]
Start Date/Time    [date picker]  [time picker]
End Date/Time      [date picker]  [time picker]
Venue              [                          ]

SESSION BUILDER    [+ ADD SESSION]
  ┌────────────────────────────────────────────┐
  │ ○ Opening Keynote  │ Bob Chen  │ 60 min    │
  │ ○ AI Workshop      │ –         │ 45 min    │
  └────────────────────────────────────────────┘

              [ CANCEL ]    [ CREATE EVENT → ]
```

All form inputs styled as:

```css
.form-input {
  background: var(--bg-elevated);
  border: 1px solid var(--border-dim);
  border-radius: 6px;
  padding: 10px 14px;
  font-family: var(--font-body);
  color: var(--text-primary);
  transition: border-color var(--dur-fast);
}

.form-input:focus {
  outline: none;
  border-color: var(--agent-scheduler);
  box-shadow: 0 0 0 3px rgba(0, 229, 255, 0.1);
}
```

---

### 9.2 CSV Upload Component

```
┌──────────────────────────────────────────────────┐
│                                                  │
│     ⊞  DRAG & DROP PARTICIPANT CSV               │
│                                                  │
│     or  [BROWSE FILES]                           │
│                                                  │
│     Supported: .csv, .xlsx — max 10MB            │
│                                                  │
└──────────────────────────────────────────────────┘
  ↓ After upload:
┌──────────────────────────────────────────────────┐
│  ✓ participants.csv  (342 rows, 4 columns)       │
│                                                  │
│  Preview:                                        │
│  Name          Email              Role           │
│  Alice Sharma  alice@email.com    attendee        │
│  Bob Chen      bob@email.com      speaker         │
│  ...                                             │
│                                                  │
│  ⚠ 3 invalid emails detected — [VIEW ERRORS]    │
│                                                  │
│  [ REUPLOAD ]          [ CONFIRM & CONTINUE → ]  │
└──────────────────────────────────────────────────┘
```

---

## 10. Motion & Interaction Design

### 10.1 Page Load Sequence

```
0ms    Background grid fades in (opacity 0→1, 800ms)
100ms  Navbar slides down (y: -64 → 0, ease-snap)
300ms  Hero title lines stagger in (each line: y:40→0, blur: 8→0)
600ms  CTA buttons appear (scale: 0.9→1, ease-spring)
800ms  WebGL mesh nodes begin spawning (stagger 30ms each)
1200ms Floating dashboard card drifts in from right
1500ms Stats bar counters begin counting up
2000ms Features grid cards stagger in on scroll trigger
```

### 10.2 Swarm Activation Sequence

```
[CLICK "RUN SWARM"]

0ms    Button pulses + emits ripple
100ms  All agent nodes in graph light up (stagger 80ms each)
300ms  Edges start drawing in one by one (animated stroke-dasharray)
500ms  Log panel first entry appears
600ms  Scheduler node pulses brighter — "Generating schedule..."
1200ms Schedule Gantt bars animate in from left
1400ms Social node activates
1800ms Email node activates — envelope count begins ticking
2200ms Risk node does a sweep scan (rotating arc around node)
2800ms Approval gate amber glow appears — system pauses
3000ms "2 ACTIONS PENDING APPROVAL" badge appears in topbar
```

### 10.3 Conflict Introduction Sequence

```
[CLICK "INTRODUCE CONFLICT"]

0ms    Target session on Gantt flashes red (conflict-flash 3x)
200ms  Affected scheduler node briefly shakes (keyframe: x -4→4→0)
400ms  Red edge appears between conflicting sessions
500ms  Log entry: "✗ CONFLICT DETECTED — Speaker double-booked at 14:00" (red)
600ms  System pauses for 800ms (visible processing delay)
1400ms Log entry: "◌ Resolving conflict..."
2200ms Schedule bars visually shift (conflicting session slides to new slot)
2400ms Conflict edge turns green
2600ms Log entry: "✓ RESOLVED — Session moved to Room B at 15:30"
2800ms Ripple emanates from Scheduler node in success green
3000ms Email node activates: "Notifying 12 participants of schedule change"
```

### 10.4 Micro-Interactions Catalog

| Element | Trigger | Animation |
|---|---|---|
| Nav links | hover | Underline slides from left (scaleX 0→1) |
| Agent badge | hover | Left glow intensifies, background lifts |
| Graph node | hover | Scale 1→1.15, label brightens |
| Graph node | click | Pulse ring + others dim to 40% |
| CTA button | hover | Lift + shine sweep |
| Log row | hover | Background highlight slides in from left |
| Metric card | mount | Counter counts from 0 to value |
| Approval card | appear | Slides up + amber glow begins |
| Gantt bar | hover | Tooltip appears with spring |
| Schedule drag | drag start | Bar lifts (shadow + scale 1.02) |
| Error state | trigger | Flash red + subtle shake |
| Success state | trigger | Green ripple emanates outward |

---

## 11. Iconography & Data Visualization

### Icon System

Use **Lucide React** for UI icons. Custom SVG for agent identity marks.

| Agent | Icon | Color |
|---|---|---|
| Scheduler | `Calendar` + hexagon outline | Cyan `#00E5FF` |
| Email | `Mail` | Violet `#A855F7` |
| Social Media | `Rss` | Blue `#3B82F6` |
| Volunteer | `Users` | Emerald `#10B981` |
| Risk Detector | `AlertTriangle` | Amber `#F59E0B` |
| Analytics | `BarChart2` | Pink `#F472B6` |
| Orchestrator | `GitBranch` | White |

### Data Visualization Spec

**Gantt Chart (Schedule Tab)**
- Library: `react-calendar-timeline` or custom SVG
- Row height: 48px
- Time axis: 30-minute gridlines (faint `#1C2537`)
- Session bars: rounded (border-radius 4px), colored by track
- Conflict highlight: red diagonal stripe fill (`repeating-linear-gradient`)

**Agent Activity Sparklines**
- Library: Recharts `<Sparkline>` or pure CSS
- Height: 32px
- Shows last 20 task completions per agent
- Color matches agent identity

**Risk Severity Rings (Donut)**
- Library: Recharts `<PieChart>`
- Segmented by: HIGH (red), MEDIUM (amber), LOW (blue)
- Center label: total risk count
- Animation: draws in clockwise on mount

---

## 12. Responsive Design System

### Breakpoints

```css
/* ── Breakpoints */
--bp-sm:  640px;
--bp-md:  768px;
--bp-lg:  1024px;
--bp-xl:  1280px;
--bp-2xl: 1440px;
```

### Layout Adaptation

| Screen | Dashboard Layout | Changes |
|---|---|---|
| `≥ 1440px` | Full 3-column (240 / flex / 320) | Full experience |
| `1024–1439px` | 3-column compressed | Panels narrower |
| `768–1023px` | 2-column (collapsed agent panel) | Agent panel as drawer |
| `< 768px` | Single column, tabs | Graph as fullscreen, tabs for panels |

---

## 13. Accessibility & Performance

### Accessibility

```css
/* Reduced motion — respect prefers-reduced-motion */
@media (prefers-reduced-motion: reduce) {
  *,
  *::before,
  *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
  }

  .swarm-graph canvas {
    /* Freeze graph physics */
    pointer-events: none;
  }
}
```

- All interactive elements have `focus-visible` ring: `2px solid #00E5FF` with 4px offset
- Color is never the sole indicator of state — icons and labels always accompany
- Log panel uses `aria-live="polite"` for screen reader compatibility
- All agent status badges have `aria-label` with full state description
- WCAG AA contrast maintained across all text/background pairings

### Performance

| Area | Budget | Strategy |
|---|---|---|
| Graph nodes | Max 120 | Use canvas renderer, not SVG |
| WebGL mesh | < 2MB | Limit particle count, use instanced rendering |
| Bundle size | < 300KB gzipped | Code-split dashboard from landing |
| LCP | < 2.5s | Preload hero fonts, defer WebGL init |
| Log updates | 1s debounce | Batch incoming WebSocket events |
| Dashboard FPS | 60fps | Use `requestAnimationFrame`, avoid layout thrash |

---

## 14. Implementation Stack

```
Frontend
├── Next.js 14 (App Router)
├── TailwindCSS (utility classes)
├── Framer Motion (page transitions, component animations)
├── react-force-graph-2d (swarm graph visualization)
├── Recharts (sparklines, donut charts)
├── react-calendar-timeline (Gantt schedule view)
├── Lucide React (iconography)
└── Three.js (hero WebGL mesh — optional enhancement)

Fonts (Google Fonts)
├── Syne (display / headers)
├── DM Sans (body / UI)
└── Fira Code (logs / mono)

Animation Libraries
├── CSS keyframes (ambient, looping effects)
├── Framer Motion (enter/exit, page transitions)
└── react-spring (graph node physics — optional)
```

---

## 15. Asset References & File Structure

### Recommended Project Structure

```
src/
├── app/
│   ├── page.tsx              ← Landing page
│   ├── dashboard/
│   │   └── page.tsx          ← Main dashboard
│   └── events/
│       └── [id]/page.tsx     ← Event management
│
├── components/
│   ├── ui/
│   │   ├── AgentBadge.tsx
│   │   ├── GlassPanel.tsx
│   │   ├── MetricCard.tsx
│   │   ├── ApprovalCard.tsx
│   │   ├── LogEntry.tsx
│   │   └── Button.tsx
│   │
│   ├── swarm/
│   │   ├── SwarmGraph.tsx    ← react-force-graph wrapper
│   │   ├── AgentPanel.tsx
│   │   ├── LogPanel.tsx
│   │   └── ControlRail.tsx
│   │
│   ├── landing/
│   │   ├── HeroMesh.tsx      ← WebGL / Three.js mesh
│   │   ├── FeatureBento.tsx
│   │   └── StatsBar.tsx
│   │
│   └── schedule/
│       ├── GanttChart.tsx
│       └── ConflictOverlay.tsx
│
├── styles/
│   ├── globals.css           ← CSS variables, keyframes
│   ├── animations.css        ← Full keyframe library
│   └── typography.css        ← Font definitions, scale
│
├── lib/
│   ├── animations.ts         ← Framer Motion variants
│   ├── graphConfig.ts        ← Node/edge configs
│   └── colors.ts             ← Token constants
│
└── hooks/
    ├── useSwarmSocket.ts     ← WebSocket log stream
    ├── useAgentStatus.ts     ← Agent state polling
    └── useGraphData.ts       ← Graph node/edge builder
```

---

## Quick Reference Card

```
COLORS
  Background:   #0A0E17  │  Surface: #0F1623  │  Border: #243044
  Scheduler:    #00E5FF  │  Email:   #A855F7  │  Social: #3B82F6
  Volunteer:    #10B981  │  Risk:    #F59E0B  │  Analytics: #F472B6
  Success:      #00FFA3  │  Warning: #FFB020  │  Error:  #FF4D4D

FONTS
  Display:  Syne (800, 700, 600)
  Body:     DM Sans (400, 500, 600)
  Code:     Fira Code (400, 500)

EASING
  Snap:     cubic-bezier(0.16, 1, 0.3, 1)
  Spring:   cubic-bezier(0.34, 1.56, 0.64, 1)

KEY ANIMATIONS
  node-heartbeat   │  2s ease-in-out infinite
  edge-fire        │  triggered on agent communication
  ripple-out       │  triggered on task completion
  log-enter        │  300ms on new log entry
  approval-glow    │  2s ease-in-out infinite (pending)
  conflict-flash   │  0.5s × 3 on conflict detect
  swarm-boot       │  1.2s on initialization
```

---

*DESIGN.md v2.0 — Event Logistics Swarm | Neurathon26 Grand Finale*
*Theme Code: SWARM-V4-NEURAL*
