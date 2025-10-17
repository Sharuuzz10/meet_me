// Utility Functions
class SignSpeakUtils {
    static generateRoomId() {
        return Math.random().toString(36).substring(2, 10).toUpperCase();
    }

    static formatTime(seconds) {
        const hrs = Math.floor(seconds / 3600);
        const mins = Math.floor((seconds % 3600) / 60);
        const secs = seconds % 60;
        
        if (hrs > 0) {
            return `${hrs}:${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
        }
        return `${mins}:${secs.toString().padStart(2, '0')}`;
    }

    static debounce(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                clearTimeout(timeout);
                func(...args);
            };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    }
}

// WebRTC Manager
class WebRTCManager {
    constructor(roomId, localVideoElement) {
        this.roomId = roomId;
        this.localVideoElement = localVideoElement;
        this.peerConnections = {};
        this.localStream = null;
        this.socket = null;
        
        this.configuration = {
            iceServers: [
                { urls: 'stun:stun.l.google.com:19302' }
            ]
        };
    }

    async initialize() {
        try {
            this.localStream = await navigator.mediaDevices.getUserMedia({
                video: true,
                audio: true
            });
            this.localVideoElement.srcObject = this.localStream;
            return true;
        } catch (error) {
            console.error('Error accessing media devices:', error);
            return false;
        }
    }

    createPeerConnection(userId) {
        const peerConnection = new RTCPeerConnection(this.configuration);
        
        // Add local stream to connection
        this.localStream.getTracks().forEach(track => {
            peerConnection.addTrack(track, this.localStream);
        });

        // Handle incoming stream
        peerConnection.ontrack = (event) => {
            const remoteStream = event.streams[0];
            this.onRemoteStream(userId, remoteStream);
        };

        // Handle ICE candidates
        peerConnection.onicecandidate = (event) => {
            if (event.candidate) {
                this.socket.send(JSON.stringify({
                    type: 'ice_candidate',
                    candidate: event.candidate,
                    target_user: userId
                }));
            }
        };

        this.peerConnections[userId] = peerConnection;
        return peerConnection;
    }

    async createOffer(userId) {
        const peerConnection = this.createPeerConnection(userId);
        const offer = await peerConnection.createOffer();
        await peerConnection.setLocalDescription(offer);
        
        this.socket.send(JSON.stringify({
            type: 'webrtc_offer',
            offer: offer,
            target_user: userId
        }));
    }

    async handleOffer(offer, userId) {
        const peerConnection = this.createPeerConnection(userId);
        await peerConnection.setRemoteDescription(offer);
        
        const answer = await peerConnection.createAnswer();
        await peerConnection.setLocalDescription(answer);
        
        this.socket.send(JSON.stringify({
            type: 'webrtc_answer',
            answer: answer,
            target_user: userId
        }));
    }

    async handleAnswer(answer, userId) {
        const peerConnection = this.peerConnections[userId];
        if (peerConnection) {
            await peerConnection.setRemoteDescription(answer);
        }
    }

    async handleIceCandidate(candidate, userId) {
        const peerConnection = this.peerConnections[userId];
        if (peerConnection) {
            await peerConnection.addIceCandidate(candidate);
        }
    }

    onRemoteStream(userId, stream) {
        // This should be implemented by the main application
        console.log('Remote stream received for user:', userId);
    }

    toggleVideo() {
        const videoTrack = this.localStream.getVideoTracks()[0];
        if (videoTrack) {
            videoTrack.enabled = !videoTrack.enabled;
            return videoTrack.enabled;
        }
        return false;
    }

    toggleAudio() {
        const audioTrack = this.localStream.getAudioTracks()[0];
        if (audioTrack) {
            audioTrack.enabled = !audioTrack.enabled;
            return audioTrack.enabled;
        }
        return false;
    }

    stop() {
        if (this.localStream) {
            this.localStream.getTracks().forEach(track => track.stop());
        }
        
        Object.values(this.peerConnections).forEach(pc => pc.close());
        this.peerConnections = {};
    }
}

// Chat Manager
class ChatManager {
    constructor(roomId, chatContainer) {
        this.roomId = roomId;
        this.chatContainer = chatContainer;
        this.socket = null;
    }

    initialize() {
        this.socket = new WebSocket(`ws://${window.location.host}/ws/chat/${this.roomId}/`);
        
        this.socket.onmessage = (event) => {
            const data = JSON.parse(event.data);
            this.displayMessage(data);
        };

        this.socket.onclose = (event) => {
            console.log('Chat WebSocket closed:', event);
        };
    }

    sendMessage(message, messageType = 'text') {
        if (this.socket && this.socket.readyState === WebSocket.OPEN) {
            this.socket.send(JSON.stringify({
                message: message,
                message_type: messageType
            }));
        }
    }

    displayMessage(data) {
        const messageElement = document.createElement('div');
        messageElement.className = `chat-message ${data.message_type} fade-in`;
        
        const timestamp = new Date().toLocaleTimeString();
        
        if (data.message_type === 'system') {
            messageElement.innerHTML = `
                <small class="text-muted">${timestamp}</small>
                <div>${data.message}</div>
            `;
        } else {
            messageElement.innerHTML = `
                <strong>${data.username}:</strong>
                <div>${data.message}</div>
                <small class="text-muted">${timestamp}</small>
            `;
        }

        this.chatContainer.appendChild(messageElement);
        this.chatContainer.scrollTop = this.chatContainer.scrollHeight;
    }
}

// Sign Language Detector
class SignLanguageDetector {
    constructor(videoElement, outputElement) {
        this.videoElement = videoElement;
        this.outputElement = outputElement;
        this.isDetecting = false;
        this.model = null;
    }

