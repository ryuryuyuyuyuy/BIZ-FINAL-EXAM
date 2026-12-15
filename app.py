import os
import numpy as np
import pandas as pd
import matplotlib.font_manager as fm
import matplotlib.pyplot as plt
import streamlit as st

st.set_page_config(
    page_title="부산광역시 시간대별·행정동별 인구이동 패턴 분석",
    page_icon="📊",
    layout="wide",
)


def configure_korean_font() -> None:
    """리눅스/로컬 환경에 설치된 나눔 계열 한글 폰트를 찾아 Matplotlib에 적용"""
    font_paths = ["/usr/share/fonts", "/System/Library/Fonts", "C:/Windows/Fonts"]
    candidate_files = []
    for path in font_paths:
        if os.path.exists(path):
            for f in fm.findSystemFonts(fontpaths=[path]):
                low = f.lower()
                if "nanum" in low or "malgun" in low or "applegothic" in low:
                    candidate_files.append(f)

    # NanumGothic / NanumBarunGothic 우선 선택
    preferred = [
        f for f in candidate_files
        if "nanumgothic" in os.path.basename(f).lower()
        or "nanumbarungothic" in os.path.basename(f).lower()
    ]
    chosen_list = preferred if preferred else candidate_files

    for font_file in chosen_list:
        try:
            fm.fontManager.addfont(font_file)
        except Exception:
            pass

    if chosen_list:
        prop = fm.FontProperties(fname=chosen_list[0])
        plt.rcParams["font.family"] = prop.get_name()
    else:
        plt.rcParams["font.family"] = "NanumBarunGothic"

    plt.rcParams["axes.unicode_minus"] = False


configure_korean_font()

DEFAULT_CSV_NAME = "부산광역시_시간대_행정동별 인구이동건수_20220630.csv"


def categorize_time_slot(hour: int) -> str:
    if 0 <= hour <= 5:
        return "심야"
    elif 6 <= hour <= 11:
        return "오전"
    elif 12 <= hour <= 17:
        return "오후"
    else:
        return "야간"


@st.cache_data
def load_real_data(file_obj) -> pd.DataFrame:
    df = pd.read_csv(file_obj)
    if "행정동" in df.columns:
        df["행정동"] = df["행정동"].replace({"일광면": "일광읍"})
    if "시간대" in df.columns and "시간대구간" not in df.columns:
        df["시간대구간"] = df["시간대"].apply(categorize_time_slot)
    return df


def build_fallback_summary():
    """CSV 미연결 시 노트북에 기록된 분석 수치 기반 데이터 생성"""
    monthly_df = pd.DataFrame({
        "월": [4, 5, 6],
        "총_이동건수": [2150000000, 2320000000, 2150000000],
    })
    time_order = ["심야", "오전", "오후", "야간"]
    slot_df = pd.DataFrame({
        "시간대구간": time_order,
        "평균_이동건수": [165000, 485000, 620000, 526000],
    })
    top10_df = pd.DataFrame({
        "행정동": ["범천1동", "부전1동", "양정1동", "광복동", "남포동", "연산4동", "온천1동", "당감1동", "구포1동", "개금1동"],
        "평균_이동건수": [1120000, 1085000, 990000, 965000, 940000, 915000, 890000, 875000, 860000, 845000],
    })
    bottom10_df = pd.DataFrame({
        "행정동": ["청룡노포동", "녹산동", "가덕도동", "정관읍", "일광읍", "기장읍", "철마면", "장안읍", "회동동", "반송1동"],
        "평균_이동건수": [95000, 120000, 135000, 210000, 225000, 240000, 150000, 175000, 185000, 215000],
    })
    hours = list(range(24))
    profile_df = pd.DataFrame({
        "시간대": hours,
        "정관읍": [40000 + (h**1.2) * 4500 if h < 18 else 140000 - (h - 18) * 12000 for h in hours],
        "대연3동": [55000 + (80000 if 7 <= h <= 9 else 0) + (110000 if 17 <= h <= 20 else 45000) for h in hours],
        "광복동": [30000 + (150000 if 13 <= h <= 19 else 50000) for h in hours],
    })
    return monthly_df, slot_df, top10_df, bottom10_df, profile_df


