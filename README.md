# Cross-Platform System Health Monitoring Suite

A production-ready system monitoring solution consisting of a Go agent, FastAPI backend, and Vue.js dashboard.

## System Architecture

```
┌─────────────────┐    HTTPS/JSON    ┌─────────────────┐    MySQL     ┌─────────────────┐
│   Go Agent      │ ────────────────► │  FastAPI Server │ ────────────► │   Database      │
│   (Client)      │                  │   (Backend)     │              │                 │
└─────────────────┘                  └─────────────────┘              └─────────────────┘
                                              │
                                              │ REST API
                                              ▼
                                     ┌─────────────────┐
                                     │  Vue.js Dashboard│
                                     │   (Frontend)    │
                                     └─────────────────┘
```

## Components

### 1. Go Agent (`/agent/`)
- **Cross-platform system monitoring daemon**
- Collects system health data (disk encryption, OS updates, antivirus, sleep settings)
- Detects state changes and reports to backend
- Minimal resource footprint with configurable intervals
- Supports Windows, macOS, and Linux

### 2. FastAPI Backend (`/server/`)
- **RESTful API server with MySQL database**
- Handles agent reports and data persistence
- Provides endpoints for dashboard consumption
- Implements security measures (CORS, rate limiting)
- Automatic API documentation

### 3. Vue.js Dashboard (`/frontend/`)
- **Modern administrative web interface**
- Real-time system health monitoring
- Filtering and sorting capabilities
- Professional UI with visual indicators

## Technology Stack

- **Agent**: Go (Golang) - Cross-compilation, concurrency, system calls
- **Backend**: Python FastAPI - High performance, async, auto-documentation
- **Database**: MySQL - Production-ready, scalable database
- **Frontend**: Vue 3 + PrimeVue - Reactivity, component library
- **Communication**: JSON over HTTPS

## Quick Start

### Prerequisites
- Go 1.19+
- Python 3.8+
- Node.js 16+
- Git

### 1. Setup Backend
```bash
cd server
pip install -r requirements.txt
python main.py
```

### 2. Setup Frontend
```bash
cd frontend
npm install
npm run serve
```

### 3. Build and Run Agent
```bash
cd agent
go build -o system-monitor
./system-monitor
```

## Detailed Setup Instructions

### Backend Setup
1. Navigate to `/server/`
2. Copy `env.example` to `.env` and configure your MySQL connection
3. Install dependencies: `pip install -r requirements.txt`
4. Run the server: `python main.py`
5. Access API docs at: `http://localhost:8000/docs`

### Frontend Setup
1. Navigate to `/frontend/`
2. Install dependencies: `npm install`
3. Start development server: `npm run serve`
4. Access dashboard at: `http://localhost:8080`

### Agent Setup
1. Navigate to `/agent/`
2. Configure `config.yaml` with your backend URL
3. Build for your platform:
   - Windows: `go build -o system-monitor.exe`
   - Linux: `go build -o system-monitor`
   - macOS: `go build -o system-monitor`
4. Run the agent: `./system-monitor`

## Configuration

### Agent Configuration (`agent/config.yaml`)
```yaml
backend_api_url: "https://localhost:8000/api/v1"
machine_id: "auto-generated-uuid"
check_interval_seconds: 1800  # 30 minutes
```

### Backend Configuration
- Database: MySQL (configured via `MYSQL_URL` environment variable)
- API: Runs on `http://localhost:8000`
- CORS: Configured for frontend access
- Environment: Copy `env.example` to `.env` and configure your settings

## API Endpoints

- `POST /api/v1/report` - Agent health report submission
- `GET /api/v1/machines` - List all machines with health data
- `GET /api/v1/machines/export` - Export machine data as CSV

## Security Features

- HTTPS communication between agent and backend
- Rate limiting on report endpoints
- CORS protection
- Input validation with Pydantic models
- State change verification (defense in depth)

## Monitoring Capabilities

### System Checks
- **Disk Encryption**: Verifies full disk encryption status
- **OS Updates**: Checks for pending system updates
- **Antivirus**: Monitors antivirus software status
- **Sleep Settings**: Validates power management configuration

### Platform Support
- **Windows**: WMI queries, PowerShell commands
- **macOS**: Native system commands, diskutil
- **Linux**: Systemd, package managers, cryptsetup

## Development

### Project Structure
```
├── agent/                 # Go monitoring agent
│   ├── main.go           # Main daemon logic
│   ├── config/           # Configuration handling
│   └── system_checks/    # Platform-specific checks
├── server/               # FastAPI backend
│   ├── main.py          # FastAPI application
│   ├── models.py        # Data models
│   ├── database.py      # Database setup
│   └── routers/         # API endpoints
└── frontend/            # Vue.js dashboard
    ├── src/             # Source code
    ├── public/          # Static assets
    └── package.json     # Dependencies
```

## Production Deployment

### Agent Deployment
- Build single binary for target platform
- Deploy as system service/daemon
- Configure automatic startup

### Backend Deployment
- Use production WSGI server (Gunicorn)
- Configure reverse proxy (Nginx)
- Set up SSL certificates
- Consider PostgreSQL for production database

### Frontend Deployment
- Build production bundle: `npm run build`
- Serve static files via web server
- Configure API endpoint URLs

## Troubleshooting

### Common Issues
1. **Agent not connecting**: Check backend URL and HTTPS configuration
2. **Permission errors**: Ensure agent has necessary system access
3. **CORS errors**: Verify backend CORS configuration
4. **Database errors**: Check SQLite file permissions

### Logs
- Agent logs to stdout/stderr
- Backend logs to console with uvicorn
- Check system logs for service issues

## Contributing

1. Follow Go/Python/Vue.js best practices
2. Add comprehensive error handling
3. Include unit tests for critical functions
4. Document API changes
5. Test cross-platform compatibility

## License

This project is designed for educational and evaluation purposes.
