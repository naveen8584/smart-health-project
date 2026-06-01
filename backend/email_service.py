import aiosmtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
from dotenv import load_dotenv

load_dotenv()

SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")
SMTP_FROM = os.getenv("SMTP_FROM")
SMTP_FROM_NAME = os.getenv("SMTP_FROM_NAME", "Smart Hospital")

# Flag to disable email in development
EMAIL_ENABLED = os.getenv("EMAIL_ENABLED", "true").lower() == "true"

async def send_email(to_email: str, subject: str, body: str):
    """Send email using SMTP"""
    if not EMAIL_ENABLED:
        print(f"Email disabled. Would have sent to {to_email}")
        return False
    
    if not SMTP_USER or not SMTP_PASSWORD:
        print("Email credentials not configured. Skipping email send.")
        return False
    
    try:
        message = MIMEMultipart("alternative")
        message["Subject"] = subject
        message["From"] = f"{SMTP_FROM_NAME} <{SMTP_FROM}>"
        message["To"] = to_email
        
        html_part = MIMEText(body, "html")
        message.attach(html_part)
        
        # Remove spaces from password (in case it was copied with spaces)
        clean_password = SMTP_PASSWORD.replace(" ", "")
        
        await aiosmtplib.send(
            message,
            hostname=SMTP_HOST,
            port=SMTP_PORT,
            username=SMTP_USER,
            password=clean_password,
            start_tls=True,
        )
        print(f"✅ Email sent successfully to {to_email}")
        return True
    except Exception as e:
        print(f"❌ Error sending email to {to_email}: {str(e)}")
        print(f"   SMTP Host: {SMTP_HOST}:{SMTP_PORT}")
        print(f"   SMTP User: {SMTP_USER}")
        return False

async def send_credentials_email(to_email: str, name: str, username: str, password: str, role: str):
    """Send login credentials to new user"""
    subject = f"Welcome to Smart Hospital - Your {role.title()} Account"
    
    body = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
            .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
            .header {{ background-color: #4CAF50; color: white; padding: 20px; text-align: center; }}
            .content {{ background-color: #f9f9f9; padding: 20px; border: 1px solid #ddd; }}
            .credentials {{ background-color: #fff; padding: 15px; margin: 15px 0; border-left: 4px solid #4CAF50; }}
            .footer {{ text-align: center; margin-top: 20px; font-size: 12px; color: #666; }}
            .warning {{ color: #d32f2f; font-weight: bold; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>Welcome to Smart Hospital</h1>
            </div>
            <div class="content">
                <h2>Hello {name},</h2>
                <p>Your {role} account has been created successfully. Below are your login credentials:</p>
                
                <div class="credentials">
                    <p><strong>Username:</strong> {username}</p>
                    <p><strong>Temporary Password:</strong> {password}</p>
                    <p><strong>Role:</strong> {role.title()}</p>
                </div>
                
                <p class="warning">⚠️ IMPORTANT: This is a temporary password. Please change it immediately after your first login.</p>
                
                <p>To access your account:</p>
                <ol>
                    <li>Go to the Smart Hospital portal</li>
                    <li>Login with the credentials above</li>
                    <li>Navigate to your profile settings</li>
                    <li>Change your password</li>
                </ol>
                
                <p>If you have any questions or need assistance, please contact the administrator.</p>
            </div>
            <div class="footer">
                <p>This is an automated message. Please do not reply to this email.</p>
                <p>&copy; 2024 Smart Hospital. All rights reserved.</p>
            </div>
        </div>
    </body>
    </html>
    """
    
    return await send_email(to_email, subject, body)
