# 🚀 QUICK START - Scam Detection Feature

## 📝 In 3 Simple Steps:

### Step 1: Install New Dependency
```powershell
pip install google-generativeai
```

### Step 2: Get & Set API Key
```powershell
# Get free API key from: https://makersuite.google.com/app/apikey

# Then set it:
.\setup_api_key.ps1

# OR manually:
$env:GEMINI_API_KEY="your_api_key_here"
```

### Step 3: Run the App
```powershell
python app.py
```

Look for: `✅ Gemini API configured successfully`

---

## 🧪 Quick Test

1. Open two browser tabs: `https://localhost:5000`
2. Join as "Alice" and "Bob"
3. Make a call
4. Say: **"I'm from the IRS, pay now or you'll be arrested"**
5. Watch for 🚨 **SCAM ALERT** in 15-20 seconds!

---

## 📊 What You'll See

During calls:
- **Risk Score**: 0-100 (color-coded)
- **Status**: SAFE / SUSPICIOUS / SCAM ALERT
- **Real-time monitoring badge**

When scam detected (risk ≥ 70):
- 🚨 Full-screen red alert
- Alert sound plays
- List of red flags
- "End Call Now" button

---

## ⚙️ How It Works

1. **Records audio** every 5 seconds
2. **Sends to Gemini AI** every 15 seconds (3 chunks)
3. **Analyzes for scam patterns**
4. **Updates risk score** in real-time
5. **Alerts both users** if scam detected

---

## 🔍 What Gets Detected

✅ Urgency & threats
✅ Impersonation (IRS, banks, tech support)
✅ OTP/password requests
✅ Gift card payments
✅ Financial scams
✅ Suspicious behavior

---

## 🐛 Troubleshooting

**API key not working?**
```powershell
# Check if set:
echo $env:GEMINI_API_KEY

# Set again:
$env:GEMINI_API_KEY="your_key"
python app.py
```

**Not recording?**
- Use Chrome or Edge
- Allow microphone permissions
- Check browser console (F12)

**No alerts appearing?**
- Test with obvious scam phrases
- Wait 15-20 seconds for analysis
- Check server terminal for logs

---

## 📚 More Info

- **Full Setup Guide**: `SETUP_SCAM_DETECTION.md`
- **Implementation Details**: `IMPLEMENTATION_SUMMARY.md`
- **General Usage**: `README.md`

---

**That's it! You're protected! 🛡️**
