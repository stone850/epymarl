"""MPE2 / PettingZoo adapter with explicit ego/opponent control.

The existing PettingZoo wrapper is still the right baseline for fully
cooperative PettingZoo tasks where every PettingZoo agent is learner-controlled.
Simple Tag needs a narrower adapter because EPyMARL should only choose actions
for ego agents while opponent agents are driven by a separate OpponentPolicy.
"""

import importlib

import numpy as np

from .multiagentenv import MultiAgentEnv
from .opponents.random_policy import RandomPolicy


SCENARIOS = {
    "simple_tag": ("mpe2", "simple_tag_v3"),
}


class MPE2Wrapper(MultiAgentEnv):
    """Expose selected MPE2 agents through EPyMARL's MultiAgentEnv contract."""

    def __init__(
        self,
        scenario,
        time_limit,
        seed,
        common_reward,
        reward_scalarisation,
        ego_agents=None,
        opponent_agents=None,
        opponent_policy="random",
        continuous_actions=False,
        key=None,
        **env_kwargs,
    ):
        del key
        if scenario not in SCENARIOS:
            supported = ", ".join(sorted(SCENARIOS))
            raise ValueError(f"Unsupported MPE2 scenario '{scenario}'. Supported: {supported}")
        if continuous_actions:
            raise ValueError("MPE2Wrapper currently supports discrete actions only")

        self.scenario = scenario
        self.episode_limit = int(time_limit)
        self.common_reward = common_reward
        self.reward_scalarisation = reward_scalarisation
        self._seed = seed
        self._episode_steps = 0
        self._stats = {}

        module_name, env_name = SCENARIOS[scenario]
        try:
            scenario_module = importlib.import_module(f"{module_name}.{env_name}")
        except ImportError as exc:
            raise ImportError(
                "MPE2 is required for env='mpe2'. Install the marl-mpe2 "
                "environment dependencies with: pip install -r requirements/mpe2.txt"
            ) from exc

        env_kwargs.setdefault("max_cycles", self.episode_limit)
        env_kwargs.setdefault("continuous_actions", False)
        self._env = scenario_module.parallel_env(**env_kwargs)

        initial_obs, _ = self._env.reset(seed=seed)
        self.all_agents = list(self._env.possible_agents)
        default_ego = [agent for agent in self.all_agents if agent.startswith("agent_")]
        default_opponents = [agent for agent in self.all_agents if agent not in default_ego]
        self.ego_agents = list(ego_agents) if ego_agents is not None else default_ego
        self.opponent_agents = (
            list(opponent_agents) if opponent_agents is not None else default_opponents
        )
        self._validate_agent_partition()

        self.n_agents = len(self.ego_agents)
        self._agent_to_id = {agent: idx for idx, agent in enumerate(self.ego_agents)}
        self._opponent_policy = self._build_opponent_policy(opponent_policy)
        self._last_obs = self._normalise_obs(initial_obs)

        self._ego_obs_size = max(self._flatdim(agent) for agent in self.ego_agents)
        self._state_obs_size = max(self._flatdim(agent) for agent in self.all_agents)
        self._n_actions = max(int(self._env.action_space(agent).n) for agent in self.all_agents)

    def _validate_agent_partition(self):
        known = set(self.all_agents)
        ego = set(self.ego_agents)
        opponents = set(self.opponent_agents)
        if not self.ego_agents:
            raise ValueError("MPE2Wrapper requires at least one ego agent")
        unknown = (ego | opponents) - known
        if unknown:
            raise ValueError(f"Unknown MPE2 agents: {sorted(unknown)}")
        overlap = ego & opponents
        if overlap:
            raise ValueError(f"Agents cannot be both ego and opponent: {sorted(overlap)}")
        missing = known - ego - opponents
        if missing:
            raise ValueError(f"All MPE2 agents must be assigned: {sorted(missing)}")

    def _build_opponent_policy(self, opponent_policy):
        if hasattr(opponent_policy, "act"):
            return opponent_policy
        if opponent_policy == "random":
            return RandomPolicy(seed=self._seed)
        raise ValueError(f"Unsupported opponent policy: {opponent_policy}")

    def _flatdim(self, agent):
        return int(np.prod(self._env.observation_space(agent).shape))

    def _pad(self, value, size):
        array = np.asarray(value, dtype=np.float32).reshape(-1)
        if array.shape[0] > size:
            raise ValueError(f"Observation size {array.shape[0]} exceeds padded size {size}")
        if array.shape[0] == size:
            return array
        return np.pad(array, (0, size - array.shape[0]), mode="constant")

    def _normalise_obs(self, obs):
        normalised = dict(self._last_obs) if hasattr(self, "_last_obs") else {}
        for agent, value in obs.items():
            normalised[agent] = np.asarray(value, dtype=np.float32).reshape(-1)
        return normalised

    def _available_actions_for(self, agent):
        valid = int(self._env.action_space(agent).n)
        return [1] * valid + [0] * (self._n_actions - valid)

    def _coerce_ego_actions(self, actions):
        action_array = np.asarray(actions).reshape(-1)
        if action_array.shape[0] != self.n_agents:
            raise ValueError(
                f"Expected {self.n_agents} ego actions, got {action_array.shape[0]}"
            )
        return {
            agent: int(action_array[idx])
            for idx, agent in enumerate(self.ego_agents)
            if agent in self._env.agents
        }

    def _opponent_actions(self):
        actions = {}
        for agent in self.opponent_agents:
            if agent not in self._env.agents:
                continue
            actions[agent] = int(
                self._opponent_policy.act(
                    self._last_obs[agent], self._available_actions_for(agent)
                )
            )
        return actions

    def _aggregate_reward(self, rewards):
        ego_rewards = [float(rewards.get(agent, 0.0)) for agent in self.ego_agents]
        if self.common_reward:
            if self.reward_scalarisation == "sum":
                return float(sum(ego_rewards))
            if self.reward_scalarisation == "mean":
                return float(sum(ego_rewards) / len(ego_rewards))
            raise ValueError(
                "Invalid reward_scalarisation: "
                f"{self.reward_scalarisation} (expected 'sum' or 'mean')"
            )
        return np.asarray(ego_rewards, dtype=np.float32)

    def step(self, actions):
        env_actions = self._coerce_ego_actions(actions)
        env_actions.update(self._opponent_actions())
        obs, rewards, terminations, truncations, infos = self._env.step(env_actions)
        self._episode_steps += 1
        self._last_obs = self._normalise_obs(obs)

        terminated = bool(terminations) and all(terminations.values())
        truncated = bool(truncations) and all(truncations.values())
        episode_limit = truncated or self._episode_steps >= self.episode_limit
        info = {"episode_limit": episode_limit}
        if not (terminated or truncated):
            info["ego_agents"] = tuple(self.ego_agents)
            info["opponent_agents"] = tuple(self.opponent_agents)
        for agent, agent_info in infos.items():
            for key, value in agent_info.items():
                info[f"{agent}_{key}"] = value
        if terminated or truncated:
            self._stats["episodes"] = self._stats.get("episodes", 0) + 1
        return self.get_obs(), self._aggregate_reward(rewards), terminated, truncated, info

    def get_obs(self):
        return [self.get_obs_agent(agent_id) for agent_id in range(self.n_agents)]

    def get_obs_agent(self, agent_id):
        agent = self.ego_agents[agent_id]
        return self._pad(self._last_obs[agent], self._ego_obs_size)

    def get_obs_size(self):
        return self._ego_obs_size

    def get_state(self):
        return np.concatenate(
            [self._pad(self._last_obs[agent], self._state_obs_size) for agent in self.all_agents]
        ).astype(np.float32)

    def get_state_size(self):
        return len(self.all_agents) * self._state_obs_size

    def get_avail_actions(self):
        return [self.get_avail_agent_actions(agent_id) for agent_id in range(self.n_agents)]

    def get_avail_agent_actions(self, agent_id):
        agent = self.ego_agents[agent_id]
        return self._available_actions_for(agent)

    def get_total_actions(self):
        return self._n_actions

    def reset(self, seed=None, options=None):
        del options
        if seed is None:
            seed = self._seed
        obs, info = self._env.reset(seed=seed)
        self._episode_steps = 0
        self._last_obs = self._normalise_obs(obs)
        self._opponent_policy.reset(seed=seed)
        return self.get_obs(), info

    def render(self):
        return self._env.render()

    def close(self):
        self._env.close()

    def seed(self, seed=None):
        self._seed = seed
        self.reset(seed=seed)

    def save_replay(self):
        return None

    def get_stats(self):
        return dict(self._stats)
