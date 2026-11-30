import gymnasium as gym


def gym_creator(env_id: str):
    def create():
        return gym.make(env_id)

    return create


def puffer_creator(env_id: str):
    import pufferlib.emulation

    def create():
        return pufferlib.emulation.GymnasiumPufferEnv(env=gym.make(env_id))

    return create
