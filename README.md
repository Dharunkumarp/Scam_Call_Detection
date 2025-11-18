# 🎤 WebRTC Voice Call Application

A real-time browser-to-browser voice calling application built with **WebRTC**, **Flask-SocketIO**, and **JavaScript**. Make voice calls directly in your browser without any external VoIP provider!

## ✨ Features

- 🔊 **Real-time voice calling** between two browsers
- 🌐 **Peer-to-peer communication** using WebRTC
- 🎯 **Simple and intuitive UI** with modern design
- 📞 **Call/Answer/Reject** functionality
- 🔇 **Mute/Unmute** controls during calls
- 👥 **Multiple users** can be online simultaneously
- 🔄 **Auto-reconnection** handling
- 📱 **Responsive design** for mobile and desktop
- 🛡️ **AI-Powered Scam Detection** - Real-time conversation analysis (NEW!)
- 🚨 **Live Scam Alerts** - Instant warnings when scam indicators detected (NEW!)
- 📊 **Risk Score Monitoring** - Continuous assessment during calls (NEW!)

## 🛠️ Technology Stack

### Frontend
- **HTML5** - Structure
- **CSS3** - Modern styling with animations
- **JavaScript (ES6+)** - WebRTC implementation
- **Socket.IO Client** - Real-time communication

### Backend
- **Python 3.x** - Server runtime
- **Flask** - Web framework
- **Flask-SocketIO** - WebSocket support
- **Eventlet** - Async I/O
- **Google Gemini 2.5 Flash** - AI-powered scam detection (NEW!)

### WebRTC Infrastructure
- **STUN Server** - Google's free STUN server (`stun.l.google.com:19302`)
- **ICE** - Interactive Connectivity Establishment
- **SDP** - Session Description Protocol

### AI/ML
- **Gemini 2.5 Flash** - Real-time audio analysis for scam detection
- **MediaRecorder API** - Audio capture during calls

## 📋 Prerequisites

