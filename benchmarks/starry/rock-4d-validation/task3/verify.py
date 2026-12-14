"""Audit the published observations offline. This script never talks to a board."""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def table(path):
    return list(csv.DictReader(read(path).splitlines()))


def check(condition, name):
    if not condition:
        raise ValueError(name)


def discovery():
    calls = table("calls.csv")
    check(len(calls) == len({r["request_id"] for r in calls}) == 24, "unique RPCs")
    check(all(float(row["rtt_ms"]) > 0 for row in calls), "round trip")
    matrix = {(r["container"], r["profile"]) for r in calls}
    check(matrix == {(a, b) for a in ("host", "macvlan")
                     for b in ("auto", "bound", "peers", "autopeer")}, "matrix")
    summary = read("verify.txt")
    for case in "ABCDEFGH":
        group = [r for r in calls if r["case"] == case]
        check(len(group) == 3, f"calls in {case}")
        for r in group:
            key = f"{case} {r['container']} {r['profile']} "
            check(any(line.startswith(key) and "success 3 calls 3" in line
                      for line in summary.splitlines()), key)
    check("cold1 " in summary and "cold2 " in summary and
          "RECOVERED 3 28 next_response_s 0.843" in summary, "recovery")
    print("3         24 matched RPCs, 28 replies after link recovery")


if __name__ == "__main__":
    discovery()
