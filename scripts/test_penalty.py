
from abm.model import DAOSimulation


def test_scenario(num_agents, penalty_enabled, seed=43):

    simulation = DAOSimulation(
        num_agents=num_agents,
        rounds=100,
        seed=seed,
        penalty_enabled=penalty_enabled,
        audit_capacity=5,
        penalty_amount=100
    )

    history = simulation.run()
    summary = simulation.get_summary(history)

    scenario = "PENALTY" if penalty_enabled else "BASELINE"

    print(f"\n========== {scenario} | N={num_agents} ==========")
    print(f"Mean contribution: {summary['mean_contribution']:.4f}")
    print(
        "Zero contribution rate: "
        f"{summary['mean_zero_contribution_rate']:.2%}"
    )
    print(
        "Compliant free-riders per round: "
        f"{summary['mean_compliant_free_riders']:.2f}"
    )
    print(
        "Total penalty collected: "
        f"{summary['total_penalty_collected']:.2f}"
    )
    print(f"Final treasury: {summary['final_treasury']:.2f}")
    print(f"Collapsed: {summary['collapsed']}")


for n in [10, 50, 100, 500]:
    test_scenario(n, penalty_enabled=False)
    test_scenario(n, penalty_enabled=True)
