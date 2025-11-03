#!/bin/bash

#######################################################################
# Remote Access Setup Script (Alternative Bash Version)
# Simple script for setting up remote access between computers
#######################################################################

GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

print_header() {
    echo "============================================================"
    echo "$1"
    echo "============================================================"
}

check_ssh() {
    if command -v ssh &> /dev/null; then
        echo -e "${GREEN}✓ SSH is installed${NC}"
        return 0
    else
        echo -e "${RED}✗ SSH is not installed${NC}"
        return 1
    fi
}

get_local_ip() {
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        hostname -I | awk '{print $1}'
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        ipconfig getifaddr en0
    else
        echo "Unknown"
    fi
}

get_public_ip() {
    curl -s https://api.ipify.org 2>/dev/null || echo "Unable to determine"
}

server_mode() {
    print_header "REMOTE ACCESS - SERVER MODE (Test Computer)"

    if ! check_ssh; then
        echo ""
        echo "To install SSH server:"
        echo "  Ubuntu/Debian: sudo apt-get install openssh-server"
        echo "  CentOS/RHEL:   sudo yum install openssh-server"
        echo "  macOS:         Enable in System Preferences > Sharing > Remote Login"
        exit 1
    fi

    LOCAL_IP=$(get_local_ip)
    PUBLIC_IP=$(get_public_ip)
    USERNAME=$(whoami)

    echo ""
    echo -e "${GREEN}✓ Local IP:  $LOCAL_IP${NC}"
    echo -e "${GREEN}✓ Public IP: $PUBLIC_IP${NC}"
    echo -e "${GREEN}✓ Username:  $USERNAME${NC}"
    echo ""

    print_header "CONNECTION INFORMATION FOR YOUR OTHER COMPUTER:"

    echo ""
    echo "If both computers are on the SAME network:"
    echo -e "  ${YELLOW}ssh $USERNAME@$LOCAL_IP${NC}"
    echo ""
    echo "If connecting over INTERNET:"
    echo -e "  ${YELLOW}ssh $USERNAME@$PUBLIC_IP${NC}"
    echo ""
    echo "  NOTE: You may need to configure port forwarding on your router"
    echo "        to forward port 22 to $LOCAL_IP"
    echo ""

    print_header "ALTERNATIVE: Using ngrok for easier internet access"
    echo ""
    echo "1. Download ngrok from https://ngrok.com/"
    echo "2. Run: ngrok tcp 22"
    echo "3. Use the forwarding address provided by ngrok"
    echo "   Example: ssh $USERNAME@0.tcp.ngrok.io -p 12345"
    echo ""

    # Check SSH service status on Linux
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        print_header "SSH Server Status:"
        echo ""
        if systemctl is-active --quiet ssh || systemctl is-active --quiet sshd; then
            echo -e "${GREEN}✓ SSH service is running${NC}"
        else
            echo -e "${RED}✗ SSH service is not running${NC}"
            echo "  Start it with: sudo systemctl start ssh"
        fi
        echo ""
    fi

    print_header "Setup Complete!"
    echo ""
    echo "Your test computer is ready to accept remote connections."
    echo "Use the connection information above on your other computer."
    echo ""
}

client_mode() {
    print_header "REMOTE ACCESS - CLIENT MODE (Your Computer)"

    if ! check_ssh; then
        exit 1
    fi

    echo ""
    read -p "Enter target IP or hostname: " TARGET
    read -p "Enter username (default: $(whoami)): " USERNAME
    USERNAME=${USERNAME:-$(whoami)}
    read -p "Enter port (default: 22): " PORT
    PORT=${PORT:-22}

    echo ""
    echo -e "${GREEN}✓ Connecting to $TARGET:$PORT as $USERNAME${NC}"
    echo ""
    echo "Executing: ssh -p $PORT $USERNAME@$TARGET"
    echo ""

    ssh -p "$PORT" "$USERNAME@$TARGET"
}

show_usage() {
    echo "Usage: $0 [server|client]"
    echo ""
    echo "Modes:"
    echo "  server  - Setup test computer to be accessed remotely"
    echo "  client  - Connect to test computer from your computer"
    echo ""
    echo "Examples:"
    echo "  $0 server"
    echo "  $0 client"
    exit 1
}

# Main script
if [ $# -eq 0 ]; then
    show_usage
fi

case "$1" in
    server)
        server_mode
        ;;
    client)
        client_mode
        ;;
    *)
        show_usage
        ;;
esac
