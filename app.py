import os
import matplotlib.font_manager as fm
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import streamlit as st

st.set_page_config(
    page_title="부산광역시 시간대별·행정동별 인구이동 패턴 분석",
    page_icon="📊",
    layout="wide",
)


def configure_korean_font() -> None:
    """리눅스/로컬 환경에 설치된 한글 폰트를 찾아 Matplotlib에 적용"""
    font_dirs = ["/usr/share/fonts", "/System/Library/Fonts", "C:/Windows/Fonts"]
    candidates = []
    for d in font_dirs:
        if os.path.exists(d):
            for f in fm.findSystemFonts(fontpaths=[d]):
                low = os.path.basename(f).lower()
                if any(k in low for k in ["nanum", "malgun", "applegothic", "noto"]):
                    candidates.append(f)

    preferred = [
        f
        for f in candidates
        if "nanumbarungothic" in os.path.basename(f).lower()
        or "nanumgothic" in os.path.basename(f).lower()
    ]
    chosen = preferred if preferred else candidates

    for font_path in chosen:
        try:
            fm.fontManager.addfont(font_path)
        except Exception:
            pass

    if chosen:
        prop = fm.FontProperties(fname=chosen[0])
        plt.rcParams["font.family"] = prop.get_name()
    else:
        plt.rcParams["font.family"] = "NanumBarunGothic"

    plt.rcParams["axes.unicode_minus"] = False


configure_korean_font()

CSV_FILENAME = "부산광역시_시간대_행정동별 인구이동건수_20220630.csv"


def assign_time_segment(hour: int) -> str:
    if 0 <= hour <= 5:
        return "심야"
    elif 6 <= hour <= 11:
        return "오전"
    elif 12 <= hour <= 17:
        return "오후"
    else:
        return "야간"


def find_csv_path() -> str | None:
    """현재 디렉토리 및 app.py와 같은 디렉토리에서 CSV 파일 경로 탐색"""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    candidate_paths = [
        os.path.join(os.getcwd(), CSV_FILENAME),
        os.path.join(base_dir, CSV_FILENAME),
        CSV_FILENAME,
    ]
    for path in candidate_paths:
        if os.path.exists(path):
            return path

    for folder in [os.getcwd(), base_dir]:
        if os.path.isdir(folder):
            for fname in os.listdir(folder):
                if fname.endswith(".csv") and "인구이동" in fname:
                    return os.path.join(folder, fname)
    return None


@st.cache_data
def load_csv_file(source) -> pd.DataFrame:
    encodings = ["cp949", "euc-kr", "utf-8-sig", "utf-8"]
    last_err = None
    for enc in encodings:
        try:
            if hasattr(source, "seek"):
                source.seek(0)
            df = pd.read_csv(source, encoding=enc)
            break
        except Exception as e:
            last_err = e
    else:
        raise RuntimeError(f"CSV 파일을 읽을 수 없습니다: {last_err}")

    df["기준연월"] = df["기준연월"].astype(str)
    df["시간대"] = df["시간대"].astype(int)
    df["이동건수"] = pd.to_numeric(df["이동건수"], errors="coerce")
    df["행정동명_원본"] = df["행정동명"].astype(str)
    df["행정동명"] = df["행정동명_원본"].replace("일광면", "일광읍")
    df["시간대구간"] = df["시간대"].apply(assign_time_segment)
    return df


# 사이드바 구성
st.sidebar.title("분석 메뉴")
menu = st.sidebar.radio(
    "확인할 항목을 선택하세요",
    [
        "분석 개요",
        "데이터 탐색(EDA)",
        "행정동별 데이터 분석",
        "결과 해석 및 전략 제안",
        "데이터 원본",
    ],
)

st.sidebar.markdown("---")
st.sidebar.markdown("**데이터 기준:** 2022년 4월 ~ 6월 (2분기)")
st.sidebar.markdown(f"**자료:** `{CSV_FILENAME}`")
st.sidebar.caption("작성자: 경영정보학과 류연성 (20221191)")

# CSV 자동 로드
auto_csv_path = find_csv_path()
df = None
data_source_label = ""

if auto_csv_path is not None:
    df = load_csv_file(auto_csv_path)
    data_source_label = f"자동 로드됨 (`{os.path.basename(auto_csv_path)}`)"