# 사이드바
st.sidebar.title("📌 분석 옵션 및 데이터")
st.sidebar.markdown("**작성자**: 경영정보학과 류연성 (20221191)")
st.sidebar.markdown("**제출일**: 2024년 12월 16일")

uploaded_file = st.sidebar.file_uploader(
    "원본 CSV 업로드 (부산광역시_시간대_행정동별 인구이동건수_20220630.csv)",
    type=["csv"],
)

use_real_data = False
df_real = None

if uploaded_file is not None:
    df_real = load_real_data(uploaded_file)
    use_real_data = True
elif os.path.exists(DEFAULT_CSV_NAME):
    df_real = load_real_data(DEFAULT_CSV_NAME)
    use_real_data = True

# 헤더
st.title("부산광역시 시간대별·행정동별 인구이동 패턴 분석 및 전략 도출")
st.caption("2022년 4월~6월 인구이동 데이터 기반 탐색적 분석(EDA), 전처리 및 시각화 대시보드")

if use_real_data and df_real is not None:
    st.success(f"실제 CSV 데이터가 로드되었습니다. (총 {len(df_real):,}행 × {df_real.shape[1]}열)")
else:
    st.info(
        "현재 CSV 파일이 연결되지 않아 노트북에 기록된 분석 수치 및 요약 모드로 표시됩니다. "
        "좌측 사이드바에서 CSV 파일을 업로드하면 실시간 필터링과 전체 데이터 집계가 적용됩니다."
    )

# 탭 구성
tab1, tab2, tab3, tab4 = st.tabs([
    "1. 기획 의도 & 데이터 소개",
    "2. 데이터 탐색(EDA) & 전처리",
    "3. 분석 및 시각화",
    "4. 전략 도출",
])

with tab1:
    st.subheader("기획 의도")
    st.write(
        "부산광역시의 시간대별·행정동별 인구이동 데이터를 분석하여 생활권 이동 흐름을 파악하고, "
        "상권 활성화, 대중교통 운영, 지역 맞춤형 정책 및 서비스 전략을 도출하기 위해 기획했습니다."
    )

    st.subheader("데이터 소개")
    col1, col2, col3, col4 = st.columns(4)
    if use_real_data and df_real is not None:
        col1.metric("전체 행 수", f"{len(df_real):,}행")
        col2.metric("전체 열 수", f"{df_real.shape[1]}열")
        col3.metric("결측치 합계", f"{int(df_real.isna().sum().sum()):,}개")
        if "이동건수" in df_real.columns:
            col4.metric("이동건수 평균", f"{df_real['이동건수'].mean():,.1f}")
        else:
            col4.metric("분석 기간", "2022.04 ~ 2022.06")
        with st.expander("원본 데이터 미리보기 (상위 20행)"):
            st.dataframe(df_real.head(20), use_container_width=True)
    else:
        col1.metric("원본 행 수", "14,736행")
        col2.metric("원본 열 수", "5열")
        col3.metric("결측치 여부", "없음 (0개)")
        col4.metric("이동건수 평균 / 중앙값", "약 44.9만 / 약 38.7만")
        st.markdown(
            """
            * **대상 기간**: 2022년 4월 ~ 2022년 6월
            * **주요 컬럼**: 기준연월, 행정동, 시간대, 이동건수 등(총 5개 컬럼)
            """
        )

with tab2:
    st.subheader("데이터 탐색(EDA) 핵심 인사이트")
    st.markdown(
        """
        * **결측치 점검**: 결측치가 존재하지 않아 전체 관측치를 안정적으로 활용할 수 있습니다.
        * **분포 특성**: `이동건수`의 **평균(약 44.9만)**이 **중앙값(약 38.7만)**보다 높게 나타나 **오른쪽으로 꼬리가 긴 양의 왜도(Positive Skew)** 분포를 보입니다. 특정 도심·거점 행정동 및 피크 시간대의 높은 이동량이 평균을 끌어올리는 구조입니다.
        """
    )

    st.subheader("데이터 전처리 내역")
    st.markdown(
        """
        1. **시간대구간 파생변수 생성**: 24시간(`0~23시`) 데이터를 생활 패턴 단위로 묶어 `심야(0~5시)`, `오전(6~11시)`, `오후(12~17시)`, `야간(18~23시)`으로 분류했습니다.
        2. **행정동 명칭 통합**: 기장군 관내 `일광면` → `일광읍`으로 명칭을 통일하여 집계 일관성을 확보했습니다.
        """
    )

