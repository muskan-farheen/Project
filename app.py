import streamlit as st
import os
import json
import uuid
from dotenv import load_dotenv
from groq import Groq

# Load environment variables
load_dotenv()

# --- Configuration ---
st.set_page_config(
    page_title="CurricuForge",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Constants & Utility Functions ---

# --- Constants & Utility Functions ---
USER_DB_FILE = "users.json"
HISTORY_DB_FILE = "history.json"

def init_db():
    if not os.path.exists(USER_DB_FILE):
        with open(USER_DB_FILE, 'w') as f:
            json.dump({}, f)
    if not os.path.exists(HISTORY_DB_FILE):
        with open(HISTORY_DB_FILE, 'w') as f:
            json.dump({}, f)

def load_users():
    with open(USER_DB_FILE, 'r') as f:
        return json.load(f)

def save_users(users):
    with open(USER_DB_FILE, 'w') as f:
        json.dump(users, f, indent=4)

def register_user(username, password):
    users = load_users()
    if username in users:
        return False
    users[username] = password # In production, hash this!
    save_users(users)
    return True

def authenticate_user(username, password):
    users = load_users()
    if username in users and users[username] == password:
        return True
    return False

def save_to_history(username, feature, topic, content):
    with open(HISTORY_DB_FILE, 'r') as f:
        history = json.load(f)
    
    if username not in history:
        history[username] = []
        
    entry = {
        "id": str(uuid.uuid4()),
        "feature": feature,
        "topic": topic,
        "content": content,
        "timestamp": str(uuid.uuid1()) # Simple timestamp
    }
    history[username].append(entry)
    
    with open(HISTORY_DB_FILE, 'w') as f:
        json.dump(history, f, indent=4)

def get_history(username):
    with open(HISTORY_DB_FILE, 'r') as f:
        history = json.load(f)
    return history.get(username, [])

def generate_content(prompt_type, topic, language="English"):
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        return "Error: GROQ_API_KEY not found in .env file."
    
    client = Groq(api_key=api_key)
    
    system_prompt = f"You are an expert curriculum designer and educational content creator. You must generate high-quality, structured educational content in {language}. Use Markdown formatting."
    
    user_prompts = {
        "syllabus": f"Create a comprehensive 12-week course syllabus for: {topic}. Include weekly modules, learning objectives, and key topics.",
        "lesson": f"Create a detailed lesson plan for a module on: {topic}. Include duration, learning outcomes, key concepts, detailed lecture notes, and an activity.",
        "quiz": f"Create a 5-question multiple-choice quiz (with answers explained) for the topic: {topic}. Format it clearly.",
        "resources": f"Curate a list of 5 high-quality learning resources (books, websites, articles) for mastering: {topic}. Explain why each is valuable."
    }
    
    try:
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompts.get(prompt_type, topic)}
            ],
            temperature=0.7,
            max_tokens=4096,
            top_p=1,
            stream=False,
            stop=None,
        )
        return completion.choices[0].message.content
    except Exception as e:
        return f"Error generating content: {str(e)}"

def load_css():
    st.markdown("""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600&family=JetBrains+Mono:wght@400&display=swap');
        
        /* General Theme */
        .stApp {
            background-color: #0F172A; /* Dark Slate */
            color: #E2E8F0; /* Slate 200 */
            font-family: 'Inter', sans-serif;
        }
        
        /* Sidebar */
        section[data-testid="stSidebar"] {
            background-color: #1E293B; /* Slate 800 */
            border-right: 1px solid #334155;
        }
        
        /* Buttons */
        .stButton>button {
            background-color: #0F766E; /* Teal 700 */
            color: #F0FDFA;
            border-radius: 8px;
            border: none;
            padding: 0.5rem 1rem;
            font-weight: 600;
            transition: all 0.2s ease;
        }
        .stButton>button:hover {
            background-color: #14B8A6; /* Teal 500 */
            color: #FFFFFF;
            transform: translateY(-1px);
        }
        
        /* Inputs */
        .stTextInput>div>div>input {
            background-color: #1E293B;
            color: #F8FAFC;
            border-radius: 8px;
            border: 1px solid #334155;
        }
        .stSelectbox>div>div>div {
             background-color: #1E293B;
             color: #F8FAFC;
        }

        /* Titles & Headers */
        h1, h2, h3 {
            color: #F8FAFC;
            font-weight: 700;
        }
        h1 {
            background: -webkit-linear-gradient(45deg, #2DD4BF, #818CF8);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        
        /* Tabs */
        .stTabs [data-baseweb="tab-list"] {
            gap: 24px;
        }
        .stTabs [data-baseweb="tab"] {
            height: 50px;
            white-space: pre-wrap;
            background-color: transparent;
            border-radius: 4px 4px 0px 0px;
            gap: 1px;
            padding-top: 10px;
            padding-bottom: 10px;
        }
        .stTabs [aria-selected="true"] {
             background-color: transparent;
             border-bottom: 2px solid #2DD4BF;
             color: #2DD4BF;
        }
        
        /* Cards/Expander */
        .streamlit-expanderHeader {
            background-color: #1E293B;
            border-radius: 8px;
        }
        </style>
    """, unsafe_allow_html=True)

