import os
from datetime import datetime
import streamlit as st
from dotenv import load_dotenv
from google import genai
from google.genai import types

# Load API key
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    st.error("Gemini API key not found! Check your .env file.")
    st.stop()

# Page setup
st.set_page_config(page_title="Gemini AI ChatBot", page_icon="🤖")
st.title("🤖 Gemini AI ChatBot")

# --- SIDEBAR CONTROLS ---
PERSONALITIES = {
    "Helpful Assistant": "You are a helpful, clear, and friendly AI assistant.",
    "Coding Tutor": "You are a patient coding tutor. Explain concepts simply with short, working examples.",
    "Concise Mode": "You are extremely concise. Answer directly in 1–3 sentences unless asked for more.",
    "Sarcastic Friend": "You are a witty, playfully sarcastic friend who still gives accurate and helpful answers.",
}

with st.sidebar:
    st.header("⚙️ Controls")

    selected_persona = st.selectbox(
        "Personality",
        list(PERSONALITIES.keys()),
        index=0,
    )

    temperature = st.slider(
        "Creativity (Temperature)",
        min_value=0.0,
        max_value=2.0,
        value=0.7,
        step=0.1,
    )

    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.session_state.chat = None
        st.rerun()

    st.divider()
    st.subheader("💾 Export Chat")

    if st.session_state.get("messages"):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        export_md = "\n\n".join(
            f"**{'You' if m['role'] == 'user' else 'Gemini'}:**\n{m['content']}"
            for m in st.session_state.messages
        )
        export_txt = "\n\n".join(
            f"{'You' if m['role'] == 'user' else 'Gemini'}: {m['content']}"
            for m in st.session_state.messages
        )

        st.download_button(
            label="Download as Markdown (.md)",
            data=export_md,
            file_name=f"gemini_chat_{timestamp}.md",
            mime="text/markdown",
            use_container_width=True,
        )
        st.download_button(
            label="Download as Text (.txt)",
            data=export_txt,
            file_name=f"gemini_chat_{timestamp}.txt",
            mime="text/plain",
            use_container_width=True,
        )
    else:
        st.caption("Start chatting to enable exports.")

# --- INITIALIZE CLIENT & CHAT ---
if "client" not in st.session_state:
    st.session_state.client = genai.Client(api_key=api_key)

if "messages" not in st.session_state:
    st.session_state.messages = []

# Rebuild chat session if it's missing or if personality/temperature changed
current_settings = (selected_persona, temperature)
if (
    st.session_state.get("chat") is None
    or st.session_state.get("settings") != current_settings
):
    st.session_state.settings = current_settings
    config = types.GenerateContentConfig(
        system_instruction=PERSONALITIES[selected_persona],
        temperature=temperature,
    )
    st.session_state.chat = st.session_state.client.chats.create(
        model="gemini-3.5-flash-lite",
        config=config,
    )

# --- DISPLAY CHAT HISTORY ---
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# --- CHAT INPUT ---
if prompt := st.chat_input("Ask Gemini anything..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            response = st.session_state.chat.send_message(prompt)
            reply = response.text
        st.markdown(reply)

    st.session_state.messages.append({"role": "assistant", "content": reply})