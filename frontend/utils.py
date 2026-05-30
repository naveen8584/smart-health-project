import streamlit as st
import requests
from PIL import Image
import io
import base64

API_URL = "http://localhost:8000"

def get_headers():
    if st.session_state.token:
        return {"Authorization": f"Bearer {st.session_state.token}"}
    return {}

def apply_custom_css():
    """Apply custom CSS styling"""
    st.markdown("""
    <style>
        .main-header {
            font-size: 2.5rem;
            font-weight: bold;
            color: #1f77b4;
            text-align: center;
            padding: 1rem 0;
            border-bottom: 3px solid #1f77b4;
            margin-bottom: 2rem;
        }
        .info-card {
            background-color: #ffffff;
            padding: 1.5rem;
            border-radius: 10px;
            border-left: 5px solid #1f77b4;
            margin: 1rem 0;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            color: #333333;
        }
        .info-card h3 {
            color: #1f77b4;
            margin-top: 0;
        }
        .info-card p, .info-card ul, .info-card li {
            color: #333333;
        }
        .success-card {
            background-color: #d4edda;
            padding: 1rem;
            border-radius: 10px;
            border-left: 5px solid #28a745;
            margin: 1rem 0;
            color: #155724;
        }
        .warning-card {
            background-color: #fff3cd;
            padding: 1rem;
            border-radius: 10px;
            border-left: 5px solid #ffc107;
            margin: 1rem 0;
            color: #856404;
        }
        .stButton>button {
            border-radius: 20px;
            padding: 0.5rem 2rem;
            font-weight: bold;
        }
        .stTabs [data-baseweb="tab-list"] {
            gap: 2rem;
        }
        .stTabs [data-baseweb="tab"] {
            padding: 1rem 2rem;
            font-weight: bold;
        }
        div[data-testid="stExpander"] {
            border: 1px solid #e0e0e0;
            border-radius: 10px;
            margin: 0.5rem 0;
        }
    </style>
    """, unsafe_allow_html=True)

def view_report_dialog(report_id, report_name):
    """View report in an expanded container"""
    # Store the report to view in session state
    if 'viewing_report' not in st.session_state:
        st.session_state.viewing_report = None
    
    st.session_state.viewing_report = (report_id, report_name)

def show_report_viewer():
    """Display the report viewer if a report is selected"""
    if 'viewing_report' in st.session_state and st.session_state.viewing_report:
        report_id, report_name = st.session_state.viewing_report
        
        # Create a prominent container for the report
        st.markdown("""
        <div style="background: white; padding: 2rem; border-radius: 15px; 
                    box-shadow: 0 4px 6px rgba(0,0,0,0.1); margin: 2rem 0;">
        </div>
        """, unsafe_allow_html=True)
        
        col1, col2 = st.columns([5, 1])
        with col1:
            st.markdown(f"### 📋 {report_name}")
        with col2:
            if st.button("✖️ Close", key="close_report"):
                st.session_state.viewing_report = None
                st.rerun()
        
        st.markdown("---")
        
        try:
            response = requests.get(
                f"{API_URL}/reports/{report_id}/view",
                headers=get_headers()
            )
            
            if response.status_code == 200:
                content_type = response.headers.get('content-type', '')
                
                if 'image' in content_type:
                    # Display image in a white container
                    st.markdown("""
                    <div style="background: white; padding: 1rem; border-radius: 10px; 
                                display: flex; justify-content: center; align-items: center;">
                    """, unsafe_allow_html=True)
                    image = Image.open(io.BytesIO(response.content))
                    st.image(image, use_container_width=True)
                    st.markdown("</div>", unsafe_allow_html=True)
                    
                elif 'pdf' in content_type:
                    # Display PDF in iframe with white background
                    base64_pdf = base64.b64encode(response.content).decode('utf-8')
                    pdf_display = f'''
                    <div style="width: 100%; height: 800px; background: white; 
                                border-radius: 10px; overflow: hidden; 
                                box-shadow: inset 0 2px 4px rgba(0,0,0,0.1);">
                        <iframe src="data:application/pdf;base64,{base64_pdf}" 
                                width="100%" 
                                height="100%" 
                                type="application/pdf"
                                style="border: none;">
                        </iframe>
                    </div>
                    '''
                    st.markdown(pdf_display, unsafe_allow_html=True)
                else:
                    st.warning("⚠️ File type not supported for preview")
                
                # Download button
                st.markdown("<br>", unsafe_allow_html=True)
                col1, col2, col3 = st.columns([1, 2, 1])
                with col2:
                    st.download_button(
                        label="⬇️ Download Report",
                        data=response.content,
                        file_name=report_name,
                        mime=content_type,
                        use_container_width=True,
                        type="primary"
                    )
            else:
                st.error("❌ Failed to load report")
        except Exception as e:
            st.error(f"❌ Error viewing report: {str(e)}")
        
        st.markdown("---")

def change_password_form():
    st.subheader("Change Password")
    st.info("⚠️ You will be logged out after changing your password. Please login again with your new password.")
    
    with st.form("change_password_form"):
        old_password = st.text_input("Current Password", type="password")
        new_password = st.text_input("New Password", type="password")
        confirm_password = st.text_input("Confirm New Password", type="password")
        
        if st.form_submit_button("Change Password"):
            if not old_password or not new_password:
                st.error("All fields are required")
            elif new_password != confirm_password:
                st.error("New passwords do not match")
            elif len(new_password) < 8:
                st.error("Password must be at least 8 characters long")
            else:
                response = requests.post(
                    f"{API_URL}/auth/change-password",
                    json={"old_password": old_password, "new_password": new_password},
                    headers=get_headers()
                )
                if response.status_code == 200:
                    st.success("✅ Password changed successfully! Redirecting to login page...")
                    # Wait a moment for user to see the message
                    import time
                    time.sleep(2)
                    # Logout and redirect
                    st.session_state.token = None
                    st.session_state.user = None
                    st.rerun()
                else:
                    error_detail = response.json().get("detail", "Failed to change password")
                    st.error(error_detail)
