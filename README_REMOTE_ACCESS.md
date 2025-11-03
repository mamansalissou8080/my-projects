# 🖥️ Remote Access Setup Guide

This guide will help you set up remote access to your test computer from another computer over the internet.

## 📦 What's Included

1. **remote_access_server.py** - HTTP-based remote command server
2. **remote_access_client.py** - Client to connect from your other computer
3. **setup_ssh_tunnel.sh** - SSH tunnel setup script for full remote access

## 🚀 Quick Start

### Method 1: HTTP Remote Command Server (Easiest)

This method allows you to execute commands remotely via HTTP requests.

#### On Your Test Computer:

1. **Start the server:**
   ```bash
   python3 remote_access_server.py
   ```

2. **Note the local IP address** shown in the output (e.g., `192.168.1.100`)

3. **Expose to the internet** using one of these options:

   **Option A: Using ngrok (Recommended)**
   ```bash
   # Install ngrok from https://ngrok.com/download
   ngrok http 8888
   ```
   You'll get a public URL like: `https://abc123.ngrok.io`

   **Option B: Using serveo.net (Free, No Signup)**
   ```bash
   ssh -R 80:localhost:8888 serveo.net
   ```
   You'll get a public URL like: `https://xyz.serveo.net`

   **Option C: Using localtunnel**
   ```bash
   npm install -g localtunnel
   lt --port 8888
   ```

#### On Your Other Computer:

**Option 1: Use the Web Interface**
- Open the public URL in your browser
- Enter your access token
- Execute commands through the web interface

**Option 2: Use the Python Client**
```bash
# Interactive mode
python3 remote_access_client.py https://abc123.ngrok.io your-access-token

# Execute single command
python3 remote_access_client.py https://abc123.ngrok.io your-token -c "ls -la"

# Check status
python3 remote_access_client.py https://abc123.ngrok.io your-token -s
```

**Option 3: Use curl**
```bash
# Check status
curl https://abc123.ngrok.io/status

# Execute command
curl -X POST https://abc123.ngrok.io/execute \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer your-access-token" \
  -d '{"command": "pwd"}'
```

### Method 2: SSH Tunnel (Full Remote Access)

This method gives you full SSH access to your test computer.

#### On Your Test Computer:

1. **Make the script executable:**
   ```bash
   chmod +x setup_ssh_tunnel.sh
   ```

2. **Run the setup script:**
   ```bash
   ./setup_ssh_tunnel.sh
   ```

3. **Choose your preferred method** (ngrok, serveo.net, etc.)

4. **Note the connection details** provided by the script

#### On Your Other Computer:

Connect using SSH with the details provided:
```bash
# Example with ngrok
ssh -p 12345 username@0.tcp.ngrok.io

# Example with serveo.net
ssh -J serveo.net -p 12345 username@localhost
```

## 🔐 Security Configuration

### Change the Access Token

**Important:** Change the default access token before using!

**Method 1: Environment Variable**
```bash
export REMOTE_ACCESS_TOKEN='your-super-secret-token-here'
python3 remote_access_server.py
```

**Method 2: Edit the Script**
Open `remote_access_server.py` and change line 18:
```python
ACCESS_TOKEN = 'your-super-secret-token-here'
```

### Generate a Secure Token

```bash
# Using Python
python3 -c "import secrets; print(secrets.token_urlsafe(32))"

# Using OpenSSL
openssl rand -base64 32
```

## 📋 Common Use Cases

### Execute Commands Remotely

```bash
# Check disk space
python3 remote_access_client.py http://server:8888 token -c "df -h"

# View running processes
python3 remote_access_client.py http://server:8888 token -c "ps aux"

# Check system info
python3 remote_access_client.py http://server:8888 token -c "uname -a"

# List files
python3 remote_access_client.py http://server:8888 token -c "ls -la /home"
```

### Interactive Shell Session

```bash
python3 remote_access_client.py http://server:8888 token

# Then type commands interactively:
remote> pwd
remote> ls -la
remote> whoami
remote> exit
```

## 🌐 Network Configuration

### Same Network (LAN)

If both computers are on the same network:
1. Find your test computer's local IP: `ip addr` or `ifconfig`
2. Use that IP directly: `http://192.168.1.100:8888`
3. No tunnel needed!

### Different Networks (Internet)

Use one of the tunneling services:
- **ngrok**: Most reliable, requires account
- **serveo.net**: Free, no account needed
- **localtunnel**: Free, simple
- **VPS**: Most secure, requires your own server

## 🔧 Troubleshooting

### Server won't start
```bash
# Check if port is already in use
sudo lsof -i :8888

# Use a different port
# Edit remote_access_server.py and change PORT = 8888 to another port
```

### Can't connect from other computer
1. Check firewall settings
2. Verify the server is running
3. Test locally first: `curl http://localhost:8888/status`
4. Check tunnel service is active

### Authentication fails
1. Verify you're using the correct access token
2. Check the token in the server output
3. Make sure there are no extra spaces in the token

## 📱 Mobile Access

You can also access from mobile devices:

1. **Using a mobile browser**: Open the public URL
2. **Using Termux** (Android):
   ```bash
   pkg install python
   python remote_access_client.py http://server:8888 token
   ```

## ⚠️ Security Warnings

1. **Always use HTTPS** in production (ngrok provides this automatically)
2. **Use strong access tokens** (32+ characters)
3. **Don't expose to the internet** without authentication
4. **Monitor access logs** for suspicious activity
5. **Use SSH tunnels** for sensitive operations
6. **Keep the server updated** and patched

## 🛠️ Advanced Configuration

### Run Server as Background Service

Create a systemd service file:
```bash
sudo nano /etc/systemd/system/remote-access.service
```

Add:
```ini
[Unit]
Description=Remote Access Server
After=network.target

[Service]
Type=simple
User=yourusername
WorkingDirectory=/path/to/scripts
Environment="REMOTE_ACCESS_TOKEN=your-secret-token"
ExecStart=/usr/bin/python3 /path/to/remote_access_server.py
Restart=always

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl enable remote-access
sudo systemctl start remote-access
sudo systemctl status remote-access
```

### Auto-start Tunnel on Boot

Add to crontab:
```bash
crontab -e
```

Add line:
```
@reboot /path/to/setup_ssh_tunnel.sh
```

## 📞 Support

If you encounter issues:
1. Check the server logs
2. Verify network connectivity
3. Test with simple commands first
4. Check firewall and security settings

## 📄 License

These scripts are provided as-is for personal use. Use at your own risk.

---

**Happy Remote Computing! 🚀**
