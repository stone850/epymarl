import runpy


def test_multiagent_env_contract_exposes_required_methods():
    module = runpy.run_path("src/envs/multiagentenv.py")
    multiagent_env = module["MultiAgentEnv"]
    required = {
        "step",
        "get_obs",
        "get_obs_agent",
        "get_state",
        "get_avail_actions",
        "get_total_actions",
        "reset",
        "close",
        "get_env_info",
    }
    assert required.issubset(set(dir(multiagent_env)))
