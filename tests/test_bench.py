import gymnasium as gym
import numpy as np

from pufferlib_bench.bench import sample_actions


class FakeVec:
    def __init__(self, space, num_envs):
        self.action_space = space
        self.num_envs = num_envs


def test_discrete_actions():
    vec = FakeVec(gym.spaces.Discrete(4), 8)
    actions = sample_actions(vec, 8, np.random.default_rng(0))
    assert actions.shape == (8,)
    assert actions.max() < 4


def test_batched_box_actions():
    space = gym.spaces.Box(-1.0, 1.0, (8, 17), dtype=np.float32)
    actions = sample_actions(FakeVec(space, 8), 8, np.random.default_rng(0))
    assert actions.shape == (8, 17)
    assert actions.dtype == np.float32


def test_unbatched_box_actions():
    space = gym.spaces.Box(-1.0, 1.0, (17,), dtype=np.float32)
    actions = sample_actions(FakeVec(space, 8), 8, np.random.default_rng(0))
    assert actions.shape == (8, 17)


def test_single_action_space_takes_precedence():
    vec = FakeVec(gym.spaces.Box(-1.0, 1.0, (8, 17), dtype=np.float32), 8)
    vec.single_action_space = gym.spaces.Box(-1.0, 1.0, (17,), dtype=np.float32)
    actions = sample_actions(vec, 8, np.random.default_rng(0))
    assert actions.shape == (8, 17)