else:
    st.sidebar.warning("저장소에서 CSV를 찾지 못했습니다. 파일을 업로드해 주세요.")
    uploaded = st.sidebar.file_uploader("인구이동 CSV 업로드", type=["csv"])
    if uploaded is not None:
        df = load_csv_file(uploaded)
        data_source_label = f"업로드됨 (`{uploaded.name}`)"

if df is None:
    st.title("📊 부산광역시 시간대별·행정동별 인구이동 패턴 분석")
    st.error(
        f"`{CSV_FILENAME}` 파일이 발견되지 않았습니다. GitHub 저장소(`app.py`와 같은 위치)에 CSV 파일을 올려주세요."
    )
    st.stop()

# 핵심 지표 계산
dong_count = df["행정동명"].nunique()
total_rows = len(df)
total_move = int(df["이동건수"].sum())
mean_move = df["이동건수"].mean()
median_move = df["이동건수"].median()

dong_sum = df.groupby("행정동명")["이동건수"].sum().sort_values(ascending=False)
top_dong_name = dong_sum.index[0]
top_dong_val = int(dong_sum.iloc[0])

hour_mean = df.groupby("시간대")["이동건수"].mean().sort_values(ascending=False)
peak_hour = int(hour_mean.index[0])
peak_hour_val = hour_mean.iloc[0]

junggwan_df = df[df["행정동명"] == "정관읍"]
junggwan_sum = int(junggwan_df["이동건수"].sum()) if len(junggwan_df) > 0 else 0
junggwan_mean = junggwan_df["이동건수"].mean() if len(junggwan_df) > 0 else 0.0


# 1. 분석 개요
if menu == "분석 개요":
    st.title("📊 부산광역시 시간대별·행정동별 인구이동 패턴 분석")
    st.caption("시간대별·행정동별 인구이동 분포를 통한 생활권 특성 파악 및 상권·교통 전략 도출")
    st.markdown("---")

    st.subheader("1. 기획 의도")
    st.write(
        "부산광역시의 2022년 2분기(4~6월) 시간대별·행정동별 인구이동 데이터를 분석하여 "
        "생활권의 역동성과 지역별 공간적 특성(주거·신도시형, 대학가·생활권형, 상업·도심형 등)을 파악하고, "
        "대중교통 운영 최적화 및 지역 맞춤형 상권·서비스 전략을 검토하는 것을 목적으로 합니다."
    )

    st.subheader("분석 목적")
    st.write(
        "행정동별 총 이동건수와 시간대별 이동 추이를 함께 살펴보면, "
        "유동인구 규모가 큰 거점 지역과 시간대별로 피크가 다르게 나타나는 생활권을 구분할 수 있습니다."
    )

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("분석 행정동 수", f"{dong_count}개")
    c2.metric("전체 관측 행 수", f"{total_rows:,}행")
    c3.metric("총 인구이동건수", f"{total_move:,}건")
    c4.metric("건당 평균 / 중앙값", f"{mean_move:,.0f} / {median_move:,.0f}")

    st.subheader("핵심 관찰")
    k1, k2 = st.columns(2)
    k1.metric("누적 이동건수 최다 지역", top_dong_name, f"↑ {top_dong_val:,}건")
    k2.metric("평균 이동건수 최고 시간대", f"{peak_hour}시", f"↑ {peak_hour_val:,.0f}건")

    st.markdown("#### 왜 '정관읍'이 가장 높게 나타날까?")
    st.write(
        f"**정관읍**은 2분기 누적 이동건수 **{junggwan_sum:,}건**(시간대별 평균 약 **{junggwan_mean:,.0f}건**)으로 전체 행정동 중 가장 높게 집계됩니다. "
        "일반적인 소규모 도심 '동'과 달리 대규모 신도시 주거단지와 생활권이 넓게 형성된 '읍' 단위 지역이라 "
        "일상적인 생활·통근·주거권 이동이 꾸준히 누적되기 때문입니다."
    )

    st.info(
        f"**해석 시 유의사항:** 현재 `{data_source_label}` 기준으로 집계되었습니다. "
        "2022년 6월 기장군 일광면이 '일광읍'으로 승격된 행정구역 명칭 차이는 전처리 단계에서 '일광읍'으로 통합했습니다."
    )


