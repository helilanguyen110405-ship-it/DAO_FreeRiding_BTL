
import pandas as pd
from pathlib import Path

from abm.model import DAOSimulation


# ==========================================
# CAU HINH THI NGHIEM
# ==========================================

NETWORK_SIZES = [10, 50, 100, 500]

REPETITIONS = 20
ROUNDS = 100

ENDOWMENT = 10
DEPRECIATION = 0.05
MINIMUM_FUND_RATIO = 0.2

BASE_SEED = 42

# Cau hinh co che phat
AUDIT_CAPACITY = 5
PENALTY_AMOUNT = 100

# Hai kich ban thi nghiem
SCENARIOS = [
    ("Baseline", False),
    ("Penalty", True)
]


# ==========================================
# HAM CHAY THI NGHIEM
# ==========================================

def run_experiments():

    all_summaries = []
    all_histories = []

    total_experiments = (
        len(NETWORK_SIZES)
        * REPETITIONS
        * len(SCENARIOS)
    )

    experiment_number = 0

    print("\n========== DAO COMPARISON EXPERIMENTS ==========")
    print("Scenarios: Baseline vs Penalty")
    print("Network sizes:", NETWORK_SIZES)
    print("Repetitions:", REPETITIONS)
    print("Rounds:", ROUNDS)
    print("Audit capacity:", AUDIT_CAPACITY)
    print("Penalty amount:", PENALTY_AMOUNT)
    print("Total simulations:", total_experiments)

    for size_index, num_agents in enumerate(NETWORK_SIZES):

        print(f"\n========== DAO SIZE: N = {num_agents} ==========")

        for repetition in range(1, REPETITIONS + 1):

            # Cung seed cho Baseline va Penalty
            # tai cung quy mo va lan lap
            seed = (
                BASE_SEED
                + size_index * REPETITIONS
                + repetition
            )

            for scenario_name, penalty_enabled in SCENARIOS:

                experiment_number += 1

                simulation = DAOSimulation(
                    num_agents=num_agents,
                    rounds=ROUNDS,
                    endowment=ENDOWMENT,
                    depreciation=DEPRECIATION,
                    minimum_fund_ratio=MINIMUM_FUND_RATIO,
                    seed=seed,
                    penalty_enabled=penalty_enabled,
                    audit_capacity=AUDIT_CAPACITY,
                    penalty_amount=PENALTY_AMOUNT
                )

                history = simulation.run()
                summary = simulation.get_summary(history)

                # Them thong tin vao bang ket qua tong hop
                summary["repetition"] = repetition
                summary["seed"] = seed
                summary["experiment"] = scenario_name

                # Them thong tin vao lich su mo phong
                history["repetition"] = repetition
                history["seed"] = seed
                history["experiment"] = scenario_name

                all_summaries.append(summary)
                all_histories.append(history)

                print(
                    f"Run {experiment_number}/{total_experiments}"
                    f" | {scenario_name}"
                    f" | N={num_agents}"
                    f" | Contribution="
                    f"{summary['mean_contribution']:.4f}"
                    f" | Zero contribution="
                    f"{summary['mean_zero_contribution_rate']:.2%}"
                    f" | Collapsed={summary['collapsed']}"
                )

    # ==========================================
    # GOM DU LIEU
    # ==========================================

    runs_df = pd.DataFrame(all_summaries)

    history_df = pd.concat(
        all_histories,
        ignore_index=True
    )

    # ==========================================
    # TINH THONG KE THEO KICH BAN VA QUY MO
    # ==========================================

    summary_df = (
        runs_df.groupby(
            ["experiment", "num_agents"]
        )
        .agg(
            repetitions=("repetition", "count"),

            mean_contribution=(
                "mean_contribution", "mean"
            ),

            std_contribution=(
                "mean_contribution", "std"
            ),

            mean_free_rider_type_rate=(
                "mean_free_rider_type_rate", "mean"
            ),

            std_free_rider_type_rate=(
                "mean_free_rider_type_rate", "std"
            ),

            mean_zero_contribution_rate=(
                "mean_zero_contribution_rate", "mean"
            ),

            std_zero_contribution_rate=(
                "mean_zero_contribution_rate", "std"
            ),

            mean_final_treasury=(
                "final_treasury", "mean"
            ),

            std_final_treasury=(
                "final_treasury", "std"
            ),

            collapse_probability=(
                "collapsed", "mean"
            ),

            mean_maintained_round_rate=(
                "maintained_round_rate", "mean"
            ),

            mean_compliant_free_riders=(
                "mean_compliant_free_riders", "mean"
            ),

            mean_total_penalty_collected=(
                "total_penalty_collected", "mean"
            )
        )
        .reset_index()
    )

    # Cot tuong thich voi code phan tich cu
    summary_df["mean_free_rider_rate"] = (
        summary_df["mean_zero_contribution_rate"]
    )

    summary_df["std_free_rider_rate"] = (
        summary_df["std_zero_contribution_rate"]
    )

    # Khoang tin cay 95% cho dong gop trung binh
    summary_df["contribution_ci95"] = (
        1.96
        * summary_df["std_contribution"]
        / (summary_df["repetitions"] ** 0.5)
    )

    # Khoang tin cay 95% cho ty le khong dong gop
    summary_df["zero_contribution_ci95"] = (
        1.96
        * summary_df["std_zero_contribution_rate"]
        / (summary_df["repetitions"] ** 0.5)
    )

    # ==========================================
    # LUU KET QUA
    # ==========================================

    output_dir = Path("results/data")
    output_dir.mkdir(parents=True, exist_ok=True)

    runs_df.to_csv(
        output_dir / "experiment_runs_comparison.csv",
        index=False
    )

    history_df.to_csv(
        output_dir / "experiment_history_comparison.csv",
        index=False
    )

    summary_df.to_csv(
        output_dir / "experiment_summary_comparison.csv",
        index=False
    )

    # ==========================================
    # HIEN THI KET QUA
    # ==========================================

    print("\n========== COMPARISON SUMMARY ==========")

    print(
        summary_df.to_string(
            index=False,
            float_format=lambda x: f"{x:.4f}"
        )
    )

    print("\n========== FILES SAVED ==========")

    print(
        "1. results/data/experiment_runs_comparison.csv"
    )

    print(
        "2. results/data/experiment_history_comparison.csv"
    )

    print(
        "3. results/data/experiment_summary_comparison.csv"
    )

    print("\nTotal simulations:", len(runs_df))
    print("Expected simulations:", total_experiments)

    print("\nDAO COMPARISON EXPERIMENTS COMPLETED!")


if __name__ == "__main__":
    run_experiments()
