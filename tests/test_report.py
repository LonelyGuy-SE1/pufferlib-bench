from pufferlib_bench.bench import Result
from pufferlib_bench.report import markdown, summary


def _result(name, sps, status="ok", error=""):
    return Result(name, "family", "env", 4, 100, 1.0, sps, status, error)


def test_markdown_sorted_by_throughput():
    md = markdown([_result("slow", 100.0), _result("fast", 200.0)])
    assert md.index("fast") < md.index("slow")
    assert "(1.00x)" in md
    assert "(0.50x)" in md


def test_markdown_reports_errors():
    md = markdown([_result("broken", 0.0, "error", "RuntimeError: boom")])
    assert "RuntimeError: boom" in md


def test_summary_counts():
    s = summary([_result("a", 100.0), _result("b", 0.0, "error", "boom")])
    assert s == {
        "backends": 2,
        "ok": 1,
        "failed": 1,
        "best": "a",
        "best_steps_per_sec": 100.0,
    }