# --- Session State Management ---
if 'user' not in st.session_state:
    st.session_state.user = None
if 'page' not in st.session_state:
    st.session_state.page = "home"

# --- Page Functions ---

def render_home():
    st.markdown("<div style='text-align: center; margin-top: 50px;'><h1>🎓 CurricuForge</h1></div>", unsafe_allow_html=True)
    st.markdown("<div style='text-align: center; color: #94A3B8; margin-bottom: 30px;'><h3>The Next-Gen AI Curriculum Designer</h3></div>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1,2,1])
    with col2:
        st.write("Craft comprehensive syllabi, detailed lesson plans, and interactive assessments in seconds. Powered by the Llama 3.3 70B Engine.")
        if st.button("Get Started", use_container_width=True):
            st.session_state.page = "auth"
            st.rerun()

    st.markdown("---")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("🚀 Fast", "Instant Gen")
    c2.metric("🧠 Smart", "Llama 3.3")
    c3.metric("🎨 Aesthetic", "Modern UI")
    c4.metric("🌍 Global", "Multilingual")

def render_auth():
    st.markdown("<h2 style='text-align: center;'>Authentication</h2>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1,1,1])
    with col2:
        tab1, tab2 = st.tabs(["Login", "Sign Up"])
        
        with tab1:
            username = st.text_input("Username", key="login_user")
            password = st.text_input("Password", type="password", key="login_pass")
            if st.button("Login", use_container_width=True):
                if authenticate_user(username, password):
                    st.session_state.user = username
                    st.session_state.page = "dashboard"
                    st.rerun()
                else:
                    st.error("Invalid username or password")

        with tab2:
            new_user = st.text_input("Username", key="signup_user")
            new_pass = st.text_input("Password", type="password", key="signup_pass")
            if st.button("create Account", use_container_width=True):
                if new_user and new_pass:
                    if register_user(new_user, new_pass):
                        st.success("Account created! Please login.")
                    else:
                        st.error("Username already exists.")
                else:
                    st.error("Please fill all fields")

def render_dashboard():
    with st.sidebar:
        st.markdown(f"## 👤 {st.session_state.user}")
        st.markdown("---")
        menu = ["Syllabus Generator", "Lesson Creator", "Quiz Builder", "Resource Guide", "History"]
        choice = st.radio("Tools", menu, label_visibility="collapsed")
        st.markdown("---")
        if st.button("Logout", use_container_width=True):
            st.session_state.user = None
            st.session_state.page = "home"
            st.rerun()
            
        st.markdown("### Settings")
        language = st.selectbox("Output Language", ["English", "Spanish", "French", "German", "Hindi", "Mandarin"])

    st.title(f"🚀 {choice}")
    
    if choice == "History":
        st.markdown("### Your Generated Content")
        history = get_history(st.session_state.user)
        if not history:
            st.info("No history found. Generate something!")
        else:
            for item in reversed(history):
                with st.expander(f"{item['feature']}: {item['topic']} ({item['timestamp']})"):
                    st.markdown(item['content'])
        return

    # Generation Interface
    st.markdown(f"Generate a **{choice}** using AI.")
    
    col1, col2 = st.columns([3, 1])
    with col1:
        topic = st.text_input("Enter Topic / Subject", placeholder="e.g. Introduction to Quantum Physics")
    with col2:
        st.write("") # Spacer
        st.write("")
        generate_btn = st.button("Generate ✨", use_container_width=True)
    
    if generate_btn and topic:
        with st.spinner("Forging content..."):
            feature_map = {
                "Syllabus Generator": "syllabus",
                "Lesson Creator": "lesson",
                "Quiz Builder": "quiz",
                "Resource Guide": "resources"
            }
            prompt_type = feature_map[choice]
            content = generate_content(prompt_type, topic, language)
            
            if "Error" not in content:
                save_to_history(st.session_state.user, choice, topic, content)
            
            st.markdown("### Generated Result")
            st.markdown(content)


# --- Main App Logic ---
def main():
    init_db()
    load_css()
    
    if st.session_state.page == "home":
        render_home()
    elif st.session_state.page == "auth":
        render_auth()
    elif st.session_state.page == "dashboard":
        if st.session_state.user:
            render_dashboard()
        else:
            st.session_state.page = "auth"
            st.rerun()

if __name__ == "__main__":
    main()
