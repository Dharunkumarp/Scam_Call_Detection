# 🖥️ Testing WebRTC Voice Call on 2 Separate Laptops

## Quick Setup Guide for Two Laptops

### Prerequisites
- Both laptops must be on the **SAME WiFi network** (or connected to the same router)
- Windows Firewall configured to allow the connection
- Python and dependencies installed on **Laptop 1 (Server)**

---

## 📋 Step-by-Step Instructions

### **LAPTOP 1 (Server) - The Host**

#### Step 1: Find Your Local IP Address

Open PowerShell or Command Prompt and run:
```powershell
ipconfig
```

Look for your **IPv4 Address** under your active network connection (WiFi or Ethernet).

Example output:
```
Wireless LAN adapter Wi-Fi:
   IPv4 Address. . . . . . . . . . . : 192.168.1.105
```

**Write down this IP address!** You'll need it for Laptop 2.

Common IP ranges:
- `192.168.1.x`
- `192.168.0.x`
- `10.0.0.x`

#### Step 2: Configure Windows Firewall

**Option A: Quick Test (Temporary)**
```powershell
# Run PowerShell as Administrator
New-NetFirewallRule -DisplayName "Flask WebRTC" -Direction Inbound -LocalPort 5000 -Protocol TCP -Action Allow
```

**Option B: Manual Configuration (Recommended)**

1. Open **Windows Defender Firewall**
   - Press `Win + R`, type `firewall.cpl`, press Enter

2. Click **"Advanced settings"** (left sidebar)

3. Click **"Inbound Rules"** → **"New Rule..."** (right sidebar)

4. Follow the wizard:
   - Rule Type: **Port**
   - Protocol: **TCP**
   - Specific local ports: **5000**
   - Action: **Allow the connection**
   - Profile: Check all (Domain, Private, Public)
   - Name: **Flask WebRTC Server**

5. Click **Finish**

#### Step 3: Start the Server

1. Open PowerShell in your project directory:
```powershell
cd c:\Users\ajith\OneDrive\Desktop\SCAMCALL
```

2. Activate virtual environment (if using):
```powershell
.\venv\Scripts\Activate.ps1
```

3. Run the server:
```powershell
python app.py
```

You should see:
```
🚀 WebRTC Voice Call Server Starting...
📡 Server running on http://localhost:5000
🎤 Open multiple browser windows to test!
```

**Keep this terminal window open!**

#### Step 4: Test Locally First

Open browser on Laptop 1:
- Navigate to: `http://localhost:5000`
- Enter a name (e.g., "Alice")
- Click "Join"
- Allow microphone access

---

### **LAPTOP 2 (Client) - The Caller**

#### Step 1: Connect to the Server

1. Make sure you're on the **same WiFi network** as Laptop 1

2. Open your web browser (Chrome, Firefox, or Edge)

3. Navigate to: `http://<LAPTOP_1_IP>:5000`
   
   **Example:**
   - If Laptop 1's IP is `192.168.1.105`
   - Go to: `http://192.168.1.105:5000`

4. Enter a name (e.g., "Bob")
5. Click "Join"
6. Allow microphone access

---

## 🎤 Making a Call

### On Laptop 2 (Bob):
- You should see "Alice" in the "Available Users" list
- Click the **"📞 Call"** button next to Alice's name

### On Laptop 1 (Alice):
- An incoming call notification will appear
- Click **"✅ Answer"** to accept the call

### Both Laptops:
- Connection established! 🎉
- You can now talk to each other
- Use **"🎤 Mute"** to mute your microphone
- Use **"📞 End Call"** to hang up

---

## 🔧 Troubleshooting

### Problem: "Can't reach the server" from Laptop 2

**Solution 1: Check Network Connection**
```powershell
# On Laptop 2, ping the server
ping 192.168.1.105
```
If ping fails, laptops are not on the same network.

**Solution 2: Disable Firewall Temporarily (Testing Only)**
```powershell
# On Laptop 1 (as Administrator)
Set-NetFirewallProfile -Profile Domain,Public,Private -Enabled False

# After testing, re-enable:
Set-NetFirewallProfile -Profile Domain,Public,Private -Enabled True
```

