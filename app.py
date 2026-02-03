import streamlit as st
import json
import os
from datetime import datetime
import pandas as pd
import plotly.express as px
from brain import StudyBrain

# Page Config
st.set_page_config(page_title="AI Study Assistant", page_icon="📚", layout="wide")

# Custom CSS for Premium Look
st.markdown("""
    <style>
    .main {
        background: linear-gradient(135deg, #1e1e2f 0%, #121212 100%);
        color: #ffffff;
    }
    .stButton>button {
        background: linear-gradient(45deg, #6a11cb 0%, #2575fc 100%);
        color: white;
        border: none;
        padding: 10px 20px;
        border-radius: 10px;
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        transform: scale(1.05);
        box-shadow: 0 4px 15px rgba(37, 117, 252, 0.4);
    }
    .card {
        background: rgba(255, 255, 255, 0.05);
        padding: 20px;
        border-radius: 15px;
        border: 1px solid rgba(255, 255, 255, 0.1);
        margin-bottom: 20px;
    }
    h1, h2, h3 {
        font-family: 'Outfit', sans-serif;
        background: -webkit-linear-gradient(#eee, #333);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    </style>
    """, unsafe_allow_html=True)

# Memory Management
MEMORY_FILE = "memory.json"

def load_memory():
    if os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE, "r") as f:
            return json.load(f)
    return {"goal": None, "syllabus": [], "roadmap": [], "history": []}

def save_memory(data):
    with open(MEMORY_FILE, "w") as f:
        json.dump(data, f, indent=4)

# Initialize Session State
if "memory" not in st.session_state:
    st.session_state.memory = load_memory()
if "brain" not in st.session_state:
    st.session_state.brain = StudyBrain()

# Sidebar - Configuration
with st.sidebar:
    st.title("⚙️ Settings")
    api_key = st.text_input("Google AI API Key", type="password", value=os.getenv("GOOGLE_API_KEY", ""))
    if api_key:
        st.session_state.brain = StudyBrain(api_key=api_key)
    
    if st.button("🗑️ Reset All Progress", use_container_width=True):
        st.session_state.memory = {"goal": None, "syllabus": [], "roadmap": [], "history": []}
        save_memory(st.session_state.memory)
        st.rerun()

# Main UI
st.title("🤖 Autonomous Study Assistant")
st.markdown("### Your AI Partner in Academic Excellence")

if not st.session_state.memory["goal"]:
    # Goal Input
    with st.container():
        st.markdown('<div class="card">', unsafe_allow_html=True)
        goal_input = st.text_input("What is your study goal?", placeholder="e.g. Master Machine Learning for Finals")
        if st.button("🎯 Generate My Roadmap"):
            if goal_input:
                with st.spinner("Agent is splitting syllabus and planning your journey..."):
                    plan = st.session_state.brain.generate_plan(goal_input)
                    if "error" in plan:
                        st.error(plan["error"])
                    else:
                        st.session_state.memory.update(plan)
                        save_memory(st.session_state.memory)
                        st.success("Roadmap generated!")
                        st.rerun()
            else:
                st.warning("Please enter a goal first.")
        st.markdown('</div>', unsafe_allow_html=True)

else:
    # Dashboard
    col1, col2 = st.columns([2, 1])

    with col1:
        st.subheader(f"📍 Goal: {st.session_state.memory['goal']}")
        
        # Roadmap View
        st.markdown("### 📅 Study Roadmap")
        for i, day in enumerate(st.session_state.memory["roadmap"]):
            with st.expander(f"Day {day['day']} - {', '.join(day['topics'])}", expanded=(day["status"]=="pending")):
                cols = st.columns([4, 1])
                with cols[0]:
                    st.write("**Targets:**")
                    for t in day["targets"]:
                        st.write(f"- {t}")
                with cols[1]:
                    if day["status"] == "pending":
                        if st.button("✅ Done", key=f"btn_{i}"):
                            st.session_state.memory["roadmap"][i]["status"] = "completed"
                            save_memory(st.session_state.memory)
                            st.rerun()
                    else:
                        st.success("Completed!")

    with col2:
        # Progress Tracking
        st.subheader("📊 Progress Overview")
        total_days = len(st.session_state.memory["roadmap"])
        completed_days = sum(1 for d in st.session_state.memory["roadmap"] if d["status"] == "completed")
        completion_rate = (completed_days / total_days) * 100 if total_days > 0 else 0
        
        st.progress(completion_rate / 100)
        st.metric("Completion", f"{int(completion_rate)}%", f"{completed_days}/{total_days} Days")

        # Visualization
        df = pd.DataFrame([
            {"Status": "Completed", "Count": completed_days},
            {"Status": "Pending", "Count": total_days - completed_days}
        ])
        fig = px.pie(df, values="Count", names="Status", color="Status",
                     color_discrete_map={"Completed": "#2ecc71", "Pending": "#34495e"},
                     hole=0.6)
        fig.update_layout(showlegend=False, margin=dict(t=0, b=0, l=0, r=0), paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig, use_container_width=True)

    # Autonomous Chat
    st.divider()
    st.subheader("💬 Chat with your Tutor")
    
    if "messages" not in st.session_state:
        st.session_state.messages = []

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    if prompt := st.chat_input("Ask me anything about your syllabus or progress..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            context = {
                "goal": st.session_state.memory["goal"],
                "progress": f"{completed_days}/{total_days}",
                "current_tasks": next((d["targets"] for d in st.session_state.memory["roadmap"] if d["status"] == "pending"), "All done!")
            }
            response = st.session_state.brain.get_chat_response(prompt, context)
            st.markdown(response)
            st.session_state.messages.append({"role": "assistant", "content": response})
