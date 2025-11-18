// WebRTC Voice Call - Client Side JavaScript

// Global variables
let socket;
let localStream;
let peerConnection;
let currentUserId;
let currentUsername;
let targetUserId;
let isMuted = false;
let isInCall = false;
let mediaRecorder;
let recordedChunks = [];
let recordingInterval;

// WebRTC Configuration with Google's free STUN server
const rtcConfiguration = {
    iceServers: [
        {
            urls: 'stun:stun.l.google.com:19302'
        },
        {
            urls: 'stun:stun1.l.google.com:19302'
        }
    ]
};

// DOM Elements
const loginSection = document.getElementById('loginSection');
const mainSection = document.getElementById('mainSection');
const usernameInput = document.getElementById('usernameInput');
const loginBtn = document.getElementById('loginBtn');
const currentUsernameEl = document.getElementById('currentUsername');
const currentUserIdEl = document.getElementById('currentUserId');
const usersList = document.getElementById('usersList');
const callStatusText = document.getElementById('callStatusText');
const muteBtn = document.getElementById('muteBtn');
const endCallBtn = document.getElementById('endCallBtn');
const incomingCallNotification = document.getElementById('incomingCallNotification');
const callerNameEl = document.getElementById('callerName');
const answerBtn = document.getElementById('answerBtn');
const rejectBtn = document.getElementById('rejectBtn');
const remoteAudio = document.getElementById('remoteAudio');
const statusText = document.getElementById('statusText');

// Initialize Socket.IO connection
function initializeSocket() {
    socket = io();

    socket.on('connect', () => {
        console.log('Connected to server');
        statusText.textContent = 'Connected';
    });

    socket.on('connected', (data) => {
        currentUserId = data.userId;
        currentUserIdEl.textContent = currentUserId;
        console.log('Assigned user ID:', currentUserId);
    });

    socket.on('user_list', (data) => {
        updateUsersList(data.users);
    });

    socket.on('incoming_call', (data) => {
        handleIncomingCall(data);
    });

    socket.on('call_answered', (data) => {
        handleCallAnswered(data);
    });

    socket.on('call_rejected', () => {
        handleCallRejected();
    });

    socket.on('webrtc_offer', (data) => {
        handleWebRTCOffer(data);
    });

    socket.on('webrtc_answer', (data) => {
        handleWebRTCAnswer(data);
    });

    socket.on('ice_candidate', (data) => {
        handleICECandidate(data);
    });

    socket.on('call_ended', () => {
        endCall();
    });

    socket.on('user_disconnected', (data) => {
        if (targetUserId === data.userId && isInCall) {
            endCall();
            alert('The other user disconnected');
        }
    });

    socket.on('disconnect', () => {
        statusText.textContent = 'Disconnected';
        console.log('Disconnected from server');
    });

    socket.on('scam_analysis', (data) => {
        handleScamAnalysis(data);
    });

    socket.on('scam_alert', (data) => {
        handleScamAlert(data);
    });
}

// Login functionality
loginBtn.addEventListener('click', () => {
    const username = usernameInput.value.trim();
    if (username) {
        currentUsername = username;
        socket.emit('register', { username: username });
        currentUsernameEl.textContent = username;
        loginSection.classList.add('hidden');
        mainSection.classList.remove('hidden');
        
        // Request microphone permissions
        requestMicrophoneAccess();
    }
});

usernameInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') {
        loginBtn.click();
    }
});

// Request microphone access
async function requestMicrophoneAccess() {
    try {
        localStream = await navigator.mediaDevices.getUserMedia({ 
            audio: {
                echoCancellation: true,
                noiseSuppression: true,
                autoGainControl: true
            }, 
            video: false 
        });
        console.log('Microphone access granted');
        callStatusText.textContent = 'Microphone ready';
    } catch (error) {
        console.error('Error accessing microphone:', error);
        alert('Please allow microphone access to make calls!');
        callStatusText.textContent = 'Microphone access denied';
    }
}

// Update users list
function updateUsersList(users) {
    usersList.innerHTML = '';
    
    const otherUsers = users.filter(user => user.userId !== currentUserId);
    
    if (otherUsers.length === 0) {
        usersList.innerHTML = '<p class="empty-state">No other users online</p>';
        return;
    }

    otherUsers.forEach(user => {
        const userItem = document.createElement('div');
        userItem.className = 'user-item';
        userItem.innerHTML = `
            <div class="user-info-item">
                <span class="user-name">👤 ${user.username}</span>
                <span class="user-id-small">${user.userId.substring(0, 8)}...</span>
            </div>
            <button class="btn btn-primary btn-sm" onclick="initiateCall('${user.userId}', '${user.username}')">
                📞 Call
            </button>
        `;
        usersList.appendChild(userItem);
    });
}

