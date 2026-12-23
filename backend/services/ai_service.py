"""
Provider-agnostic AI service.

Exposes chat() and generate_text() backed by the provider selected via
settings.AI_PROVIDER ("gemini" or "anthropic"). Gemini's free tier is the
development default; Anthropic can be enabled by switching the env var.
"""
from contextvars import ContextVar
import hashlib
import logging
import threading
import time
from pathlib import Path
from typing import Any, Optional

from fastapi import HTTPException

from backend.i18n import t
from backend.config import settings
logger = logging.getLogger("lumos.ai")

_PROMPTS_DIR = Path(__file__).parent.parent / "prompts"


def _load_prompt_variants(stem: str) -> dict[str, str]:
    """{lang: prompt} — "tr" is the bare file, other languages are stem.<lang>.txt."""
    variants = {"tr": (_PROMPTS_DIR / f"{stem}.txt").read_text()}
    for f in _PROMPTS_DIR.glob(f"{stem}.*.txt"):
        variants[f.suffixes[0].lstrip(".")] = f.read_text()
    return variants


_SYSTEM_PROMPTS = _load_prompt_variants("system_prompt")
_ADVISOR_PROMPTS = _load_prompt_variants("advisor_prompt")
# Legacy aliases — one-shot helpers and tests reference the Turkish originals
_SYSTEM_PROMPT = _SYSTEM_PROMPTS["tr"]
_ADVISOR_PROMPT = _ADVISOR_PROMPTS["tr"]

# One-shot generations (portfolio explainer etc.) must NEVER inherit the
# interactive quiz script — a fallback to _SYSTEM_PROMPT once made the
# "Neden Bu Portföy?" card ask quiz question 2 instead of explaining.
# Deliberately says nothing about country or language: the caller's prompt
# names both. Hard-coding "in Türkiye, in Turkish" here quietly overrode the
# per-request language and market — an English reader looking at the German
# market still got Turkish prose about Türkiye.
_ONESHOT_SYSTEM = (
    "You are Lumos's financial-education writer for beginners. Follow the user "
    "prompt exactly, including the language and market it specifies, and "
    "return ONLY the requested text. Use plain, direct, human phrasing; "
    "explain any finance term inline the first time it appears. Never use "
    "emojis, filler praise, 'not only X, but also Y' clichés, or repeated "
    "em-dashes (use periods, commas, colons, or parentheses instead). Never "
    "ask the reader questions, never run a quiz, never give buy/sell advice "
    "or predictions, and never append legal disclaimers (the app shows a "
    "persistent notice)."
)

# Short content hash — lets logs tie a response to the exact prompt version
PROMPT_VERSION = hashlib.sha1(_SYSTEM_PROMPT.encode()).hexdigest()[:8]

ANTHROPIC_MODEL = "claude-sonnet-4-6"


class _ProviderUnavailable(Exception):
    """
    One provider's models/keys are all exhausted, rate-limited, or the
    provider simply isn't configured. Signals _dispatch to move on to the
    NEXT provider in the chain rather than failing the whole request. Only
    when EVERY provider raises this does the user see an error.
    """


class _EmptyResponseError(Exception):
    """
    The model returned a non-None response object but with no text.
    Treated the same as a quota/overload error: try the next model/key.
    Using a domain-specific exception keeps HTTP concepts out of the service layer.
    """


class _DeadlineExceeded(Exception):
    """Total wall-clock budget for this AI request has been spent."""


# ── Runtime resilience state: cooldowns + pooled HTTP/SDK clients ─────────────
# Protected by locks because FastAPI runs sync AI adapters in a worker thread
# pool via asyncio.to_thread. Call reset_runtime_state() in test teardown so
# cooldowns never bleed across isolated unit tests.

_state_lock = threading.Lock()
_cooldowns: dict[str, float] = {}
_openai_http_client: Any = None
_anthropic_clients: dict[tuple[str, int], Any] = {}
_gemini_clients: dict[tuple[str, int, int], Any] = {}
_current_deadline: ContextVar[Optional[float]] = ContextVar("lumos_ai_deadline", default=None)


def _active_deadline(deadline: Optional[float] = None) -> Optional[float]:
    return deadline if deadline is not None else _current_deadline.get()


def _is_cooled_down(key: str) -> bool:
    now = time.monotonic()
    with _state_lock:
        expiry = _cooldowns.get(key)
        if expiry is None:
            return False
        if now >= expiry:
            _cooldowns.pop(key, None)
            return False
        return True


def _cool_down(key: str, seconds: float) -> None:
    if seconds <= 0:
        return
    with _state_lock:
        _cooldowns[key] = time.monotonic() + seconds


