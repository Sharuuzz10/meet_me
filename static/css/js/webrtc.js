// Additional WebRTC functionality for advanced features
class AdvancedWebRTC extends WebRTCManager {
    constructor(roomId, localVideoElement) {
        super(roomId, localVideoElement);
        this.screenStream = null;
    }

    async shareScreen() {
        try {
            this.screenStream = await navigator.mediaDevices.getDisplayMedia({
                video: true,
                audio: true
            });

            // Replace video track with screen share
            const videoTrack = this.screenStream.getVideoTracks()[0];
            const sender = this.getVideoSender();
            if (sender) {
                await sender.replaceTrack(videoTrack);
            }

            // Handle when user stops screen share
            videoTrack.onended = () => {
                this.stopScreenShare();
            };

            return true;
        } catch (error) {
            console.error('Error sharing screen:', error);
            return false;
        }
    }

    async stopScreenShare() {
        if (this.screenStream) {
            this.screenStream.getTracks().forEach(track => track.stop());
            this.screenStream = null;

            // Switch back to camera
            const cameraStream = await navigator.mediaDevices.getUserMedia({ video: true });
            const videoTrack = cameraStream.getVideoTracks()[0];
            const sender = this.getVideoSender();
            if (sender) {
                await sender.replaceTrack(videoTrack);
            }
        }
    }

    getVideoSender() {
        for (const pc of Object.values(this.peerConnections)) {
            for (const sender of pc.getSenders()) {
                if (sender.track && sender.track.kind === 'video') {
                    return sender;
                }
            }
        }
        return null;
    }
}