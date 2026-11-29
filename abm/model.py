
import numpy as np
import pandas as pd

from abm.agents import create_population


class DAOSimulation:

    def __init__(
        self,
        num_agents,
        rounds=100,
        endowment=10,
        depreciation=0.05,
        minimum_fund_ratio=0.2,
        observation_capacity=5,
        seed=42,
        penalty_enabled=False,
        audit_capacity=5,
        penalty_amount=100
    ):
        self.num_agents = num_agents
        self.rounds = rounds
        self.endowment = endowment
        self.depreciation = depreciation
        self.minimum_fund_ratio = minimum_fund_ratio
        self.observation_capacity = observation_capacity
        self.seed = seed

        self.penalty_enabled = penalty_enabled
        self.audit_capacity = audit_capacity
        self.penalty_amount = penalty_amount

        self.rng = np.random.default_rng(seed)

        self.agents = create_population(
            num_agents=num_agents,
            endowment=endowment,
            seed=seed
        )

        self.free_rider_type_count = sum(
            agent.agent_type == "free_rider"
            for agent in self.agents
        )

        self.free_rider_type_rate = (
            self.free_rider_type_count / self.num_agents
        )

        self.minimum_fund = (
            minimum_fund_ratio * num_agents * endowment
        )

        self.treasury = self.minimum_fund

        self.previous_contributions = np.full(
            num_agents,
            endowment * 0.5
        )

        self.history = []
        self.collapsed = False
        self.collapse_round = None

        self.audit_probability = min(
            1.0,
            audit_capacity / num_agents
        )

    def run(self):

        for round_number in range(1, self.rounds + 1):

            if self.collapsed:
                break

            contributions = np.zeros(self.num_agents)
            penalty_collected = 0.0
            compliant_free_riders = 0
            audited_noncontributors = 0

            for i, agent in enumerate(self.agents):

                if agent.agent_type == "free_rider":

                    if self.penalty_enabled:

                        expected_penalty = (
                            self.audit_probability
                            * self.penalty_amount
                        )

                        contribution_cost = 0.5 * self.endowment

                        # Tac dong ran de: neu phat ky vong lon hon
                        # hoac bang chi phi dong gop, tac nhan tuan thu
                        if expected_penalty >= contribution_cost:

                            contributions[i] = contribution_cost
                            agent.total_contribution += contribution_cost
                            compliant_free_riders += 1

                        else:

                            contributions[i] = 0

                            # Kiem tra ngau nhien nguoi khong dong gop
                            if self.rng.random() < self.audit_probability:
                                penalty_collected += self.penalty_amount
                                audited_noncontributors += 1

                    else:
                        contributions[i] = agent.decide_contribution(0)

                else:

                    if agent.agent_type == "conditional":

                        possible_observers = np.delete(
                            np.arange(self.num_agents),
                            i
                        )

                        sample_size = min(
                            self.observation_capacity,
                            len(possible_observers)
                        )

                        observed_indices = self.rng.choice(
                            possible_observers,
                            size=sample_size,
                            replace=False
                        )

                        observed_average = np.mean(
                            self.previous_contributions[
                                observed_indices
                            ]
                        )

                    else:
                        observed_average = 0

                    contributions[i] = agent.decide_contribution(
                        observed_average
                    )

            total_contribution = contributions.sum()

            zero_contribution_count = int(
                np.sum(contributions <= 1e-9)
            )

            zero_contribution_rate = (
                zero_contribution_count / self.num_agents
            )

            # Quy dong gop va tien phat vao quy hang hoa cong
            self.treasury = (
                (1 - self.depreciation) * self.treasury
                + total_contribution
                + penalty_collected
            )

            if self.treasury < self.minimum_fund:
                self.collapsed = True
                self.collapse_round = round_number

            self.history.append({
                "round": round_number,
                "num_agents": self.num_agents,

                "total_contribution": total_contribution,
                "average_contribution": (
                    total_contribution / self.num_agents
                ),

                "free_rider_type_count": (
                    self.free_rider_type_count
                ),
                "free_rider_type_rate": (
                    self.free_rider_type_rate
                ),

                "zero_contribution_count": (
                    zero_contribution_count
                ),
                "zero_contribution_rate": (
                    zero_contribution_rate
                ),

                "free_rider_count": zero_contribution_count,
                "free_rider_rate": zero_contribution_rate,

                "penalty_enabled": self.penalty_enabled,
                "audit_probability": self.audit_probability,
                "compliant_free_riders": compliant_free_riders,
                "audited_noncontributors": audited_noncontributors,
                "penalty_collected": penalty_collected,

                "treasury": self.treasury,
                "minimum_fund": self.minimum_fund,
                "collapsed": self.collapsed
            })

            self.previous_contributions = contributions.copy()

        return pd.DataFrame(self.history)

    def get_summary(self, results):

        if results.empty:
            raise ValueError("Simulation has no results")

        return {
            "num_agents": self.num_agents,
            "completed_rounds": len(results),

            "mean_contribution": (
                results["average_contribution"].mean()
            ),

            "mean_free_rider_type_rate": (
                results["free_rider_type_rate"].mean()
            ),

            "mean_zero_contribution_rate": (
                results["zero_contribution_rate"].mean()
            ),

            "mean_free_rider_rate": (
                results["zero_contribution_rate"].mean()
            ),

            "total_penalty_collected": (
                results["penalty_collected"].sum()
            ),

            "mean_compliant_free_riders": (
                results["compliant_free_riders"].mean()
            ),

            "final_treasury": self.treasury,
            "collapsed": self.collapsed,
            "collapse_round": self.collapse_round,

            "maintained_round_rate": (
                len(results) / self.rounds
            )
        }


if __name__ == "__main__":

    simulation = DAOSimulation(
        num_agents=100,
        rounds=100,
        seed=42
    )

    results = simulation.run()
    summary = simulation.get_summary(results)

    print("\n========== DAO SIMULATION ==========")

    for key, value in summary.items():
        print(f"{key}: {value}")

    print("\nFIRST 5 ROUNDS:")
    print(results.head())

    print("\nLAST 5 ROUNDS:")
    print(results.tail())

    results.to_csv(
        "results/data/simulation_N100.csv",
        index=False
    )

    print("\nData saved.")
