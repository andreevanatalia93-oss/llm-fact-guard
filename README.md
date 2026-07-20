# llm-fact-guard

**A deterministic layer that stops an LLM from inventing skills when it tailors a resume.**

When you ask a model to rewrite a resume for a specific job, it will happily add
"Kubernetes" or "Rust" because the job asked for them — even if the candidate
has never touched either. That single hallucination is the fastest way to lose
a reader's trust. This library turns *"the prompt told it not to lie"* into
*"we verified it didn't"*.

The check is model-free and deterministic, so it can't hallucinate the way the
generator can — it's the trustworthy half of the loop.

## How it works

1. Take the **source of truth** — the candidate's real master resume.
2. Take the **tailored text** — whatever the LLM produced.
3. Compare the set of concrete, named technologies in each. Anything present in
   the tailored text but absent from the source is a **fabrication**.

Rephrasing, reordering, and emphasis are all allowed — only *newly invented,
named tools* are flagged. Soft claims ("great communicator") are out of scope
because they can't be fact-checked mechanically.

```
source  ──▶ {python, fastapi, postgresql, docker, aws}
tailored ─▶ {python, fastapi, postgresql, docker, aws, kubernetes, rust}
                                                        └── fabricated ──┘
```

## Usage

### Verify text you already have (no API key needed)

```python
from fact_guard import check, scrub

result = check(source_resume, tailored_text)
print(result.summary())          # "FAIL — 2 fabricated skill(s): kubernetes, rust"

clean = scrub(source_resume, tailored_text)   # drops the offending sentences
```

### Generate with Claude *and* verify in one call

```python
from fact_guard import tailor

result = tailor(source_resume, job_ad)   # calls Claude (claude-sonnet-5), then checks
if not result.ok:
    print("Model fabricated:", result.guard.fabricated)
print(result.text)
```

### From the command line

```bash
# offline verification — great as a CI gate
python -m fact_guard check examples/resume.txt tailored.txt

# generate, then verify (needs ANTHROPIC_API_KEY)
python -m fact_guard tailor examples/resume.txt examples/job.txt
```

## Install

```bash
pip install -e .
cp .env.example .env   # add your ANTHROPIC_API_KEY (only for the `tailor` command)
pytest                 # the offline tests need no key
```

## Why it's built this way

- **The guard never calls a model.** A verifier that itself hallucinates is
  worthless. `check()` is pure string logic — same input, same answer, every time.
- **Generation and verification are separate.** You can drop the guard in front
  of *any* generator (Claude, GPT, a template) — it only compares text.
- **`check()` blocks, `scrub()` recovers.** Use `check()` as a hard CI gate;
  use `scrub()` at runtime to degrade gracefully instead of shipping a lie.

MIT licensed. Model generation uses the Anthropic Claude API; extend
`fact_guard/vocab.py` with the vocabulary of your own field.
