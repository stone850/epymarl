from pathlib import Path


def test_mappo_smacv2_smoke_config_exists():
    assert Path("src/config/algs/mappo.yaml").exists()
    assert Path("src/config/experiments/smoke_smacv2.yaml").exists()
