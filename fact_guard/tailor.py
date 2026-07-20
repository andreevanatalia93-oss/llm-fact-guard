"""Tailor a resume to a job ad with Claude, then verify the output.

The prompt already instructs the model to stay truthful — but instructions are
not guarantees. `tailor()` wraps the generation call with a deterministic
`guard.check()` pass so a fabrication is *caught*, not just discouraged.
"""

from __future__ import annotations

import os
from dataclasses import dataclass

import anthropic

from . import guard

MODEL = "claude-sonnet-5"  # the model actually used in production for this task

SYSTEM_PROMPT = """\
You rewrite a candidate's resume so it speaks directly to one job ad, WITHOUT \
inventing anything.

Hard rules:
- Only use skills, tools, and experience that appear in the SOURCE resume.
- You may reorder, rephrase, and emphasise what is already true.
- You may foreground a transferable skill (source says Docker, job wants \
Kubernetes -> lead with Docker), but you must NEVER name a tool the source \
does not contain.
- Never add a technology, framework, certification, or metric that is not in \
the source. Fabrication is the single worst failure here.

Return only the rewritten resume text.\
"""


@dataclass
class TailorResult:
    text: str
    guard: guard.GuardResult

    @property
    def ok(self) -> bool:
        return self.guard.ok


def tailor(source_resume: str, job_ad: str, *, client: anthropic.Anthropic | None = None) -> TailorResult:
    """Generate a job-tailored resume and verify it against the source.

    Requires ANTHROPIC_API_KEY in the environment (see .env.example).
    """
    client = client or anthropic.Anthropic()

    user = (
        f"SOURCE RESUME (the only true facts about the candidate):\n{source_resume}\n\n"
        f"JOB AD to tailor toward:\n{job_ad}"
    )

    message = client.messages.create(
        model=MODEL,
        max_tokens=4096,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user}],
    )
    tailored = "".join(block.text for block in message.content if block.type == "text")

    return TailorResult(text=tailored, guard=guard.check(source_resume, tailored))
