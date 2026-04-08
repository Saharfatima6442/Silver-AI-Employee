#!/bin/bash
###############################################################################
# AI Employee System - Scheduler Setup
# Sets up automated scheduling using cron jobs
###############################################################################

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON_BIN=$(which python3 || which python)
LOGS_DIR="$PROJECT_ROOT/logs"
ENV_FILE="$PROJECT_ROOT/.env"
CRON_BACKUP="$PROJECT_ROOT/crontab.backup"

echo -e "${BLUE}"
echo "╔════════════════════════════════════════════════╗"
echo "║   AI Employee System - Scheduler Setup        ║"
echo "╚════════════════════════════════════════════════╝"
echo -e "${NC}"

###############################################################################
# Functions
###############################################################################

print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠ $1${NC}"
}

print_info() {
    echo -e "${BLUE}ℹ $1${NC}"
}

check_prerequisites() {
    print_info "Checking prerequisites..."

    # Check if running on Linux/Mac
    if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "win32" ]]; then
        print_error "This script is for Linux/Mac. Use Task Scheduler on Windows."
        echo ""
        echo "For Windows setup instructions, see: SCHEDULING_GUIDE.md"
        exit 1
    fi

    # Check Python
    if [ -z "$PYTHON_BIN" ]; then
        print_error "Python not found. Please install Python 3.7+"
        exit 1
    fi
    print_success "Python found: $PYTHON_BIN"

    # Check project files
    if [ ! -f "$PROJECT_ROOT/orchestrator.py" ]; then
        print_error "orchestrator.py not found in $PROJECT_ROOT"
        exit 1
    fi
    print_success "Project files found"

    # Check .env file
    if [ ! -f "$ENV_FILE" ]; then
        print_warning ".env file not found. Creating template..."
        cp "$PROJECT_ROOT/.env.example" "$ENV_FILE"
        print_info "Please edit .env file with your API keys before continuing"
        exit 1
    fi
    print_success ".env file exists"

    # Check API key
    if ! grep -q "ANTHROPIC_API_KEY=sk-ant-" "$ENV_FILE"; then
        print_warning "ANTHROPIC_API_KEY not configured in .env"
        print_info "Please add your Anthropic API key to .env file"
    fi
}

create_directories() {
    print_info "Creating directories..."

    mkdir -p "$LOGS_DIR"
    mkdir -p "$PROJECT_ROOT/ai-employee-vault/Inbox"
    mkdir -p "$PROJECT_ROOT/ai-employee-vault/Needs_Action"
    mkdir -p "$PROJECT_ROOT/ai-employee-vault/Done"

    print_success "Directories created"
}

backup_crontab() {
    print_info "Backing up current crontab..."

    if crontab -l > "$CRON_BACKUP" 2>/dev/null; then
        print_success "Crontab backed up to: $CRON_BACKUP"
    else
        print_info "No existing crontab to backup"
        touch "$CRON_BACKUP"
    fi
}

setup_cron_jobs() {
    print_info "Setting up cron jobs..."

    # Get current crontab
    crontab -l > /tmp/current_cron 2>/dev/null || touch /tmp/current_cron

    # Check if jobs already exist
    if grep -q "ai-employee" /tmp/current_cron; then
        print_warning "AI Employee cron jobs already exist"
        read -p "Remove and reinstall? (y/n): " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            # Remove existing jobs
            grep -v "ai-employee" /tmp/current_cron > /tmp/new_cron
            mv /tmp/new_cron /tmp/current_cron
            print_success "Existing jobs removed"
        else
            print_info "Keeping existing jobs"
            rm /tmp/current_cron
            return
        fi
    fi

    # Add new cron jobs
    cat >> /tmp/current_cron << EOF

# AI Employee System - Automated Tasks
# Added: $(date)

# Load environment variables for cron
SHELL=/bin/bash
PATH=/usr/local/bin:/usr/bin:/bin
ANTHROPIC_API_KEY=$(grep ANTHROPIC_API_KEY $ENV_FILE | cut -d '=' -f2)
LINKEDIN_EMAIL=$(grep LINKEDIN_EMAIL $ENV_FILE | cut -d '=' -f2)
LINKEDIN_PASSWORD=$(grep LINKEDIN_PASSWORD $ENV_FILE | cut -d '=' -f2)

# 1. Run orchestrator every 5 minutes (main task processing)
# Processes pending tasks, manages approval, creates plans
*/5 * * * * cd $PROJECT_ROOT && $PYTHON_BIN orchestrator.py --no-watchers >> $LOGS_DIR/orchestrator_cron.log 2>&1

# 2. LinkedIn auto-post: Monday, Wednesday, Friday at 10 AM
# Generates and publishes LinkedIn content
0 10 * * 1,3,5 cd $PROJECT_ROOT && $PYTHON_BIN linkedin_poster.py schedule >> $LOGS_DIR/linkedin_cron.log 2>&1

# 3. Daily dashboard summary at 9 AM
# Generates comprehensive daily report
0 9 * * * cd $PROJECT_ROOT && $PYTHON_BIN -c "from orchestrator import Orchestrator; o = Orchestrator(); o.update_dashboard()" >> $LOGS_DIR/dashboard_cron.log 2>&1

# 4. Weekly cleanup: Archive old Done/ tasks every Sunday at 2 AM
0 2 * * 0 cd $PROJECT_ROOT && find ai-employee-vault/Done -name "*.md" -mtime +30 -exec mv {} ai-employee-vault/Done/archive/ \\; 2>&1

# 5. Log rotation: Compress old logs weekly
0 3 * * 0 cd $PROJECT_ROOT && find logs/ -name "*.log" -mtime +7 -exec gzip {} \\; 2>&1

EOF

    # Install new crontab
    crontab /tmp/current_cron
    rm /tmp/current_cron

    print_success "Cron jobs installed successfully!"
    echo ""
    print_info "Scheduled tasks:"
    echo "  • Orchestrator: Every 5 minutes"
    echo "  • LinkedIn posts: Mon/Wed/Fri at 10 AM"
    echo "  • Dashboard: Daily at 9 AM"
    echo "  • Cleanup: Weekly on Sunday at 2 AM"
    echo "  • Log rotation: Weekly on Sunday at 3 AM"
}