// Initiate a call
async function initiateCall(userId, username) {
    if (isInCall) {
        alert('You are already in a call');
        return;
    }

    if (!localStream) {
        alert('Microphone not ready. Please allow microphone access.');
        await requestMicrophoneAccess();
        return;
    }

    targetUserId = userId;
    callStatusText.textContent = `Calling ${username}...`;
    
    socket.emit('call_user', { targetUserId: userId });
}

// Handle incoming call
function handleIncomingCall(data) {
    if (isInCall) {
        socket.emit('reject_call', { callerId: data.callerId });
        return;
    }

    targetUserId = data.callerId;
    callerNameEl.textContent = data.callerUsername;
    incomingCallNotification.classList.remove('hidden');
}

// Answer call
answerBtn.addEventListener('click', async () => {
    incomingCallNotification.classList.add('hidden');
    
    if (!localStream) {
        await requestMicrophoneAccess();
    }

    socket.emit('answer_call', { callerId: targetUserId });
    callStatusText.textContent = 'Connecting...';
});

// Reject call
rejectBtn.addEventListener('click', () => {
    incomingCallNotification.classList.add('hidden');
    socket.emit('reject_call', { callerId: targetUserId });
    targetUserId = null;
});

// Handle call answered
async function handleCallAnswered(data) {
    callStatusText.textContent = 'Call answered, connecting...';
    await createPeerConnection(true);
}

// Handle call rejected
function handleCallRejected() {
    callStatusText.textContent = 'Call rejected';
    targetUserId = null;
    setTimeout(() => {
        callStatusText.textContent = 'Not in call';
    }, 3000);
}

// Create WebRTC Peer Connection
async function createPeerConnection(isOfferer) {
    try {
        peerConnection = new RTCPeerConnection(rtcConfiguration);

        // Add local stream to peer connection
        localStream.getTracks().forEach(track => {
            peerConnection.addTrack(track, localStream);
        });

        // Handle incoming tracks (remote audio)
        peerConnection.ontrack = (event) => {
            console.log('Received remote track');
            remoteAudio.srcObject = event.streams[0];
        };

        // Handle ICE candidates
        peerConnection.onicecandidate = (event) => {
            if (event.candidate) {
                console.log('Sending ICE candidate');
                socket.emit('ice_candidate', {
                    targetUserId: targetUserId,
                    candidate: event.candidate
                });
            }
        };

        // Handle connection state changes
        peerConnection.onconnectionstatechange = () => {
            console.log('Connection state:', peerConnection.connectionState);
            
            if (peerConnection.connectionState === 'connected') {
                isInCall = true;
                callStatusText.textContent = '🟢 In call - Real-time scam detection active';
                muteBtn.classList.remove('hidden');
                endCallBtn.classList.remove('hidden');
                
                // Start recording for scam detection
                startAudioRecording();
            } else if (peerConnection.connectionState === 'disconnected' || 
                       peerConnection.connectionState === 'failed') {
                endCall();
            }
        };

        // If we're the offerer, create and send offer
        if (isOfferer) {
            const offer = await peerConnection.createOffer();
            await peerConnection.setLocalDescription(offer);
            
            console.log('Sending offer');
            socket.emit('webrtc_offer', {
                targetUserId: targetUserId,
                offer: offer
            });
        }

    } catch (error) {
        console.error('Error creating peer connection:', error);
        callStatusText.textContent = 'Error connecting';
    }
}

// Handle WebRTC offer
async function handleWebRTCOffer(data) {
    try {
        await createPeerConnection(false);
        
        await peerConnection.setRemoteDescription(new RTCSessionDescription(data.offer));
        
        const answer = await peerConnection.createAnswer();
        await peerConnection.setLocalDescription(answer);
        
        console.log('Sending answer');
        socket.emit('webrtc_answer', {
            callerId: data.callerId,
            answer: answer
        });
        
    } catch (error) {
        console.error('Error handling offer:', error);
    }
}

