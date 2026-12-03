"""
Does the prose agree with the numbers?

The portfolio is a deterministic formula and the figures on screen are its
output. The sentence beside them is written by a model, from a prompt that
is handed those same figures — so the model has every number it needs and
no reason to invent one. "No reason to" is not a guarantee, and nothing
checked it: every test touching `plain_explanation` either passes an empty
string or asserts that a mocked value came back unchanged.

That is the app's one real consistency risk. Not the allocation — the same
input produces the same allocation every time — but the possibility of
prose that says "weighted toward gold" beside a chart that is weighted
toward equities. A reader cannot tell which half to believe, and the half
they are most likely to believe is the sentence, because it is in their
language.

A test alone cannot close this, because the thing being checked is
non-deterministic: the model writes something new whenever the cache
misses. So the rule lives in production and the tests pin the rule.

CONSERVATIVE BY DESIGN. Dropping a correct explanation has a real cost —
the reader loses the one part of the page written for them — so this
flags only what is definitely wrong, and deliberately lets through
anything it cannot judge. Each check below says what it refuses to guess
about.
"""
import logging
import re
from collections import defaultdict
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from backend.schemas.portfolio import PortfolioRecommendResponse

logger = logging.getLogger("lumos.explanation_check")

# Prose rounds. "30.3%" is reasonably written as "30%", and a model saying
# "about a third" is not making a claim this can check at all.
TOLERANCE_PP = 1.0

# A ticker-shaped token: two to six capitals, optionally dotted for a
# non-US listing (XU100.IS, 4GLD.DE). Matched on word boundaries so it does
# not fire inside an ordinary capitalised word.
_TICKER_RE = re.compile(r"\b[A-Z]{2,6}(?:\.[A-Z]{2})?\b")

# Percentages, in BOTH orders and both decimal conventions: "30.3%",
# "30,3 %", and Turkish "%30,3" — which puts the sign FIRST.
#
# The prefix form is not a nicety. Turkish is this app's primary language
# and writes every percentage that way, so a pattern matching only the
# suffix form detects nothing at all in Turkish prose. Worse, it fails
# SILENTLY: the check returns "consistent" because it found no figures to
# compare, and the test asserting that real figures pass goes green for the
# wrong reason. That is exactly how a vacuous test looks from the outside.
_PERCENT_RE = re.compile(r"%\s*(\d{1,3}(?:[.,]\d{1,2})?)(?!\d)|(?<!\d)(\d{1,3}(?:[.,]\d{1,2})?)\s*%")

# "6/10", the risk score as the prompt states it.
_SCORE_RE = re.compile(r"\b(\d{1,2}(?:[.,]\d)?)\s*/\s*10\b")

# Capitalised words that are not tickers. Without this the check would flag
# ordinary prose: a German sentence capitalises every noun, and an English
# one starts with a capital. Only words that look like tickers AND are not
# ordinary vocabulary reach the assertion.
_NOT_TICKERS = {
    # Sentence-initial and common capitalised prose across the three languages.
    "ETF", "ETFS", "REIT", "REITS", "GYO", "GYOS", "BIST", "TRY", "USD", "EUR", "TL",
    "AB", "EU", "US", "USA", "UK", "SPK", "SEC", "BAFIN", "UCITS", "ETC",
    "DAX", "MSCI", "VAT", "KDV", "AI", "APP", "PWA",
    # Institutions, indices and country names in caps. "ABD" is the ordinary
    # Turkish word for the US: a correct explanation saying "%35'i ABD'nin en
    # büyük şirketlerine" was deleted as naming a ticker; so were FED, EZB
    # and TCMB in the sentences the explanation is supposed to contain.
    "ABD", "FED", "EZB", "ECB", "TCMB", "KKM", "NASDAQ", "NYSE", "IMF", "OECD",
    "EFT", "TUFE", "TÜFE", "ÜFE", "HVPI", "CPI", "BIP", "GDP", "GSYH", "S&P",
    "EURO", "DOLAR", "DOLLAR", "FX", "OK",
    # German nouns in caps that fit the ticker shape.
    "DEIN", "DEINE", "DAS", "DER", "DIE", "UND", "IST", "EIN", "EINE",
    # Turkish and English short words that fit it.
    "BU", "VE", "BIR", "ILE", "THE", "AND", "YOU", "FOR", "ARE",
}


