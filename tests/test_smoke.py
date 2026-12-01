from splatbench import __version__
from splatbench.config import load_config
from splatbench.sfm.registry import FRONTENDS


def test_version():
    assert __version__


def test_configs_load():
    assert load_config("splat")["iterations"] > 0
    assert load_config("ablation")["fractions"] == [1.0, 0.5, 0.1]
    for name in FRONTENDS:
        assert load_config(f"frontends/{name}")["name"] == name