**Solution 3: Check if Server is Running**
- On Laptop 1, make sure the Python server is still running
- Look for the "Server running on http://localhost:5000" message

**Solution 4: Try Different Browser**
- Use Chrome or Edge (best WebRTC support)
- Disable browser extensions
- Clear browser cache

### Problem: Microphone not working

**Solution:**
- Check browser permissions (click the 🔒 icon in address bar)
- Allow microphone access
- Check Windows Privacy Settings:
  - Settings → Privacy → Microphone
  - Enable "Allow apps to access your microphone"

### Problem: Can hear but poor audio quality

**Solution:**
- Move closer to WiFi router
- Close other bandwidth-heavy apps
- Use headphones to prevent echo

### Problem: Connection drops frequently

**Solution:**
- Both laptops should be on 5GHz WiFi (if available)
- Reduce distance from router
- Consider adding a TURN server for better reliability

---

## 🌐 Alternative: Testing Over the Internet

If you want to test between laptops on **different networks** (e.g., different locations):

### Option 1: Use ngrok (Quick & Easy)

1. Install ngrok: https://ngrok.com/download

2. Run ngrok:
```powershell
ngrok http 5000
```

3. You'll get a public URL like: `https://abc123.ngrok.io`

4. Share this URL with Laptop 2 anywhere in the world!

**Note:** Free ngrok URLs change each time. WebRTC works better with HTTPS.

### Option 2: Deploy to Cloud (Production)

Deploy to:
- Heroku
- DigitalOcean
- AWS
- Google Cloud

See README.md for deployment instructions.

---

## 📊 Expected Behavior

### Server Console Output (Laptop 1)
```
Client connected: xyz123abc
User registered: Alice (xyz123abc)
Client connected: def456ghi
User registered: Bob (def456ghi)
Call from def456ghi to xyz123abc
Call answered by xyz123abc for caller def456ghi
Forwarding offer from def456ghi to xyz123abc
Forwarding answer from xyz123abc to def456ghi
Forwarding ICE candidate from def456ghi to xyz123abc
Forwarding ICE candidate from xyz123abc to def456ghi
```

### Browser (Both Laptops)
- Status: "🟢 In call"
- Mute and End Call buttons visible
- Can hear each other's voice clearly

---

## 🎯 Quick Checklist

**Before Starting:**
- [ ] Both laptops on same WiFi
- [ ] Server laptop's IP address noted
- [ ] Firewall rule added
- [ ] Python dependencies installed

**On Server Laptop (Laptop 1):**
- [ ] Server running (`python app.py`)
- [ ] Can access `http://localhost:5000`
- [ ] Terminal shows "Server running"

**On Client Laptop (Laptop 2):**
- [ ] Same WiFi network
- [ ] Can ping server IP
- [ ] Can access `http://<server-ip>:5000`
- [ ] Microphone permission granted

**During Call:**
- [ ] Both users see each other in user list
- [ ] Call notification appears
- [ ] Status shows "🟢 In call"
- [ ] Audio working both ways

---

## 💡 Pro Tips

1. **Use Chrome or Edge** - Best WebRTC support
2. **Use headphones** - Prevents echo and feedback
3. **Test audio first** - Try talking to confirm both sides can hear
4. **Keep server running** - Don't close the Python terminal
5. **Check WiFi signal** - Strong signal = better quality
6. **Close other apps** - More bandwidth for the call

---

## 🆘 Still Having Issues?

### Check These:

1. **Firewall Status:**
```powershell
Get-NetFirewallRule -DisplayName "Flask WebRTC"
```

2. **Port Availability:**
```powershell
netstat -an | findstr :5000
```

3. **Server Logs:**
   - Look at the terminal where `python app.py` is running
   - Check for error messages

4. **Browser Console:**
   - Press `F12` in browser
   - Check "Console" tab for errors

---

**Happy Testing! 🎤📞**

If you encounter any issues, check the browser console (F12) and server terminal for error messages.
