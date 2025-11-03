#!/usr/bin/env python3
"""
Remote Access Server Script
This script sets up a simple remote access server on your test computer.
It allows you to execute commands remotely via HTTP requests.
"""

import http.server
import socketserver
import subprocess
import json
import os
import socket
from urllib.parse import parse_qs, urlparse
import base64
import hashlib
import secrets

# Configuration
PORT = 8888
# Generate a secure access token (change this to your own secret!)
ACCESS_TOKEN = os.environ.get('REMOTE_ACCESS_TOKEN', 'change-this-secret-token-123')

class RemoteAccessHandler(http.server.BaseHTTPRequestHandler):
    
    def _set_headers(self, status=200, content_type='application/json'):
        self.send_response(status)
        self.send_header('Content-type', content_type)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization')
        self.end_headers()
    
    def _verify_token(self):
        """Verify the access token from Authorization header"""
        auth_header = self.headers.get('Authorization', '')
        if auth_header.startswith('Bearer '):
            token = auth_header[7:]
            return token == ACCESS_TOKEN
        return False
    
    def do_OPTIONS(self):
        self._set_headers()
    
    def do_GET(self):
        """Handle GET requests"""
        if self.path == '/':
            self._set_headers(content_type='text/html')
            self.wfile.write(self._get_web_interface().encode())
        elif self.path == '/status':
            self._set_headers()
            response = {
                'status': 'online',
                'hostname': socket.gethostname(),
                'ip': self._get_local_ip()
            }
            self.wfile.write(json.dumps(response).encode())
        else:
            self._set_headers(404)
            self.wfile.write(json.dumps({'error': 'Not found'}).encode())
    
    def do_POST(self):
        """Handle POST requests for command execution"""
        if not self._verify_token():
            self._set_headers(401)
            self.wfile.write(json.dumps({'error': 'Unauthorized - Invalid token'}).encode())
            return
        
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length)
        
        try:
            data = json.loads(post_data.decode())
            command = data.get('command', '')
            
            if not command:
                self._set_headers(400)
                self.wfile.write(json.dumps({'error': 'No command provided'}).encode())
                return
            
            # Execute command
            result = self._execute_command(command)
            self._set_headers()
            self.wfile.write(json.dumps(result).encode())
            
        except json.JSONDecodeError:
            self._set_headers(400)
            self.wfile.write(json.dumps({'error': 'Invalid JSON'}).encode())
        except Exception as e:
            self._set_headers(500)
            self.wfile.write(json.dumps({'error': str(e)}).encode())
    
    def _execute_command(self, command):
        """Execute a shell command and return the result"""
        try:
            # Security: Add command restrictions here if needed
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            return {
                'success': True,
                'stdout': result.stdout,
                'stderr': result.stderr,
                'returncode': result.returncode
            }
        except subprocess.TimeoutExpired:
            return {
                'success': False,
                'error': 'Command timeout (30s)'
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def _get_local_ip(self):
        """Get the local IP address"""
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            s.close()
            return ip
        except:
            return "127.0.0.1"
    
    def _get_web_interface(self):
        """Return a simple web interface for testing"""
        return f"""
<!DOCTYPE html>
<html>
<head>
    <title>Remote Access Control Panel</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }}
        .container {{
            max-width: 800px;
            margin: 0 auto;
            background: white;
            border-radius: 10px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.2);
            padding: 30px;
        }}
        h1 {{
            color: #333;
            margin-bottom: 10px;
        }}
        .status {{
            background: #e8f5e9;
            border-left: 4px solid #4caf50;
            padding: 15px;
            margin: 20px 0;
            border-radius: 4px;
        }}
        .status.offline {{
            background: #ffebee;
            border-left-color: #f44336;
        }}
        .form-group {{
            margin: 20px 0;
        }}
        label {{
            display: block;
            margin-bottom: 8px;
            color: #555;
            font-weight: 600;
        }}
        input, textarea {{
            width: 100%;
            padding: 12px;
            border: 2px solid #ddd;
            border-radius: 6px;
            font-size: 14px;
            font-family: monospace;
        }}
        input:focus, textarea:focus {{
            outline: none;
            border-color: #667eea;
        }}
        button {{
            background: #667eea;
            color: white;
            border: none;
            padding: 12px 30px;
            border-radius: 6px;
            font-size: 16px;
            cursor: pointer;
            transition: background 0.3s;
        }}
        button:hover {{
            background: #5568d3;
        }}
        button:disabled {{
            background: #ccc;
            cursor: not-allowed;
        }}
        .output {{
            background: #1e1e1e;
            color: #d4d4d4;
            padding: 15px;
            border-radius: 6px;
            margin-top: 20px;
            font-family: 'Courier New', monospace;
            white-space: pre-wrap;
            max-height: 400px;
            overflow-y: auto;
        }}
        .error {{
            color: #f44336;
        }}
        .success {{
            color: #4caf50;
        }}
        .info {{
            background: #e3f2fd;
            border-left: 4px solid #2196f3;
            padding: 15px;
            margin: 20px 0;
            border-radius: 4px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>🖥️ Remote Access Control Panel</h1>
        <p style="color: #666; margin-bottom: 20px;">Control your test computer remotely</p>
        
        <div class="status" id="status">
            <strong>Status:</strong> <span id="statusText">Checking...</span><br>
            <strong>Hostname:</strong> <span id="hostname">-</span><br>
            <strong>Local IP:</strong> <span id="localIp">-</span>
        </div>
        
        <div class="info">
            <strong>⚠️ Security Notice:</strong><br>
            This server requires an access token for command execution. 
            Set the token in the field below (default: change-this-secret-token-123)
        </div>
        
        <div class="form-group">
            <label>Access Token:</label>
            <input type="password" id="token" value="change-this-secret-token-123" placeholder="Enter your access token">
        </div>
        
        <div class="form-group">
            <label>Command:</label>
            <textarea id="command" rows="3" placeholder="Enter shell command (e.g., ls -la, pwd, whoami)">pwd</textarea>
        </div>
        
        <button onclick="executeCommand()">Execute Command</button>
        
        <div class="output" id="output" style="display: none;"></div>
    </div>
    
    <script>
        // Check status on load
        checkStatus();
        
        async function checkStatus() {{
            try {{
                const response = await fetch('/status');
                const data = await response.json();
                document.getElementById('statusText').textContent = 'Online ✓';
                document.getElementById('hostname').textContent = data.hostname;
                document.getElementById('localIp').textContent = data.ip;
                document.getElementById('status').classList.remove('offline');
            }} catch (error) {{
                document.getElementById('statusText').textContent = 'Offline ✗';
                document.getElementById('status').classList.add('offline');
            }}
        }}
        
        async function executeCommand() {{
            const command = document.getElementById('command').value;
            const token = document.getElementById('token').value;
            const output = document.getElementById('output');
            
            if (!command) {{
                alert('Please enter a command');
                return;
            }}
            
            output.style.display = 'block';
            output.innerHTML = '<span style="color: #ffa500;">Executing...</span>';
            
            try {{
                const response = await fetch('/execute', {{
                    method: 'POST',
                    headers: {{
                        'Content-Type': 'application/json',
                        'Authorization': 'Bearer ' + token
                    }},
                    body: JSON.stringify({{ command: command }})
                }});
                
                const data = await response.json();
                
                if (response.status === 401) {{
                    output.innerHTML = '<span class="error">❌ Unauthorized: Invalid access token</span>';
                    return;
                }}
                
                if (data.success) {{
                    let result = '<span class="success">✓ Command executed successfully</span>\\n\\n';
                    result += '<strong>STDOUT:</strong>\\n' + (data.stdout || '(empty)') + '\\n\\n';
                    if (data.stderr) {{
                        result += '<strong>STDERR:</strong>\\n' + data.stderr + '\\n\\n';
                    }}
                    result += '<strong>Return Code:</strong> ' + data.returncode;
                    output.innerHTML = result;
                }} else {{
                    output.innerHTML = '<span class="error">❌ Error: ' + data.error + '</span>';
                }}
            }} catch (error) {{
                output.innerHTML = '<span class="error">❌ Network error: ' + error.message + '</span>';
            }}
        }}
        
        // Allow Enter key to execute (with Ctrl)
        document.getElementById('command').addEventListener('keydown', function(e) {{
            if (e.ctrlKey && e.key === 'Enter') {{
                executeCommand();
            }}
        }});
    </script>
</body>
</html>
        """
    
    def log_message(self, format, *args):
        """Custom log format"""
        print(f"[{self.log_date_time_string()}] {format % args}")


def main():
    print("=" * 60)
    print("🖥️  REMOTE ACCESS SERVER")
    print("=" * 60)
    print(f"\n📡 Starting server on port {PORT}...")
    print(f"🔐 Access Token: {ACCESS_TOKEN}")
    print(f"\n⚠️  SECURITY WARNING:")
    print(f"   Change the ACCESS_TOKEN before using in production!")
    print(f"   Set environment variable: export REMOTE_ACCESS_TOKEN='your-secret-token'")
    
    try:
        local_ip = socket.gethostbyname(socket.gethostname())
        print(f"\n🌐 Server URLs:")
        print(f"   Local:    http://localhost:{PORT}")
        print(f"   Network:  http://{local_ip}:{PORT}")
        print(f"\n📝 To access from another computer on the same network:")
        print(f"   Use: http://{local_ip}:{PORT}")
        print(f"\n🔧 To expose to the internet, use:")
        print(f"   - ngrok: ngrok http {PORT}")
        print(f"   - SSH tunnel: ssh -R 80:localhost:{PORT} serveo.net")
        print(f"\n✋ Press Ctrl+C to stop the server\n")
        print("=" * 60)
        
        with socketserver.TCPServer(("", PORT), RemoteAccessHandler) as httpd:
            httpd.serve_forever()
            
    except KeyboardInterrupt:
        print("\n\n🛑 Server stopped by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")


if __name__ == "__main__":
    main()
