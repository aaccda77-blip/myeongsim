# 🛠️ 명심코칭 자동화 시스템 설정 가이드

이 문서는 **Google Sheets**, **Gmail**, **Gemini API**를 연동하여 시스템을 실행하기 위한 필수 설정 가이드입니다.

## 1. Google Cloud Platform (GCP) 설정 & 구글 시트 연동

### 1-1. 서비스 계정 생성 및 키 다운로드
1. [Google Cloud Console](https://console.cloud.google.com/)에 접속하여 새 프로젝트를 생성합니다.
2. 상단 검색창에서 **"Google Sheets API"**와 **"Google Drive API"**를 각각 검색하여 **"사용(Enable)"** 버튼을 누릅니다.
3. 좌측 메뉴에서 **"IAM 및 관리자" > "서비스 계정"**으로 이동합니다.
4. **"서비스 계정 만들기"**를 클릭하고 이름을 입력한 후 완료합니다.
5. 생성된 서비스 계정을 클릭하고 **"키"** 탭으로 이동합니다.
6. **"키 추가" > "새 키 만들기" > "JSON"**을 선택하여 키 파일을 다운로드합니다. (이 파일의 내용을 나중에 `secrets.toml`에 넣어야 합니다.)

### 1-2. 구글 시트 공유
1. [Google Sheets](https://docs.google.com/spreadsheets/)에서 새로운 시트를 생성합니다. (예: `Saju_Reports`)
2. 다운로드한 JSON 키 파일을 메모장으로 엽니다.
3. `client_email` 값을 찾아서 복사합니다. (예: `service-account@project-id.iam.gserviceaccount.com`)
4. 생성한 구글 시트의 우측 상단 **"공유"** 버튼을 누르고, 복사한 이메일을 붙여넣어 **"편집자"** 권한으로 공유합니다.

## 2. Gmail 앱 비밀번호 설정

1. 구글 계정 설정의 [보안](https://myaccount.google.com/security) 페이지로 이동합니다.
2. **"2단계 인증"**이 켜져 있어야 합니다.
3. 검색창에 **"앱 비밀번호"**를 검색하여 들어갑니다.
4. **앱 이름**에 `SajuApp` 등을 입력하고 **만들기**를 누릅니다.
5. 생성된 **16자리 비밀번호**를 복사해 둡니다. (띄어쓰기 없이 사용)

## 3. Gemini API Key 발급
1. [Google AI Studio](https://aistudio.google.com/app/apikey)에서 API 키를 발급받습니다.

## 4. Streamlit Secrets 설정 (`.streamlit/secrets.toml`)

프로젝트 폴더 내에 `.streamlit` 폴더를 만들고 그 안에 `secrets.toml` 파일을 생성하여 아래 내용을 채워 넣으세요.

```toml
# [general] 섹션은 선택사항이며, 코드에서는 직접 키를 참조합니다.

gemini_api_key = "YOUR_GEMINI_API_KEY"
email_id = "YOUR_GMAIL_ADDRESS@gmail.com"
email_password = "YOUR_16_DIGIT_APP_PASSWORD"

# 구글 시트 이름 (선택 사항, 기본값: Saju_Reports)
google_sheet_name = "Saju_Reports"

# 배포된 앱의 기본 URL (이메일 링크용)
# 로컬 테스트 시: http://localhost:8501
# 배포 시: https://your-app-name.streamlit.app
base_url = "http://localhost:8501"

[google_service_account]
type = "service_account"
project_id = "..."
private_key_id = "..."
private_key = "-----BEGIN PRIVATE KEY-----\n..."
client_email = "..."
client_id = "..."
auth_uri = "https://accounts.google.com/o/oauth2/auth"
token_uri = "https://oauth2.googleapis.com/token"
auth_provider_x509_cert_url = "https://www.googleapis.com/oauth2/v1/certs"
client_x509_cert_url = "..."
```

> **주의:** `private_key`의 `\n` 부분은 실제 줄바꿈으로 처리되거나, TOML 형식을 잘 지켜야 합니다. Streamlit Cloud 배포 시에는 대시보드의 Secrets 설정 메뉴에 위 내용을 복사해 넣으면 됩니다.

## 5. 실행 방법

```bash
pip install -r requirements.txt
streamlit run app.py
```
