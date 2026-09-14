import streamlit as st
import os
import re
import pdfplumber
import plotly.graph_objects as go
import pandas as pd
from dotenv import load_dotenv
from google import genai

# 1. Page Configuration
st.set_page_config(page_title="AI Career Catalyst", layout="wide")

st.markdown("""
    <style>
    .main { background-color: #0e1117; color: white; }
    .stButton>button { 
        width: 100%; background-color: #007bff; color: white; 
        font-weight: bold; border-radius: 8px; height: 3em;
    }
    </style>
    """, unsafe_allow_html=True)

# 2. Header & API Setup
st.title("🚀 AI Career Catalyst")
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if api_key:
    st.success("✅ Brain Connected (API Key Loaded)")
else:
    st.error("⚠️ API Key not found!")

st.markdown("---")

# 3. Two-Column Layout
col1, col2 = st.columns([1, 1.2], gap="large")

with col1:
    st.header("📤 Input Center")
    uploaded_files = st.file_uploader("Upload Resumes (PDF)", type="pdf", accept_multiple_files=True)
    jd = st.text_area("Target Job Description", height=250)
    analyze_btn = st.button("Generate Bulk Intelligence Report")

with col2:
    st.header("📊 Intelligence Report")
    
    if analyze_btn and uploaded_files and jd:
        results_list = []
        
        # 1. Loop and Analyze
        for file in uploaded_files:
            with st.spinner(f"Analyzing {file.name}..."):
                try:
                    with pdfplumber.open(file) as pdf:
                        resume_text = "".join([page.extract_text() for page in pdf.pages])
                    
                    client = genai.Client(api_key=api_key)
                    prompt = f"Analyze {file.name} against the JD. Start with 'SCORE: X' (1-10). Resume: {resume_text} JD: {jd}"
                    response = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
                    ai_output = response.text

                    # Extraction logic
                    score_match = re.search(r"SCORE:\s*(\d+)", ai_output)
                    raw_score = int(score_match.group(1)) if score_match else 5
                    dynamic_score = raw_score // 10 if raw_score > 10 else raw_score
                    
                    results_list.append({
                        "name": file.name,
                        "score": dynamic_score,
                        "output": ai_output,
                        "chance": "High" if dynamic_score >= 8 else "Moderate" if dynamic_score >= 5 else "Low"
                    })
                except Exception as e:
                    st.error(f"Error: {e}")

        # 2. UI Branching Logic
        if len(results_list) == 1:
            # --- NORMAL CHAT FORM REPORT (Single Upload) ---
            data = results_list[0]
            
            m1, m2 = st.columns(2)
            m1.metric("Match Score", f"{data['score']}/10")
            m2.metric("Hiring Chance", data['chance'])

            # Gauge Chart for single user visual impact
            fig = go.Figure(go.Indicator(
                mode = "gauge+number", value = data['score'],
                gauge = {'axis': {'range': [0, 10]}, 'bar': {'color': "#007bff"}}
            ))
            fig.update_layout(height=250, paper_bgcolor='rgba(0,0,0,0)', font={'color': "white"})
            st.plotly_chart(fig, use_container_width=True)

            with st.expander("🔍 View Detailed Feedback"):
                st.write(data['output'])

        elif len(results_list) > 1:
            # --- BULK COMPARISON REPORT (Multiple Uploads) ---
            st.subheader("🏁 Candidate Leaderboard")
            df = pd.DataFrame(results_list)[["name", "score", "chance"]]
            df.columns = ["Candidate Name", "Score /10", "Hiring Chance"]
            
            # Show the table sorted by highest score first
            st.table(df.sort_values(by="Score /10", ascending=False))

            # Bulk Download for Excel
            csv = df.to_csv(index=False, quoting=1).encode('utf-8')
            st.download_button("📥 Download Comparison Report", csv, "bulk_report.csv", "text/csv")
            
            for res in results_list:
                with st.expander(f"Analysis for {res['name']}"):
                    st.write(res['output'])
    else:
        st.info("Upload resumes to see the analysis.")