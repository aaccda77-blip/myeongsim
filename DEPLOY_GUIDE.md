# 🚀 명심코칭 AI 리포트 시스템 배포 가이드

## 중요: 호스팅 방식의 변화
이 시스템은 단순 홈페이지(PHP/HTML)가 아닌 **AI 연산 기능이 포함된 Python 앱**입니다.
따라서 기존 Dothome(PHP 호스팅)에는 코드를 직접 올릴 수 없습니다.
**Streamlit Cloud**에 앱을 올리고, 기존 도메인(`sajucbt.dothome.co.kr`)이 그쪽으로 연결되도록 해야 합니다.

---

## 1. Streamlit Cloud 배포 (가장 먼저 할 일!)
1. **GitHub**에 이 프로젝트 폴더 전체를 업로드합니다.
2. [Streamlit Cloud](https://share.streamlit.io/)에 로그인하여 `New app`을 만듭니다.
3. 업로드한 GitHub 리포지토리를 선택하고 배포합니다.
4. **Secrets 설정**: `Advanced Settings` -> `Secrets` 에 `.streamlit/secrets.toml` 파일의 내용을 복사해서 넣습니다.
   - 이때 `google_service_account` 정보와 API 키들이 정확해야 합니다.
5. **배포 완료 주소 복사**: 예) `https://saju-ai-report.streamlit.app`

## 2. 기존 도메인 연결 (Dothome / Gabia)

### 방법 A: 기존 Dothome 주소 유지하고 리다이렉트 (추천)
`sajucbt.dothome.co.kr`로 접속하는 사람들을 자동으로 새 앱으로 보내는 방법입니다.
1. `dothome_redirect.html` 파일을 엽니다.
2. `const STREAMLIT_APP_URL = "..."` 부분을 위에서 받은 **실제 Streamlit 앱 주소**로 수정합니다.
3. 이 파일의 이름을 `index.html`로 변경합니다.
4. 알드라이브나 FileZilla 등을 이용해 **Dothome FTP**에 접속합니다.
   - 호스트: `sajucbt.dothome.co.kr`
   - 아이디: `sajucbt`
   - 비번: `rkdaltnr77!@` (기존 정보 참조)
5. `html` 폴더 안의 기존 `index.html`을 덮어씌웁니다.

### 방법 B: 가비아 도메인 직접 연결 (고급)
가비아 도메인(예: `sajucbt.com`)이 있다면 Streamlit Cloud에 직접 연결할 수 있습니다.
1. Streamlit Cloud 앱 설정 -> `Settings` -> `Custom Domain`.
2. 도메인 입력.
3. 가비아 사이트 로그인 -> `DNS 관리` -> `CNAME` 레코드 추가 (Streamlit이 알려주는 값 입력).
   - *주의: 이 경우 Dothome과는 상관없이 가비아에서 바로 연결됩니다.*

---

## 3. 구글 시트 연동 체크리스트
- [ ] `.streamlit/secrets.toml` (또는 Cloud Secrets)에 Service Account 키 전체가 잘 들어갔나요?
- [ ] 구글 시트를 만들고, Service Account의 이메일 주소(`client_email`)를 '초대(공유)' 했나요?
- [ ] 시트 이름이 코드 설정과 일치하나요? (기본값: `Saju_Reports`)
