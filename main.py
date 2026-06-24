import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# 1. 환경 설정
plt.rcParams['font.family'] = 'Malgun Gothic' # 맥(Mac)이라면 'AppleGothic'
plt.rcParams['axes.unicode_minus'] = False

df = pd.read_csv('movie_metadata.csv', low_memory=False)
df.columns = df.columns.str.strip()

required_cols = [
    'title', 'budget', 'revenue', 'vote_average', 'vote_count', 
    'genres_list', 'release_date', 
    'Star1', 'Star2', 'Star3', 'Star4' 
]

# 존재하는 컬럼만 선택
existing_cols = [c for c in required_cols if c in df.columns]
df = df[existing_cols].copy()

if 'genres_list' in df.columns:
    df.rename(columns={'genres_list': 'genres'}, inplace=True)

# 데이터 타입 변환
df['budget'] = pd.to_numeric(df['budget'], errors='coerce')
df['revenue'] = pd.to_numeric(df['revenue'], errors='coerce')
df['vote_count'] = pd.to_numeric(df['vote_count'], errors='coerce')
df['vote_average'] = pd.to_numeric(df['vote_average'], errors='coerce')
df['release_date'] = pd.to_datetime(df['release_date'], errors='coerce')

# 기본 필터링: 예산/수익 1만 달러 이상, 투표수 100개 이상
df = df[(df['budget'] > 10000) & (df['revenue'] > 10000) & (df['vote_count'] > 100)].copy()

print(f"전처리 완료 데이터 개수: {len(df)}개")

# 배우의 배신 (Part 1: 배우 데이터 분석)
print("\n--- [1] 배우 티켓파워 분석 시작 ---")

df_actor = df[['title', 'release_date', 'revenue', 'budget', 'Star1', 'Star2', 'Star3', 'Star4']].copy()
df_actor = df_actor.dropna(subset=['release_date', 'Star1'])

# 1. 배우 데이터 재구조화 (Melt)
df_melted = pd.melt(
    df_actor, 
    id_vars=['title', 'release_date', 'revenue', 'budget'], 
    value_vars=['Star1', 'Star2', 'Star3', 'Star4'], 
    var_name='Star_Rank', 
    value_name='Actor'
)
df_melted = df_melted.dropna(subset=['Actor'])

# 2. 배우별 과거 흥행 성적 계산 (Expanding)
df_melted = df_melted.sort_values(by=['Actor', 'release_date'])

# "이번 영화 찍기 전까지 내 평균 수익은 얼마였지?"
df_melted['prev_avg_revenue'] = df_melted.groupby('Actor')['revenue'].transform(
    lambda x: x.shift(1).expanding().mean()
)

# 신인 배우 제거
df_analyzed = df_melted.dropna(subset=['prev_avg_revenue'])
# (Star1 주연 배우만)
main_actors = df_analyzed[df_analyzed['Star_Rank'] == 'Star1'].copy()

# 상관계수 확인
if not main_actors.empty:
    corr = main_actors[['prev_avg_revenue', 'revenue']].corr().iloc[0, 1]
    print(f"분석 결과: 주연 배우의 과거 흥행 성적과 이번 영화 수익의 상관계수 = {corr:.2f}")

    # 4. 시각화: 기대 수익 vs 실제 수익
    plt.figure(figsize=(10, 6))
    sns.scatterplot(x='prev_avg_revenue', y='revenue', data=main_actors, alpha=0.3)
    sns.regplot(x='prev_avg_revenue', y='revenue', data=main_actors, scatter=False, color='red')

    plt.title(f'배우의 이름값(과거 성적)과 실제 영화 흥행의 관계 (Corr: {corr:.2f})')
    plt.xlabel('배우의 과거 평균 흥행 수익 (Expectation)')
    plt.ylabel('이번 영화 실제 수익 (Reality)')
    plt.xscale('log')
    plt.yscale('log')
    plt.grid(True, alpha=0.3)
    plt.show()

    # 5. 가성비/거품 배우 추출
    main_actors['performance_ratio'] = main_actors['revenue'] / main_actors['prev_avg_revenue']
    
    # 3편 이상 찍은 배우만 대상
    main_actors = main_actors[main_actors.groupby('Actor')['Actor'].transform('count') >= 3]
    
    print("\n=== 기대 이상으로 대박 낸 배우 (가성비 갑) ===")
    print(main_actors.sort_values(by='performance_ratio', ascending=False)[['Actor', 'title', 'performance_ratio']].head(5))

    print("\n=== 이름값 못하고 쪽박 찬 배우 (거품) ===")
    print(main_actors.sort_values(by='performance_ratio', ascending=True)[['Actor', 'title', 'performance_ratio']].head(5))