create_management_scripts() {
    print_info "Creating management scripts..."

    # Create start script
    cat > "$PROJECT_ROOT/start_ai_employee.sh" << 'EOF'
#!/bin/bash
# Start AI Employee System

cd "$(dirname "$0")"

echo "Starting AI Employee System..."
python3 orchestrator.py
EOF
    chmod +x "$PROJECT_ROOT/start_ai_employee.sh"
    print_success "Created: start_ai_employee.sh"

    # Create view cron script
    cat > "$PROJECT_ROOT/view_cron.sh" << 'EOF'
#!/bin/bash
# View AI Employee cron jobs

echo "Current AI Employee cron jobs:"
echo "─────────────────────────────────────────"
crontab -l | grep -A 20 "AI Employee"
EOF
    chmod +x "$PROJECT_ROOT/view_cron.sh"
    print_success "Created: view_cron.sh"

    # Create remove cron script
    cat > "$PROJECT_ROOT/remove_cron.sh" << 'EOF'
#!/bin/bash
# Remove AI Employee cron jobs

echo "Removing AI Employee cron jobs..."

# Backup first
crontab -l > crontab.backup.$(date +%Y%m%d_%H%M%S)

# Remove AI Employee jobs
crontab -l | grep -v "AI Employee" | grep -v "orchestrator.py" | grep -v "linkedin_poster.py" | crontab -

echo "✓ Cron jobs removed"
echo "Backup saved: crontab.backup.*"
EOF
    chmod +x "$PROJECT_ROOT/remove_cron.sh"
    print_success "Created: remove_cron.sh"

    # Create logs viewer script
    cat > "$PROJECT_ROOT/view_logs.sh" << 'EOF'
#!/bin/bash
# View AI Employee logs

LOGS_DIR="$(cd "$(dirname "$0")" && pwd)/logs"

echo "AI Employee System Logs"
echo "═══════════════════════════════════════"
echo ""
echo "Available logs:"
echo "  1. Orchestrator"
echo "  2. LinkedIn"
echo "  3. Dashboard"
echo "  4. Gmail Watcher"
echo "  5. WhatsApp Watcher"
echo "  6. All recent activity"
echo ""
read -p "Select (1-6): " choice

case $choice in
    1) tail -f "$LOGS_DIR/orchestrator_cron.log" ;;
    2) tail -f "$LOGS_DIR/linkedin_cron.log" ;;
    3) tail -f "$LOGS_DIR/dashboard_cron.log" ;;
    4) tail -f "$LOGS_DIR/gmail_watcher.log" ;;
    5) tail -f "$LOGS_DIR/whatsapp_watcher.log" ;;
    6) tail -f "$LOGS_DIR"/*.log ;;
    *) echo "Invalid choice" ;;
esac
EOF
    chmod +x "$PROJECT_ROOT/view_logs.sh"
    print_success "Created: view_logs.sh"
}

create_systemd_service() {
    print_info "Creating systemd service files..."

    # Main service file
    cat > "$PROJECT_ROOT/ai-employee.service" << EOF
[Unit]
Description=AI Employee Orchestrator
After=network.target

[Service]
Type=simple
User=$USER
WorkingDirectory=$PROJECT_ROOT
EnvironmentFile=$ENV_FILE
ExecStart=$PYTHON_BIN $PROJECT_ROOT/orchestrator.py
Restart=always
RestartSec=10
StandardOutput=append:$LOGS_DIR/orchestrator.log
StandardError=append:$LOGS_DIR/orchestrator_error.log

[Install]
WantedBy=multi-user.target
EOF
    print_success "Created: ai-employee.service"

    # Timer for LinkedIn
    cat > "$PROJECT_ROOT/linkedin-poster.service" << EOF
[Unit]
Description=LinkedIn Auto-Poster
After=network.target

[Service]
Type=oneshot
User=$USER
WorkingDirectory=$PROJECT_ROOT
EnvironmentFile=$ENV_FILE
ExecStart=$PYTHON_BIN $PROJECT_ROOT/linkedin_poster.py schedule
StandardOutput=append:$LOGS_DIR/linkedin.log
StandardError=append:$LOGS_DIR/linkedin_error.log
EOF
    print_success "Created: linkedin-poster.service"

    cat > "$PROJECT_ROOT/linkedin-poster.timer" << 'EOF'
[Unit]
Description=LinkedIn Auto-Poster Timer
Requires=linkedin-poster.service

[Timer]
OnCalendar=Mon,Wed,Fri *-*-* 10:00:00
Persistent=true

[Install]
WantedBy=timers.target
EOF
    print_success "Created: linkedin-poster.timer"

    # Installation instructions
    cat > "$PROJECT_ROOT/INSTALL_SYSTEMD.md" << EOF
# Systemd Installation Guide

## Install as System Service

### 1. Copy service files to systemd directory

\`\`\`bash
sudo cp ai-employee.service /etc/systemd/system/
sudo cp linkedin-poster.service /etc/systemd/system/
sudo cp linkedin-poster.timer /etc/systemd/system/
\`\`\`

### 2. Reload systemd

\`\`\`bash
sudo systemctl daemon-reload
\`\`\`

### 3. Enable and start services

\`\`\`bash
# Main orchestrator (runs continuously)
sudo systemctl enable ai-employee
sudo systemctl start ai-employee

# LinkedIn poster (timer-based)
sudo systemctl enable linkedin-poster.timer
sudo systemctl start linkedin-poster.timer
\`\`\`

### 4. Check status

\`\`\`bash
# Orchestrator status
sudo systemctl status ai-employee

# LinkedIn timer status
sudo systemctl status linkedin-poster.timer

# View logs
sudo journalctl -u ai-employee -f
sudo journalctl -u linkedin-poster -f
\`\`\`

### 5. Stop/Disable services

\`\`\`bash
# Stop
sudo systemctl stop ai-employee
sudo systemctl stop linkedin-poster.timer

# Disable (prevent auto-start)
sudo systemctl disable ai-employee
sudo systemctl disable linkedin-poster.timer
\`\`\`

## Alternative: Install as User Service (No sudo required)

\`\`\`bash
# Copy to user systemd directory
mkdir -p ~/.config/systemd/user/
cp ai-employee.service ~/.config/systemd/user/
cp linkedin-poster.service ~/.config/systemd/user/
cp linkedin-poster.timer ~/.config/systemd/user/

# Reload and enable
systemctl --user daemon-reload
systemctl --user enable ai-employee
systemctl --user start ai-employee
systemctl --user enable linkedin-poster.timer
systemctl --user start linkedin-poster.timer

# Enable user services to start on boot
sudo loginctl enable-linger $USER
\`\`\`
EOF
    print_success "Created: INSTALL_SYSTEMD.md"
}

print_summary() {
    echo ""
    echo -e "${GREEN}"
    echo "╔════════════════════════════════════════════════╗"
    echo "║   Setup Complete!                              ║"
    echo "╚════════════════════════════════════════════════╝"
    echo -e "${NC}"
    echo ""
    print_info "Configuration Summary:"
    echo ""
    echo "📂 Directories:"
    echo "   • Logs: $LOGS_DIR"
    echo "   • Vault: $PROJECT_ROOT/ai-employee-vault"
    echo ""
    echo "📋 Cron Jobs Installed:"
    echo "   • Orchestrator: Every 5 minutes"
    echo "   • LinkedIn: Mon/Wed/Fri at 10 AM"
    echo "   • Dashboard: Daily at 9 AM"
    echo "   • Cleanup: Weekly (Sunday 2 AM)"
    echo ""
    echo "🛠️  Management Scripts:"
    echo "   • ./start_ai_employee.sh - Manual start"
    echo "   • ./view_cron.sh - View scheduled jobs"
    echo "   • ./remove_cron.sh - Remove all cron jobs"
    echo "   • ./view_logs.sh - View system logs"
    echo ""
    echo "🐧 Systemd (Alternative):"
    echo "   • See INSTALL_SYSTEMD.md for systemd setup"
    echo ""
    echo "📊 Verification:"
    echo "   • Check cron: ./view_cron.sh"
    echo "   • View logs: ./view_logs.sh"
    echo "   • Test run: python3 orchestrator.py --no-watchers"
    echo ""
    print_success "AI Employee System is now scheduled!"
    echo ""
    print_warning "Important:"
    echo "   1. Verify .env file has all API keys"
    echo "   2. Test manually first before relying on cron"
    echo "   3. Monitor logs regularly: tail -f $LOGS_DIR/*.log"
    echo ""
}

###############################################################################
# Main Execution
###############################################################################

main() {
    check_prerequisites
    create_directories
    backup_crontab
    setup_cron_jobs
    create_management_scripts
    create_systemd_service
    print_summary
}

# Run main function
main
