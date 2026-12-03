"""
TCMB EVDS client — live Turkish central bank data (free API).

Series used:
  TP.FG.J0      -> TUFE (CPI, 2003=100) — feeds the inflation reality layer
  TP.KFE.<NUTS> -> housing price index by NUTS2 region — feeds region
                   intelligence ("where should I buy land/a home?")

All responses are disk-cached for a day; EVDS updates monthly, so this
keeps us far under any rate limit while staying fresh enough.
"""
import logging
from typing import Optional

from concurrent.futures import ThreadPoolExecutor, as_completed

import httpx

from backend.config import settings
from backend.services import cache as cache_service

logger = logging.getLogger("lumos.evds")

BASE_URL = "https://evds3.tcmb.gov.tr/igmevdsms-dis"

# TÜFE — consumer prices, chained from two series.
#
# TP.FG.J0 (2003=100) stopped at 2026-01 when TÜİK rebased the CPI to
# 2025=100. It was replaced with TP.TUFE1YI.T1 on the strength of being
# current — but that series is the DOMESTIC PRODUCER price index (EVDS
# names it "1. Domestic PPI general"), so from then on every Turkish "real
# return" was deflated by producer prices: 79.9% for 2021 against a CPI of
# 36.1%, 44.2% for 2023 against 64.8%. The rebased CPI lives in
# TP.TUKFIY2025.GENEL (from 2024-01). The archive series is used through
# CPI_SPLICE_MONTH and the new one's month-on-month changes after it, so the
# index is one continuous consumer-price series. A test checks the chained
# index against TÜİK's published December-on-December rates.
CPI_ARCHIVE_SERIES = "TP.FG.J0"
CPI_CURRENT_SERIES = "TP.TUKFIY2025.GENEL"
CPI_SPLICE_MONTH = "2025-12"

_CACHE_TTL = 60 * 60 * 24  # EVDS publishes monthly; daily refresh is plenty


def is_configured() -> bool:
    return bool(settings.TCMB_EVDS_API_KEY)


def fetch_series(series_code: str, start: str, end: str) -> dict[str, float]:
    """
    Fetch a monthly EVDS series. Dates are dd-mm-yyyy.
    Returns {"YYYY-MM": value} (months zero-padded), cached daily.
    """
    cache_key = f"evds:{series_code}:{start}:{end}"
    cached = cache_service.get(cache_key)
    if cached is not None:
        return cached

    # A dead EVDS is left alone for a while: every real-return figure reads
    # the CPI, and without a cooldown one /stocks/explore re-tried a failing
    # upstream 52 times — minutes for a single request. Callers already fall
    # back to the bundled index when this raises.
    if cache_service.in_cooldown("evds"):
        raise cache_service.UpstreamInCooldown("evds")
    url = f"{BASE_URL}/series={series_code}&startDate={start}&endDate={end}&type=json"
    try:
        resp = httpx.get(url, headers={"key": settings.TCMB_EVDS_API_KEY}, timeout=15)
        resp.raise_for_status()
    except Exception:
        cache_service.start_cooldown("evds")
        raise
    payload = resp.json()

    field = series_code.replace(".", "_")
    result: dict[str, float] = {}
    for item in payload.get("items", []):
        raw = item.get(field)
        tarih = item.get("Tarih", "")  # "2026-5"
        if raw is None or "-" not in tarih:
            continue
        try:
            year, month = tarih.split("-")
            val = float(raw)
        except (ValueError, TypeError):
            continue
        result[f"{year}-{int(month):02d}"] = val

    if result:
        cache_service.set(cache_key, result, ttl=_CACHE_TTL)
    return result


def chain_cpi(archive: dict[str, float], current: dict[str, float]) -> dict[str, float]:
    """The archive CPI through CPI_SPLICE_MONTH, then the rebased series'
    month-on-month changes applied to it. Without the rebased series (or
    the splice month in it) the archive alone is returned — a stale but
    correct index beats a current one that measures something else."""
    index = {m: v for m, v in archive.items() if m <= CPI_SPLICE_MONTH}
    if CPI_SPLICE_MONTH not in index or CPI_SPLICE_MONTH not in current:
        return index
    anchor, base = index[CPI_SPLICE_MONTH], current[CPI_SPLICE_MONTH]
    for month, value in current.items():
        if month > CPI_SPLICE_MONTH:
            index[month] = anchor * value / base
    return index


