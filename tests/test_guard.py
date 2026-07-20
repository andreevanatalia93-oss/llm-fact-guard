from fact_guard import check, scrub

SOURCE = """\
Backend engineer. 4 years with Python and FastAPI. Built REST APIs on
PostgreSQL, deployed with Docker. Comfortable on Linux, Git, and AWS.
"""


def test_clean_rephrase_passes():
    tailored = (
        "Python backend engineer with 4 years building FastAPI REST services on "
        "PostgreSQL, shipped via Docker on AWS."
    )
    result = check(SOURCE, tailored)
    assert result.ok
    assert result.fabricated == set()


def test_fabricated_skill_is_caught():
    tailored = SOURCE + "\nAlso led a Kubernetes migration and wrote Rust services."
    result = check(SOURCE, tailored)
    assert not result.ok
    assert "kubernetes" in result.fabricated
    assert "rust" in result.fabricated


def test_word_boundary_avoids_false_positive():
    # "go" must not match inside "goal"; "c" must not match inside "clean".
    tailored = "A goal-oriented engineer who writes clean Python."
    result = check(SOURCE, tailored)
    assert "go" not in result.fabricated
    assert "c" not in result.fabricated


def test_scrub_removes_only_the_offending_sentence():
    tailored = (
        "Python and FastAPI specialist on PostgreSQL. "
        "Led a Kubernetes migration last year. "
        "Ships everything with Docker."
    )
    cleaned = scrub(SOURCE, tailored)
    assert "Kubernetes" not in cleaned
    assert "FastAPI" in cleaned
    assert "Docker" in cleaned
