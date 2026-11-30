import argparse
import json
import platform
import sys
from pathlib import Path

from .backends import BUILDERS, FAMILIES
from .bench import Result, close, measure
from .report import markdown, summary

DEFAULT_BACKENDS = list(BUILDERS)


def run_backend(name: str, env_id: str, num_envs: int, steps: int, seed: int) -> Result:
    family, _ = FAMILIES[name]
    vec = None
    try:
        vec = BUILDERS[name](env_id, num_envs, seed)
        total, seconds = measure(vec, num_envs, steps)
        return Result(
            backend=name,
            family=family,
            env=env_id,
            num_envs=num_envs,
            steps=total,
            seconds=seconds,
            steps_per_sec=total / seconds if seconds > 0 else 0.0,
            status="ok",
        )
    except Exception as exc:
        return Result(
            backend=name,
            family=family,
            env=env_id,
            num_envs=num_envs,
            steps=0,
            seconds=0.0,
            steps_per_sec=0.0,
            status="error",
            error=f"{type(exc).__name__}: {exc}"[:180],
        )
    finally:
        if vec is not None:
            close(vec)


def run(
    env: str = "CartPole-v1",
    backends: list[str] | None = None,
    num_envs: int = 32,
    steps: int = 50_000,
    seed: int = 0,
) -> dict:
    names = backends or DEFAULT_BACKENDS
    results = [run_backend(n, env, num_envs, steps, seed) for n in names]
    return {
        "meta": {
            "env": env,
            "num_envs": num_envs,
            "steps": steps,
            "python": platform.python_version(),
            "platform": platform.platform(),
            "machine": platform.machine(),
        },
        "results": [r.as_dict() for r in results],
        "summary": summary(results),
        "markdown": markdown(results),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="pufferlib-bench")
    parser.add_argument("--env", default="CartPole-v1")
    parser.add_argument("--backends", nargs="*", default=None, choices=DEFAULT_BACKENDS)
    parser.add_argument("--num-envs", type=int, default=32)
    parser.add_argument("--steps", type=int, default=50_000)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--out", type=Path, default=Path("results"))
    args = parser.parse_args(argv)

    payload = run(args.env, args.backends, args.num_envs, args.steps, args.seed)

    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "benchmark.json").write_text(json.dumps(payload, indent=2))
    (args.out / "benchmark.md").write_text(payload["markdown"] + "\n")
    print(payload["markdown"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
