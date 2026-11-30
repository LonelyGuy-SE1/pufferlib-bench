import json
from pathlib import Path

import modal

BACKENDS = (
    "gym-sync",
    "gym-async",
    "sb3-dummy",
    "sb3-subproc",
    "puffer-serial",
    "puffer-multiproc",
)

app = modal.App("pufferlib-bench")

image = (
    modal.Image.debian_slim(python_version="3.11")
    .apt_install("build-essential", "git", "swig", "cmake")
    .pip_install(
        "numpy<2.0",
        "gymnasium[atari,accept-rom-license,box2d,mujoco]==0.29.1",
        "torch==2.4.1",
        "stable-baselines3==2.1.0",
        "pufferlib==3.0.0",
    )
    .run_commands("AutoROM --accept-license --quiet")
    .add_local_dir("src", remote_path="/root/src")
    .env({"PYTHONPATH": "/root/src"})
)


@app.function(image=image, gpu="L4", timeout=3600, cpu=8, memory=16384)
def benchmark(config: dict) -> dict:
    from pufferlib_bench.cli import run
    from pufferlib_bench.config import Config

    return run(Config(**config))


@app.local_entrypoint()
def main(
    env: str = "montezuma",
    backends: str = ",".join(BACKENDS),
    num_envs: int = 32,
    steps: int = 200_000,
    warmup: int = 3,
    seed: int = 0,
    out: str = "results",
) -> None:
    config = {
        "env": env,
        "backends": tuple(b for b in backends.split(",") if b),
        "num_envs": num_envs,
        "steps": steps,
        "warmup": warmup,
        "seed": seed,
    }
    payload = benchmark.remote(config)
    target = Path(out)
    target.mkdir(parents=True, exist_ok=True)
    (target / "benchmark.json").write_text(json.dumps(payload, indent=2))
    (target / "benchmark.md").write_text(payload["markdown"] + "\n")
    print(payload["markdown"])
    print(json.dumps(payload["summary"], indent=2))
