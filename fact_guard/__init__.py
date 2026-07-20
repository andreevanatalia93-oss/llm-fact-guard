"""llm-fact-guard — a deterministic layer that stops an LLM from inventing skills.

    from fact_guard import check, scrub, tailor

`check` / `scrub` are model-free and instant; `tailor` calls Claude and then
verifies its own output with `check`.
"""

from .guard import GuardResult, check, scrub
from .vocab import TECH_VOCAB

__all__ = ["check", "scrub", "GuardResult", "TECH_VOCAB", "tailor"]


def __getattr__(name: str):  # lazy import so `check`/`scrub` need no anthropic dep
    if name == "tailor":
        from .tailor import tailor

        return tailor
    raise AttributeError(name)
