import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os

from matplotlib import font_manager, rc
import platform

# 한글 폰트 설정
if platform.system() == 'Windows':
    rc('font', family='Malgun Gothic')
elif platform.system() == 'Darwin':  # macOS
    rc('font', family='AppleGothic')
else:  # Linux (Streamlit Cloud 포함)
    rc('font', family='NanumGothic')

plt.rcParams['axes.unicode_minus'] = False

# 1. 파일 경로 고정 및 디렉토리 설정
current_dir = os.path.dirname(os.path.abspath(__file__))
os.chdir(current_dir)

def load_movie_data():
    file_path = 'movie_features_analyzed.csv'
    if os.path.exists(file_path):
        try:
            df = pd.read_csv(file_path, encoding='utf-8-sig')
        except:
            df = pd.read_csv(file_path, encoding='cp949')
        
        # [수정] 국가 정보가 비어있는 경우 '정보 없음'으로 채우기
        df['country'] = df['country'].fillna('정보 없음')
        return df
    else:
        st.error(f"⚠️ '{file_path}' 파일을 찾을 수 없습니다!")
        return pd.DataFrame()

# 2. 페이지 설정
st.set_page_config(page_title="DATAFLIX", layout="centered")

#  1A1C24
# 배경색 및 텍스트 색상 커스텀 CSS
st.markdown("""
    <style>
    /* 메인 배경색 검정 */
    .stApp {
        background-color: #111827;
        color: #FFFFFF;
        font-family: 'Pretendard', sans-serif;
    }
            
    /* 익스펜더(카드) 스타일 커스텀 */
    .stExpander {
    background-color: #1A1C24 !important;
    border: 1px solid rgba(255, 255, 255, 0.1) !important;
    border-radius: 12px !important;
    margin-bottom: 1rem !important;
    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3);
    overflow: hidden;
    }

            
/* 상단 Header 부분 (TOP 1, TOP 2 표시바) */
.stExpander details summary {
    background-color: #262730 !important; /* 헤더만 살짝 더 밝게 */
    color: #A0A0A0 !important;
    font-weight: 600;
    padding: 10px 15px !important;
}
    
    /* 헤더/서브헤더 텍스트 색상 */
    h1, h2, h3, h4, h5, h6, p, span {
        color: #FFFFFF !important;
    }
            
    div.stButton > button {
    background-color: #E50914 !important;
    color: white !important;
    border: none;
    font-weight: bold;
    height: 3em;
    transition: 0.3s;        
    }
    div.stButton > button:hover {
    background-color: #B20710 !important;
    }

    /* 슬라이더 라벨 및 텍스트 가이드 */
    .stSlider [data-baseweb="slider"] {
        margin-bottom: 20px;
    }
    
    /* 카드(Expander) 스타일 조정 */
    .streamlit-expanderHeader {
        background-color: #262730 !important;
        color: white !important;
        border-radius: 5px;
    }
    .streamlit-expanderContent {
        background-color: #1A1C23 !important;
        border: 1px solid #333;
    }

    /* 슬라이더 가이드 텍스트 색상 (HTML 부분) */
    .slider-guide {
        font-size: 0.85rem; 
        color: #BBBBBB !important;
    }
    </style>
    """, unsafe_allow_html=True)
st.title("🎬 맞춤형 영화 추천 서비스")

# 3. 상단 필터
st.subheader("📌 검색 필터")
col_f1, col_f2 = st.columns(2)
with col_f1:
    only_korean = st.checkbox("📍 한국 영화만 보기")
with col_f2:
    exclude_adult = st.checkbox("🔞 19금 영화 제외", value=True)

st.divider()

# 4. 취향 선택 (가로형 라디오 버튼 + 툴팁 적용)

options = ["매우 좋다", "좋다", "보통", "아니다", "매우 아니다"]
score_values = {"매우 아니다": 1, "아니다": 3, "보통": 5, "좋다": 8, "매우 좋다": 10}

# 4. 취향 선택 (슬라이더 적용)
st.subheader("💡 선호하는 정도를 조절해주세요")
st.info("왼쪽(중요하지 않음)에서 오른쪽(매우 중요함)으로 슬라이더를 움직여보세요.")


# 슬라이더 생성 함수
def movie_analysis_slider(label, key, left_label, right_label, help_text):
    st.markdown(f"#### {label}") # 항목 제목
    val = st.slider(
        label=label, 
        min_value=1, 
        max_value=10, 
        value=5, 
        step=1, 
        key=key, 
        help=help_text,
        label_visibility="collapsed" # 중복 제목 숨기기
    )
    # 슬라이더 양 끝에 가이드 텍스트 배치
    st.markdown(
        f"""
        <div style="display: flex; justify-content: space-between; margin-top: -15px; margin-bottom: 25px;">
            <span style="font-size: 0.85rem; color: #666;">{left_label}</span>
            <span style="font-size: 0.85rem; color: #666;">{right_label}</span>
        </div>
        """, unsafe_allow_html=True
    )
    return val

# 5가지 항목 슬라이더 배치
q1 = movie_analysis_slider("🕹️ 오락성 (Entertainment)", "slider_ent", "지루함", "도파민 폭발", "시간 가는 줄 모르는 재미")
q2 = movie_analysis_slider("🎨 작품성 (Artistry)", "slider_art", "가벼움", "철학적 거장", "연출과 메시지의 깊이")
q3 = movie_analysis_slider("💡 독창성 (Originality)", "slider_orig", "뻔한 클리셰", "충격적 신선함", "기존 영화와 차별화된 소재")
q4 = movie_analysis_slider("⛰️ 스케일 (Scale)", "slider_scale", "소소한 일상", "압도적 웅장함", "시각적 규모와 서사")
q5 = movie_analysis_slider("😭 감동 (Emotion)", "slider_emo", "무덤덤함", "깊은 여운과 눈물", "정서적 울림")

