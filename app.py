# Patch for async operations - MUST BE FIRST
import eventlet
eventlet.monkey_patch()

from flask import Flask, render_template, request
from flask_socketio import SocketIO, emit, join_room, leave_room
import google.generativeai as genai
import os
import base64
import tempfile
from datetime import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='eventlet', max_http_buffer_size=10*1024*1024)

# Configure Gemini API
GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY', '')  # Set via environment variable
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
    print(f'✅ Gemini API configured successfully')
else:
    print(f'⚠️  Warning: GEMINI_API_KEY not set. Scam detection will be disabled.')

# Store connected users and call sessions
users = {}
rooms = {}
call_sessions = {}  # Track active calls and their audio buffers

@app.route('/')
def index():
    return render_template('index.html')

@socketio.on('connect')
def handle_connect():
    print(f'Client connected: {request.sid}')
    emit('connected', {'userId': request.sid})

@socketio.on('disconnect')
def handle_disconnect():
    print(f'Client disconnected: {request.sid}')
    # Remove user from users dict
    if request.sid in users:
        del users[request.sid]
    
    # Notify others that user left
    emit('user_disconnected', {'userId': request.sid}, broadcast=True)

@socketio.on('register')
def handle_register(data):
    """Register a user with their username"""
    username = data.get('username')
    users[request.sid] = {
        'username': username,
        'sid': request.sid
    }
    print(f'User registered: {username} ({request.sid})')
    
    # Send updated user list to all clients
    user_list = [{'userId': sid, 'username': info['username']} 
                 for sid, info in users.items()]
    emit('user_list', {'users': user_list}, broadcast=True)

@socketio.on('call_user')
def handle_call_user(data):
    """Forward call request to target user"""
    target_user_id = data.get('targetUserId')
    caller_username = users.get(request.sid, {}).get('username', 'Unknown')
    
    print(f'Call from {request.sid} to {target_user_id}')
    
    emit('incoming_call', {
        'callerId': request.sid,
        'callerUsername': caller_username
    }, room=target_user_id)

@socketio.on('answer_call')
def handle_answer_call(data):
    """Forward answer to caller"""
    caller_id = data.get('callerId')
    print(f'Call answered by {request.sid} for caller {caller_id}')
    
    emit('call_answered', {
        'answererId': request.sid
    }, room=caller_id)

@socketio.on('reject_call')
def handle_reject_call(data):
    """Forward rejection to caller"""
    caller_id = data.get('callerId')
    print(f'Call rejected by {request.sid}')
    
    emit('call_rejected', {}, room=caller_id)

@socketio.on('webrtc_offer')
def handle_webrtc_offer(data):
    """Forward WebRTC offer to target user"""
    target_user_id = data.get('targetUserId')
    offer = data.get('offer')
    
    print(f'Forwarding offer from {request.sid} to {target_user_id}')
    
    emit('webrtc_offer', {
        'offer': offer,
        'callerId': request.sid
    }, room=target_user_id)

@socketio.on('webrtc_answer')
def handle_webrtc_answer(data):
    """Forward WebRTC answer to caller"""
    caller_id = data.get('callerId')
    answer = data.get('answer')
    
    print(f'Forwarding answer from {request.sid} to {caller_id}')
    
    emit('webrtc_answer', {
        'answer': answer
    }, room=caller_id)

@socketio.on('ice_candidate')
def handle_ice_candidate(data):
    """Forward ICE candidate to peer"""
    target_user_id = data.get('targetUserId')
    candidate = data.get('candidate')
    
    print(f'Forwarding ICE candidate from {request.sid} to {target_user_id}')
    
    emit('ice_candidate', {
        'candidate': candidate,
        'senderId': request.sid
    }, room=target_user_id)

