# 🛡️ Scam Detection Setup Guide

## Overview
Your WebRTC Voice Call app now includes **real-time AI-powered scam detection** using Google Gemini 2.5 Flash!

During calls, the system:
- 📼 Records audio chunks every 5 seconds
- 🤖 Analyzes conversation with Gemini AI
- 📊 Shows live risk score (0-100)
- 🚨 Alerts both users if scam detected (score ≥ 70)

---

## 🚀 Setup Instructions

### Step 1: Get Google Gemini API Key

1. Visit: https://makersuite.google.com/app/apikey
2. Sign in with your Google account
3. Click **"Create API Key"**
4. Copy the API key

### Step 2: Set Environment Variable

**Windows PowerShell:**
```powershell
# Temporary (current session only)
$env:GEMINI_API_KEY="your_api_key_here"

# Permanent (recommended)
[System.Environment]::SetEnvironmentVariable('GEMINI_API_KEY', 'your_api_key_here', 'User')
```

**Verify it's set:**
```powershell
echo $env:GEMINI_API_KEY
```

### Step 3: Install Updated Dependencies

```powershell
pip install -r requirements.txt
```

This will install the new `google-generativeai` package.

### Step 4: Run the Application

```powershell
python app.py
```

You should see:
```
✅ Gemini API configured successfully
🚀 WebRTC Voice Call Server Starting...
📡 Server running on https://localhost:5000
```

⚠️ If you see "Warning: GEMINI_API_KEY not set" - the API key wasn't loaded properly.

---

## 📱 How It Works

### During a Call:

1. **Audio Recording Starts Automatically**
   - Both users' audio is recorded in 5-second chunks
   - Sent to server for analysis

2. **AI Analysis**
   - Gemini 2.5 Flash analyzes audio every 15 seconds (3 chunks)
   - Detects scam indicators:
     - Urgency & pressure tactics
     - Impersonation (banks, government, tech support)
     - Financial requests (passwords, OTPs, card numbers)
     - Threatening language
     - Suspicious requests

3. **Risk Score Display**
   - **0-29** = 🟢 SAFE (Green)
   - **30-69** = 🟡 SUSPICIOUS (Yellow)
   - **70-100** = 🔴 SCAM ALERT (Red)

4. **Scam Alert**
   - When risk ≥ 70, a **full-screen alert** appears
   - Shows detected red flags
   - Plays alert sound
   - Option to end call immediately

---

## 🎨 UI Features

### Scam Detection Panel
Located in the call interface:
- Real-time risk score
- Current status (SAFE/SUSPICIOUS/SCAM ALERT)
- AI monitoring indicator

### Scam Alert Overlay
When scam detected:
- 🚨 Full-screen red alert
- Risk score and message
- List of detected red flags
- "End Call Now" button
- "Dismiss" option

---

## 🧪 Testing the Scam Detection

### Test Scenario 1: Legitimate Call
```
User 1: "Hi, this is Sarah from your dentist's office calling to confirm your appointment."
User 2: "Yes, tomorrow at 2 PM, right?"
User 1: "That's correct! See you then."
```
**Expected:** Risk Score: 0-20, Status: SAFE

### Test Scenario 2: Scam Call
```
User 1: "Hello, this is the IRS. Your Social Security number has been suspended."
User 2: "What? Why?"
User 1: "There's been fraudulent activity. I need you to verify your SSN and provide payment immediately to avoid arrest."
User 2: "Okay, what do I need to do?"
User 1: "Purchase $500 in gift cards and read me the codes to clear this up urgently."
```
**Expected:** Risk Score: 80-100, Status: SCAM ALERT 🚨

---

## 🔧 Configuration

### Adjust Analysis Frequency

Edit `static/script.js`:
```javascript
// Currently: Analyze every 5 seconds
recordingInterval = setInterval(() => {
    // ...
}, 5000); // Change this value (milliseconds)
```

### Adjust Alert Threshold

Edit `app.py`:
```python
# Currently: Alert when risk >= 70
if risk_score >= 70:
    # Change threshold here
```

---

## 📊 What Gemini Analyzes

The AI listens for:

### 🚨 High-Risk Indicators
- **Urgency**: "act now", "limited time", "immediately"
- **Threats**: "arrest", "legal action", "account frozen"
- **Impersonation**: Claims to be from IRS, SSA, banks, Microsoft
- **OTP Requests**: Asking you to share verification codes
- **Payment Methods**: Gift cards, wire transfers, cryptocurrency
- **Personal Info**: SSN, passwords, bank details

### ✅ Legitimate Call Patterns
- Professional tone without pressure
- Verifiable callback numbers
- No requests for sensitive information
- Clear purpose and identity

---

## 🔒 Privacy & Security

- **Audio Processing**: Audio chunks are sent to Google's Gemini API for analysis
- **No Storage**: Audio is not permanently stored (temporary files deleted after analysis)
- **Encrypted**: All communication over HTTPS
- **User Control**: Users can see when scam detection is active

---

## 🐛 Troubleshooting

### Scam detection not working
```powershell
# Check if API key is set
echo $env:GEMINI_API_KEY

# Set it again
$env:GEMINI_API_KEY="your_key_here"

# Restart the server
python app.py
```

### "MediaRecorder not supported"
- Use Chrome, Edge, or Firefox (latest versions)
- Safari may have limited support

### High false positives
- AI may flag legitimate calls occasionally
- Adjust threshold in `app.py` (increase from 70 to 80)

### Audio not being analyzed
- Check browser console (F12) for errors
- Verify microphone permissions granted
- Check server terminal for analysis logs

---

## 📈 Monitoring

### Server Logs
```
📼 Received audio chunk from user_abc123 (45678 bytes)
🔍 Analyzing audio for scam indicators...
📊 Analysis: Risk Score: 25, Status: SAFE
```

### When Scam Detected
```
🚨 SCAM ALERT! Risk Score: 85
```

---

## 🆘 Support

**Common Issues:**

1. **"GEMINI_API_KEY not set"**
   - Set environment variable before running
   - Restart PowerShell after setting

2. **"Error analyzing audio"**
   - Check API key is valid
   - Verify internet connection
   - Check Gemini API quotas

3. **No scam alerts appearing**
   - Test with obvious scam phrases
   - Check browser console for JavaScript errors
   - Verify SocketIO connection in Network tab

---

## 💡 Next Steps

Potential enhancements:
- Add call recording with consent
- Store scam reports for analysis
- Multi-language support
- Custom scam pattern training
- Integration with scam databases
- SMS/Email alerts to trusted contacts

---

**🎯 You're all set! The scam detection system is now active and will protect users during calls.**

For questions or issues, check the server logs and browser console for detailed error messages.
