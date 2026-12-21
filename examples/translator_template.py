"""Template for plugging a commercial-licensed or custom translator into Open Detector Audit.

Usage:
    oda run --texts my_essays --routes orig,mt:pt,mt:es --detector mock \
        --translator-cmd "python examples/translator_template.py"

Protocol:
    stdin  -> JSON object: {"src": "en", "tgt": "pt", "sentences": ["...", "..."]}
    stdout -> JSON list of translated strings with the same length as "sentences"

Keep API keys in environment variables (for example, DEEPL_API_KEY or GOOGLE_TRANSLATE_KEY).
Never commit keys to a repository.
"""
from __future__ import annotations

import json
import sys


def translate_sentences(sentences: list[str], src: str, tgt: str) -> list[str]:
    """Replace this stub with your translation API or locally hosted commercial model."""
    # Example placeholder: returns sentences unchanged so you can test the wiring offline.
    return list(sentences)


def main() -> None:
    payload = json.loads(sys.stdin.read())
    translated = translate_sentences(payload["sentences"], payload["src"], payload["tgt"])
    print(json.dumps(translated, ensure_ascii=False))


if __name__ == "__main__":
    main()