@socketio.on('end_call')
def handle_end_call(data):
    """Notify peer that call ended"""
    target_user_id = data.get('targetUserId')
    
    print(f'Call ended by {request.sid}')
    
    # Clean up call session
    call_key = f"{request.sid}_{target_user_id}"
    if call_key in call_sessions:
        del call_sessions[call_key]
    
    emit('call_ended', {}, room=target_user_id)

@socketio.on('audio_chunk')
def handle_audio_chunk(data):
    """Receive audio chunk and analyze for scam detection"""
    print(f'📥 Audio chunk event received from {request.sid}')
    
    if not GEMINI_API_KEY:
        print(f'⚠️ GEMINI_API_KEY not set, skipping analysis')
        emit('scam_analysis', {
            'riskScore': 0,
            'status': 'DISABLED',
            'indicators': 'API key not configured',
            'timestamp': datetime.now().isoformat()
        })
        return
    
    try:
        target_user_id = data.get('targetUserId')
        audio_data = data.get('audioData')  # Base64 encoded audio
        speaker = data.get('speaker', 'unknown')  # 'caller' or 'receiver'
        
        print(f'📋 Data received - Target: {target_user_id}, Speaker: {speaker}, Audio size: {len(audio_data) if audio_data else 0} bytes')
        
        if not audio_data or not target_user_id:
            print(f'⚠️ Missing data - audio_data: {bool(audio_data)}, target_user_id: {bool(target_user_id)}')
            return
        
        # Create unique call session ID
        call_key = f"{request.sid}_{target_user_id}"
        
        # Initialize call session if not exists
        if call_key not in call_sessions:
            call_sessions[call_key] = {
                'audio_chunks': [],
                'analysis_count': 0,
                'last_risk_score': 0,
                'scam_detected': False
            }
            print(f'🆕 Created new call session: {call_key}')
        
        # Store audio chunk
        call_sessions[call_key]['audio_chunks'].append({
            'speaker': speaker,
            'data': audio_data,
            'timestamp': datetime.now().isoformat()
        })
        
        print(f'📼 Stored audio chunk from {speaker} (Base64 size: {len(audio_data)} chars)')
        print(f'📊 Total chunks in session: {len(call_sessions[call_key]["audio_chunks"])}')
        
        # Analyze every 3 chunks (15 seconds) to stay within API quota
        # Free tier: 15 requests/min, so we analyze every 15 sec instead of 5 sec
        if len(call_sessions[call_key]['audio_chunks']) % 3 == 0:
            analyze_audio_for_scam(call_key, request.sid, target_user_id)
            
    except Exception as e:
        print(f'❌ Error handling audio chunk: {str(e)}')
        import traceback
        traceback.print_exc()

