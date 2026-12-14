import os
import io
import streamlit as st
from dotenv import load_dotenv
from google import genai
from google.genai import types
from gtts import gTTS

# 1. API key load karna aur Gemini Client start karna
load_dotenv()
client = genai.Client()

st.title("Welcome to my chatbot")

# 2. Chat history memory
if "messages" not in st.session_state:
    st.session_state.messages = []

# 3. Purane messages screen par dikhana
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 4. Gemini jaisa Chat Box (jis ke side mein Mic button bhi hai)
prompt = st.chat_input(
    "Ask anything or click the mic to speak...",
    accept_audio=True,
)

# 5. Agar user ne text likha ya mic se bola hai toh process karein
if prompt:
    # Check karein ke user ne audio record ki hai ya text likha hai
    has_audio = hasattr(prompt, "audio") and prompt.audio is not None
    user_text = prompt.text if hasattr(prompt, "text") and prompt.text else ""

    # User ka message screen par dikhana
    display_msg = user_text if user_text else "🎤 [Voice Message]"
    st.chat_message("user").markdown(display_msg)
    st.session_state.messages.append({"role": "user", "content": display_msg})

    # Gemini ko bhejna aur jawab hasil karna
    with st.chat_message("assistant"):
        try:
            if has_audio:
                audio_bytes = prompt.audio.read()
                contents = [
                    user_text if user_text else "Listen to this audio and reply clearly.",
                    types.Part.from_bytes(data=audio_bytes, mime_type="audio/wav"),
                ]
            else:
                contents = user_text

            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=contents,
            )

            reply = response.text
            st.markdown(reply)

            # Audio tayyar karna
            tts = gTTS(text=reply, lang="en")
            audio_fp = io.BytesIO()
            tts.write_to_fp(audio_fp)
            audio_fp.seek(0)

            # Agar user ne Mic se bola tha toh khud bolega (autoplay=True),
            # warna text par khud nahi bolega (jab tak aap Play button na dabayein)
            st.audio(audio_fp, format="audio/mp3", autoplay=has_audio)

        except Exception as e:
            reply = f"Error aaya hai: {e}"
            st.markdown(reply)

    st.session_state.messages.append({"role": "assistant", "content": reply})