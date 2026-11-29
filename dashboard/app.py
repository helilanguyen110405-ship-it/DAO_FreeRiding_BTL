
import streamlit as st # type: ignore
import pandas as pd
from pathlib import Path


# ==========================================
# CAU HINH DASHBOARD
# ==========================================

st.set_page_config(
    page_title="DAO Free-Riding Research",
    page_icon="",
    layout="wide"
)

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "results" / "data"
CHART_DIR = ROOT_DIR / "results" / "charts"

SUMMARY_FILE = DATA_DIR / "experiment_summary_comparison.csv"
RUNS_FILE = DATA_DIR / "experiment_runs_comparison.csv"
HISTORY_FILE = DATA_DIR / "experiment_history_comparison.csv"


# ==========================================
# DOC DU LIEU
# ==========================================

@st.cache_data
def load_data():

    if not SUMMARY_FILE.exists():
        raise FileNotFoundError(
            "Khong tim thay experiment_summary_comparison.csv"
        )

    if not RUNS_FILE.exists():
        raise FileNotFoundError(
            "Khong tim thay experiment_runs_comparison.csv"
        )

    summary = pd.read_csv(SUMMARY_FILE)
    runs = pd.read_csv(RUNS_FILE)

    history = None

    if HISTORY_FILE.exists():
        history = pd.read_csv(HISTORY_FILE)

    return summary, runs, history


try:
    summary_df, runs_df, history_df = load_data()

except Exception as error:
    st.error(f"Loi doc du lieu: {error}")
    st.info(
        "Hay chay lai abm.experiments va kiem tra thu muc results/data."
    )
    st.stop()


# ==========================================
# KIEM TRA DU LIEU
# ==========================================

required_columns = [
    "experiment",
    "num_agents",
    "mean_contribution",
    "mean_zero_contribution_rate",
    "collapse_probability",
    "mean_final_treasury"
]

missing_columns = [
    col for col in required_columns
    if col not in summary_df.columns
]

if missing_columns:
    st.error(f"Thieu cac cot du lieu: {missing_columns}")
    st.stop()


# ==========================================
# TIEU DE
# ==========================================

st.title("DAO Free-Riding Research Dashboard")

st.subheader(
    "Ảnh hưởng của quy mô mạng lưới đến hiện tượng "
    "Free-riding và duy trì hàng hóa công trong DAO"
)

st.markdown(
    """
    Dashboard trình bày kết quả mô phỏng dựa trên mô hình
    **Agent-Based Modeling (ABM)**, so sánh hai kịch bản:

    - **Baseline:** DAO hoạt động không có cơ chế phạt.
    - **Penalty:** DAO áp dụng cơ chế kiểm toán và phạt
      đối với thành viên không đóng góp.
    """
)

st.divider()


# ==========================================
# SIDEBAR
# ==========================================

st.sidebar.title("Research Controls")

network_sizes = sorted(
    summary_df["num_agents"].unique().tolist()
)

selected_size = st.sidebar.selectbox(
    "Chọn quy mô DAO",
    network_sizes,
    index=0
)

st.sidebar.divider()

st.sidebar.markdown("### Simulation Parameters")

st.sidebar.write("Số vòng mô phỏng: 100")
st.sidebar.write("Số lần lặp mỗi kịch bản: 20")
st.sidebar.write("Tổng số mô phỏng: 160")
st.sidebar.write("Endowment: 10")
st.sidebar.write("Depreciation: 5%")
st.sidebar.write("Audit capacity: 5")
st.sidebar.write("Penalty amount: 100")

st.sidebar.divider()

st.sidebar.caption(
    "DAO Free-Riding BTL | Blockchain Research"
)


# ==========================================
# LAY DU LIEU THEO QUY MO
# ==========================================

selected_data = summary_df[
    summary_df["num_agents"] == selected_size
]

baseline_data = selected_data[
    selected_data["experiment"] == "Baseline"
]

