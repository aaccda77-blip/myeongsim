import streamlit as st
import uuid
import datetime
import utils

# Page Config
st.set_page_config(page_title="명심코칭 AI 리포트", page_icon="🔮", layout="centered")

# Custom CSS for styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        color: #4B0082;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #555;
        text-align: center;
        margin-bottom: 2rem;
    }
    .report-container {
        background-color: #f9f9f9;
        padding: 2rem;
        border-radius: 10px;
        border: 1px solid #ddd;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    .stButton>button {
        width: 100%;
        background-color: #4B0082;
        color: white;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

def check_secrets():
    """Checks if necessary secrets are present."""
    required_keys = ["google_service_account", "gemini_api_key", "email_id", "email_password"]
    missing = [key for key in required_keys if key not in st.secrets]
    if missing:
        st.error(f"Missing secrets: {', '.join(missing)}. Please configure `.streamlit/secrets.toml`.")
        st.stop()

def landing_page():
    st.markdown("<div class='main-header'>🔮 명심코칭 AI 운세 분석</div>", unsafe_allow_html=True)
    st.markdown("<div class='sub-header'>당신의 고민을 명리학적으로 깊이 있게 분석해 드립니다.</div>", unsafe_allow_html=True)

    with st.form("application_form"):
        name = st.text_input("이름")
        col1, col2 = st.columns(2)
        with col1:
            dob = st.text_input("생년월일시 (예: 1990-01-01 14:30)")
        with col2:
            gender = st.selectbox("성별", ["남성", "여성"])
            calendar_type = st.radio("양력/음력", ["양력", "음력"], horizontal=True)
        
        email = st.text_input("이메일 주소 (결과 리포트를 받을 주소)")
        question = st.text_area("현재 가장 큰 고민은 무엇인가요?", height=150)
        
        submitted = st.form_submit_button("무료 분석 신청하기")

    if submitted:
        if not name or not dob or not email or not question:
            st.warning("모든 항목을 입력해 주세요.")
            return

        check_secrets()

        status_placeholder = st.empty()
        
        # Step 1: Refine Question
        status_placeholder.info("🤔 당신의 고민을 명리학적 질문으로 변환하고 있습니다...")
        user_info = {"name": name, "dob": dob, "gender": gender, "calendar": calendar_type}
        try:
            refined_q = utils.refine_question(user_info, question)
        except Exception as e:
            st.error(f"AI Error (Refining): {e}")
            return

        # Step 2: Analyze
        status_placeholder.info("✨ 명심코칭 AI가 운세를 분석 중입니다... (약 10~20초 소요)")
        try:
            analysis_result = utils.analyze_saju(user_info, refined_q)
        except Exception as e:
            st.error(f"AI Error (Analysis): {e}")
            return

        # Step 3: Save to Sheets
        status_placeholder.info("💾 데이터를 저장하고 있습니다...")
        report_id = str(uuid.uuid4())
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        row_data = [report_id, name, email, question, refined_q, analysis_result, timestamp]
        try:
            utils.append_to_sheet(row_data)
        except Exception as e:
            st.error(f"Database Error: {e}")
            # Continue anyway to show result? Or stop? Let's stop to be safe.
            return

        # Step 4: Send Email
        status_placeholder.info("📧 이메일로 결과 리포트를 발송 중입니다...")
        # Construct link (Assuming localhost for dev, user needs to update for prod)
        # We can try to get the base URL from st, but it's tricky.
        # For now, we'll use a placeholder or try to infer.
        base_url = "http://localhost:8501" # Default streamlit port
        # In production, this should be the actual deployed URL.
        # We can ask the user to set BASE_URL in secrets.
        if "base_url" in st.secrets:
            base_url = st.secrets["base_url"]
            
        report_link = f"{base_url}/?id={report_id}"
        
        if utils.send_email(email, report_link):
            status_placeholder.success("✅ 분석이 완료되어 이메일로 발송되었습니다!")
            st.balloons()
            st.markdown(f"""
            ### 🎉 신청 완료!
            **{email}**로 분석 결과가 발송되었습니다.
            스팸 메일함도 확인해 주세요.
            
            [결과 미리보기 (테스트용)]({report_link})
            """)
        else:
            status_placeholder.error("이메일 발송에 실패했습니다. 다시 시도해 주세요.")

def report_page(report_id):
    check_secrets()
    
    with st.spinner("리포트를 불러오는 중입니다..."):
        data = utils.get_data_by_id(report_id)
    
    if not data:
        st.error("잘못된 리포트 ID이거나 데이터를 찾을 수 없습니다.")
        return

    # Unpack data (Order: id, name, email, original_q, refined_q, analysis, timestamp)
    # Note: CSV/Sheet reads as string.
    name = data[1]
    analysis = data[5]

    st.markdown(f"<div class='main-header'>📜 {name}님을 위한 명심코칭 분석</div>", unsafe_allow_html=True)
    
    # TTS Autoplay
    # We generate TTS from the first few paragraphs or summary to avoid too long audio generation time/cost
    # For now, let's take the first 500 chars for TTS to be safe and fast.
    tts_text = analysis[:500] + "..." 
    audio_html = utils.text_to_speech_autoplay(tts_text)
    st.components.v1.html(audio_html, height=0)

    with st.container():
        st.markdown("<div class='report-container'>", unsafe_allow_html=True)
        st.markdown(analysis)
        st.markdown("</div>", unsafe_allow_html=True)
    
    st.divider()
    
    # Share Button (Mockup)
    if st.button("💬 카카오톡으로 공유하기"):
        st.info("카카오톡 공유 기능은 준비 중입니다.")

def main():
    # Check for 'id' in query params
    # st.query_params is a dict-like object
    query_params = st.query_params
    report_id = query_params.get("id", None)

    if report_id:
        report_page(report_id)
    else:
        landing_page()

if __name__ == "__main__":
    main()
