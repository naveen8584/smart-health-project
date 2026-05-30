import streamlit as st
import requests
import sys
from pathlib import Path

# Add parent directory to path to import utils
sys.path.append(str(Path(__file__).parent.parent))
from utils import API_URL, get_headers, apply_custom_css, change_password_form

# Apply custom styling
apply_custom_css()

# Check authentication
if "token" not in st.session_state or st.session_state.token is None:
    st.error("⚠️ Please login first")
    st.info("👈 Click on **Home** in the sidebar to login")
    st.stop()

if st.session_state.user["role"] != "admin":
    st.error("Access denied. This page is for administrators only.")
    st.stop()

# Sidebar with user info and logout
st.sidebar.title(f"👤 {st.session_state.user['username']}")
st.sidebar.info(f"Role: **{st.session_state.user['role'].upper()}**")
st.sidebar.markdown("---")

if st.sidebar.button("🚪 Logout", use_container_width=True):
    st.session_state.token = None
    st.session_state.user = None
    st.rerun()

st.markdown('<div class="main-header">🏥 Admin Dashboard</div>', unsafe_allow_html=True)

tab1, tab2, tab3, tab4, tab5 = st.tabs(["Create Doctor", "Create Patient", "Schedule Appointment", "Upload Report", "Settings"])

with tab1:
    st.subheader("Create New Doctor")
    st.info("A temporary password will be auto-generated and sent to the doctor's email.")
    
    # Define available time slots
    available_slots = [
        "08:00-09:00", "09:00-10:00", "10:00-11:00", "11:00-12:00",
        "12:00-13:00", "13:00-14:00", "14:00-15:00", "15:00-16:00",
        "16:00-17:00", "17:00-18:00", "18:00-19:00", "19:00-20:00"
    ]
    
    with st.form("doctor_form"):
        username = st.text_input("Username")
        email = st.text_input("Email")
        name = st.text_input("Full Name")
        specialization = st.text_input("Specialization")
        
        st.markdown("**Select Available Time Slots:**")
        st.caption("Choose the time slots when this doctor is available for appointments")
        
        # Create checkboxes in a grid layout
        selected_slots = []
        
        # Morning slots (8 AM - 12 PM)
        st.markdown("**🌅 Morning Slots**")
        cols = st.columns(4)
        for idx, slot in enumerate(available_slots[:4]):
            with cols[idx % 4]:
                if st.checkbox(slot, key=f"morning_{idx}"):
                    selected_slots.append(slot)
        
        # Afternoon slots (12 PM - 4 PM)
        st.markdown("**☀️ Afternoon Slots**")
        cols = st.columns(4)
        for idx, slot in enumerate(available_slots[4:8]):
            with cols[idx % 4]:
                if st.checkbox(slot, key=f"afternoon_{idx}"):
                    selected_slots.append(slot)
        
        # Evening slots (4 PM - 8 PM)
        st.markdown("**🌆 Evening Slots**")
        cols = st.columns(4)
        for idx, slot in enumerate(available_slots[8:12]):
            with cols[idx % 4]:
                if st.checkbox(slot, key=f"evening_{idx}"):
                    selected_slots.append(slot)
        
        if st.form_submit_button("Create Doctor"):
            if not selected_slots:
                st.error("Please select at least one time slot")
            elif not username or not email or not name or not specialization:
                st.error("Please fill all required fields")
            else:
                data = {
                    "username": username,
                    "email": email,
                    "name": name,
                    "specialization": specialization,
                    "available_time_slots": selected_slots
                }
                response = requests.post(
                    f"{API_URL}/admin/doctors",
                    json=data,
                    headers=get_headers()
                )
                if response.status_code == 200:
                    st.success("✅ Doctor created successfully! Login credentials have been sent to their email.")
                else:
                    st.error(f"Error: {response.text}")

with tab2:
    st.subheader("Create New Patient")
    st.info("A temporary password will be auto-generated and sent to the patient's email.")
    with st.form("patient_form"):
        username = st.text_input("Username", key="p_username")
        email = st.text_input("Email", key="p_email")
        name = st.text_input("Full Name", key="p_name")
        age = st.number_input("Age", min_value=0, max_value=120)
        gender = st.selectbox("Gender", ["Male", "Female", "Other"])
        contact = st.text_input("Contact")
        address = st.text_area("Address")
        
        if st.form_submit_button("Create Patient"):
            data = {
                "username": username,
                "email": email,
                "name": name,
                "age": age,
                "gender": gender,
                "contact": contact,
                "address": address
            }
            response = requests.post(
                f"{API_URL}/admin/patients",
                json=data,
                headers=get_headers()
            )
            if response.status_code == 200:
                st.success("✅ Patient created successfully! Login credentials have been sent to their email.")
            else:
                st.error(f"Error: {response.text}")

