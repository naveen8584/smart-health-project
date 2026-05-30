import streamlit as st
import requests
import pandas as pd
from PIL import Image
import io
import sys
from pathlib import Path

# Add parent directory to path to import utils
sys.path.append(str(Path(__file__).parent.parent))
from utils import API_URL, get_headers, view_report_dialog, show_report_viewer, apply_custom_css, change_password_form

# Apply custom styling
apply_custom_css()

# Check authentication
if "token" not in st.session_state or st.session_state.token is None:
    st.error("⚠️ Please login first")
    st.info("👈 Click on **Home** in the sidebar to login")
    st.stop()

if st.session_state.user["role"] != "patient":
    st.error("Access denied. This page is for patients only.")
    st.stop()

# Sidebar with user info and logout
st.sidebar.title(f"👤 {st.session_state.user['username']}")
st.sidebar.info(f"Role: **{st.session_state.user['role'].upper()}**")
st.sidebar.markdown("---")

if st.sidebar.button("🚪 Logout", use_container_width=True):
    st.session_state.token = None
    st.session_state.user = None
    st.rerun()

st.markdown('<div class="main-header">👤 Patient Dashboard</div>', unsafe_allow_html=True)

# Show report viewer if a report is selected
show_report_viewer()

tab1, tab2 = st.tabs(["My Records", "Settings"])

with tab1:
    response = requests.get(
        f"{API_URL}/patient/dashboard",
        headers=get_headers()
    )

    if response.status_code == 200:
        data = response.json()
        
        st.subheader("My Information")
        patient = data["patient"]
        st.write(f"**Name:** {patient['name']}")
        st.write(f"**Age:** {patient['age']}")
        st.write(f"**Gender:** {patient['gender']}")
        
        st.subheader("My Appointments")
        for apt in data["appointments"]:
            st.write(f"- {apt['appointment_date']} | {apt['time_slot']} | Status: {apt['status']}")
        
        st.subheader("📄 My Reports")
        if data["reports"]:
            for report in data["reports"]:
                col1, col2 = st.columns([3, 1])
                with col1:
                    st.write(f"**{report['report_type']}** - Uploaded: {report['uploaded_at'][:10]}")
                with col2:
                    if st.button("👁️ View", key=f"view_patient_report_{report['id']}", use_container_width=True):
                        view_report_dialog(report['id'], f"{report['report_type']}.{report['file_type']}")
                        st.rerun()
        else:
            st.info("No reports available")
        
        # Show prescriptions
        st.subheader("💊 My Prescriptions")
        patient_id = data["patient"]["id"]
        presc_response = requests.get(
            f"{API_URL}/prescriptions/patient/{patient_id}",
            headers=get_headers()
        )
        if presc_response.status_code == 200:
            prescriptions = presc_response.json()
            if prescriptions:
                for presc in prescriptions:
                    with st.expander(f"💊 {presc['created_at'][:10]} - Dr. {presc.get('doctor_name', 'Unknown')}", expanded=False):
                        if presc.get('diagnosis'):
                            st.markdown(f"**🔍 Diagnosis:** {presc['diagnosis']}")
                        
                        st.markdown("**💊 Prescribed Medicines:**")
                        medicines_data = []
                        for med in presc['medicines']:
                            medicines_data.append({
                                "Medicine": med['medicine_name'],
                                "Dosage": med['dosage'],
                                "Frequency": med['frequency'],
                                "Duration": med['duration'],
                                "Instructions": med.get('instructions', '-')
                            })
                        df = pd.DataFrame(medicines_data)
                        st.table(df)
                        
                        if presc.get('notes'):
                            st.markdown(f"**📝 Doctor's Notes:** {presc['notes']}")
            else:
                st.info("No prescriptions found")
        
        if st.button("Get AI Summary"):
            summary_response = requests.get(
                f"{API_URL}/patient/ai-summary",
                headers=get_headers()
            )
            if summary_response.status_code == 200:
                summary_data = summary_response.json()
                st.subheader("AI-Generated Health Summary")
                st.write(summary_data["summary"])

with tab2:
    change_password_form()