else:
    print("데이터 부족으로 배우 분석을 수행할 수 없습니다.")



# 돈의 배신 (Part 2: 제작비 vs 평점)
print("\n--- [2] 제작비 vs 평점 분석 시작 ---")

# 1. 예산을 5개 등급으로 나눔
df['Budget_Class'] = pd.qcut(df['budget'], q=5, labels=['매우 낮음', '낮음', '중간', '높음', '매우 높음'], duplicates='drop')

# 2. 등급별 평균 계산
budget_analysis = df.groupby('Budget_Class')[['budget', 'vote_average']].mean().reset_index()

# 3. 이중 축 그래프
fig, ax1 = plt.subplots(figsize=(10, 6))

sns.barplot(x='Budget_Class', y='budget', data=budget_analysis, ax=ax1, alpha=0.6, palette='Blues')
ax1.set_ylabel('평균 제작비 (단위: $)', color='blue', fontsize=12)
ax1.tick_params(axis='y', labelcolor='blue')

ax2 = ax1.twinx()
sns.lineplot(x='Budget_Class', y='vote_average', data=budget_analysis, ax=ax2, color='red', marker='o', linewidth=3)
ax2.set_ylabel('평균 평점 (10점 만점)', color='red', fontsize=12)
ax2.tick_params(axis='y', labelcolor='red')
ax2.set_ylim(5, 9) # 평점 범위 조정

plt.title('돈을 많이 쓰면(블록버스터) 영화가 더 재밌어질까?', fontsize=15, fontweight='bold')
plt.show()


# 흥행의 배신 (Part 3: 매출 vs 평점)
print("\n--- [3] 매출 vs 평점 분석 시작 ---")

# 1. 상관계수 계산
corr_score = df[['revenue', 'vote_average']].corr().iloc[0, 1]

# 2. 산점도 + 회귀선 시각화
plt.figure(figsize=(10, 6))

# 장르 데이터 처리 ('['Action', 'Thriller']' 형태 문자열 처리)
if 'genres' in df.columns:
    df['Main_Genre'] = df['genres'].astype(str).apply(lambda x: x.replace("[", "").replace("]", "").replace("'", "").split(',')[0].strip())
    top_genres = df['Main_Genre'].value_counts().head(5).index
    df_top = df[df['Main_Genre'].isin(top_genres)]
    
    sns.scatterplot(x='revenue', y='vote_average', data=df_top, hue='Main_Genre', alpha=0.5, palette='Set2')
else:
    # 장르 컬럼 없으면 그냥 찍기
    sns.scatterplot(x='revenue', y='vote_average', data=df, alpha=0.5)

sns.regplot(x='revenue', y='vote_average', data=df, scatter=False, color='black', line_kws={"linestyle": "--"})

plt.xscale('log')
plt.title(f'흥행과 작품성(평점)은 비례할까? (상관계수: {corr_score:.2f})', fontsize=15, fontweight='bold')
plt.xlabel('영화 매출 (Revenue, Log Scale)')
plt.ylabel('평점 (Vote Average)')
plt.grid(True, alpha=0.3)
plt.show()