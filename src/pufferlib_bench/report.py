from .bench import Result

HEADER = "| backend | family | envs | steps/s | wall (s) | status |"
RULE = "| --- | --- | --- | --- | --- | --- |"


def markdown(results: list[Result]) -> str:
    ok = [r for r in results if r.status == "ok"]
    bad = [r for r in results if r.status != "ok"]
    best = max((r.steps_per_sec for r in ok), default=0.0)
    rows = [HEADER, RULE]
    for r in sorted(ok, key=lambda x: -x.steps_per_sec):
        rel = r.steps_per_sec / best if best else 0.0
        rows.append(
            f"| {r.backend} | {r.family} | {r.num_envs} | "
            f"{r.steps_per_sec:,.0f} ({rel:.2f}x) | {r.seconds:.2f} | ok |"
        )
    for r in bad:
        rows.append(
            f"| {r.backend} | {r.family} | {r.num_envs} | 0 | 0.00 | {r.error} |"
        )
    return "\n".join(rows)


def summary(results: list[Result]) -> dict:
    ok = [r for r in results if r.status == "ok"]
    best = max(ok, key=lambda r: r.steps_per_sec, default=None)
    return {
        "backends": len(results),
        "ok": len(ok),
        "failed": len(results) - len(ok),
        "best": best.backend if best else None,
        "best_steps_per_sec": best.steps_per_sec if best else 0.0,
    }
