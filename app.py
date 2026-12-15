      fig, ax = plt.subplots(figsize=(9, 5))
    ax.bar(monthly_traffic["기준연월"], monthly_traffic["이동건수"], color="#4C78A8")
    ax.set_title("2022년 2분기 부산광역시 월별 총 인구이동량", fontsize=14, fontweight="bold")
    ax.set_xlabel("기준연월")
    ax.set_ylabel("총 이동건수")
    ax.ticklabel_format(style="plain", axis="y")
    ax.grid(True, axis="y", linestyle="--", alpha=0.5)
    show_chart(fig)
    st.dataframe(monthly_traffic, use_container_width=True, hide_index=True)

    st.divider()
    st.subheader("2. 이동건수 상위 / 하위 행정동 비교")
    top_dongs = (
        df.groupby("행정동명")["이동건수"].sum().reset_index()
        .sort_values("이동건수", ascending=False)
    )
    left, right = st.columns(2)
    with left:
        st.markdown("**인구이동량 상위 10개 동**")
        top10 = top_dongs.head(10).sort_values("이동건수")
        fig, ax = plt.subplots(figsize=(8, 6))
        ax.barh(top10["행정동명"], top10["이동건수"], color="#D95F5F")
        ax.set_title("부산광역시 인구이동량 상위 10개 동")
        ax.set_xlabel("총 이동건수")
        ax.set_ylabel("행정동명")
        ax.ticklabel_format(style="plain", axis="x")
        ax.grid(True, axis="x", linestyle="--", alpha=0.5)
        show_chart(fig)
    with right:
        st.markdown("**인구이동량 하위 10개 동**")
        bottom10 = top_dongs.tail(10)
        fig, ax = plt.subplots(figsize=(8, 6))
        ax.barh(bottom10["행정동명"], bottom10["이동건수"], color="#8172B2")
        ax.set_title("부산광역시 인구이동량 하위 10개 동")
        ax.set_xlabel("총 이동건수")
        ax.set_ylabel("행정동명")
        ax.ticklabel_format(style="plain", axis="x")
        ax.grid(True, axis="x", linestyle="--", alpha=0.5)
        show_chart(fig)

    st.dataframe(
        pd.concat([top_dongs.head(10).assign(구분="상위"), top_dongs.tail(10).assign(구분="하위")]),
        use_container_width=True, hide_index=True,
    )

    st.divider()
    st.subheader("3. 대표 행정동 간 시간대별 인구이동 패턴 비교")
    target_dongs = ["정관읍", "대연3동", "광복동"]
    available_dongs = [d for d in target_dongs if d in df["행정동명"].unique()]
    if available_dongs:
        pattern_df = (
            df[df["행정동명"].isin(available_dongs)]
            .groupby(["행정동명", "시간대"])["이동건수"].mean().reset_index()
        )
        fig, ax = plt.subplots(figsize=(13, 6))
        for dong in available_dongs:
            part = pattern_df[pattern_df["행정동명"] == dong]
            ax.plot(part["시간대"], part["이동건수"], marker="o", linewidth=2.5, label=dong)
        ax.set_title("대표 행정동 간 시간대별 인구이동 패턴 비교", fontsize=14, fontweight="bold")
        ax.set_xlabel("시간대 (Hour)")
        ax.set_ylabel("평균 이동건수")
        ax.set_xticks(range(24))
        ax.grid(True, linestyle="--", alpha=0.7)
        ax.legend(title="행정동 유형")
        show_chart(fig)
        st.dataframe(pattern_df, use_container_width=True, hide_index=True)
    else:
        st.warning("대표 행정동(정관읍, 대연3동, 광복동)을 데이터에서 찾지 못했습니다.")


# =====================================================
# 9. 결과 해석 및 전략 제안
# =====================================================
elif page == "5. 결과 해석 및 전략 제안":
    st.header("6. 결과 해석 및 전략 제안 (Conclusion & Strategy)")
    st.subheader("6.1 핵심 인사이트 분석")
    st.markdown(
        """
**1. 인구 이동의 극단적 쏠림 현상**

기초통계 탐색 결과, 평균 이동량과 중앙값 간의 상당한 격차가 발견되었습니다.
이는 소수의 주요 상업·업무지구(중심지)에 전체 유동인구가 집중되는 현상을 시사합니다.

**2. 공간 특성별 피크타임 차이**

- **정관읍 (주거형·신도시)**: 베드타운 및 주거 거점으로 출퇴근 시간대인 오전(7~9시)과 야간(18~20시)에 이동 패턴이 집중됩니다.
- **대연3동 (대학가·청년활동형)**: 주간 활동 시간 내내 높은 수준을 유지하며, 늦은 야간 시간대까지 활발한 인구이동이 지속됩니다.
- **광복동 (상업·관광형)**: 아침 시간에는 비교적 조용하다가 오후 시간대(12~17시)에 상승하는 주간 중심형 패턴을 보입니다.
        """
    )

    st.subheader("6.2 비즈니스 및 공공 전략 제안")
    st.markdown(
        """
**교통 및 인프라 최적화 (공공 관점)**

- 정관읍 등 외곽 신도시의 출퇴근 집중 피크타임(오전 7~9시, 오후 6~8시)에 한시적 급행 버스나 셔틀 인프라 증설 배치를 검토합니다.

**맞춤형 상권 및 프로모션 전략 (비즈니스 관점)**

- **광복동 상권**: 주요 타겟 유입 시점인 12~15시 사이에 집중 마케팅 및 오프라인 플리마켓, 행사 배치를 검토합니다.
- **대연3동 상권**: 20대 타겟 요식업 및 복합문화 공간의 운영 시간을 야간(22시 이후)까지 연장하여 심야 청년층 소비 촉진을 유도합니다.
        """
    )
    st.caption("※ 지역별 특성 및 피크타임 해석은 원본 기말고사 노트북의 결론을 반영했습니다.")


# =====================================================
# 10. 사이드바 푸터
# =====================================================
st.sidebar.divider()
st.sidebar.caption("부산광역시 인구이동 패턴 분석 | 2022년 2분기")
st.sidebar.caption("기말고사 분석 프로젝트")
