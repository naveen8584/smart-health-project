import streamlit as st
import requests
import sys
from pathlib import Path

# Add parent directory to path to import utils
sys.path.append(str(Path(__file__).parent.parent))
from utils import API_URL, apply_custom_css

# Apply custom styling
apply_custom_css()

# Initialize session state
if "token" not in st.session_state:
    st.session_state.token = None
if "user" not in st.session_state:
    st.session_state.user = None

def get_headers():
    if st.session_state.token:
        return {"Authorization": f"Bearer {st.session_state.token}"}
    return {}

def login(username, password):
    try:
        response = requests.post(
            f"{API_URL}/auth/login",
            params={"username": username, "password": password}
        )
        if response.status_code == 200:
            data = response.json()
            st.session_state.token = data["access_token"]
            
            # Get user info
            user_response = requests.get(
                f"{API_URL}/auth/me",
                headers=get_headers()
            )
            if user_response.status_code == 200:
                st.session_state.user = user_response.json()
                return True
            else:
                st.error(f"Failed to fetch user info: {user_response.text}")
                st.session_state.token = None
                return False
        return False
    except Exception as e:
        st.error(f"Login error: {str(e)}")
        return False

def logout():
    st.session_state.token = None
    st.session_state.user = None
    # Clear all cached data
    for key in list(st.session_state.keys()):
        if key not in ['token', 'user']:
            del st.session_state[key]

def register_user(username, email, password, role="admin"):
    response = requests.post(
        f"{API_URL}/auth/register",
        json={
            "username": username,
            "email": email,
            "password": password,
            "role": role
        }
    )
    return response

