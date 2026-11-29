
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path


# ==========================================
# THU MUC DU LIEU VA BIEU DO
# ==========================================

DATA_DIR = Path("results/data")
CHART_DIR = Path("results/charts")

CHART_DIR.mkdir(parents=True, exist_ok=True)


# ==========================================
# DOC DU LIEU SO SANH
# ==========================================

def load_results():

    file_path = DATA_DIR / "experiment_summary_comparison.csv"

    if not file_path.exists():
        raise FileNotFoundError(
            "Khong tim thay experiment_summary_comparison.csv. "
            "Hay chay abm.experiments truoc."
        )

    df = pd.read_csv(file_path)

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
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Thieu cac cot du lieu: {missing_columns}"
        )

    return df


# ==========================================
# HAM CHUAN BI DU LIEU
# ==========================================

def prepare_data(df, metric):

    pivot_df = df.pivot(
        index="num_agents",
        columns="experiment",
        values=metric
    )

    pivot_df = pivot_df.sort_index()

    return pivot_df


# ==========================================
# 1. BIEU DO DONG GOP TRUNG BINH
# ==========================================

def plot_contribution(df):

    data = prepare_data(
        df,
        "mean_contribution"
    )

    plt.figure(figsize=(8, 5))

    for scenario in ["Baseline", "Penalty"]:

        if scenario in data.columns:
            plt.plot(
                data.index,
                data[scenario],
                marker="o",
                linewidth=2,
                label=scenario
            )

    plt.title("Average Contribution: Baseline vs Penalty")
    plt.xlabel("Number of DAO Members")
    plt.ylabel("Average Contribution per Member")
    plt.xscale("log")
    plt.xticks(data.index, data.index)
    plt.grid(True, alpha=0.3)
    plt.legend()

    plt.tight_layout()

    plt.savefig(
        CHART_DIR / "comparison_contribution.png",
        dpi=300
    )

    plt.close()


# ==========================================
# 2. BIEU DO TY LE KHONG DONG GOP
# ==========================================

def plot_free_rider(df):

    data = prepare_data(
        df,
        "mean_zero_contribution_rate"
    )

    plt.figure(figsize=(8, 5))

    for scenario in ["Baseline", "Penalty"]:

        if scenario in data.columns:
            plt.plot(
                data.index,
                data[scenario] * 100,
                marker="o",
                linewidth=2,
                label=scenario
            )

    plt.title("Zero Contribution Rate: Baseline vs Penalty")
    plt.xlabel("Number of DAO Members")
    plt.ylabel("Zero Contribution Rate (%)")
    plt.xscale("log")
    plt.xticks(data.index, data.index)
    plt.grid(True, alpha=0.3)
    plt.legend()

    plt.tight_layout()

    plt.savefig(
        CHART_DIR / "comparison_free_rider.png",
        dpi=300
    )

    plt.close()


# ==========================================
# 3. BIEU DO XAC SUAT SUP DO
# ==========================================

def plot_collapse(df):

    data = prepare_data(
        df,
        "collapse_probability"
    )

    plt.figure(figsize=(8, 5))

    x = range(len(data.index))
    width = 0.35

    if "Baseline" in data.columns:

        plt.bar(
            [i - width / 2 for i in x],
            data["Baseline"] * 100,
            width=width,
            label="Baseline"
        )

    if "Penalty" in data.columns:

        plt.bar(
            [i + width / 2 for i in x],
            data["Penalty"] * 100,
            width=width,
            label="Penalty"
        )

    plt.title("DAO Collapse Probability: Baseline vs Penalty")
    plt.xlabel("Number of DAO Members")
    plt.ylabel("Collapse Probability (%)")

    plt.xticks(
        list(x),
        data.index.astype(str)
    )

    plt.grid(axis="y", alpha=0.3)
    plt.legend()

    plt.tight_layout()

    plt.savefig(
        CHART_DIR / "comparison_collapse.png",
        dpi=300
    )

    plt.close()


# ==========================================
# 4. BIEU DO NGAN QUY CUOI KY
# ==========================================

def plot_treasury(df):

    data = prepare_data(
        df,
        "mean_final_treasury"
    )

    plt.figure(figsize=(8, 5))

    for scenario in ["Baseline", "Penalty"]:

        if scenario in data.columns:
            plt.plot(
                data.index,
                data[scenario],
                marker="o",
                linewidth=2,
                label=scenario
            )

    plt.title("Final Treasury: Baseline vs Penalty")
    plt.xlabel("Number of DAO Members")
    plt.ylabel("Mean Final Treasury")
    plt.xscale("log")
    plt.xticks(data.index, data.index)
    plt.grid(True, alpha=0.3)
    plt.legend()

    plt.tight_layout()

    plt.savefig(
        CHART_DIR / "comparison_treasury.png",
        dpi=300
    )

    plt.close()


# ==========================================
# CHUONG TRINH CHINH
# ==========================================

def main():

    df = load_results()

    plot_contribution(df)
    plot_free_rider(df)
    plot_collapse(df)
    plot_treasury(df)

    print("\n========== COMPARISON CHART GENERATION ==========")

    print("1. comparison_contribution.png")
    print("2. comparison_free_rider.png")
    print("3. comparison_collapse.png")
    print("4. comparison_treasury.png")

    print("\nAll comparison charts saved in results/charts/")

    print("\nTotal data groups:", len(df))


if __name__ == "__main__":
    main()
