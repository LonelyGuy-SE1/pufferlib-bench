import os
from typing import Callable

from .envs import gym_creator, puffer_creator


def gym_sync(env_id: str, num_envs: int, seed: int):
    from gymnasium.vector import SyncVectorEnv

    make = gym_creator(env_id)
    return SyncVectorEnv([make] * num_envs)


def gym_async(env_id: str, num_envs: int, seed: int):
    from gymnasium.vector import AsyncVectorEnv

    make = gym_creator(env_id)
    return AsyncVectorEnv([make] * num_envs, context="spawn")


def sb3_dummy(env_id: str, num_envs: int, seed: int):
    from stable_baselines3.common.vec_env import DummyVecEnv

    make = gym_creator(env_id)
    return DummyVecEnv([make] * num_envs)


def sb3_subproc(env_id: str, num_envs: int, seed: int):
    from stable_baselines3.common.vec_env import SubprocVecEnv

    make = gym_creator(env_id)
    return SubprocVecEnv([make] * num_envs, start_method="spawn")


def puffer_serial(env_id: str, num_envs: int, seed: int):
    return _puffer(env_id, num_envs, seed, "Serial", num_workers=0)


def puffer_multiproc(env_id: str, num_envs: int, seed: int):
    return _puffer(env_id, num_envs, seed, "Multiprocessing", num_workers=_workers(num_envs))


def _workers(num_envs: int) -> int:
    cores = os.cpu_count() or num_envs
    for workers in range(min(num_envs, cores), 0, -1):
        if num_envs % workers == 0:
            return workers
    return 1


def _puffer(env_id: str, num_envs: int, seed: int, backend_name: str, num_workers: int):
    import pufferlib.vector

    make = puffer_creator(env_id)
    backend = getattr(pufferlib.vector, backend_name)
    kwargs = {"backend": backend, "num_envs": num_envs, "seed": seed}
    if num_workers:
        kwargs["num_workers"] = num_workers
    return pufferlib.vector.make(make, **kwargs)


FAMILIES = {
    "gym-sync": ("gymnasium", gym_sync),
    "gym-async": ("gymnasium", gym_async),
    "sb3-dummy": ("stable-baselines3", sb3_dummy),
    "sb3-subproc": ("stable-baselines3", sb3_subproc),
    "puffer-serial": ("pufferlib", puffer_serial),
    "puffer-multiproc": ("pufferlib", puffer_multiproc),
}

BUILDERS: dict[str, Callable[[str, int, int], object]] = {
    name: builder for name, (_, builder) in FAMILIES.items()
}
