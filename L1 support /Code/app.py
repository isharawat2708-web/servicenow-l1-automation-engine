import streamlit as st
import requests

# 1. Page Configuration
st.set_page_config(
    page_title="ServiceNow L1 AI Router",
    page_icon="🤖",
    layout="centered"
)

# 2. UI Header & Styling
st.title("🤖 ServiceNow L1 Automation Dashboard")
st.markdown("""
This intelligent portal utilizes a custom-trained Natural Language Processing (NLP) 
classifier to automatically parse raw, messy IT support descriptions and instantly route them 
to the correct engineering assignment group.
""")
st.write("---")

# 3. User Input Section
st.subheader("📋 Log New Incident")
user_description = st.text_area(
    "Enter raw ticket description (greetings, signatures, and typos are automatically handled by the backend pipeline):",
    placeholder="e.g., Hi Team, my outlook app keeps crashing whenever I try to open a shared calendar. Thanks, Rohit...",
    height=150
)

# 4. Action Button & Integration Logic
if st.button("🚀 Predict Routing Group", use_container_width=True):
    if not user_description.strip():
        st.warning("⚠️ Please enter a ticket description before running the prediction engine.")
    else:
        with st.spinner("Analyzing text patterns and querying ML microservice..."):
            try:
                # The FastAPI URL running in your other terminal tab
                api_url = "ttp://api-service:8000/predict"
                
                # Payload matching our FastAPI Pydantic schema
                payload = {"description": user_description}
                
                # Make the live HTTP POST request
                response = requests.post(api_url, json=payload, timeout=5)
                
                if response.status_code == 200:
                    result = response.json()
                    assigned_group = result.get("predicted_assignment_group")
                    
                    # Display the successful prediction in a prominent UI banner
                    st.success("✅ Analysis Complete!")
                    st.metric(
                        label="🎯 Recommended Assignment Group", 
                        value=assigned_group
                    )
                    
                    # Decorative contextual sub-info
                    st.toast(f"Ticket routed successfully to {assigned_group}!", icon="🎯")
                else:
                    st.error(f"❌ Backend Error: Received status code {response.status_code}")
                    
            except requests.exceptions.ConnectionError:
                st.error("❌ Connection Refused! Is your FastAPI server still running on http://127.0.0.1:8000?")