def analyze_audio_for_scam(call_key, user_id, target_user_id):
    """Analyze accumulated audio chunks for scam indicators using Gemini"""
    try:
        session = call_sessions[call_key]
        
        # Skip if already detected scam
        if session['scam_detected']:
            return
        
        print(f'🔍 Analyzing audio for scam indicators...')
        
        # Get the latest 3 audio chunks (15 seconds) for better context
        chunks = session['audio_chunks'][-3:]  # Last 15 seconds
        
        # Decode base64 audio data
        audio_bytes_list = []
        for chunk in chunks:
            try:
                audio_bytes = base64.b64decode(chunk['data'])
                audio_bytes_list.append(audio_bytes)
            except Exception as e:
                print(f'Error decoding audio: {e}')
                continue
        
        if not audio_bytes_list:
            return
        
        # Combine audio chunks
        combined_audio = b''.join(audio_bytes_list)
        
        # Save to temporary file as WAV (supported by Gemini)
        import wave
        import io
        
        try:
            # Create WAV file from WebM audio
            # Note: WebM is already compressed, so we'll save it directly and let Gemini handle it
            with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as temp_audio:
                temp_audio.write(combined_audio)
                temp_audio_path = temp_audio.name
            
            print(f'💾 Saved audio file: {temp_audio_path} ({len(combined_audio)} bytes)')
            
            # Use Gemini 2.0 Flash with audio analysis (no file upload needed)
            model = genai.GenerativeModel('gemini-2.5-flash-lite')
            
            # Create scam detection prompt
            prompt = """You are an EXPERT scam call detection AI with advanced contextual analysis capabilities. Your mission is to identify ACTUAL scam attempts while minimizing false positives on normal conversations.

═══════════════════════════════════════════════════════════════════════
🎯 CORE PRINCIPLE: Only flag as SCAM when MULTIPLE red flags create a PATTERN
═══════════════════════════════════════════════════════════════════════

⚠️ CRITICAL UNDERSTANDING:
- A single keyword like "OTP", "bank", or "urgent" does NOT mean scam
- Context and intent matter MORE than individual words
- Legitimate businesses DO mention OTPs, accounts, and verification
- Look for COMBINATION of suspicious elements, not isolated mentions

🚨 ACTUAL SCAM PATTERNS (Need 3+ indicators for SCAM ALERT):

1. **Unsolicited + Authority Impersonation + Urgency**
   ❌ SCAM: "This is IRS, your SSN is suspended, pay $5000 NOW via gift cards or be arrested in 1 hour"
   ✅ SAFE: "Hi, this is John from your bank's fraud team. We noticed unusual activity. Please verify by calling the number on your card."

2. **OTP Harvesting Attack** (asking for codes THEY didn't send)
   ❌ SCAM: "To unlock your account, tell me the 6-digit code you just received on your phone"
   ✅ SAFE: "I'm sending you a verification code to your number ending in 1234. Enter it in the app when you receive it."
   ✅ SAFE: "Hey mom, I'm trying to reset my password. Can you read me that code I sent to your email?"

3. **Payment Method Red Flags**
   ❌ SCAM: "Pay via gift cards, Bitcoin, wire transfer, or cash app ONLY. Don't use credit card."
   ✅ SAFE: "You can pay with credit card, debit, or bank transfer through our secure portal."

4. **Isolation Tactics**
   ❌ SCAM: "Don't hang up, don't tell anyone, don't verify with official channels, stay on the line"
   ✅ SAFE: "Feel free to hang up and call us back at our official number if you'd like to verify."

5. **Information Reversal** (asking for info they SHOULD have)
   ❌ SCAM: "What's your full card number, CVV, and PIN to verify your identity?"
   ✅ SAFE: "For security, can you confirm the last 4 digits of the card on file?"

6. **Remote Access Requests**
   ❌ SCAM: "Download TeamViewer/AnyDesk so I can fix your computer virus right now"
   ✅ SAFE: "Schedule a support session through our official app if you need technical help"

═══════════════════════════════════════════════════════════════════════
✅ NORMAL CONVERSATIONS THAT SHOULD BE MARKED SAFE:
═══════════════════════════════════════════════════════════════════════

• Friend/family discussing banking: "Can you help me with my bank app?"
• Customer service callbacks: "You called us about your account issue..."
• Legitimate 2FA: "We're sending you an OTP to verify your login"
• Sales calls accepting rejection: "No problem, have a great day!"
• Appointment confirmations: "Confirming your appointment for tomorrow"
• Delivery notifications: "Your package arrives today between 2-4 PM"
• Casual money talk: "Want to split dinner? I'll Venmo you"
• Tech support YOU initiated: "Thanks for contacting Apple Support..."

═══════════════════════════════════════════════════════════════════════
🧠 ANALYSIS FRAMEWORK:
═══════════════════════════════════════════════════════════════════════

Ask yourself:
1. WHO initiated contact? (Unsolicited = suspicious, but NOT automatic scam)
2. What's the CONTEXT? (Emergency + money + urgency = red flag combo)
3. Are they asking for info THEY should have? (Bank asking for full card # = scam)
4. Is there ARTIFICIAL urgency? (Act in 1 hour or else = pressure tactic)
5. How many red flags TOGETHER? (1-2 = maybe suspicious, 3+ = likely scam)

═══════════════════════════════════════════════════════════════════════
📊 RISK SCORING GUIDELINES:
═══════════════════════════════════════════════════════════════════════

**0-30 (SAFE):** Normal conversation, maybe 1 minor flag but clear context shows it's legitimate
**40-60 (SUSPICIOUS):** 2 red flags present, worth monitoring but not definitive scam
**70-100 (SCAM ALERT):** 3+ red flags creating clear scam pattern, immediate threat

═══════════════════════════════════════════════════════════════════════

**RESPONSE FORMAT (use EXACTLY this):**
Risk Score: [0-100]
Status: [SAFE/SUSPICIOUS/SCAM ALERT]
Key Indicators: [List specific findings OR "Normal conversation"]

**REMEMBER:** It's better to miss a subtle scam than flag every mention of "bank" or "OTP" as dangerous. Be SMART, not TRIGGER-HAPPY."""

            # Read audio file and send directly to Gemini
            with open(temp_audio_path, 'rb') as audio_file:
                audio_data_bytes = audio_file.read()
            
            # Create audio part for Gemini
            audio_part = {
                'mime_type': 'audio/mpeg',
                'data': audio_data_bytes
            }
            
            print(f'🤖 Sending to Gemini 2.0 Flash for analysis...')
            response = model.generate_content([prompt, audio_part])
            
            analysis_text = response.text
            print(f'📊 Analysis: {analysis_text}')
            
            # Parse risk score
            risk_score = 0
            status = 'SAFE'
            key_indicators = 'None detected'
            
            for line in analysis_text.split('\n'):
                if 'Risk Score:' in line:
                    try:
                        risk_score = int(''.join(filter(str.isdigit, line)))
                    except:
                        pass
                elif 'Status:' in line:
                    status = line.split('Status:')[-1].strip()
                elif 'Key Indicators:' in line:
                    key_indicators = line.split('Key Indicators:')[-1].strip()
            
            session['last_risk_score'] = risk_score
            session['analysis_count'] += 1
            
            # Send analysis to both users
            analysis_data = {
                'riskScore': risk_score,
                'status': status,
                'indicators': key_indicators,
                'timestamp': datetime.now().isoformat()
            }
            
            socketio.emit('scam_analysis', analysis_data, room=user_id)
            socketio.emit('scam_analysis', analysis_data, room=target_user_id)
            
            # If scam detected (risk score >= 70)
            if risk_score >= 70:
                session['scam_detected'] = True
                alert_data = {
                    'riskScore': risk_score,
                    'message': f'⚠️ POTENTIAL SCAM DETECTED! Risk Score: {risk_score}/100',
                    'indicators': key_indicators
                }
                socketio.emit('scam_alert', alert_data, room=user_id)
                socketio.emit('scam_alert', alert_data, room=target_user_id)
                print(f'🚨 SCAM ALERT! Risk Score: {risk_score}')
            
            # Clean up
            os.unlink(temp_audio_path)
            
            # Clear analyzed chunks
            session['audio_chunks'] = []
            
        except Exception as e:
            print(f'❌ Error in Gemini analysis: {str(e)}')
            import traceback
            traceback.print_exc()
            if os.path.exists(temp_audio_path):
                os.unlink(temp_audio_path)
            
    except Exception as e:
        print(f'❌ Error analyzing audio: {str(e)}')
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    print('🚀 WebRTC Voice Call Server Starting...')
    print('📡 Server running on https://localhost:5000')
    print('🌐 Network access: https://10.198.120.250:5000')
    print(' Open multiple browser windows to test!')
    print('⚠️  Accept the security warning in your browser (self-signed certificate)')
    socketio.run(app, host='0.0.0.0', port=5000, debug=False, 
                 certfile='cert.pem', keyfile='key.pem')
