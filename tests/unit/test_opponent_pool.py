import runpy

import pytest


def test_opponent_pool_registers_and_lists_policies():
    pool_cls = runpy.run_path("src/envs/opponents/pool.py")["OpponentPolicyPool"]
    pool = pool_cls()
    policy = object()
    pool.register("policy", policy)

    assert pool.get("policy") is policy
    assert pool.names() == ["policy"]


def test_opponent_pool_rejects_duplicate_names():
    pool_cls = runpy.run_path("src/envs/opponents/pool.py")["OpponentPolicyPool"]
    pool = pool_cls()
    pool.register("policy", object())

    with pytest.raises(ValueError):
        pool.register("policy", object())
