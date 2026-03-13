# TECH-STACK.md — Event Logistics Swarm
### Engineering Stack Reference | Neurathon26 Grand Finale
**Version:** 2.0 | **Theme:** SWARM-V4-NEURAL

> This document defines every technology choice for the ELS system — what it is, why it was chosen, how it connects to other layers, and exactly how to use it. Engineers should treat this as the single source of truth for the implementation stack.

---

## Table of Contents

1. [Stack Philosophy](#1-stack-philosophy)
2. [Full Stack Overview](#2-full-stack-overview)
3. [Frontend Stack](#3-frontend-stack)
4. [Backend Stack](#4-backend-stack)
5. [Multi-Agent Orchestration](#5-multi-agent-orchestration)
6. [LLM Layer](#6-llm-layer)
7. [Data Storage](#7-data-storage)
8. [Task Queue System](#8-task-queue-system)
9. [File Processing Pipeline](#9-file-processing-pipeline)
10. [Email Integration](#10-email-integration)
11. [Real-Time Communication](#11-real-time-communication)
12. [Deployment Architecture](#12-deployment-architecture)
13. [Development Tooling](#13-development-tooling)
14. [Monitoring & Logging](#14-monitoring--logging)
15. [Security Implementation](#15-security-implementation)
16. [Integration Map](#16-integration-map)
17. [Environment Configuration](#17-environment-configuration)
18. [Dependency Reference](#18-dependency-reference)

---

## 1. Stack Philosophy

### Core Selection Criteria

Every technology in this stack was evaluated against four hackathon-specific constraints:

| Constraint | What It Means |
|---|---|
| **Speed to working demo** | Can we ship a fully running feature in < 2 hours? |
| **AI-native ecosystem** | Does it integrate cleanly with LangGraph + LLM APIs? |
| **Observable by judges** | Can we visually demonstrate what this layer does? |
| **Failure-safe** | If this breaks during demo, can we isolate and recover fast? |

### Design System Alignment

The tech stack directly supports the SWARM-V4-NEURAL design system:

- **WebSocket + Redis Pub/Sub** → powers the live log stream and agent status panel
- **FastAPI async** → enables real-time graph node state updates without polling
- **LangGraph state graph** → maps directly to the node graph visualization in `react-force-graph-2d`
- **PostgreSQL** → single source of truth for the Gantt schedule view and metrics cards
- **ChromaDB** → powers the Real-Time Event Assistant agent's semantic memory

---

## 2. Full Stack Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│                        PRESENTATION LAYER                           │
│                                                                     │
│   Next.js 14 (App Router)  ·  TailwindCSS  ·  Framer Motion        │
│   react-force-graph-2d  ·  Recharts  ·  react-calendar-timeline    │
│   Syne + DM Sans + Fira Code (Google Fonts)                        │
└──────────────────────────────┬──────────────────────────────────────┘
                               │ REST + WebSocket
┌──────────────────────────────▼──────────────────────────────────────┐
│                         API GATEWAY LAYER                           │
│                                                                     │
│                  FastAPI (Python 3.11, Async)                       │
│              Pydantic v2  ·  SQLAlchemy 2.0  ·  Alembic            │
└──────────┬───────────────────┬───────────────┬──────────────────────┘
           │                   │               │
┌──────────▼──────┐ ┌──────────▼──────┐ ┌──────▼──────────────────────┐
│  ORCHESTRATION  │ │   DATA LAYER    │ │     TASK QUEUE LAYER        │
│                 │ │                 │ │                             │
│  LangGraph      │ │  PostgreSQL     │ │  Redis  ·  RQ Workers       │
│  Agent Nodes    │ │  ChromaDB       │ │  Async Background Tasks     │
│  Shared State   │ │  (vector store) │ │                             │
└──────────┬──────┘ └─────────────────┘ └─────────────────────────────┘
           │
┌──────────▼──────────────────────────────────────────────────────────┐
│                          AGENT LAYER                                │
│                                                                     │
│  Scheduler  ·  Email  ·  Social Media  ·  Volunteer                 │
│  Risk Detector  ·  Analytics  ·  Speaker Coord.  ·  RAG Assistant   │
│                                                                     │
│                    OpenAI API (GPT-4o / GPT-4.1)                    │
└──────────────────────────────┬──────────────────────────────────────┘
                               │
┌──────────────────────────────▼──────────────────────────────────────┐
│                       EXTERNAL SERVICES                             │
│                                                                     │
│         Resend (Email API)  ·  Pandas (CSV)  ·  Vercel CDN         │
└─────────────────────────────────────────────────────────────────────┘
```

### Technology Matrix

| Layer | Technology | Version | Role |
|---|---|---|---|
| Frontend Framework | Next.js | 14 (App Router) | UI, routing, SSR |
| UI Styling | TailwindCSS | 3.4 | Utility-first styling |
| Animation | Framer Motion | 11 | Component + page animations |
| Graph Visualization | react-force-graph-2d | latest | Swarm node graph |
| Charts | Recharts | 2.x | Sparklines, donut charts |
| Schedule View | react-calendar-timeline | latest | Gantt chart |
| Icons | Lucide React | latest | UI iconography |
| Backend Framework | FastAPI | 0.111 | REST API + WebSocket |
| Language | Python | 3.11 | Backend + agents |
| ORM | SQLAlchemy | 2.0 | DB access layer |
| Migrations | Alembic | latest | Schema version control |
| Validation | Pydantic | v2 | Request/response schemas |
| Agent Orchestration | LangGraph | 0.1.x | Multi-agent graph |
| LLM SDK | LangChain | 0.2.x | LLM abstraction |
| LLM Provider | OpenAI API | GPT-4o | Content + reasoning |
| Database | PostgreSQL | 16 | Relational storage |
| Vector DB | ChromaDB | 0.5.x | Semantic memory |
| Task Queue | Redis + RQ | Redis 7, RQ 1.16 | Async workers |
| File Processing | Pandas | 2.x | CSV parsing |
| Email Service | Resend | latest | Transactional email |
| Containerization | Docker + Compose | 25 | Local dev environment |
| Frontend Hosting | Vercel | — | Production deployment |
| Backend Hosting | Render / Railway | — | Python service hosting |
| DB Hosting | Supabase / Neon | — | Managed PostgreSQL |

---

## 3. Frontend Stack

### 3.1 Next.js 14 (App Router)

**Purpose:** The organizer dashboard and landing page.

**Why Next.js over raw React:**
- App Router enables per-page layouts — landing and dashboard have completely different chrome
- Server Components reduce bundle size for data-heavy pages
- Built-in API routes useful for proxying sensitive keys during demo
- Vercel deployment is trivially fast (push → live in 30 seconds)

**Project structure alignment:**

```
app/
├── page.tsx                  # Landing page (SWARM-V4-NEURAL hero)
├── dashboard/
│   ├── layout.tsx            # Dashboard shell: topbar + panels
│   └── page.tsx              # Swarm graph + agent registry + logs
├── events/
│   ├── new/page.tsx          # Event creation form
│   └── [id]/
│       ├── schedule/page.tsx # Gantt view
│       ├── emails/page.tsx   # Email campaign view
│       └── approvals/page.tsx # Approval queue
└── api/
    └── proxy/route.ts        # API key proxy for client-side calls
```

**Key Next.js features used:**

```typescript
// ── Parallel routes for dashboard panels
// app/dashboard/@logs/page.tsx
// app/dashboard/@agents/page.tsx
// app/dashboard/@graph/page.tsx

// ── Loading UI — shows skeleton while swarm data loads
// app/dashboard/loading.tsx
export default function DashboardLoading() {
  return <SwarmGraphSkeleton />;  // pulsing node placeholder
}

// ── Error boundary — never crash the demo
// app/dashboard/error.tsx
'use client';
export default function Error({ reset }) {
  return <AgentErrorFallback onRetry={reset} />;
}
```

---

### 3.2 TailwindCSS

**Purpose:** All visual styling, implementing the SWARM-V4-NEURAL design tokens.

**Configuration — maps design system to Tailwind:**

```javascript
// tailwind.config.ts
module.exports = {
  content: ['./app/**/*.{ts,tsx}', './components/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: {
        // Agent identity colors
        'agent-scheduler':  '#00E5FF',
        'agent-email':      '#A855F7',
        'agent-social':     '#3B82F6',
        'agent-volunteer':  '#10B981',
        'agent-risk':       '#F59E0B',
        'agent-analytics':  '#F472B6',
        // Background layers
        'bg-void':      '#060912',
        'bg-base':      '#0A0E17',
        'bg-surface':   '#0F1623',
        'bg-elevated':  '#151D2E',
        'bg-overlay':   '#1A2336',
        // Semantic
        'status-success': '#00FFA3',
        'status-warning': '#FFB020',
        'status-error':   '#FF4D4D',
      },
      fontFamily: {
        display: ['Syne', 'sans-serif'],
        body:    ['DM Sans', 'sans-serif'],
        mono:    ['Fira Code', 'monospace'],
      },
      animation: {
        'node-heartbeat':  'node-heartbeat 2s ease-in-out infinite',
        'approval-glow':   'approval-glow 2s ease-in-out infinite',
        'log-enter':       'log-enter 300ms cubic-bezier(0.16,1,0.3,1)',
        'ripple-out':      'ripple-out 600ms ease-out forwards',
        'conflict-flash':  'conflict-flash 500ms ease-in-out 3',
        'swarm-boot':      'swarm-boot 1200ms cubic-bezier(0.16,1,0.3,1)',
        'scan-line':       'scan-line 8s linear infinite',
      },
      keyframes: {
        'node-heartbeat': {
          '0%, 100%': { transform: 'scale(1)',    opacity: '1' },
          '50%':       { transform: 'scale(1.08)', opacity: '0.85' },
        },
        'approval-glow': {
          '0%, 100%': { boxShadow: '0 0 10px rgba(255,176,32,0.3)' },
          '50%':       { boxShadow: '0 0 30px rgba(255,176,32,0.7), 0 0 60px rgba(255,176,32,0.3)' },
        },
        'log-enter': {
          '0%':   { transform: 'translateX(-12px)', opacity: '0' },
          '100%': { transform: 'translateX(0)',     opacity: '1' },
        },
        'ripple-out': {
          '0%':   { transform: 'scale(0.8)', opacity: '0.8' },
          '100%': { transform: 'scale(2.5)', opacity: '0' },
        },
        'conflict-flash': {
          '0%, 100%': { borderColor: '#243044' },
          '25%, 75%': { borderColor: '#FF4D4D' },
        },
        'swarm-boot': {
          '0%':   { opacity: '0', transform: 'scale(0.95)', filter: 'blur(8px)' },
          '60%':  { filter: 'blur(0)' },
          '100%': { opacity: '1', transform: 'scale(1)' },
        },
      },
      backdropBlur: { '20': '20px' },
      boxShadow: {
        'glow-cyan':    '0 0 20px rgba(0,229,255,0.35), 0 0 60px rgba(0,229,255,0.15)',
        'glow-violet':  '0 0 20px rgba(138,43,226,0.35), 0 0 60px rgba(138,43,226,0.15)',
        'glow-success': '0 0 20px rgba(0,255,163,0.35)',
        'glow-warning': '0 0 20px rgba(255,176,32,0.35)',
        'glow-error':   '0 0 20px rgba(255,77,77,0.35)',
      },
    },
  },
  plugins: [],
};
```

---

### 3.3 Framer Motion

**Purpose:** All component animations, page transitions, and orchestrated sequences defined in DESIGN.md.

**Installation:**

```bash
npm install framer-motion
```

**Core animation variants (from DESIGN.md):**

```typescript
// lib/animations.ts

export const containerVariants = {
  hidden: { opacity: 0 },
  visible: {
    opacity: 1,
    transition: { staggerChildren: 0.08, delayChildren: 0.2 }
  }
};

export const itemVariants = {
  hidden:  { opacity: 0, y: 24, filter: 'blur(4px)' },
  visible: {
    opacity: 1, y: 0, filter: 'blur(0px)',
    transition: { duration: 0.5, ease: [0.16, 1, 0.3, 1] }
  }
};

export const nodeVariants = {
  hidden:  { scale: 0, opacity: 0 },
  visible: {
    scale: 1, opacity: 1,
    transition: { type: 'spring', stiffness: 260, damping: 20 }
  }
};

export const logEntryVariants = {
  hidden:  { x: -12, opacity: 0, height: 0 },
  visible: {
    x: 0, opacity: 1, height: 'auto',
    transition: { duration: 0.25, ease: [0.16, 1, 0.3, 1] }
  }
};

// Swarm boot sequence — staggers all dashboard panels
export const swarmBootVariants = {
  hidden:  { opacity: 0, scale: 0.95, filter: 'blur(8px)' },
  visible: {
    opacity: 1, scale: 1, filter: 'blur(0px)',
    transition: {
      duration: 1.2,
      ease: [0.16, 1, 0.3, 1],
      staggerChildren: 0.15
    }
  }
};
```

---

### 3.4 react-force-graph-2d

**Purpose:** The central Swarm Graph visualization — the primary visual of the dashboard.

**Why this library:**
- Canvas-based renderer (not SVG) — handles 100+ nodes at 60fps
- Built-in physics simulation for organic node layout
- Full custom node/edge rendering via canvas API (matches DESIGN.md hex node spec)
- Zoom, pan, click interactions out of the box

**Installation:**

```bash
npm install react-force-graph-2d
```

**Core integration:**

```typescript
// components/swarm/SwarmGraph.tsx
'use client';
import ForceGraph2D from 'react-force-graph-2d';
import { useAgentGraphData } from '@/hooks/useGraphData';

const AGENT_COLORS = {
  scheduler_agent:  '#00E5FF',
  email_agent:      '#A855F7',
  social_agent:     '#3B82F6',
  volunteer_agent:  '#10B981',
  risk_agent:       '#F59E0B',
  analytics_agent:  '#F472B6',
  task_node:        '#374151',
};

export function SwarmGraph() {
  const { nodes, links } = useAgentGraphData();

  const nodeCanvasObject = (node, ctx, globalScale) => {
    const color = AGENT_COLORS[node.type] || '#374151';
    const r = node.isAgent ? 18 : 9;

    // Glow aura
    const grd = ctx.createRadialGradient(node.x, node.y, 0, node.x, node.y, r * 3);
    grd.addColorStop(0, color + '50');
    grd.addColorStop(1, 'transparent');
    ctx.fillStyle = grd;
    ctx.beginPath();
    ctx.arc(node.x, node.y, r * 3, 0, Math.PI * 2);
    ctx.fill();

    // Hexagon body for agent nodes
    if (node.isAgent) {
      drawHexagon(ctx, node.x, node.y, r, color);
    } else {
      ctx.beginPath();
      ctx.arc(node.x, node.y, r, 0, Math.PI * 2);
      ctx.fillStyle   = color + '25';
      ctx.strokeStyle = color;
      ctx.lineWidth   = 1.5 / globalScale;
      ctx.fill(); ctx.stroke();
    }

    // Label
    ctx.font      = `${10 / globalScale}px 'Fira Code'`;
    ctx.fillStyle = '#F0F4FF';
    ctx.textAlign = 'center';
    ctx.fillText(node.label, node.x, node.y + r + 12 / globalScale);
  };

  return (
    <ForceGraph2D
      graphData={{ nodes, links }}
      nodeCanvasObject={nodeCanvasObject}
      nodeCanvasObjectMode={() => 'replace'}
      linkColor={link => link.active ? link.color : '#1C2537'}
      linkWidth={link => link.active ? 2 : 0.5}
      backgroundColor="#0A0E17"
      enableNodeDrag={false}
      enableZoomInteraction={true}
    />
  );
}
```

---

### 3.5 Additional Frontend Libraries

```bash
# Schedule Gantt
npm install react-calendar-timeline

# Charts (sparklines, donut)
npm install recharts

# Icons
npm install lucide-react

# Shadcn/ui (optional component primitives)
npx shadcn-ui@latest init

# CSV parsing client-side
npm install papaparse @types/papaparse
```

---

## 4. Backend Stack

### 4.1 FastAPI (Python 3.11)

**Purpose:** REST API server, WebSocket hub, orchestration trigger endpoint.

**Why FastAPI over Flask/Django:**
- Native `async/await` — critical for non-blocking LLM calls and WebSocket streams
- Auto-generated OpenAPI docs at `/docs` — useful for demo Q&A
- Pydantic v2 integration — strict input validation, clean error messages
- Lightweight — boots in < 1 second, important for Render cold starts

**Installation:**

```bash
pip install fastapi uvicorn[standard] pydantic[email] python-multipart
```

**Application structure:**

```python
# main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import events, participants, swarm, approvals, logs, schedule

app = FastAPI(
    title="Event Logistics Swarm API",
    version="2.0",
    description="Multi-agent event orchestration backend"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://els.vercel.app", "http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(events.router,       prefix="/api/events")
app.include_router(participants.router, prefix="/api/participants")
app.include_router(swarm.router,        prefix="/api/swarm")
app.include_router(approvals.router,    prefix="/api/approvals")
app.include_router(logs.router,         prefix="/api/logs")
app.include_router(schedule.router,     prefix="/api/schedule")
```

**WebSocket endpoint for live log stream:**

```python
# app/api/logs.py
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.services.log_broadcaster import LogBroadcaster

router = APIRouter()
broadcaster = LogBroadcaster()

@router.websocket("/ws/{event_id}")
async def log_stream(websocket: WebSocket, event_id: str):
    await websocket.accept()
    await broadcaster.subscribe(event_id, websocket)
    try:
        while True:
            await websocket.receive_text()  # keep-alive ping
    except WebSocketDisconnect:
        broadcaster.unsubscribe(event_id, websocket)
```

**Complete API route reference:**

```
POST   /api/events/                          Create event
GET    /api/events/{id}                      Get event
GET    /api/events/{id}/dashboard            Dashboard summary

POST   /api/participants/{event_id}/upload   Upload CSV
GET    /api/participants/{event_id}          List participants

POST   /api/swarm/{event_id}/start           Trigger full swarm
POST   /api/swarm/{event_id}/pause           Pause swarm
GET    /api/swarm/{event_id}/status          Agent statuses

GET    /api/schedule/{event_id}              Get schedule
POST   /api/schedule/{event_id}/conflict     Introduce conflict (demo)

GET    /api/approvals/{event_id}             List pending approvals
POST   /api/approvals/{id}/approve           Approve action
POST   /api/approvals/{id}/reject            Reject action

GET    /api/logs/{event_id}                  Get logs (paginated)
WS     /api/logs/ws/{event_id}              Real-time log stream
```

---

### 4.2 SQLAlchemy 2.0 + Alembic

**Purpose:** ORM for database access; Alembic for schema migrations.

```bash
pip install sqlalchemy[asyncio] asyncpg alembic psycopg2-binary
```

```python
# app/db/models.py — key model definitions
from sqlalchemy import Column, String, DateTime, Integer, Boolean, Text, Enum
from sqlalchemy.dialects.postgresql import UUID, ARRAY
from sqlalchemy.orm import DeclarativeBase
import uuid

class Base(DeclarativeBase):
    pass

class Event(Base):
    __tablename__ = "events"
    id          = Column(UUID, primary_key=True, default=uuid.uuid4)
    name        = Column(String(255), nullable=False)
    description = Column(Text)
    start_date  = Column(DateTime(timezone=True), nullable=False)
    end_date    = Column(DateTime(timezone=True), nullable=False)
    venue       = Column(String(255))
    status      = Column(Enum('draft','active','completed'), default='draft')

class AgentTask(Base):
    __tablename__ = "agent_tasks"
    id            = Column(UUID, primary_key=True, default=uuid.uuid4)
    agent_id      = Column(String(50), nullable=False)
    action        = Column(String(255), nullable=False)
    payload       = Column(Text)   # JSON serialized
    status        = Column(Enum('pending','running','completed','failed'), default='pending')
    retries       = Column(Integer, default=0)
    error_message = Column(Text)
    created_at    = Column(DateTime(timezone=True))
    completed_at  = Column(DateTime(timezone=True))
```

---

### 4.3 Pydantic v2

**Purpose:** Request/response validation and the shared `EventSwarmState` schema.

```python
# app/schemas/swarm.py
from pydantic import BaseModel, EmailStr, field_validator
from typing import List, Dict, Optional
from datetime import datetime
from enum import Enum

class AgentStatus(str, Enum):
    idle       = "idle"
    running    = "running"
    processing = "processing"
    waiting    = "waiting"
    error      = "error"

class LogEntry(BaseModel):
    log_id:      str
    timestamp:   datetime
    agent_id:    str
    action:      str
    status:      str
    details:     Dict = {}
    duration_ms: int  = 0

class EventSwarmState(BaseModel):
    event_id:              str
    event:                 Dict
    participants:          List[Dict] = []
    sessions:              List[Dict] = []
    rooms:                 List[Dict] = []
    schedule:              List[Dict] = []
    social_posts:          List[Dict] = []
    email_queue:           List[Dict] = []
    pending_approvals:     List[Dict] = []
    pending_notifications: List[Dict] = []
    conflict_log:          List[Dict] = []
    risk_flags:            List[Dict] = []
    agent_logs:            List[LogEntry] = []
    agent_status:          Dict[str, AgentStatus] = {}
```

---

## 5. Multi-Agent Orchestration

### 5.1 LangGraph

**Purpose:** The brain of ELS — manages the entire multi-agent workflow graph, shared state, conditional routing, and human-in-the-loop approval interrupts.

**Why LangGraph over CrewAI / AutoGen:**

| Feature | LangGraph | CrewAI | AutoGen |
|---|---|---|---|
| Explicit state management | ✅ TypedDict state | ❌ implicit | ⚠️ limited |
| Conditional edges | ✅ native | ❌ basic | ⚠️ workaround |
| Human-in-the-loop | ✅ `interrupt_before` | ❌ | ⚠️ limited |
| Graph visualization mapping | ✅ direct 1:1 with UI | ❌ | ❌ |
| Loop / cycle support | ✅ native | ⚠️ limited | ✅ |
| Hackathon speed | ✅ fast setup | ✅ fast | ⚠️ verbose |

The `interrupt_before` feature maps perfectly to the DESIGN.md **Approval Gate** UI component — LangGraph literally pauses the graph and the frontend shows the amber glow approval cards.

**Installation:**

```bash
pip install langgraph langchain langchain-openai
```

**Complete graph definition:**

```python
# app/orchestrator/graph.py
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from app.orchestrator.state import EventSwarmState
from app.agents import (
    scheduler_agent_node,
    email_agent_node,
    social_agent_node,
    volunteer_agent_node,
    risk_agent_node,
    analytics_agent_node,
    approval_gate_node,
)

def build_swarm_graph():
    graph = StateGraph(EventSwarmState)

    # ── Register nodes
    graph.add_node("scheduler",   scheduler_agent_node)
    graph.add_node("social",      social_agent_node)
    graph.add_node("email",       email_agent_node)
    graph.add_node("volunteer",   volunteer_agent_node)
    graph.add_node("risk",        risk_agent_node)
    graph.add_node("analytics",   analytics_agent_node)
    graph.add_node("approval",    approval_gate_node)

    # ── Entry point
    graph.set_entry_point("scheduler")

    # ── Sequential edges
    graph.add_edge("scheduler",  "social")
    graph.add_edge("scheduler",  "volunteer")
    graph.add_edge("social",     "approval")
    graph.add_edge("volunteer",  "email")

    # ── Conditional: trigger email if schedule change notifications pending
    def route_after_scheduler(state: EventSwarmState):
        if state.get("pending_notifications"):
            return "email_urgent"
        return "risk"

    graph.add_conditional_edges(
        "scheduler",
        route_after_scheduler,
        {"email_urgent": "email", "risk": "risk"}
    )

    # ── After email, always run risk
    graph.add_edge("email",    "risk")
    graph.add_edge("approval", "email")
    graph.add_edge("risk",     "analytics")
    graph.add_edge("analytics", END)

    # ── Compile with memory checkpointing + approval interrupt
    return graph.compile(
        checkpointer=MemorySaver(),
        interrupt_before=["approval"]  # Pause here for human sign-off
    )

swarm_graph = build_swarm_graph()
```

**Triggering the graph from FastAPI:**

```python
# app/api/swarm.py
from app.orchestrator.graph import swarm_graph
from app.orchestrator.state import build_initial_state

@router.post("/{event_id}/start")
async def start_swarm(event_id: str):
    initial_state = await build_initial_state(event_id)
    config = {"configurable": {"thread_id": event_id}}

    # Run graph async — LangGraph will pause at approval node
    async for event in swarm_graph.astream(initial_state, config):
        # Broadcast each agent step to WebSocket subscribers
        await log_broadcaster.emit(event_id, event)

    return {"status": "swarm_running", "thread_id": event_id}

@router.post("/{event_id}/resume")
async def resume_swarm(event_id: str, approval_decision: ApprovalDecision):
    """Called after organizer approves/rejects items in the dashboard."""
    config = {"configurable": {"thread_id": event_id}}
    state_update = {"last_approval": approval_decision.dict()}
    await swarm_graph.aupdate_state(config, state_update)

    async for event in swarm_graph.astream(None, config):
        await log_broadcaster.emit(event_id, event)
```

---

### 5.2 Agent Node Pattern

Every agent follows an identical interface contract:

```python
# app/agents/base.py
from typing import Any
from app.orchestrator.state import EventSwarmState
from app.services.log_service import emit_log
import time

def agent_node(agent_id: str, action_fn):
    """Decorator that wraps any function as a standardized agent node."""
    async def node(state: EventSwarmState) -> EventSwarmState:
        start = time.time()
        state["agent_status"][agent_id] = "running"
        emit_log(state, agent_id, f"Starting: {agent_id}", "running")

        try:
            updated_state = await action_fn(state)
            duration_ms = int((time.time() - start) * 1000)
            emit_log(state, agent_id, "Completed", "success", duration_ms)
            updated_state["agent_status"][agent_id] = "idle"
            return updated_state

        except Exception as e:
            emit_log(state, agent_id, f"Failed: {str(e)}", "error")
            state["agent_status"][agent_id] = "error"
            return state

    return node
```

---

## 6. LLM Layer

### 6.1 OpenAI API (GPT-4o / GPT-4.1)

**Purpose:** Powers all content generation — schedule reasoning, email personalization, social media copy, risk analysis.

**Installation:**

```bash
pip install openai langchain-openai
```

**LangChain integration (used inside agents):**

```python
# app/services/llm_service.py
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
import json

# ── Base LLM — used for all agents
llm = ChatOpenAI(
    model="gpt-4o",
    temperature=0.3,    # Low temp = consistent, structured outputs
    max_tokens=2000,
    response_format={"type": "json_object"},  # Force JSON output
)

# ── Scheduler agent chain
scheduler_prompt = ChatPromptTemplate.from_messages([
    ("system", SCHEDULER_SYSTEM_PROMPT),
    ("human", "Sessions: {sessions}\nRooms: {rooms}\nSlots: {time_slots}\nConstraints: {constraints}")
])

scheduler_chain = scheduler_prompt | llm | JsonOutputParser()

async def generate_schedule(sessions, rooms, time_slots, constraints):
    result = await scheduler_chain.ainvoke({
        "sessions":    json.dumps(sessions),
        "rooms":       json.dumps(rooms),
        "time_slots":  json.dumps(time_slots),
        "constraints": json.dumps(constraints),
    })
    return result
```

**Model selection guide:**

| Agent | Model | Temp | Reason |
|---|---|---|---|
| Scheduler | GPT-4o | 0.1 | Deterministic, JSON schedule |
| Conflict Resolver | GPT-4o | 0.1 | Logical constraint solving |
| Email Personalizer | GPT-4o | 0.4 | Varied but professional |
| Social Media | GPT-4o | 0.7 | Creative copy |
| Risk Detector | GPT-4o | 0.2 | Analytical assessment |
| RAG Assistant | GPT-4o | 0.5 | Conversational + accurate |

**Cost control for hackathon:**

```python
# Always set max_tokens conservatively
# Cache demo outputs to avoid repeat API calls during presentation
from functools import lru_cache

@lru_cache(maxsize=32)
def get_cached_schedule(event_id: str, sessions_hash: str):
    """Cache schedule generation — same input = same output during demo."""
    pass
```

---

## 7. Data Storage

### 7.1 PostgreSQL 16

**Purpose:** Single source of truth for all structured data — events, participants, schedule, logs, tasks.

**Why PostgreSQL over SQLite:**
- Concurrent agent writes without locking issues
- JSONB column type for flexible agent task payloads
- Full-text search on participant and log tables
- Production-grade — same DB used in hackathon and hypothetical production

**Connection (async):**

```python
# app/db/session.py
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
import os

DATABASE_URL = os.getenv("DATABASE_URL").replace("postgresql://", "postgresql+asyncpg://")

engine = create_async_engine(DATABASE_URL, pool_size=10, max_overflow=20, echo=False)
AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

async def get_db():
    async with AsyncSessionLocal() as session:
        yield session
```

**Migration workflow:**

```bash
# Initialize
alembic init alembic

# Generate migration
alembic revision --autogenerate -m "create_initial_schema"

# Apply
alembic upgrade head

# Rollback
alembic downgrade -1
```

---

### 7.2 ChromaDB (Vector Store)

**Purpose:** Semantic memory for the Real-Time Event Assistant agent. Stores speaker bios, event FAQs, session descriptions for RAG queries.

**Installation:**

```bash
pip install chromadb langchain-chroma
```

**Setup and usage:**

```python
# app/services/vector_store.py
import chromadb
from langchain_chroma import Chroma
from langchain_openai import OpenAIEmbeddings

# ── Initialize local ChromaDB
chroma_client = chromadb.PersistentClient(path="./chroma_data")

embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
vector_store = Chroma(
    client=chroma_client,
    collection_name="event_knowledge",
    embedding_function=embeddings
)

async def index_event_documents(event_id: str, documents: list[str]):
    """Called when event is created — indexes all session/speaker info."""
    vector_store.add_texts(
        texts=documents,
        metadatas=[{"event_id": event_id} for _ in documents]
    )

async def query_event_knowledge(question: str, event_id: str, k: int = 4):
    """Used by RAG Assistant agent to answer participant queries."""
    results = vector_store.similarity_search(
        question,
        k=k,
        filter={"event_id": event_id}
    )
    return [doc.page_content for doc in results]
```

---

## 8. Task Queue System

### 8.1 Redis 7

**Purpose:** Task queue backend, agent status cache, real-time state sharing, WebSocket pub/sub channel.

**Installation:**

```bash
pip install redis[hiredis] rq
```

**Three distinct uses in ELS:**

```python
# app/services/redis_service.py
import redis.asyncio as aioredis
import json, os

redis_client = aioredis.from_url(
    os.getenv("REDIS_URL"),
    encoding="utf-8",
    decode_responses=True
)

# ── 1. Agent status cache (read by dashboard every 1s)
async def set_agent_status(event_id: str, agent_id: str, status: str):
    key = f"agent_status:{event_id}:{agent_id}"
    await redis_client.setex(key, 3600, status)  # TTL 1 hour

async def get_all_agent_statuses(event_id: str) -> dict:
    keys = await redis_client.keys(f"agent_status:{event_id}:*")
    statuses = {}
    for key in keys:
        agent_id = key.split(":")[-1]
        statuses[agent_id] = await redis_client.get(key)
    return statuses

# ── 2. Log pub/sub (WebSocket broadcaster subscribes)
async def publish_log(event_id: str, log_entry: dict):
    channel = f"logs:{event_id}"
    await redis_client.publish(channel, json.dumps(log_entry))

# ── 3. Pending approval queue
async def push_approval(event_id: str, approval: dict):
    await redis_client.lpush(f"approvals:{event_id}", json.dumps(approval))

async def pop_approval(event_id: str) -> dict | None:
    item = await redis_client.rpop(f"approvals:{event_id}")
    return json.loads(item) if item else None
```

---

### 8.2 RQ (Redis Queue) — Background Workers

**Purpose:** Heavy async tasks that shouldn't block the API response — email batch sending, CSV processing, schedule generation for large events.

```python
# app/workers/tasks.py
from rq import Queue
from redis import Redis
from app.services.email_service import send_email_batch
from app.services.csv_service import parse_and_store_participants

redis_conn = Redis.from_url(os.getenv("REDIS_URL"))
email_queue    = Queue('emails',    connection=redis_conn)
parsing_queue  = Queue('parsing',   connection=redis_conn)
schedule_queue = Queue('schedule',  connection=redis_conn)

# ── Enqueue tasks
def queue_email_batch(campaign_id: str, recipients: list):
    job = email_queue.enqueue(
        send_email_batch,
        campaign_id,
        recipients,
        job_timeout=300,           # 5 min max
        result_ttl=3600,
        failure_ttl=86400
    )
    return job.id

def queue_csv_processing(event_id: str, file_path: str):
    job = parsing_queue.enqueue(
        parse_and_store_participants,
        event_id,
        file_path,
        job_timeout=120
    )
    return job.id
```

**Worker startup:**

```bash
# Start email worker
rq worker emails --url $REDIS_URL

# Start parsing worker
rq worker parsing --url $REDIS_URL

# Watch queue (debug during demo)
rq info --url $REDIS_URL --interval 1
```

---

## 9. File Processing Pipeline

### 9.1 Pandas

**Purpose:** Parse and validate uploaded CSV/Excel participant and session files.

```bash
pip install pandas openpyxl
```

**Complete validation pipeline:**

```python
# app/services/csv_service.py
import pandas as pd
import re
from dataclasses import dataclass

@dataclass
class ValidationResult:
    valid:       bool
    row_count:   int
    error_count: int
    errors:      list[str]
    clean_df:    pd.DataFrame | None = None

def validate_and_parse_participants(file_path: str) -> ValidationResult:
    errors = []

    # ── Load file (supports both CSV and XLSX)
    try:
        if file_path.endswith('.csv'):
            df = pd.read_csv(file_path)
        else:
            df = pd.read_excel(file_path)
    except Exception as e:
        return ValidationResult(valid=False, row_count=0, error_count=1,
                                errors=[f"Cannot read file: {str(e)}"])

    # ── Column presence check
    required = {"Name", "Email", "Role"}
    missing = required - set(df.columns)
    if missing:
        return ValidationResult(valid=False, row_count=0,
                                error_count=len(missing),
                                errors=[f"Missing column: {c}" for c in missing])

    # ── CSV injection protection
    injection_chars = re.compile(r'^[=+\-@]')
    for col in df.select_dtypes(include='object').columns:
        df[col] = df[col].astype(str).apply(
            lambda v: "'" + v if injection_chars.match(v) else v
        )

    # ── Email validation
    email_re = re.compile(r'^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$')
    bad_emails = df[~df['Email'].str.match(email_re)]
    if not bad_emails.empty:
        errors.append(f"{len(bad_emails)} invalid email addresses")

    # ── Role validation
    valid_roles = {'attendee', 'speaker', 'volunteer', 'organizer'}
    bad_roles = df[~df['Role'].str.lower().isin(valid_roles)]
    if not bad_roles.empty:
        errors.append(f"{len(bad_roles)} unknown role values")

    # ── Deduplication
    dupes = df.duplicated(subset=['Email'], keep='first')
    if dupes.sum() > 0:
        errors.append(f"{dupes.sum()} duplicate emails removed")
        df = df[~dupes]

    df['Role'] = df['Role'].str.lower()
    df['Email'] = df['Email'].str.lower().str.strip()
    df['Name'] = df['Name'].str.strip()

    return ValidationResult(
        valid=len(errors) == 0,
        row_count=len(df),
        error_count=len(errors),
        errors=errors,
        clean_df=df
    )
```

---

## 10. Email Integration

### 10.1 Resend (Primary)

**Purpose:** Transactional email delivery for the Email Agent — invitations, schedule updates, change notifications.

**Why Resend over SendGrid:**
- 5-minute setup vs. SendGrid's domain verification overhead (critical for hackathon)
- Clean Python SDK
- Generous free tier (3,000 emails/month)
- Excellent deliverability

```bash
pip install resend
```

```python
# app/services/email_service.py
import resend, os
resend.api_key = os.getenv("RESEND_API_KEY")

async def send_single_email(to: str, subject: str, html_body: str) -> dict:
    try:
        response = resend.Emails.send({
            "from":    "ELS Swarm <events@yourdomain.com>",
            "to":      [to],
            "subject": subject,
            "html":    html_body,
        })
        return {"status": "sent", "id": response["id"]}
    except Exception as e:
        return {"status": "failed", "error": str(e)}

async def send_email_batch(campaign_id: str, recipients: list[dict]) -> dict:
    results = {"sent": 0, "failed": 0, "errors": []}

    # Batch in groups of 50 (rate limit safety)
    for i in range(0, len(recipients), 50):
        batch = recipients[i:i+50]
        for recipient in batch:
            result = await send_single_email(
                to=recipient["email"],
                subject=recipient["subject"],
                html_body=recipient["html_body"]
            )
            if result["status"] == "sent":
                results["sent"] += 1
            else:
                results["failed"] += 1
                results["errors"].append(result["error"])

    return results

# ── Demo/sandbox mode — logs instead of sending
SANDBOX_MODE = os.getenv("SANDBOX_MODE", "false").lower() == "true"

async def send_email(to, subject, body):
    if SANDBOX_MODE:
        print(f"[SANDBOX] → {to} | {subject}")
        return {"status": "sandbox", "id": "mock-id"}
    return await send_single_email(to, subject, body)
```

> **Demo tip:** Set `SANDBOX_MODE=true` during the presentation. All emails are logged to console and the dashboard shows delivery status — judges see the proof without needing real email infrastructure.

---

## 11. Real-Time Communication

### 11.1 WebSocket + Redis Pub/Sub

**Purpose:** Push live agent log entries, status updates, and swarm events to the dashboard without polling.

**Flow:**

```
Agent emits log entry
      │
      ▼
Redis PUBLISH → channel: logs:{event_id}
      │
      ▼
FastAPI WebSocket subscriber receives message
      │
      ▼
Forwards to all connected browser clients
      │
      ▼
React hook receives → animates new log entry into panel
```

**Frontend WebSocket hook:**

```typescript
// hooks/useSwarmSocket.ts
import { useEffect, useRef, useState } from 'react';

export function useSwarmSocket(eventId: string) {
  const ws = useRef<WebSocket | null>(null);
  const [logs, setLogs] = useState<LogEntry[]>([]);
  const [agentStatus, setAgentStatus] = useState<Record<string, string>>({});

  useEffect(() => {
    ws.current = new WebSocket(
      `${process.env.NEXT_PUBLIC_WS_URL}/api/logs/ws/${eventId}`
    );

    ws.current.onmessage = (event) => {
      const data = JSON.parse(event.data);

      if (data.type === 'log') {
        setLogs(prev => [data.entry, ...prev].slice(0, 200)); // keep last 200
      }
      if (data.type === 'agent_status') {
        setAgentStatus(prev => ({ ...prev, [data.agent_id]: data.status }));
      }
    };

    // Keep-alive ping every 30s
    const ping = setInterval(() => ws.current?.send('ping'), 30000);
    return () => { clearInterval(ping); ws.current?.close(); };
  }, [eventId]);

  return { logs, agentStatus };
}
```

---

## 12. Deployment Architecture

### 12.1 Local Development

```bash
# docker-compose.yml — one command to start everything

version: '3.9'
services:
  postgres:
    image: postgres:16
    environment:
      POSTGRES_DB: els_db
      POSTGRES_USER: els
      POSTGRES_PASSWORD: els_secret
    ports: ["5432:5432"]
    volumes: ["pgdata:/var/lib/postgresql/data"]

  redis:
    image: redis:7-alpine
    ports: ["6379:6379"]

  backend:
    build: ./backend
    command: uvicorn main:app --reload --host 0.0.0.0 --port 8000
    environment:
      DATABASE_URL: postgresql://els:els_secret@postgres:5432/els_db
      REDIS_URL: redis://redis:6379
      OPENAI_API_KEY: ${OPENAI_API_KEY}
      RESEND_API_KEY: ${RESEND_API_KEY}
      SANDBOX_MODE: "true"
    ports: ["8000:8000"]
    depends_on: [postgres, redis]
    volumes: ["./backend:/app", "./chroma_data:/app/chroma_data"]

  rq_worker:
    build: ./backend
    command: rq worker emails parsing schedule --url redis://redis:6379
    environment:
      DATABASE_URL: postgresql://els:els_secret@postgres:5432/els_db
      REDIS_URL: redis://redis:6379
      OPENAI_API_KEY: ${OPENAI_API_KEY}
    depends_on: [postgres, redis]

  frontend:
    build: ./frontend
    command: npm run dev
    ports: ["3000:3000"]
    environment:
      NEXT_PUBLIC_API_URL: http://localhost:8000
      NEXT_PUBLIC_WS_URL: ws://localhost:8000
    volumes: ["./frontend:/app"]

volumes:
  pgdata:
```

```bash
# Start everything
docker-compose up -d

# View logs
docker-compose logs -f backend

# Run migrations
docker-compose exec backend alembic upgrade head
```

---

### 12.2 Production Deployment

| Service | Host | Why |
|---|---|---|
| Frontend (Next.js) | **Vercel** | Zero-config Next.js deploy, global CDN, auto HTTPS |
| Backend (FastAPI) | **Render** | Native Python support, free tier, easy env vars |
| PostgreSQL | **Supabase** | Managed Postgres, free tier, dashboard UI |
| Redis | **Upstash** | Serverless Redis, free tier, zero ops |
| ChromaDB | **Render volume** | Persistent disk attached to backend service |

**One-command deploy:**

```bash
# Frontend
vercel --prod

# Backend — push to Render via GitHub auto-deploy
git push origin main
```

---

## 13. Development Tooling

### 13.1 Package Management

```bash
# Backend
pip install poetry          # dependency management
poetry init
poetry add fastapi uvicorn langgraph langchain-openai sqlalchemy \
           alembic redis rq pandas resend chromadb pydantic[email]

# Frontend
npm init -y
npm install next react react-dom typescript tailwindcss framer-motion \
            react-force-graph-2d recharts react-calendar-timeline lucide-react
```

### 13.2 Environment Setup

```bash
# .env (backend)
DATABASE_URL=postgresql://els:els_secret@localhost:5432/els_db
REDIS_URL=redis://localhost:6379
OPENAI_API_KEY=sk-...
RESEND_API_KEY=re_...
SANDBOX_MODE=true
CHROMA_DB_PATH=./chroma_data
SECRET_KEY=your-secret-key-here
CORS_ORIGINS=http://localhost:3000,https://els.vercel.app

# .env.local (frontend)
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_WS_URL=ws://localhost:8000
```

### 13.3 Testing

```bash
# Backend — pytest
pip install pytest pytest-asyncio httpx

# Run tests
pytest app/tests/ -v

# API testing during dev
# FastAPI auto-docs: http://localhost:8000/docs
# Redoc:            http://localhost:8000/redoc
```

---

## 14. Monitoring & Logging

### 14.1 Structured Logging

```python
# app/utils/logging.py
import logging, json
from datetime import datetime, timezone

class SwarmLogger:
    def __init__(self, event_id: str):
        self.event_id = event_id

    def log(self, agent_id: str, action: str, status: str,
            details: dict = {}, duration_ms: int = 0):
        entry = {
            "log_id":      str(uuid.uuid4()),
            "timestamp":   datetime.now(timezone.utc).isoformat(),
            "event_id":    self.event_id,
            "agent_id":    agent_id,
            "action":      action,
            "status":      status,   # success | warning | error | running
            "details":     details,
            "duration_ms": duration_ms
        }
        # 1. Write to DB
        # 2. Publish to Redis → WebSocket → Dashboard
        redis_client.publish(f"logs:{self.event_id}", json.dumps(entry))
        return entry
```

---

## 15. Security Implementation

```python
# ── 1. CSV injection protection (in csv_service.py)
injection_chars = re.compile(r'^[=+\-@]')
df[col] = df[col].apply(lambda v: "'" + v if injection_chars.match(str(v)) else v)

# ── 2. Email header sanitization
def sanitize_email_field(value: str) -> str:
    return re.sub(r'[\r\n]', '', value).strip()

# ── 3. API key security — never log, never expose to client
# All OpenAI / Resend calls happen server-side only

# ── 4. Rate limiting (FastAPI middleware)
pip install slowapi
from slowapi import Limiter
limiter = Limiter(key_func=get_remote_address)

@router.post("/swarm/{event_id}/start")
@limiter.limit("5/minute")
async def start_swarm(request: Request, event_id: str): ...

# ── 5. Input size limits
MAX_CSV_SIZE_MB = 10
if file.size > MAX_CSV_SIZE_MB * 1024 * 1024:
    raise HTTPException(413, "File too large")
```

---

## 16. Integration Map

```
User Action                Stack Layer              Response
──────────────────────────────────────────────────────────
Click "Run Swarm"    →  Next.js → FastAPI POST    →  202 Accepted
                         FastAPI → LangGraph        →  Graph starts
                         LangGraph → Agent Node     →  Agent executes
                         Agent → OpenAI API         →  LLM generates
                         Agent → PostgreSQL         →  State saved
                         Agent → Redis PUBLISH      →  Log emitted
                         Redis → WebSocket          →  Browser receives
                         React hook → State update  →  Log animates in (log-enter)
                         Agent → approval gate      →  Graph pauses
                         Redis → approval queue     →  Approval card appears
                         Organizer clicks "Approve" →  FastAPI POST /resume
                         LangGraph resumes          →  Next agent runs
                         Email Agent → Resend API   →  Emails sent
                         Agent → Redis PUBLISH      →  "50 sent" log entry
```

---

## 17. Environment Configuration

### Complete `.env` Reference

```bash
# ═══ Database ═══════════════════════════════
DATABASE_URL=postgresql+asyncpg://els:password@host:5432/els_db

# ═══ Redis ══════════════════════════════════
REDIS_URL=redis://localhost:6379

# ═══ LLM ════════════════════════════════════
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o
OPENAI_MAX_TOKENS=2000

# ═══ Email ══════════════════════════════════
RESEND_API_KEY=re_...
EMAIL_FROM=events@yourdomain.com
SANDBOX_MODE=true          # Set false for real sending

# ═══ Vector Store ════════════════════════════
CHROMA_DB_PATH=./chroma_data

# ═══ Security ════════════════════════════════
SECRET_KEY=32-char-random-string
CORS_ORIGINS=http://localhost:3000,https://els.vercel.app

# ═══ Feature Flags ═══════════════════════════
ENABLE_INNOVATION_AGENTS=true
ENABLE_RAG_ASSISTANT=true
ENABLE_ANALYTICS_AGENT=true
```

---

## 18. Dependency Reference

### Backend `requirements.txt`

```
fastapi==0.111.0
uvicorn[standard]==0.29.0
pydantic[email]==2.7.0
sqlalchemy[asyncio]==2.0.30
asyncpg==0.29.0
alembic==1.13.1
langgraph==0.1.19
langchain==0.2.5
langchain-openai==0.1.8
langchain-chroma==0.1.2
openai==1.30.0
chromadb==0.5.3
redis[hiredis]==5.0.7
rq==1.16.2
pandas==2.2.2
openpyxl==3.1.2
resend==0.8.0
python-multipart==0.0.9
slowapi==0.1.9
pytest==8.2.0
pytest-asyncio==0.23.7
httpx==0.27.0
python-dotenv==1.0.1
```

### Frontend `package.json` dependencies

```json
{
  "dependencies": {
    "next": "14.2.3",
    "react": "18.3.1",
    "react-dom": "18.3.1",
    "framer-motion": "11.2.10",
    "react-force-graph-2d": "1.25.5",
    "recharts": "2.12.7",
    "react-calendar-timeline": "0.28.0",
    "lucide-react": "0.383.0",
    "tailwindcss": "3.4.4",
    "papaparse": "5.4.1",
    "clsx": "2.1.1",
    "tailwind-merge": "2.3.0"
  },
  "devDependencies": {
    "typescript": "5.4.5",
    "@types/react": "18.3.3",
    "@types/node": "20.14.2",
    "autoprefixer": "10.4.19",
    "postcss": "8.4.38"
  }
}
```

---

## Quick Reference

```
COMMANDS
  Local start:    docker-compose up -d
  Migrations:     alembic upgrade head
  Workers:        rq worker emails parsing --url $REDIS_URL
  Frontend dev:   npm run dev
  API docs:       http://localhost:8000/docs

KEY URLS (local)
  Dashboard:      http://localhost:3000/dashboard
  API:            http://localhost:8000
  API Docs:       http://localhost:8000/docs
  Redis Monitor:  rq info --url redis://localhost:6379 --interval 1

AGENT IDs
  scheduler_agent | email_agent | social_agent
  volunteer_agent | risk_agent | analytics_agent

LLM MODELS
  All agents → gpt-4o  (temp: 0.1–0.7 per agent)
  Embeddings → text-embedding-3-small

PORTS
  Frontend:   3000
  Backend:    8000
  PostgreSQL: 5432
  Redis:      6379
```

---

*TECH-STACK.md v2.0 — Event Logistics Swarm | Neurathon26 Grand Finale*