# 2. 데이터 탐색(EDA)
elif menu == "데이터 탐색(EDA)":
    st.title("🔍 데이터 탐색(EDA) 및 전처리")
    st.caption("기초통계량 분포 확인, 결측치 점검, 시간대구간 파생변수 생성 및 행정동 명칭 통합")
    st.markdown("---")

    st.subheader("기초통계량 및 분포 특성")
    c1, c2, c3 = st.columns(3)
    c1.metric(
        "결측치 합계",
        f"{int(df[['기준연월', '시간대', '행정동코드', '행정동명', '이동건수']].isna().sum().sum()):,}개",
    )
    c2.metric("이동건수 평균", f"{mean_move:,.2f}건")
    c3.metric("이동건수 중앙값(50%)", f"{median_move:,.2f}건")

    st.write(
        f"이동건수 **평균({mean_move:,.0f}건)**이 **중앙값({median_move:,.0f}건)**보다 높게 나타나 "
        "특정 행정동과 시간대에 이동량이 집중되는 **오른쪽 꼬리가 긴 분포(양의 왜도)**를 보입니다."
    )

    with st.expander("이동건수 기초통계량(describe) 보기"):
        st.dataframe(df["이동건수"].describe().to_frame().T, use_container_width=True)

    st.subheader("데이터 전처리 내역")
    st.markdown(
        """
        * **시간대구간 파생변수 생성**: 24시간(`0~23시`)을 생활 리듬에 맞춰 `심야(0~5시)`, `오전(6~11시)`, `오후(12~17시)`, `야간(18~23시)`으로 구분했습니다.
        * **행정동 명칭 통합**: 관측 행 수 점검 과정에서 확인된 `일광면` → `일광읍` 명칭 차이를 하나로 통합했습니다.
        """
    )

    ilgwang_raw = df[df["행정동명_원본"].str.contains("일광", na=False)]
    if len(ilgwang_raw) > 0:
        with st.expander("일광면 → 일광읍 명칭 통합 점검 내역 보기"):
            st.dataframe(
                ilgwang_raw.groupby(["기준연월", "행정동명_원본", "행정동명"], as_index=False)
                .size()
                .rename(columns={"size": "관측행수"}),
                use_container_width=True,
            )

    col_left, col_right = st.columns(2)
    with col_left:
        st.markdown("#### 기준연월별 요약")
        m_sum = df.groupby("기준연월", as_index=False)["이동건수"].agg(
            관측행수="count",
            총이동건수="sum",
            평균이동건수="mean",
        )
        st.dataframe(m_sum, use_container_width=True)

    with col_right:
        st.markdown("#### 시간대구간별 요약")
        order = ["심야", "오전", "오후", "야간"]
        s_sum = df.groupby("시간대구간", as_index=False)["이동건수"].agg(
            관측행수="count",
            총이동건수="sum",
            평균이동건수="mean",
        )
        s_sum["시간대구간"] = pd.Categorical(s_sum["시간대구간"], categories=order, ordered=True)
        s_sum = s_sum.sort_values("시간대구간")
        st.dataframe(s_sum, use_container_width=True)


