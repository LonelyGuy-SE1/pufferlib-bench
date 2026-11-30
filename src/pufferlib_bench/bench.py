import time
from dataclasses import asdict, dataclass

import gymnasium as gym
import numpy as np


@dataclass
class Result:
    backend: str
    family: str
    env: str
    num_envs: int
    steps: int
    seconds: float
    steps_per_sec: float
    status: str
    error: str = ""

    def as_dict(self) -> dict:
        return asdict(self)


def single_space(vec, num_envs: int):
    space = getattr(vec, "single_action_space", None)
    if space is not None:
        return space
    space = vec.action_space
    shape = getattr(space, "shape", ())
    if len(shape) > 1 and shape[0] == num_envs:
        return gym.spaces.Box(low=space.low[0], high=space.high[0], dtype=space.dtype)
    return space


def sample_actions(vec, num_envs: int, rng: np.random.Generator) -> np.ndarray:
    space = single_space(vec, num_envs)
    if hasattr(space, "n"):
        return rng.integers(0, space.n, size=num_envs)
    low = np.broadcast_to(np.asarray(space.low), (num_envs, *space.shape))
    high = np.broadcast_to(np.asarray(space.high), (num_envs, *space.shape))
    return rng.uniform(low, high).astype(np.float32)


def measure(vec, num_envs: int, steps: int, warmup: int = 3) -> tuple[int, float]:
    rng = np.random.default_rng(0)
    vec.reset()
    actions = sample_actions(vec, num_envs, rng)
    for _ in range(warmup):
        vec.step(actions)
    total = 0
    start = time.perf_counter()
    while total < steps:
        vec.step(actions)
        total += num_envs
    return total, time.perf_counter() - start


def close(vec) -> None:
    try:
        vec.close()
    except Exception:
        pass
