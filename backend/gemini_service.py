import google.generativeai as genai
import os
from pathlib import Path
from PIL import Image
from dotenv import load_dotenv

load_dotenv()

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

def analyze_report_image(image_path: str, report_type: str):
    """Analyze medical report image using Gemini Vision"""
    try:
        model = genai.GenerativeModel('gemini-2.5-flash')
        
        # Load image
        img = Image.open(image_path)
        
        prompt = f"""
        As a medical AI assistant, analyze this {report_type} carefully and provide:
        
        1. **Key Findings**: What are the main observations from this report?
        2. **Abnormalities**: Any abnormal values, findings, or concerns?
        3. **Clinical Significance**: What do these findings mean clinically?
        4. **Recommendations**: What should the doctor consider or investigate further?
        5. **Urgency Level**: Is this routine, needs attention, or urgent?
        
        Be specific, professional, and focus on clinically relevant information.
        If you cannot read the report clearly, mention that.
        """
        
        response = model.generate_content([prompt, img])
        return response.text
    except Exception as e:
        return f"Error analyzing image: {str(e)}"

def analyze_patient_history(patient_data: dict, reports: list, report_analyses: list = None):
    """Analyze patient history with comprehensive medical context"""
    try:
        model = genai.GenerativeModel('gemini-2.5-flash')
        
        # Build comprehensive medical history
        history_text = ""
        if patient_data.get('history'):
            for visit in patient_data['history']:
                history_text += f"\n- Date: {visit.get('date', 'Unknown')}\n  Notes: {visit.get('notes', 'No notes')}\n"
        
        # Build report summary
        reports_text = ""
        if reports:
            for idx, report in enumerate(reports):
                reports_text += f"\n{idx+1}. {report.get('type', 'Unknown')} - {report.get('date', 'Unknown date')}"
                if report_analyses and idx < len(report_analyses):
                    reports_text += f"\n   Analysis: {report_analyses[idx][:200]}..."
        
        prompt = f"""
        As a medical AI assistant, provide a comprehensive analysis for the treating physician:
        
        📋 PATIENT PROFILE:
        - Name: {patient_data.get('name')}
        - Age: {patient_data.get('age')} years
        - Gender: {patient_data.get('gender')}
        
        📅 MEDICAL VISIT HISTORY:
        {history_text if history_text else 'No previous visits recorded'}
        
        🔬 RECENT REPORTS & INVESTIGATIONS:
        {reports_text if reports_text else 'No reports available'}
        
        Please provide a detailed medical summary including:
        
        1. **Overall Health Status**: Current health condition based on available data
        2. **Key Medical History**: Important points from previous visits
        3. **Report Findings Summary**: Consolidated findings from all reports
        4. **Clinical Patterns**: Any patterns or trends observed
        5. **Risk Factors**: Identified risk factors or concerns
        6. **Recommendations for Doctor**: 
           - Further investigations needed
           - Treatment considerations
           - Follow-up requirements
        7. **Red Flags**: Any urgent concerns requiring immediate attention
        
        Format the response clearly with sections. Be thorough but concise.
        Focus on actionable clinical insights for the physician.
        """
        
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"Error analyzing patient history: {str(e)}"

def generate_patient_summary(appointments: list, reports: list):
    """Generate AI summary for patient view"""
    try:
        model = genai.GenerativeModel('gemini-2.5-flash')
        
        prompt = f"""
        Create a patient-friendly summary of their medical records:
        
        Appointments History:
        {appointments}
        
        Reports:
        {reports}
        
        Provide a clear, easy-to-understand summary including:
        1. Recent visits and treatments
        2. Key findings from reports
        3. General health status
        4. Follow-up recommendations
        
        Use simple, non-technical language.
        """
        
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"Error generating summary: {str(e)}"
