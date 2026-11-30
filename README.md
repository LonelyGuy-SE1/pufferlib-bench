# pufferlib-bench

How much faster is PufferLib's vectorization layer than the alternatives people actually use?

This repo measures raw environment throughput (environment steps per second) for the same environment across six vectorization backends, from three families. Everything runs on a rented Modal GPU container, so the numbers are reproducible from a clean machine.

## What is measured

Only the environment layer: `reset`, then repeated `step` calls with random actions. No policy network, no optimizer. That isolates the thing PufferLib claims to be good at.

`ALE/MontezumaRevenge-v5` is the primary environment. It is the standard hard-exploration Atari benchmark: sparse reward, long horizons, and a per-step cost heavy enough that the vectorization layer, not the game logic, is what you are measuring. `Humanoid-v4` is included as a compute-heavy MuJoCo control task where physics, not the harness, dominates.

## Results

### Montezuma's Revenge, 32 envs, 200k steps

| backend | family | steps/s | relative |
| --- | --- | --- | --- |
| puffer-multiproc | pufferlib | 18,561 | 1.00x |
| gym-async | gymnasium | 8,764 | 0.47x |
| sb3-subproc | stable-baselines3 | 6,403 | 0.34x |
| puffer-serial | pufferlib | 2,104 | 0.11x |
| sb3-dummy | stable-baselines3 | 2,076 | 0.11x |
| gym-sync | gymnasium | 2,067 | 0.11x |

Hardware: Modal L4 GPU container, 8 vCPU requested, 24 hardware cores reported, Python 3.11.

PufferLib's multiprocessing backend runs 2.1x faster than Gymnasium's async vectorization and 2.9x faster than SB3's subprocess backend on the same game. The single-process backends from all three families land within 2 percent of each other, which is the expected result: with no parallelism they are all just calling the same ALE stepping code.

## Layout

```
src/pufferlib_bench/
  config.py     experiment config and env presets
  envs.py       env creators, gymnasium and pufferlib variants
  backends.py   one builder per vectorization backend
  bench.py      timing core, action sampling, result record
  report.py     markdown and json output
  cli.py        argument parsing and orchestration
modal_app.py    Modal image and remote entrypoint
tests/          unit tests for config and reporting
results/        committed benchmark output
```

Adding a backend means writing one function with the signature `(env_id, num_envs, seed) -> vec` and registering it in `FAMILIES`. A backend that raises is recorded with its error rather than aborting the run, so one broken install does not cost you the whole benchmark.

## Reproduce

```bash
pip install -e ".[cloud,dev]"
modal run modal_app.py --env montezuma --num-envs 32 --steps 200000 --out results/montezuma
modal run modal_app.py --env humanoid --num-envs 32 --steps 100000 --out results/humanoid
```

Locally, without Modal:

```bash
pufferlib-bench --env montezuma --num-envs 32 --steps 200000 --out results
```

Presets: `montezuma`, `pitfall`, `humanoid`, `bipedal`, `breakout`, `cartpole`. Any gymnasium env id also works.

## Caveats

Numbers are single run, no confidence intervals. Environment stepping is CPU bound, so the GPU is not doing the work here; the container shape (cores and scheduling) is what varies between runs. PufferLib 3.0 is pinned because it is the last release with a Python vector API.

## License

MIT