penalty_data = selected_data[
    selected_data["experiment"] == "Penalty"
]

if baseline_data.empty or penalty_data.empty:
    st.error("Khong tim thay du lieu cua hai kich ban.")
    st.stop()

baseline = baseline_data.iloc[0]
penalty = penalty_data.iloc[0]


# ==========================================
# TAB GIAO DIEN
# ==========================================

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Tong quan",
    "Dong gop",
    "Free-riding",
    "Hang hoa cong",
    "Du lieu"
])


# ==========================================
# TAB 1: TONG QUAN
# ==========================================

with tab1:

    st.header("1. Tổng quan nghiên cứu")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Quy mô DAO",
        f"{selected_size:,} thành viên"
    )

    col2.metric(
        "Số lần lặp",
        "20"
    )

    col3.metric(
        "Số vòng mô phỏng",
        "100"
    )

    col4.metric(
        "Tổng số mô phỏng",
        "160"
    )

    st.divider()

    st.subheader(
        f"So sánh kết quả tại DAO có {selected_size} thành viên"
    )

    col1, col2 = st.columns(2)

    col1.markdown("### Baseline")
    col1.metric(
        "Đóng góp trung bình",
        f"{baseline['mean_contribution']:.4f}"
    )
    col1.metric(
        "Tỷ lệ không đóng góp",
        f"{baseline['mean_zero_contribution_rate']:.2%}"
    )
    col1.metric(
        "Quỹ cuối kỳ",
        f"{baseline['mean_final_treasury']:,.2f}"
    )

    col2.markdown("### Penalty")
    col2.metric(
        "Đóng góp trung bình",
        f"{penalty['mean_contribution']:.4f}",
        delta=(
            f"{penalty['mean_contribution'] - baseline['mean_contribution']:+.4f}"
        )
    )
    col2.metric(
        "Tỷ lệ không đóng góp",
        f"{penalty['mean_zero_contribution_rate']:.2%}",
        delta=(
            f"{(penalty['mean_zero_contribution_rate'] - baseline['mean_zero_contribution_rate']) * 100:+.2f} điểm %"
        ),
        delta_color="inverse"
    )
    col2.metric(
        "Quỹ cuối kỳ",
        f"{penalty['mean_final_treasury']:,.2f}",
        delta=(
            f"{penalty['mean_final_treasury'] - baseline['mean_final_treasury']:+,.2f}"
        )
    )

    st.divider()

    st.subheader("Xác suất sụp đổ của DAO")

    col1, col2 = st.columns(2)

    col1.metric(
        "Baseline",
        f"{baseline['collapse_probability']:.0%}"
    )

    col2.metric(
        "Penalty",
        f"{penalty['collapse_probability']:.0%}"
    )


# ==========================================
# TAB 2: DONG GOP
# ==========================================

with tab2:

    st.header("2. Phân tích mức đóng góp")

    st.write(
        "So sánh mức đóng góp trung bình của thành viên "
        "giữa hai cơ chế quản trị."
    )

    contribution_pivot = summary_df.pivot(
        index="num_agents",
        columns="experiment",
        values="mean_contribution"
    ).sort_index()

    st.line_chart(
        contribution_pivot,
        x_label="Số lượng thành viên DAO",
        y_label="Đóng góp trung bình"
    )

    st.subheader("Số liệu chi tiết")

    contribution_table = summary_df[
        [
            "experiment",
            "num_agents",
            "mean_contribution",
            "std_contribution",
            "contribution_ci95"
        ]
    ].copy()

    st.dataframe(
        contribution_table,
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "contribution_ci95 là sai số biên của khoảng tin cậy 95% "
        "được tính xấp xỉ bằng 1.96 × SD / căn bậc hai của số lần lặp."
    )


# ==========================================
# TAB 3: FREE-RIDING
# ==========================================

