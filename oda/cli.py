"""Command line:
  oda run --texts DIR --routes orig,mt:pt --detector command --detector-cmd "python my_detector.py"
  oda diff --baseline audit_v1 --current audit_v2
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from .corpus import load_folder
from .detectors import get_detector
from .report import render, render_diff
from .routes import parse_routes
from .stats import diff_runs, summarize


def _load_scores(path_str: str) -> list[dict]:
    p = Path(path_str)
    if p.is_dir():
        p = p / "scores.jsonl"
    if not p.exists():
        raise FileNotFoundError(f"Scores file not found: {p}")
    return [json.loads(line) for line in p.read_text(encoding="utf-8").splitlines() if line.strip()]


def run(args: argparse.Namespace) -> int:
    passages = load_folder(args.texts, args.min_words, args.max_words)
    routes = parse_routes(args.routes, translator_cmd=args.translator_cmd)
    detector = get_detector(args.detector, cmd=args.detector_cmd, price_per_word=args.price_per_word)
    words = sum(p.n_words for p in passages) * len(routes)
    cost = words * detector.price_per_word
    print(f"{len(passages)} passages x {len(routes)} routes = about {words:,} words; estimated cost US${cost:,.2f}")
    if cost > 0 and not args.confirm_spend:
        print("Dry run only. Add --confirm-spend to call the paid detector.")
        return 0

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    rows_path = out_dir / "scores.jsonl"
    done = set()
    if rows_path.exists():
        done = {
            (r["passage_id"], r["route"])
            for r in map(json.loads, rows_path.read_text(encoding="utf-8").splitlines())
            if r
        }
    with rows_path.open("a", encoding="utf-8") as f:
        for p in passages:
            for route in routes:
                if (p.passage_id, route.name) in done:
                    continue
                text = route.apply(p.text)
                row = {
                    "passage_id": p.passage_id,
                    "source_file": p.source_file,
                    "route": route.name,
                    "detector": detector.name,
                    "score": detector.score(text),
                    "n_words": len(text.split()),
                }
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
                f.flush()

    rows = _load_scores(str(rows_path))
    report = render(summarize(rows, args.threshold), detector.name, args.threshold, len(passages), lang=args.lang)
    (out_dir / "report.md").write_text(report, encoding="utf-8")
    print(f"Report written to {out_dir / 'report.md'}")
    return 0


def diff(args: argparse.Namespace) -> int:
    base_rows = _load_scores(args.baseline)
    curr_rows = _load_scores(args.current)
    diffs = diff_runs(base_rows, curr_rows, args.threshold)
    report = render_diff(diffs, args.baseline, args.current, args.threshold, lang=args.lang)
    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(report, encoding="utf-8")
        print(f"Diff report written to {out_path}")
    else:
        print(report)
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="oda", description="Audit an AI-text detector on your own human writers.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    r = sub.add_parser("run", help="score human passages under each route and write a report")
    r.add_argument("--texts", required=True, help="folder of .txt/.md files written by people")
    r.add_argument("--routes", default="orig", help="comma list: orig, mt:<lang> (e.g. orig,mt:pt,mt:hi)")
    r.add_argument("--detector", default="mock", help="mock | command")
    r.add_argument(
        "--detector-cmd",
        default=None,
        help="for --detector command: program that reads text on stdin and prints a score in [0,1]",
    )
    r.add_argument(
        "--translator-cmd",
        default=None,
        help="optional external translator command (JSON stdin/stdout) for commercial-licensed MT routes",
    )
    r.add_argument("--price-per-word", type=float, default=0.0, help="USD per word, for the cost estimate of a paid detector")
    r.add_argument("--threshold", type=float, default=0.5, help="score at or above which a text counts as flagged")
    r.add_argument("--lang", default="en", choices=["en", "pt", "es"], help="report language (en, pt, es)")
    r.add_argument("--out", default="audit_out")
    r.add_argument("--min-words", type=int, default=150)
    r.add_argument("--max-words", type=int, default=400)
    r.add_argument("--confirm-spend", action="store_true", help="required before calling a paid detector")

    d = sub.add_parser("diff", help="compare two audit runs to detect silent model drift")
    d.add_argument("--baseline", required=True, help="baseline audit folder or scores.jsonl")
    d.add_argument("--current", required=True, help="current audit folder or scores.jsonl")
    d.add_argument("--threshold", type=float, default=0.5, help="score at or above which a text counts as flagged")
    d.add_argument("--lang", default="en", choices=["en", "pt", "es"], help="report language (en, pt, es)")
    d.add_argument("--out", default=None, help="optional output Markdown file (prints to stdout if omitted)")

    args = ap.parse_args(argv)
    if args.cmd == "run":
        return run(args)
    return diff(args)


if __name__ == "__main__":
    raise SystemExit(main())
