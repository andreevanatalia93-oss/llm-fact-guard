"""The fact-guard: catch skills the tailored text claims but the source never did.

The core idea is deliberately simple and model-independent: an LLM is free to
*rephrase, reorder, and emphasise* — but it may not introduce a concrete,
named technology that the candidate never listed. So we compare the set of
known tech terms in the generated text against the set present in the source
of truth. Anything new is a fabrication.

This runs as a cheap, deterministic check *after* generation. It never calls a
model, so it can't itself hallucinate, and it turns "trust the LLM" into
"verify the LLM".
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from .vocab import TECH_VOCAB


def _terms_in(text: str, vocab: set[str]) -> set[str]:
    """Return the vocabulary terms that appear in `text` (word-boundary, ci)."""
    found: set[str] = set()
    lowered = text.lower()
    for term in vocab:
        # \b doesn't work around "+"/"#"/"." — anchor on non-word-ish edges.
        pattern = r"(?<![a-z0-9])" + re.escape(term) + r"(?![a-z0-9])"
        if re.search(pattern, lowered):
            found.add(term)
    return found


@dataclass
class GuardResult:
    """Outcome of a fact-guard pass."""

    fabricated: set[str] = field(default_factory=set)
    """Tech terms present in the tailored text but absent from the source."""

    source_terms: set[str] = field(default_factory=set)
    tailored_terms: set[str] = field(default_factory=set)

    @property
    def ok(self) -> bool:
        return not self.fabricated

    def summary(self) -> str:
        if self.ok:
            return "PASS — no fabricated skills detected."
        joined = ", ".join(sorted(self.fabricated))
        return f"FAIL — {len(self.fabricated)} fabricated skill(s): {joined}"


def check(source: str, tailored: str, vocab: set[str] | None = None) -> GuardResult:
    """Compare `tailored` against `source` and report fabricated tech terms.

    `source` should be everything genuinely true about the candidate — the
    master resume, or master resume plus a profile. `tailored` is the
    model-generated output under review.
    """
    vocab = vocab or TECH_VOCAB
    source_terms = _terms_in(source, vocab)
    tailored_terms = _terms_in(tailored, vocab)
    return GuardResult(
        fabricated=tailored_terms - source_terms,
        source_terms=source_terms,
        tailored_terms=tailored_terms,
    )


def scrub(source: str, tailored: str, vocab: set[str] | None = None) -> str:
    """Return `tailored` with any sentence that introduces a fabricated skill removed.

    A blunt but safe repair: drop the offending sentence rather than trying to
    surgically edit it (which risks leaving a dangling clause). Pair this with
    `check()` in CI to *block* fabrication, and use `scrub()` at runtime to
    *recover* gracefully.
    """
    result = check(source, tailored, vocab)
    if result.ok:
        return tailored

    vocab = vocab or TECH_VOCAB
    # Split into sentences, keep the delimiters so we can rejoin faithfully.
    parts = re.split(r"(?<=[.!?\n])\s+", tailored)
    kept = [
        sentence
        for sentence in parts
        if not (_terms_in(sentence, vocab) & result.fabricated)
    ]
    return " ".join(kept).strip()
