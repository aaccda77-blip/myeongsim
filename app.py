import streamlit as st
import uuid
import datetime
from utils import (
    init_google_sheet,
    append_to_sheet,
    get_data_by_id,
    send_email,
    refine_question,
    analyze_saju,
    text_to_speech_autoplay
)

# Page Config
st.set_page_config(
    page_title="명심코칭 - AI 사주 분석",
    page_icon="🔮",
    layout="centered"
)

# Custom CSS for styling
st.markdown("""
<style>
    .report-container {
        border: 2px solid #d4af37;
        padding: 20px;
        border-radius: 10px;
        background-color: #f9f9f9;
        color: #333;
    }
    .header-text {
        color: #d4af37;
        text-align: center;
        font-weight: bold;
    }
    .stButton>button {
        background-color: #d4af37;
        color: white;
        width: 100%;
    }
    .success-msg {
        padding: 20px;
        background-color: #d4edda;
        color: #155724;
        border-radius: 5px;
        padding: 0.75rem 1rem;
        transition: all 0.3s ease;
    }
    .stButton > button:hover {
        background-color: #f4e1b8; /* Lighter Gold hover */
        box-shadow: 0 0 15px rgba(244, 225, 184, 0.4);
        border: none;
        color: #0a192f;
    }
    
    /* Expander/Info Boxes */
    .streamlit-expanderHeader {
        background-color: #112240;
        color: #f4e1b8;
    }
    
    /* Hide Default Header/Footer */
    header {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* Center Container override */
    .block-container {
        max-width: 600px;
        padding-top: 2rem;
        padding-bottom: 5rem;
    }
</style>
""", unsafe_allow_html=True)

# --- Header Section ---
col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    # Use a unicode emoji or icon if image is not available, or use the image user uploaded if I had it hosting
    st.markdown("<h1 style='text-align: center; font-size: 2.5rem;'>🔮 명심코칭</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; color: #f4e1b8; margin-bottom: 2rem;'>당신의 운명을 읽고, 더 나은 내일을 제안합니다.</p>", unsafe_allow_html=True)


def landing_page():
    st.write("당신의 고민을 입력하시면, AI가 명리학적으로 분석하여 이메일로 리포트를 보내드립니다.")

    with st.form("request_form"):
        name = st.text_input("이름")
        gender = st.selectbox("성별", ["남성", "여성"])
        dob = st.text_input("생년월일시 (예: 1990-01-01 14:30 양력)")
        email = st.text_input("이메일 주소")
        question = st.text_area("현재 가장 큰 고민은 무엇인가요?", height=100)
        
        submitted = st.form_submit_button("무료 운세 분석 신청하기")

    if submitted:
        if not name or not dob or not email or not question:
            st.warning("모든 항목을 입력해주세요.")
            return

        status_container = st.empty()
        
        try:
            # Step 1: Refine Question
            status_container.info("⏳ AI가 질문을 명리학적으로 다듬는 중입니다...")
            user_info = {"name": name, "gender": gender, "dob": dob}
            refined_q = refine_question(user_info, question)
            
            # Step 2: Analyze
            status_container.info("🔮 명심코칭 AI가 운세를 분석하고 있습니다...")
            analysis_result = analyze_saju(user_info, refined_q)
            
            # Step 3: Save to Sheets
            status_container.info("💾 데이터를 저장 중입니다...")
            row_id = str(uuid.uuid4())
            timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            # Columns: [ID, Name, Email, OriginalQ, RefinedQ, Analysis, Timestamp]
            row_data = [row_id, name, email, question, refined_q, analysis_result, timestamp]
            append_to_sheet(row_data)
            
            # Step 4: Send Email
            # Construct the link based on current running URL (might need manual config in dev)
            # In Streamlit Cloud, request.base_url isn't easily accessible securely without headers
            # We will use a placeholder or require a base_url secret
            base_url = st.secrets.get("base_url", "http://localhost:8501") 
            report_link = f"{base_url}/?id={row_id}"
            
            status_container.info("📧 이메일을 발송 중입니다...")
            email_sent = send_email(email, report_link)
            
            if email_sent:
                status_container.markdown(f"""
                <div class='success-msg'>
                    <h3>🎉 신청 완료!</h3>
                    <p><strong>{email}</strong>로 분석 결과 리포트가 발송되었습니다.<br>
                    이메일함을 확인해주세요.</p>
                </div>
                """, unsafe_allow_html=True)
            else:
                status_container.error("분석은 완료되었으나 이메일 발송에 실패했습니다. 관리자에게 문의하세요.")
                
        except Exception as e:
            status_container.error(f"오류가 발생했습니다: {e}")

def report_page(report_id):
    row = get_data_by_id(report_id)
    
    if not row:
        st.error("잘못된 접근이거나 데이터를 찾을 수 없습니다.")
        return
    
    # Unpack row: [ID, Name, Email, OriginalQ, RefinedQ, Analysis, Timestamp]
    # Be careful with index if columns change
    try:
        user_name = row[1]
        analysis_content = row[5]
    except IndexError:
        st.error("데이터 형식이 올바르지 않습니다.")
        return

    st.markdown(f"<h1 class='header-text'>{user_name}님을 위한 명심코칭 분석 결과</h1>", unsafe_allow_html=True)
    
    # Auto-play TTS
    # Extract a summary or just read the first part to avoid too long audio?
    # Requirement says "Read the report". If it's long, it might be too much.
    # Let's read the whole thing but user can stop it via controls.
    tts_html = text_to_speech_autoplay(analysis_content)
    st.components.v1.html(tts_html, height=50) # Invisible or small player
    
    st.markdown("<hr>", unsafe_allow_html=True)
    
    with st.container():
        st.markdown(f"""
        <div class='report-container'>
            {analysis_content}
        </div>
        """, unsafe_allow_html=True)
        
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Share Button (Mockup)
    if st.button("카카오톡으로 공유하기"):
        st.info("카카오톡 공유 기능은 준비 중입니다.")

def main():
    # Helper to handle query params (Streamlit syntax changed essentially)
    # Check for 'id' in query params
    # st.query_params is a dict-like object
    
    params = st.query_params
    report_id = params.get("id", None)
    
    if report_id:
        report_page(report_id)
    else:
        landing_page()

if __name__ == "__main__":
    main()
