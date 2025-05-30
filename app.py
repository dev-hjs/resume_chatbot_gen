import streamlit as st
import google.generativeai as genai
from datetime import datetime

# 세션 상태 초기화 함수
def reset_session_state():
    st.session_state.clear()
    st.session_state.step = 1
    st.session_state.chat_history = []
    st.session_state.current_question = 0
    st.session_state.resume_data = {
        "job_info": "",
        "experience": [],
        "projects": [],
        "skills": [],
        "summary": ""
    }

# Gemini API 설정
genai.configure(api_key=st.secrets["GEMINI_API_KEY"])
model = genai.GenerativeModel('gemini-1.5-flash')

# 페이지 설정
st.set_page_config(
    page_title="IT 이력서 생성 챗봇",
    page_icon="💼",
    layout="wide"
)

# 세션 상태 초기화
if 'step' not in st.session_state:
    st.session_state.step = 1
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []
if 'current_question' not in st.session_state:
    st.session_state.current_question = 0
if 'resume_data' not in st.session_state:
    st.session_state.resume_data = {
        "job_info": "",
        "experience": [],
        "projects": [],
        "skills": [],
        "summary": ""
    }

# 이력서 생성 함수
def generate_resume():
    basic_info = st.session_state.basic_info
    resume_data = st.session_state.resume_data
    
    # 이력서 템플릿
    resume = f"""
{'='*50}
이력서
{'='*50}

[인적사항]
이름: {basic_info['name']}
이메일: {basic_info['email']}
{f"전화번호: {basic_info['phone']}" if basic_info['phone'] else ""}
{f"포트폴리오: {basic_info['portfolio']}" if basic_info['portfolio'] else ""}

[지원 직무]
{resume_data['job_info']}

[자기소개]
{resume_data['summary']}

[경력 요약]
{'-'*30}
{chr(10).join(f"- {exp}" for exp in resume_data['experience'])}

[프로젝트 경험]
{'-'*30}
{chr(10).join(f"- {proj}" for proj in resume_data['projects'])}

[기술 스택]
{'-'*30}
{', '.join(resume_data['skills'])}

{'='*50}
생성일시: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
{'='*50}
"""
    return resume

# 질문 목록
questions = [
    "어떤 직무에 지원하고 싶으신가요? (예: 프론트엔드 개발자, 백엔드 개발자, 풀스택 개발자 등)",
    "현재까지의 경력을 알려주세요. (회사명, 기간, 주요 업무 등을 포함해주세요)",
    "주요 프로젝트 경험을 알려주세요. (프로젝트명, 기간, 역할, 주요 성과 등을 포함해주세요)",
    "보유하고 계신 기술 스택을 알려주세요. (프로그래밍 언어, 프레임워크, 도구 등)",
    "자기소개를 해주세요. (성장 과정, 강점, 목표 등을 포함해주세요)"
]

# 상단 제목
st.title("💼 IT 이력서 생성 챗봇")

# 설명 텍스트
st.markdown("당신의 정보를 바탕으로 자연스럽게 대화하며 이력서를 만들어드립니다.")

# 기본 정보 입력 (step 1)
if st.session_state.step == 1:
    with st.form("basic_info_form"):
        # 필수 입력 필드
        name = st.text_input("이름 *", placeholder="홍길동")
        email = st.text_input("이메일 *", placeholder="example@email.com")
        
        # 선택 입력 필드
        phone = st.text_input("전화번호", placeholder="010-0000-0000")
        portfolio = st.text_input("포트폴리오 링크", placeholder="https://github.com/username")
        
        # 제출 버튼
        submitted = st.form_submit_button("다음 단계로")
        
        if submitted:
            # 필수 필드 검증
            if not name or not email:
                st.error("이름과 이메일은 필수 입력 항목입니다.")
            else:
                # 기본 정보 저장
                st.session_state.basic_info = {
                    "name": name,
                    "email": email,
                    "phone": phone,
                    "portfolio": portfolio
                }
                # 다음 단계로 진행
                st.session_state.step = 2
                st.rerun()

# 챗봇 대화 (step 2)
elif st.session_state.step == 2:
    # 이전 대화 내용 표시
    for message in st.session_state.chat_history:
        with st.chat_message(message["role"]):
            st.write(message["content"])
    
    # 현재 질문이 있는 경우
    if st.session_state.current_question < len(questions):
        current_q = questions[st.session_state.current_question]
        
        # 사용자 응답 입력
        user_input = st.chat_input(f"{current_q}")
        
        if user_input:
            # 사용자 응답 저장
            st.session_state.chat_history.append({"role": "user", "content": user_input})
            
            # 응답이 충분한지 확인하고 구조화된 데이터 추출
            prompt = f"""
            다음은 이력서 작성을 위한 대화입니다.
            질문: {current_q}
            응답: {user_input}
            
            이 응답이 충분한 정보를 담고 있는지 평가하고, 구조화된 데이터를 추출해주세요.
            응답 형식:
            SUFFICIENT/INSUFFICIENT
            ---
            [구조화된 데이터]
            """
            
            response = model.generate_content(prompt)
            evaluation, structured_data = response.text.split("---")
            evaluation = evaluation.strip()
            
            if "SUFFICIENT" in evaluation:
                # 구조화된 데이터 저장
                current_step = st.session_state.current_question
                if current_step == 0:  # 직무 정보
                    st.session_state.resume_data["job_info"] = user_input
                elif current_step == 1:  # 경력
                    st.session_state.resume_data["experience"].append(user_input)
                elif current_step == 2:  # 프로젝트
                    st.session_state.resume_data["projects"].append(user_input)
                elif current_step == 3:  # 기술 스택
                    skills = [skill.strip() for skill in user_input.split(",")]
                    st.session_state.resume_data["skills"].extend(skills)
                elif current_step == 4:  # 자기소개
                    st.session_state.resume_data["summary"] = user_input
                
                # 다음 질문으로 진행
                st.session_state.current_question += 1
                if st.session_state.current_question < len(questions):
                    next_q = questions[st.session_state.current_question]
                    st.session_state.chat_history.append({"role": "assistant", "content": next_q})
            else:
                # 추가 정보 요청
                follow_up = f"좋은 정보네요! 조금 더 자세히 알려주실 수 있을까요? {current_q}"
                st.session_state.chat_history.append({"role": "assistant", "content": follow_up})
            
            st.rerun()
    else:
        # 모든 질문이 완료된 경우
        st.success("모든 정보가 수집되었습니다! 이력서를 생성하는 중입니다...")
        
        # 이력서 생성
        resume_text = generate_resume()
        
        # 이력서 표시
        st.text_area("생성된 이력서", resume_text, height=600)
        
        # 다운로드 버튼
        st.download_button(
            label="이력서 다운로드",
            data=resume_text,
            file_name=f"resume_{st.session_state.basic_info['name']}.txt",
            mime="text/plain"
        )

# 재시작 버튼 (항상 하단에 표시)
st.markdown("---")  # 구분선
if st.button("처음부터 다시 시작", type="primary"):
    reset_session_state()
    st.experimental_rerun() 