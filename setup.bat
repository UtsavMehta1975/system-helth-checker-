@echo off
setlocal enabledelayedexpansion

echo 🚀 Setting up System Health Monitoring Suite...

REM Check if required tools are installed
echo [INFO] Checking system requirements...

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is required but not installed.
    exit /b 1
)

REM Check Node.js
node --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Node.js is required but not installed.
    exit /b 1
)

REM Check Go
go version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Go is required but not installed.
    exit /b 1
)

echo [SUCCESS] All requirements are satisfied

REM Setup Python backend
echo [INFO] Setting up Python backend...
cd server

REM Create virtual environment
if not exist "venv" (
    echo [INFO] Creating Python virtual environment...
    python -m venv venv
)

REM Activate virtual environment and install dependencies
echo [INFO] Installing Python dependencies...
call venv\Scripts\activate.bat
pip install --upgrade pip
pip install -r requirements.txt

REM Setup environment configuration
echo [INFO] Setting up environment configuration...
if not exist ".env" (
    if exist "env.example" (
        copy env.example .env
        echo [SUCCESS] Environment file created from example
    ) else (
        echo [WARNING] No env.example found. Please create .env file manually.
    )
)

echo [SUCCESS] Backend setup completed
cd ..

REM Setup Vue.js frontend
echo [INFO] Setting up Vue.js frontend...
cd frontend

REM Install dependencies
echo [INFO] Installing Node.js dependencies...
npm install

echo [SUCCESS] Frontend setup completed
cd ..

REM Build Go agent
echo [INFO] Building Go agent...
cd agent

REM Download dependencies
echo [INFO] Downloading Go dependencies...
go mod tidy

REM Build for Windows
echo [INFO] Building agent binary...
go build -o system-monitor.exe .

echo [SUCCESS] Agent built successfully
cd ..

REM Create configuration files
echo [INFO] Creating configuration files...

REM Create agent config if it doesn't exist
if not exist "agent\config.yaml" (
    echo [INFO] Creating agent configuration...
    (
        echo # System Health Monitoring Agent Configuration
        echo backend_api_url: "http://localhost:8000/api/v1"
        echo machine_id: ""  # Will be auto-generated on first run
        echo check_interval_seconds: 1800  # 30 minutes
    ) > agent\config.yaml
)

echo [SUCCESS] Configuration files created

REM Create startup scripts
echo [INFO] Creating startup scripts...

REM Backend startup script
(
    echo @echo off
    echo cd server
    echo call venv\Scripts\activate.bat
    echo python main.py
) > start_backend.bat

REM Frontend startup script
(
    echo @echo off
    echo cd frontend
    echo npm run serve
) > start_frontend.bat

REM Agent startup script
(
    echo @echo off
    echo cd agent
    echo system-monitor.exe
) > start_agent.bat

echo [SUCCESS] Startup scripts created

echo.
echo [SUCCESS] 🎉 Setup completed successfully!
echo.
echo Next steps:
echo 1. Start the backend:   start_backend.bat
echo 2. Start the frontend:  start_frontend.bat
echo 3. Run the agent:       start_agent.bat
echo.
echo Access the dashboard at: http://localhost:8080
echo API documentation at:    http://localhost:8000/docs
echo.

pause