- Python 3.7 or higher
- Modern web browser (Chrome, Firefox, Edge, Safari)
- Microphone access permission
- **Google Gemini API Key** (for scam detection - get free at https://makersuite.google.com/app/apikey)

## 🚀 Installation

### 1. Clone or Download the Project

```bash
cd c:\Users\ajith\OneDrive\Desktop\SCAMCALL
```

### 2. Create a Virtual Environment (Recommended)

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```powershell
pip install -r requirements.txt
```

### 4. Configure Scam Detection (Optional but Recommended)

**Option A: Use Setup Script**
```powershell
.\setup_api_key.ps1
```

**Option B: Manual Configuration**
1. Get your free Gemini API key: https://makersuite.google.com/app/apikey
2. Set environment variable:
```powershell
# Permanent (recommended)
[System.Environment]::SetEnvironmentVariable('GEMINI_API_KEY', 'your_api_key_here', 'User')

# Or temporary (current session only)
$env:GEMINI_API_KEY="your_api_key_here"
```

**Note:** The app works without the API key, but scam detection will be disabled.

## ▶️ Running the Application

### 1. Start the Server

```powershell
python app.py
```

You should see:
```
✅ Gemini API configured successfully
🚀 WebRTC Voice Call Server Starting...
📡 Server running on http://localhost:5000
🎤 Open multiple browser windows to test!
```

**Note:** If you see "⚠️ Warning: GEMINI_API_KEY not set", scam detection will be disabled.

### 2. Open in Browser

- Open your browser and navigate to: `http://localhost:5000`
- Open another browser window (or incognito/different browser): `http://localhost:5000`

### 3. Make a Call

**User 1:**
1. Enter your name (e.g., "Alice")
2. Click "Join"
3. Allow microphone access when prompted

**User 2:**
1. Enter your name (e.g., "Bob")
2. Click "Join"
3. Allow microphone access when prompted

**User 1:**
- You'll see "Bob" in the available users list
- Click the "📞 Call" button next to Bob's name

**User 2:**
- You'll receive an incoming call notification
- Click "✅ Answer" to accept

**Both users are now connected!** 🎉

### 4. Scam Detection in Action

During the call, you'll see:
- **Risk Score** updating in real-time (0-100)
- **Status** indicator (SAFE/SUSPICIOUS/SCAM ALERT)
- **AI monitoring** badge showing detection is active

If scam indicators are detected (urgency, threats, requests for passwords/OTPs, etc.):
- 🚨 **Red alert overlay** appears on both screens
- **Risk score** turns red and pulses
- **Alert sound** plays
- **End Call** button prominently displayed
- List of **detected red flags** shown

**Test it:** Try saying phrases like:
- "I'm from the IRS, your account will be frozen"
- "Please share the verification code I just sent"
- "You need to pay with gift cards immediately"

The AI will detect these scam patterns and alert you!

## 🎮 Features Explanation

### Call Flow

1. **Login** - Users enter their name and join the system
2. **User Discovery** - See all online users in the users list
3. **Initiate Call** - Click the call button next to a user
4. **Receive Call** - Other user gets a notification
5. **Answer/Reject** - Accept or decline the call
6. **WebRTC Connection** - Peer-to-peer connection established
7. **Voice Transmission** - Real-time audio streaming
8. **Call Controls** - Mute/unmute and end call options
9. **End Call** - Either user can end the call

### Signaling Process

```
User A                  Server                  User B
  |                       |                       |
  |----Register---------->|                       |
  |                       |<-------Register-------|
  |                       |                       |
  |----Call Request------>|                       |
  |                       |----Incoming Call----->|
  |                       |                       |
  |                       |<-----Answer Call------|
  |<---Call Answered------|                       |
  |                       |                       |
  |----WebRTC Offer------>|                       |
  |                       |----WebRTC Offer------>|
  |                       |                       |
  |                       |<----WebRTC Answer-----|
  |<---WebRTC Answer------|                       |
  |                       |                       |
  |----ICE Candidate----->|----ICE Candidate----->|
  |<---ICE Candidate------|<---ICE Candidate------|
  |                       |                       |
  |<=========== Direct P2P Audio Stream =========>|
```

## 📁 Project Structure

```
SCAMCALL/
│
├── app.py                 # Flask server with SocketIO signaling
├── requirements.txt       # Python dependencies
├── package.json          # Project metadata
├── .gitignore            # Git ignore rules
│
├── templates/
│   └── index.html        # Main HTML interface
│
└── static/
    ├── script.js         # WebRTC client logic
    └── styles.css        # Modern CSS styling
```

## 🔧 Configuration

### Change Server Port

Edit `app.py` (last line):
```python
socketio.run(app, host='0.0.0.0', port=5000, debug=True)
```

### Add TURN Server (for NAT traversal)

Edit `script.js` - add to `rtcConfiguration`:
```javascript
const rtcConfiguration = {
    iceServers: [
        {
            urls: 'stun:stun.l.google.com:19302'
        },
        {
            urls: 'turn:your-turn-server.com:3478',
            username: 'your-username',
            credential: 'your-password'
        }
    ]
};
```

## 🐛 Troubleshooting

### Microphone not working
- Check browser permissions: Allow microphone access
- Try a different browser
- Check if another app is using the microphone

### Cannot connect to server
- Make sure the Flask server is running
- Check if port 5000 is available
- Try `http://127.0.0.1:5000` instead of `localhost`

### Call not connecting
- Check browser console for errors (F12)
- Ensure both users are on the same network (for testing)
- Try disabling browser extensions
- Check firewall settings

### Audio quality issues
- Check internet connection
- Close other bandwidth-intensive applications
- Try using a TURN server for better reliability

## 🌐 Deploying to Production

For production deployment, consider:

1. **Use HTTPS** - WebRTC requires secure contexts
2. **Add TURN server** - For better NAT traversal
3. **Use production WSGI server** - Replace Flask dev server
4. **Add authentication** - User login system
5. **Database** - Store user data and call logs
6. **Scaling** - Use Redis for Socket.IO scaling

Example production start:
```bash
gunicorn --worker-class eventlet -w 1 --bind 0.0.0.0:5000 app:app
```

## 📚 How WebRTC Works

### Key Components:

1. **getUserMedia()** - Access microphone/camera
2. **RTCPeerConnection** - Manage peer-to-peer connection
3. **Signaling Server** - Exchange connection info (not for media)
4. **STUN/TURN** - NAT traversal and relay

### Connection Process:

1. **Get Media** - Access local microphone
2. **Create Offer** - Caller creates SDP offer
3. **Signal Offer** - Send offer via WebSocket
4. **Create Answer** - Callee creates SDP answer
5. **Signal Answer** - Send answer via WebSocket
6. **ICE Candidates** - Exchange network info
7. **P2P Connection** - Direct audio stream established

## 🤝 Contributing

Feel free to enhance this project:
- Add video calling support
- Implement group calls
- Add chat functionality
- Improve UI/UX
- Add call history

## 📄 License

MIT License - Feel free to use this project for learning and development!

## 🎓 Learning Resources

- [WebRTC Official Site](https://webrtc.org/)
- [MDN WebRTC API](https://developer.mozilla.org/en-US/docs/Web/API/WebRTC_API)
- [Socket.IO Documentation](https://socket.io/docs/)
- [Flask-SocketIO Docs](https://flask-socketio.readthedocs.io/)

## 💡 Next Steps

- Add video calling feature
- Implement screen sharing
- Add call recording
- Create mobile app version
- Add encryption for security
- Implement call quality metrics

---

**Built with ❤️ using WebRTC, Flask, and JavaScript**

🎤 **Enjoy your voice calling app!**
