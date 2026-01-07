import asyncio
from aiortc import RTCPeerConnection, VideoStreamTrack, RTCSessionDescription
import cv2
import websockets
import json

SIGNAL_SERVER = "ws://localhost:8080"

pc = RTCPeerConnection()

# --- Video track ---
class CameraVideoTrack(VideoStreamTrack):
    def __init__(self):
        super().__init__()
        self.cap = cv2.VideoCapture(0)
    async def recv(self):
        frame = self.cap.read()[1]
        import av
        av_frame = av.VideoFrame.from_ndarray(frame, format="bgr24")
        av_frame.pts = None
        av_frame.time_base = None
        return av_frame

pc.addTrack(CameraVideoTrack())

# --- Signaling ---
async def signaling():
    async with websockets.connect(SIGNAL_SERVER) as ws:
        offer = await pc.createOffer()
        await pc.setLocalDescription(offer)
        await ws.send(json.dumps({"sdp": pc.localDescription.sdp, "type": pc.localDescription.type}))

        async for message in ws:
            data = json.loads(message)
            if "sdp" in data:
                desc = RTCSessionDescription(sdp=data["sdp"], type=data["type"])
                await pc.setRemoteDescription(desc)
            elif "candidate" in data:
                pass

asyncio.run(signaling())
