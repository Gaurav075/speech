import streamlit as st
from utils import transcribe_audio, generate_content
from supabase import create_client, Client

# --- PAGE CONFIGURATION ---
st.set_page_config(page_title="CreatorEngine AI", layout="wide", page_icon="🎙️")

# --- SESSION STATE INITIALIZATION ---
if "generated_content" not in st.session_state:
    st.session_state.generated_content = None
    st.session_state.raw_transcript = None

# --- DATABASE CONNECTION ---
@st.cache_resource
def init_connection():
    url = st.secrets["SUPABASE_URL"]
    key = st.secrets["SUPABASE_KEY"]
    return create_client(url, key)

supabase: Client = init_connection()

# --- USER AUTHENTICATION & DATABASE SIDEBAR ---
with st.sidebar:
    st.markdown("### 🔐 Creator Account")
    user_email = st.text_input("Enter Email to Access Dashboard", placeholder="you@example.com")
    
    if user_email:
        st.success(f"Active Session: {user_email}")
        
        # Fetch their saved history from PostgreSQL
        st.markdown("---")
        st.markdown("### 📚 Your Saved Library")
        
        try:
            response = supabase.table("saved_assets").select("*").eq("user_email", user_email).order("created_at", desc=True).execute()
            
            if response.data:
                for item in response.data:
                    # Format the timestamp
                    date_saved = item['created_at'][:10]
                    with st.expander(f"Saved on {date_saved}"):
                        st.markdown(item['generated_content'])
            else:
                st.info("No saved content yet. Generate and save your first asset!")
        except Exception as e:
            st.error(f"Supabase Error: {e}")
    else:
        st.warning("Please authenticate with an email to save and view your content.")

# --- PREMIUM HERO BANNER ---
st.markdown("""
    <div style="background-color: #1e293b; padding: 24px; border-radius: 12px; margin-bottom: 25px; border-left: 6px solid #32CD32; box-shadow: 0 4px 6px -1px rgb(0 0 0 / 0.1);">
        <h1 style="color: #ffffff; margin: 0; font-family: sans-serif; font-size: 32px; font-weight: 700;">🎙️ CreatorEngine AI</h1>
        <p style="color: #94a3b8; margin: 8px 0 0 0; font-size: 15px; line-height: 1.5;">Transform raw podcast audio tracks into high-converting LinkedIn posts, contextual Reel captions, and precise YouTube chapter timestamps instantly.</p>
    </div>
""", unsafe_allow_html=True)

# --- DASHBOARD WORKSPACE GRID ---
col_config, col_upload = st.columns([1, 2], gap="large")

with col_config:
    st.markdown("### ⚙️ Engine Control")
    api_key = st.text_input("Groq API Key", type="password", placeholder="gsk_...")
    
    models = ["llama-3.3-70b-versatile", "llama-3.1-8b-instant"]
    model = st.selectbox("LLM Core Model", models)
    
    st.markdown("---")
    st.caption("⚡ Core Architecture Engineered by Gaurav Gupta")

with col_upload:
    st.markdown("### 📂 Media Ingestion")
    uploaded_audio = st.file_uploader(
        "Drop your audio or video file sequence here", 
        type=['m4a', 'mp3', 'webm', 'mp4', 'wav'], 
        accept_multiple_files=False
    )

st.markdown("---")

# --- AI PROMPT TUNING ---
st.markdown("### 🧠 AI Content Strategy Prompt")
default_prompt = """Based on the transcript below, generate three distinct assets. Separate them clearly using markdown headers (##):

## 1. YouTube Chapters
Provide precise timestamps and catchy titles for the main topics discussed.

## 2. LinkedIn Post
Write an engaging, professional post focused on software engineering career advice and insights extracted from the episode. Include a strong hook, actionable bullet points, and relevant tech hashtags.

## 3. Instagram Reel Caption
Give me a short, punchy caption for a 60-second highlight clip of the best moment, including 5-7 SDE/Tech hashtags."""

custom_prompt = st.text_area("Refine generation prompt specifications:", value=default_prompt, height=220)

# --- MAIN EXECUTION PIPELINE ---
if st.button("🚀 Execute Content Pipeline", use_container_width=True):
    if not uploaded_audio:
        st.error("Operation halted: Please upload a valid media file.")
    elif not api_key:
        st.error("Operation halted: Active Groq API Key required.")
    else:
        # Step 1: Execute speech-to-text pipeline
        with st.spinner("🎙️ Extracting vocal frequencies via Whisper-Large-V3..."):
            transcript = transcribe_audio(api_key, uploaded_audio)
            # Save to persistent memory
            st.session_state.raw_transcript = transcript.text
            
        # Step 2: Pass full text to LLM inference core
        with st.spinner("🧠 Synthesizing social text channels..."):
            generated_output = generate_content(api_key, transcript.text, model, custom_prompt)
            # Save to persistent memory
            st.session_state.generated_content = generated_output

# --- SEGMENTED OUTPUT DISPLAY (MOVED OUTSIDE THE BUTTON) ---
# This ensures the UI and Save button stay visible even after a page refresh
if st.session_state.generated_content:
    st.success("🎉 Asset Generation Complete!")
    
    tab1, tab2 = st.tabs(["🎯 Production Ready Deliverables", "📝 Raw Transcribed Output"])
    
    with tab1:
        st.markdown("### Generated Channel Assets")
        st.info("Copy the compiled output below straight into your publishing suite.")
        st.markdown(st.session_state.generated_content)
        
        # --- POSTGRESQL SAVE OPERATION ---
        if user_email:
            if st.button("💾 Save to Secure Dashboard", type="primary"):
                try:
                    data, count = supabase.table("saved_assets").insert({
                        "user_email": user_email,
                        "raw_transcript": st.session_state.raw_transcript,
                        "generated_content": st.session_state.generated_content
                    }).execute()
                    st.success("Successfully written to PostgreSQL cloud storage!")
                except Exception as e:
                    st.error(f"Failed to save to database. Error: {e}")
        
    with tab2:
        st.markdown("### Full Extracted Speech Block")
        st.text_area("Complete Transcript Log", value=st.session_state.raw_transcript, height=350)