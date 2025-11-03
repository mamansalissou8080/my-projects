#!/bin/bash
# SSH Reverse Tunnel Setup Script
# This script helps you set up SSH access to your test computer from anywhere

echo "=========================================="
echo "🔐 SSH Reverse Tunnel Setup"
echo "=========================================="
echo ""

# Check if SSH is installed
if ! command -v ssh &> /dev/null; then
    echo "❌ SSH is not installed. Please install OpenSSH first:"
    echo "   Ubuntu/Debian: sudo apt-get install openssh-client openssh-server"
    echo "   Fedora/RHEL: sudo dnf install openssh-clients openssh-server"
    echo "   macOS: SSH is pre-installed"
    exit 1
fi

echo "✓ SSH is installed"
echo ""

# Check if SSH server is running
if systemctl is-active --quiet ssh || systemctl is-active --quiet sshd; then
    echo "✓ SSH server is running"
else
    echo "⚠️  SSH server is not running. Starting it..."
    echo "   Run: sudo systemctl start ssh (or sshd)"
fi

echo ""
echo "=========================================="
echo "📋 Setup Options"
echo "=========================================="
echo ""
echo "Choose a method to access your computer remotely:"
echo ""
echo "1. Using a VPS/Cloud Server (Most Reliable)"
echo "   - Requires a VPS with public IP"
echo "   - Creates persistent tunnel"
echo ""
echo "2. Using serveo.net (Free, Easy)"
echo "   - No setup required"
echo "   - May be less stable"
echo ""
echo "3. Using ngrok (Popular, Free Tier)"
echo "   - Requires ngrok account"
echo "   - Easy to use"
echo ""
echo "4. Using localtunnel (Free, No Account)"
echo "   - Simple and quick"
echo "   - May have rate limits"
echo ""

read -p "Enter your choice (1-4): " choice

case $choice in
    1)
        echo ""
        echo "=== VPS/Cloud Server Method ==="
        echo ""
        read -p "Enter your VPS IP address: " vps_ip
        read -p "Enter your VPS SSH port (default 22): " vps_port
        vps_port=${vps_port:-22}
        read -p "Enter remote port to use (e.g., 2222): " remote_port
        
        echo ""
        echo "Creating SSH reverse tunnel..."
        echo "Command: ssh -R ${remote_port}:localhost:22 -p ${vps_port} root@${vps_ip}"
        echo ""
        echo "After connecting, from your other computer, SSH to your test computer using:"
        echo "  ssh -p ${remote_port} $(whoami)@${vps_ip}"
        echo ""
        read -p "Press Enter to start the tunnel (Ctrl+C to cancel)..."
        ssh -R ${remote_port}:localhost:22 -p ${vps_port} root@${vps_ip}
        ;;
        
    2)
        echo ""
        echo "=== serveo.net Method ==="
        echo ""
        echo "Creating tunnel via serveo.net..."
        echo ""
        echo "After connecting, you'll see a URL like: ssh://serveo.net:12345"
        echo "From your other computer, use that to connect:"
        echo "  ssh -J serveo.net -p PORT $(whoami)@localhost"
        echo ""
        read -p "Press Enter to start the tunnel (Ctrl+C to cancel)..."
        ssh -R 0:localhost:22 serveo.net
        ;;
        
    3)
        echo ""
        echo "=== ngrok Method ==="
        echo ""
        if ! command -v ngrok &> /dev/null; then
            echo "❌ ngrok is not installed."
            echo ""
            echo "Install ngrok:"
            echo "1. Go to https://ngrok.com/download"
            echo "2. Download and install ngrok"
            echo "3. Sign up and get your auth token"
            echo "4. Run: ngrok authtoken YOUR_TOKEN"
            echo ""
            exit 1
        fi
        
        echo "Starting ngrok tunnel for SSH..."
        echo ""
        echo "After starting, you'll see a forwarding URL like:"
        echo "  tcp://0.tcp.ngrok.io:12345 -> localhost:22"
        echo ""
        echo "From your other computer, connect using:"
        echo "  ssh -p PORT $(whoami)@0.tcp.ngrok.io"
        echo ""
        read -p "Press Enter to start ngrok (Ctrl+C to cancel)..."
        ngrok tcp 22
        ;;
        
    4)
        echo ""
        echo "=== localtunnel Method ==="
        echo ""
        if ! command -v lt &> /dev/null; then
            echo "❌ localtunnel is not installed."
            echo ""
            echo "Install localtunnel:"
            echo "  npm install -g localtunnel"
            echo ""
            exit 1
        fi
        
        echo "Starting localtunnel for SSH..."
        echo ""
        read -p "Press Enter to start tunnel (Ctrl+C to cancel)..."
        lt --port 22
        ;;
        
    *)
        echo "Invalid choice. Exiting."
        exit 1
        ;;
esac

echo ""
echo "=========================================="
echo "✓ Tunnel closed"
echo "=========================================="
