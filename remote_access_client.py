#!/usr/bin/env python3
"""
Remote Access Client Script
Use this script from your other computer to connect to your test computer.
"""

import requests
import json
import sys
import argparse
from typing import Optional

class RemoteAccessClient:
    def __init__(self, server_url: str, access_token: str):
        self.server_url = server_url.rstrip('/')
        self.access_token = access_token
        self.headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {access_token}'
        }
    
    def check_status(self) -> dict:
        """Check if the server is online"""
        try:
            response = requests.get(f"{self.server_url}/status", timeout=5)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {'error': str(e), 'online': False}
    
    def execute_command(self, command: str) -> dict:
        """Execute a command on the remote server"""
        try:
            response = requests.post(
                f"{self.server_url}/execute",
                headers=self.headers,
                json={'command': command},
                timeout=35
            )
            
            if response.status_code == 401:
                return {'error': 'Unauthorized - Invalid access token', 'success': False}
            
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {'error': str(e), 'success': False}
    
    def interactive_mode(self):
        """Start an interactive shell session"""
        print("=" * 60)
        print("🖥️  REMOTE ACCESS CLIENT - Interactive Mode")
        print("=" * 60)
        print("\nChecking server status...")
        
        status = self.check_status()
        if 'error' in status:
            print(f"❌ Cannot connect to server: {status['error']}")
            return
        
        print(f"✓ Connected to: {status.get('hostname', 'Unknown')}")
        print(f"✓ Server IP: {status.get('ip', 'Unknown')}")
        print("\nType commands to execute remotely. Type 'exit' or 'quit' to close.")
        print("=" * 60 + "\n")
        
        while True:
            try:
                command = input("remote> ").strip()
                
                if not command:
                    continue
                
                if command.lower() in ['exit', 'quit', 'q']:
                    print("👋 Goodbye!")
                    break
                
                if command.lower() == 'status':
                    status = self.check_status()
                    print(json.dumps(status, indent=2))
                    continue
                
                print(f"⏳ Executing: {command}")
                result = self.execute_command(command)
                
                if result.get('success'):
                    print("\n✓ Command executed successfully")
                    if result.get('stdout'):
                        print("\n--- STDOUT ---")
                        print(result['stdout'])
                    if result.get('stderr'):
                        print("\n--- STDERR ---")
                        print(result['stderr'])
                    print(f"\nReturn Code: {result.get('returncode', 'N/A')}")
                else:
                    print(f"\n❌ Error: {result.get('error', 'Unknown error')}")
                
                print()
                
            except KeyboardInterrupt:
                print("\n\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"❌ Error: {e}\n")


def main():
    parser = argparse.ArgumentParser(
        description='Remote Access Client - Connect to your test computer',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Interactive mode
  python3 remote_access_client.py http://192.168.1.100:8888 your-token
  
  # Execute single command
  python3 remote_access_client.py http://192.168.1.100:8888 your-token -c "ls -la"
  
  # Check status
  python3 remote_access_client.py http://192.168.1.100:8888 your-token -s
        """
    )
    
    parser.add_argument('server_url', help='Server URL (e.g., http://192.168.1.100:8888)')
    parser.add_argument('token', help='Access token for authentication')
    parser.add_argument('-c', '--command', help='Execute a single command and exit')
    parser.add_argument('-s', '--status', action='store_true', help='Check server status and exit')
    
    args = parser.parse_args()
    
    client = RemoteAccessClient(args.server_url, args.token)
    
    if args.status:
        print("Checking server status...")
        status = client.check_status()
        print(json.dumps(status, indent=2))
        sys.exit(0 if 'error' not in status else 1)
    
    if args.command:
        print(f"Executing command: {args.command}")
        result = client.execute_command(args.command)
        
        if result.get('success'):
            print("\n✓ Success")
            if result.get('stdout'):
                print(result['stdout'])
            if result.get('stderr'):
                print(f"STDERR: {result['stderr']}", file=sys.stderr)
            sys.exit(result.get('returncode', 0))
        else:
            print(f"❌ Error: {result.get('error', 'Unknown error')}", file=sys.stderr)
            sys.exit(1)
    
    # Interactive mode
    client.interactive_mode()


if __name__ == "__main__":
    main()
