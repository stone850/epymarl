from pathlib import Path


def test_existing_smacv2_wrapper_is_reused():
    assert Path("src/envs/smacv2_wrapper.py").exists()
    assert Path("src/config/envs/sc2v2.yaml").exists()
