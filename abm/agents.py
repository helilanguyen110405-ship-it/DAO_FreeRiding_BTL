
import numpy as np


class Agent:
    def __init__(
        self,
        agent_id,
        agent_type,
        endowment=10,
        willingness=0.5
    ):
        self.agent_id = agent_id
        self.agent_type = agent_type
        self.endowment = endowment
        self.willingness = willingness
        self.total_contribution = 0

    def decide_contribution(self, observed_average):
        if self.agent_type == "free_rider":
            contribution = 0

        elif self.agent_type == "cooperator":
            contribution = 0.5 * self.endowment

        elif self.agent_type == "conditional":
            contribution = self.willingness * observed_average

        else:
            raise ValueError("Unknown agent type")

        contribution = max(
            0,
            min(contribution, self.endowment)
        )

        self.total_contribution += contribution

        return contribution


def create_population(num_agents, endowment=10, seed=42):
    if num_agents <= 0:
        raise ValueError("Number of agents must be positive")

    rng = np.random.default_rng(seed)

    # Ty le hanh vi ky vong: 25%, 25%, 50%
    counts = rng.multinomial(
        num_agents,
        [0.25, 0.25, 0.50]
    )

    agent_types = (
        ["free_rider"] * counts[0]
        + ["cooperator"] * counts[1]
        + ["conditional"] * counts[2]
    )

    rng.shuffle(agent_types)

    population = []

    for i, agent_type in enumerate(agent_types):
        # Moi conditional cooperator co muc san long khac nhau
        willingness = rng.uniform(0.3, 0.8)

        population.append(
            Agent(
                agent_id=i + 1,
                agent_type=agent_type,
                endowment=endowment,
                willingness=willingness
            )
        )

    return population
