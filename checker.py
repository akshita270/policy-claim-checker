"""A small, deterministic checker for policy-grounded answer claims.

This is a lexical baseline, not a semantic entailment model. It intentionally
returns "uncertain" when overlap is middling instead of guessing.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable

_WORD_RE = re.compile(r"[a-z0-9]+(?:['’-][a-z0-9]+)?", re.IGNORECASE)
_SENTENCE_RE = re.compile(r"(?<=[.!?])\s+|\n+")
_STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "been", "being", "by",
    "can", "could", "did", "do", "does", "for", "from", "had", "has",
    "have", "he", "her", "his", "i", "if", "in", "into", "is", "it",
    "its", "may", "might", "must", "of", "on", "or", "our", "shall",
    "she", "should", "that", "the", "their", "them", "there", "these",
    "they", "this", "those", "to", "was", "we", "were", "will", "with",
    "would", "you", "your",
}


@dataclass
class ClaimVerdict:
    claim: str
    verdict: str
    score: float
    evidence: str | None
    explanation: str


def _tokens(text: str) -> list[str]:
    return [t.lower().replace("’", "'") for t in _WORD_RE.findall(text)
            if t.lower() not in _STOP_WORDS]


def split_claims(answer: str) -> list[str]:
    """Split an answer into sentence-like claims, keeping non-empty pieces."""
    return [part.strip(" \t-*•") for part in _SENTENCE_RE.split(answer.strip())
            if part.strip(" \t-*•")]


def _similarity(claim: str, source_sentence: str) -> float:
    """Weighted token coverage: how much of the claim appears in the source."""
    claim_tokens = _tokens(claim)
    source_tokens = set(_tokens(source_sentence))
    if not claim_tokens:
        return 0.0
    # Repeated words should not inflate the score.
    unique_claim_tokens = set(claim_tokens)
    return len(unique_claim_tokens & source_tokens) / len(unique_claim_tokens)


def check_answer(reference_text: str, answer: str) -> list[ClaimVerdict]:
    """Return a verdict for each answer claim using the best matching source sentence.

    Thresholds are deliberately conservative and easy to inspect:
      >= 0.72: supported; 0.42-0.71: uncertain; < 0.42: unsupported.
    """
    source_sentences = split_claims(reference_text)
    claims = split_claims(answer)
    results: list[ClaimVerdict] = []

    for claim in claims:
        scored = [( _similarity(claim, sentence), sentence)
                  for sentence in source_sentences]
        score, evidence = max(scored, default=(0.0, None), key=lambda item: item[0])
        if score >= 0.72:
            verdict = "supported"
            explanation = "Most key words in this claim appear in one reference sentence."
        elif score >= 0.42:
            verdict = "uncertain"
            explanation = "Some key words match, but the reference does not clearly support the full claim."
        else:
            verdict = "unsupported"
            explanation = "Too few key words match the reference to support this claim."
        results.append(ClaimVerdict(
            claim=claim,
            verdict=verdict,
            score=round(score, 3),
            evidence=evidence if score > 0 else None,
            explanation=explanation,
        ))
    return results


def _read_input(value: str | None, file_path: str | None, label: str) -> str:
    if value is not None:
        return value
    if file_path:
        return Path(file_path).read_text(encoding="utf-8")
    raise ValueError(f"Provide {label} as text or with its --{label}-file option")


def main(argv: Iterable[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check AI answer claims against a reference policy.")
    parser.add_argument("--reference", help="Reference policy text")
    parser.add_argument("--reference-file", help="Path to a UTF-8 reference policy file")
    parser.add_argument("--answer", help="AI answer text")
    parser.add_argument("--answer-file", help="Path to a UTF-8 answer file")
    parser.add_argument("--pretty", action="store_true", help="Pretty-print JSON output")
    args = parser.parse_args(argv)

    try:
        reference = _read_input(args.reference, args.reference_file, "reference")
        answer = _read_input(args.answer, args.answer_file, "answer")
    except (ValueError, OSError) as exc:
        parser.error(str(exc))

    payload = [asdict(item) for item in check_answer(reference, answer)]
    print(json.dumps(payload, indent=2 if args.pretty else None, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
