import gymnasium as gym


def gym_creator(env_id: str):
    def create():
        return gym.make(env_id)

    return create


def puffer_creator(env_id: str):
    import pufferlib.emulation

    def create(buf=None, **kwargs):
        env = gym.make(env_id)
        if buf is None:
            return pufferlib.emulation.GymnasiumPufferEnv(env=env)
        return pufferlib.emulation.GymnasiumPufferEnv(env=env, buf=buf)

    return create
