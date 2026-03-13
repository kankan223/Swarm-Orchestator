# Docker Installation Steps for Windows

## Step 1: Download Docker Desktop

**Open your browser and go to:**
https://www.docker.com/products/docker-desktop

Click "Download for Windows"

## Step 2: Install

1. Run the downloaded installer (Docker Desktop Installer.exe)
2. **IMPORTANT**: When prompted, check these options:
   - ✅ "Use WSL 2 instead of Hyper-V" (RECOMMENDED)
   - ✅ "Add shortcut to desktop"
3. Click "OK" and wait for installation
4. **Restart your computer** when prompted

## Step 3: Start Docker Desktop

1. After restart, open Docker Desktop from Start Menu
2. Wait for Docker to show "Docker Desktop is running" (green status)
3. Accept license terms if prompted

## Step 4: Verify Installation

**Open PowerShell and run:**
```powershell
docker --version
docker compose version
```

You should see version numbers like:
- Docker version 25.x.x
- Docker Compose version v2.x.x

## Step 5: Start ELS

Once Docker is ready, run:
```powershell
cd c:\swarm_wind
docker compose up -d
```

## Troubleshooting

### WSL2 Not Installed
If you get WSL2 errors, run in PowerShell as Admin:
```powershell
wsl --install
```
Then restart and try again.

### Port Already in Use
If ports are busy, edit `docker-compose.yml` and change:
- `"3000:3000"` → `"3001:3000"`
- `"8000:8000"` → `"8001:8000"`

### Slow Startup
First startup downloads images (~1GB). Be patient.

## After Docker is Ready

1. Copy `backend\.env.example` to `backend\.env`
2. Add your OpenAI API key to `backend\.env`
3. Run: `docker compose up -d`
4. Visit: http://localhost:3000

---

**Estimated time: 10-15 minutes**
**Requires: Admin rights + ~2GB disk space**
