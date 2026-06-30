from pathlib import Path


def test_mappo_grf_smoke_config_exists():
    assert Path("src/config/algs/mappo.yaml").exists()
    assert Path("src/config/experiments/smoke_grf.yaml").exists()
