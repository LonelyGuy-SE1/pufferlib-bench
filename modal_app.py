import json
from pathlib import Path

import modal

app = modal.App("pufferlib-bench")

image = (
    modal.Image.debian_slim(python_version="3.11")
    .apt_install("build-essential", "git")
    .pip_install(
        "numpy<2.0",
        "gymnasium==0.29.1",
        "torch==2.4.1",
        "stable-baselines3==2.1.0",
        "pufferlib==3.0.0",
    )
    .add_local_dir("src", remote_path="/root/src")
    .env({"PYTHONPATH": "/root/src"})
)


@app.function(image=image, gpu="L4", timeout=3600, cpu=8, memory=16384)
def benchmark(env: str, backends: list[str], num_envs: int, steps: int, seed: int) -> dict:
    from pufferlib_bench.cli import run

    return run(env, backends, num_envs, steps, seed)


@app.local_entrypoint()
def main(
    env: str = "CartPole-v1",
    backends: str = "gym-sync,gym-async,sb3-dummy,sb3-subproc,puffer-serial,puffer-multiproc",
    num_envs: int = 32,
    steps: int = 50_000,
    seed: int = 0,
    out: str = "results",
) -> None:
    payload = benchmark.remote(
        env, [b for b in backends.split(",") if b], num_envs, steps, seed
    )
    target = Path(out)
    target.mkdir(parents=True, exist_ok=True)
    (target / "benchmark.json").write_text(json.dumps(payload, indent=2))
    (target / "benchmark.md").write_text(payload["markdown"] + "\n")
    print(payload["markdown"])
    print(json.dumps(payload["summary"], indent=2))
