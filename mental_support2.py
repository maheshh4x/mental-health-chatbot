import streamlit as st
import ollama
import base64
import random
import os
from streamlit_extras.colored_header import colored_header

st.set_page_config(page_title="Mindful Companion", page_icon="🧠", layout="wide")

# --- Background Image ---
@st.cache_data
def get_base64(background):
    with open(background, "rb") as f:
        data = f.read()
    return base64.b64encode(data).decode()

BACKGROUND_IMAGE = os.path.join(os.path.dirname(__file__), "back2.jpg")
bin_str = get_base64(BACKGROUND_IMAGE)

st.markdown(f"""
    <style>
    .stApp {{
        background-image: url("data:image/jpg;base64,{bin_str}");
        background-size: cover;
        background-position: center;
        background-repeat: no-repeat;
        background-attachment: fixed;
    }}
    .chat-message {{
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 0.5rem;
        max-width: 80%;
    }}
    .user-message {{
        background-color: rgba(100, 149, 237, 0.8);
        color: white;
        margin-left: auto;
        border-bottom-right-radius: 0;
    }}
    .ai-message {{
        background-color: rgba(240, 240, 240, 0.9);
        color: #333;
        margin-right: auto;
        border-bottom-left-radius: 0;
    }}
    .stButton>button {{
        border: 1px solid #4CAF50;
        color: white;
        background-color: #4CAF50;
        padding: 0.5rem 1rem;
        border-radius: 0.5rem;
        transition: all 0.3s;
    }}
    .stButton>button:hover {{
        background-color: #45a049;
        transform: scale(1.02);
    }}
    .stTextInput>div>div>input {{
        border-radius: 0.5rem;
        padding: 0.75rem;
    }}
    .feature-card {{
        background-color: rgba(255, 255, 255, 0.9);
        border-radius: 0.5rem;
        padding: 1.5rem;
        box-shadow: 0 4px 8px rgba(0,0,0,0.1);
        margin-bottom: 1rem;
    }}
    </style>
""", unsafe_allow_html=True)

# --- Session State Setup ---
st.session_state.setdefault('conversation_history', [])

# --- Generate AI Response ---
def generate_response(user_input):
    st.session_state['conversation_history'].append({"role": "user", "content": user_input})
    try:
        response = ollama.chat(model="llama3:8b", messages=st.session_state['conversation_history'])
        ai_response = response['message']['content']
    except Exception as e:
        ai_response = "I'm having some technical difficulties. Could you try rephrasing your question?"
    st.session_state['conversation_history'].append({"role": "assistant", "content": ai_response})
    return ai_response

# --- Helper Functions ---
def generate_affirmation():
    prompt = "Provide a concise, uplifting positive affirmation (1-2 sentences max) for someone needing encouragement."
    response = ollama.chat(model="llama3:8b", messages=[{"role": "user", "content": prompt}])
    return response['message']['content']

def generate_meditation_guide():
    prompt = "Create a brief 3-5 minute guided meditation script with simple instructions for relaxation."
    response = ollama.chat(model="llama3:8b", messages=[{"role": "user", "content": prompt}])
    return response['message']['content']

def generate_mood_tip(mood):
    prompt = f"Provide one practical, actionable tip (1 sentence) for someone feeling {mood} to improve their mood."
    response = ollama.chat(model="llama3:8b", messages=[{"role": "user", "content": prompt}])
    return response['message']['content']

# --- UI ---
colored_header(
    label="🧠 Mindful Companion - Your Mental Health Support",
    description="A safe space to share your thoughts and feelings",
    color_name="blue-70"
)

# Sidebar with mood tracker and resources
with st.sidebar:
    st.subheader("Your Wellbeing Dashboard")
    
    mood_options = {
        "😊 Happy": "happy",
        "😞 Sad": "sad",
        "😡 Angry": "angry",
        "😰 Anxious": "anxious",
        "😐 Neutral": "neutral",
        "😴 Tired": "tired"
    }
    
    selected_mood = st.radio(
        "How are you feeling today?",
        list(mood_options.keys()),
        index=4
    )
    
    if st.button("Get Mood Tip"):
        mood_tip = generate_mood_tip(mood_options[selected_mood])
        st.info(f"*Tip for {selected_mood}:* {mood_tip}")
    
    st.divider()
    
    st.subheader("Quick Resources")
    if st.button("💖 Positive Affirmation"):
        affirmation = generate_affirmation()
        st.success(f"*Affirmation:* {affirmation}")
    
    if st.button("🧘 Guided Meditation"):
        meditation_guide = generate_meditation_guide()
        st.info(f"*Meditation Guide:*\n\n{meditation_guide}")
    
    st.divider()
    
    if st.button("📥 Download Chat History", use_container_width=True):
        history = "\n\n".join([f"{msg['role'].capitalize()}: {msg['content']}" 
                             for msg in st.session_state['conversation_history']])
        st.download_button("Download", history, file_name="mindful_companion_chat.txt")
    
    if st.button("🗑 Clear Conversation", use_container_width=True, type="secondary"):
        st.session_state['conversation_history'] = []
        st.rerun()

# Main chat area
st.subheader("Conversation")

# Display conversation history
for msg in st.session_state['conversation_history']:
    if msg['role'] == "user":
        st.markdown(f"""
        <div class="chat-message user-message">
            <strong>You:</strong> {msg['content']}
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class="chat-message ai-message">
            <strong>Companion:</strong> {msg['content']}
        </div>
        """, unsafe_allow_html=True)

# User input
with st.form("chat_input", clear_on_submit=True):
    user_input = st.text_area(
        "Type your message here...", 
        placeholder="Share what's on your mind...",
        label_visibility="collapsed",
        key="input"
    )
    submitted = st.form_submit_button("Send", use_container_width=True)

if submitted and user_input.strip():
    with st.spinner("Thinking carefully..."):
        ai_response = generate_response(user_input)
        st.rerun()

# Features section
st.divider()
st.subheader("Wellbeing Tools")

col1, col2, col3 = st.columns(3)

with col1:
    with st.container(border=True):
        st.markdown("*Daily Reflection Prompt*")
        if st.button("Get Prompt"):
            prompt = ollama.chat(
                model="llama3:8b",
                messages=[{"role": "user", "content": "Give one thoughtful journaling prompt for self-reflection."}]
            )
            st.info(prompt['message']['content'])

with col2:
    with st.container(border=True):
        st.markdown("*Breathing Exercise*")
        if st.button("Start Exercise"):
            exercise = """
            1. Find a comfortable position
            2. Inhale deeply for 4 seconds
            3. Hold for 4 seconds
            4. Exhale slowly for 6 seconds
            5. Repeat for 1 minute
            """
            st.info(exercise)

with col3:
    with st.container(border=True):
        st.markdown("*Gratitude Practice*")
        if st.button("Suggest Gratitude Items"):
            prompt = ollama.chat(
                model="llama3:8b",
                messages=[{"role": "user", "content": "Suggest 3 simple things someone could be grateful for today."}]
            )
            st.info(prompt['message'])
