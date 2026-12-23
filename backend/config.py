import os
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # App — restricted so a typo like "prod" fails fast instead of silently
    # falling into development mode (exposed /docs, sandbox billing, unlimited quota).
    APP_ENV: Literal["development", "test", "production"] = "development"
    DB_ECHO: bool = False
    APP_PORT: int = 8000
    FRONTEND_URL: str = "http://localhost:5173"
    # Optional comma-separated extra web origins (e.g. apex + www. during
    # custom-domain rollout). Used by both CORS and Clerk `azp` verification.
    ALLOWED_ORIGINS: str = ""

    def allowed_web_origins(self) -> list[str]:
        """Normalised, deduplicated list of configured web origins."""
        seen: set[str] = set()
        origins: list[str] = []
        for raw in (self.FRONTEND_URL, self.ALLOWED_ORIGINS):
            if not raw:
                continue
            for part in raw.split(","):
                origin = part.strip().rstrip("/")
                if origin and origin not in seen:
                    seen.add(origin)
                    origins.append(origin)
        return origins

    # Database
    DATABASE_URL: str = "sqlite+aiosqlite:///./lumos.db"

    # AI provider: "gemini" (free tier) or "anthropic"
    AI_PROVIDER: str = "gemini"
    # Hard wall-clock budget across the entire provider failover chain so a
    # user never stalls through 16+ retries during an outage.
    AI_REQUEST_DEADLINE_SECONDS: float = 25.0
    # Circuit-breaker cooldown windows (seconds) for rate-limited, transient,
    # and auth-failed provider/key slots.
    AI_COOLDOWN_QUOTA_SECONDS: float = 120.0
    AI_COOLDOWN_TRANSIENT_SECONDS: float = 30.0
    AI_COOLDOWN_AUTH_SECONDS: float = 300.0
    ANTHROPIC_API_KEY: str = ""   # set in .env before using AI features
    GEMINI_API_KEY: str = ""      # https://aistudio.google.com/apikey — free tier
    GEMINI_API_KEY_2: str = ""    # Optional: extra quota from a 2nd Google account
    GEMINI_API_KEY_3: str = ""    # Optional: extra quota from a 3rd Google account
    GEMINI_API_KEY_4: str = ""    # Optional: extra quota from a 4th Google account

    # Free failover providers — when Gemini's free quota is spent the free tier
    # falls to these (each has its own independent free tier). No card required.
    # OpenAI-compatible providers. One adapter serves all of them, so these
    # are base URLs and key names rather than new code paths. Each stays
    # dormant without its key.
    OPENAI_API_KEY: str = ""      # https://platform.openai.com/api-keys
    OPENAI_BASE_URL: str = "https://api.openai.com/v1"
    MISTRAL_API_KEY: str = ""      # https://console.mistral.ai/api-keys

    # ── Web Push (VAPID) ──────────────────────────────────────────────────
    # Generated once by scripts/generate_vapid_keys.py. The PUBLIC key is
    # handed to every browser and is not a secret; the PRIVATE key is, and
    # render.yaml declares it `sync: false` so it lives only in the
    # dashboard. Empty values disable push entirely rather than failing:
    # a deployment without keys should serve a working app that simply
    # never offers notifications.
    VAPID_PUBLIC_KEY: str = ""
    VAPID_PRIVATE_KEY: str = ""
    # mailto: or https: URL identifying the sender. Push services use it to
    # reach whoever is sending, and a wrong value is grounds to drop.
    VAPID_SUBJECT: str = ""
    # Shared secret for the market sweep, which an EXTERNAL cron triggers
    # because a free Render instance has no scheduler. Empty disables the
    # endpoint outright: an unauthenticated sweep would let anyone make the
    # app notify every user at will.
    CRON_SECRET: str = ""

    # ── Native Push (APNs + FCM HTTP v1) ──────────────────────────────────
    # Pure JWT + HTTP/2 (APNs) and OAuth2 service-account (FCM v1) delivery
    # for Capacitor iOS/Android builds. Empty values keep native push dormant.
    APNS_KEY_P8: str = ""         # contents of AuthKey_XXXX.p8 (literal \n allowed)
    APNS_KEY_ID: str = ""         # 10-char Apple Key ID
    APNS_TEAM_ID: str = ""        # 10-char Apple Developer Team ID
    APNS_BUNDLE_ID: str = "app.lumos.mobile"
    APNS_USE_SANDBOX: bool = False
    # Firebase service account JSON string (for FCM HTTP v1 on Android/iOS).
    FCM_SERVICE_ACCOUNT_JSON: str = ""

    # ── Billing ───────────────────────────────────────────────────────────
    # Web: Lemon Squeezy, the merchant of record — it sells, charges and
    # remits VAT in all three markets, and accepts an individual seller in
    # Türkiye (Stripe does not). iOS: RevenueCat over Apple's in-app
    # purchase, which the App Store requires for digital subscriptions.
    # Every value empty = billing off: the pricing page shows the plans
    # without a buy button and nothing fails.
    LEMONSQUEEZY_API_KEY: str = ""
    LEMONSQUEEZY_STORE_ID: str = ""
    LEMONSQUEEZY_WEBHOOK_SECRET: str = ""
    LEMONSQUEEZY_VARIANT_PLUS: str = ""
    LEMONSQUEEZY_VARIANT_PRO: str = ""
    # The value RevenueCat sends in the webhook's Authorization header.
    REVENUECAT_WEBHOOK_AUTH: str = ""
    # Explicitly opt in to accepting sandbox/test-mode billing webhooks in
    # production (e.g. temporarily during App Store review). Off by default so
    # TestFlight/sandbox purchases cannot grant real paid tiers in production.
    ALLOW_SANDBOX_BILLING: bool = False
    MISTRAL_BASE_URL: str = "https://api.mistral.ai/v1"
    # Local models: no key, no account, no network. Lets a fresh clone run the
    # whole app without any provider at all.
    OLLAMA_API_KEY: str = ""
    OLLAMA_BASE_URL: str = "http://localhost:11434/v1"
    GROQ_API_KEY: str = ""        # https://console.groq.com/keys — free, very fast (Llama)
    OPENROUTER_API_KEY: str = ""  # https://openrouter.ai/keys — free `:free` models

    # Clerk
    CLERK_PUBLISHABLE_KEY: str = ""
    CLERK_SECRET_KEY: str = ""
    CLERK_JWT_ISSUER: str = ""

    # Commercial market data providers (auto uses licensed provider when keyed,
    # falling back to yfinance for any missing symbol or outage).
    MARKET_DATA_PROVIDER: Literal["auto", "yfinance", "eodhd", "twelvedata"] = "auto"
    EODHD_API_KEY: str = ""       # https://eodhd.com — US, BIST (.IS), XETRA (.DE), LSE (.L)
    TWELVEDATA_API_KEY: str = ""  # https://twelvedata.com — global equities & ETFs

    # Exchange Rate (optional)
    EXCHANGE_RATE_API_KEY: str = ""

    # TCMB EVDS — live CPI (TUFE) + housing price index (free key)
    TCMB_EVDS_API_KEY: str = ""

    # FRED (St. Louis Fed) — the one US house PRICE source that is free:
    # FHFA state-level and Case-Shiller national. Free key, no paid tier.
    # Empty means the US pack keeps declaring no housing index rather than
    # substituting the rent index, which measures a different thing.
    FRED_API_KEY: str = ""

    # ── Observability (optional) ──
    SENTRY_DSN: str = ""          # sentry.io — leave empty to disable error monitoring

    # Usage limits
    DAILY_MESSAGE_QUOTA: int = 50

    # Admin bootstrap: comma-separated Clerk user IDs that are auto-promoted
    # to role='admin' on startup. Set this in the Render env panel.
    # e.g. ADMIN_CLERK_IDS=user_2abc,user_2xyz
    ADMIN_CLERK_IDS: str = ""

    model_config = SettingsConfigDict(
        # The test suite sets LUMOS_IGNORE_DOTENV (backend/tests/conftest.py)
        # so it reads exactly what CI reads: the process environment and
        # nothing from the developer's .env. It used to read .env, so a test
        # could pass on this machine and fail in CI — which one CORS test did,
        # because .env set FRONTEND_URL to the Vercel address and CI left it at
        # the localhost default. The local gate cannot vouch for CI while the
        # two run against different settings.
        env_file=None if os.environ.get("LUMOS_IGNORE_DOTENV") else ".env",
        extra="ignore",
    )


settings = Settings()

# Make the quota practically unlimited in development
if settings.APP_ENV == "development":
    settings.DAILY_MESSAGE_QUOTA = 9999
