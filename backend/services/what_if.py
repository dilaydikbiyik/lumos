"""
What-If assistant — tool-use pattern: the AI never invents portfolio math.

Flow:
  1. LLM extracts the hypothetical CHANGE (budget delta, risk delta) as JSON
  2. We call the real portfolio_engine twice (before/after) — actual numbers
  3. LLM only phrases the comparison in plain language, given the real deltas

This guarantees every number the user sees came from portfolio_engine, not
from the model's imagination.
"""
import json
import logging
from pathlib import Path

from backend.exceptions import AIServiceError
from backend.schemas.portfolio import PortfolioRecommendResponse
from backend.services import explanation_check
from backend.services.ai_service import _dispatch, generate_text

logger = logging.getLogger("lumos.what_if")

_EXTRACT_PROMPT = (
    Path(__file__).parent.parent / "prompts" / "what_if_extract_prompt.txt"
).read_text()

_ANSWER_SYSTEM = """You are Lumos's what-if assistant. You are given the user's
question and REAL before/after numbers computed by the portfolio engine.
Explain the change in 2-3 calm, jargon-free sentences using ONLY the numbers
given to you — never invent or round differently than shown. If the risk
score changed, briefly note what that means for volatility. Respond in the
same language as the user's question. Do not append a legal disclaimer — the
interface already displays a persistent educational notice."""


def _extract_change(question: str, lang: str = "tr", tier: str | None = None) -> dict:
    raw = _dispatch(
        [{"role": "user", "content": question}], _EXTRACT_PROMPT, max_tokens=200,
        tier=tier,
        language=lang,
        # Pulling a number and a field name out of one sentence does not need
        # the model that later has to explain the result.
        model_filter=lambda m: any(
            name in m.lower()
            for name in ("flash", "gemma", "8b-instant", "gpt-oss")
        ),
    )
    from backend.services.json_extract import extract_json_object

    parsed = extract_json_object(raw)
    if parsed is None:
        raise AIServiceError("What-if extraction returned non-JSON output")
    return parsed


def _diff_summary(before: PortfolioRecommendResponse, after: PortfolioRecommendResponse) -> dict:
    before_map = {a.ticker: a.weight for a in before.allocations}
    after_map = {a.ticker: a.weight for a in after.allocations}
    tickers = set(before_map) | set(after_map)
    changes = []
    for t in tickers:
        b, a = before_map.get(t, 0), after_map.get(t, 0)
        if abs(a - b) > 0.005:
            changes.append({"ticker": t, "before_pct": round(b * 100, 1), "after_pct": round(a * 100, 1)})
    return {
        "before_budget": before.budget,
        "after_budget": after.budget,
        "before_risk_score": before.risk_score,
        "after_risk_score": after.risk_score,
        "allocation_changes": sorted(changes, key=lambda c: abs(c["after_pct"] - c["before_pct"]), reverse=True),
    }


def answer_what_if(question: str, current_risk_score: float, current_budget: float,
                   market: str = "TR", lang: str = "tr", path: str | None = None,
                   monthly_outgoings: float | None = None,
                   committed_property: float = 0.0,
                   tier: str | None = None) -> dict:
    """
    Returns {"understood": bool, "answer": str|None, "diff": dict|None}.
    When not understood, the caller should fall back to normal chat.
    """
    change = _extract_change(question, lang, tier=tier)
    if not change.get("understood"):
        return {"understood": False, "answer": None, "diff": None}

    def _num(key: str) -> float:
        raw = change.get(key)
        if raw is None or isinstance(raw, bool):
            return 0.0
        try:
            import math
            val = float(raw)
            return val if math.isfinite(val) else 0.0
        except (TypeError, ValueError):
            return 0.0

    new_budget = max(current_budget + _num("budget_delta"), 1)
    new_risk = min(max(current_risk_score + _num("risk_score_delta"), 1), 10)

    # On the reader's OWN market. Both calls omitted it, so every what-if
    # answer compared two TURKISH portfolios — a German user asking what
    # changes if they add money was shown BIST instruments and told the
    # numbers came from the portfolio engine, which they did, for the wrong
    # country.
    # The budget is the reader's TOTAL, and both sides go through the same
    # path rules as the recommendation. With the market part passed in and
    # rebuilt directly, "add 50,000" put the whole sum into the market
    # portfolio — no share to the reserve or the property part the plan sets
    # aside from every other sum.
    from backend.services.path_portfolio import build_for_path

    before, _ = build_for_path(path, current_risk_score, current_budget, market, lang,
                               monthly_outgoings=monthly_outgoings,
                               committed_property=committed_property)
    after, _ = build_for_path(path, new_risk, new_budget, market, lang,
                              monthly_outgoings=monthly_outgoings,
                              committed_property=committed_property)
    diff = _diff_summary(before, after)
    diff["before_budget"], diff["after_budget"] = current_budget, new_budget

    context = (
        f"Question: {question}\n\n"
        f"REAL before/after numbers (computed by the portfolio engine):\n"
        f"{json.dumps(diff, ensure_ascii=False, indent=2)}"
    )
    answer = generate_text(context, system=_ANSWER_SYSTEM, language=lang, tier=tier)
    # _ANSWER_SYSTEM tells the model to use only the numbers it was given.
    # That is an instruction, not a guarantee — and this is the riskiest
    # prose in the app, because the answer is a claim about what CHANGES
    # while the reader is in the middle of making the decision. The diff
    # travels in its own field, so dropping the sentence still leaves the
    # real before/after numbers on the card.
    answer = explanation_check.whatif_verified_or_dropped(answer, diff)

    logger.info(
        "what_if_answered budget_delta=%s risk_delta=%s",
        change.get("budget_delta"), change.get("risk_score_delta"),
    )
    return {"understood": True, "answer": answer, "diff": diff}