    async initialize() {
        // This would integrate with your ML model
        // For now, we'll simulate detection
        console.log('Initializing sign language detector...');
        return true;
    }

    startDetection() {
        this.isDetecting = true;
        this.detectSigns();
    }

    stopDetection() {
        this.isDetecting = false;
    }

    async detectSigns() {
        if (!this.isDetecting) return;

        // Simulate sign language detection
        // In production, this would use MediaPipe or TensorFlow.js
        setTimeout(() => {
            if (this.isDetecting) {
                const signs = ['hello', 'thank you', 'yes', 'no', 'help'];
                const randomSign = signs[Math.floor(Math.random() * signs.length)];
                
                this.outputElement.textContent = `Detected: ${randomSign}`;
                this.detectSigns();
            }
        }, 2000);
    }
}

// Main Application Class
class SignSpeakMeet {
    constructor() {
        this.webrtcManager = null;
        this.chatManager = null;
        this.signDetector = null;
        this.meetingTimer = null;
        this.elapsedTime = 0;
    }

    initializeMeeting(roomId) {
        this.initializeWebRTC(roomId);
        this.initializeChat(roomId);
        this.initializeSignLanguage();
        this.startMeetingTimer();
    }

    async initializeWebRTC(roomId) {
        const localVideo = document.getElementById('localVideo');
        this.webrtcManager = new WebRTCManager(roomId, localVideo);
        
        const success = await this.webrtcManager.initialize();
        if (success) {
            this.initializeWebSockets(roomId);
        }
    }

    initializeWebSockets(roomId) {
        const socket = new WebSocket(`ws://${window.location.host}/ws/meeting/${roomId}/`);
        this.webrtcManager.socket = socket;

        socket.onmessage = (event) => {
            const data = JSON.parse(event.data);
            this.handleWebSocketMessage(data);
        };
    }

    handleWebSocketMessage(data) {
        switch (data.type) {
            case 'user_joined':
                this.showSystemMessage(`${data.username} joined the meeting`);
                break;
            case 'user_left':
                this.showSystemMessage(`${data.username} left the meeting`);
                break;
            case 'webrtc_offer':
                this.webrtcManager.handleOffer(data.offer, data.from_user);
                break;
            case 'webrtc_answer':
                this.webrtcManager.handleAnswer(data.answer, data.from_user);
                break;
            case 'ice_candidate':
                this.webrtcManager.handleIceCandidate(data.candidate, data.from_user);
                break;
        }
    }

    initializeChat(roomId) {
        const chatMessages = document.getElementById('chatMessages');
        this.chatManager = new ChatManager(roomId, chatMessages);
        this.chatManager.initialize();
    }

    initializeSignLanguage() {
        const signVideo = document.getElementById('signVideo');
        const signOutput = document.getElementById('signOutput');
        
        if (signVideo && signOutput) {
            this.signDetector = new SignLanguageDetector(signVideo, signOutput);
            this.signDetector.initialize();
        }
    }

    startMeetingTimer() {
        this.meetingTimer = setInterval(() => {
            this.elapsedTime++;
            this.updateTimerDisplay();
        }, 1000);
    }

    updateTimerDisplay() {
        const timerElement = document.getElementById('meetingTimer');
        if (timerElement) {
            timerElement.textContent = SignSpeakUtils.formatTime(this.elapsedTime);
        }
    }

    showSystemMessage(message) {
        if (this.chatManager) {
            this.chatManager.displayMessage({
                message: message,
                message_type: 'system',
                username: 'System'
            });
        }
    }

    toggleVideo() {
        const isEnabled = this.webrtcManager.toggleVideo();
        this.updateControlButton('videoBtn', isEnabled, 'fa-video', 'fa-video-slash');
    }

    toggleAudio() {
        const isEnabled = this.webrtcManager.toggleAudio();
        this.updateControlButton('audioBtn', isEnabled, 'fa-microphone', 'fa-microphone-slash');
    }

    toggleSignLanguage() {
        const btn = document.getElementById('signLanguageBtn');
        if (this.signDetector) {
            if (this.signDetector.isDetecting) {
                this.signDetector.stopDetection();
                btn.classList.remove('btn-success');
                btn.classList.add('btn-outline-success');
            } else {
                this.signDetector.startDetection();
                btn.classList.remove('btn-outline-success');
                btn.classList.add('btn-success');
            }
        }
    }

    updateControlButton(btnId, isEnabled, enabledIcon, disabledIcon) {
        const btn = document.getElementById(btnId);
        const icon = btn.querySelector('i');
        
        if (isEnabled) {
            btn.classList.remove('btn-danger');
            btn.classList.add('btn-secondary');
            icon.className = `fas ${enabledIcon}`;
        } else {
            btn.classList.remove('btn-secondary');
            btn.classList.add('btn-danger');
            icon.className = `fas ${disabledIcon}`;
        }
    }

    shareScreen() {
        // Implement screen sharing
        console.log('Screen sharing requested');
    }

    leaveMeeting() {
        if (this.webrtcManager) {
            this.webrtcManager.stop();
        }
        
        if (this.signDetector) {
            this.signDetector.stopDetection();
        }
        
        if (this.meetingTimer) {
            clearInterval(this.meetingTimer);
        }
        
        window.location.href = '/';
    }
}

// Global instance
const signSpeakApp = new SignSpeakMeet();

// Initialize when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    const tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Auto-dismiss alerts
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }, 5000);
    });
});