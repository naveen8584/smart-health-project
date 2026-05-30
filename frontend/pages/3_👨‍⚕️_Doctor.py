import streamlit as st
import requests
import pandas as pd
from PIL import Image
import io
import base64
import sys
from pathlib import Path

# Add parent directory to path to import utils
sys.path.append(str(Path(__file__).parent.parent))
from utils import API_URL, get_headers, view_report_dialog, show_report_viewer, apply_custom_css

# Apply custom styling
apply_custom_css()

# Check authentication
if "token" not in st.session_state or st.session_state.token is None:
    st.error("⚠️ Please login first")
    st.info("👈 Click on **Home** in the sidebar to login")
    st.stop()

if st.session_state.user["role"] != "doctor":
    st.error("Access denied. This page is for doctors only.")
    st.stop()

# Sidebar with user info and logout
st.sidebar.title(f"👤 {st.session_state.user['username']}")
st.sidebar.info(f"Role: **{st.session_state.user['role'].upper()}**")
st.sidebar.markdown("---")

if st.sidebar.button("🚪 Logout", use_container_width=True):
    st.session_state.token = None
    st.session_state.user = None
    if 'doctor_patients' in st.session_state:
        del st.session_state.doctor_patients
    if 'medicines' in st.session_state:
        del st.session_state.medicines
    st.rerun()

st.markdown('<div class="main-header">👨‍⚕️ Doctor Dashboard</div>', unsafe_allow_html=True)

# Show report viewer if a report is selected
show_report_viewer()

tab1, tab2, tab3 = st.tabs(["Patients", "Create Prescription", "Settings"])