# Instruments a model is likely to reach for that no pack lists. With the
# packs' own symbols these are what "a ticker from nowhere" looks like.
_WELL_KNOWN_TICKERS = frozenset({
    "TSLA", "AAPL", "NVDA", "AMZN", "MSFT", "GOOG", "GOOGL", "NFLX", "GME", "AMC",
    "VOO", "VTI", "IVV", "QQQM", "TQQQ", "SQQQ", "ARKK", "SCHD", "VEA", "VWO",
    "BTC", "DOGE", "XRP", "USDT",
})


def _known_instruments() -> frozenset:
    """
    Every symbol this app knows, in any market — with and without its
    exchange suffix — plus the well-known ones above.

    The rule used to be the other way round: any capitalised token was a
    ticker unless it was on an allowlist of ordinary words. That list could
    never be complete, and a correct paragraph was deleted for "NOT", "ASLA",
    "NICHT", "TER", "FOMO", "ABD" or "EZB". A token is now an instrument only
    if it IS one, or looks like nothing else (an exchange suffix). A symbol
    nobody has heard of slips through; a real one from outside the portfolio,
    which is the case that can move a reader's money, does not.
    """
    from backend.markets import MARKET_PACKS
    from backend.services.hybrid_basket import get_reit_assets

    symbols = set(_WELL_KNOWN_TICKERS)
    for pack in MARKET_PACKS.values():
        # FUNDS only. The explorer's companies are what the index funds
        # hold: "der DAX-Fonds hält SAP, BMW und Siemens" describes the
        # portfolio, and with every company symbol (and its bare prefix —
        # SIE, AIR, DIS, KO) counted as foreign, such a sentence, or a German
        # "SIE entscheiden", deleted the paragraph.
        groups = [pack.asset_universe, pack.reit_assets,
                  [pack.cash_asset or {}, pack.bond_asset or {}],
                  [x for alts in pack.role_alternatives.values() for x in alts],
                  pack.asset_classes]
        for group in groups:
            for item in group:
                if item.get("ticker"):
                    symbols.add(item["ticker"].upper())
    symbols |= {a["ticker"].upper() for a in get_reit_assets()}
    symbols |= {"BIL", "BND"}
    return frozenset(symbols | {s.split(".")[0] for s in symbols})


_KNOWN_INSTRUMENTS = _known_instruments()
# Funds stay foreign even beside an index word: "VOO tracks the same index"
# could still be an invitation to switch fund.
_FUND_TICKERS = frozenset({"VOO", "VTI", "IVV", "QQQM", "TQQQ", "SQQQ", "ARKK", "SCHD",
                           "VEA", "VWO", "BTC", "DOGE", "XRP", "USDT"})


# Index and fund words. A sentence containing one is describing what a fund
# holds or tracks — "the S&P 500 fund holds Apple (AAPL) and Microsoft
# (MSFT)" — and the companies it names are context, not a recommendation.
# A sentence without one that names a company ("buy NVDA instead") is still
# caught.
_INDEX_WORDS = re.compile(
    r"S&P|MSCI|DAX|BIST|NASDAQ|Nasdaq|World|Welt|Dünya|endeks|index|Index|Fonds?|fund|fon|ETF",
)
# ...and only when the sentence DESCRIBES holdings without telling the reader
# to act. The index-word rule alone let "sell the S&P 500 fund and buy MSFT"
# and "bu fon yerine TSLA al" through: the vocabulary of switching funds is
# the vocabulary of funds.
_HOLDING_VERBS = re.compile(
    r"\b(holds?|owns?|contains?|includes?|tracks?|hält|enthält|umfasst|beinhaltet|"
    r"tutar|içerir|barındırır|kapsar|gibi)\b", re.IGNORECASE)
_ACTION_WORDS = re.compile(
    r"\b(buy|sell|switch|instead|rather|better|skip|kauf\w*|verkauf\w*|lieber|statt|"
    r"stattdessen|besser|al|sat|yerine|tercih\w*|daha iyi)\b", re.IGNORECASE)


def _sentences(text: str) -> list[str]:
    return [s for s in re.split(r"(?<=[.!?])\s+", text) if s]


def _is_foreign_instrument(token: str, allowed: set) -> bool:
    """A token that names an instrument the text was not given."""
    if token in allowed or token.split(".")[0] in {a.split(".")[0] for a in allowed}:
        return False
    return "." in token or token in _KNOWN_INSTRUMENTS


