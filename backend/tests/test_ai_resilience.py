"""
AI service resilience tests:
  - global wall-clock deadline aborts provider failover cleanly
  - circuit-breaker cooldowns skip exhausted models/keys on subsequent calls
  - pooled HTTP and SDK clients are reused across requests
"""
import time
from unittest.mock import MagicMock, patch

import pytest
from fastapi import HTTPException
from google.genai import errors as genai_errors

from backend.config import settings
from backend.services import ai_service

MSGS = [{"role": "user", "content": "hello"}]


def _api_error(code: int):
    err = genai_errors.APIError.__new__(genai_errors.APIError)
    err.code = code
    err.message = f"err {code}"
    return err


def _ok_resp(text: str = "ok"):
    r = MagicMock()
    r.text = text
    return r


def test_gemini_quota_429_cools_down_slot_for_next_request():
    """Once key 1 / model 0 hits 429, the very next call skips it immediately."""
    client = MagicMock()
    # First request: model 0 -> 429, model 1 -> ok.
    # Second request: model 0 is in cooldown, so model 1 is hit directly.
    client.models.generate_content.side_effect = [
        _api_error(429),
        _ok_resp("first-reply"),
        _ok_resp("second-reply"),
    ]

    with patch("google.genai.Client", return_value=client), \
         patch.object(settings, "GEMINI_API_KEY", "k1"), \
         patch.object(settings, "GEMINI_API_KEY_2", ""), \
         patch.object(settings, "GEMINI_API_KEY_3", ""), \
         patch.object(settings, "GEMINI_API_KEY_4", ""):
        assert ai_service._gemini_chat(MSGS, "sys", 100) == "first-reply"
        assert ai_service._gemini_chat(MSGS, "sys", 100) == "second-reply"

    models_called = [
        c.kwargs["model"] for c in client.models.generate_content.call_args_list
    ]
    assert models_called == [
        ai_service.GEMINI_MODEL_CHAIN[0],
        ai_service.GEMINI_MODEL_CHAIN[1],
        ai_service.GEMINI_MODEL_CHAIN[1],
    ]


def test_gemini_client_is_pooled_across_requests():
    """Repeated calls with the same key reuse one SDK client instead of rebuilding."""
    client = MagicMock()
    client.models.generate_content.return_value = _ok_resp("pooled")

    with patch("google.genai.Client", return_value=client) as cls, \
         patch.object(settings, "GEMINI_API_KEY", "k-pool"), \
         patch.object(settings, "GEMINI_API_KEY_2", ""), \
         patch.object(settings, "GEMINI_API_KEY_3", ""), \
         patch.object(settings, "GEMINI_API_KEY_4", ""):
        assert ai_service._gemini_chat(MSGS, "sys", 100) == "pooled"
        assert ai_service._gemini_chat(MSGS, "sys", 100) == "pooled"

    assert cls.call_count == 1


def test_openai_compatible_auth_401_cools_down_entire_provider():
    """A 401 cools down the whole provider so the next request never hits it."""
    fake_resp = MagicMock()
    fake_resp.status_code = 401
    fake_http = MagicMock()
    fake_http.post.return_value = fake_resp

    with patch.object(ai_service, "_get_openai_http_client", return_value=fake_http):
        with pytest.raises(ai_service._ProviderUnavailable):
            ai_service._openai_compatible_chat(
                "groq", "https://api.groq.com/openai/v1", "bad-key",
                MSGS, "sys", 100, ["m1", "m2"],
            )
        with pytest.raises(ai_service._ProviderUnavailable, match="cooldown"):
            ai_service._openai_compatible_chat(
                "groq", "https://api.groq.com/openai/v1", "bad-key",
                MSGS, "sys", 100, ["m1", "m2"],
            )

    assert fake_http.post.call_count == 1


@pytest.mark.real_dispatch
def test_dispatch_respects_global_deadline():
    """When the deadline expires, _dispatch stops immediately without trying later providers."""
    called = []

    def slow_first(messages, system, max_tokens, model_chain=None):
        called.append("first")
        raise ai_service._DeadlineExceeded("budget spent")

    def never_called(messages, system, max_tokens, model_chain=None):
        called.append("second")
        return "should not run"

    fake_tier = {
        "provider_chain": [
            {"provider": "gemini", "model_chain": ["m1"]},
            {"provider": "groq", "model_chain": ["m2"]},
        ]
    }

    with patch.object(ai_service, "_resolve_tier", return_value=("free", fake_tier)), \
         patch.dict(ai_service._ADAPTERS, {"gemini": slow_first, "groq": never_called}):
        with pytest.raises(HTTPException) as exc:
            ai_service._dispatch(MSGS, "sys", 100, language="en")

    assert exc.value.status_code == 503
    assert called == ["first"]


def test_remaining_timeout_clamps_to_deadline_and_raises_when_expired():
    future = time.monotonic() + 4.0
    t_out = ai_service._remaining_timeout(future, 60.0)
    assert 0.5 < t_out <= 4.0

    with pytest.raises(ai_service._DeadlineExceeded):
        ai_service._remaining_timeout(time.monotonic() - 0.1, 60.0)


def test_openai_http_client_is_reused():
    c1 = ai_service._get_openai_http_client()
    c2 = ai_service._get_openai_http_client()
    assert c1 is c2