st.divider()

def draw_radar_chart(movie_values, user_values=None):
    labels = ['오락성', '작품성', '독창성', '스케일', '감동']
    values = movie_values.tolist()

    # 레이더 차트는 처음 값을 마지막에 다시 붙여야 함
    values += values[:1]
    angles = np.linspace(0, 2 * np.pi, len(labels), endpoint=False).tolist()
    angles += angles[:1]

    fig, ax = plt.subplots(figsize=(2.5, 2.5), subplot_kw=dict(polar=True))
    fig.patch.set_facecolor('#1A1C23')
    ax.set_facecolor('#1A1C23')

    # 영화 기준
    ax.plot(angles, values, linewidth=2, color='#E50914')
    ax.fill(angles, values, color='#E50914', alpha=0.25)

    # 사용자 취향 (선택)
    if user_values is not None:
        user_vals = user_values.tolist()
        user_vals += user_vals[:1]
        ax.plot(angles, user_vals, linewidth=2, color='#BBBBBB', linestyle='--')

    ax.set_thetagrids(np.degrees(angles[:-1]), labels, fontsize=8)
    ax.set_ylim(0, 10)
    ax.tick_params(colors='white', labelsize=12)
    ax.grid(color='#444444', linewidth=0.5)

    # 커스텀 범례 (텍스트 + 색상)
    ax.text(0.5, -0.25, '━  영화 특성', transform=ax.transAxes,
        color='#E50914', fontsize=12, ha='right')

    ax.text(0.5, -0.25, '  ---  내 취향', transform=ax.transAxes,
        color='#BBBBBB', fontsize=12, ha='left')

    return fig


# # 5. 추천 실행
if st.button("🚀 나에게 맞는 영화 추천받기", use_container_width=True):
    df = load_movie_data()
    
    if not df.empty:
        # --- 필터링 로직 ---
        if exclude_adult:
            df = df[df['adult'].astype(str).str.upper() == 'FALSE']
            
        if only_korean:
            df = df[df['country'].fillna('').str.contains('South Korea', case=False)]
        
        if df.empty:
            st.warning("⚠️ 해당 조건(필터)에 맞는 영화가 없습니다. 필터를 해제해보세요!")
        else:
            # --- 유사도 계산 로직 ---
            user_vector = np.array([q1, q2, q3, q4, q5])
            
            feature_cols = ['entertainment', 'artistry', 'originality', 'scale', 'emotion']
            movie_vectors = df[feature_cols].fillna(0).values
            
            # 유클리드 거리 계산
            distances = np.linalg.norm(movie_vectors - user_vector, axis=1)
            df['distance'] = distances
            
            recommendations = df.sort_values(by='distance').head(5)
            
            st.balloons()
            st.info(f"🎯 총 {len(df)}개의 영화 중 당신의 취향과 가장 유사한 TOP 5입니다.")
            
            # 결과 출력
            for i, (idx, row) in enumerate(recommendations.iterrows()):
                similarity = max(0, int(100 - (row['distance'] * 5)))
                is_adult_val = str(row['adult']).upper()
                adult_display = "🔞 성인용" if is_adult_val == 'TRUE' else ""
                with st.expander(f"TOP {i+1}", expanded=True):
                    c1, c2 = st.columns([2, 1])
                    with c1:
                        st.markdown(f"<h2 style='margin: -10;'>{row['title']}</h2>", unsafe_allow_html=True)
                        # 국가가 '정보 없음'으로 처리되어 출력됨
                        st.write(f"**🌍 국가:** {row['country']} {adult_display}")
                        # st.caption(f"오락:{row['entertainment']} / 작품:{row['artistry']} / 독창:{row['originality']} / 스케일:{row['scale']} / 감동:{row['emotion']}")
                        
                        # 1. 상단 여백 조절 (원하시는 대로 아래로 내림)
                        st.markdown('<div style="margin-top: -5px;"></div>', unsafe_allow_html=True)

                        # 일치율, 숫자, 막대 그래프를 하나의 HTML 덩어리로 구현

                        st.markdown(f"""
                            <div style="line-height: 1.0; font-family: sans-serif;">
                                <p style="margin: 0px 0px 4px 0px; font-size: 14px; font-weight: bold;">일치율</p>
                                <h1 style="margin: -20px 0px 4px 0px; color: #333333; font-size: 36px;">{similarity}%</h1>
                                <div style="margin: -16px 0px 4px 0px;
                                            width: 300px;
                                            background-color: #333333;
                                            border-radius: 10px;
                                            height: 8px;">
                                    <div style="width: {similarity}%;
                                                background-color: #E50914;
                                                height: 8px;
                                                border-radius: 10px;"></div>
                                </div>

                            </div>
                        """, unsafe_allow_html=True)
                    with c2:
                        movie_vector = np.array([
                            row['entertainment'],
                            row['artistry'],
                            row['originality'],
                            row['scale'],
                            row['emotion']
                        ])

                        user_vector = np.array([q1, q2, q3, q4, q5])

                        radar_fig = draw_radar_chart(movie_vector, user_vector)
                        st.pyplot(radar_fig, transparent=True)