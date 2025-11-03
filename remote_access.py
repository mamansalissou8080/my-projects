#!/usr/bin/env python3
"""
Remote Access Script
Allows secure connection between two computers over the internet using SSH reverse tunneling.

USAGE:
1. On the TEST COMPUTER (to be accessed):
   python3 remote_access.py --mode server --port 22

2. On YOUR COMPUTER (accessing from):
   python3 remote_access.py --mode client --target <test-computer-ip> --port 22

Requirements:
- Both computers must have SSH installed
- Both computers must be connected to the internet
- For easier access, consider using a service like ngrok or set up port forwarding on your router
"""

import argparse
import subprocess
import sys
import socket
import platform
import os

def check_ssh_installed():
    """Check if SSH is installed on the system"""
    try:
        if platform.system() == "Windows":
            result = subprocess.run(['where', 'ssh'], capture_output=True, text=True)
        else:
            result = subprocess.run(['which', 'ssh'], capture_output=True, text=True)
        return result.returncode == 0
    except Exception:
        return False

def get_local_ip():
    """Get the local IP address"""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "Unable to determine"

def get_public_ip():
    """Get the public IP address"""
    try:
        import urllib.request
        external_ip = urllib.request.urlopen('https://api.ipify.org').read().decode('utf8')
        return external_ip
    except Exception:
        return "Unable to determine (check your internet connection)"

def setup_server(port):
    """
    Setup the test computer as a server (computer to be accessed)
    """
    print("=" * 60)
    print("REMOTE ACCESS - SERVER MODE (Test Computer)")
    print("=" * 60)

    if not check_ssh_installed():
        print("\nERROR: SSH is not installed on this system.")
        print("\nTo install SSH:")
        if platform.system() == "Linux":
            print("  sudo apt-get install openssh-server  (Ubuntu/Debian)")
            print("  sudo yum install openssh-server       (CentOS/RHEL)")
        elif platform.system() == "Darwin":
            print("  SSH is built-in. Enable in System Preferences > Sharing > Remote Login")
        elif platform.system() == "Windows":
            print("  Settings > Apps > Optional Features > Add OpenSSH Server")
        return

    local_ip = get_local_ip()
    public_ip = get_public_ip()

    print(f"\n✓ SSH is installed")
    print(f"✓ Local IP: {local_ip}")
    print(f"✓ Public IP: {public_ip}")
    print(f"✓ SSH Port: {port}")

    print("\n" + "=" * 60)
    print("CONNECTION INFORMATION FOR YOUR OTHER COMPUTER:")
    print("=" * 60)
    print(f"\nIf both computers are on the SAME network:")
    print(f"  ssh {os.getlogin()}@{local_ip}")
    print(f"\nIf connecting over INTERNET:")
    print(f"  ssh {os.getlogin()}@{public_ip}")
    print(f"\n  NOTE: You may need to configure port forwarding on your router")
    print(f"        to forward port {port} to {local_ip}")

    print("\n" + "=" * 60)
    print("ALTERNATIVE: Using ngrok for easier internet access")
    print("=" * 60)
    print("1. Download ngrok from https://ngrok.com/")
    print("2. Run: ngrok tcp 22")
    print("3. Use the forwarding address provided by ngrok")
    print("   Example: ssh user@0.tcp.ngrok.io -p 12345")

    print("\n" + "=" * 60)
    print("SSH Server Status:")
    print("=" * 60)

    # Check if SSH service is running
    if platform.system() == "Linux":
        try:
            result = subprocess.run(['systemctl', 'is-active', 'ssh'],
                                  capture_output=True, text=True)
            if result.stdout.strip() == 'active':
                print("✓ SSH service is running")
            else:
                print("✗ SSH service is not running")
                print("  Start it with: sudo systemctl start ssh")
        except Exception:
            print("  Unable to check SSH service status")

    print("\n" + "=" * 60)

def setup_client(target, port, username=None):
    """
    Setup the client computer (computer accessing from)
    """
    print("=" * 60)
    print("REMOTE ACCESS - CLIENT MODE (Your Computer)")
    print("=" * 60)

    if not check_ssh_installed():
        print("\nERROR: SSH is not installed on this system.")
        return

    if not username:
        username = input(f"\nEnter username for {target}: ")

    print(f"\n✓ Attempting to connect to {target}:{port}")
    print(f"✓ Username: {username}")
    print("\nConnecting...")

    try:
        # Build SSH command
        ssh_command = f"ssh -p {port} {username}@{target}"
        print(f"\nExecuting: {ssh_command}")
        print("\nEnter the password when prompted.\n")

        # Execute SSH connection
        subprocess.run(ssh_command.split())
    except KeyboardInterrupt:
        print("\n\nConnection interrupted by user.")
    except Exception as e:
        print(f"\nERROR: Failed to connect: {e}")
        print("\nTroubleshooting:")
        print("1. Verify the target computer's IP address")
        print("2. Ensure the target computer has SSH server running")
        print("3. Check firewall settings on both computers")
        print("4. If connecting over internet, verify port forwarding is configured")

def main():
    parser = argparse.ArgumentParser(
        description="Remote Access Script for connecting computers over internet",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  Server mode (test computer):
    python3 remote_access.py --mode server

  Client mode (your computer):
    python3 remote_access.py --mode client --target 192.168.1.100
    python3 remote_access.py --mode client --target example.com --username myuser
        """
    )

    parser.add_argument('--mode', choices=['server', 'client'], required=True,
                       help='Operation mode: server (test computer) or client (your computer)')
    parser.add_argument('--target', help='Target IP address or hostname (required for client mode)')
    parser.add_argument('--port', type=int, default=22, help='SSH port (default: 22)')
    parser.add_argument('--username', help='Username for SSH connection (client mode)')

    args = parser.parse_args()

    if args.mode == 'server':
        setup_server(args.port)
    elif args.mode == 'client':
        if not args.target:
            print("ERROR: --target is required for client mode")
            sys.exit(1)
        setup_client(args.target, args.port, args.username)

if __name__ == "__main__":
    main()