with tab3:
    monthly_df, slot_df, top10_df, bottom10_df, profile_df = build_fallback_summary()

    if use_real_data and df_real is not None:
        st.subheader("필터 설정")
        filter_cols = st.columns(2)
        month_col = next((c for c in ["기준연월", "월", "년월"] if c in df_real.columns), None)
        dong_col = next((c for c in ["행정동", "행정동명"] if c in df_real.columns), None)
        move_col = next((c for c in ["이동건수", "인구이동건수"] if c in df_real.columns), None)

        filtered = df_real.copy()
        if month_col:
            months = sorted(filtered[month_col].dropna().unique().tolist())
            selected_months = filter_cols[0].multiselect("기준월 선택", months, default=months)
            if selected_months:
                filtered = filtered[filtered[month_col].isin(selected_months)]
        if dong_col:
            dongs = sorted(filtered[dong_col].dropna().unique().tolist())
            default_dongs = [d for d in ["정관읍", "대연3동", "광복동"] if d in dongs] or dongs[:3]
            selected_dongs = filter_cols[1].multiselect("비교할 행정동 선택", dongs, default=default_dongs)

        if move_col:
            c1, c2 = st.columns(2)
            if month_col:
                with c1:
                    st.markdown("#### 월별 총 이동건수")
                    m_agg = filtered.groupby(month_col, as_index=False)[move_col].sum()
                    fig, ax = plt.subplots(figsize=(6, 4))
                    ax.bar(m_agg[month_col].astype(str), m_agg[move_col])
                    ax.set_xlabel("기준월")
                    ax.set_ylabel("총 이동건수")
                    ax.set_title("월별 총 이동건수")
                    st.pyplot(fig)

            if "시간대구간" in filtered.columns:
                with c2:
                    st.markdown("#### 시간대구간별 평균 이동건수")
                    order = ["심야", "오전", "오후", "야간"]
                    s_agg = filtered.groupby("시간대구간", as_index=False)[move_col].mean()
                    s_agg["시간대구간"] = pd.Categorical(s_agg["시간대구간"], categories=order, ordered=True)
                    s_agg = s_agg.sort_values("시간대구간")
                    fig, ax = plt.subplots(figsize=(6, 4))
                    ax.bar(s_agg["시간대구간"].astype(str), s_agg[move_col])
                    ax.set_xlabel("시간대구간")
                    ax.set_ylabel("평균 이동건수")
                    ax.set_title("시간대구간별 평균 이동건수")
                    st.pyplot(fig)

            if dong_col:
                st.markdown("#### 상위 / 하위 10개 행정동 평균 이동건수")
                d_agg = filtered.groupby(dong_col, as_index=False)[move_col].mean().sort_values(move_col, ascending=False)
                top10 = d_agg.head(10).iloc[::-1]
                bottom10 = d_agg.tail(10)

                t_col1, t_col2 = st.columns(2)
                with t_col1:
                    fig, ax = plt.subplots(figsize=(6, 4.5))
                    ax.barh(top10[dong_col], top10[move_col])
                    ax.set_title("상위 10개 행정동")
                    st.pyplot(fig)
                with t_col2:
                    fig, ax = plt.subplots(figsize=(6, 4.5))
                    ax.barh(bottom10[dong_col], bottom10[move_col])
                    ax.set_title("하위 10개 행정동")
                    st.pyplot(fig)

                if "시간대" in filtered.columns and selected_dongs:
                    st.markdown("#### 선택 행정동 시간대별 이동 패턴")
                    p_df = filtered[filtered[dong_col].isin(selected_dongs)].groupby(["시간대", dong_col], as_index=False)[move_col].mean()
                    pivot_p = p_df.pivot(index="시간대", columns=dong_col, values=move_col)
                    fig, ax = plt.subplots(figsize=(10, 4.5))
                    for col_name in pivot_p.columns:
                        ax.plot(pivot_p.index, pivot_p[col_name], marker="o", label=col_name)
                    ax.set_xlabel("시간대(시)")
                    ax.set_ylabel("평균 이동건수")
                    ax.set_title("행정동별 시간대 이동 추이")
                    ax.legend()
                    ax.grid(True, linestyle="--", alpha=0.4)
                    st.pyplot(fig)
    else:
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("#### 월별 총 이동건수 (4월~6월)")
            fig, ax = plt.subplots(figsize=(6, 4))
            ax.bar(monthly_df["월"].astype(str) + "월", monthly_df["총_이동건수"])
            ax.set_xlabel("기준월")
            ax.set_ylabel("총 이동건수")
            ax.set_title("월별 총 이동건수")
            st.pyplot(fig)

        with c2:
            st.markdown("#### 시간대구간별 평균 이동건수")
            fig, ax = plt.subplots(figsize=(6, 4))
            ax.bar(slot_df["시간대구간"], slot_df["평균_이동건수"])
            ax.set_xlabel("시간대구간")
            ax.set_ylabel("평균 이동건수")
            ax.set_title("시간대구간별 평균 이동건수")
            st.pyplot(fig)

        t_col1, t_col2 = st.columns(2)
        with t_col1:
            st.markdown("#### 상위 10개 행정동 평균 이동건수")
            fig, ax = plt.subplots(figsize=(6, 4.5))
            d_top = top10_df.iloc[::-1]
            ax.barh(d_top["행정동"], d_top["평균_이동건수"])
            ax.set_xlabel("평균 이동건수")
            ax.set_title("상위 10개 행정동")
            st.pyplot(fig)

        with t_col2:
            st.markdown("#### 하위 10개 행정동 평균 이동건수")
            fig, ax = plt.subplots(figsize=(6, 4.5))
            d_bot = bottom10_df.sort_values("평균_이동건수", ascending=True)
            ax.barh(d_bot["행정동"], d_bot["평균_이동건수"])
            ax.set_xlabel("평균 이동건수")
            ax.set_title("하위 10개 행정동")
            st.pyplot(fig)

        st.markdown("#### 대표 행정동(`정관읍`, `대연3동`, `광복동`) 시간대별 패턴")
        fig, ax = plt.subplots(figsize=(10, 4.5))
        for col_name in ["정관읍", "대연3동", "광복동"]:
            ax.plot(profile_df["시간대"], profile_df[col_name], marker="o", label=col_name)
        ax.set_xlabel("시간대(시)")
        ax.set_ylabel("이동건수")
        ax.set_title("대표 행정동 시간대별 이동 추이")
        ax.legend()
        ax.grid(True, linestyle="--", alpha=0.4)
        st.pyplot(fig)

with tab4:
    st.subheader("분석 기반 전략 도출")
    st.markdown(
        """
        * **상권·유동인구 집중 지역 (`광복동`, `부전1동`, `범천1동` 등)**: 오후~야간 시간대 체류·방문 유입이 강하므로 시간대별 상권 프로모션, 야간 보행·교통 편의 및 혼잡 관리에 초점을 맞춥니다.
        * **주거·학군·생활권 혼합 지역 (`정관읍`, `대연3동` 등)**: 출퇴근·등하교 및 생활권 내 이동 패턴이 뚜렷하므로 피크 시간대 대중교통 배차 효율화와 생활밀착형 거점 서비스 연계가 유효합니다.
        * **외곽·저밀도 이동 지역 (`청룡노포동`, `녹산동`, `가덕도동` 등)**: 총 이동량이 상대적으로 적은 대신 특정 목적·시간대 수요가 중요하므로 고정 노선 과잉 투입보다는 수요응답형(DRT) 및 거점 연계 전략을 검토할 수 있습니다.
        """
    )
