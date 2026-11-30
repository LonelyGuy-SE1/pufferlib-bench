import argparse
import json
import os
import platform
import sys
from pathlib import Path

from .backends import BUILDERS, FAMILIES
from .bench import Result, close, measure
from .config import DEFAULT_BACKENDS, Config
from .report import markdown, summary


def run_backend(cfg: Config, name: str) -> Result:
    family = FAMILIES[name][0]
    env_id = cfg.resolved_env()
    vec = None
    try:
        vec = BUILDERS[name](env_id, cfg.num_envs, cfg.seed)
        total, seconds = measure(vec, cfg.num_envs, cfg.steps, cfg.warmup)
        return Result(
            backend=name,
            family=family,
            env=env_id,
            num_envs=cfg.num_envs,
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
            num_envs=cfg.num_envs,
            steps=0,
            seconds=0.0,
            steps_per_sec=0.0,
            status="error",
            error=f"{type(exc).__name__}: {exc}"[:180],
        )
    finally:
        if vec is not None:
            close(vec)


def run(cfg: Config) -> dict:
    results = [run_backend(cfg, name) for name in cfg.backends]
    return {
        "meta": {
            "env": cfg.resolved_env(),
            "num_envs": cfg.num_envs,
            "steps": cfg.steps,
            "warmup": cfg.warmup,
            "seed": cfg.seed,
            "python": platform.python_version(),
            "platform": platform.platform(),
            "machine": platform.machine(),
            "cpu_count": os.cpu_count(),
        },
        "results": [r.as_dict() for r in results],
        "summary": summary(results),
        "markdown": markdown(results),
    }


def write(payload: dict, out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    (out / "benchmark.json").write_text(json.dumps(payload, indent=2))
    (out / "benchmark.md").write_text(payload["markdown"] + "\n")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="pufferlib-bench")
    parser.add_argument("--env", default=Config.env)
    parser.add_argument("--num-envs", type=int, default=Config.num_envs)
    parser.add_argument("--steps", type=int, default=Config.steps)
    parser.add_argument("--warmup", type=int, default=Config.warmup)
    parser.add_argument("--seed", type=int, default=Config.seed)
    parser.add_argument("--backends", nargs="*", default=list(DEFAULT_BACKENDS))
    parser.add_argument("--out", type=Path, default=Path("results"))
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    cfg = Config(
        env=args.env,
        num_envs=args.num_envs,
        steps=args.steps,
        warmup=args.warmup,
        seed=args.seed,
        backends=tuple(args.backends),
    )
    payload = run(cfg)
    write(payload, args.out)
    print(payload["markdown"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