def _remaining_timeout(deadline: Optional[float], default_timeout: float) -> float:
    """Clamp per-call timeout to the remaining request deadline."""
    if deadline is None:
        return default_timeout
    remaining = deadline - time.monotonic()
    if remaining <= 0.05:
        raise _DeadlineExceeded("AI request deadline exceeded")
    return min(default_timeout, remaining)


def _get_openai_http_client():
    import httpx

    global _openai_http_client
    with _state_lock:
        if _openai_http_client is None or getattr(_openai_http_client, "is_closed", False):
            _openai_http_client = httpx.Client(
                limits=httpx.Limits(
                    max_connections=32,
                    max_keepalive_connections=16,
                    keepalive_expiry=30.0,
                )
            )
        return _openai_http_client


def _get_anthropic_client(api_key: str):
    from anthropic import Anthropic

    cache_key = (api_key, id(Anthropic))
    with _state_lock:
        client = _anthropic_clients.get(cache_key)
        if client is None:
            client = Anthropic(api_key=api_key, timeout=60.0)
            _anthropic_clients[cache_key] = client
        return client


def _get_gemini_client(api_key: str, timeout_ms: int):
    from google import genai
    from google.genai import types as genai_types

    cache_key = (api_key, timeout_ms, id(genai.Client))
    with _state_lock:
        client = _gemini_clients.get(cache_key)
        if client is None:
            http_options = genai_types.HttpOptions(timeout=timeout_ms)
            client = genai.Client(api_key=api_key, http_options=http_options)
            _gemini_clients[cache_key] = client
        return client


def reset_runtime_state() -> None:
    """Clear circuit-breaker cooldowns and pooled clients (used by tests)."""
    global _openai_http_client
    with _state_lock:
        _cooldowns.clear()
        _anthropic_clients.clear()
        _gemini_clients.clear()
        if _openai_http_client is not None:
            try:
                _openai_http_client.close()
            except Exception:
                pass
            _openai_http_client = None

# Free-quota strategy: every Gemini model has its OWN free-tier quota.
# On 429 (quota) or 503 (overload) we fall to the next model — the user
# gets an answer from a slightly lighter model instead of an error.
# Order: quality ↓, free limit ↑ (flash-lite and 2.0-flash are more generous).
GEMINI_MODEL_CHAIN = [
    "gemini-2.5-flash",
    "gemini-2.5-flash-lite",
    "gemini-2.0-flash",
    "gemini-2.0-flash-lite",
]
GEMINI_MODEL = GEMINI_MODEL_CHAIN[0]  # backwards compatibility (tests/logs)


# ── Anthropic adapter ──────────────────────────────────────────────────────────────────────

def _anthropic_chat(
    messages: list[dict], system: str, max_tokens: int,
    model_chain: Optional[list[str]] = None,
    deadline: Optional[float] = None,
) -> str:
    import anthropic
    from anthropic.types import Message, MessageParam, TextBlock
    from typing import cast as tcast

    if not settings.ANTHROPIC_API_KEY:
        raise _ProviderUnavailable("anthropic: no API key configured")
    if _is_cooled_down("provider:anthropic"):
        raise _ProviderUnavailable("anthropic: in cooldown")

    chain = model_chain or [ANTHROPIC_MODEL]
    client = _get_anthropic_client(settings.ANTHROPIC_API_KEY)
    typed_messages: list[MessageParam] = [
        {"role": m["role"], "content": m["content"]} for m in messages
    ]

    last_exc: Optional[Exception] = None
    eff_deadline = _active_deadline(deadline)
    for i, model in enumerate(chain):
        slot_key = f"anthropic:{model}"
        if _is_cooled_down(slot_key):
            continue
        req_timeout = _remaining_timeout(eff_deadline, 60.0)
        try:
            # cast: create() returns Message|Stream union; we never pass stream=True so it's always Message
            response = tcast(Message, client.messages.create(
                model=model,
                max_tokens=max_tokens,
                system=system,
                messages=typed_messages,
                timeout=req_timeout,
            ))
            text = "".join(
                block.text for block in (response.content or []) if isinstance(block, TextBlock) and block.text
            )
            if not text.strip():
                raise _EmptyResponseError(f"anthropic model={model}: empty response")
            if i > 0:
                logger.info("anthropic_fallback served_by=%s", model)
            return text
        except anthropic.AuthenticationError as exc:
            _cool_down("provider:anthropic", settings.AI_COOLDOWN_AUTH_SECONDS)
            raise _ProviderUnavailable(f"anthropic auth failed: {exc}") from exc
        except (
            anthropic.RateLimitError,
            anthropic.APITimeoutError,
            anthropic.APIConnectionError,
            anthropic.InternalServerError,
            _EmptyResponseError,
        ) as exc:
            cd = (
                settings.AI_COOLDOWN_QUOTA_SECONDS
                if isinstance(exc, anthropic.RateLimitError)
                else settings.AI_COOLDOWN_TRANSIENT_SECONDS
            )
            _cool_down(slot_key, cd)
            logger.warning("anthropic model=%s failed (%s) — trying next", model, type(exc).__name__)
            last_exc = exc
            continue
        except anthropic.BadRequestError as exc:
            if "credit balance" in str(exc):
                _cool_down("provider:anthropic", settings.AI_COOLDOWN_QUOTA_SECONDS)
                logger.warning("anthropic model=%s credit exhausted — trying next", model)
                last_exc = exc
                continue
            raise

    logger.warning("anthropic_chain_exhausted models=%s last=%s", chain, last_exc)
    raise _ProviderUnavailable(f"anthropic exhausted: {last_exc}")


