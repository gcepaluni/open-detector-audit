"""Routes: the ordinary things real writers do to a text before it reaches a detector.

Every route takes a human-written passage and returns the text a detector would see.
The identity route is the baseline. Translation round trips mimic a writer who drafts in another
language, or who passes their text through a translator to check it.

By default, local machine translation uses Meta's NLLB-200 (CC-BY-NC 4.0, non-commercial use only).
For commercial audits or custom translation backends, pass `--translator-cmd` to plug in any script
or API via `CommandTranslator`.
"""
from __future__ import annotations

import json
import re
import shlex
import subprocess
from dataclasses import dataclass
from typing import Protocol

# NLLB language codes for the intermediate languages most often needed. Extend as required.
NLLB_CODES = {
    "en": "eng_Latn", "pt": "por_Latn", "es": "spa_Latn", "fr": "fra_Latn", "de": "deu_Latn",
    "it": "ita_Latn", "ar": "arb_Arab", "hi": "hin_Deva", "zh": "zho_Hans", "ja": "jpn_Jpan",
    "ko": "kor_Hang", "ru": "rus_Cyrl", "tr": "tur_Latn", "id": "ind_Latn", "vi": "vie_Latn",
    "sw": "swh_Latn", "fa": "pes_Arab", "uk": "ukr_Cyrl", "th": "tha_Thai", "nl": "nld_Latn",
}

_SPLIT = re.compile(r'(?<=[.!?])["”’)]*\s+(?=["“(]?[A-Z0-9À-ÖØ-Þ])')


def sentences(paragraph: str) -> list[str]:
    return [s for s in _SPLIT.split(paragraph.strip()) if s.strip()]


class Route(Protocol):
    name: str

    def apply(self, text: str) -> str: ...


@dataclass
class Identity:
    name: str = "ORIG"

    def apply(self, text: str) -> str:
        return text


class Translator(Protocol):
    def translate(self, sents: list[str], src: str, tgt: str) -> list[str]: ...


class NLLBTranslator:
    """Local NLLB-200 via Hugging Face transformers (CPU is fine for small audits)."""

    def __init__(self, model_id: str = "facebook/nllb-200-distilled-600M", max_length: int = 400):
        try:
            from transformers import AutoModelForSeq2SeqLM, AutoTokenizer
        except ImportError as e:  # pragma: no cover
            raise ImportError("Install the MT extra: pip install open-detector-audit[mt]") from e
        self.tok = AutoTokenizer.from_pretrained(model_id)
        self.model = AutoModelForSeq2SeqLM.from_pretrained(model_id)
        self.max_length = max_length

    def translate(self, sents: list[str], src: str, tgt: str) -> list[str]:
        if src not in NLLB_CODES or tgt not in NLLB_CODES:
            raise ValueError(f"Unknown NLLB language code ({src} -> {tgt}). Known: {sorted(NLLB_CODES)}")
        self.tok.src_lang = NLLB_CODES[src]
        batch = self.tok(sents, return_tensors="pt", padding=True, truncation=True, max_length=self.max_length)
        out = self.model.generate(**batch, forced_bos_token_id=self.tok.convert_tokens_to_ids(NLLB_CODES[tgt]),
                                  num_beams=2, do_sample=False, max_length=self.max_length)
        return self.tok.batch_decode(out, skip_special_tokens=True)


class CommandTranslator:
    """Runs a user-supplied translation command for commercial or custom backends.

    Protocol: receives JSON `{"src": "...", "tgt": "...", "sentences": [...]}` on stdin
    and prints a JSON list of translated strings (same length) on stdout.
    """

    def __init__(self, cmd: str, timeout: int = 180):
        if not cmd:
            raise ValueError("CommandTranslator requires a non-empty command")
        self.argv = shlex.split(cmd, posix=True)
        self.timeout = timeout

    def translate(self, sents: list[str], src: str, tgt: str) -> list[str]:
        payload = json.dumps({"src": src, "tgt": tgt, "sentences": sents}, ensure_ascii=False)
        res = subprocess.run(
            self.argv,
            input=payload,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=self.timeout,
            check=False,
        )
        if res.returncode != 0:
            raise RuntimeError(f"Translator command failed ({res.returncode}): {res.stderr.strip()[:300]}")
        out = json.loads(res.stdout.strip())
        if not isinstance(out, list) or len(out) != len(sents) or not all(isinstance(x, str) for x in out):
            raise ValueError("Translator command must print a JSON list of strings matching input length")
        return out


@dataclass
class RoundTrip:
    """Source language -> intermediate language -> source language, preserving paragraphs."""
    lang: str
    translator: Translator
    source_lang: str = "en"
    name: str = ""

    def __post_init__(self):
        if not self.lang:
            raise ValueError("Language code cannot be empty")
        if isinstance(self.translator, NLLBTranslator) and self.lang not in NLLB_CODES:
            raise ValueError(f"Unknown NLLB language '{self.lang}'. Known: {sorted(NLLB_CODES)}")
        self.name = self.name or f"MT:{self.lang}"

    def _pass(self, text: str, src: str, tgt: str) -> str:
        paras = [p for p in re.split(r"\n\s*\n", text.strip()) if p.strip()]
        out = []
        for p in paras:
            sents = sentences(p)
            out.append(" ".join(self.translator.translate(sents, src, tgt)) if sents else "")
        return "\n\n".join(out)

    def apply(self, text: str) -> str:
        return self._pass(self._pass(text, self.source_lang, self.lang), self.lang, self.source_lang)


def parse_routes(spec: str, translator_factory=None, translator_cmd: str | None = None) -> list:
    """'orig,mt:pt,mt:hi' -> route objects. The translator is loaded only if an MT route is asked for."""
    if translator_factory is None and translator_cmd:
        translator_factory = lambda: CommandTranslator(translator_cmd)
    routes, translator = [], None
    for token in [t.strip().lower() for t in spec.split(",") if t.strip()]:
        if token == "orig":
            routes.append(Identity())
        elif token.startswith("mt:"):
            if translator is None:
                translator = (translator_factory or NLLBTranslator)()
            routes.append(RoundTrip(token.split(":", 1)[1], translator))
        else:
            raise ValueError(f"Unknown route '{token}' (use 'orig' or 'mt:<lang>')")
    return routes
