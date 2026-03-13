---

```markdown
# repo_structure.md – Event Logistics Swarm

Version: 1.0  
Purpose: Define the complete repository structure for the Event Logistics Swarm project.

This structure supports:

• multi-agent orchestration  
• scalable backend services  
• modular frontend architecture  
• clear separation of AI agents  
• fast hackathon development  

---

# 1. Root Repository Structure

```

event-logistics-swarm/
│
├── frontend/
├── backend/
├── agents/
├── orchestrator/
├── prompts/
├── workflows/
├── database/
├── scripts/
├── docs/
├── tests/
│
├── docker/
├── .env.example
├── README.md
├── requirements.txt
├── package.json

```

---

# 2. Frontend Structure (Next.js + React)

```

frontend/
│
├── app/
│   ├── layout.tsx
│   ├── page.tsx
│
├── pages/
│   ├── index.tsx
│   ├── dashboard.tsx
│   ├── events.tsx
│
├── components/
│   ├── navbar/
│   ├── dashboard/
│   ├── swarm_graph/
│   ├── logs/
│   ├── event_forms/
│   ├── agent_status/
│
├── visualizations/
│   ├── SwarmGraph.tsx
│   ├── AgentNode.tsx
│   ├── DataFlowEdges.tsx
│
├── ui/
│   ├── buttons.tsx
│   ├── cards.tsx
│   ├── modals.tsx
│
├── hooks/
│   ├── useSwarmState.ts
│   ├── useAgents.ts
│
├── services/
│   ├── api.ts
│   ├── eventService.ts
│   ├── agentService.ts
│
├── styles/
│   ├── globals.css
│   ├── tailwind.css
│
└── utils/
├── helpers.ts

```

Purpose:

- dashboard UI
- swarm visualization
- event management interface

---

# 3. Backend Structure (FastAPI)

```

backend/
│
├── main.py
├── config.py
│
├── api/
│   ├── events.py
│   ├── participants.py
│   ├── schedule.py
│   ├── agents.py
│   ├── logs.py
│
├── services/
│   ├── event_service.py
│   ├── schedule_service.py
│   ├── email_service.py
│   ├── social_service.py
│
├── models/
│   ├── event_model.py
│   ├── participant_model.py
│   ├── session_model.py
│   ├── schedule_model.py
│
├── schemas/
│   ├── event_schema.py
│   ├── participant_schema.py
│
├── repositories/
│   ├── event_repo.py
│   ├── participant_repo.py
│
├── utils/
│   ├── logger.py
│   ├── validators.py
│
└── dependencies/
├── database.py

```

Purpose:

- API layer
- business logic
- database access

---

# 4. Agent Layer

This folder contains all **AI agents used in the swarm**.

```

agents/
│
├── base_agent.py
│
├── scheduler_agent/
│   ├── scheduler_agent.py
│   ├── schedule_logic.py
│
├── email_agent/
│   ├── email_agent.py
│   ├── email_templates.py
│
├── social_agent/
│   ├── social_agent.py
│   ├── content_generator.py
│
├── risk_agent/
│   ├── risk_agent.py
│
├── volunteer_agent/
│   ├── volunteer_agent.py
│
└── analytics_agent/
├── analytics_agent.py

```

Each agent contains:

- logic
- prompts
- task handlers

---

# 5. Orchestrator Layer (LangGraph)

This folder manages **agent coordination**.

```

orchestrator/
│
├── swarm_orchestrator.py
├── graph_builder.py
├── state_manager.py
│
├── tasks/
│   ├── scheduling_task.py
│   ├── email_task.py
│   ├── social_task.py
│
└── memory/
├── shared_state.py

```

Responsibilities:

- connect agents
- manage execution flow
- handle shared state

---

# 6. Prompt Library

Contains prompts for all LLM agents.

```

prompts/
│
├── scheduler_prompts.md
├── email_prompts.md
├── social_prompts.md
├── risk_detection_prompts.md
├── analytics_prompts.md

```

Purpose:

- centralized prompt management
- easier prompt iteration

---

# 7. Workflow Definitions

Defines system workflows.

```

workflows/
│
├── event_creation_flow.py
├── scheduling_flow.py
├── email_automation_flow.py
├── marketing_flow.py
├── conflict_resolution_flow.py

```

Each workflow orchestrates:

- agent triggers
- task execution

---

# 8. Database Layer

```

database/
│
├── migrations/
│
├── schemas/
│   ├── events.sql
│   ├── participants.sql
│   ├── sessions.sql
│   ├── schedules.sql
│
└── seed_data/
├── demo_participants.csv
├── demo_sessions.csv

```

Purpose:

- database schema
- demo data

---

# 9. Scripts

Automation scripts.

```

scripts/
│
├── seed_database.py
├── start_swarm.py
├── generate_demo_data.py

```

---

# 10. Documentation Folder

Contains project documentation.

```

docs/
│
├── PRD.md
├── extra_PRD.md
├── architecture.md
├── tech-stack.md
├── UI.md
├── UX.md
├── design.md
├── repo_structure.md

```

---

# 11. Testing Layer

```

tests/
│
├── backend_tests/
│   ├── test_events.py
│   ├── test_scheduler.py
│
├── agent_tests/
│   ├── test_scheduler_agent.py
│   ├── test_email_agent.py

```

---

# 12. Docker Configuration

```

docker/
│
├── Dockerfile.backend
├── Dockerfile.frontend
├── docker-compose.yml

```

Used for:

- consistent development environment
- deployment setup

---

# 13. Environment Configuration

```

.env

```

Example variables:

```

OPENAI_API_KEY=
DATABASE_URL=
EMAIL_API_KEY=
REDIS_URL=

```

---

# 14. Execution Flow

Full system execution flow:

```

Frontend UI
↓
FastAPI Backend
↓
Swarm Orchestrator
↓
Agents
↓
Database / External APIs

```

---

# 15. Development Workflow

Typical development process:

```

1 clone repository
2 start backend server
3 start frontend server
4 initialize swarm
5 create demo event
6 run agents

```

---

# 16. Hackathon Development Priority

Develop in this order:

1 backend APIs
2 scheduler agent
3 orchestrator
4 swarm graph UI
5 email agent
6 social agent
7 conflict resolution
8 dashboard polish

Focus on **end-to-end working prototype** first.

---