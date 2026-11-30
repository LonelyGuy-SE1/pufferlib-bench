from dataclasses import dataclass, field

ENV_PRESETS = {
    "breakout": "ALE/Breakout-v5",
    "pong": "ALE/Pong-v5",
    "bipedal": "BipedalWalker-v3",
    "lunar": "LunarLander-v2",
    "cartpole": "CartPole-v1",
}

DEFAULT_BACKENDS = (
    "gym-sync",
    "gym-async",
    "sb3-dummy",
    "sb3-subproc",
    "puffer-serial",
    "puffer-multiproc",
)


@dataclass(frozen=True)
class Config:
    env: str = ENV_PRESETS["breakout"]
    num_envs: int = 32
    steps: int = 200_000
    warmup: int = 3
    seed: int = 0
    backends: tuple[str, ...] = field(default=DEFAULT_BACKENDS)

    def resolved_env(self) -> str:
        return ENV_PRESETS.get(self.env, self.env)