with tab3:
    st.subheader("Schedule Appointment")
    
    # Get patients and doctors
    patients_response = requests.get(f"{API_URL}/admin/patients", headers=get_headers())
    doctors_response = requests.get(f"{API_URL}/admin/doctors", headers=get_headers())
    
    if patients_response.status_code == 200 and doctors_response.status_code == 200:
        patients = patients_response.json()
        doctors = doctors_response.json()
        
        if not patients:
            st.warning("No patients found. Please create a patient first.")
        elif not doctors:
            st.warning("No doctors found. Please create a doctor first.")
        else:
            # Create doctor mapping with full data
            doctor_map = {f"{d['name']} - {d['specialization']}": d for d in doctors}
            patient_options = {f"{p['name']} (ID: {p['id']})": p['id'] for p in patients}
            
            # Doctor selection outside form to trigger time slot update
            selected_doctor_name = st.selectbox("Select Doctor", list(doctor_map.keys()))
            selected_doctor = doctor_map[selected_doctor_name]
            
            # Display doctor's available time slots
            st.info(f"**Available Time Slots for {selected_doctor['name']}:**")
            time_slots = selected_doctor.get('available_time_slots', [])
            
            if not time_slots:
                st.warning("This doctor has no available time slots configured.")
            else:
                st.write(", ".join(time_slots))
            
            with st.form("appointment_form"):
                selected_patient = st.selectbox("Select Patient", list(patient_options.keys()))
                appointment_date = st.date_input("Appointment Date")
                
                # Time slot dropdown from doctor's available slots
                if time_slots:
                    time_slot = st.selectbox("Select Time Slot", time_slots)
                else:
                    time_slot = st.text_input("Time Slot (e.g., 09:00-10:00)", "09:00-10:00")
                
                notes = st.text_area("Notes")
                
                if st.form_submit_button("Schedule Appointment"):
                    # Extract time from time slot for appointment_time
                    appointment_time = time_slot.split("-")[0] if "-" in time_slot else "09:00"
                    
                    data = {
                        "patient_id": patient_options[selected_patient],
                        "doctor_id": selected_doctor['id'],
                        "appointment_date": f"{appointment_date}T{appointment_time}:00",
                        "time_slot": time_slot,
                        "notes": notes
                    }
                    response = requests.post(
                        f"{API_URL}/admin/appointments",
                        json=data,
                        headers=get_headers()
                    )
                    if response.status_code == 200:
                        st.success("✅ Appointment scheduled successfully!")
                    else:
                        st.error(f"Error: {response.text}")

with tab4:
    st.subheader("Upload Report")
    
    patients_response = requests.get(f"{API_URL}/admin/patients", headers=get_headers())
    if patients_response.status_code == 200:
        patients = patients_response.json()
        
        if not patients:
            st.warning("No patients found. Please create a patient first.")
        else:
            patient_options = {f"{p['name']} (ID: {p['id']})": p['id'] for p in patients}
            selected_patient_name = st.selectbox("Select Patient", list(patient_options.keys()), key="report_patient")
            selected_patient_id = patient_options[selected_patient_name]
            
            # Fetch appointments for selected patient
            appointments_response = requests.get(
                f"{API_URL}/admin/appointments/patient/{selected_patient_id}",
                headers=get_headers()
            )
            
            report_type = st.selectbox("Report Type", ["Lab Report", "Imaging", "Prescription", "Other"])
            
            # Show appointment selection if appointments exist
            appointment_id = None
            if appointments_response.status_code == 200:
                appointments = appointments_response.json()
                if appointments:
                    st.info(f"Found {len(appointments)} appointment(s) for this patient")
                    appointment_options = {
                        "None (General Report)": None
                    }
                    for apt in appointments:
                        apt_date = apt.get('appointment_date', 'Unknown date')
                        apt_time = apt.get('time_slot', '')
                        apt_status = apt.get('status', 'unknown')
                        appointment_options[f"{apt_date} | {apt_time} | Status: {apt_status}"] = apt['id']
                    
                    selected_appointment = st.selectbox(
                        "Associate with Appointment (Optional)",
                        list(appointment_options.keys())
                    )
                    appointment_id = appointment_options[selected_appointment]
                else:
                    st.info("No appointments found for this patient. Report will be uploaded as general.")
            
            uploaded_file = st.file_uploader("Choose file", type=["pdf", "png", "jpg", "jpeg"])
            
            if st.button("Upload Report"):
                if uploaded_file:
                    files = {"file": uploaded_file}
                    data = {
                        "patient_id": selected_patient_id,
                        "report_type": report_type
                    }
                    if appointment_id:
                        data["appointment_id"] = appointment_id
                    
                    response = requests.post(
                        f"{API_URL}/admin/reports/upload",
                        params=data,
                        files=files,
                        headers=get_headers()
                    )
                    if response.status_code == 200:
                        st.success("✅ Report uploaded successfully!")
                    else:
                        st.error(f"Error: {response.text}")
                else:
                    st.error("Please select a file to upload")

with tab5:
    change_password_form()