// Handle WebRTC answer
async function handleWebRTCAnswer(data) {
    try {
        await peerConnection.setRemoteDescription(new RTCSessionDescription(data.answer));
        console.log('Answer received and set');
    } catch (error) {
        console.error('Error handling answer:', error);
    }
}

// Handle ICE candidate
async function handleICECandidate(data) {
    try {
        if (peerConnection) {
            await peerConnection.addIceCandidate(new RTCIceCandidate(data.candidate));
            console.log('ICE candidate added');
        }
    } catch (error) {
        console.error('Error adding ICE candidate:', error);
    }
}

// Mute/Unmute functionality
muteBtn.addEventListener('click', () => {
    if (localStream) {
        const audioTrack = localStream.getAudioTracks()[0];
        if (audioTrack) {
            isMuted = !isMuted;
            audioTrack.enabled = !isMuted;
            
            const muteIcon = document.getElementById('muteIcon');
            if (isMuted) {
                muteBtn.textContent = '🔇 Unmute';
                muteBtn.classList.add('btn-warning');
                muteBtn.classList.remove('btn-secondary');
            } else {
                muteBtn.textContent = '🎤 Mute';
                muteBtn.classList.add('btn-secondary');
                muteBtn.classList.remove('btn-warning');
            }
        }
    }
});

// End call
endCallBtn.addEventListener('click', () => {
    socket.emit('end_call', { targetUserId: targetUserId });
    endCall();
});

// End call function
function endCall() {
    // Stop recording
    stopAudioRecording();
    
    if (peerConnection) {
        peerConnection.close();
        peerConnection = null;
    }

    remoteAudio.srcObject = null;
    targetUserId = null;
    isInCall = false;
    isMuted = false;

    callStatusText.textContent = 'Not in call';
    muteBtn.classList.add('hidden');
    endCallBtn.classList.add('hidden');
    incomingCallNotification.classList.add('hidden');

    muteBtn.textContent = '🎤 Mute';
    muteBtn.classList.add('btn-secondary');
    muteBtn.classList.remove('btn-warning');
    
    // Hide scam alert if visible
    const scamAlert = document.getElementById('scamAlert');
    if (scamAlert) {
        scamAlert.classList.add('hidden');
    }
}

// Start audio recording for scam detection
function startAudioRecording() {
    try {
        if (!localStream) {
            console.error('No local stream available for recording');
            return;
        }
        
        // Check MediaRecorder support and find supported mime type
        let mimeType = 'audio/webm';
        const possibleTypes = [
            'audio/webm',
            'audio/webm;codecs=opus',
            'audio/ogg;codecs=opus',
            'audio/mp4',
            ''  // Let browser choose
        ];
        
        for (const type of possibleTypes) {
            if (type === '' || MediaRecorder.isTypeSupported(type)) {
                mimeType = type;
                console.log('✅ Using mimeType:', mimeType || 'browser default');
                break;
            }
        }
        
        // Create MediaRecorder for local audio
        const options = mimeType ? { mimeType: mimeType } : {};
        mediaRecorder = new MediaRecorder(localStream, options);
        recordedChunks = [];
        
        console.log('✅ MediaRecorder created successfully');
        
        mediaRecorder.ondataavailable = (event) => {
            if (event.data.size > 0) {
                recordedChunks.push(event.data);
                console.log(`📼 Audio data chunk received: ${event.data.size} bytes`);
            }
        };
        
        mediaRecorder.onstop = () => {
            console.log(`📊 MediaRecorder stopped, chunks collected: ${recordedChunks.length}`);
            
            if (recordedChunks.length > 0) {
                // Create blob from chunks
                const audioBlob = new Blob(recordedChunks, { type: mimeType || 'audio/webm' });
                console.log(`📦 Created audio blob: ${audioBlob.size} bytes`);
                
                // Convert to base64 and send to server
                const reader = new FileReader();
                reader.readAsDataURL(audioBlob);
                reader.onloadend = () => {
                    const base64Audio = reader.result.split(',')[1];
                    
                    if (!targetUserId) {
                        console.warn('⚠️ No targetUserId, skipping audio send');
                        return;
                    }
                    
                    // Send to server for analysis
                    console.log('📤 Sending audio chunk to server...');
                    socket.emit('audio_chunk', {
                        targetUserId: targetUserId,
                        audioData: base64Audio,
                        speaker: 'user_' + currentUserId.substring(0, 8)
                    });
                    
                    console.log('✅ Audio chunk sent for analysis');
                };
                
                reader.onerror = (error) => {
                    console.error('❌ Error reading audio blob:', error);
                };
                
                recordedChunks = [];
            } else {
                console.warn('⚠️ No recorded chunks to send');
            }
        };
        
        mediaRecorder.onerror = (event) => {
            console.error('❌ MediaRecorder error:', event.error);
        };
        
        // Start recording
        mediaRecorder.start();
        console.log('🎙️ Audio recording started for real-time scam detection');
        console.log(`🎙️ MediaRecorder state: ${mediaRecorder.state}`);
        
        // Record in 5-second chunks, analyze immediately after each chunk
        recordingInterval = setInterval(() => {
            if (mediaRecorder && mediaRecorder.state === 'recording') {
                console.log('⏹️ Stopping recorder to process chunk...');
                mediaRecorder.stop();
                // Restart recording immediately
                setTimeout(() => {
                    if (isInCall && mediaRecorder) {
                        recordedChunks = [];
                        try {
                            mediaRecorder.start();
                            console.log('▶️ Recorder restarted');
                        } catch (error) {
                            console.error('❌ Error restarting recorder:', error);
                        }
                    }
                }, 100);
            } else {
                console.warn(`⚠️ MediaRecorder not recording. State: ${mediaRecorder?.state}`);
            }
        }, 5000); // Send chunk every 5 seconds
        
    } catch (error) {
        console.error('❌ Error starting audio recording:', error);
        alert('Error starting scam detection: ' + error.message);
    }
}