# ── Gemini adapter (google-genai SDK) ─────────────────────────────────────────

def _gemini_call_model(client, model: str, contents, system: str, max_tokens: int) -> str:
    """Single model call — raises APIError upward for the fallback chain."""
    from google.genai import types as genai_types

    response = client.models.generate_content(
        model=model,
        contents=contents,
        config=genai_types.GenerateContentConfig(
            system_instruction=system,
            max_output_tokens=max_tokens,
            # The 2.5 family burns invisible "thinking" tokens — turning it
            # off cuts token usage substantially and speeds up replies.
            # (The 2.0 family doesn't support thinking; sending it returns 400.)
            thinking_config=(
                genai_types.ThinkingConfig(thinking_budget=0)
                if model.startswith("gemini-2.5") else None
            ),
        ),
    )
    if response.text is None:
        raise _EmptyResponseError(f"{model}: empty response.text")
    return response.text


GEMINI_TIMEOUT_SECONDS = 60


def _gemini_timeout_ms(deadline: Optional[float]) -> int:
    """Timeout in milliseconds for the Gemini SDK, bucketed for client reuse."""
    if deadline is None:
        return GEMINI_TIMEOUT_SECONDS * 1000
    rem = _remaining_timeout(deadline, float(GEMINI_TIMEOUT_SECONDS))
    # Quantise to 5-second buckets so pooled clients stay bounded per key
    # while still respecting the remaining wall-clock deadline.
    bucket_s = max(1, min(GEMINI_TIMEOUT_SECONDS, int((rem + 4.99) // 5 * 5)))
    return min(bucket_s, max(1, int(rem))) * 1000


def _gemini_chat(
    messages: list[dict], system: str, max_tokens: int,
    model_chain: Optional[list[str]] = None,
    deadline: Optional[float] = None,
) -> str:
    from google.genai import types as genai_types

    if _is_cooled_down("provider:gemini"):
        raise _ProviderUnavailable("gemini: in cooldown")

    chain = model_chain or GEMINI_MODEL_CHAIN

    # Multiple API keys — each with its own free-tier quota
    keys = [k for k in [
        settings.GEMINI_API_KEY,
        settings.GEMINI_API_KEY_2,
        settings.GEMINI_API_KEY_3,
        settings.GEMINI_API_KEY_4,
    ] if k]
    if not keys:
        raise _ProviderUnavailable("gemini: no API keys configured")

    # Convert messages once
    contents = [
        genai_types.Content(
            role="user" if m["role"] == "user" else "model",
            parts=[genai_types.Part(text=m["content"])],
        )
        for m in messages
    ]

    # MODEL-major order: the best model is tried on ALL keys before
    # stepping down a model. When one key's quota runs out the user
    # sacrifices a key, not quality.
    eff_deadline = _active_deadline(deadline)
    last_exc: Optional[Exception] = None
    for model_idx, model in enumerate(chain):
        for key_idx, api_key in enumerate(keys):
            key_slot = f"gemini:k{key_idx + 1}"
            model_slot = f"gemini:k{key_idx + 1}:{model}"
            if _is_cooled_down(key_slot) or _is_cooled_down(model_slot):
                continue
            timeout_ms = _gemini_timeout_ms(eff_deadline)
            client = _get_gemini_client(api_key, timeout_ms)
            try:
                reply = _gemini_call_model(client, model, contents, system, max_tokens)
                if key_idx > 0 or model_idx > 0:
                    logger.info(
                        "gemini_fallback served_by=%s key_slot=%d", model, key_idx + 1
                    )
                return reply
            except _DeadlineExceeded:
                raise
            except Exception as exc:
                # ANY failure (quota 429, overload 5xx, bad-request 400, invalid
                # key, safety block, empty response) — cool down this slot so
                # subsequent requests skip it, then try the next key/model.
                code = getattr(exc, "code", None)
                if code in (401, 403) or "API_KEY_INVALID" in str(exc):
                    _cool_down(key_slot, settings.AI_COOLDOWN_AUTH_SECONDS)
                elif code == 429:
                    _cool_down(model_slot, settings.AI_COOLDOWN_QUOTA_SECONDS)
                else:
                    _cool_down(model_slot, settings.AI_COOLDOWN_TRANSIENT_SECONDS)
                logger.warning(
                    "gemini key=%d model=%s failed (code=%s type=%s) — trying next",
                    key_idx + 1, model, code, type(exc).__name__,
                )
                last_exc = exc
                continue

    # every key and model exhausted — hand off to the next provider in the chain
    logger.warning("gemini_all_keys_exhausted keys=%d models=%s last=%s", len(keys), chain, last_exc)
    raise _ProviderUnavailable(f"gemini exhausted (keys={len(keys)}): {last_exc}")


# ── OpenAI-compatible adapter (Groq, OpenRouter, and any /chat/completions API) ─

def _openai_compatible_chat(
    provider: str, base_url: str, api_key: str,
    messages: list[dict], system: str, max_tokens: int,
    model_chain: list[str], extra_headers: Optional[dict] = None,
    deadline: Optional[float] = None,
) -> str:
    """
    Chat via any OpenAI-compatible /chat/completions endpoint. Groq and
    OpenRouter both speak this dialect, so one adapter covers both — the
    system prompt becomes a leading {"role": "system"} message.

    Walks model_chain on 429/402/5xx (each model = separate free capacity);
    a missing key or 401 raises _ProviderUnavailable so the provider chain
    moves on cleanly instead of erroring the user.
    """
    import httpx

    if not api_key:
        raise _ProviderUnavailable(f"{provider}: no API key configured")
    if _is_cooled_down(f"provider:{provider}"):
        raise _ProviderUnavailable(f"{provider}: in cooldown")

    payload_messages = [{"role": "system", "content": system}] + [
        {"role": m["role"], "content": m["content"]} for m in messages
    ]
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    if extra_headers:
        headers.update(extra_headers)

    http_client = _get_openai_http_client()
    eff_deadline = _active_deadline(deadline)
    last_status: object = None
    for i, model in enumerate(model_chain):
        slot_key = f"{provider}:{model}"
        if _is_cooled_down(slot_key):
            continue
        for attempt in range(2):  # attempt 0 = first try; attempt 1 = after brief RPM backoff
            req_timeout = _remaining_timeout(eff_deadline, 60.0)
            try:
                resp = http_client.post(
                    f"{base_url}/chat/completions",
                    headers=headers,
                    json={"model": model, "messages": payload_messages, "max_tokens": max_tokens},
                    timeout=req_timeout,
                )
            except httpx.RequestError as exc:
                _cool_down(slot_key, settings.AI_COOLDOWN_TRANSIENT_SECONDS)
                logger.warning("%s model=%s network error — trying next (%s)", provider, model, exc)
                last_status = f"network:{exc}"
                break  # network error — skip to next model immediately

            if resp.status_code == 200:
                try:
                    data = resp.json()
                except ValueError:
                    last_status = "bad_json"
                    break
                choices = data.get("choices") if isinstance(data, dict) else None
                first = choices[0] if isinstance(choices, list) and choices else {}
                msg = first.get("message") if isinstance(first, dict) else None
                content = (msg.get("content") if isinstance(msg, dict) else None) or ""
                if not content:
                    last_status = "empty"
                    break
                if i > 0:
                    logger.info("%s_fallback served_by=%s", provider, model)
                return content

            # 429: could be RPM (transient) or daily quota (permanent).
            # Only sleep if we have comfortable budget left; otherwise skip
            # straight to the next model/provider so we never waste the deadline.
            if resp.status_code == 429 and attempt == 0:
                rem = (eff_deadline - time.monotonic()) if eff_deadline is not None else 60.0
                if rem >= 7.0:
                    logger.info(
                        "%s model=%s got 429 — waiting 2s (RPM backoff) before retry",
                        provider, model,
                    )
                    time.sleep(2.0)
                    continue  # retry same model

            # 429 (second attempt or tight deadline), 402 credits, 5xx overload → next model
            if resp.status_code in (429, 402, 500, 502, 503, 504):
                cd = (
                    settings.AI_COOLDOWN_QUOTA_SECONDS
                    if resp.status_code in (429, 402)
                    else settings.AI_COOLDOWN_TRANSIENT_SECONDS
                )
                _cool_down(slot_key, cd)
                logger.warning("%s model=%s unavailable (code=%s) — trying next", provider, model, resp.status_code)
                last_status = resp.status_code
                break
            # 401/403 = bad/absent key for this provider → cool down whole provider
            if resp.status_code in (401, 403):
                _cool_down(f"provider:{provider}", settings.AI_COOLDOWN_AUTH_SECONDS)
                raise _ProviderUnavailable(f"{provider}: auth failed ({resp.status_code})")
            # Anything else (400, 404, safety) — skip this model
            _cool_down(slot_key, settings.AI_COOLDOWN_TRANSIENT_SECONDS)
            logger.warning(
                "%s model=%s failed (code=%s) %s — trying next",
                provider, model, resp.status_code, resp.text[:120],
            )
            last_status = resp.status_code
            break

    raise _ProviderUnavailable(f"{provider}: all models exhausted (last={last_status})")


def _groq_chat(messages, system, max_tokens, model_chain=None, deadline=None) -> str:
    return _openai_compatible_chat(
        "groq", "https://api.groq.com/openai/v1", settings.GROQ_API_KEY,
        messages, system, max_tokens,
        model_chain or ["llama-3.3-70b-versatile", "llama-3.1-8b-instant"],
        deadline=deadline,
    )


def _openrouter_chat(messages, system, max_tokens, model_chain=None, deadline=None) -> str:
    # Optional attribution headers OpenRouter recommends (harmless if unused)
    return _openai_compatible_chat(
        "openrouter", "https://openrouter.ai/api/v1", settings.OPENROUTER_API_KEY,
        messages, system, max_tokens,
        model_chain or [
            "meta-llama/llama-3.3-70b-instruct:free",
            "deepseek/deepseek-chat-v3-0324:free",
            "google/gemini-2.0-flash-exp:free",
        ],
        extra_headers={
            "HTTP-Referer": settings.FRONTEND_URL,
            "X-Title": "Lumos",
        },
        deadline=deadline,
    )


def _openai_chat(messages, system, max_tokens, model_chain=None, deadline=None) -> str:
    return _openai_compatible_chat(
        "openai", settings.OPENAI_BASE_URL, settings.OPENAI_API_KEY,
        messages, system, max_tokens,
        model_chain or ["gpt-4o-mini", "gpt-4o"],
        deadline=deadline,
    )


def _mistral_chat(messages, system, max_tokens, model_chain=None, deadline=None) -> str:
    return _openai_compatible_chat(
        "mistral", settings.MISTRAL_BASE_URL, settings.MISTRAL_API_KEY,
        messages, system, max_tokens,
        model_chain or ["mistral-small-latest", "open-mistral-7b"],
        deadline=deadline,
    )


def _ollama_chat(messages, system, max_tokens, model_chain=None, deadline=None) -> str:
    """
    A local model, for running the whole app without any provider at all.

    Ollama speaks the same dialect and ignores the key, so the one adapter
    already covers it — the value here is that a fresh clone can be made to
    work offline, which is the difference between "needs four API keys" and
    "runs".
    """
    return _openai_compatible_chat(
        "ollama", settings.OLLAMA_BASE_URL, settings.OLLAMA_API_KEY or "ollama",
        messages, system, max_tokens,
        model_chain or ["llama3.1", "qwen2.5"],
        deadline=deadline,
    )


# One OpenAI-compatible adapter already covered Groq and OpenRouter, so
# OpenAI, Mistral and a local Ollama are base URLs and key names rather than
# new code. Each stays dormant without its key: `_openai_compatible_chat`
# raises _ProviderUnavailable on a missing one, and the chain moves on.
_ADAPTERS = {
    "anthropic": _anthropic_chat,
    "gemini": _gemini_chat,
    "groq": _groq_chat,
    "openrouter": _openrouter_chat,
    "openai": _openai_chat,
    "mistral": _mistral_chat,
    "ollama": _ollama_chat,
}


def _resolve_tier(tier_name: Optional[str]) -> tuple[str, dict]:
    """
    Tier name → (name, config). Without a tier the legacy behaviour holds:
    free (gemini) or pro (anthropic) according to settings.AI_PROVIDER.
    """
    from backend.services.ai_tiers import get_tier

    if tier_name is None:
        tier_name = "pro" if settings.AI_PROVIDER == "anthropic" else "free"
    return tier_name, get_tier(tier_name)


# Scripts that must never appear in a Turkish/English reply. Weak free-tier
# models (quantized Llama variants etc.) occasionally corrupt Turkish output
# with CJK/Cyrillic/Devanagari tokens ("rahat的话", "мдд") — a prompt rule
# cannot stop tokenizer-level corruption, so we detect and reject the reply,
# letting the dispatcher fall through to the next provider.
_FOREIGN_SCRIPT_RANGES = (
    (0x0400, 0x04FF),  # Cyrillic
    (0x0590, 0x05FF),  # Hebrew
    (0x0600, 0x06FF),  # Arabic
    (0x0900, 0x097F),  # Devanagari
    (0x0E00, 0x0E7F),  # Thai
    (0x3040, 0x30FF),  # Hiragana + Katakana
    (0x4E00, 0x9FFF),  # CJK
    (0xAC00, 0xD7AF),  # Hangul
)


def _looks_corrupted(text: str) -> bool:
    """True when the reply contains ANY foreign-script character.

    These scripts are never legitimate in this product's Turkish/English
    output — even a single token-corrupted character (e.g. '而' inside a
    portfolio explanation) destroys user trust, so one hit is enough.
    """
    for ch in text:
        cp = ord(ch)
        for lo, hi in _FOREIGN_SCRIPT_RANGES:
            if lo <= cp <= hi:
                return True
    return False


def _provider_chain(tier_cfg: dict) -> list[dict]:
    """
    Normalise a tier into an ordered list of {provider, model_chain} steps.
    Tiers may declare an explicit `provider_chain` (cross-provider free
    failover); legacy single-provider tiers are wrapped into one step.
    """
    chain = tier_cfg.get("provider_chain")
    if chain:
        return chain
    return [{"provider": tier_cfg["provider"], "model_chain": tier_cfg["model_chain"]}]


def _dispatch(
    messages: list[dict], system: str, max_tokens: int,
    tier: Optional[str] = None,
    providers: Optional[set] = None,
    model_filter=None,
    language: Optional[str] = None,
) -> str:
    # The REQUEST's language when the caller gives none — not a hard-coded
    # "tr". generate_text calls this without a language, so whenever the
    # whole provider chain was down, every reader got the outage message in
    # Turkish: a German reader asking a what-if question was told
    # "Yapay zeka servisine şu an ulaşılamıyor". Found by scripts/
    # live_smoke.py. The middleware already holds the request language in
    # a ContextVar, and asyncio.to_thread copies the context into the
    # worker thread, so this is right for every present caller and every
    # future one that forgets.
    if language is None:
        from backend.middleware.language import current_language
        language = current_language()
    tier_name, tier_cfg = _resolve_tier(tier)
    steps = _provider_chain(tier_cfg)
    if providers:
        # Quality-critical flows (the scripted risk quiz) restrict which
        # providers may serve them; fall back to the full chain only if the
        # filter would leave nothing.
        filtered = [st for st in steps if st["provider"] in providers]
        if filtered:
            steps = filtered
    if model_filter:
        # Within an allowed provider, only quality-approved models may serve
        # (e.g. OpenRouter hosts both Gemini and Llama — the quiz may use the
        # former but never the latter). Steps left without models are dropped.
        narrowed = []
        for st in steps:
            models = [m for m in (st.get("model_chain") or []) if model_filter(m)]
            if models:
                narrowed.append({**st, "model_chain": models})
        if narrowed:
            steps = narrowed

    started = time.monotonic()
    deadline = started + max(1.0, float(settings.AI_REQUEST_DEADLINE_SECONDS))
    deadline_token = _current_deadline.set(deadline)
    last_unavailable: Optional[Exception] = None
    try:
        for step in steps:
            if time.monotonic() >= deadline:
                last_unavailable = _DeadlineExceeded("AI request deadline exceeded")
                logger.warning(
                    "ai_call tier=%s status=deadline_exceeded elapsed_ms=%d",
                    tier_name, (time.monotonic() - started) * 1000,
                )
                break
            provider = step["provider"]
            adapter = _ADAPTERS.get(provider)
            if adapter is None:
                logger.warning("unknown_provider=%s in tier=%s — skipping", provider, tier_name)
                continue
            try:
                reply = adapter(messages, system, max_tokens, model_chain=step.get("model_chain"))
            except _DeadlineExceeded as exc:
                last_unavailable = exc
                logger.warning(
                    "ai_call tier=%s provider=%s status=deadline_exceeded elapsed_ms=%d",
                    tier_name, provider, (time.monotonic() - started) * 1000,
                )
                break
            except _ProviderUnavailable as exc:
                # This provider is spent/misconfigured — fall through to the next one
                last_unavailable = exc
                logger.warning("provider_unavailable provider=%s — trying next (%s)", provider, exc)
                continue
            except Exception as exc:
                # ANY unexpected provider failure — degrade to the next provider
                # rather than crashing the whole request. Only when EVERY provider
                # fails does the user see the 503 below.
                last_unavailable = exc
                logger.warning(
                    "ai_call tier=%s provider=%s status=error error=%s — trying next provider",
                    tier_name, provider, type(exc).__name__,
                )
                continue

            if _looks_corrupted(reply):
                # Token-corrupted output (foreign scripts in a Turkish reply) —
                # treat like an unavailable provider and try the next one.
                last_unavailable = _ProviderUnavailable(f"{provider}: corrupted-script reply")
                logger.warning(
                    "ai_call tier=%s provider=%s status=corrupted_reply chars=%d — trying next provider",
                    tier_name, provider, len(reply),
                )
                continue

            logger.info(
                "ai_call tier=%s provider=%s prompt_version=%s messages=%d max_tokens=%d "
                "latency_ms=%d status=ok reply_chars=%d",
                tier_name, provider, PROMPT_VERSION, len(messages), max_tokens,
                (time.monotonic() - started) * 1000, len(reply),
            )
            return reply
    finally:
        _current_deadline.reset(deadline_token)

    # Every provider in the chain was unavailable
    logger.error(
        "ai_call tier=%s prompt_version=%s status=all_providers_unavailable providers=%s last=%s",
        tier_name, PROMPT_VERSION, [s["provider"] for s in steps], last_unavailable,
    )
    raise HTTPException(
        status_code=503,
        detail=t("error.ai_down", language),
    )


# ── Public API (unchanged signatures) ─────────────────────────────────────────

# The language rule lives near the TOP of each prompt file, and everything
# appended after it — chat context, the market snapshot — pushes it further
# from where the model is actually reading. Over a long conversation, and
# especially on a weak free-tier fallback model, that is when replies start
# drifting back to Turkish in an English session. Reported from the app: the
# quiz answered three questions in English and then said "hadi başlayalım".
#
# Restating it as the LAST thing in the system prompt is the cheapest fix
# that works, because a final instruction is the one models weight most.
_LANGUAGE_NAMES = {"tr": "Turkish", "en": "English", "de": "German"}


def _language_directive(language: str) -> str:
    name = _LANGUAGE_NAMES.get(language, "English")
    return (
        f"\n\n---\nFINAL INSTRUCTION, OVERRIDES EVERYTHING ABOVE — LANGUAGE & STYLE: "
        f"Write every word of your reply in {name}. This includes greetings, "
        f"encouragement and any closing line. Do not mix in another language "
        f"even for a single word, whatever language the data above happens to "
        f"be written in. Write plainly and naturally: never use emojis, skip "
        f"canned praise openers ('Great!', 'Harika!', 'Sehr gut!'), avoid "
        f"'not just X, but also Y' phrasing, and prefer periods, commas, colons "
        f"or parentheses over repeated em-dashes."
    )


def chat(
    messages: list[dict],
    tier: Optional[str] = None,
    mode: str = "profiling",
    context: str = "",
    language: str = "tr",
    market: str = "TR",
    user_key: Optional[str] = None,
) -> str:
    """
    Send a conversation history to the AI provider resolved from the
    user's plan tier (None = legacy default from settings.AI_PROVIDER).

    Args:
        messages: List of {"role": "user"|"assistant", "content": str}
        tier: plan name from ai_tiers (free/plus/pro)
        mode: "profiling" runs the 9-question risk quiz; "advisor" is the
              free-form education assistant reachable from anywhere.
        context: optional "USER CONTEXT" block appended in advisor mode so
                 answers reference the user's real profile/holdings.
        language: UI language of the requesting device — selects the prompt
                 variant so quiz questions arrive in that language.
        market: which market's snapshot to attach. Independent of language:
                an English reader investing in Türkiye needs Turkish market
                numbers described in English.
        user_key: stable id for prompt A/B assignment. Without it every
                reader gets the control, because an unstable assignment
                contaminates the comparison it exists to produce.

    Returns:
        The assistant's text reply.
    """
    # RAG: today's market summary is appended to the system prompt (fail-open — skipped when empty)
    from backend.services.ai_tiers import get_tier
    from backend.services.chat_context import build_market_context

    variants = _ADVISOR_PROMPTS if mode == "advisor" else _SYSTEM_PROMPTS
    # Falling straight back to Turkish meant a German user got a Turkish quiz
    # — the same language/market coupling we removed elsewhere. English is the
    # safer intermediate; Turkish stays the final backstop.
    base = variants.get(language) or variants.get("en") or variants["tr"]
    system = (base + (context or "") + build_market_context(market)
              + _language_directive(language))

    # A/B, off unless somebody turned it on. A variant can only APPEND, so
    # none of them can drop the disclaimers, the quiz script or the language
    # rule by omission — and the variant travels back with the reply so a
    # judgement can be made against real answers rather than a memory of
    # which version was live last week.
    from backend.services import prompt_experiments

    experiment_key = "advisor_prompt" if mode == "advisor" else "system_prompt"
    system, variant = prompt_experiments.apply(experiment_key, system, user_key)
    if variant != prompt_experiments.CONTROL:
        logger.info("prompt experiment %s -> %s", experiment_key, variant)

    # Generous budget: gemini-2.5-flash spends "thinking" tokens from the same
    # pool, and the final profile summary must not be truncated before the
    # [PROFILE_COMPLETE] marker.
    max_tokens = get_tier(tier)["max_tokens"] if tier else 4096
    # The scripted 9-question quiz must follow its script exactly — weak
    # free-tier fallback models paraphrase questions and corrupt the flow.
    # Profiling therefore only accepts Gemini/Claude-class models, wherever
    # they are hosted: Google direct, Anthropic direct, or OpenRouter's
    # Gemini (a survival path when direct Gemini keys are unusable). The
    # free-form advisor keeps the full failover chain.
    if mode == "profiling":
        providers = {"gemini", "anthropic", "groq", "openrouter"}
        model_filter = lambda m: any(  # noqa: E731
            fam in m.lower() for fam in ("gemini", "gemma", "claude", "gpt-oss")
        )
    else:
        providers = model_filter = None
    return _dispatch(
        messages, system, max_tokens=max_tokens, tier=tier,
        providers=providers, model_filter=model_filter, language=language,
    )


def extract_profile(
    messages: list[dict],
    language: str = "tr",
    currency: str = "TRY",
    tier: Optional[str] = None,
) -> dict:
    """
    Extract structured risk-profile answers from a completed profiling
    conversation. Returns a dict matching RiskProfileAnswers fields.

    Raises HTTPException(422) if the AI output cannot be parsed as JSON.
    """

    # The reader's currency. The prompt said "plain number in TRY" to every
    # market, so a US reader's "$20,000" was extracted under an instruction
    # to express it in lira.
    extract_system = (
        Path(__file__).parent.parent / "prompts" / "profile_extract_prompt.txt"
    ).read_text().replace("{currency}", currency)
    transcript = "\n".join(f"{m['role'].upper()}: {m['content']}" for m in messages)

    raw = _dispatch(
        [{"role": "user", "content": f"CONVERSATION:\n{transcript}"}],
        extract_system,
        max_tokens=512,
        tier=tier,
        language=language,
    )

    # One parser, not a ladder of regexes. The old ladder's second rung was
    # `\{[^{}]+\}` — "a brace block with no braces in it" — which, against a
    # NESTED object preceded by any prose, matched the INNER object and
    # returned it as the user's profile. Not a failure: a confident wrong
    # answer feeding the risk score and therefore the whole portfolio.
    from backend.services.json_extract import extract_json_object

    parsed = extract_json_object(raw)
    if parsed is not None:
        return parsed

    # Length and shape only. The raw output is the user's extracted profile —
    # age, income, debts — and a parse failure is not a reason to copy that
    # into a log stream a third party can read.
    logger.warning(
        "extract_profile could not parse a JSON object (chars=%d, starts_with=%r)",
        len(raw), raw[:24],
    )
    raise HTTPException(
        status_code=422,
        detail=t("error.quiz_incomplete", language),
    )


# Jobs that do not need a strong model. Summarising three headlines and
# pulling a number out of one sentence are not the same task as explaining a
# portfolio to a frightened beginner, and paying the same rate for all three
# spends the daily quota on the cheapest work.
#
# Named rather than boolean so a reader of the call site can see WHY a job is
# cheap. `light=True` would say that it is, not that it should be.
_LIGHT_JOB_MODELS = ("gemini-2.5-flash-lite", "gemini-2.5-flash",
                     "gemma-3-27b-it", "llama-3.1-8b-instant")


def ai_text_cache_key(prompt: str, system: Optional[str] = None) -> str:
    return "ai_text:" + hashlib.sha1(
        (prompt + "||" + (system or "")).encode()
    ).hexdigest()


def generate_text(
    prompt: str,
    system: Optional[str] = None,
    cache: bool = False,
    job: str = "standard",
    language: Optional[str] = None,
    tier: Optional[str] = None,
) -> str:
    """
    One-shot text generation (used for explainer / REIT / what-if calls).

    Args:
        prompt:   The user-turn prompt.
        system:   Optional override system prompt.
        cache:    Daily cache for deterministic calls — quota isn't burned
                  again and again for the same portfolio explanation.
        job:      "light" for mechanical work — summarising a few headlines,
                  pulling a number out of a sentence. These run on small fast
                  models, because spending the advisor's model on them is how
                  a fifty-a-day quota disappears before anyone asks a real
                  question.
        language: Optional language code for language-aware model checks.
        tier:     Optional user plan tier ("free"/"plus"/"pro") so paying
                  readers' prompts stay on their tier's provider chain.

    Returns:
        Generated text.
    """
    cache_key = None
    if cache:
        from backend.services import cache as cache_service

        cache_key = ai_text_cache_key(prompt, system)
        hit = cache_service.get(cache_key)
        if hit is not None:
            logger.info("ai_text_cache_hit key=%s", cache_key[:20])
            return hit

    reply = _dispatch(
        [{"role": "user", "content": prompt}],
        system or _ONESHOT_SYSTEM,
        max_tokens=512,
        tier=tier,
        model_filter=(lambda m: any(name in m.lower() for name in _LIGHT_JOB_MODELS))
        if job == "light" else None,
        language=language,
    )
    if cache_key:
        from backend.services import cache as cache_service

        cache_service.set(cache_key, reply, ttl=60 * 60 * 24)
    return reply
