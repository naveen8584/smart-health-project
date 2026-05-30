"""
Smart Hospital Management System
Main entry point for the application
"""
import streamlit as st

# Page configuration
st.set_page_config(
    page_title="Smart Hospital",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if "token" not in st.session_state:
    st.session_state.token = None
if "user" not in st.session_state:
    st.session_state.user = None

# Redirect message
st.markdown("""
# 🏥 Smart Hospital Management System

Welcome! Please use the sidebar to navigate:

- **🏠 Home** - Login and Dashboard
- **🏥 Admin** - Administrative functions (Admin only)
- **👨‍⚕️ Doctor** - Medical practice tools (Doctor only)  
- **👤 Patient** - Personal health records (Patient only)

👈 Click on **🏠 Home** in the sidebar to get started!
""")

st.info("This is the main entry point. Please navigate using the sidebar.")
