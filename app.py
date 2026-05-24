import sqlite3
import streamlit as st
from google import genai
from google.genai import types

# 1. API Configuration & Initializations
MY_API_KEY = "AIzaSyBZHrtllSkfirN4-MAszCufgSmOsQM7T5U"
client = genai.Client(api_key=MY_API_KEY)

# 2. Database Setup (SQLite)
def init_db():
    conn = sqlite3.connect("chat_history.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            role TEXT,
            content TEXT
        )
    """)
    conn.commit()
    conn.close()

def save_to_db(role, content):
    conn = sqlite3.connect("chat_history.db")
    cursor = conn.cursor()
    cursor.execute("INSERT INTO messages (role, content) VALUES (?, ?)", (role, content))
    conn.commit()
    conn.close()

def load_db_history():
    conn = sqlite3.connect("chat_history.db")
    cursor = conn.cursor()
    cursor.execute("SELECT role, content FROM messages")
    rows = cursor.fetchall()
    conn.close()
    return [{"role": r, "content": c} for r, c in rows]

init_db()

# 3. Streamlit Page Configuration
st.set_page_config(page_title="AI Dev Companion", page_icon="💻", layout="centered")
st.title("💻 Elite Developer AI Cockpit")
st.caption("Powered by Gemini 2.5 Flash & Python 3.14 (Persistent SQLite Memory)")

# 4. Session State Management (Memory)
if "messages" not in st.session_state:
    st.session_state.messages = load_db_history()

# Render existing chat history UI
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# 5. Handle Live User Input
if user_prompt := st.chat_input("Ask a coding question or paste your code snippet..."):
    
    # Display and log User input
    with st.chat_message("user"):
        st.markdown(user_prompt)
    st.session_state.messages.append({"role": "user", "content": user_prompt})
    save_to_db("user", user_prompt)
    
    # Request stream generation from Gemini with Senior Dev Persona
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        full_response = ""
        
        try:
            # Set system instruction persona explicitly
            sys_instruction = (
                "You are an elite, world-class Senior Software Engineer and Mentor. "
                "Provide clean, highly secure, production-grade code explanations. "
                "Be direct, insightful, use markdown formatting, and explain why your approach is optimal."
            )
            
            # Request content from model
            response = client.models.generate_content(
                model='gemini-2.5-flash',
                contents=user_prompt,
                config=types.GenerateContentConfig(system_instruction=sys_instruction)
            )
            
            full_response = response.text
            message_placeholder.markdown(full_response)
            
            # Save response to history and database
            st.session_state.messages.append({"role": "assistant", "content": full_response})
            save_to_db("assistant", full_response)
            
        except Exception as e:
            st.error(f"API Error: {e}")