# Main content
if st.session_state.token is None:
    # Login/Register Page
    st.markdown('<div class="main-header">🏥 Smart Hospital Management System</div>', unsafe_allow_html=True)
    
    # Welcome message
    st.markdown("""
    <div style="text-align: center; padding: 2rem 0;">
        <p style="font-size: 1.2rem; color: #666;">
            Welcome to Smart Hospital - A comprehensive healthcare management platform
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    tab1, tab2 = st.tabs(["🔐 Login", "📝 Register"])
    
    with tab1:
        st.markdown("### 🔐 Login to Your Account")
        st.markdown("---")
        
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            username = st.text_input("👤 Username", key="login_username", placeholder="Enter your username")
            password = st.text_input("🔒 Password", type="password", key="login_password", placeholder="Enter your password")
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            if st.button("🚀 Login", type="primary", use_container_width=True):
                if not username or not password:
                    st.error("❌ Please enter both username and password")
                else:
                    with st.spinner("Authenticating..."):
                        if login(username, password):
                            st.success("✅ Login successful! Redirecting...")
                            st.balloons()
                            st.rerun()
                        else:
                            st.error("❌ Invalid credentials. Please try again.")
    
    with tab2:
        st.markdown("### 📝 Register New Account")
        st.markdown("---")
        
        st.info("ℹ️ **Note:** The first user will automatically become an administrator. After that, only admins can create new users.")
        
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            reg_username = st.text_input("👤 Username", key="reg_username", placeholder="Choose a username")
            reg_email = st.text_input("📧 Email", key="reg_email", placeholder="your.email@example.com")
            reg_password = st.text_input("🔒 Password", type="password", key="reg_password", placeholder="Choose a strong password")
            reg_confirm_password = st.text_input("🔒 Confirm Password", type="password", key="reg_confirm", placeholder="Re-enter your password")
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            if st.button("📝 Register", type="primary", use_container_width=True):
                if not reg_username or not reg_email or not reg_password:
                    st.error("❌ All fields are required")
                elif reg_password != reg_confirm_password:
                    st.error("❌ Passwords do not match")
                elif len(reg_password) < 8:
                    st.error("❌ Password must be at least 8 characters long")
                else:
                    with st.spinner("Creating account..."):
                        response = register_user(reg_username, reg_email, reg_password)
                        if response.status_code == 200:
                            st.success("✅ Registration successful! You can now login as admin.")
                            st.balloons()
                        else:
                            error_detail = response.json().get("detail", "Registration failed")
                            st.error(f"❌ {error_detail}")
else:
    # User is logged in - Dashboard Navigation Page
    if st.session_state.user is None:
        st.error("⚠️ Session expired or user data not loaded. Please login again.")
        if st.button("🔄 Logout and Retry"):
            logout()
            st.rerun()
    else:
        # Sidebar info
        st.sidebar.success(f"✅ Logged in as: **{st.session_state.user['username']}**")
        st.sidebar.info(f"👤 Role: **{st.session_state.user['role'].upper()}**")
        st.sidebar.markdown("---")
        
        if st.sidebar.button("🚪 Logout", use_container_width=True):
            logout()
            st.success("✅ Logged out successfully!")
            st.rerun()
        
        role = st.session_state.user['role']
        
        # Show welcome dashboard
        st.markdown('<div class="main-header">🏥 Smart Hospital Dashboard</div>', unsafe_allow_html=True)
        
        # Welcome card
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                    padding: 2rem; border-radius: 15px; color: white; margin: 2rem 0;">
            <h2 style="margin: 0; color: white;">👋 Welcome back, {st.session_state.user['username']}!</h2>
            <p style="margin: 0.5rem 0 0 0; font-size: 1.1rem; opacity: 0.9;">
                You are logged in as <strong>{role.upper()}</strong>
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Navigation cards
        if role == "admin":
            st.markdown("### 🎯 Quick Navigation")
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("""
                <div class="info-card">
                    <h3>🏥 Admin Dashboard</h3>
                    <p>Access your administrative panel to manage the hospital system</p>
                    <ul>
                        <li>✅ Create doctors and patients</li>
                        <li>✅ Schedule appointments</li>
                        <li>✅ Upload medical reports</li>
                        <li>✅ System management</li>
                    </ul>
                </div>
                """, unsafe_allow_html=True)
            
            with col2:
                st.markdown("""
                <div style="background-color: #ffffff; padding: 2rem; border-radius: 10px; 
                            border-left: 5px solid #2196f3; height: 100%; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
                    <h3 style="color: #1976d2;">📍 How to Navigate</h3>
                    <p style="font-size: 1.1rem; margin: 1rem 0; color: #333;">
                        👈 Click on <strong>🏥 Admin</strong> in the sidebar to access your dashboard
                    </p>
                    <p style="color: #666; margin-top: 1rem;">
                        All administrative features are available in the Admin section
                    </p>
                </div>
                """, unsafe_allow_html=True)
                
        elif role == "doctor":
            st.markdown("### 🎯 Quick Navigation")
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("""
                <div class="info-card">
                    <h3>👨‍⚕️ Doctor Dashboard</h3>
                    <p>Access your medical practice tools and patient management</p>
                    <ul>
                        <li>✅ View patient details</li>
                        <li>✅ Create prescriptions</li>
                        <li>✅ AI-powered analysis</li>
                        <li>✅ Medical history review</li>
                    </ul>
                </div>
                """, unsafe_allow_html=True)
            
            with col2:
                st.markdown("""
                <div style="background-color: #ffffff; padding: 2rem; border-radius: 10px; 
                            border-left: 5px solid #4caf50; height: 100%; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
                    <h3 style="color: #2e7d32;">📍 How to Navigate</h3>
                    <p style="font-size: 1.1rem; margin: 1rem 0; color: #333;">
                        👈 Click on <strong>👨‍⚕️ Doctor</strong> in the sidebar to access your dashboard
                    </p>
                    <p style="color: #666; margin-top: 1rem;">
                        All medical tools and patient records are available in the Doctor section
                    </p>
                </div>
                """, unsafe_allow_html=True)
                
        elif role == "patient":
            st.markdown("### 🎯 Quick Navigation")
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("""
                <div class="info-card">
                    <h3>👤 Patient Dashboard</h3>
                    <p>Access your personal health records and information</p>
                    <ul>
                        <li>✅ View medical records</li>
                        <li>✅ Check appointments</li>
                        <li>✅ View prescriptions</li>
                        <li>✅ AI health summary</li>
                    </ul>
                </div>
                """, unsafe_allow_html=True)
            
            with col2:
                st.markdown("""
                <div style="background-color: #ffffff; padding: 2rem; border-radius: 10px; 
                            border-left: 5px solid #ff9800; height: 100%; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
                    <h3 style="color: #e65100;">📍 How to Navigate</h3>
                    <p style="font-size: 1.1rem; margin: 1rem 0; color: #333;">
                        👈 Click on <strong>👤 Patient</strong> in the sidebar to access your dashboard
                    </p>
                    <p style="color: #666; margin-top: 1rem;">
                        All your health records and appointments are available in the Patient section
                    </p>
                </div>
                """, unsafe_allow_html=True)
