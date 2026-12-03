from datetime import date, datetime
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator
from backend.schemas.limits import MAX_AMOUNT

AssetType = Literal[
    "stock", "fund", "etf", "real_estate", "land",
    "vehicle", "gold", "crypto", "cash", "other",
]

# Assets that cannot be priced from an exchange — user provides valuations
OFF_EXCHANGE_TYPES = {"real_estate", "land", "vehicle", "cash", "other"}

# Exchange types that are just as often held off an exchange — physical gold,
# a bank gold account, coins in a self-custody wallet. They accept a value the
# reader states in place of a ticker. Stocks, funds and ETFs do not: there is
# no drawer version of an index fund.
VALUE_INSTEAD_OF_TICKER = {"gold", "crypto"}


# Optional 1-tap emotion tag at purchase time — feeds the monthly behavior report
EmotionTag = Literal["plan", "fomo", "tuyo", "panik"]


def _not_in_the_future(value):
    """A purchase cannot be dated after today. One day of slack covers a
    reader whose local date is already tomorrow in UTC terms; anything later
    was accepted, then left out of every chart point but counted in totals."""
    from datetime import timedelta, timezone

    today_utc = datetime.now(timezone.utc).date()
    if value is not None and value > today_utc + timedelta(days=1):
        raise ValueError("purchase_date is in the future")
    return value


def _strip_name(value: str) -> str:
    cleaned = value.strip()
    if not cleaned:
        raise ValueError("name must not be blank")
    return cleaned


class HoldingCreate(BaseModel):
    asset_type: AssetType
    name: str = Field(..., min_length=1, max_length=120)
    ticker: Optional[str] = Field(None, max_length=20)
    purchase_date: Optional[date] = None
    _purchase_date_ok = field_validator("purchase_date")(_not_in_the_future)
    purchase_amount: float = Field(..., gt=0, le=MAX_AMOUNT)
    # ISO 4217 of purchase_amount. Omitted = the user's market currency. It is
    # recorded rather than assumed because the app previously took every stored
    # amount for lira and compared it to dollar-quoted prices.
    currency: Optional[str] = Field(None, min_length=3, max_length=3)
    quantity: Optional[float] = Field(None, gt=0, le=MAX_AMOUNT)
    manual_current_value: Optional[float] = Field(None, gt=0, le=MAX_AMOUNT)
    note: Optional[str] = Field(None, max_length=1000)
    emotion_tag: Optional[EmotionTag] = None

    @field_validator("name")
    @classmethod
    def _clean_name(cls, v: str) -> str:
        return _strip_name(v)

    @field_validator("currency")
    @classmethod
    def _clean_currency(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        code = v.strip().upper()
        if len(code) != 3 or not code.isalpha():
            raise ValueError("currency must be a 3-letter ISO code")
        return code


class HoldingUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=120)
    purchase_date: Optional[date] = None
    _purchase_date_ok = field_validator("purchase_date")(_not_in_the_future)
    purchase_amount: Optional[float] = Field(None, gt=0, le=MAX_AMOUNT)
    quantity: Optional[float] = Field(None, gt=0, le=MAX_AMOUNT)
    manual_current_value: Optional[float] = Field(None, gt=0, le=MAX_AMOUNT)
    note: Optional[str] = Field(None, max_length=1000)

    @field_validator("name")
    @classmethod
    def _clean_update_name(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            raise ValueError("name cannot be null")
        return _strip_name(v)

    @field_validator("purchase_amount")
    @classmethod
    def _reject_null_amount(cls, v: Optional[float]) -> Optional[float]:
        if v is None:
            raise ValueError("purchase_amount cannot be null")
        return v


class HoldingRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    asset_type: AssetType
    name: str
    ticker: Optional[str]
    purchase_date: Optional[date]
    purchase_amount: float
    quantity: Optional[float]
    manual_current_value: Optional[float]
    note: Optional[str]
    emotion_tag: Optional[EmotionTag]
    created_at: datetime
    # The currency the purchase amount was entered in. Shown with it, so a
    # holding recorded before a market switch keeps its own currency label;
    # current_value below is always in the reader's current currency.
    currency: Optional[str] = None

    # Live valuation (filled by holdings_valuation.py — not stored in the DB)
    current_value: Optional[float] = None
    value_source: Optional[str] = None   # manual | live | index | purchase
    value_change_pct: Optional[float] = None


class CashErosion(BaseModel):
    """'Param eriyor mu?' — real monthly purchasing-power loss on idle cash."""
    monthly_inflation_pct: float
    erosion_amount: float
    # What the erosion was computed ON, itemised — "how is this number made?"
    # is the first question a user asks about a figure they didn't enter
    idle_cash: float = 0.0
    cash_holdings: float = 0.0       # cash-type assets recorded in Varlıklarım
    uninvested_budget: float = 0.0   # declared budget not yet put to work


class PortfolioSummary(BaseModel):
    """Wealth snapshot: what you own, what you spent, what's left of the budget."""
    total_budget: Optional[float]
    total_invested: float
    remaining_budget: Optional[float]
    total_current_value: float
    holdings_count: int
    by_type: dict[str, float]  # asset_type -> current value
    cash_erosion: Optional[CashErosion] = None
    # Monthly-plan tracking (quiz Q1: "her ay düzenli"): the planned amount
    # and what was actually recorded this calendar month
    monthly_contribution: Optional[float] = None
    invested_this_month: float = 0.0
