import streamlit as st
import gspread
from oauth2client.service_account import ServiceAccountCredentials
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import google.generativeai as genai
from gtts import gTTS
import base64
import io

# --- Google Sheets ---
def init_google_sheet():
    """
    Initializes the Google Sheet connection using secrets.
    Returns the sheet object.
    """
    try:
        # Construct credentials from streamlit secrets
        scope = ['https://spreadsheets.google.com/feeds', 'https://www.googleapis.com/auth/drive']
        
        # Create a dict from the secrets object to pass to ServiceAccountCredentials
        creds_dict = {
            "type": st.secrets["google_service_account"]["type"],
            "project_id": st.secrets["google_service_account"]["project_id"],
            "private_key_id": st.secrets["google_service_account"]["private_key_id"],
            "private_key": st.secrets["google_service_account"]["private_key"],
            "client_email": st.secrets["google_service_account"]["client_email"],
            "client_id": st.secrets["google_service_account"]["client_id"],
            "auth_uri": st.secrets["google_service_account"]["auth_uri"],
            "token_uri": st.secrets["google_service_account"]["token_uri"],
            "auth_provider_x509_cert_url": st.secrets["google_service_account"]["auth_provider_x509_cert_url"],
            "client_x509_cert_url": st.secrets["google_service_account"]["client_x509_cert_url"]
        }
        
        creds = ServiceAccountCredentials.from_json_keyfile_dict(creds_dict, scope)
        client = gspread.authorize(creds)
        
        # Open the sheet (assuming the sheet name is 'Saju_Reports' or user configures it)
        # For now, we'll try to open by name 'Saju_Reports' or create it if possible (gspread doesn't create easily without drive api)
        # We will assume the user has a sheet named 'Saju_Reports' shared with the service account.
        # Alternatively, we can use a secret for the sheet name.
        sheet_name = st.secrets.get("google_sheet_name", "Saju_Reports")
        sheet = client.open(sheet_name).sheet1
        return sheet
    except Exception as e:
        st.error(f"Google Sheets Error: {e}")
        return None

def append_to_sheet(row_data):
    """
    Appends a row of data to the Google Sheet.
    row_data: list of values
    """
    sheet = init_google_sheet()
    if sheet:
        sheet.append_row(row_data)

def get_data_by_id(target_id):
    """
    Retrieves a row based on the UUID (first column).
    """
    sheet = init_google_sheet()
    if sheet:
        # Get all records
        records = sheet.get_all_values()
        # Skip header if exists (assuming row 1 is header)
        for row in records:
            if row[0] == target_id:
                return row
    return None

# --- Email ---
def send_email(to_email, report_link):
    """
    Sends an email with the report link using Gmail SMTP.
    """
    try:
        smtp_server = "smtp.gmail.com"
        smtp_port = 587
        sender_email = st.secrets["email_id"]
        sender_password = st.secrets["email_password"]

        msg = MIMEMultipart()
        msg['From'] = sender_email
        msg['To'] = to_email
        msg['Subject'] = "[명심코칭] 당신의 사주 분석 리포트가 도착했습니다."

        body = f"""
        안녕하세요. 명심코칭입니다.
        
        요청하신 사주 분석이 완료되었습니다.
        아래 링크를 클릭하여 결과를 확인해주세요.
        
        결과 보기: {report_link}
        
        감사합니다.
        """
        msg.attach(MIMEText(body, 'plain'))

        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()
        server.login(sender_email, sender_password)
        server.send_message(msg)
        server.quit()
        return True
    except Exception as e:
        st.error(f"Email Error: {e}")
        return False

# --- Gemini AI ---
def configure_gemini():
    genai.configure(api_key=st.secrets["gemini_api_key"])

def refine_question(user_info, original_question):
    """
    Refines the user's question into a Saju-specific prompt.
    """
    configure_gemini()
    model = genai.GenerativeModel('gemini-2.0-flash-exp') # Using flash as requested
    
    prompt = f"""
    Role: Professional Saju (Four Pillars of Destiny) Consultant.
    Task: Refine the user's vague worry into a specific, technical Saju question focusing on 'Ten Gods' (Sipsin) and 'Yongsin' (Useful God).
    
    User Info:
    - Name: {user_info['name']}
    - Gender: {user_info['gender']}
    - DOB: {user_info['dob']} ({user_info.get('calendar', 'Unknown')})
    
    User's Worry: "{original_question}"
    
    Output: A single, sharp, professional question string that I can feed back into the AI for analysis. Do not include explanations, just the refined question.
    Example Output: "Given the user's weak Fire Day Master, how does the incoming Water energy affect their career stability in relation to the Officer Star?"
    """
    
    response = model.generate_content(prompt)
    return response.text.strip()

def analyze_saju(user_info, refined_question):
    """
    Generates the full Saju analysis.
    """
    configure_gemini()
    model = genai.GenerativeModel('gemini-2.0-flash-exp')
    
    # Default Persona if not provided
    persona = """
    You are 'Myungshim', a wise and empathetic Saju counselor.
    Your goal is to provide deep, insightful, and healing analysis based on the principles of nature (Myeongli).
    Use markdown formatting for readability.
    Structure the response with:
    1. **Core Energy Analysis**: Brief overview of their innate energy.
    2. **Answer to the Question**: Direct analysis of the refined question.
    3. **Advice & Solution**: Practical and psychological advice.
    """
    
    prompt = f"""
    {persona}
    
    User Info:
    - Name: {user_info['name']}
    - Gender: {user_info['gender']}
    - DOB: {user_info['dob']} ({user_info.get('calendar', 'Unknown')})
    
    Refined Question: {refined_question}
    
    Please provide a warm, comprehensive analysis.
    """
    
    response = model.generate_content(prompt)
    return response.text

# --- TTS ---
def text_to_speech_autoplay(text):
    """
    Generates TTS audio and returns the HTML for autoplay.
    """
    try:
        # Generate speech
        tts = gTTS(text=text, lang='ko')
        mp3_fp = io.BytesIO()
        tts.write_to_fp(mp3_fp)
        mp3_fp.seek(0)
        
        # Encode to base64
        b64 = base64.b64encode(mp3_fp.read()).decode()
        
        # HTML for autoplay audio (hidden)
        # Note: Modern browsers often block autoplay with sound. 
        # We can try to use a visible player or just the autoplay attribute.
        # Adding background music would require mixing audio, which is complex in pure python without ffmpeg.
        # For now, we will just play the TTS.
        
        md = f"""
            <audio controls autoplay>
            <source src="data:audio/mp3;base64,{b64}" type="audio/mp3">
            </audio>
            """
        return md
    except Exception as e:
        return f"TTS Error: {e}"
