"""False-positive rates and drift comparisons with honest uncertainty."""
from __future__ import annotations

import math
from dataclasses import dataclass


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Wilson score interval for a proportion k/n (well behaved for small n and k=0)."""
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, centre - half), min(1.0, centre + half))


def exact_mcnemar_p(b: int, c: int) -> float:
    """Two-sided exact McNemar p-value for discordant pairs (b = 0->1, c = 1->0)."""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    tail = sum(math.comb(n, i) for i in range(k + 1)) / (2 ** n)
    return min(1.0, 2.0 * tail)


@dataclass
class RouteResult:
    route: str
    n: int
    flagged: int
    mean_score: float

    @property
    def fpr(self) -> float:
        return self.flagged / self.n if self.n else float("nan")

    @property
    def ci(self) -> tuple[float, float]:
        return wilson(self.flagged, self.n)


@dataclass
class RouteDiff:
    route: str
    n_matched: int
    baseline_flagged: int
    current_flagged: int
    newly_flagged: int
    newly_cleared: int
    baseline_mean: float
    current_mean: float
    p_value: float

    @property
    def baseline_fpr(self) -> float:
        return self.baseline_flagged / self.n_matched if self.n_matched else float("nan")

    @property
    def current_fpr(self) -> float:
        return self.current_flagged / self.n_matched if self.n_matched else float("nan")

    @property
    def fpr_delta(self) -> float:
        return self.current_fpr - self.baseline_fpr

    @property
    def mean_delta(self) -> float:
        return self.current_mean - self.baseline_mean


def summarize(rows: list[dict], threshold: float) -> list[RouteResult]:
    """rows: dicts with 'route' and 'score'. All texts are human-written, so every flag is a false positive."""
    by: dict[str, list[float]] = {}
    for r in rows:
        by.setdefault(r["route"], []).append(r["score"])
    out = []
    for route, scores in by.items():
        out.append(RouteResult(route, len(scores), sum(s >= threshold for s in scores),
                               sum(scores) / len(scores)))
    return out


def diff_runs(baseline_rows: list[dict], current_rows: list[dict], threshold: float) -> list[RouteDiff]:
    """Compare two audit runs on matched (passage_id, route) pairs to detect silent model drift."""
    base_map = {(r["passage_id"], r["route"]): float(r["score"]) for r in baseline_rows}
    curr_map = {(r["passage_id"], r["route"]): float(r["score"]) for r in current_rows}

    by_route: dict[str, list[tuple[float, float]]] = {}
    for key, b_score in base_map.items():
        if key in curr_map:
            _, route = key
            by_route.setdefault(route, []).append((b_score, curr_map[key]))

    diffs: list[RouteDiff] = []
    for route, pairs in by_route.items():
        n = len(pairs)
        b_flags = [b >= threshold for b, _ in pairs]
        c_flags = [c >= threshold for _, c in pairs]
        newly_flagged = sum(not b and c for b, c in zip(b_flags, c_flags))
        newly_cleared = sum(b and not c for b, c in zip(b_flags, c_flags))
        diffs.append(
            RouteDiff(
                route=route,
                n_matched=n,
                baseline_flagged=sum(b_flags),
                current_flagged=sum(c_flags),
                newly_flagged=newly_flagged,
                newly_cleared=newly_cleared,
                baseline_mean=sum(b for b, _ in pairs) / n,
                current_mean=sum(c for _, c in pairs) / n,
                p_value=exact_mcnemar_p(newly_flagged, newly_cleared),
            )
        )
    return diffs
