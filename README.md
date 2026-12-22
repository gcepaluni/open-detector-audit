# Open Detector Audit

[![CI](https://github.com/gcepaluni/open-detector-audit/actions/workflows/ci.yml/badge.svg)](https://github.com/gcepaluni/open-detector-audit/actions/workflows/ci.yml)

**Test an AI-text detector on your own human writers, in their languages, before you trust it.**

AI-text detectors increasingly decide who is accused of cheating, which manuscripts are desk-rejected, and
which applicants look "inauthentic". Most detectors are validated on native English prose. Universities,
journals, compliance teams, and public institutions outside the English-speaking world rarely have an
independent way to verify false-positive rates on their own writers, or to notice when a vendor silently
updates a model behind an API.

Open Detector Audit is a small, vendor-neutral, local-first CLI tool that answers two questions:

1. If we run a detector on writing we know is human, how often does it flag someone (overall and after
   translation round trips)?
2. Did the detector's false-positive rate shift after a vendor model update (`oda diff`)?

## How it works

1. **Bring verified human writing.** Put `.txt` or `.md` files you know were written by people (for example,
   essays written before 2022) in a folder. Nothing leaves your machine except, if you choose, calls to the
   detector or translator you configure.
2. **Apply real-world routes.** `ORIG` tests the text as written. `MT:<lang>` runs a round-trip translation
   (`en -> lang -> en`) to approximate writers drafting or checking text across languages. By default it uses
   local NLLB-200 (`[mt]` extra, non-commercial); for commercial audits, pass `--translator-cmd` to plug in
   any commercial-licensed model or API (see `examples/translator_template.py`).
3. **Score, report, and monitor drift.** Every flag on verified human prose is a false positive. `oda run`
   outputs false-positive rates with 95% Wilson intervals in English, Portuguese, or Spanish (`--lang en|pt|es`).
   `oda diff` compares two runs on matched passages with an exact McNemar test to flag silent model drift.

## Em português

O Open Detector Audit testa um detector de texto por IA nos textos de pessoas reais da sua instituição, nos idiomas delas, antes que o detector seja usado para acusar alguém. Ele mede quantas vezes o detector acusa texto escrito por humanos (falso positivo), inclusive depois de tradução, e avisa quando o fornecedor muda o modelo sem aviso (`oda diff`). Os relatórios saem em português, inglês ou espanhol. Veja um [exemplo de relatório](examples/sample_report_pt.md).

## Who it is for

- **Universities and exam boards** that use, or are about to buy, an AI-text detector and need its false-positive rate on their own students, including non-native writers.
- **Journals and publishers** that screen manuscripts from authors outside the English-speaking world.
- **Compliance and legal teams** that must document accuracy, robustness and monitoring of third-party AI tools (for example under the EU AI Act or Brazil's proposed AI law, PL 2338/2023).
- **Researchers** who need a reproducible, vendor-neutral protocol with confidence intervals.

## Quick start

```bash
pip install -e ".[dev]"        # core has zero runtime dependencies
# Optional local NLLB-200 backend (CC-BY-NC 4.0, non-commercial):
# pip install -e ".[mt,dev]"

# Offline dry run with the mock detector (no key, no cost)
oda run --texts examples/sample_texts --routes orig --detector mock --lang en

# Portuguese or Spanish report
oda run --texts examples/sample_texts --routes orig --detector mock --lang pt

# Real audit with any vendor via a small stdin/stdout script (see examples/detector_template.py)
oda run --texts my_essays --routes orig,mt:pt,mt:es \
  --detector command --detector-cmd "python my_detector.py" \
  --translator-cmd "python examples/translator_template.py" \
  --price-per-word 0.0005                  # dry run: prints estimated cost
oda run --texts my_essays --routes orig,mt:pt,mt:es \
  --detector command --detector-cmd "python my_detector.py" \
  --translator-cmd "python examples/translator_template.py" \
  --price-per-word 0.0005 --confirm-spend  # runs the audit

# Detect silent model drift between two audit runs
oda diff --baseline audit_jan --current audit_feb --out drift_report.md
```

Runs are resumable: scores append to `audit_out/scores.jsonl`, and re-running skips completed pairs.

## Status

Version 0.2.0. Core pipeline (`oda run`), matched drift detection (`oda diff` with exact McNemar test),
pluggable commercial translation backends (`--translator-cmd`), and multilingual reports (`en`, `pt`, `es`)
are implemented with zero required runtime dependencies. Planned next: grammar-editing routes, speech-to-text
routes, and evaluation harnesses for agentic workflows.

## Responsible use

- This tool measures **false positives on human writing**. It is not an evasion guide and does not ship
  "humanizer" routes.
- Only audit writing you have the right to process, with writer consent where required.
- The code in this repository is licensed Apache-2.0. The optional local NLLB-200 backend is licensed
  CC-BY-NC 4.0 (non-commercial); use `--translator-cmd` with a commercially licensed backend for commercial
  deployments.

## Suggested policy for institutions

1. Never sanction anyone on a detector score alone.
2. Audit a detector on your own writers before adopting it, and publish the false-positive rate.
3. Give every flagged writer a route to contest the flag before any consequence.
4. Re-audit at least once per term and after any change in the vendor's model.

## Author

Gabriel Cepaluni, São Paulo State University (UNESP), Brazil · [gcepaluni.github.io](https://gcepaluni.github.io)
