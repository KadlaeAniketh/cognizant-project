import streamlit as st
from streamlit_webrtc import webrtc_streamer, WebRtcMode, VideoTransformerBase
import requests

st.set_page_config(page_title="LiveKit AI Assistant", layout="wide")
st.title("🎤 LiveKit AI Assistant with Video & Audio")

# Sidebar for user info
st.sidebar.header("User Info")
name = st.sidebar.text_input("Enter your name:", "User1")
room_input = st.sidebar.text_input("Room (optional):")
mute_audio = st.sidebar.checkbox("Mute Microphone", value=False)

BACKEND_URL = "http://127.0.0.1:5001/get_token"

# Initialize session state
if "connected" not in st.session_state:
    st.session_state.connected = False
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# Connect button
if st.sidebar.button("Connect") or st.session_state.connected:
    if not st.session_state.connected:
        try:
            params = {"name": name, "room": room_input}
            response = requests.get(BACKEND_URL, params=params)
            response.raise_for_status()
            data = response.json()
            st.session_state.token = data["token"]
            st.session_state.room = data["room"]
            st.session_state.connected = True
            st.success(f"Connected to LiveKit! Room: {st.session_state.room}")
        except requests.exceptions.RequestException as e:
            st.error(f"Failed to connect: {e}")

    if st.session_state.connected:
        # Layout: video left, chat right
        col1, col2 = st.columns([2, 1])

        # --- Camera Preview ---
        with col1:
            st.subheader("Your Camera")

            class VideoTransformer(VideoTransformerBase):
                def transform(self, frame):
                    return frame

            webrtc_streamer(
                key="camera",
                mode=WebRtcMode.SENDRECV,
                video_processor_factory=VideoTransformer,
                media_stream_constraints={
                    "video": True,
                    "audio": not mute_audio
                }
            )

        # --- Chat Section ---
        with col2:
            st.subheader("Chat with AI")
            user_input = st.text_input("Type your message:")
            if st.button("Send"):
                if user_input:
                    st.session_state.chat_history.append(f"You: {user_input}")
                    # Simulate AI response
                    ai_response = f"AI: Echo -> {user_input}"
                    st.session_state.chat_history.append(ai_response)

            st.text_area(
                "Conversation",
                value="\n".join(st.session_state.chat_history),
                height=400,
                key="chat_area",
                disabled=True
            )