// Stop audio recording
function stopAudioRecording() {
    if (mediaRecorder && mediaRecorder.state !== 'inactive') {
        mediaRecorder.stop();
    }
    
    if (recordingInterval) {
        clearInterval(recordingInterval);
        recordingInterval = null;
    }
    
    recordedChunks = [];
    mediaRecorder = null;
    console.log('🛑 Audio recording stopped');
}

// Handle scam analysis updates
function handleScamAnalysis(data) {
    console.log('📊 Scam analysis received:', data);
    
    // Update risk score display
    const riskScoreEl = document.getElementById('riskScore');
    const riskStatusEl = document.getElementById('riskStatus');
    
    if (riskScoreEl && riskStatusEl) {
        riskScoreEl.textContent = data.riskScore;
        riskStatusEl.textContent = data.status;
        
        // Color code based on risk
        riskScoreEl.className = 'risk-score';
        if (data.riskScore < 30) {
            riskScoreEl.classList.add('risk-low');
        } else if (data.riskScore < 70) {
            riskScoreEl.classList.add('risk-medium');
        } else {
            riskScoreEl.classList.add('risk-high');
        }
    }
}

// Handle scam alert
function handleScamAlert(data) {
    console.log('🚨 SCAM ALERT:', data);
    
    const scamAlert = document.getElementById('scamAlert');
    const alertMessage = document.getElementById('alertMessage');
    const alertIndicators = document.getElementById('alertIndicators');
    
    if (scamAlert && alertMessage) {
        alertMessage.textContent = data.message;
        if (alertIndicators && data.indicators) {
            alertIndicators.textContent = data.indicators;
        }
        scamAlert.classList.remove('hidden');
        
        // Play alert sound (optional)
        playAlertSound();
    }
}

// Play alert sound
function playAlertSound() {
    // Create audio context for alert beep
    try {
        const audioContext = new (window.AudioContext || window.webkitAudioContext)();
        const oscillator = audioContext.createOscillator();
        const gainNode = audioContext.createGain();
        
        oscillator.connect(gainNode);
        gainNode.connect(audioContext.destination);
        
        oscillator.frequency.value = 800;
        oscillator.type = 'sine';
        
        gainNode.gain.setValueAtTime(0.3, audioContext.currentTime);
        gainNode.gain.exponentialRampToValueAtTime(0.01, audioContext.currentTime + 0.5);
        
        oscillator.start(audioContext.currentTime);
        oscillator.stop(audioContext.currentTime + 0.5);
    } catch (error) {
        console.log('Could not play alert sound:', error);
    }
}

// Initialize when page loads
window.addEventListener('load', () => {
    initializeSocket();
});

// Cleanup on page unload
window.addEventListener('beforeunload', () => {
    if (localStream) {
        localStream.getTracks().forEach(track => track.stop());
    }
    if (peerConnection) {
        peerConnection.close();
    }
});
