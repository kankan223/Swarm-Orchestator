# Event Logistics Swarm (ELS)
## Neurathon26 Grand Finale — SWARM-V4-NEURAL

A multi-agent AI orchestration platform for automating large-scale technical event logistics.

### Quick Start

```bash
# Start all services
docker-compose up -d

# Run database migrations
make migrate

# Seed demo data
make seed
```

### Services

- **Frontend**: Next.js 14 at http://localhost:3000
- **Backend**: FastAPI at http://localhost:8000
- **Database**: PostgreSQL 16 at localhost:5432
- **Cache**: Redis 7 at localhost:6379
- **Vector Store**: ChromaDB at localhost:8001

### Project Structure

```
swarm_wind/
├── frontend/          # Next.js 14 App Router
├── backend/           # FastAPI + LangGraph
├── docker-compose.yml # All services
└── Makefile          # Common commands
```

### Documentation

- `docs/` — Full system documentation
- `todo.md` — Development master plan
