import time
from dataclasses import asdict, dataclass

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


def sample_actions(vec, num_envs: int, rng: np.random.Generator) -> np.ndarray:
    single = getattr(vec, "single_action_space", None)
    if single is not None:
        if hasattr(single, "n"):
            return rng.integers(0, single.n, size=num_envs)
        return np.array([single.sample() for _ in range(num_envs)], dtype=np.float32)
    batched = vec.action_space
    sample = batched.sample()
    if np.ndim(sample) > 0:
        return np.asarray(sample)
    return np.array([batched.sample() for _ in range(num_envs)])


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
