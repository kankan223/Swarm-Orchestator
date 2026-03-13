# Docker Installation Guide for Windows

## Step 1: Install Docker Desktop

1. Download Docker Desktop from: https://www.docker.com/products/docker-desktop
2. Run the installer and follow the prompts
3. **Important**: During installation, ensure "Use WSL 2 instead of Hyper-V" is checked (recommended)
4. Restart your computer after installation

## Step 2: Verify Installation

Open PowerShell and run:
```powershell
docker --version
docker compose version
```

Both should display version numbers.

## Step 3: Start ELS

Once Docker is installed, run:
```powershell
cd c:\swarm_wind
docker compose up -d
```

## Alternative: Without Docker (Development Mode)

If Docker installation fails, you can run services locally:

### Option A: Local PostgreSQL + Redis
1. Install PostgreSQL 16: https://www.postgresql.org/download/windows/
2. Install Redis: https://github.com/microsoftarchive/redis/releases
3. Update `.env` files to use localhost connections

### Option B: Use Docker via WSL2
1. Install WSL2: `wsl --install` in PowerShell (as admin)
2. Install Ubuntu from Microsoft Store
3. Install Docker within WSL2: `sudo apt update && sudo apt install docker.io docker-compose`
4. Run ELS from WSL2 terminal

## Troubleshooting

### "docker-compose not found"
Modern Docker uses `docker compose` (space, not hyphen). The Makefile has been updated to handle this.

### Port conflicts
If ports 3000, 5432, 6379, 8000, or 8001 are in use:
- Close other applications using these ports, OR
- Edit `docker-compose.yml` to use different ports

### Permission issues
Run PowerShell as Administrator if you encounter permission errors.

## Next Steps After Docker Install

1. Copy `backend/.env.example` to `backend/.env`
2. Add your OpenAI API key to `backend/.env`
3. Run: `docker compose up -d`
4. Visit: http://localhost:3000
