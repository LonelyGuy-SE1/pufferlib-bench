from pufferlib_bench.config import ENV_PRESETS, Config


def test_preset_resolution():
    assert Config(env="montezuma").resolved_env() == ENV_PRESETS["montezuma"]
    assert Config(env="humanoid").resolved_env() == "Humanoid-v4"


def test_unknown_env_passes_through():
    assert Config(env="ALE/Pong-v5").resolved_env() == "ALE/Pong-v5"


def test_defaults():
    cfg = Config()
    assert cfg.num_envs == 32
    assert "puffer-multiproc" in cfg.backends
    assert "gym-sync" in cfg.backends