def get_live_cpi_index(start: str = "01-01-2005") -> Optional[dict[str, float]]:
    """
    Live CPI (TUFE) index keyed by YYYY-MM, or None when the key is missing
    or the call fails — callers fall back to the bundled static index.
    """
    if not is_configured():
        return None
    try:
        from datetime import date
        end = date.today().strftime("%d-%m-%Y")
        archive = fetch_series(CPI_ARCHIVE_SERIES, start, end)
        if not archive or CPI_SPLICE_MONTH not in archive:
            return None
        current = fetch_series(CPI_CURRENT_SERIES, "01-01-2024", end)
        return chain_cpi(archive, current) or None
    except Exception as exc:
        logger.warning("EVDS CPI fetch failed (%s) — falling back to static index", exc)
        return None


# ── Per-province housing unit prices (TL/m², quarterly, 2010→today) ─────────
# TCMB bie_birimfiyat data group: national + 81 provinces. Far more concrete
# than the NUTS2 region index: "79.110 TL per m² in Muğla" — exactly the
# specificity users asked for.

UNIT_PRICE_PREFIX = "TP.BIRIMFIYAT."

PROVINCES: dict[str, str] = {
    "IST": "İstanbul", "ANK": "Ankara", "IZM": "İzmir",
    "ADANA": "Adana", "ADIYAMAN": "Adıyaman", "AFYON": "Afyonkarahisar",
    "AGRI": "Ağrı", "AMASYA": "Amasya", "ANTALYA": "Antalya",
    "ARTVIN": "Artvin", "AYDIN": "Aydın", "BALIKESIR": "Balıkesir",
    "BILECIK": "Bilecik", "BINGOL": "Bingöl", "BITLIS": "Bitlis",
    "BOLU": "Bolu", "BURDUR": "Burdur", "BURSA": "Bursa",
    "CANAKKALE": "Çanakkale", "CANKIRI": "Çankırı", "CORUM": "Çorum",
    "DENIZLI": "Denizli", "DIYARBAKIR": "Diyarbakır", "EDIRNE": "Edirne",
    "ELAZIG": "Elazığ", "ERZINCAN": "Erzincan", "ERZURUM": "Erzurum",
    "ESKISEHIR": "Eskişehir", "ANTEP": "Gaziantep", "GIRESUN": "Giresun",
    "GUMUSHANE": "Gümüşhane", "HAKKARI": "Hakkari", "HATAY": "Hatay",
    "ISPARTA": "Isparta", "MERSIN": "Mersin", "KARS": "Kars",
    "KASTAMONU": "Kastamonu", "KAYSERI": "Kayseri", "KIRKLARELI": "Kırklareli",
    "KIRSEHIR": "Kırşehir", "KOCAELI": "Kocaeli", "KONYA": "Konya",
    "KUTAHYA": "Kütahya", "MALATYA": "Malatya", "MANISA": "Manisa",
    "MARAS": "Kahramanmaraş", "MARDIN": "Mardin", "MUGLA": "Muğla",
    "MUS": "Muş", "NEVSEHIR": "Nevşehir", "NIGDE": "Niğde",
    "ORDU": "Ordu", "RIZE": "Rize", "SAKARYA": "Sakarya",
    "SAMSUN": "Samsun", "SIIRT": "Siirt", "SINOP": "Sinop",
    "SIVAS": "Sivas", "TEKIRDAG": "Tekirdağ", "TOKAT": "Tokat",
    "TRABZON": "Trabzon", "TUNCELI": "Tunceli", "URFA": "Şanlıurfa",
    "USAK": "Uşak", "VAN": "Van", "YOZGAT": "Yozgat",
    "ZONGULDAK": "Zonguldak", "AKSARAY": "Aksaray", "BAYBURT": "Bayburt",
    "KARAMAN": "Karaman", "KIRIKKALE": "Kırıkkale", "BATMAN": "Batman",
    "SIRNAK": "Şırnak", "BARTIN": "Bartın", "ARDAHAN": "Ardahan",
    "IGDIR": "Iğdır", "YALOVA": "Yalova", "KARABUK": "Karabük",
    "KILIS": "Kilis", "OSMANIYE": "Osmaniye", "DUZCE": "Düzce",
}


