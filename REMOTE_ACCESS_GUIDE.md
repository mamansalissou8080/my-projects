# Remote Access Guide

This guide will help you set up remote access between your test computer and your main computer over the internet.

## What These Scripts Do

The scripts help you establish a secure SSH connection between two computers connected to the internet. SSH (Secure Shell) is a standard, secure protocol for remote access.

## Prerequisites

1. Both computers must be connected to the internet
2. SSH must be installed on both computers
3. You need to know the username and password for the test computer

## Quick Start

### On Your Test Computer (the one you want to access)

**Option 1: Using Python script**
```bash
python3 remote_access.py --mode server
```

**Option 2: Using Bash script**
```bash
./remote_access.sh server
```

This will display:
- Your local IP address (for same network access)
- Your public IP address (for internet access)
- Connection instructions

### On Your Main Computer (the one you're working from)

**Option 1: Using Python script**
```bash
python3 remote_access.py --mode client --target <IP_ADDRESS> --username <USERNAME>
```

**Option 2: Using Bash script**
```bash
./remote_access.sh client
```

Then follow the prompts to enter:
- Target IP address
- Username
- Port (default: 22)

## Connection Scenarios

### Scenario 1: Both Computers on Same Network (Easiest)

If both computers are connected to the same WiFi/network:

1. Run server mode on test computer
2. Note the LOCAL IP address (e.g., 192.168.1.100)
3. From your main computer: `ssh username@192.168.1.100`

### Scenario 2: Computers on Different Networks (Internet)

If computers are on different networks, you have two options:

#### Option A: Port Forwarding (More technical)

1. Run server mode on test computer
2. Note the PUBLIC IP address
3. Configure port forwarding on your router:
   - Forward external port 22 to the test computer's local IP
   - Instructions vary by router model
4. From your main computer: `ssh username@PUBLIC_IP`

#### Option B: Using ngrok (Easier, recommended)

ngrok creates a secure tunnel to your computer without router configuration:

1. Download ngrok from https://ngrok.com/ (free account)
2. On test computer, run: `ngrok tcp 22`
3. ngrok will display a forwarding address like: `tcp://0.tcp.ngrok.io:12345`
4. From your main computer: `ssh username@0.tcp.ngrok.io -p 12345`

## Security Considerations

1. **Strong Passwords**: Ensure your test computer has a strong password
2. **SSH Keys**: For better security, use SSH keys instead of passwords:
   ```bash
   # On your main computer, generate a key:
   ssh-keygen -t ed25519

   # Copy it to test computer:
   ssh-copy-id username@target-ip
   ```
3. **Firewall**: The test computer's firewall must allow SSH (port 22)
4. **Change Default Port**: For internet-facing connections, consider changing SSH to a non-standard port

## Troubleshooting

### "Connection refused"
- SSH server is not running on test computer
- Firewall is blocking the connection
- Wrong IP address or port

**Solution:**
```bash
# On test computer (Linux):
sudo systemctl start ssh
sudo systemctl enable ssh

# Check firewall:
sudo ufw allow 22
```

### "Permission denied"
- Wrong username or password
- SSH keys not set up correctly

**Solution:**
- Double-check username
- Verify password
- Check SSH key configuration

### "Network unreachable"
- Wrong IP address
- Computers not on same network when using local IP
- Port forwarding not configured for internet access

**Solution:**
- Verify IP addresses
- Use ngrok for internet access
- Check router port forwarding settings

### Cannot determine public IP
- Internet connection issue
- Firewall blocking API requests

**Solution:**
- Check internet connection
- Manually find public IP at https://whatismyipaddress.com/

## Advanced Usage

### Custom SSH Port

If you want to use a different port (e.g., 2222):

**Python:**
```bash
python3 remote_access.py --mode server --port 2222
python3 remote_access.py --mode client --target IP --port 2222
```

**Direct SSH:**
```bash
ssh -p 2222 username@target-ip
```

### Keep Connection Alive

To prevent disconnections:
```bash
ssh -o ServerAliveInterval=60 username@target-ip
```

### File Transfer

Once connected, you can transfer files:

**Copy file TO test computer:**
```bash
scp file.txt username@target-ip:/path/to/destination/
```

**Copy file FROM test computer:**
```bash
scp username@target-ip:/path/to/file.txt ./local-destination/
```

## Recommended Setup for Regular Use

For the best experience accessing your test computer regularly:

1. Set up SSH keys (no password needed)
2. Use ngrok for easy internet access
3. Create a simple alias on your main computer:
   ```bash
   # Add to ~/.bashrc or ~/.zshrc:
   alias connect-test="ssh username@target-ip"
   ```

## Need Help?

Common commands to check status:

**Check if SSH is installed:**
```bash
which ssh
ssh -V
```

**Check if SSH server is running (Linux):**
```bash
systemctl status ssh
```

**Check open ports:**
```bash
sudo netstat -tlnp | grep :22
```

**Test connection to yourself (on test computer):**
```bash
ssh localhost
```

If this works, SSH is configured correctly!

## Additional Tools

### VNC (Graphical Desktop Access)

If you need graphical access instead of command-line:

1. Install VNC server on test computer
2. Use similar principles with port forwarding or ngrok
3. Connect with VNC client from main computer

### TeamViewer / AnyDesk (Alternative)

For simpler graphical access without technical setup:
- Download TeamViewer or AnyDesk on both computers
- Use the provided ID and password to connect
- Works automatically over internet

## Summary

**For quick local access (same network):**
```bash
ssh username@local-ip
```

**For internet access (easiest):**
```bash
# On test computer:
ngrok tcp 22

# On main computer:
ssh username@provided-ngrok-address -p provided-port
```

Both methods are secure and reliable for accessing your test computer remotely.
