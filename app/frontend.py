import os
from dotenv import load_dotenv
from datetime import datetime
import streamlit as st
import requests
import sqlite3
import json
import os


load_dotenv()
DB_PATH=os.getenv("DB_PATH")
API_URL=os.getenv("API_URL")

# Streamlit page config
st.set_page_config(
    page_title="Library Desk Agent",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

if "current_session_id" not in st.session_state:
    st.session_state.current_session_id = None
if "session_counter" not in st.session_state:
    st.session_state.session_counter = 0

# ============ Database Functions ============
def get_db_connection():
    """Get database connection"""
    return sqlite3.connect(DB_PATH)

def save_message_to_db(session_id: str, role: str, content: str):
    """Save message to database"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO messages (session_id, role, content, created_at)
        VALUES (?, ?, ?, ?)
    """, (session_id, role, content, datetime.now()))
    conn.commit()
    conn.close()

def get_messages_from_db(session_id: str):
    """Get all messages for a session from database"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT role, content, created_at
        FROM messages
        WHERE session_id = ?
        ORDER BY created_at ASC
    """, (session_id,))
    
    messages = []
    for row in cursor.fetchall():
        messages.append({
            "role": row[0],
            "content": row[1],
            "created_at": row[2],
            "error": False
        })
    conn.close()
    return messages

def get_all_sessions_from_db():
    """Get all unique session IDs ordered by latest activity"""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT session_id
        FROM messages
        GROUP BY session_id
        ORDER BY MAX(created_at) DESC
    """)
    sessions = [row[0] for row in cursor.fetchall()]
    conn.close()
    return sessions


def delete_session_from_db(session_id: str):
    """Delete session from database"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM messages WHERE session_id = ?", (session_id,))
    cursor.execute("DELETE FROM tool_calls WHERE session_id = ?", (session_id,))
    conn.commit()
    conn.close()

def get_session_preview(session_id: str):
    """Get preview text for session (first user message)"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT content
        FROM messages
        WHERE session_id = ? AND role = 'user'
        ORDER BY created_at ASC
        LIMIT 1
    """, (session_id,))
    row = cursor.fetchone()
    conn.close()
    
    if row:
        preview = row[0][:40]
        if len(row[0]) > 40:
            preview += "..."
        return preview
    return session_id

# ============ Session Management ============
def create_new_session():
    """Create a new chat session"""
    st.session_state.session_counter += 1
    session_id = f"session_{st.session_state.session_counter}_{int(datetime.now().timestamp())}"
    st.session_state.current_session_id = session_id
    return session_id

def get_current_messages():
    """Get messages from current session"""
    if st.session_state.current_session_id:
        return get_messages_from_db(st.session_state.current_session_id)
    return []

def add_message(role, content, error=False):
    """Add message to current session"""
    if st.session_state.current_session_id:
        save_message_to_db(st.session_state.current_session_id, role, content)

def delete_session(session_id):
    """Delete a session"""
    delete_session_from_db(session_id)
    if st.session_state.current_session_id == session_id:
        st.session_state.current_session_id = None

# ============ UI Layout ============
with st.sidebar:
    st.title("💬 Chat Sessions")
    
    if st.button("➕ New Chat", use_container_width=True, type="primary"):
        create_new_session()
        st.rerun()
    st.divider()
    
    # Get all sessions from database
    all_sessions = get_all_sessions_from_db()
    
    # Create first session if none exists
    if not all_sessions and not st.session_state.current_session_id:
        create_new_session()
        st.rerun()
    
    # Display sessions
    for session_id in all_sessions:
        col1, col2 = st.columns([4, 1])
        
        with col1:
            is_active = session_id == st.session_state.current_session_id
            button_type = "primary" if is_active else "secondary"
            session_name = get_session_preview(session_id)
            
            if st.button(
                f"{'🟢' if is_active else '⚪'} {session_name}",
                key=f"btn_{session_id}",
                use_container_width=True,
                type=button_type
            ):
                st.session_state.current_session_id = session_id
                st.rerun()
        
        with col2:
            # Delete button
            if st.button("🗑️", key=f"del_{session_id}"):
                delete_session(session_id)
                st.rerun()
    
    # Database stats
    st.divider()
    st.caption(f"💾 Total sessions: {len(all_sessions)}")

# Main Chat Area
st.title("📚 Library Desk Agent")
st.caption("Ask me about books, orders, inventory, and more!")

if not st.session_state.current_session_id:
    st.info("👈 Create a new chat or select an existing session from the sidebar")
else:
    messages = get_current_messages()
    
    for msg in messages:
        with st.chat_message(msg["role"]):
            if msg.get("error", False):
                st.warning(msg["content"])
            else:
                st.write(msg["content"])
    
    # Chat input
    user_input = st.chat_input("Ask me about books, orders, inventory...")
    
    if user_input:
        # Validate input
        if not user_input.strip():
            st.error("⚠️ Please enter a valid message.")
        else:
            add_message("user", user_input)
            
            with st.chat_message("user"):
                st.write(user_input)
            
            # Call API
            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    try:
                        response = requests.post(
                            API_URL,
                            json={
                                "message": user_input,
                                "session_id": st.session_state.current_session_id  
                            },
                            timeout=100
                        )
                        
                        if response.status_code == 200:
                            data = response.json()
                            reply = data.get("reply", "No reply from agent.")
                            is_error = data.get("error", False)
                            
                            # Display message
                            if is_error:
                                st.warning(reply)
                            else:
                                st.write(reply)
                            
                            # Save to database
                            add_message("assistant", reply, error=is_error)
                        
                        else:
                            error_msg = f"⚠️ Server error ({response.status_code}). Please try again."
                            st.error(error_msg)
                            add_message("assistant", error_msg, error=True)
                    
                    except requests.exceptions.Timeout:
                        error_msg = "⚠️ Request timed out. The server is taking too long to respond. Please try again."
                        st.error(error_msg)
                        add_message("assistant", error_msg, error=True)
                    
                    except requests.exceptions.ConnectionError:
                        error_msg = "⚠️ Cannot connect to the API server. Please make sure the server is running."
                        st.error(error_msg)
                        add_message("assistant", error_msg, error=True)
                    
                    except requests.exceptions.RequestException as e:
                        error_msg = f"⚠️ Network error: {str(e)}"
                        st.error(error_msg)
                        add_message("assistant", error_msg, error=True)
                    
                    except json.JSONDecodeError:
                        error_msg = "⚠️ Invalid response from server. Please try again."
                        st.error(error_msg)
                        add_message("assistant", error_msg, error=True)
                    
                    except Exception as e:
                        error_msg = f"⚠️ Unexpected error: {str(e)}"
                        st.error(error_msg)
                        add_message("assistant", error_msg, error=True)
            
            st.rerun()