def _allowed_percentages(portfolio: "PortfolioRecommendResponse") -> set[float]:
    """
    Every percentage the prose may legitimately state.

    Individual weights, because the prompt lists them. Category totals,
    because aggregating is the natural way to describe a mix in words
    ("about 30% in equities"). And 100, because "the whole portfolio" is a
    sentence somebody writes.

    NOT subset sums of arbitrary holdings: allowing those would permit
    almost any number in a five-asset portfolio and the check would stop
    meaning anything.
    """
    allowed = {100.0}
    by_category: dict[str, float] = defaultdict(float)
    for a in portfolio.allocations:
        pct = a.weight * 100
        allowed.add(round(pct, 1))
        by_category[a.category] += pct
    for total in by_category.values():
        allowed.add(round(total, 1))
    return allowed


def contradictions(
    text: str,
    portfolio: "PortfolioRecommendResponse",
    *,
    check_percentages: bool = True,
    extra_tickers: frozenset[str] = frozenset(),
) -> list[str]:
    """
    Where the prose disagrees with the figures. Empty means it is consistent
    as far as this can tell — which is not the same as "it is good prose".

    `check_percentages=False` is for prose whose PROMPT supplies figures that
    are deliberately not portfolio weights; see reit_verified_or_dropped.
    `extra_tickers` widens the set of instruments the text may legitimately
    name beyond the ones actually allocated.
    """
    if not text:
        return []

    problems: list[str] = []
    real_tickers = {a.ticker.upper() for a in portfolio.allocations} | {
        t.upper() for t in extra_tickers
    }

    # 1. A ticker that is not in this portfolio. Unambiguous: the prompt was
    #    given these holdings and no others, so naming a different one is
    #    the model supplying an instrument from nowhere — which is also the
    #    single worst thing this app could print, because a reader may act
    #    on a symbol.
    described = {tok for sentence in _sentences(text)
                 if _INDEX_WORDS.search(sentence) and _HOLDING_VERBS.search(sentence)
                 and not _ACTION_WORDS.search(sentence)
                 for tok in _TICKER_RE.findall(sentence)
                 if "." not in tok and tok not in _FUND_TICKERS}
    for token in set(_TICKER_RE.findall(text)):
        if token in _NOT_TICKERS or token in described \
                or not _is_foreign_instrument(token, real_tickers):
            continue
        # A token that is also a holding's NAME word is prose, not a symbol.
        if any(token.lower() in a.name.lower() for a in portfolio.allocations):
            continue
        problems.append(f"names {token!r}, which is not in this portfolio")

    # 2. A percentage matching no weight, no category total, and not 100.
    allowed = _allowed_percentages(portfolio)
    for prefix, suffix in (set(_PERCENT_RE.findall(text)) if check_percentages else set()):
        value = float((prefix or suffix).replace(",", "."))
        if any(abs(value - ok) <= TOLERANCE_PP for ok in allowed):
            continue
        problems.append(
            f"states {value}%, which is no holding's weight and no category total"
        )

    # 3. A risk score that is not the reader's. Stated as x/10, which is how
    #    the prompt gives it, so a different value is the model altering a
    #    fact about the person it is writing to.
    for raw in set(_SCORE_RE.findall(text)):
        value = float(raw.replace(",", "."))
        if abs(value - portfolio.risk_score) > 0.05:
            problems.append(
                f"states a risk score of {value}/10; the reader's is "
                f"{portfolio.risk_score}/10"
            )

    return problems


def verified_or_dropped(text: str, portfolio: "PortfolioRecommendResponse",
                        **checks) -> str:
    """
    The explanation, or an empty string when it contradicts the figures.

    DROPPED rather than corrected. Editing a model's sentence to match the
    numbers would produce prose nobody wrote and nobody checked, and the
    page is complete without it: the allocation, the chart and the formula
    are all still there. A missing paragraph is a smaller failure than a
    confident wrong one.
    """
    problems = contradictions(text, portfolio, **checks)
    if not problems:
        return text
    # WARNING, not debug: this firing means the model contradicted its own
    # prompt, and if it starts firing often that is worth knowing about
    # rather than discovering in a screenshot.
    logger.warning("explanation dropped — contradicts the portfolio: %s", problems)
    return ""