def _quarter_to_month(quarter_label: str) -> str:
    """'2026-Q1' → '2026-03' (quarter-end month — for inflation comparison)."""
    year, q = quarter_label.split("-Q")
    return f"{year}-{int(q) * 3:02d}"


def fetch_quarterly_series_batch(codes: list[str], start: str, end: str) -> dict[str, dict[str, float]]:
    """
    Fetches quarterly series in BATCHES (~15 series per request) — 6
    requests for 82 provinces, cached daily.
    Returns {code: {"YYYY-MM": value}} (quarter→month).
    """
    cache_key = f"evds_batch_q:{hashlib_key(codes)}:{start}:{end}"
    lkg_key = f"lkg:{cache_key}"          # last-known-good: never expires
    cached = cache_service.get(cache_key)
    if cached is not None:
        return cached

    if cache_service.in_cooldown("evds"):
        fallback = cache_service.get(lkg_key)
        if fallback is not None:
            return fallback
        return {c: {} for c in codes}

    CHUNK = 15
    chunks = [codes[i:i + CHUNK] for i in range(0, len(codes), CHUNK)]

    def _fetch(chunk: list[str]) -> dict[str, dict[str, float]]:
        part: dict[str, dict[str, float]] = {c: {} for c in chunk}
        url = f"{BASE_URL}/series={'-'.join(chunk)}&startDate={start}&endDate={end}&type=json"
        resp = httpx.get(url, headers={"key": settings.TCMB_EVDS_API_KEY}, timeout=25)
        resp.raise_for_status()
        for item in resp.json().get("items", []):
            tarih = item.get("Tarih", "")
            if "-Q" not in tarih:
                continue
            month = _quarter_to_month(tarih)
            for code in chunk:
                raw = item.get(code.replace(".", "_"))
                if raw is None:
                    continue
                try:
                    part[code][month] = float(raw)
                except (ValueError, TypeError):
                    continue
        return part

    # Chunks are independent, and each round trip to TCMB costs ~13s from a US
    # datacenter — sequentially that is over a minute for 81 provinces, which
    # is why this endpoint used to time out. Fetch them at once instead, and
    # let a slow/failing chunk cost only its own data, not the whole answer.
    out: dict[str, dict[str, float]] = {c: {} for c in codes}
    failures = 0
    with ThreadPoolExecutor(max_workers=min(6, len(chunks))) as pool:
        futures = {pool.submit(_fetch, c): c for c in chunks}
        for fut in as_completed(futures):
            try:
                out.update(fut.result())
            except Exception as exc:
                failures += 1
                logger.warning("EVDS chunk failed (%s) — continuing with the rest", exc)

    if any(out.values()):
        cache_service.set(cache_key, out, ttl=_CACHE_TTL)
        if not failures:                   # only a complete answer becomes the fallback
            cache_service.set(lkg_key, out, ttl=None)
        return out

    # Every chunk failed: enter cooldown so subsequent requests serve LKG
    # immediately instead of waiting out another 25s timeout.
    if failures:
        cache_service.start_cooldown("evds")

    # Nothing came back — serve the last complete answer rather than an empty
    # screen. Housing indices move quarterly; yesterday's copy is still true.
    fallback = cache_service.get(lkg_key)
    if fallback is not None:
        logger.warning("EVDS unreachable — serving last-known-good province data")
        return fallback
    return out


def hashlib_key(codes: list[str]) -> str:
    import hashlib
    return hashlib.sha1(",".join(sorted(codes)).encode()).hexdigest()[:12]


def get_province_unit_prices() -> dict[str, dict]:
    """
    TL/m² unit-price history for 81 provinces + 3 metro areas
    (2010→today, quarterly).
    Returns {suffix: {"name": province_name, "prices": {"YYYY-MM": tl_m2}}}
    """
    from datetime import date as _date

    if not is_configured():
        return {}
    codes = [UNIT_PRICE_PREFIX + suffix for suffix in PROVINCES]
    try:
        batch = fetch_quarterly_series_batch(
            codes, start="01-01-2010", end=_date.today().strftime("%d-%m-%Y")
        )
    except Exception as exc:
        logger.warning("province unit prices unavailable: %s", exc)
        return {}

    return {
        suffix: {"name": name, "prices": batch.get(UNIT_PRICE_PREFIX + suffix, {})}
        for suffix, name in PROVINCES.items()
        if batch.get(UNIT_PRICE_PREFIX + suffix)
    }
