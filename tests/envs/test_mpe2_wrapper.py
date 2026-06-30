import sys
from pathlib import Path

import numpy as np


sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from envs.mpe2_wrapper import MPE2Wrapper  # noqa: E402


class TrackingOpponentPolicy:
    def __init__(self):
        self.reset_seeds = []

    def reset(self, seed=None):
        self.reset_seeds.append(seed)

    def act(self, observation, available_actions=None):
        del observation
        for action, available in enumerate(available_actions):
            if available:
                return action
        raise AssertionError("TrackingOpponentPolicy received no available actions")


def make_env(seed=0, time_limit=5, opponent_policy="random"):
    return MPE2Wrapper(
        scenario="simple_tag",
        time_limit=time_limit,
        seed=seed,
        common_reward=True,
        reward_scalarisation="sum",
        ego_agents=["agent_0"],
        opponent_agents=["adversary_0", "adversary_1", "adversary_2"],
        opponent_policy=opponent_policy,
    )


def test_reset_and_step_shapes():
    env = make_env(seed=3, time_limit=5)
    try:
        obs, _ = env.reset(seed=3)
        env_info = env.get_env_info()

        assert env_info["n_agents"] == 1
        assert env_info["n_actions"] == 5
        assert len(obs) == 1
        assert np.asarray(obs).shape == (1, env_info["obs_shape"])
        assert np.asarray(env.get_state()).shape == (env_info["state_shape"],)
        assert np.asarray(env.get_avail_actions()).shape == (1, 5)

        next_obs, reward, terminated, truncated, info = env.step([0])

        assert np.asarray(next_obs).shape == (1, env_info["obs_shape"])
        assert isinstance(reward, float)
        assert isinstance(terminated, bool)
        assert isinstance(truncated, bool)
        assert info["ego_agents"] == ("agent_0",)
        assert info["opponent_agents"] == ("adversary_0", "adversary_1", "adversary_2")
    finally:
        env.close()


def test_agent_order_is_stable_across_resets():
    env = make_env(seed=4, time_limit=5)
    try:
        assert env.ego_agents == ["agent_0"]
        assert env.opponent_agents == ["adversary_0", "adversary_1", "adversary_2"]
        env.reset(seed=4)
        first_order = list(env.ego_agents)
        env.step([0])
        env.reset(seed=5)

        assert env.ego_agents == first_order
        assert env._agent_to_id == {"agent_0": 0}
    finally:
        env.close()


def test_seed_reproducibility_for_fixed_actions():
    env_a = make_env(seed=9, time_limit=5)
    env_b = make_env(seed=9, time_limit=5)
    try:
        obs_a, _ = env_a.reset(seed=9)
        obs_b, _ = env_b.reset(seed=9)
        np.testing.assert_allclose(obs_a, obs_b)
        np.testing.assert_allclose(env_a.get_state(), env_b.get_state())

        for actions in ([0], [1], [2]):
            obs_a, reward_a, terminated_a, truncated_a, _ = env_a.step(actions)
            obs_b, reward_b, terminated_b, truncated_b, _ = env_b.step(actions)
            np.testing.assert_allclose(obs_a, obs_b)
            assert reward_a == reward_b
            assert terminated_a == terminated_b
            assert truncated_a == truncated_b
    finally:
        env_a.close()
        env_b.close()


def test_episode_ends_at_time_limit():
    env = make_env(seed=11, time_limit=2)
    try:
        env.reset(seed=11)
        ended = False
        last_info = {}
        for _ in range(3):
            _, _, terminated, truncated, last_info = env.step([0])
            ended = terminated or truncated
            if ended:
                break

        assert ended
        assert last_info["episode_limit"] is True
    finally:
        env.close()


def test_opponent_policy_reset_is_called():
    policy = TrackingOpponentPolicy()
    env = make_env(seed=13, time_limit=5, opponent_policy=policy)
    try:
        env.reset(seed=13)
        env.reset(seed=14)

        assert policy.reset_seeds == [13, 14]
    finally:
        env.close()