# 3. 행정동별 데이터 분석
elif menu == "행정동별 데이터 분석":
    st.title("📈 행정동별·시간대별 인구이동 시각화")
    st.caption("월별 총 이동량, 상위/하위 10개 행정동 및 대표 행정동 시간대 패턴 비교")
    st.markdown("---")

    selected_months = st.multiselect(
        "분석할 기준연월 선택",
        options=sorted(df["기준연월"].unique().tolist()),
        default=sorted(df["기준연월"].unique().tolist()),
    )
    sub_df = df[df["기준연월"].isin(selected_months)] if selected_months else df

    # 1) 월별 총 이동건수
    st.subheader("1. 월별 총 인구이동량")
    monthly_traffic = sub_df.groupby("기준연월", as_index=False)["이동건수"].sum()
    fig1, ax1 = plt.subplots(figsize=(8, 4.2))
    sns.barplot(
        x="기준연월",
        y="이동건수",
        data=monthly_traffic,
        hue="기준연월",
        palette="Blues_d",
        legend=False,
        ax=ax1,
    )
    ax1.set_title("부산광역시 월별 총 인구이동량", fontsize=13, fontweight="bold")
    ax1.set_xlabel("기준연월")
    ax1.set_ylabel("총 이동건수")
    ax1.grid(True, axis="y", linestyle="--", alpha=0.5)
    plt.tight_layout()
    st.pyplot(fig1)

    # 2) 상위 / 하위 10개 행정동 비교
    st.subheader("2. 총 이동건수 상위 / 하위 10개 행정동")
    ranked_dongs = (
        sub_df.groupby("행정동명", as_index=False)["이동건수"]
        .sum()
        .sort_values(by="이동건수", ascending=False)
    )
    fig2, axes = plt.subplots(1, 2, figsize=(15, 5.5))

    sns.barplot(
        x="이동건수",
        y="행정동명",
        data=ranked_dongs.head(10),
        hue="행정동명",
        palette="Reds_r",
        legend=False,
        ax=axes[0],
    )
    axes[0].set_title("인구이동량 상위 10개 행정동", fontsize=12, fontweight="bold")
    axes[0].set_xlabel("총 이동건수")
    axes[0].set_ylabel("행정동명")
    axes[0].grid(True, axis="x", linestyle="--", alpha=0.5)

    sns.barplot(
        x="이동건수",
        y="행정동명",
        data=ranked_dongs.tail(10).sort_values(by="이동건수", ascending=True),
        hue="행정동명",
        palette="Purples",
        legend=False,
        ax=axes[1],
    )
    axes[1].set_title("인구이동량 하위 10개 행정동", fontsize=12, fontweight="bold")
    axes[1].set_xlabel("총 이동건수")
    axes[1].set_ylabel("행정동명")
    axes[1].grid(True, axis="x", linestyle="--", alpha=0.5)

    plt.tight_layout()
    st.pyplot(fig2)

    st.caption(
        "상위권에는 정관읍·기장읍 등 대규모 주거·생활 거점과 녹산동 등 산업·물류 거점이 포함되어, "
        "단일 상업 중심지보다 광역·생활권 이동 총량이 크게 나타나는 특징이 있습니다."
    )

    # 3) 대표 행정동 시간대별 패턴 비교
    st.subheader("3. 대표 행정동 시간대별 인구이동 패턴")
    available_dongs = sorted(sub_df["행정동명"].unique().tolist())
    default_targets = [d for d in ["정관읍", "대연3동", "광복동"] if d in available_dongs]
    target_dongs = st.multiselect(
        "비교할 행정동 선택",
        options=available_dongs,
        default=default_targets if default_targets else available_dongs[:3],
    )

    if target_dongs:
        pattern_df = (
            sub_df[sub_df["행정동명"].isin(target_dongs)]
            .groupby(["행정동명", "시간대"], as_index=False)["이동건수"]
            .mean()
        )
        fig3, ax3 = plt.subplots(figsize=(13, 5))
        sns.lineplot(
            x="시간대",
            y="이동건수",
            hue="행정동명",
            data=pattern_df,
            marker="o",
            linewidth=2.3,
            ax=ax3,
        )
        ax3.set_title("행정동별 시간대 평균 인구이동 패턴", fontsize=13, fontweight="bold")
        ax3.set_xlabel("시간대 (시)")
        ax3.set_ylabel("평균 이동건수")
        ax3.set_xticks(range(0, 24))
        ax3.grid(True, linestyle="--", alpha=0.6)
        ax3.legend(title="행정동명")
        plt.tight_layout()
        st.pyplot(fig3)

        st.markdown("#### 선택 행정동 요약 비교")
        summary_table = (
            sub_df[sub_df["행정동명"].isin(target_dongs)]
            .groupby("행정동명", as_index=False)["이동건수"]
            .agg(
                누적_이동건수="sum",
                시간대별_평균="mean",
                최대_이동건수="max",
                최소_이동건수="min",
            )
            .sort_values("누적_이동건수", ascending=False)
        )
        st.dataframe(summary_table, use_container_width=True)