# The REIT ETFs this app's engine can select. The REIT explanation names its
# subject, which may be a fund the engine considered but did not allocate —
# the prompt itself says "VNQ and/or SCHH" without knowing which was chosen.
def _reit_universe() -> frozenset:
    """Every property fund any market pack can select — derived from the
    packs, not a list of two US funds."""
    from backend.markets import MARKET_PACKS
    from backend.services.hybrid_basket import get_reit_assets

    tickers = {a["ticker"].upper() for p in MARKET_PACKS.values() for a in p.reit_assets}
    tickers |= {a["ticker"].upper() for a in get_reit_assets()}
    return frozenset(tickers)


_REIT_UNIVERSE = _reit_universe()


def reit_verified_or_dropped(text: str, portfolio: "PortfolioRecommendResponse") -> str:
    """
    The REIT explanation, checked with the rules that actually apply to it.

    THE PERCENTAGE RULE IS OFF HERE, and leaving it on was a real bug that
    shipped: it silently deleted essentially every REIT explanation the app
    produced. The reason is that reit_explain_prompt.txt INSTRUCTS the model
    to state figures that are deliberately not portfolio weights —

        "required by law to distribute at least 90% of taxable income"
        "VNQ has delivered ~8-10% annualized returns over 20 years"

    — so 90, 8 and 10 all matched no holding's weight and no category total,
    and the guard dropped the paragraph every time. Three independent
    reasons, each one guaranteed by the prompt.

    What remains checkable is what the prompt actually hands the model about
    THIS reader: the risk score. And instrument names, against the engine's
    REIT universe rather than only the allocation, because the prompt names
    its subject without knowing which fund was selected.

    The lesson, recorded where it happened: a consistency rule is only valid
    for text whose prompt promises the same things. Reusing one across two
    different prompts is how a guard starts deleting correct work.
    """
    return verified_or_dropped(
        text, portfolio, check_percentages=False, extra_tickers=_REIT_UNIVERSE,
    )


# ── the what-if answer ──────────────────────────────────────────────────────

def whatif_contradictions(text: str, diff: dict) -> list[str]:
    """
    Where a what-if answer disagrees with the diff it was handed.

    A DIFFERENT allowed set from the portfolio rule, and reusing that one
    here would be wrong in both directions: a what-if answer legitimately
    states BEFORE weights that are not in the current portfolio, and the
    tickers in play are the union of two portfolios rather than one.

    `_ANSWER_SYSTEM` tells the model to use "ONLY the numbers given to you —
    never invent or round differently than shown". That is an instruction,
    not a guarantee, and this is the riskiest of the app's AI fields: the
    answer is a claim about what CHANGES, so "adding this raises your stock
    share to 45%" when the real figure is 38% is a wrong number about a
    decision the reader is in the middle of making.
    """
    if not text:
        return []

    problems: list[str] = []
    changes = diff.get("allocation_changes") or []

    # Both sides of every change, because the answer describes a transition.
    allowed = {100.0}
    for c in changes:
        for key in ("before_pct", "after_pct"):
            if c.get(key) is not None:
                allowed.add(round(float(c[key]), 1))

    tickers = {str(c.get("ticker", "")).upper() for c in changes if c.get("ticker")}

    for token in set(_TICKER_RE.findall(text)):
        if token in _NOT_TICKERS or not _is_foreign_instrument(token, tickers):
            continue
        problems.append(f"names {token!r}, which is not in this change")

    for prefix, suffix in set(_PERCENT_RE.findall(text)):
        value = float((prefix or suffix).replace(",", "."))
        if any(abs(value - ok) <= TOLERANCE_PP for ok in allowed):
            continue
        problems.append(f"states {value}%, which is neither a before nor an after weight")

    # The risk score, on either side of the change.
    scores = {
        round(float(diff[k]), 2)
        for k in ("before_risk_score", "after_risk_score")
        if diff.get(k) is not None
    }
    for raw in set(_SCORE_RE.findall(text)):
        value = float(raw.replace(",", "."))
        if scores and not any(abs(value - s) <= 0.05 for s in scores):
            problems.append(
                f"states a risk score of {value}/10; the change is between "
                f"{sorted(scores)}"
            )

    return problems


def whatif_verified_or_dropped(text: str, diff: dict) -> str:
    """
    The what-if answer, or empty when it contradicts its own diff.

    Dropping is safe here for the same reason as elsewhere: the endpoint
    returns `diff` alongside `answer`, so the real before/after numbers
    still reach the client and the card can render them without the prose.
    """
    problems = whatif_contradictions(text, diff)
    if not problems:
        return text
    logger.warning("what-if answer dropped — contradicts the diff: %s", problems)
    return ""