with tab3:

    st.header("3. Phân tích hiện tượng Free-riding")

    st.write(
        "Tỷ lệ không đóng góp được xác định bằng tỷ lệ "
        "thành viên có mức đóng góp bằng 0 trong các vòng mô phỏng."
    )

    free_rider_pivot = summary_df.pivot(
        index="num_agents",
        columns="experiment",
        values="mean_zero_contribution_rate"
    ).sort_index() * 100

    st.line_chart(
        free_rider_pivot,
        x_label="Số lượng thành viên DAO",
        y_label="Tỷ lệ không đóng góp (%)"
    )

    st.subheader("So sánh tại quy mô DAO được chọn")

    col1, col2 = st.columns(2)

    col1.metric(
        "Baseline",
        f"{baseline['mean_zero_contribution_rate']:.2%}"
    )

    col2.metric(
        "Penalty",
        f"{penalty['mean_zero_contribution_rate']:.2%}"
    )

    st.info(
        "Lưu ý: Tỷ lệ không đóng góp không đồng nhất hoàn toàn "
        "với tỷ lệ tác nhân được phân loại là free-rider. "
        "Hai chỉ số được theo dõi riêng trong mô hình."
    )


# ==========================================
# TAB 4: HANG HOA CONG
# ==========================================

with tab4:

    st.header("4. Khả năng duy trì hàng hóa công")

    st.write(
        "Đánh giá khả năng duy trì quỹ chung thông qua "
        "ngân quỹ cuối kỳ và xác suất sụp đổ."
    )

    treasury_pivot = summary_df.pivot(
        index="num_agents",
        columns="experiment",
        values="mean_final_treasury"
    ).sort_index()

    st.subheader("Ngân quỹ cuối kỳ")

    st.line_chart(
        treasury_pivot,
        x_label="Số lượng thành viên DAO",
        y_label="Ngân quỹ trung bình"
    )

    collapse_pivot = summary_df.pivot(
        index="num_agents",
        columns="experiment",
        values="collapse_probability"
    ).sort_index() * 100

    st.subheader("Xác suất sụp đổ")

    st.bar_chart(
        collapse_pivot,
        x_label="Số lượng thành viên DAO",
        y_label="Xác suất sụp đổ (%)"
    )

    st.subheader("Tiền phạt thu được")

    if "mean_total_penalty_collected" in summary_df.columns:

        penalty_table = summary_df[
            [
                "experiment",
                "num_agents",
                "mean_total_penalty_collected"
            ]
        ]

        st.dataframe(
            penalty_table,
            use_container_width=True,
            hide_index=True
        )

    st.warning(
        "Ngân quỹ tăng không đồng nghĩa với việc free-riding giảm. "
        "Tại N = 500, tiền phạt có thể làm tăng quỹ trong khi "
        "tỷ lệ không đóng góp gần như không thay đổi."
    )


# ==========================================
# TAB 5: DU LIEU
# ==========================================

with tab5:

    st.header("5. Dữ liệu thực nghiệm")

    st.subheader("Bảng tổng hợp 8 nhóm kết quả")

    st.dataframe(
        summary_df,
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    st.subheader("Dữ liệu 160 lần mô phỏng")

    scenario_filter = st.selectbox(
        "Chọn kịch bản",
        ["Tất cả", "Baseline", "Penalty"]
    )

    if scenario_filter == "Tất cả":
        filtered_runs = runs_df.copy()
    else:
        filtered_runs = runs_df[
            runs_df["experiment"] == scenario_filter
        ]

    st.dataframe(
        filtered_runs,
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        f"Số dòng dữ liệu đang hiển thị: {len(filtered_runs)}"
    )

    csv_data = filtered_runs.to_csv(
        index=False
    ).encode("utf-8-sig")

    st.download_button(
        label="Tải dữ liệu CSV",
        data=csv_data,
        file_name="dao_experiment_results.csv",
        mime="text/csv"
    )


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "DAO Free-Riding Research Dashboard | "
    "Agent-Based Modeling | Blockchain BTL"
)
