#!/bin/bash

# System Health Monitoring Suite Setup Script
# This script sets up the complete monitoring system

set -e

echo "🚀 Setting up System Health Monitoring Suite..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if required tools are installed
check_requirements() {
    print_status "Checking system requirements..."
    
    # Check Python
    if ! command -v python3 &> /dev/null; then
        print_error "Python 3 is required but not installed."
        exit 1
    fi
    
    # Check Node.js
    if ! command -v node &> /dev/null; then
        print_error "Node.js is required but not installed."
        exit 1
    fi
    
    # Check Go
    if ! command -v go &> /dev/null; then
        print_error "Go is required but not installed."
        exit 1
    fi
    
    print_success "All requirements are satisfied"
}

# Setup Python backend
setup_backend() {
    print_status "Setting up Python backend..."
    
    cd server
    
    # Create virtual environment
    if [ ! -d "venv" ]; then
        print_status "Creating Python virtual environment..."
        python3 -m venv venv
    fi
    
    # Activate virtual environment
    source venv/bin/activate
    
    # Install dependencies
    print_status "Installing Python dependencies..."
    pip install --upgrade pip
    pip install -r requirements.txt
    
    # Setup environment configuration
    print_status "Setting up environment configuration..."
    if [ ! -f ".env" ]; then
        if [ -f "env.example" ]; then
            cp env.example .env
            print_success "Environment file created from example"
        else
            print_warning "No env.example found. Please create .env file manually."
        fi
    fi
    
    print_success "Backend setup completed"
    cd ..
}

# Setup Vue.js frontend
setup_frontend() {
    print_status "Setting up Vue.js frontend..."
    
    cd frontend
    
    # Install dependencies
    print_status "Installing Node.js dependencies..."
    npm install
    
    print_success "Frontend setup completed"
    cd ..
}

# Build Go agent
build_agent() {
    print_status "Building Go agent..."
    
    cd agent
    
    # Download dependencies
    print_status "Downloading Go dependencies..."
    go mod tidy
    
    # Build for current platform
    print_status "Building agent binary..."
    go build -o system-monitor .
    
    print_success "Agent built successfully"
    cd ..
}

# Create configuration files
create_configs() {
    print_status "Creating configuration files..."
    
    # Create agent config if it doesn't exist
    if [ ! -f "agent/config.yaml" ]; then
        print_status "Creating agent configuration..."
        cat > agent/config.yaml << EOF
# System Health Monitoring Agent Configuration
backend_api_url: "http://localhost:8000/api/v1"
machine_id: ""  # Will be auto-generated on first run
check_interval_seconds: 1800  # 30 minutes
EOF
    fi
    
    print_success "Configuration files created"
}

# Create startup scripts
create_startup_scripts() {
    print_status "Creating startup scripts..."
    
    # Backend startup script
    cat > start_backend.sh << 'EOF'
#!/bin/bash
cd server
source venv/bin/activate
python main.py
EOF
    chmod +x start_backend.sh
    
    # Frontend startup script
    cat > start_frontend.sh << 'EOF'
#!/bin/bash
cd frontend
npm run serve
EOF
    chmod +x start_frontend.sh
    
    # Agent startup script
    cat > start_agent.sh << 'EOF'
#!/bin/bash
cd agent
./system-monitor
EOF
    chmod +x start_agent.sh
    
    print_success "Startup scripts created"
}

# Main setup function
main() {
    print_status "Starting setup process..."
    
    check_requirements
    setup_backend
    setup_frontend
    build_agent
    create_configs
    create_startup_scripts
    
    echo ""
    print_success "🎉 Setup completed successfully!"
    echo ""
    echo "Next steps:"
    echo "1. Start the backend:   ./start_backend.sh"
    echo "2. Start the frontend:  ./start_frontend.sh"
    echo "3. Run the agent:       ./start_agent.sh"
    echo ""
    echo "Access the dashboard at: http://localhost:8080"
    echo "API documentation at:    http://localhost:8000/docs"
    echo ""
}

# Run main function
main "$@"