with tab1:
    patients_response = requests.get(f"{API_URL}/doctor/patients", headers=get_headers())
    
    if patients_response.status_code == 200:
        patients = patients_response.json()
        
        if not patients:
            st.warning("No patients found in the system")
        else:
            patient_options = {f"{p['name']} (ID: {p['id']})": p['id'] for p in patients}
            
            selected_patient = st.selectbox("Select Patient", list(patient_options.keys()), key="doctor_patient_select")
            patient_id = patient_options[selected_patient]
            
            col1, col2 = st.columns(2)
            with col1:
                view_details = st.button("👁️ View Patient Details", use_container_width=True)
            with col2:
                get_analysis = st.button("🤖 Get AI Analysis", use_container_width=True)
            
            if view_details:
                response = requests.get(
                    f"{API_URL}/doctor/patients/{patient_id}",
                    headers=get_headers()
                )
                if response.status_code == 200:
                    data = response.json()
                    
                    st.subheader("Patient Information")
                    patient = data["patient"]
                    st.write(f"**Name:** {patient['name']}")
                    st.write(f"**Age:** {patient['age']}")
                    st.write(f"**Gender:** {patient['gender']}")
                    st.write(f"**Contact:** {patient['contact']}")
                    
                    st.subheader("Appointment History")
                    for apt in data["appointments"]:
                        st.write(f"- {apt['appointment_date']} | {apt['time_slot']} | Status: {apt['status']}")
                        if apt['notes']:
                            st.write(f"  Notes: {apt['notes']}")
                    
                    st.subheader("📄 Reports")
                    if data["reports"]:
                        for report in data["reports"]:
                            col1, col2 = st.columns([3, 1])
                            with col1:
                                st.write(f"**{report['report_type']}** - Uploaded: {report['uploaded_at'][:10]}")
                            with col2:
                                if st.button("👁️ View", key=f"view_report_{report['id']}", use_container_width=True):
                                    view_report_dialog(report['id'], f"{report['report_type']}.{report['file_type']}")
                                    st.rerun()
                    else:
                        st.info("No reports available")
                    
                    # Show prescriptions
                    st.subheader("💊 Prescriptions")
                    presc_response = requests.get(
                        f"{API_URL}/doctor/prescriptions/patient/{patient_id}",
                        headers=get_headers()
                    )
                    if presc_response.status_code == 200:
                        prescriptions = presc_response.json()
                        if prescriptions:
                            for presc in prescriptions:
                                with st.expander(f"💊 Prescription - {presc['created_at'][:10]}", expanded=False):
                                    if presc.get('diagnosis'):
                                        st.markdown(f"**🔍 Diagnosis:** {presc['diagnosis']}")
                                    
                                    st.markdown("**💊 Medicines:**")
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
                                        st.markdown(f"**📝 Notes:** {presc['notes']}")
                        else:
                            st.info("No prescriptions found")
            
            if get_analysis:
                with st.spinner("🤖 Analyzing patient data with AI... This may take a moment as we analyze medical reports..."):
                    response = requests.get(
                        f"{API_URL}/doctor/ai-analysis/{patient_id}",
                        headers=get_headers()
                    )
                    if response.status_code == 200:
                        data = response.json()
                        
                        # Main comprehensive analysis
                        st.markdown("""
                        <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                                    padding: 1.5rem; border-radius: 10px; color: white; margin: 1rem 0;">
                            <h3 style="margin: 0; color: white;">🤖 AI-Powered Medical Analysis</h3>
                            <p style="margin: 0.5rem 0 0 0; opacity: 0.9;">
                                Comprehensive analysis based on medical history and report imaging
                            </p>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        # Comprehensive analysis
                        st.markdown("### 📊 Comprehensive Medical Summary")
                        st.markdown(data["analysis"])
                        
                        # Individual report analyses
                        if data.get("report_analyses"):
                            st.markdown("---")
                            st.markdown("### 🔬 Individual Report Analyses")
                            st.info("AI has analyzed each medical report image/scan individually")
                            
                            for idx, analysis in enumerate(data["report_analyses"]):
                                with st.expander(f"📄 Report {idx + 1} Analysis", expanded=False):
                                    st.markdown(analysis)
                    else:
                        st.error("Failed to get AI analysis")
    else:
        st.error("Failed to load patients")

with tab2:
    col1, col2 = st.columns([3, 1])
    with col1:
        st.subheader("💊 Create Prescription")
    with col2:
        if st.button("🔄 Refresh", key="refresh_presc_patients"):
            if 'doctor_patients' in st.session_state:
                del st.session_state.doctor_patients
            st.rerun()
    
    # Use session state to avoid reloading
    if 'doctor_patients' not in st.session_state:
        patients_response = requests.get(f"{API_URL}/doctor/patients", headers=get_headers())
        if patients_response.status_code == 200:
            st.session_state.doctor_patients = patients_response.json()
        else:
            st.session_state.doctor_patients = []
    
    patients = st.session_state.doctor_patients
    
    if not patients:
        st.warning("No patients found")
    else:
        patient_options = {f"{p['name']} (ID: {p['id']})": p['id'] for p in patients}
        selected_patient_name = st.selectbox("Select Patient", list(patient_options.keys()), key="presc_patient")
        selected_patient_id = patient_options[selected_patient_name]
        
        # Optional: Link to appointment
        appointments_response = requests.get(
            f"{API_URL}/admin/appointments/patient/{selected_patient_id}",
            headers=get_headers()
        )
        
        appointment_id = None
        if appointments_response.status_code == 200:
            appointments = appointments_response.json()
            if appointments:
                appointment_options = {"None (General Prescription)": None}
                for apt in appointments:
                    apt_date = apt.get('appointment_date', 'Unknown')[:10]
                    apt_time = apt.get('time_slot', '')
                    appointment_options[f"{apt_date} | {apt_time}"] = apt['id']
                
                selected_appointment = st.selectbox("Link to Appointment (Optional)", list(appointment_options.keys()))
                appointment_id = appointment_options[selected_appointment]
        
        diagnosis = st.text_input("Diagnosis")
        notes = st.text_area("Additional Notes")
        
        st.subheader("Add Medicines")
        
        # Initialize session state for medicines
        if "medicines" not in st.session_state:
            st.session_state.medicines = []
        
        # Common medicines list
        common_medicines = [
            "Paracetamol", "Ibuprofen", "Amoxicillin", "Azithromycin", 
            "Ciprofloxacin", "Metformin", "Aspirin", "Omeprazole",
            "Cetirizine", "Ranitidine", "Dolo 650", "Crocin", "Other"
        ]
        
        with st.form("add_medicine_form"):
            col1, col2 = st.columns(2)
            with col1:
                medicine_name = st.selectbox("Medicine Name", common_medicines)
                if medicine_name == "Other":
                    medicine_name = st.text_input("Enter Medicine Name")
                dosage = st.text_input("Dosage (e.g., 500mg, 10ml)")
            
            with col2:
                frequency = st.selectbox("Frequency", [
                    "Once daily", "Twice daily", "Three times daily",
                    "Four times daily", "Every 6 hours", "Every 8 hours",
                    "As needed", "Before meals", "After meals"
                ])
                duration = st.text_input("Duration (e.g., 7 days, 2 weeks)")
            
            instructions = st.text_input("Special Instructions (Optional)")
            
            if st.form_submit_button("Add Medicine"):
                if medicine_name and dosage and frequency and duration:
                    st.session_state.medicines.append({
                        "medicine_name": medicine_name,
                        "dosage": dosage,
                        "frequency": frequency,
                        "duration": duration,
                        "instructions": instructions
                    })
                    st.success(f"Added {medicine_name}")
                else:
                    st.error("Please fill all required fields")
        
        # Display added medicines
        if st.session_state.medicines:
            st.subheader("Medicines Added")
            for idx, med in enumerate(st.session_state.medicines):
                col1, col2 = st.columns([4, 1])
                with col1:
                    st.write(f"{idx+1}. **{med['medicine_name']}** - {med['dosage']}")
                    st.write(f"   {med['frequency']}, {med['duration']}")
                    if med['instructions']:
                        st.write(f"   Instructions: {med['instructions']}")
                with col2:
                    if st.button("Remove", key=f"remove_{idx}"):
                        st.session_state.medicines.pop(idx)
                        st.rerun()
            
            # Submit prescription
            if st.button("Submit Prescription", type="primary"):
                if st.session_state.medicines:
                    prescription_data = {
                        "patient_id": selected_patient_id,
                        "appointment_id": appointment_id,
                        "medicines": st.session_state.medicines,
                        "diagnosis": diagnosis,
                        "notes": notes
                    }
                    
                    response = requests.post(
                        f"{API_URL}/doctor/prescriptions",
                        json=prescription_data,
                        headers=get_headers()
                    )
                    
                    if response.status_code == 200:
                        st.success("✅ Prescription created successfully!")
                        st.session_state.medicines = []  # Clear medicines
                        # Clear cached patients to refresh
                        if 'doctor_patients' in st.session_state:
                            del st.session_state.doctor_patients
                        st.rerun()
                    else:
                        st.error(f"Error: {response.text}")
                else:
                    st.error("Please add at least one medicine")
        else:
            st.info("No medicines added yet. Use the form above to add medicines.")

with tab3:
    from utils import change_password_form
    change_password_form()
