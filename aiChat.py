import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
import io
import base64
import imageio
from groq import Groq

# 1. 페이지 기본 설정
st.set_page_config(page_title="Groq AI 디자인 챗봇", page_icon="💬", layout="centered")

# --- 🌀 [추가] 파이썬으로 움직이는 제너러티브 아트 GIF 생성 및 배경 주입 함수 ---
@st.cache_data # 앱이 실행될 때 한 번만 무거운 애니메이션 연산을 수행하고 캐싱합니다.
def generate_moving_python_art_bg():
    frames = []
    num_frames = 20  # 프레임 수 (늘릴수록 부드러워지지만 로딩 시간이 길어집니다)
    
    t = np.linspace(0, 2 * np.pi * 5, 500)
    R, r = 8.0, 1.0
    
    # 1) 시간에 따라 변화하는 매개변수를 이용해 프레임별 이미지 생성
    for f in range(num_frames):
        fig, ax = plt.subplots(figsize=(6, 6), facecolor='none')
        ax.axis('off')
        
        # 시간에 따른 동적 변화 (sin 함수를 활용해 부드럽게 돌아오는 루프 구현)
        phase = (f / num_frames) * 2 * np.pi
        d = 4.0 + np.sin(phase) * 1.5  # 스피로그래프의 늘어나는 깊이가 유기적으로 변화함
        
        # 수학적 나선형 곡선 연산
        x = (R - r) * np.cos(t) + d * np.cos((R - r) * t / r)
        y = (R - r) * np.sin(t) - d * np.sin((R - r) * t / r)
        
        # 매 프레임 색상 톤이 미세하게 변화하는 그라데이션 컬러 맵
        colors = plt.cm.cool(np.linspace(0, 1, len(t)))
        
        # 선 그리기 (움직이는 아트이므로 투명도를 0.1로 주어 시선을 방해하지 않게 아주 은은하게 표현)
        for i in range(0, len(t) - 1, 2):
            ax.plot(x[i:i+2], y[i:i+2], color=colors[i], alpha=0.1, linewidth=1.0)
            
        # 프레임을 메모리에 임시 저장 후 리스트에 담기
        buf = io.BytesIO()
        plt.savefig(buf, format='png', bbox_inches='tight', pad_inches=0, transparent=True, dpi=80)
        plt.close(fig)
        
        buf.seek(0)
        frames.append(imageio.imread(buf))
        
    # 2) 저장된 프레임들을 하나의 루프형 애니메이션 GIF 바이너리로 결합
    gif_buf = io.BytesIO()
    # duration=100ms (초당 10프레임 속도), loop=0 (무한 반복)
    imageio.mimsave(gif_buf, frames, format='gif', duration=100, loop=0)
    
    # 3) GIF를 Base64 문자열로 인코딩
    encoded = base64.b64encode(gif_buf.getvalue()).decode()
    
    # 4) CSS 주입 (무한 루프 GIF를 배경으로 깔고 가독성을 위해 글래스모피즘 필터 적용)
    bg_style = f"""
    <style>
    .stApp {{
        background-image: url("data:image/gif;base64,{encoded}");
        background-size: cover;
        background-position: center;
        background-repeat: no-repeat;
        background-attachment: fixed;
    }}
    /* 대화창 글자 가독성 보장을 위한 유리막 효과 */
    [data-testid="stChatMessage"] {{
        background-color: rgba(255, 255, 255, 0.75) !important;
        backdrop-filter: blur(10px);
        border-radius: 12px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.05);
        margin-bottom: 12px;
    }}
    @media (prefers-color-scheme: dark) {{
        [data-testid="stChatMessage"] {{
            background-color: rgba(30, 30, 30, 0.8) !important;
        }}
    }}
    </style>
    """
    return bg_style

# 움직이는 제너러티브 아트 배경 적용 (처음 로딩 시 몇 초간 계산 시간이 필요합니다)
with st.spinner("🎨 파이썬으로 움직이는 예술 배경을 그리는 중입니다..."):
    st.markdown(generate_moving_python_art_bg(), unsafe_allow_html=True)
# ------------------------------------------------------------------

st.title("💬 Groq AI 크리에이티브 챗봇")
st.caption("🚀 Powered by Groq LPU System | 디자인 & 파이썬 코딩 멘토")

# 2. 사이드바 설정 (API Key 및 모델/페르소나 변경)
with st.sidebar:
    st.header("🔑 기본 설정")
    groq_api_key = st.text_input("Groq API Key를 입력하세요", type="password")
    
    # 2026년 현재 사용 가능한 최신 모델 라인업으로 구성
    model_options = [
        "openai/gpt-oss-20b",  # Llama 3.1 8B의 공식 초고속 대체 모델
        "qwen/qwen3.8-27b",    # 고성능 추론 및 코딩용 모델
    ]
    selected_model = st.selectbox("사용할 AI 모델 선택", model_options, index=0)
    
    st.markdown("---")
    st.header("🎭 AI 페르소나 설정")
    system_prompt = st.text_area(
        "AI의 역할을 정의해 보세요:",
        value=(
            "너는 홍익대학교 디자인 전공 학생들을 돕는 친절하고 창의적인 'AI 디자인 & 파이썬 멘토'야. "
            "시각 디자인, 컬러 팔레트, 타이포그래피, UI/UX 아이디어뿐만 아니라 "
            "디자인을 구현하기 위한 파이썬 코드도 알기 쉽게 설명해 줘."
        ),
        height=150
    )
    
    st.markdown("---")
    if st.button("🗑️ 대화 내용 초기화", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# 3. 대화 기록(Session State) 초기화
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "안녕하세요! 디자인 아이디어 브레인스토밍부터 파이썬 코드 작성까지 무엇이든 물어보세요. 어떤 작업을 도와드릴까요? 🎨"
        }
    ]

# 4. 화면에 기존 대화 기록 출력
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# 5. 사용자 채팅 입력 및 AI 응답 처리
if prompt := st.chat_input("메시지를 입력하세요... (예: 바우하우스 스타일의 컬러 팔레트 추천해 줘)"):
    
    # API 키 확인
    if not groq_api_key:
        st.warning("⚠️ 먼저 왼쪽 사이드바에 Groq API Key를 입력해 주세요!")
        st.stop()
    
    # 5-1. 사용자 메시지 화면 표시 및 세션 저장
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
        
    # 5-2. Groq API 호출하여 AI 응답 생성
    with st.chat_message("assistant"):
        with st.spinner(f"{selected_model} 모델이 생각하는 중..."):
            try:
                client = Groq(api_key=groq_api_key)
                
                # 시스템 프롬프트 + 이전 대화 내역 결합
                api_messages = [{"role": "system", "content": system_prompt}]
                for m in st.session_state.messages:
                    api_messages.append({"role": m["role"], "content": m["content"]})
                
                # 선택된 모델로 동적 호출
                completion = client.chat.completions.create(
                    model=selected_model,
                    messages=api_messages,
                    temperature=0.7,
                    max_tokens=2048,
                )
                
                clean_response = completion.choices[0].message.content.strip()
                # 최종 응답 출력 및 세션에 저장
                st.markdown(clean_response)
                st.session_state.messages.append({"role": "assistant", "content": clean_response})
            except Exception as e:
                st.error(f"에러가 발생했습니다: {e}")
