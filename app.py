import streamlit as st
import json
import time
from transformers import pipeline

# -------------------------------
# Hugging Face Token
# -------------------------------
hf_token = st.secrets.get("HUGGINGFACE_API_KEY", "")

@st.cache_resource(show_spinner=False)
def load_model():
    return pipeline(
        "text-generation",
        model="gpt2",
        token=hf_token
    )

generator = load_model()

# -------------------------------
# Page config
# -------------------------------
st.set_page_config(
    page_title="AI Travel Planner",
    page_icon="🌍",
    layout="wide"
)

# -------------------------------
# Session state
# -------------------------------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

# -------------------------------
# User storage
# -------------------------------
def load_users():
    try:
        with open("users.json", "r") as f:
            return json.load(f)
    except:
        return {}

def save_users(users):
    with open("users.json", "w") as f:
        json.dump(users, f, indent=4)

users = load_users()

# -------------------------------
# Login Page
# -------------------------------
def login_page():
    st.title("🔐 Login / Register")

    tab1, tab2 = st.tabs(["Login", "Register"])

    with tab1:
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")

        if st.button("Login"):
            if username in users and users[username] == password:
                st.session_state.logged_in = True
                st.success("Login successful!")
                time.sleep(1)
                st.rerun()
            else:
                st.error("Invalid credentials")

    with tab2:
        new_user = st.text_input("New Username")
        new_pass = st.text_input("New Password", type="password")

        if st.button("Register"):
            if new_user in users:
                st.warning("User already exists")
            else:
                users[new_user] = new_pass
                save_users(users)
                st.success("Account created! Login now.")

# -------------------------------
# AI Generator
# -------------------------------
def generate_itinerary(place, days, budget, interests):
    prompt = f"""
Create a detailed {days}-day travel itinerary for {place}.

Budget: {budget}
Interests: {', '.join(interests)}

Include:
- Famous tourist places
- Local food
- Travel tips
- Day-wise plan
"""

    response = generator(
        prompt,
        max_length=500,
        do_sample=True,
        temperature=0.8
    )

    return response[0]["generated_text"]

# -------------------------------
# Travel Planner Page
# -------------------------------
def travel_planner():
    st.sidebar.button(
        "🚪 Logout",
        on_click=lambda: st.session_state.update({"logged_in": False})
    )

    st.title("🌍 AI Travel Planner")
    st.write("Plan your trip with real AI-powered recommendations")

    destination = st.text_input("📍 Destination")
    days = st.number_input("📅 Days", 1, 30, 3)
    budget = st.text_input("💰 Budget")

    interests = st.multiselect(
        "Select interests",
        ["Food", "Adventure", "Nature", "History", "Shopping", "Beaches"]
    )

    if st.button("✨ Generate AI Travel Plan"):
        if not destination:
            st.error("Enter a destination")
            return

        if not interests:
            st.warning("Select at least one interest")
            return

        with st.spinner("AI is planning your trip…"):
            itinerary = generate_itinerary(
                destination, days, budget, interests
            )

        st.success("Your AI itinerary is ready!")
        st.markdown(itinerary.replace("\n", "  \n"))

# -------------------------------
# App Router
# -------------------------------
if st.session_state.logged_in:
    travel_planner()
else:
    login_page()