# 4. 결과 해석 및 전략 제안
elif menu == "결과 해석 및 전략 제안":
    st.title("💡 결과 해석 및 전략 제안")
    st.caption("데이터 수치 기반 공간·시간대별 이동 특성 해석 및 교통·상권 활성화 전략")
    st.markdown("---")

    st.subheader("4.1 핵심 인사이트 (데이터 근거)")
    st.markdown(
        """
        * **이동량 집중과 분포 왜곡**: 전체 `이동건수` 평균(약 44.9만 건)이 중앙값(약 38.7만 건)을 상회하는 양의 왜도 분포를 보여, 소수 거점 행정동 및 특정 시간대에 이동 수요가 집중되는 구조를 확인했습니다.
        * **대표 행정동별 시공간 패턴 차이**:
          * **정관읍(신도시·주거 생활권형 — 누적 약 1.37억 건, 시간 평균 약 189.9만 건)**: 대규모 주거·생활권이 결합된 '읍' 단위 특성상 전반적인 이동 총량이 가장 높으며, 심야·야간(약 192만~202만 건)과 오전·생활 이동이 이어집니다.
          * **대연3동(대학가·생활권 혼합형 — 누적 약 1.05억 건, 시간 평균 약 145.5만 건)**: 오후(약 156.0만 건)와 야간(약 152.4만 건) 구간에서 높은 이동량을 유지하며 퇴근·하교 시간대 전후(18시 약 159.4만 건)에 활동이 집중됩니다.
          * **광복동(도심·상업 방문형 — 누적 약 540.8만 건, 시간 평균 약 7.5만 건)**: 절대 이동 총량은 상대적으로 작지만 심야(약 2.4만 건) 대비 오후(약 14.4만 건, 14시 약 15.3만 건)에 급증하는 전형적인 낮 시간대 방문·상권 집중 패턴을 보입니다.
        """
    )

    st.subheader("4.2 구체적 전략 제안")

    col_s1, col_s2 = st.columns(2)
    with col_s1:
        st.markdown("#### 🚌 공공·교통 및 인프라 전략")
        st.markdown(
            """
            * **거점-도심 연계 교통 효율화**: 이동 총량과 생활권 규모가 큰 `정관읍` 및 주요 생활 거점을 대상으로, 출퇴근·등하교 및 귀가 이동이 몰리는 시간대에 맞춰 노선 배차 간격과 환승 연계를 점검합니다.
            * **저밀도·외곽 지역 맞춤형 운영**: 이동 총량이 적은 외곽·저밀도 행정동은 고정 노선 확대보다 시간대별 수요에 맞춘 탄력적·거점 연계형 이동 지원을 우선 검토합니다.
            """
        )

    with col_s2:
        st.markdown("#### 🏪 상권·서비스 및 운영 전략")
        st.markdown(
            """
            * **광복동(오후·주간 방문 타겟)**: 낮 시간대(12~17시, 특히 14시 전후) 유입이 집중되므로 점심·오후 시간대 방문객 대상 프로모션, 체류 유도 이벤트 및 보행·편의 동선 안내를 집중합니다.
            * **대연3동(오후~야간 청년·생활권 타겟)**: 오후부터 저녁·야간(18시 전후 및 야간 시간대)까지 이어지는 활동 흐름에 맞춰 요식·문화·생활 서비스의 저녁·야간 시간대 혜택과 운영 시간을 차별화합니다.
            """
        )

    st.success(
        "**의사결정 포인트:** 총 이동건수(`sum`)는 **예산·인프라·거점 규모**를 판단하는 지표로, "
        "**시간대별 변동 추이(`시간대` / `시간대구간`)**는 **프로모션·배차·운영 시간**을 정하는 지표로 나누어 함께 활용하는 것이 효과적입니다."
    )


# 5. 데이터 원본
elif menu == "데이터 원본":
    st.title("📄 데이터 원본")
    st.caption(f"소스: {data_source_label}")
    st.markdown("---")

    dong_filter = st.text_input("행정동명 검색", placeholder="예: 정관읍, 대연3동, 광복동")
    view_df = df.copy()
    if dong_filter.strip():
        view_df = view_df[view_df["행정동명"].str.contains(dong_filter.strip(), na=False)]

    st.write(f"표시 행 수: **{len(view_df):,}행** / 전체 행 수: **{len(df):,}행**")
    st.dataframe(view_df.head(500), use_container_width=True)
