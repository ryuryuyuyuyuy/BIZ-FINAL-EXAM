            y="행정동명",
            color="#8172b2",
            ax=ax,
        )
        ax.set_title("인구이동량 하위 10개 동")
        ax.set_xlabel("총 이동건수")
        ax.set_ylabel("행정동명")
        ax.ticklabel_format(style="plain", axis="x")
        show_figure(fig)

    st.dataframe(
        pd.concat(
            [
                top_dongs.head(10).assign(구분="상위"),
                top_dongs.tail(10).assign(구분="하위"),
            ]
        ),
        use_container_width=True,
        hide_index=True,
    )

    st.divider()
    st.subheader("대표 행정동 간 시간대별 인구이동 패턴 비교")
    target_dongs = ["정관읍", "대연3동", "광복동"]
    available_dongs = [dong for dong in target_dongs if dong in df["행정동명"].unique()]

    if not available_dongs:
        st.warning(
            "대표 행정동(정관읍, 대연3동, 광복동)이 데이터에 없습니다. "
            "CSV의 행정동명을 확인하세요."
        )
    else:
        pattern_df = (
            df[df["행정동명"].isin(available_dongs)]
            .groupby(["행정동명", "시간대"], as_index=False)["이동건수"]
            .mean()
        )
        fig, ax = plt.subplots(figsize=(12, 5))
        sns.lineplot(
            data=pattern_df,
            x="시간대",
            y="이동건수",
            hue="행정동명",
            marker="o",
            linewidth=2.5,
            ax=ax,
        )
        ax.set_title("대표 행정동 간 시간대별 인구이동 패턴 비교")
        ax.set_xlabel("시간대")
        ax.set_ylabel("평균 이동건수")
        ax.set_xticks(range(24))
        ax.grid(True, linestyle="--", alpha=0.6)
        ax.legend(title="행정동")
        show_figure(fig)
        st.dataframe(pattern_df, use_container_width=True, hide_index=True)


# ---------------------------------------------------------
# 5. 결과 해석 및 전략 제안
# ---------------------------------------------------------
elif menu == "결과 해석 및 전략 제안":
    st.header("5. 결과 해석 및 전략 제안")

    st.subheader("핵심 인사이트")
    st.markdown(
        """
        **1. 인구 이동의 쏠림 현상**

        평균 이동량과 중앙값의 차이를 통해 일부 중심 상업·업무지구에
        이동량이 집중되는 분포인지 확인할 수 있습니다.

        **2. 공간 특성별 피크타임 차이**

        - **정관읍(주거형·신도시)**: 출퇴근 시간대인 오전과 야간의 이동 패턴에 주목합니다.
        - **대연3동(대학가·청년활동형)**: 주간 활동과 늦은 야간 시간대의 이동을 살펴봅니다.
        - **광복동(상업·관광형)**: 오후 시간대의 유입 및 상권 활동에 주목합니다.
        """
    )

    st.subheader("비즈니스 및 공공 전략 제안")
    st.markdown(
        """
        **교통 및 인프라 최적화(공공 관점)**

        - 정관읍 등 외곽 신도시의 출퇴근 집중 시간대에 한시적 급행버스나
          셔틀 인프라 증설을 검토합니다.

        **맞춤형 상권 및 프로모션 전략(비즈니스 관점)**

        - **광복동 상권**: 유입이 집중되는 오후 시간대에 마케팅, 오프라인 플리마켓,
          지역 행사를 배치하는 전략을 검토합니다.
        - **대연3동 상권**: 청년층의 야간 활동 패턴을 고려해 요식업 및 복합문화공간의
          운영 시간 연장을 검토합니다.
        """
    )

    st.warning(
        "위 지역별 특성 및 전략은 원본 분석 보고서의 해석을 바탕으로 정리한 내용입니다. "
        "실제 정책·사업 적용 전에는 업로드 데이터의 그래프와 수치를 함께 확인하세요."
    )

st.sidebar.divider()
st.sidebar.caption("분석 기준: 부산광역시 2022년 2분기 인구이동 데이터")
