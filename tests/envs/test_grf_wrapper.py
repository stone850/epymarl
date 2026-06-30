from pathlib import Path


def test_grf_wrapper_is_reserved_multiagent_env_adapter():
    source = Path("src/envs/grf_wrapper.py").read_text()

    assert "class GRFWrapper(MultiAgentEnv)" in source
    assert "NotImplementedError" in source
