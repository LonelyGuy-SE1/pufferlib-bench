# pufferlib-bench

How much faster is PufferLib's vectorization layer than the alternatives people actually use?

This repo measures raw environment throughput (environment steps per second) for the same environment across six vectorization backends, from three families. Everything runs on a rented Modal GPU container, so the numbers are reproducible from a clean machine.

## What is measured

Only the environment layer: `reset`, then repeated `step` calls with random actions. No policy network, no optimizer. That isolates the thing PufferLib claims to be good at.

`ALE/MontezumaRevenge-v5` is the primary environment. It is the standard hard-exploration Atari benchmark: sparse reward, long horizons, and enough per-step overhead that the vectorization layer is what you are actually measuring. `Humanoid-v4` is included as the opposite case, a compute-heavy MuJoCo control task where physics dominates and the harness is a smaller share of the cost.

## Results

Hardware for both runs: Modal container, 8 vCPU requested (21 to 24 cores visible), Python 3.11. Environment stepping is CPU bound, so the GPU attached to the image is idle during measurement.

### Montezuma's Revenge, 32 envs, 200k steps

| backend | family | steps/s | relative |
| --- | --- | --- | --- |
| puffer-multiproc | pufferlib | 18,563 | 1.00x |
| gym-async | gymnasium | 9,063 | 0.49x |
| sb3-subproc | stable-baselines3 | 6,290 | 0.34x |
| puffer-serial | pufferlib | 2,082 | 0.11x |
| sb3-dummy | stable-baselines3 | 2,080 | 0.11x |
| gym-sync | gymnasium | 2,080 | 0.11x |

### Humanoid, 32 envs, 100k steps

| backend | family | steps/s | relative |
| --- | --- | --- | --- |
| puffer-multiproc | pufferlib | 10,956 | 1.00x |
| gym-async | gymnasium | 10,069 | 0.92x |
| sb3-subproc | stable-baselines3 | 9,905 | 0.90x |
| puffer-serial | pufferlib | 1,588 | 0.14x |
| gym-sync | gymnasium | 1,521 | 0.14x |
| sb3-dummy | stable-baselines3 | 1,507 | 0.14x |

## Reading the numbers

On Atari, PufferLib's multiprocessing backend runs 2.0x faster than Gymnasium's async vectorization and 3.0x faster than SB3's subprocess backend. The three single-process backends land within 0.1 percent of each other, which is the expected result: with no parallelism they are all just calling the same ALE stepping code.

On Humanoid the picture changes. PufferLib still wins, but by 9 percent rather than 100 percent. MuJoCo physics costs so much per step that the vectorization overhead stops being the bottleneck, and any parallel backend lands in the same place.

The practical version: PufferLib's advantage is largest when the environment is cheap to step, and it shrinks toward zero as per-step compute grows. That is the regime Atari sits in, and it is why the Atari numbers look the way they do.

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
tests/          unit tests for config, action sampling, reporting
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

Single run, no confidence intervals. Environment stepping is CPU bound, so the GPU is not doing the work here; container shape and scheduling are what vary between runs. PufferLib 3.0 is pinned because it is the last release with a Python vector API. PufferLib multiprocessing requires `num_envs` to be divisible by `num_workers`, so the builder picks the largest divisor of `num_envs` that fits the core count.

## License

MIT
