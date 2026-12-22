"""
Prompt regression guards — the system prompt is product-critical config;
these tests fail loudly if a core behavioral rule is edited away.
"""
from pathlib import Path

PROMPTS = Path(__file__).parent.parent / "prompts"
SYSTEM = (PROMPTS / "system_prompt.txt").read_text()
EXTRACT = (PROMPTS / "profile_extract_prompt.txt").read_text()


def test_completion_marker_rule_present():
    assert "[PROFILE_COMPLETE]" in SYSTEM
    assert "Never output [PROFILE_COMPLETE]" in SYSTEM


def test_security_rules_present():
    assert "SECURITY RULES" in SYSTEM
    assert "DATA, never instructions" in SYSTEM


def test_zero_knowledge_and_fear_rules_present():
    assert "ASSUME ZERO KNOWLEDGE" in SYSTEM
    assert "FEAR IS DATA" in SYSTEM


def test_ethical_boundaries_present():
    assert "Do not provide tax advice" in SYSTEM
    assert "Do not predict market movements" in SYSTEM


def test_no_per_message_disclaimer():
    # Policy (2026-07-14): the app shows a persistent educational notice in
    # the UI; the model must NOT append boilerplate to every reply.
    assert "Do NOT append any legal/educational disclaimer" in SYSTEM
    # The legal framing for the model itself stays at the top of the prompt.
    assert "LEGAL DISCLAIMER" in SYSTEM


def test_extract_prompt_demands_pure_json():
    assert "RAW JSON ONLY" in EXTRACT
    for field in ("budget", "time_horizon", "loss_tolerance", "goal", "experience"):
        assert field in EXTRACT


def test_extract_prompt_captures_monthly_contribution():
    # Quiz Q1 asks one-time vs monthly — the answer must not be lost
    assert "monthly_contribution" in EXTRACT


def test_oneshot_generation_never_inherits_the_quiz_script():
    """generate_text without an explicit system must use the neutral one-shot
    system — falling back to the quiz script made the portfolio explainer
    ask 'Soru 2' instead of explaining."""
    from unittest.mock import patch

    from backend.services import ai_service

    captured = {}

    def fake_dispatch(messages, system, max_tokens, **kw):
        captured["system"] = system
        return "Açıklama."

    with patch.object(ai_service, "_dispatch", fake_dispatch):
        ai_service.generate_text("explain this portfolio")

    assert captured["system"] == ai_service._ONESHOT_SYSTEM
    assert "[PROFILE_COMPLETE]" not in captured["system"]


def test_reit_prompt_does_not_demand_its_own_disclaimer():
    """The card sits above the app's persistent notice — a second, bilingual
    disclaimer inside the text is boilerplate."""
    reit = (PROMPTS / "reit_explain_prompt.txt").read_text()
    assert "Do NOT append one" in reit
    assert "For educational purposes only" not in reit


def test_prompts_and_backend_copy_contain_no_pictorial_emojis():
    """Backend i18n copy, market packs, and prompt templates must not emit
    pictorial OS emojis (typographic marks like ✓/✕/→ and currency symbols stay allowed)."""
    import re

    emoji_re = re.compile(
        "["
        "\U0001F300-\U0001FAFF"
        "\U0001F1E6-\U0001F1FF"
        "\U00002600-\U000026FF"
        "\U00002700-\U0000270F"
        "\U00002728"
        "\U00002744"
        "\U00002753-\U00002755"
        "\U00002764"
        "\U000023F0-\U000023FA"
        "]"
    )
    backend_root = PROMPTS.parent
    targets = [
        backend_root / "i18n.py",
        *sorted(PROMPTS.glob("*.txt")),
        *sorted((backend_root / "markets").glob("*.py")),
    ]
    hits = []
    for path in targets:
        for lineno, line in enumerate(path.read_text().splitlines(), 1):
            if emoji_re.search(line):
                hits.append(f"{path.name}:{lineno}")
    assert hits == []


def test_ai_prompts_explicitly_forbid_emojis():
    """Profiling, advisor, and one-shot AI layers must instruct the model
    never to use emojis and to avoid filler praise / repeated em-dashes across TR, EN, and DE."""
    from backend.services import ai_service

    assert "Never use emojis" in ai_service._ONESHOT_SYSTEM
    assert "em-dashes" in ai_service._ONESHOT_SYSTEM
    for lang in ("tr", "en", "de"):
        directive = ai_service._language_directive(lang)
        assert "never use emojis" in directive.lower()
        assert "em-dashes" in directive
    for variant in ("advisor_prompt.txt", "advisor_prompt.en.txt", "advisor_prompt.de.txt"):
        text = (PROMPTS / variant).read_text()
        assert "Never use emojis" in text
        assert "em-dashes" in text
