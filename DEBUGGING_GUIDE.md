# 🔍 Debugging Guide - Scam Detection Not Working

## Quick Checklist

### 1. Check API Key
```powershell
# Check if API key is set
echo $env:GEMINI_API_KEY

# If not set, set it:
$env:GEMINI_API_KEY="your_api_key_here"
```

### 2. Restart Server
```powershell
# Stop the current server (Ctrl+C)
# Then restart:
python app.py
```

**Look for this message:**
```
✅ Gemini API configured successfully
```

**If you see this instead:**
```
⚠️  Warning: GEMINI_API_KEY not set. Scam detection will be disabled.
```
→ Go back to step 1!

---

## Browser Console Debugging

### Open Browser Console
1. Press **F12** in your browser
2. Click on the **Console** tab
3. Make a call and watch for messages

### What You Should See:

#### When Call Starts:
```
✅ Using mimeType: audio/webm
✅ MediaRecorder created successfully
🎙️ Audio recording started for real-time scam detection
🎙️ MediaRecorder state: recording
```

#### Every 5 Seconds:
```
📼 Audio data chunk received: 45678 bytes
⏹️ Stopping recorder to process chunk...
📊 MediaRecorder stopped, chunks collected: 1
📦 Created audio blob: 45678 bytes
📤 Sending audio chunk to server...
✅ Audio chunk sent for analysis
▶️ Recorder restarted
```

### Common Errors and Solutions:

#### ❌ "No local stream available for recording"
**Problem:** Microphone not initialized
**Solution:** 
- Make sure you clicked "Allow" for microphone access
- Refresh the page and try again

#### ❌ "MediaRecorder is not defined"
**Problem:** Browser doesn't support MediaRecorder
**Solution:** 
- Use Chrome, Edge, or Firefox (latest version)
- Update your browser

#### ❌ "NotSupportedError: The operation is not supported"
**Problem:** MIME type not supported
**Solution:** 
- The updated code now has fallbacks, refresh the page
- Try a different browser

#### ⚠️ "No targetUserId, skipping audio send"
**Problem:** Call not properly established
**Solution:**
- Make sure both users are connected
- Try ending and restarting the call

---

## Server Console Debugging

### What You Should See:

#### When Audio Arrives:
```
📥 Audio chunk event received from wYIsvDDhKKe3JVvDAAAD
📋 Data received - Target: pwgNtLr-GY8I-tcRAAAF, Speaker: user_wYIsvDDh, Audio size: 61234 bytes
📼 Stored audio chunk from user_wYIsvDDh (Base64 size: 61234 chars)
📊 Total chunks in session: 1
🔍 Analyzing audio for scam indicators...
```

### If You See:
```
⚠️ GEMINI_API_KEY not set, skipping analysis
```
→ **Set your API key!** See step 1 above.

### If You See Nothing:
→ **Audio is not reaching the server!** Check browser console.

---

## Step-by-Step Test

### 1. Open Two Browser Tabs
- Tab 1: https://localhost:5000 (as "Alice")
- Tab 2: https://localhost:5000 (as "Bob")

### 2. Open Browser Console in BOTH Tabs (F12)

### 3. Make a Call
- Alice calls Bob
- Bob answers

### 4. Check Console Logs

**Tab 1 (Alice) should show:**
```
✅ MediaRecorder created successfully
🎙️ Audio recording started
```

**Tab 2 (Bob) should show:**
```
✅ MediaRecorder created successfully
🎙️ Audio recording started
```

### 5. Wait 5 Seconds

**BOTH tabs should show:**
```
📼 Audio data chunk received: XXXXX bytes
📤 Sending audio chunk to server...
✅ Audio chunk sent for analysis
```

### 6. Check Server Terminal

**Should show:**
```
📥 Audio chunk event received from [user_id]
📼 Stored audio chunk from user_XXXXX
🔍 Analyzing audio for scam indicators...
```

---

## If Still Not Working:

### Test 1: Check MediaRecorder Support
Open browser console and run:
```javascript
console.log('MediaRecorder:', typeof MediaRecorder);
console.log('Supported types:', [
    'audio/webm',
    'audio/webm;codecs=opus',
    'audio/ogg;codecs=opus'
].filter(type => MediaRecorder.isTypeSupported(type)));
```

### Test 2: Check Microphone Access
```javascript
navigator.mediaDevices.getUserMedia({ audio: true })
    .then(stream => {
        console.log('✅ Microphone access OK');
        stream.getTracks().forEach(t => t.stop());
    })
    .catch(err => console.error('❌ Microphone error:', err));
```

### Test 3: Manual Audio Chunk Test
In browser console during a call:
```javascript
socket.emit('audio_chunk', {
    targetUserId: targetUserId,
    audioData: 'dGVzdA==',  // "test" in base64
    speaker: 'test_user'
});
```

Check server terminal for:
```
📥 Audio chunk event received from [user_id]
```

---

## Common Issues:

### Issue: SSL Certificate Warnings
The errors you showed include SSL warnings. This is normal for self-signed certificates.

**Solution:** Click "Advanced" → "Proceed to localhost" in your browser.

### Issue: Browser Blocks Microphone
**Solution:**
1. Click the 🔒 or ⓘ icon in the address bar
2. Set Microphone to "Allow"
3. Refresh the page

### Issue: HTTPS Required
MediaRecorder requires HTTPS or localhost.

**Solution:** Already solved - your app uses HTTPS with self-signed cert.

---

## Quick Fix Commands:

```powershell
# 1. Set API key
$env:GEMINI_API_KEY="your_key_here"

# 2. Verify it's set
echo $env:GEMINI_API_KEY

# 3. Restart server
python app.py
```

---

## Expected Behavior:

✅ Server starts with "✅ Gemini API configured successfully"
✅ Browser console shows recording started
✅ Every 5 seconds: audio chunk sent
✅ Server receives and processes chunks
✅ Risk score updates in UI
✅ Alert appears if scam detected (risk ≥ 70)

---

## Need More Help?

1. **Copy FULL browser console output** (all red errors)
2. **Copy server terminal output** (last 50 lines)
3. **Check which browser and version** (Chrome 120+, Edge 120+, Firefox 100+)

The new debug logs will show exactly where the problem is!
